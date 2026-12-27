"""Reversión de un día entre 16 futuros, versión simple. Uso: reversion.py → REVERSION.csv

K68: excluye — reutiliza formulas.py; el puntaje vive dentro de la sesión de ayer y no opera tras empalme ni hueco."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path.insert(0, str(DIR)); import formulas as Fo  # noqa: E402
from edgelab.sdk import senales as S  # noqa: E402

if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: L = list(ex.map(Fo._mercado, S.FUTUROS_16))
    ses = np.unique(np.concatenate([x[0] for x in L])); n = len(ses); B = np.full((n, 16, len(Fo.DATOS)), np.nan); R = np.full((n, 16), np.nan); C = R.copy()
    for j, (s, X, d, _, c) in enumerate(L): i = np.searchsorted(ses, s); B[i, j], R[i, j], C[i, j] = X, d, c
    A = np.full_like(B, np.nan); A[1:] = B[:-1]; op = np.isfinite(R) & np.isfinite(A[:, :, 4]) & np.isfinite(A[:, :, 1]); op &= (op.sum(1) >= 8)[:, None]; f = op.any(1); A, R, C, op, ses = A[f], R[f], C[f], op[f], ses[f]; y = ses // 10000
    V = np.clip(R - pd.DataFrame(np.where(op, R, np.nan)).groupby(y).transform("mean").to_numpy(), -3, 3)                 # sin la deriva del mercado en el año: lo que agrega elegir
    p = lambda x, u: pd.DataFrame(np.where(u, x, np.nan)).rank(axis=1, pct=True).to_numpy(); W = {}
    for un, u in (("todos", op), ("baratos", op & (C < .03)), ("sin_indices", op & ~np.isin(S.FUTUROS_16, ("ES", "NQ", "YM", "RTY", "EMD"))[None])):
        for pn, x in (("cierre_en_rango", p(A[:, :, 4], u)), ("movimiento", p(A[:, :, 1], u)), ("los_dos", p(p(A[:, :, 4], u) + p(A[:, :, 1], u), u))):
            q = pd.DataFrame(x).rank(axis=1, method="first").to_numpy(); m = np.isfinite(q).sum(1, keepdims=True)
            for k in (1, 2, 3):
                a, b = (q <= k) & (m >= 2 * k + 1), (q > m - k) & (m >= 2 * k + 1)
                for ln, w in (("dos_lados", a * 1. - b), ("compras", a * 1.), ("ventas", -1. * b)): W[(un, pn, k, ln)] = w
    N = list(W); G = np.array([W[k] for k in N]); H = np.nan_to_num(np.where(op, V, 0))

    def t_dia(G, H): d = np.einsum("fdm,dm->fd", G, H); q = np.maximum(np.abs(G).sum(2), 1); d = d / q; h = np.abs(G).sum(2) > 0; mu = (d * h).sum(1) / h.sum(1); s = np.sqrt((((d - mu[:, None]) * h) ** 2).sum(1) / h.sum(1)); return mu, mu / s * h.sum(1) ** .5
    mu, t = t_dia(G, H); rng = np.random.default_rng(4); nul = np.array([t_dia(G, np.roll(H, int(s), 0))[1] for s in rng.integers(60, len(H) - 60, 300)]); F = []
    for i, k in enumerate(N):
        e = G[i] != 0; r = G[i][e] * V[e]; crudo = G[i][e] * R[e]; c = C[e]; an = np.repeat(y[:, None], 16, 1)[e]; F.append(dict(universo=k[0], puntaje=k[1], k=k[2], lado=k[3], ops=len(r), ops_mes=len(r) / len(np.unique(ses // 100)), bruto=r.mean(), bruto_crudo=crudo.mean(), costo=c.mean(), neto=(crudo - c).mean(), t=t[i], p=(1 + (nul[:, i] >= t[i]).sum()) / 301, p_mejor_de_todas=(1 + (nul.max(1) >= t[i]).sum()) / 301, par=r[an % 2 == 0].mean(), impar=r[an % 2 == 1].mean(), hasta_2019=r[an < 2020].mean(), desde_2020=r[an >= 2020].mean(), neto_2020=(crudo - c)[an >= 2020].mean()))
    T = pd.DataFrame(F); T.round(4).to_csv(DIR / "REVERSION.csv", index=False, lineterminator="\n"); print(len(T)); print(T.sort_values("neto", ascending=False).head(22).round(3).to_string()); print(T.sort_values("t", ascending=False).head(8).round(3).to_string()); print(T.groupby("universo").agg(bruto=("bruto", "mean"), neto=("neto", "mean"), neto20=("neto_2020", "mean")).round(3))
