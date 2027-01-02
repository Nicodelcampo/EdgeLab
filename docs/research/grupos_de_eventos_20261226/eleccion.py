"""Elige grupos en una mitad de los años y mide la canasta en la otra, contra la misma elección con días sin evento. Uso: eleccion.py MATRICES"""
# K68: ajusta — operaciones armadas con las matrices de base.py, sin escalones de contrato ni sesiones de empalme.
import sys
from pathlib import Path
import numpy as np, pandas as pd
D = Path(sys.argv[1]); T = pd.read_pickle(D.parent / "w/eventos.pkl"); T["neto"] = T.bruto - T.costo; K = ["grupo", "cl", "E", "va"]
# una fila por celda y día: suma de lo que da el grupo de mercados ese día, y cuántas operaciones
def dias(X): return X.drop_duplicates(["sym", "fecha", *K]).groupby([*K, "fecha"]).agg(b=("bruto", "sum"), c=("costo", "sum"), n=("bruto", "size")).reset_index()
V, C = dias(T[T.clase == 1]), dias(T[T.clase == 0])


def elige(X):
    """Celdas con bruto mayor a 1,5 veces el costo y t mayor a 1,5; por grupo y clase queda una sola (la de t más alto)."""
    g = X.groupby(K); n, b, c, d = g.n.sum(), g.b.sum(), g.c.sum(), g.size(); m = b / n; e = X.b - X.n * m.reindex(pd.MultiIndex.from_frame(X[K])).to_numpy(); se = np.sqrt((e ** 2).groupby([X[k] for k in K]).sum()) / n; t = m / se
    q = t[(d >= 15) & (b > 1.5 * c) & (t > 1.5)].sort_values(ascending=False).reset_index(); q.columns = [*K, "t"]; return q.drop_duplicates(["grupo", "cl"])


def canasta(X, S):
    """Riesgo parejo por celda y día: cada celda pesa lo mismo aunque opere varios mercados."""
    Y = X.merge(S[K], on=K); return ((Y.b - Y.c) / Y.n).groupby(Y.fecha).sum(), ((Y.b) / Y.n).groupby(Y.fecha).sum()


def cruzada(X, muestra=False):
    N, Bt, L = [], [], []
    for r in (0, 1):
        a = (X.fecha // 10000) % 2 == r; S = elige(X[a]); n, b = canasta(X[~a], S) if len(S) else (pd.Series(dtype=float),) * 2; N.append(n); Bt.append(b); L.append(S.assign(elegido_en="pares" if r == 0 else "impares"))
        if muestra:
            Y = X[~a].merge(S[K], on=K); print("\nElegidas en", "pares" if r == 0 else "impares"); print(S.merge(Y.groupby(K).agg(dias=("fecha", "nunique"), n=("n", "sum"), b=("b", "sum"), c=("c", "sum")).assign(bruto=lambda z: z.b / z.n, neto=lambda z: (z.b - z.c) / z.n).drop(columns=["b", "c"]).reset_index(), on=K).round(3).to_string(index=False))
    return pd.concat(N), pd.concat(Bt), pd.concat(L)


if __name__ == "__main__":
    n, b, L = cruzada(V, True); ts = lambda x: x.mean() / x.std() * len(x) ** .5; meses = 153; obs = n.sum()
    print("\nCANASTA EN LOS AÑOS QUE NO ELIGIERON: días", len(n), "por mes", round(len(n) / meses, 1), "bruto/día", round(b.mean(), 4), "neto/día", round(n.mean(), 4), "t", round(ts(n), 2))
    y = n.groupby(n.index // 10000).sum(); print(y.round(2).to_dict())
    g = np.random.default_rng(5); az = []; idx = {k: x for k, x in C.groupby(K)}; cuantos = V.groupby([*K, V.fecha // 10000]).size()
    for _ in range(200):
        P = []
        for k, x in idx.items():
            if k not in cuantos.index.droplevel(-1): continue
            m = int(cuantos.loc[k].sum()); P.append(x.iloc[np.random.default_rng([_, hash((k[0], k[1], k[2])) % 2**32]).choice(len(x), min(m, len(x)), replace=False)])
        z, zb, _l = cruzada(pd.concat(P)); az.append((z.sum(), z.mean() if len(z) else 0, len(z)))
    az = np.array(az); print("con días sin evento: neto/día medio", az[:, 1].mean().round(4), "| p", ((az[:, 1] >= n.mean()).sum() + 1) / 201)
