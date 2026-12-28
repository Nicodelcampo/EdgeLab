"""Diagnóstico, no elección: vecinas de «aceptado al mediodía en índices» y volumen contra rango en «ayer». Uso: vecinas.py <matrices>."""
# K68: ajusta — mismas matrices que medir.py.
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent)); import medir as X
B = X.B; HORAS, BANDAS = (660, 690, 720, 750, 780, 840), (.05, .10, .15, .20); IND = ("ES", "NQ", "YM", "RTY", "EMD", "NKD")


def vecinas(x):
    sym, d = x; M = B.Mkt(sym, d); L = []; V = np.asarray(M.V, float)
    for h in HORAS:
        w = slice(0, h - B.M0); D = (M.p(h) - M.ayer(M.p(960))) / M.u; hi, lo = M.rango(B.M0, h); R = (hi - lo) / M.u; tot = V[:, w].sum(1); C = (np.asarray(M.H[:, w], float) + M.L[:, w] + M.C[:, w]) / 3; q = (np.abs(D) > .3) & (tot > 0) & np.isfinite(R)
        with np.errstate(all="ignore"): vr = tot / M.ventana(np.where(tot > 0, tot, np.nan), 20, "median", 10)
        q &= np.isfinite(vr); f = np.flatnonzero(q); zv, zr = X.tercio(vr, q)[f], X.tercio(R, q)[f]; T = B.operar(M, f, h + 1, 955, np.sign(D[f]), 1.0); j = np.searchsorted(M.ses[f], T.fecha)
        for a in BANDAS:
            k = np.abs(C - M.p(h)[:, None]) <= a * M.u[:, None]; A = (V[:, w] * k).sum(1) / np.maximum(tot, 1); A0 = k.sum(1) / np.isfinite(C).sum(1); z, z0 = X.tercio(A, q)[f], X.tercio(A0, q)[f]
            L.append(pd.DataFrame(dict(sym=sym, fecha=T.fecha, lado=T.lado, h=h, a=a, b=T.bruto, c=T.costo, si=((zv > 0) & (z > 0))[j], gem=((zr > 0) & (z0 > 0))[j])))
    return pd.concat(L)


if __name__ == "__main__":
    d = Path(sys.argv[1]); pd.set_option("display.width", 220)
    with Pool(4) as p: T = pd.concat(p.map(vecinas, [(s, d) for s in IND], chunksize=1)); Y = pd.concat(p.map(X.mercado, [(s, d) for s in B.TODOS], chunksize=1))
    T["n"], T["y"] = T.b - T.c, T.fecha // 10000; S = T[T.si]; F = []
    for (h, a), g in S.groupby(["h", "a"]): r = g[g.y >= 2020]; F.append(dict(hora=f"{h // 60}:{h % 60:02d}", banda=a, n=len(g), bruto=g.b.mean(), t=B.t_dia(g.b, g.fecha), neto=g.n.mean(), gemela=T[(T.h == h) & (T.a == a) & T.gem].b.mean(), pre20=g[g.y < 2020].n.mean(), de20=r.n.mean(), t20=B.t_dia(r.n, r.fecha)))
    F = pd.DataFrame(F); print(F.round(3).to_string(index=False)); print("ganan neto", int((F.neto > 0).sum()), "de", len(F), "| superan a la gemela", int((F.bruto > F.gemela).sum()), "| ganan neto desde 2020", int((F.de20 > 0).sum()))
    o = S[(S.h == 720) & (S.a == .10)]; print("\ncelda original: compra", o[o.lado > 0].n.agg(["size", "mean"]).round(3).tolist(), "venta", o[o.lado < 0].n.agg(["size", "mean"]).round(3).tolist()); print(o.groupby("y").n.agg(["size", "mean"]).round(3).T.to_string()); print(o.groupby("sym").n.agg(["size", "mean"]).round(3).T.to_string()); q = o.groupby("fecha").n.sum().sort_values(); print("sin sus 5 mejores días", round((q.sum() - q.tail(5).sum()) / len(o), 3), "| días", len(q), "| desde 2020 sin sus 5 mejores", round((lambda z: (z.sum() - z.tail(5).sum()) / (o.y >= 2020).sum())(q[q.index >= 20200101]), 3))
    Z = Y[(Y.ven == "ayer") & (Y.sal == "cierre")]; print("\nayer, ir en contra, bruto (t), n: volumen por fila, rango por columna (−1 bajo, 0 medio, 1 alto)"); print(Z.groupby(["V", "V0"]).apply(lambda g: f"{-g.b.mean():+.3f} ({-B.t_dia(g.b, g.fecha):+.1f}) {len(g)}").unstack().to_string())
