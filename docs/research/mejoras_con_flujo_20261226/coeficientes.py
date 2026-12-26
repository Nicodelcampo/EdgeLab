"""Coeficientes aprendidos con TODOS los minutos del mercado (no sólo las operaciones): ¿las lecturas de ticks anticipan el NQ, y esa nota mejora las reglas? Sólo DESC. Uso: coeficientes.py <carpeta de módulos> <NQ.npz> <ES.npz>
Hacia adelante: para cada tramo de sesiones se aprende sólo con las anteriores. Muestra cada 5 minutos, 09:35–15:30. K68: excluye."""
import sys

import numpy as np
import pandas as pd
from examen_tick import RUPT, cargar, decisiones, t

COL = np.arange(935, 1291, 5); HOR = (5, 15, 30, 60); MIN = 40; TRAMO = 8


def dia(v, d): g = pd.Series(v).groupby(d).sum(); return g.sum() / np.sqrt((g ** 2).sum())


if __name__ == "__main__":
    M, T, nom, X, ses = cargar(sys.argv[1], sys.argv[2]); z = np.load(sys.argv[3]); se = pd.Series(range(len(z["ses"])), z["ses"]).reindex(ses).to_numpy(); q = np.isfinite(se) & (ses != 20260316) & np.isin(ses, M.ses); X = np.concatenate([X[q], z["X"][se[q].astype(int)]], 1); ses = ses[q]; nom2 = [f"NQ {n}" for n in nom] + [f"ES {n}" for n in nom]; con = np.array([" u_" not in n for n in nom2]); X = X[:, con]; nom2 = [n for n, c in zip(nom2, con) if c]
    i = np.searchsorted(M.ses, ses); O = pd.DataFrame(M.O).bfill(axis=1).to_numpy()[i]; U = M.S.atr.to_numpy(float)[i]; K = len(ses); d = np.repeat(np.arange(K), len(COL)); Y = {h: ((O[:, COL + h] - O[:, COL]) / U[:, None]).ravel() for h in HOR}; F = X[:, :, COL].transpose(0, 2, 1).reshape(-1, len(nom2)); ok = np.isfinite(F).all(1) & np.isfinite(U[d]) & np.all([np.isfinite(v) for v in Y.values()], 0);          # días de cierre temprano: sin precio futuro no se aprende
    print("sesiones", K, "minutos medidos", ok.sum())
    esc = np.nanstd(F[ok], 0); Z = np.clip(F / esc, -4, 4); Z[~ok] = 0; rng = np.random.default_rng(3)
    for h in HOR:
        y = np.where(ok, np.nan_to_num(np.clip(Y[h], -.5, .5)), 0); real = np.array([dia(Z[:, j] * y, d) for j in range(Z.shape[1])]); yy = y.reshape(K, -1); m = [np.abs([dia(Z[:, j] * yy[p].ravel(), d) for j in range(Z.shape[1])]).max() for p in (rng.permutation(K) for _ in range(25))]; o = np.argsort(-np.abs(real))[:5]; print(f"{h:>2}m | listón del mejor {np.quantile(m, .9):.2f} |", "; ".join(f"{nom2[j]} {real[j]:+.2f} (corr {np.corrcoef(Z[ok, j], y[ok])[0, 1]:+.3f})" for j in o))
    def nota(h, cols, lam):          # se aprende con [0, a − 1) y se aplica a [a, a + TRAMO)
        P = np.full(len(d), np.nan); W = {}
        for a in range(MIN, K, TRAMO): e = (d < a) & ok; A = Z[e][:, cols]; b = np.linalg.solve(A.T @ A + lam * e.sum() * np.eye(len(cols)), A.T @ np.clip(Y[h][e], -.5, .5)); W[a] = b; u = (d >= a) & (d < a + TRAMO); P[u] = Z[u][:, cols] @ b
        return P, W
    J = {"sólo precio": [j for j, n in enumerate(nom2) if "precio" in n or "eficiencia" in n], "sólo ticks": [j for j, n in enumerate(nom2) if not ("precio" in n or "eficiencia" in n)], "todo": list(range(len(nom2)))}; T["a"] = pd.Series(range(K), ses).reindex(T.ses).to_numpy(); T = T[T.a.notna()].reset_index(drop=True); T["a"] = T.a.astype(int); L = decisiones(T, M); Zt = np.clip(X / esc[None, :, None], -4, 4)
    for h in HOR:
        for n, cols in J.items():
            for lam in (.1, 10.):
                P, W = nota(h, cols, lam); u = np.isfinite(P) & ok; r = np.corrcoef(P[u], Y[h][u])[0, 1]; txt = f"{h:>2}m {n:<12} λ{lam:<3} fuera de muestra: corr {r:+.3f} t {dia(P[u] * Y[h][u], d[u]):+.2f}"
                for nd, f, c, y in (L[0], L[5]):
                    a, s = T.a.to_numpy()[f], T.s.to_numpy()[f]; v = a >= MIN; w = np.array([s[k] * np.nan_to_num(Zt[a[k], cols, c[k]]) @ W[MIN + (a[k] - MIN) // TRAMO * TRAMO] for k in np.flatnonzero(v)]); g = T.regla.to_numpy()[f][v]; yv = y[v]
                    for gr in ("todas", "rupturas"): q = np.isin(g, RUPT) if gr == "rupturas" else np.ones(len(g), bool); fav = w[q] > 0; txt += f" | {nd[:9]} {gr[:4]}: a favor {yv[q][fav].mean():+.3f} (n {fav.sum()}), en contra {yv[q][~fav].mean():+.3f} (n {(~fav).sum()})"
                print(txt)
