"""K68: sin precios. Elige las casillas con mayor t (con signo) en los días dados y dice cuántas apuntan a cada lado."""
from itertools import combinations
import numpy as np
import trios as T
def casillas_de(K, y, dias, orden, nf, n):
    m = K.shape[1]; k = K.transpose(0, 2, 1).reshape(-1, m); par = [(a, b) for a, b in combinations(range(m), 2) if a % nf != b % nf]
    if orden == 1: X, mk = np.ones((len(k), 1), np.float32), np.ones((1, m), bool)
    elif orden == 2: X, mk = k, np.array([[b % nf != a % nf and b > a for b in range(m)] for a in range(m)])
    else: X, mk = np.column_stack([k[:, a] * k[:, b] for a, b in par]).astype(np.float32), np.array([[c % nf not in (a % nf, b % nf) and c > b for c in range(m)] for a, b in par])
    s, c = T.casillas(K, y, dias, X); t = np.where(mk & (c >= 60), s / np.sqrt(np.maximum(c, 1)), 0.0); L = []
    for j in np.argsort(-abs(t).ravel())[:n]: a, b = np.unravel_index(j, t.shape); L.append((np.sign(t[a, b]), (b,) if orden == 1 else (a, b) if orden == 2 else (*par[a], b)))
    return L
def activas(K, L):
    z = np.zeros((K.shape[0], K.shape[2]))
    for signo, c in L: z += signo * np.logical_and.reduce([K[:, a, :] > 0 for a in c])
    return z
