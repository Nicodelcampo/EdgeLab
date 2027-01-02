"""Tablero de factores, azar y prueba cruzada. Uso: tablero.py <fac.parquet>."""
# K68: no aplica — usa operaciones ya calculadas.
import sys
from multiprocessing import Pool
import numpy as np, pandas as pd
from factores import SIGNO, AQ
FA = list(SIGNO); SG = np.array([SIGNO[c] for c in FA])


def tablas(X, y, di, nd, im):
    """Pendiente por factor: t sobre la suma diaria, total, impares y pares. X centrado por activo."""
    Z = np.nan_to_num(X) * y[:, None]; S = np.stack([np.bincount(di, Z[:, j], nd) for j in range(X.shape[1])], 1); f = lambda s: s.sum(0) / np.sqrt((s ** 2).sum(0) + 1e-12); return f(S), f(S[im]), f(S[~im])


def preparar(q):
    q = q.sort_values(["sym", "dia"]).reset_index(drop=True); X = (q.groupby("sym")[FA].rank(pct=True) - .5); X -= X.groupby(q.sym).transform("mean"); y = q["n0.5"] - q.groupby("sym")["n0.5"].transform("mean"); u, di = np.unique(q.dia, return_inverse=True); return q, X.to_numpy(), y.to_numpy(float), di, len(u), (u // 10000 % 2 == 1)


def correr(X, sym, frac):
    Y = np.empty_like(X)
    for s in np.unique(sym): k = np.flatnonzero(sym == s); Y[k] = np.roll(X[k], int(frac * len(k)), axis=0)
    return Y


def pasan(t, a, b): s = np.where(SG == 0, np.sign(t), SG); return (t * s >= 1.65) & (a * s > 0) & (b * s > 0)


def puntaje(X, a): w = np.where((np.abs(a) >= 1.3) & ((SG == 0) | (np.sign(a) == SG)), np.sign(a), 0.); return np.nan_to_num(X) @ w, int((w != 0).sum())


def cruzada(X, y0, di, nd, im, a, b):
    """Elige en una mitad, mide en la otra: neto de la mitad buena y de la mala del puntaje, juntando los dos sentidos."""
    bu = []; ma = []; n = []
    for t, k in ((a, ~im[di]), (b, im[di])): p, c = puntaje(X, t); n.append(c); m = np.median(p[~k]); bu.append((y0[k & (p > m)], di[k & (p > m)])); ma.append(y0[k & (p <= m)])
    v = np.concatenate([x[0] for x in bu]); w = np.bincount(np.concatenate([x[1] for x in bu]), v, nd); return v.mean(), np.concatenate(ma).mean(), w.sum() / np.sqrt((w ** 2).sum()), len(v), n


if __name__ == "__main__":
    pd.set_option("display.width", 230); pd.set_option("display.max_rows", 100); Q = pd.read_parquet(sys.argv[1]).sort_values(["sym", "dia", "h"]); un = lambda a, m, p: Q[(Q.trabp <= a) & (Q.mov >= 1 - m) & (Q.amp >= 1 - p)].drop_duplicates(["sym", "dia"]); R = None
    for nom, q in (("amplia", un(.33, .67, .5)), ("base", un(.25, .5, .33))):
        q, X, y, di, nd, im = preparar(q); y0 = q["n0.5"].to_numpy(float); t, a, b = tablas(X, y, di, nd, im); mi = [[y0[X[:, j] > 1 / 6].mean(), y0[X[:, j] < -1 / 6].mean()] for j in range(len(FA))]; T = pd.DataFrame(dict(factor=FA, signo=SG, t=t, impar=a, par=b, alto=[x[0] for x in mi], bajo=[x[1] for x in mi])); T["pasa"] = pasan(t, a, b); R = T if R is None else R.merge(T.drop(columns="signo"), on="factor", suffixes=("", " base")); print(f"\n{nom}: {len(q)} ops, neto {y0.mean():+.4f}; pasan {int(T.pasa.sum())}")
        rg = np.random.default_rng(11); sy = q.sym.to_numpy(); az = []; real = cruzada(X, y0, di, nd, im, a, b)
        for i in range(400): Y = correr(X, sy, rg.uniform(.04, .96)); z = tablas(Y, y, di, nd, im); c = cruzada(Y, y0, di, nd, im, z[1], z[2]); az.append([pasan(*z).sum(), np.max(z[0] * np.where(SG == 0, np.sign(z[0]), SG)), c[0] - c[1]])
        az = np.array(az); s = np.where(SG == 0, np.sign(t), SG); print(f"azar: pasan {az[:, 0].mean():.1f} de media, 95 % {np.quantile(az[:, 0], .95):.0f} (p {np.mean(az[:, 0] >= T.pasa.sum()):.3f}); mejor t con el signo esperado {np.max(t * s):.2f}, azar 95 % {np.quantile(az[:, 1], .95):.2f} (p {np.mean(az[:, 1] >= np.max(t * s)):.3f})"); print(f"cruzada: mitad buena {real[0]:+.4f} (t {real[2]:.2f}, {real[3]} ops), mitad mala {real[1]:+.4f}; factores usados {real[4]}; p de la diferencia {np.mean(az[:, 2] >= real[0] - real[1]):.3f}; con el signo esperado {np.mean((t * SG)[SG != 0] > 0):.0%}; correlación impar-par {np.corrcoef(a, b)[0, 1]:.2f}")
    R.round(4).to_csv(AQ / "FACTORES.csv", index=False); print(R.assign(k=R.t * np.where(R.signo == 0, 1, R.signo)).sort_values("k", ascending=False).drop(columns="k").round(3).to_string(index=False))
