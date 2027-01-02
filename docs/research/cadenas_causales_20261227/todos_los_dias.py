"""K68: tablas de medir.py. Operar todos los días: cada año se aprende sólo con los anteriores (puntaje de todos los factores, y las 20 mejores casillas de uno, dos y tres) y se opera el siguiente. Uso: todos_los_dias.py R2.pkl"""
import sys
import numpy as np, pandas as pd
from edgelab.sdk import en_cuenta as E
from medir import INDICES, puesto
R = pd.read_pickle(sys.argv[1]); sys.argv = [sys.argv[0], sys.argv[1], "20100101"]
import trios as T
from proceso_casillas import casillas_de, activas
def st(x): x = x[np.isfinite(x)]; return f"{len(x)} dias {x.mean():+7.1f} t {x.mean() / x.std() * len(x) ** .5:+.2f}" if len(x) > 5 else f"{len(x)} dias"
vacio = pd.DataFrame(dict(lado=[1], bruto=[np.nan], usd=[1.0], costo_usd=[0.0]), index=[20100104]); C, Y, K, nom, nf = T.preparar(R, {s: vacio for s in INDICES}); K = K.astype(np.float32); an = C // 10000; rec = C >= 20180101
cal, orb, _ = E._orb(); O = pd.Series(orb, cal).reindex(C).fillna(0).to_numpy()
P = np.stack([pd.DataFrame({c: puesto(f[c]) for c in f.drop(columns=["tamano", "hoy"])}, f.index).reindex(C).to_numpy() - .5 for f in (R[s][1] for s in INDICES)], 2)
def informa(nombre, lado, v):
    """`lado` dias x mercado (+1, -1, 0); neto en dolares de hoy, un micro por indice."""
    G = np.column_stack([np.where(lado[:, j] > 0, R[s][0][f"{v}_c_bruto"].reindex(C), np.where(lado[:, j] < 0, R[s][0][f"{v}_v_bruto"].reindex(C), np.nan)) for j, s in enumerate(INDICES)]); Q = np.column_stack([np.where(lado[:, j] > 0, R[s][0][f"{v}_c_costo_usd"].reindex(C), R[s][0][f"{v}_v_costo_usd"].reindex(C)) for j, s in enumerate(INDICES)])
    h = np.isfinite(G).any(1) & rec; g, n = (np.where(h, np.nansum(z, 1), np.nan) for z in (G, G - Q)); nq = np.where(rec, G[:, 0] - Q[:, 0], np.nan); par = an % 2 == 0
    print(f"{v:5s} {nombre:34s} dias/mes {h.sum() / rec.sum() * 21:4.1f} | bruto {np.nanmean(g):+6.1f} neto {st(n)} | pares {np.nanmean(n[par]):+6.1f} impares {np.nanmean(n[~par]):+6.1f} | NQ solo {st(nq)} | sin ORB {st(n[O == 0])} | corr {np.corrcoef(np.nan_to_num(n[rec]), O[rec])[0, 1]:+.2f}")
for v in ("dia", "tarde"):
    y = Y[v]; z = np.zeros(y.shape); pun = np.full(y.shape, np.nan); L = {(k, c): np.zeros(y.shape) for k in (1, 2, 3) for c in (1, 3)}
    for a in range(2014, 2027):
        antes, este = an < a, an == a; X = np.nan_to_num(P[antes]).transpose(0, 2, 1).reshape(-1, P.shape[1]); yy = y[antes].reshape(-1); ok = np.isfinite(yy); X, yy = X[ok], np.clip(yy[ok] / np.nanstd(yy[ok]), -4, 4)
        b = np.linalg.solve(X.T @ X + len(X) * .08 * np.eye(X.shape[1]), X.T @ (yy - yy.mean())); s = np.einsum("dfm,f->dm", np.nan_to_num(P), b); pun[este] = (s[este] - np.nanmedian(s[antes])) / np.nanstd(s[antes])
        for k in (1, 2, 3):
            w = activas(K, casillas_de(K, y, antes, k, nf, {1: 5, 2: 20, 3: 20}[k]))
            for c in (1, 3): L[k, c][este] = (np.sign(w) * (abs(w) >= c))[este]
    pun = np.nan_to_num(pun); informa("comprar siempre", np.ones(y.shape), v); informa("puntaje, todos los dias", np.sign(pun), v); informa("puntaje, tercio mas fuerte", np.sign(pun) * (abs(pun) > 1), v)
    for (k, c), l in L.items(): informa(f"mejores casillas de {k}, {c}+ de acuerdo", l, v)
