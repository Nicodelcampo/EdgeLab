"""T y ORB_NQ, ¿ganan sólo cuando otra regla del grupo ya está abierta para el mismo lado? Lectura única y conjunta de REP y HOLDOUT. Uso: leer.py ensayo|chances|leer CARPETA_LOCAL (los dos primeros, sólo DESC; el último, una vez).

Unidad: la operación, en rangos medios de 20 días y neta. K68: excluye — la sesión de un empalme y la siguiente. RECORRIDO: sólo mira si la otra operación está abierta en la apertura del minuto de entrada. Las operaciones quedan en la carpeta local: T es de un producto con licencia. Nada desde el 2026-10-01."""
from __future__ import annotations

import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path[:0] = [str(ROOT), *(str(DIR.parent / c) for c in ("grupo_rupturas_20261228", "mejorar_todas_20261227", "combinaciones_intradia_20261227"))]
import operaciones as OP  # noqa: E402
import senales_rq5_es5n as RQ  # noqa: E402
from puntaje import INDICES, condiciones, panel, reloj, t_dia  # noqa: E402

from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import en_cuenta as E, estrategias as X, fichas as F, regla_fija as RF, senales as S, variantes as V  # noqa: E402

FAMILIA, CID, NUEVOS = "RUPTURAS_ACOMPANADAS", "RUPTURAS_ACOMPANADAS::rep_holdout_a5_20261228", ("REP", "HOLDOUT")


def plan() -> dict[str, Any]: return json.loads((DIR / "PLAN.json").read_text(encoding="utf-8"))


def limpiar(o: pd.DataFrame, M: S.Mercado) -> pd.DataFrame:
    """Lo mismo que `operaciones.limpiar`, con los bloques que pide M; las de otros bloques se descartan sin mirarlas."""
    e = M.empalme.copy(); e[1:] |= M.empalme[:-1]; bien = set(M.ses[M.pedidas() & ~e].tolist()); ses = lambda t: (t + pd.Timedelta(hours=6)).dt.strftime("%Y%m%d").astype(int); o["fecha"], o["sale"] = ses(o.t_in), ses(o.t_out); return o[o.fecha.isin(bien) & o.sale.isin(bien)].reset_index(drop=True)


def generar(a: tuple[str, tuple[str, ...]]) -> pd.DataFrame:
    """Las operaciones de una regla con su propio código, en los bloques pedidos."""
    n, bl = a; M = S.cargar_con_pasado("NQ", bl); OP.limpiar = lambda o, sym: limpiar(o, M)
    if n == "T": o = next(iter(OP.modulos(["T"], "2010-01-01")))[1]
    elif n == "SOM": o = OP.som("2006-01-01")
    elif n == "FRANKLIN": o = OP.franklin("NQ", "2006-01-01")
    elif n == "RQ5": o = limpiar(RQ.resolver(M, RQ.rq5("NQ")), M)
    else:
        o = F.operar(M, F.completar(X.catalogo()["ORB_NQ"]["ficha"]), detalle=True); o = o[o.clase == "EVENTO"].reset_index(drop=True); d = pd.to_datetime(o.fecha.astype(str)); h = lambda m: d + pd.to_timedelta(m, "m"); return pd.DataFrame(dict(t_in=h(o.m_ent), t_out=h(o.m_sal), lado=o.lado, precio=o.p_ent, bruto=o.bruto * o.riesgo_pts, fecha=o.fecha, sale=o.fecha))
    return o[o.fecha == o.sale].reset_index(drop=True) if n in ("SOM", "FRANKLIN") else o


def tablas(bl: tuple[str, ...]) -> tuple[S.Mercado, dict[str, pd.DataFrame]]:
    """Una tabla por regla, como en `optimizar_intradia_20261228/base.py` pero sin el control que sólo admite DESC; el minuto de entrada se exige acá."""
    P = plan(); L = P["companeras"]
    with ProcessPoolExecutor(3) as ex: G = dict(zip(L, ex.map(generar, [(n, bl) for n in L])))
    with ThreadPoolExecutor(2) as ex: MM = dict(zip(INDICES, ex.map(lambda s: S.cargar_con_pasado(s, bl), INDICES)))
    M = MM["NQ"]; assert M.ses.max() < 20261001; Q = {s: panel(m) for s, m in MM.items()}; q = Q["NQ"]; hoy = q["C"][:, 960 - S.M0 - 1]; k = hoy[np.isfinite(hoy) & M.pedidas()][-1] / P["precio_hoy"]; c = E.contrato("NQ"); ad = costos.friccion_rt_usd(c, "adverso") / costos.friccion_rt_usd(c, "base"); T = {}
    for n, o in G.items():
        o = o if n == "ORB_NQ" else reloj(o, M).reset_index(drop=True); x = condiciones(o, "NQ", MM, Q); i = q["fila"].reindex(o.fecha).to_numpy().astype(int); m0 = x.m.to_numpy(int) - S.M0; y = o.t_out.dt.hour.to_numpy() * 60 + o.t_out.dt.minute.to_numpy()
        t = pd.DataFrame(dict(fecha=o.fecha, i=i, m0=m0, y0=np.where(o.fecha == o.sale, np.minimum(np.where(y >= 1080, y - 1440, y) - S.M0, S.COLUMNAS_MIN - 1), -1), lado=o.lado.astype(float), e=np.where(np.isfinite(o.precio), o.precio, q["C"][i, m0 - 1]), a=q["ancho"][i], b=x.R, costo=x.costoR * k))
        if n == "SOM": t["y0"] = V.ubicar_salida(M, t, velas=5)
        if n == "FRANKLIN": t["y0"] = V.ubicar_salida(M, t, stop=o.riesgo.to_numpy(float))
        t = t.dropna().reset_index(drop=True); assert n == "FRANKLIN" or np.nanmean(np.abs(M.O[t.i, t.m0] - t.e) < .3) >= .95, f"{n}: minuto corrido"; T[n] = t.assign(neto=t.b - t.costo, adverso=t.b - t.costo * ad, regla=n, bloque=t.fecha.map(a5_bloque)); assert set(T[n].bloque) <= set(bl)
    return M, T


def acompanar(T: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """T y ORB_NQ con `con`: otra regla distinta entró antes, sigue abierta al abrir el minuto y va para el mismo lado."""
    F_ = []
    for n in plan()["reglas"]:
        x = T[n].copy(); con = np.zeros(len(x), bool)
        for k in plan()["companeras"]:
            if k == n: continue
            por = {f: g[["m0", "y0", "lado"]].to_numpy() for f, g in T[k].groupby("fecha")}
            for j, (f, a, l) in enumerate(x[["fecha", "m0", "lado"]].itertuples(index=False)):
                o = por.get(f)
                if o is not None and l * o[(o[:, 0] < a) & (o[:, 1] >= a), 2].sum() > 0: con[j] = True
        F_.append(x.assign(con=con))
    return pd.concat(F_, ignore_index=True)


def meses(x: pd.DataFrame) -> np.ndarray:
    """Por mes y regla: suma y cantidad de las acompañadas, y suma y cantidad de las solas."""
    m, i = np.unique(x.fecha // 100, return_inverse=True); h = x.con.to_numpy(float); n = x.neto.to_numpy(float); b = lambda w: np.bincount(i, w, len(m)); R = [(x.regla == r).to_numpy(float) for r in plan()["reglas"]]; return np.stack([b(v) for r in R for v in (n * h * r, h * r, n * (1 - h) * r, (1 - h) * r)], 1)


def cifras(s: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(neto de las acompañadas, diferencia con las solas dentro de cada regla, pesada por n1·n0/(n1+n0))."""
    s = s.reshape(*s.shape[:-1], -1, 4); a, na, b, nb = (s[..., k] for k in range(4)); w = na * nb / np.maximum(na + nb, 1); d = a / np.maximum(na, 1) - b / np.maximum(nb, 1); return a.sum(-1) / np.maximum(na.sum(-1), 1), (w * d).sum(-1) / np.maximum(w.sum(-1), 1e-9)


def probar(A: np.ndarray, veces: int, g: np.random.Generator) -> tuple[float, float, float, float]:
    m, d = cifras(A.sum(0)); M_, D_ = cifras(A[g.integers(0, len(A), (veces, len(A)))].sum(1)); p = lambda v: float(((v <= 0).sum() + 1) / (veces + 1)); return float(m), float(d), p(M_), p(D_)


def dictamen(neto: float, dif: float, p: float, p_dif: float) -> str:
    P = plan()
    if neto <= 0 or dif <= 0: return "EN_CONTRA"
    return "A_FAVOR" if p <= P["p_neto"] and p_dif <= P["p_diferencia"] else "NO_CONCLUYE"


def medir(x: pd.DataFrame) -> dict[str, Any]:
    neto, dif, p, pd_ = probar(meses(x), 5000, np.random.default_rng(11)); a, b = x[x.con], x[~x.con]; r = lambda v: round(float(v), 4)
    y = dict(ops=len(a), neto=r(neto), t=r(t_dia(a.neto, a.fecha)), p=r(p), adverso=r(a.adverso.mean()), solas_ops=len(b), solas=r(b.neto.mean()), diferencia=r(dif), p_diferencia=r(pd_), todas=r(x.neto.mean()), sin_5_mejores=r(a.neto.sort_values()[:-5].mean()), t_acompanadas_dia=r(tdia(a)), t_todas_dia=r(tdia(x))); q = dictamen(neto, dif, p, pd_); y["lectura"] = "NO_CONCLUYE" if q == "A_FAVOR" and y["adverso"] <= 0 else q; return y


def tdia(x: pd.DataFrame) -> float: d = x.neto.groupby(x.fecha).sum(); return d.mean() / d.std() * len(d) ** .5


def chances(x: pd.DataFrame, n: int) -> dict[str, Any]:
    """Con meses de DESC remuestreados al largo de la lectura: cada desenlace si la diferencia es la medida, la mitad o cero (el promedio de cada regla no cambia)."""
    A = meses(x); R: dict[str, Any] = {}; g = np.random.default_rng(5)
    for nom, e in (("medida", 1.0), ("mitad", .5), ("cero", 0.0)):
        B = A.copy()
        for k in range(0, A.shape[1], 4): s = A.sum(0)[k:k + 4]; d = s[0] / s[1] - s[2] / s[3]; q = s[1] / (s[1] + s[3]); B[:, k] -= B[:, k + 1] * (1 - q) * d * (1 - e); B[:, k + 2] += B[:, k + 3] * q * d * (1 - e)
        v = [dictamen(*probar(B[g.integers(0, len(B), n)], 400, g)) for _ in range(1500)]; R[nom] = {k: round(v.count(k) / len(v), 2) for k in ("A_FAVOR", "NO_CONCLUYE", "EN_CONTRA")}
    return R


def main(modo: str, local: Path) -> None:
    if modo in ("ensayo", "chances"):
        g = local / "ACOMP_DESC.pkl"
        if modo == "ensayo": T = tablas(("DESC",))[1]; pd.to_pickle(T, local / "ACOMP_TABLAS.pkl"); acompanar(T).to_pickle(g)
        x = pd.read_pickle(g); print(json.dumps(dict(todo=medir(x), desde_2018=medir(x[x.fecha >= 20180101]), antes=medir(x[x.fecha < 20180101])), indent=1))
        if modo == "chances": print("105 meses", chances(x, 105)); print("45 meses desde 2018", chances(x[x.fecha >= 20180101], 45)); a = x[x.con]; print("sd", a.neto.std(), "ops por mes", len(a) / x.fecha.floordiv(100).nunique())
        return
    if modo != "leer": raise SystemExit(__doc__)
    from edgelab.funnel.libro_lord import LibroLord
    from edgelab.holdout import exigir_sin_holdout_no_abierto
    from edgelab.research import holdout_ventanas as HV
    for p, h in json.loads((DIR / "SELLOS.json").read_text(encoding="utf-8")).items():
        if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h: raise SystemExit(f"cambió {p}: no se lee")
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura es una sola")
    if not RF._esta_en_registro_global(DIR / "PREREGISTRO.md", ROOT): raise SystemExit("K51: la campaña no está contada")
    P = plan(); L = LibroLord(); L.reservar(FAMILIA, DIR.name); HV.registrar_apertura_a6(FAMILIA, CID, P["desde"], P["n"], plan=HV.plan_potencia("fijo", P["efecto"], P["sd"], n=P["n"], fuente_efecto=P["fuente"]), informativa=True); exigir_sin_holdout_no_abierto([a * 10000 + m * 100 + 15 for a in range(2006, 2027) for m in range(1, 13) if a * 100 + m <= 202609], FAMILIA)
    M, T = tablas(("DESC", *NUEVOS)); pd.to_pickle(T, local / "ACOMP_TABLAS.pkl"); x = acompanar(T); f = lambda z, b: medir(z[z.bloque.isin(b)]); d = f(x, ("DESC",)); assert d["ops"] == P["desc"]["ops"] and abs(d["neto"] - P["desc"]["neto"]) < 2e-4, d; n = x[x.bloque.isin(NUEVOS)]; n.to_pickle(local / "ACOMP_LECTURA.pkl"); c = lambda v: medir(v) if v.con.sum() > 9 and (~v.con).sum() > 9 else dict(ops=int(v.con.sum()))
    R: dict[str, Any] = dict(DESC=d, NUEVOS=medir(n), REP=f(x, ("REP",)), HOLDOUT=f(x, ("HOLDOUT",)), desde_2018=c(n[n.fecha >= 20180101]), antes_2018=c(n[n.fecha < 20180101]), T_desde_2018=c(n[(n.regla == "T") & (n.fecha >= 20180101)]), ORB_NQ_desde_2018=c(n[(n.regla == "ORB_NQ") & (n.fecha >= 20180101)]), T=c(n[n.regla == "T"]), ORB_NQ=c(n[n.regla == "ORB_NQ"]))
    R["por_anio"] = {str(a): dict(ops=int(v.con.sum()), con=round(float(v.neto[v.con].mean()), 4), solas=round(float(v.neto[~v.con].mean()), 4)) for a, v in n.groupby(n.fecha // 10000)}; R["lord"] = L.resolver(FAMILIA, DIR.name, [("DIFERENCIA_POR_OPERACION", R["NUEVOS"]["p_diferencia"])])
    (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(R, ensure_ascii=False, default=float))


if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 2 else "", Path(sys.argv[-1]))
