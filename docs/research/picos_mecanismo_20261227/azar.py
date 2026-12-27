"""Azar: mezcla el estado «trabado» entre días por bloques y repite la elección completa. Uso: azar.py <salida de sistema.py>."""
# K68: no aplica — usa operaciones ya calculadas.
import sys, itertools
from multiprocessing import Pool
import numpy as np, pandas as pd
CEL = list(itertools.product((.25, .33, .5), (.5, .33), (.5, .33))); KS = ("n0.3", "n0.5", "n0.75", "n9.0")


def cargar(f):
    T = pd.read_parquet(f).dropna(subset=["n0.5"]); T = T[~T.sym.isin(("NKD", "ZN", "ZB")) & T.h.between(0, 8)].sort_values(["sym", "dia", "h"]).reset_index(drop=True); u, di = np.unique(T.dia, return_inverse=True); sd = (T.sym.ne(T.sym.shift()) | T.dia.ne(T.dia.shift())).cumsum().to_numpy() - 1; return T, di, sd, np.flatnonzero(np.r_[True, np.diff(sd) > 0]), len(u)


def mejor(tr, imp):
    """t de la suma diaria de cada celda y stop; devuelve la mejor, la media y la celda central."""
    z = []
    for a, m, p in CEL:
        k = np.flatnonzero((tr[SD] <= a) & (MO >= 1 - m) & (AM >= 1 - p) & imp); k = k[np.r_[True, np.diff(SD[k]) > 0]] if len(k) else k
        for V in VS: s = np.bincount(DI[k], V[k], ND); z.append(s.sum() / np.sqrt((s ** 2).sum()))
    return max(z), np.mean(z)


def vuelta(i):
    rg = np.random.default_rng(i); tr = np.empty_like(TR)
    for a, b in LIM:
        x = TR[a:b]; w = np.arange(0, b - a, 20); o = rg.permutation(len(w)); tr[a:b] = np.concatenate([x[w[j]:w[j] + 20] for j in o])
    return mejor(tr, TODO)


if __name__ == "__main__":
    T, DI, SD, PRI, ND = cargar(sys.argv[1]); MO, AM = T.mov.to_numpy(), T.amp.to_numpy(); VS = [np.nan_to_num(T[k].to_numpy(float)) for k in KS]; TR = T.trabp.to_numpy()[PRI]; sy = T.sym.to_numpy()[PRI]; c = np.flatnonzero(np.r_[True, sy[1:] != sy[:-1]]); LIM = list(zip(c, np.r_[c[1:], len(sy)])); TODO = np.ones(len(T), bool); r = mejor(TR, TODO)
    with Pool(4) as p: A = np.array(p.map(vuelta, range(400), 10))
    print(f"mejor t real {r[0]:.2f}; al azar mediana {np.median(A[:, 0]):.2f}, 95 % {np.quantile(A[:, 0], .95):.2f}; p {(1 + (A[:, 0] >= r[0]).sum()) / 401:.4f} | promedio de las 48: {r[1]:.2f}; al azar {np.median(A[:, 1]):.2f}, p {(1 + (A[:, 1] >= r[1]).sum()) / 401:.4f}")
