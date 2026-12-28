"""Desarma «ayer con volumen y rango altos se devuelve». Diagnóstico. Uso: ayer.py <matrices>."""
# K68: ajusta — mismas matrices que medir.py.
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent)); import medir as X
B = X.B


def alto(x, q, c):
    s = np.zeros(len(x), bool); y = pd.Series(x[q]); s[np.flatnonzero(q)] = y > y.rolling(120, min_periods=60).quantile(c).shift(1); return s


def uno(x):
    sym, d = x; M = B.Mkt(sym, d); D, Z = X.rasgos(M, "ayer"); L = []; rel = M.u / M.p(570); ag = pd.Series(rel).rolling(250, min_periods=120).rank(pct=True).to_numpy()
    for m in (.3, .5, .65, .8):
        q = (np.abs(D) > m) & np.isfinite(Z["V"]) & np.isfinite(Z["V0"]); f = np.flatnonzero(q); T = B.operar(M, f, 571, 955, -np.sign(D[f]), 1.0); j = np.searchsorted(M.ses[f], T.fecha)
        for c in (.60, 2 / 3, .73, .80): L.append(pd.DataFrame(dict(sym=sym, fecha=T.fecha, lado=T.lado, m=m, c=round(c, 2), b=T.bruto, k=T.costo, ag=ag[f][j], v=alto(Z["V"], q, c)[f][j], r=alto(Z["V0"], q, c)[f][j])))
    return pd.concat(L)


def f(g, nombre): n = g.b - g.k; q = n.groupby(g.fecha).sum().sort_values(); return dict(corte=nombre, n=len(g), dias=len(q), bruto=g.b.mean(), t_b=B.t_dia(g.b, g.fecha), neto=n.mean(), t_n=B.t_dia(n, g.fecha), sin5=(q.sum() - q.tail(5).sum()) / len(g))


if __name__ == "__main__":
    d = Path(sys.argv[1]); pd.set_option("display.width", 200)
    with Pool(4) as p: T = pd.concat(p.map(uno, [(s, d) for s in B.TODOS], chunksize=1), ignore_index=True)
    T["y"] = T.fecha // 10000; J = T.v & T.r; print("== vecinas"); print(pd.DataFrame([f(g, f"mov {m} tercio {c}") | dict(de20=(g.b - g.k)[g.y >= 2020].mean(), solo_rango=T[(T.m == m) & (T.c == c) & T.r & ~T.v].b.mean(), solo_vol=T[(T.m == m) & (T.c == c) & T.v & ~T.r].b.mean()) for (m, c), g in T[J].groupby(["m", "c"])]).round(3).to_string(index=False))
    P = T[J & (T.m == .5) & (T.c == .67)]; F = [f(P, "original")] + [f(P[P.y.between(a, b)], f"{a}-{b}") for a, b in ((2006, 2009), (2010, 2014), (2015, 2019), (2020, 2026))] + [f(P[P.sym.isin(s)], n) for n, s in X.GR.items() if n != "todos"] + [f(P[P.sym.isin(s) & (P.y >= 2020)], n + " 2020+") for n, s in X.GR.items() if n != "todos"]
    F += [f(P[P.lado > 0], "cayó: compra"), f(P[P.lado < 0], "subió: vende"), f(P[P.ag > .7], "agitado (30 % más alto)"), f(P[P.ag <= .7], "no agitado"), f(P[(P.ag <= .7) & (P.y >= 2020)], "no agitado 2020+"), f(P[(P.ag <= .7) & ~P.sym.isin(X.GR["índices"])], "no agitado, sin índices")]; print("\n== desarme"); print(pd.DataFrame(F).round(3).to_string(index=False))
