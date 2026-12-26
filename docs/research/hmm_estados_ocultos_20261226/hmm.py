"""Modelo oculto de Markov gaussiano, de K estados, con filtro que sólo mira hacia atrás. `python hmm.py` corre sus controles."""
from __future__ import annotations
import numpy as np
from numba import njit


@njit(cache=True)
def _emision(X, mu, va):
    n, d = X.shape; K = len(mu); B = np.empty((n, K)); q = np.empty(n)
    for t in range(n):
        for k in range(K):
            s = 0.0
            for j in range(d): s -= .5 * (np.log(2 * np.pi * va[k, j]) + (X[t, j] - mu[k, j]) ** 2 / va[k, j])
            B[t, k] = s
        q[t] = B[t].max(); B[t] = np.exp(B[t] - q[t])
    return B, q


@njit(cache=True)
def filtrar(X, ini, pi, A, mu, va):
    """Probabilidad de cada estado con los datos hasta t inclusive. `ini` marca dónde empieza cada secuencia."""
    n = len(X); K = len(pi); B, q = _emision(X, mu, va); P = np.empty((n, K)); c = np.empty(n)
    for t in range(n):
        for k in range(K):
            if ini[t]: a = pi[k]
            else:
                a = 0.0
                for i in range(K): a += P[t - 1, i] * A[i, k]
            P[t, k] = a * B[t, k]
        c[t] = P[t].sum(); P[t] /= c[t]
    return P, B, c, (np.log(c) + q).sum()


@njit(cache=True)
def _em(X, ini, pi, A, mu, va, vueltas, tol):
    n, d = X.shape; K = len(pi); antes = -np.inf
    for _ in range(vueltas):
        P, B, c, ll = filtrar(X, ini, pi, A, mu, va); b = np.ones(K); N = np.zeros((K, K)) + .1; p0 = np.zeros(K) + .1; w = np.zeros(K) + 1e-9; m = np.zeros((K, d)); s = np.zeros((K, d))
        for t in range(n - 1, -1, -1):
            if t == n - 1 or ini[t + 1]: b = np.ones(K)
            else:
                e = B[t + 1] * b / c[t + 1]; nb = np.empty(K)
                for i in range(K):
                    x = 0.0
                    for k in range(K): v = A[i, k] * e[k]; x += v; N[i, k] += P[t, i] * v
                    nb[i] = x
                b = nb
            for k in range(K):
                g = P[t, k] * b[k]; w[k] += g
                if ini[t]: p0[k] += g
                for j in range(d): m[k, j] += g * X[t, j]; s[k, j] += g * X[t, j] ** 2
        pi = p0 / p0.sum()
        for k in range(K):
            A[k] = N[k] / N[k].sum()
            for j in range(d): mu[k, j] = m[k, j] / w[k]; va[k, j] = max(s[k, j] / w[k] - mu[k, j] ** 2, 1e-3)
        if ll - antes < tol * abs(ll): break
        antes = ll
    return pi, A, mu, va, ll


def ajustar(X, ini, K, semillas=4, vueltas=100, orden=1, tol=1e-6):
    """Varias semillas; gana la de mayor verosimilitud de entrenamiento. Los estados salen ordenados por la medida `orden`."""
    q = None
    for s in range(semillas):
        g = np.random.default_rng(s); c = X[g.choice(len(X), K, replace=False)]; z = ((X[:, None] - c[None]) ** 2).sum(2).argmin(1)
        mu = np.array([X[z == k].mean(0) if (z == k).any() else c[k] for k in range(K)]); r = _em(X, ini, np.full(K, 1 / K), np.full((K, K), .1 / max(K - 1, 1)) + np.eye(K) * (.9 - .1 / max(K - 1, 1)), mu, np.tile(X.var(0), (K, 1)), vueltas, tol)
        if q is None or r[4] > q[4]: q = r
    o = np.argsort(q[2][:, orden]); return q[0][o], q[1][np.ix_(o, o)], q[2][o], q[3][o], q[4]


def _controles():
    g = np.random.default_rng(1); A = np.array([[.97, .02, .01], [.03, .95, .02], [.02, .08, .90]]); mu = np.array([[.1, -1.], [0, 0.], [-.3, 1.5]]); va = np.array([[.5, .1], [1., .1], [3., .2]]); n = 20000; z = np.zeros(n, int)
    for t in range(1, n): z[t] = z[t - 1] if t % 500 else 0; z[t] = g.choice(3, p=A[z[t]])
    X = mu[z] + g.normal(size=(n, 2)) * np.sqrt(va[z]); ini = np.arange(n) % 500 == 0; pi, a, m, v, ll = ajustar(X, ini, 3); P = filtrar(X, ini, pi, a, m, v)[0]
    print("recupera: transición", np.abs(a - A).max().round(3), "medias", np.abs(m - mu).max().round(3), "acierta el estado", (P.argmax(1) == z).mean().round(3)); k = 7777; Y = X.copy(); Y[k + 1:] = 9.
    print("cambiar el futuro cambia el filtro en", np.abs(filtrar(Y, ini, pi, a, m, v)[0][:k + 1] - P[:k + 1]).max())
    from edgelab.context import hmm3 as H; from hashlib import sha256
    f = H.HMM3Config(feature_names=("r", "v"), rv_feature="v"); q = H.fit_hmm3(X, (np.arange(n) // 500).tolist(), code_identity="control", config=f); R = H.forward_filter(X, (np.arange(n) // 500).tolist(), q)
    print("contra edgelab/context/hmm3.py: verosimilitud", round(ll, 2), round(q["final_log_likelihood"] - 0 * n, 2), "(la suya, en datos estandarizados y sin la constante de escala:", round(q["final_log_likelihood"] - n * np.log(X.std(0)).sum(), 2), ") mismo estado", (R.argmax(1) == P.argmax(1)).mean().round(4))


if __name__ == "__main__": _controles()
