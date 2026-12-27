"""K68: tablas de medir.py y trios.py. El proceso entero en rupturas: elegir las 20 mejores casillas de una mitad de los años y operarlas en la otra, y la casilla más simple mirada por lado, mercado y año. Uso: proceso.py R2.pkl U.pkl"""
import sys
from itertools import combinations
import numpy as np, pandas as pd
from edgelab.sdk import en_cuenta as E
from medir import INDICES
R, U = pd.read_pickle(sys.argv[1]), pd.read_pickle(sys.argv[2]); cal, orb, _ = E._orb(); sys.argv = sys.argv[:2] + ["20100101"]
import trios as T
C, Y, K, nom, nf = T.preparar(R, U); K = K.astype(np.float32); y = Y["ruptura"]; an = C // 10000; m = K.shape[1]; k = K.transpose(0, 2, 1).reshape(-1, m)
usd = np.column_stack([(U[s].bruto * U[s].usd - U[s].costo_usd).groupby(level=0).sum().reindex(C).to_numpy() for s in INDICES]); O = pd.Series(orb, cal).reindex(C)
def st(x): x = x[np.isfinite(x)]; return f"dias {len(x)} neto {x.mean():+.3f} t {x.mean() / x.std() * len(x) ** .5:+.2f}" if len(x) > 5 else f"dias {len(x)}"
par = [(a, b) for a, b in combinations(range(m), 2) if a % nf != b % nf]; X2 = np.column_stack([k[:, a] * k[:, b] for a, b in par]).astype(np.float32)
def opera(mk, y_=y):
    """`mk` dias x mercado; suma los mercados del dia, en R y en dolares."""
    z = np.where(mk & np.isfinite(y_), y_, np.nan); u = np.where(mk, usd, np.nan); h = np.isfinite(z).any(1); return np.where(h, np.nansum(z, 1), np.nan), np.where(h, np.nansum(u, 1), np.nan)
def elegidas(orden, i, n=20, z=y):
    X, mk = (np.ones((len(k), 1), np.float32), np.ones((1, m), bool)) if orden == 1 else (k, np.array([[b % nf != a % nf and b > a for b in range(m)] for a in range(m)])) if orden == 2 else (X2, np.array([[c % nf not in (a % nf, b % nf) and c > b for c in range(m)] for a, b in par]))
    s, c = T.casillas(K, z, an % 2 == i, X); t = np.where(mk & (c >= 80), s / np.sqrt(np.maximum(c, 1)), -9e9); q = np.argsort(-t.ravel())[:n]; L = []
    for j in q: a, b = np.unravel_index(j, t.shape); L.append(((b,) if orden == 1 else (a, b) if orden == 2 else (*par[a], b)))
    return L
def activa(L): z = np.zeros(y.shape, int); [np.add(z, np.logical_and.reduce([K[:, a, :] > 0 for a in c]), out=z) for c in L]; return z
if __name__ == "__main__":
    print("rupturas todos los dias, por mercado:", {s: st(y[:, j]) for j, s in enumerate(INDICES)}); rec = C >= 20180101
    for orden, n in ((1, 5), (2, 20), (3, 20)):
        A = np.zeros(y.shape, int)
        for i in (0, 1): L = elegidas(orden, i, n); z = activa(L); sel = an % 2 != i; A[sel] = z[sel]; print(orden, "elegidas en", "pares" if i == 0 else "impares", [" · ".join(nom[a] for a in c) for c in L[:4]])
        for corte in (1, 3):
            r, d = opera(A >= corte); print(f"  {orden} factores, {corte}+ casillas | R: {st(r)} | USD 2018+: {st(d[rec])} dias/mes {np.isfinite(d[rec]).sum() / rec.sum() * 21:.1f} | corr ORB {np.corrcoef(np.nan_to_num(d[rec]), O[rec].fillna(0))[0, 1]:+.2f} | dias sin ORB {st(d[rec & (O.fillna(0) == 0).to_numpy()])} | solo NQ {st(np.where(A[:, 0] >= corte, usd[:, 0], np.nan)[rec])}")
    ix = {n: j for j, n in enumerate(nom)}
    for c in (("salto+",), ("salto-",), ("tendencia-",), ("salto+", "tendencia-"), ("salto+", "tendencia-", "cierre_ayer+")):
        mk = np.logical_and.reduce([K[:, ix[a], :] > 0 for a in c]); r, d = opera(mk); w = pd.Series(r, C).dropna(); print("\n", " · ".join(c), "|", st(r), "| USD 2018+", st(d[rec]), "| sin ORB", st(d[rec & (O.fillna(0) == 0).to_numpy()]), "|", {s: st(np.where(mk[:, j], y[:, j], np.nan)) for j, s in enumerate(INDICES)})
        for l in (1, -1):
            z = pd.concat([(u := U[s][U[s].lado == l]).assign(n=u.bruto - u.costo_usd / u.usd).n[u.index.isin(C[mk[:, j]])] for j, s in enumerate(INDICES)]); print("   lado", l, len(z), round(z.mean(), 3), end=" ")
        print("\n   por anio", w.groupby(w.index // 10000).sum().round(1).to_dict())
