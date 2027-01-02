"""¿Las causas de T ya capturan que el precio esté en el vacío? Uso: solape.py <matrices> <carpeta local de operaciones>."""
# K68: ajusta — diferencias de precio dentro de la misma sesión.
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent)); import entrada as E
B, X = E.B, E.X

if __name__ == "__main__":
    M = B.Mkt("NQ", Path(sys.argv[1])); V = np.asarray(M.V, float); P = (np.asarray(M.H, float) + M.L + M.C) / 3; todo = np.arange(len(M.ses)); ok = np.ones(len(todo), bool); Q = pd.read_pickle(Path(sys.argv[2]) / "MEJORAR.pkl")
    pd.set_option("display.width", 200)
    for r in ("T", "R", "Z"):
        T = Q[(Q.regla == r) & (Q.mercado == "NQ")]; i = np.searchsorted(M.ses, T.fecha); q = i < len(M.ses); T, i = T[q], i[q]; q = (M.ses[i] == T.fecha.to_numpy()) & M.ok[i]; T, i = T[q], i[q]; h = T.m.to_numpy(); s = np.zeros(len(T))
        for x in np.unique(h):
            if x > B.M0 + 60: v = np.flatnonzero(h == x); s[v] = X.tercio(E.cerca(M, P, V, todo, int(x))[1], ok)[i[v]]
        T = T.assign(s=s, neto=T.R - T.costoR); print(f"\n{r}: minutos de entrada {np.percentile(h, [5, 50, 95])}, puntaje {T.puntaje.value_counts().sort_index().to_dict()}")
        c = np.where(T.puntaje >= 7, "7 o más", "menos de 7"); print(T.groupby([c, "s"]).neto.agg(["size", "mean"]).unstack().round(3).to_string()); z = T[T.puntaje >= 7]; print("7 o más, desde 2020:", z[z.fecha >= 20200101].groupby("s").neto.agg(["size", "mean"]).round(3).T.to_dict())
        print("correlación de vacío con el puntaje", round(float(np.corrcoef(-T.s, T.puntaje)[0, 1]), 2))
