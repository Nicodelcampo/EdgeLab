"""Flujos de caja por mes de cada cuenta, sacados de los dos `rotacion.py` ya calibrados, sobre los mismos caminos de fechas.
Uso: INTA=<temporal con props.npz y series.pkl> python flujos.py <universo> <nivel,...> [negado]
universo: todo | tramos_a | tramos_b | sin2526. Salida: <INTA>/F_<universo>_<nivel>[_neg].npz con [arranque, fin, camino, dato].
Truco: sin reinversión, una cuenta con reserva para `a` pruebas hace lo mismo que una sin tope hasta que quiere comprar la prueba a+1. Se corre
una sola vez sin tope y `plan.py` la congela ahí. Cortar los días en `fin` equivale a mirar la cuenta ese día (el motor no usa días posteriores)."""
import importlib.util
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

A = Path(__file__).resolve().parent; R = A.parent; ROOT = A.parents[2]; T0 = Path(os.environ["INTA"]); sys.path.insert(0, str(ROOT))
from edgelab.holdout import a5_bloque  # noqa: E402


def trae(nombre, ruta):
    e = importlib.util.spec_from_file_location(nombre, ruta); m = importlib.util.module_from_spec(e); sys.modules[nombre] = m; e.loader.exec_module(m); return m


L = trae("rot_lucid", R / "canon_props_intradia_20261225/rotacion.py"); S = trae("rot_swing", R / "canon_swing_20261225/rotacion.py")
N, PASOS = 1000, 26                       # 26 pasos de 4 semanas = 104 semanas
desc = lambda x: a5_bloque(int(x)) == "DESC"
ent = lambda f: np.array([int(str(x).replace("-", "")) for x in f])


def series():
    """Todo por día corrido. mu: media por día (con los días sin operar) de TODA la muestra DESC de cada serie: fija el nivel, no lo fija el tramo común."""
    z = np.load(T0 / "props.npz"); b = pd.read_pickle(T0 / "series.pkl"); c = b["c"].copy(); c.index = ent(c.index); cal = c.index; o = {}
    def pon(n, g, l, esc=1.0):
        g, l = g * esc, l * esc; o[n] = (g.reindex(cal).fillna(0.0).to_numpy(), l.reindex(cal).fillna(0.0).to_numpy(), g.mean())
    u = pd.DataFrame({k: z[k] for k in z.files if k != "cal"}, index=z["cal"])
    pon("LUCID", u.T_p + u.R_p + u.Z_p, u.T_lo + u.R_lo + u.Z_lo)
    d = pd.read_csv(R / "canasta_correlacion_20261120/SERIES_DIARIAS_R.csv.gz", index_col=0)[["T", "R", "ZB"]]; d.index = ent(d.index); d = d[[desc(x) for x in d.index]] * [1, .5, .5]
    f = u[u.index > d.index.max()]; esc = {}
    for a, k in zip("TRZ", d.columns):
        i = d.index.intersection(u.index); x, y = u.loc[i, a + "_p"], d.loc[i, k]; m = (x * y > 0) & (y.abs() > .1) & (i > 20240000); esc[k] = float((x[m] / y[m]).median())
    d = pd.concat([d, pd.DataFrame({k: f[a + "_p"] / esc[k] for a, k in zip("TRZ", d.columns)})]); g = d.sum(axis=1); pon("FTMO", g, d.clip(upper=0).sum(axis=1), 1 / (g.std() * 252 ** .5))
    pon("COMBO", c.COMBO, c.COMBO_min, 1 / (c.COMBO.std() * 365 ** .5))
    i = b["e"].IBS_FUT; pon("IBS", i, i, 1 / (i.std() * 252 ** .5))
    t = pd.read_csv(R / "curvas_top15_20261224/TEMPORADA_INTL4_DESC_REP.csv", usecols=["fecha", "GER40", "FRA40", "JP225", "AUS200"]).set_index("fecha"); t = t[np.array([desc(x) for x in t.index]) & (t.index >= 20160101)].fillna(0.).sum(axis=1) / 4
    pon("TEMP", t, t, 1 / (t.std() * 252 ** .5)); return cal, o, .002 * .885 / (c.COMBO.std() * 365 ** .5)


def nivelar(g, l, mu, f, w):
    """Resta lo mismo en cada día operado (como `nivel` en los motores) hasta que la media de los días SORTEADOS (pesos w) sea f x mu."""
    a = (g != 0) | (l != 0); r = ((w * g).sum() - f * mu * w.sum()) / (w * a).sum(); G = np.where(a, g - r, 0.0); return G, np.minimum(np.where(a, np.minimum(l - r, 0.0), 0.0), np.minimum(G, 0.0))


def caminos(cal, uni, semilla):
    """[camino, día corrido]: índices en bloques de 14 días seguidos dentro de un mismo tramo DESC."""
    d = pd.to_datetime(pd.Series(cal).astype(str)); n = d.diff().dt.days.fillna(1).to_numpy(); tr = np.cumsum(n > 5); ok = np.array([i for i in range(len(cal) - 13) if (d[i + 13] - d[i]).days == 13])
    if uni == "tramos_a": ok = ok[tr[ok] % 2 == 0]
    if uni == "tramos_b": ok = ok[tr[ok] % 2 == 1]
    if uni == "sin2526": ok = ok[cal[ok + 13] < 20250101]
    r = np.random.default_rng(semilla); J = (ok[r.integers(0, len(ok), (N, 52))][:, :, None] + np.arange(14)).reshape(N, -1); hab = d.dt.dayofweek.to_numpy() < 5
    H = np.stack([j[hab[j]] for j in J]); assert H.shape == (N, 520); return J, H, len(ok)


PLAN_L = L.lflex(3000, 2000, 1200, 150, 2000, 1.0, cons_e=.5, dmin=2)               # precio 1: R[10] cuenta compras
M = 1e6                                                                              # precio en unidades enormes: separa devolución de cuota y ganancia
HYRO = dict(saldo=1.0, precio=M, obj1=.10, obj2=0, dia=.04, total=.08, movil=0, min_dias=3, devuelve=1, tope_dia=.4, consist=S.INF, r_max=.05, r_cada=1, reparto=.8)
FTMO = dict(saldo=1.0, precio=M, obj1=.10, obj2=0, dia=.03, total=.10, movil=1, min_dias=0, devuelve=0, tope_dia=S.INF, consist=.5, r_max=S.INF, r_cada=10, reparto=.9)
SEM = {}; UN = np.random.default_rng(9).random((N, 400))


def lucid(g, l, H, k, bolsa, neg):
    x = L.rotar(H, np.stack([g, g]), np.stack([l, l]), np.stack([PLAN_L] * k), np.zeros(k, np.int64), np.ones(k), np.ones(k), float(bolsa), 0.0, 1, 10, 10, 0, 1e18, 0, 0.0, 0.0, neg, -1, 10, 0)
    return np.stack([x[:, 1] + x[:, 10], x[:, 3], x[:, 8], np.zeros(len(x))], 1)      # cobrado sin cuota devuelta, compras, cortes, devueltas


def swing(g, l, n, q, v, plano, compras, neg, hab):
    T = g.shape[1]; SEM.setdefault(T, S.semillas(T))
    x = S.rotar(g[None].copy(), l[None].copy(), np.zeros(n, np.int64), S.reglas(q)[None], np.array([v]), np.array([v]), np.array([.01]), np.array([plano]), compras * M, 0, 0, 0, 0.0, int(n > 1), 2, 3 if hab else 2, neg, 0, UN, SEM[T], 21 if hab else 30)
    dev = np.round(x[:, 8] / M); return np.stack([x[:, 8] - dev * M, x[:, 3], np.zeros(len(x)), dev], 1)


def corre(uni, f, neg=0.0, semilla=5):
    cal, o, plano = series(); J, H, nb = caminos(cal, uni, semilla); t = time.time(); wj, wh = (np.bincount(q.ravel(), minlength=len(cal)).astype(float) for q in (J, H)); Z = {k: nivelar(*v, f, wj if k == 'COMBO' else wh) for k, v in o.items()}
    a = np.zeros((PASOS, PASOS + 1, N, 4), np.float32); b = a.copy(); g, l = Z["LUCID"]
    for s in range(PASOS):
        for e in range(s + 1, PASOS + 1): a[s, e] = lucid(g, l, H[:, 20 * s:20 * e], 1, 1e9, neg)
    l10 = np.zeros((PASOS + 1, N, 4), np.float32); fx = {}
    for e in range(1, PASOS + 1): l10[e] = lucid(g, l, H[:, :20 * e], 10, 51, neg)    # 5.000 USD a 97,60
    print("Lucid", round(time.time() - t), "s", flush=True); g, l = Z["COMBO"]; g, l = g[J], l[J]
    for s in range(PASOS):
        for e in range(s + 1, PASOS + 1): b[s, e] = swing(g[:, 28 * s:28 * e], l[:, 28 * s:28 * e], 1, HYRO, .12, plano, 900, neg, False)
    print("Hyro", round(time.time() - t), "s", flush=True); g, l = Z["FTMO"]; g, l = g[H], l[H]
    for c in (1, 2, 3, 4, 5, 8):
        w = np.zeros((PASOS + 1, N, 4), np.float32)
        for e in range(1, PASOS + 1): w[e] = swing(g[:, :20 * e], l[:, :20 * e], min(3, c) if c > 2 else 1, FTMO, .15, 0.0, c, neg, True)
        fx[f"ftmo{c}"] = w
    p = (Z["COMBO"][0] + (Z["IBS"][0] + Z["TEMP"][0])) / 3 ** .5 * .15                 # un tercio del riesgo cada una, 15 % anual
    p = p * .15 / (p.std() * 365 ** .5); w = np.cumprod(1 + p[J], axis=1)[:, 27::28]; w = np.c_[np.ones(N), w].T.astype(np.float32); com = np.corrcoef(np.stack([Z[k][0] for k in ("LUCID", "FTMO", "COMBO", "IBS", "TEMP")])).round(2)
    nom = T0 / f"F_{uni}_{f}{'_neg' if neg else ''}.npz"; np.savez(nom, lucid=a, hyro=b, l10=l10, propio=w, **fx); print(nom.name, "bloques", nb, "corr", com[0].tolist(), com[2].tolist(), "vol propia", round(float(p.std() * 365 ** .5), 3), round(time.time() - t), "s", flush=True)


if __name__ == "__main__":
    for v in sys.argv[2].split(","): corre(sys.argv[1], float(v), float(sys.argv[3]) if len(sys.argv) > 3 else 0.0)
