"""Reglas nuevas nacidas de los ticks, juzgadas con diez mercados juntos. Sólo DESC. Uso: reglas.py <carpeta con SYM.npz> [placebos]
La lectura del minuto m usa ticks anteriores a su comienzo; se entra al punto medio de las primeras puntas de m y se sale igual; el costo es el canónico. El umbral sale de las 20 sesiones anteriores del mismo mercado.
Placebo: las lecturas del día se cambian por las de otro día (el mismo para todos los mercados) y el precio queda. El listón es el mejor de TODA la búsqueda.
K68: excluye — ticks sin sesión de roll y operaciones dentro de la sesión."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd

from edgelab.costos import friccion_rt_puntos
from edgelab.sdk import senales as Q
from edgelab.sdk import ticks

R = Path(__file__).resolve().parents[3]; SYM = "NQ ES YM RTY GC 6E 6J 6B ZB MBT".split(); IND = ("NQ", "ES", "YM", "RTY"); MICRO = dict(NQ="MNQ", ES="MES", YM="MYM", RTY="M2K", GC="MGC"); INI = 480; FIN = 1315 - INI; HOR = (15, 30, 60, 120, 0); CUANT = (.90, .95, .99); VEN = {"Europa 02:00–09:30": (0, 450), "NY 09:30–15:00": (450, 780)}
PRECIO = [f"{a}_{b}" for a in ("precio", "eficiencia") for b in ("5m", "15m", "60m")] + ["precio_ses"]


def costo(s):
    for x in (MICRO.get(s, s), s):
        try: return friccion_rt_puntos(x, "base")
        except Exception: continue
    return np.nan


def cargar(car):
    A = {}; J = json.loads((R / "docs/data_catalog/RESOLVER.json").read_text())["instruments"]
    for s in SYM:
        z = np.load(Path(car) / f"{s}.npz"); ses = z["ses"].astype(int); bien = set(ticks.sesiones(s).query("usable").ses); q = np.array([x in bien for x in ses]); ses, P, X = ses[q], z["P"][q][:, :, INI:].astype(float), z["X"][q]; tk = J[s]["tick_size"]; m = (P[:, 1] + P[:, 2]) / 2; m = np.where(np.isfinite(m), m, P[:, 0]); m = pd.DataFrame(m).bfill(axis=1).ffill(axis=1).to_numpy() * tk
        ran = pd.Series((np.nanmax(P[:, 3], 1) - np.nanmin(P[:, 4], 1)) * tk).shift(1).rolling(20, min_periods=8).mean().to_numpy(); u = ran
        try: M = Q.cargar_con_pasado(s, ("DESC",)); a = pd.Series(M.S.atr.to_numpy(float), M.ses).reindex(ses).to_numpy(); u = np.where(np.isfinite(a), a, ran)
        except Exception: pass
        sp = np.nanmedian((P[:, 2] - P[:, 1])[:, 450:780]) * tk; c = costo(s); c = c if np.isfinite(c) else 2 * sp; A[s] = dict(ses=ses, X=X, m=m, U=u, c=c, spread=sp, nom=[str(x) for x in z["nombres"]], hay=np.isfinite(P[:, 0]))
    return A


def umbrales(X, q):
    """Cuantil del valor absoluto en las 20 sesiones previas (al menos 8)."""
    r = np.nanquantile(np.abs(X[:, :, ::5]), q, axis=2); return pd.DataFrame(r).shift(1).rolling(20, min_periods=8).mean().to_numpy()


def logicas(X, nom, u, med):
    """Dirección por minuto. `f(a)`: signo si supera su umbral, 0 si no. Cada regla se mira en los dos sentidos con el signo del resultado."""
    i = {n: k for k, n in enumerate(nom)}; v = lambda a: X[:, i[a]]; g = lambda a: np.where(np.abs(v(a)) > u[:, i[a], None], np.sign(v(a)), 0); alto = lambda a: v(a) > u[:, i[a], None]; sg = lambda a: np.sign(v(a)); q = lambda c, d: np.where(c, d, 0); quieto = lambda a: np.abs(v(a)) < med[:, i[a], None]
    return {
        "absorción en el extremo, 15m": g("absorcion_15m"), "absorción en el extremo, 60m": g("absorcion_60m"),
        "mucho agresor y el precio no responde": q(sg("precio_15m") != sg("flujo_15m"), -g("flujo_15m")),
        "precio se mueve más que su flujo": g("no_explicado_15m"), "precio de una hora sin flujo detrás": g("no_explicado_60m"),
        "grandes contra chicas, 15m": g("grandes_menos_chicas_15m"), "grandes contra chicas, 60m": g("grandes_menos_chicas_60m"),
        "barridas a un lado, 5m": g("barridas_5m"), "barridas a un lado, 15m": g("barridas_15m"), "puntas corridas a un lado": g("puntas_15m"), "libro contra el agresor": q(sg("puntas_15m") != sg("flujo_15m"), g("puntas_15m")),
        "clímax: ráfaga con salto": q(alto("u_intensidad"), sg("precio_5m")) * (np.abs(v("precio_5m")) > med[:, i["precio_5m"], None]), "flujo tóxico": q(alto("u_toxicidad"), sg("flujo_60m")),
        "más barato moverlo de un lado": g("impacto_asimetrico_60m"), "atrapados: flujo de una hora y giro del precio": q((sg("flujo_60m") != sg("precio_15m")) & (np.abs(v("precio_15m")) > med[:, i["precio_15m"], None]), -g("flujo_60m")),
        "divergencia de flujo y precio": g("divergencia_60m"), "acumulan sin mover": q(quieto("eficiencia_60m"), g("grandes_60m")), "flujo de una hora sin recorrido": q(quieto("precio_60m"), g("flujo_60m")),
        "orden grande partida (signo persistente)": q(alto("u_persistencia_signo"), sg("flujo_15m")), "órdenes más grandes que lo normal": q(alto("u_tamano_orden"), sg("grandes_15m")),
        "retroceso absorbido a favor del flujo del día": q((sg("precio_15m") != sg("flujo_ses")) & (sg("absorcion_15m") == sg("flujo_ses")), g("flujo_ses")), "lejos del precio más operado y absorbido": q(sg("absorcion_15m") != sg("lejos_del_poc"), -g("lejos_del_poc")),
        "cuesta más moverlo y hay flujo": q(alto("u_impacto"), sg("flujo_15m")), "CONTROL precio 15m": g("precio_15m"), "CONTROL precio 60m": g("precio_60m"), "CONTROL eficiencia 60m": g("eficiencia_60m")}


@nb.njit(cache=True)
def operar(S, r, c, a, b, h, tope):
    """Primera señal libre y sin superponer: suma bruta por sesión y cantidad."""
    n = S.shape[0]; G = np.zeros(n); K = np.zeros(n); C = np.zeros(n)
    for d in range(n):
        m = a; k = 0
        while m < b and k < tope:
            s = S[d, m]
            if s != 0 and np.isfinite(r[d, m]) and np.isfinite(c[d]): G[d] += s * r[d, m]; C[d] += c[d]; K[d] += 1; k += 1; m += h if h > 0 else 10 ** 6
            else: m += 1
    return G, K, C


GLOB = {}


def medir(perm):
    """Por celda (lógica, umbral, ventana, salida) y grupo: bruto por sesión sumado sobre los mercados."""
    A, dias, L, F = GLOB["A"], GLOB["dias"], GLOB["L"], {}
    for s, a in A.items():
        pos = np.searchsorted(dias, a["ses"]); ori = np.full(len(dias), -1); ori[pos] = np.arange(len(pos)); fu = np.arange(len(pos)) if perm is None else ori[perm[pos]]; ok = fu >= 0; X = np.where(ok[:, None, None], a["X"][np.maximum(fu, 0)], np.nan)
        for q in CUANT:
            u = a["u"][q][np.maximum(fu, 0)]
            with np.errstate(invalid="ignore"): W = logicas(X, a["nom"], u, a["med"][np.maximum(fu, 0)])
            for n, S in W.items():
                S = (np.nan_to_num(S) * a["hay"]).astype(np.int8)
                for v, (x, y) in VEN.items():
                    for h in HOR: G, K, C = operar(S, a["r"][h], a["cu"], x, y, h, 99); F.setdefault((n, q, v, h), {})[s] = (pos, G, K, C)
    return F


def resumen(F, sub=None, mitad=None):
    dias = GLOB["dias"]; Z = {}
    for c, m in F.items():
        g = np.zeros(len(dias)); k = np.zeros(len(dias)); co = np.zeros(len(dias))
        for s, (p, G, K, C) in m.items():
            if sub is None or s in sub: g[p] += G; k[p] += K; co[p] += C
        if mitad is not None: q = (np.arange(len(dias)) < len(dias) // 2) == (mitad == 0); g, k, co = g * q, k * q, co * q
        n = k.sum(); Z[c] = (g.sum() / max(n, 1), g.sum() / max(np.sqrt((g ** 2).sum()), 1e-12), co.sum() / max(n, 1), n)
    return pd.DataFrame(Z, index=["bruto", "t", "costo", "n"]).T


def _placebo(semilla):
    F = medir(np.random.default_rng(semilla).permutation(len(GLOB["dias"]))); return {g: (lambda z: z.t.where(z.n >= 60, 0).to_numpy())(resumen(F, sub)) for g, sub in GRUPOS.items()}


GRUPOS = {"los diez": None, "índices": IND, "los otros seis": tuple(s for s in SYM if s not in IND)}


def preparar(car):
    A = cargar(car); GLOB["dias"] = np.unique(np.concatenate([a["ses"] for a in A.values()])); GLOB["A"] = A; GLOB["L"] = None
    for a in A.values():
        a["u"] = {q: umbrales(a["X"], q) for q in CUANT}; a["med"] = umbrales(a["X"], .5); m = a["m"]; T = m.shape[1]; j = np.arange(T); a["cu"] = a["c"] / a["U"]; a["r"] = {}
        for h in HOR: sal = np.minimum(j + h, FIN) if h else np.full(T, FIN); a["r"][h] = np.where(j < FIN - 14, (m[:, sal] - m) / a["U"][:, None], np.nan)
    return A


if __name__ == "__main__":
    A = preparar(sys.argv[1]); B = int(sys.argv[2]) if len(sys.argv) > 2 else 40; pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 60)
    print("mercados:", {s: (len(a["ses"]), f"costo {np.nanmedian(a['cu']):.4f} ATR", f"spread {a['spread'] / a['c']:.2f} del costo") for s, a in A.items()}, "| días", len(GLOB["dias"])); F = medir(None); Z = {g: resumen(F, sub) for g, sub in GRUPOS.items()}
    with ProcessPoolExecutor(4) as p: W = list(p.map(_placebo, range(B)))
    for g, z in Z.items():
        ok = z.n >= 60; mx = np.array([np.abs(w[g]).max() for w in W]); x = z[ok].copy(); pb = np.mean([(np.abs(w[g][ok.to_numpy()]) > 1.96).mean() for w in W]); x["t1"], x["t2"] = (resumen(F, GRUPOS[g], h).t.reindex(x.index) for h in (0, 1)); x["p_del_mejor"] = [np.mean(mx >= abs(t)) for t in x.t]; x["neto"] = x.bruto.abs() - x.costo
        print(f"\n=== {g}: celdas {len(x)} | |t|>1,96: {(x.t.abs() > 1.96).mean():.1%} contra placebo {pb:.1%} | mejor |t| {x.t.abs().max():.2f}, listón 5 % {np.quantile(mx, .95):.2f}, mediana del azar {np.median(mx):.2f} | pagan el costo {(x.neto > 0).mean():.0%}, y con |t|>2 y mitades iguales {((x.neto > 0) & (x.t.abs() > 2) & (np.sign(x.t1) == np.sign(x.t2))).sum()}")
        x.index.names = ["logica", "umbral", "ventana", "salida"]; x = x.reset_index(); x["signo"] = np.where(x.t > 0, "a favor", "al revés"); print(x.reindex(x.t.abs().sort_values(ascending=False).index).head(14).round(3).to_string(index=False)); b = x[(x.neto > 0) & (np.sign(x.t1) == np.sign(x.t2))]; print("-- netas y con el mismo signo en las dos mitades"); print(b.reindex(b.t.abs().sort_values(ascending=False).index).head(10).round(3).to_string(index=False))
