"""Vuelta 5: más R sobre la base. Uso: mejorar.py <salida de sistema.py> <matrices>."""
# K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente.
import sys, itertools
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
import fenomeno as E, panel as G
from amplitud import ts, FAM
from elegir import corte, fila, primera
SAL = {"stop 0,2": (.2, None, 0), "stop 0,3": (.3, None, 0), "stop 0,4": (.4, None, 0), "stop 0,5": (.5, None, 0), "stop 0,75": (.75, None, 0), "sigue giros k2, stop 0,5": (.5, None, 2), "sigue giros k4, stop 0,5": (.5, None, 4), "objetivo 1, stop 0,5": (.5, 1., 0), "objetivo 1,5, stop 0,5": (.5, 1.5, 0)}
FUERA = ("NKD", "ZN", "ZB")


def salidas(a):
    s, q, d = a; q = q.sort_values("dia").reset_index(drop=True); M = G.B.Mkt(s, Path(d)); f = np.searchsorted(M.ses, q.dia); P = [np.asarray(z, float) for z in (M.O, M.H, M.L, M.C)]
    for n, (st, ob, si) in SAL.items():
        r = G.N.salir(*P, M.u, f, G.HOR[q.hora], q.g.to_numpy().astype(np.int64), G.FIN, np.full(len(q), st), np.full(len(q), np.nan if ob is None else ob), 0., si); j = np.isfinite(r[:, 0]); c = np.full(len(q), np.nan); c[j] = G.B.costo(s, r[j, 1] + G.M0, r[j, 2] + G.M0)[0]; q[n] = r[:, 0] - c / M.u[f]
    return q


if __name__ == "__main__":
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200); T = pd.read_parquet(sys.argv[1]).dropna(subset=["n0.5"]); T = T[~T.sym.isin(FUERA)].sort_values(["sym", "dia", "hora"]); T["fam"] = T.sym.map(FAM).fillna("divisas"); gg = T.groupby(["dia", "hora", "fam"]).g; T["rumbo"] = np.where(gg.transform("count") > 1, (gg.transform("sum") - T.g) * T.g / (gg.transform("count") - 1), 0.); me = (T.dia // 100).nunique(); N = T[T.h.between(0, 8)]; X = primera(corte(N, .25, .5, .33)); print("base", len(X)); L = []; ad = lambda gr, n, x, c, st=np.nan: L.append(dict(grupo=gr, caso=n, **fila(x, c, me), en_R=x[c].mean() / st))
    with Pool(4) as p: Y = pd.concat(p.map(salidas, [(s, q, sys.argv[2]) for s, q in X.groupby("sym")]), ignore_index=True)
    for n, v in SAL.items(): ad("salida", n, Y, n, v[0])
    for n, (a, b) in {"19 a 23": (0, 4), "00 a 03": (5, 8), "04 a 08": (9, 13), "09 a 13": (14, 18), "19 a 08": (0, 13), "todo, 19 a 13": (0, 18), "00 a 13": (5, 18)}.items(): ad("hora", n, primera(corte(T[T.hora.between(a, b)], .25, .5, .33)), "n0.5", .5)
    for n, v in {"base": (.25, .5, .33), "trabado 15 %": (.15, .5, .33), "movimiento 67 %": (.25, .33, .33), "movimiento 80 %": (.25, .2, .33), "amplitud 20 %": (.25, .5, .2), "movimiento 67 y amplitud 20 %": (.25, .33, .2), "trabado 33, movimiento 67, amplitud 20 %": (.33, .33, .2)}.items(): ad("exigencia", n, primera(corte(N, *v)), "n0.5", .5)
    ad("rumbo", "la familia va igual", X[X.rumbo > .3], "n0.5", .5); ad("rumbo", "la familia no acompaña", X[X.rumbo <= .3], "n0.5", .5)
    o = X.assign(pr=X.trabp - X.mov - X.amp).sort_values(["dia", "hora", "pr"])
    for k in (1, 2, 3, 5): ad("por día", f"las {k} primeras", o.groupby("dia").head(k), "n0.5", .5)
    ns = X.groupby("dia").sym.transform("count"); ad("por día", "días con 1 o 2", X[ns <= 2], "n0.5", .5); ad("por día", "días con 3 o más", X[ns >= 3], "n0.5", .5); R = pd.DataFrame(L); R.round(4).to_csv(E.AQ / "MEJORAS.csv", index=False); print(R.round(3).to_string(index=False)); Y.to_parquet(Path(sys.argv[1]).with_name("base.parquet"))
