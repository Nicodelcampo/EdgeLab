"""¿Las 4.000 fórmulas juntas pagan el costo? Se pesan con una mitad de los años y se operan en la otra; varias maneras de operar menos y mejor. Uso: juntas.py → JUNTAS.csv

K68: excluye — reutiliza formulas.py."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path.insert(0, str(DIR)); import formulas as Fo  # noqa: E402
from edgelab.sdk import senales as S  # noqa: E402

if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: L = list(ex.map(Fo._mercado, S.FUTUROS_16))
    ses = np.unique(np.concatenate([x[0] for x in L])); n = len(ses); B = np.full((n, 16, len(Fo.DATOS)), np.nan, np.float32); R = np.full((n, 16), np.nan); C = R.copy()
    for j, (s, X, d, _, c) in enumerate(L): i = np.searchsorted(ses, s); B[i, j], R[i, j], C[i, j] = X, d, c
    B = np.clip(B, -8, 8); op = np.isfinite(R); op &= (op.sum(1) >= 8)[:, None]
    with ProcessPoolExecutor(4) as ex: W = np.concatenate([q[1] for q in ex.map(Fo._lote, [(100 + s, 500, B, op) for s in range(8)])])
    f = op.any(1); W, R, C, op, y = W[:, f], np.where(op, R, np.nan)[f], C[f], op[f], ses[f] // 10000; par = y % 2 == 0; X = np.clip(np.nan_to_num(R), -3, 3).astype(np.float32); X -= (X.sum(1, keepdims=True) / np.maximum(op.sum(1, keepdims=True), 1)) * op
    P0 = R - pd.DataFrame(R).groupby(y).transform("mean").to_numpy(); P0 = np.clip(P0, -3, 3); rng = np.random.default_rng(9); F = []

    def predice(X, modo):
        """Predicción de cada mitad con los pesos de la otra."""
        g = np.einsum("fdm,dm->fd", W, X); Q = np.zeros(X.shape)
        for m in (par, ~par):
            a = g[:, m]; mu = a.mean(1); s = a.std(1) + 1e-9
            if modo == "t": w = mu / s
            elif modo == "t_grande": w = np.where(np.abs(mu / s) * m.sum() ** .5 > 1.5, mu / s, 0)
            else: K = (a / s[:, None]); q = K @ K.T / m.sum(); w = np.linalg.solve(q + np.eye(len(q)) * .3 * len(q) / 20, mu / s)
            Q[~m] = np.tensordot(w / s, W[:, ~m], 1)
        return Q
    for modo in sys.argv[1:] or ("t", "t_grande", "ridge"):
        Q = predice(X, modo); nulos = [predice(np.roll(X, int(s), 0), modo) for s in rng.integers(60, len(X) - 60, 12 if modo == "ridge" else 40)]

        def opera(Q, Y, co, frac, cara):
            z = np.where(op, np.abs(Q), 0); u = np.quantile(z[op], 1 - frac); e = op & (z >= u) & (co < cara); r = np.sign(Q) * Y; d = np.where(e, r, 0).sum(1); k = e.sum(1); return r[e].mean(), co[e].mean(), (d[k > 0] / k[k > 0]).mean() / (d[k > 0] / k[k > 0]).std() * (k > 0).sum() ** .5, e.sum()
        for frac in (1., .3, .1, .03, .01):
            for cara in (9., .03): b, c, t, k = opera(Q, P0, C, frac, cara); nb = [opera(q, np.roll(P0, 0, 0), C, frac, cara)[0] for q in nulos]; F.append(dict(modo=modo, fraccion=frac, solo_baratos=cara < 1, ops=int(k), bruto=b, costo=c, neto=b - c, t_bruto=t, p=(1 + sum(v >= b for v in nb)) / (1 + len(nb))))
        if modo == "t":
            dato = lambda k: np.where(op, np.r_[np.full((1, 16), np.nan), B[:-1, :, k]][f], np.nan); r = np.where(op, np.sign(Q) * P0, np.nan); a = np.where(op, np.sign(Q), np.nan); puesto = lambda x: pd.DataFrame(x).rank(axis=1, pct=True).to_numpy(); pq = puesto(np.where(op, Q, np.nan)); h = np.isfinite(pq)
            G = [dict(corte="parecido con " + k, valor=np.corrcoef(pq[h], np.nan_to_num(puesto(dato(i))[h], nan=.5))[0, 1]) for i, k in enumerate(Fo.DATOS)]
            G += [dict(corte="mercado " + s, valor=np.nanmean(r[:, j]), t=np.nanmean(r[:, j]) / np.nanstd(r[:, j]) * np.isfinite(r[:, j]).sum() ** .5, costo=np.nanmean(C[:, j]), comprado=np.nanmean(a[:, j] > 0) if op[:, j].any() else np.nan) for j, s in enumerate(S.FUTUROS_16)]
            G += [dict(corte=f"años {lo}-{hi}", valor=np.nanmean(r[(y >= lo) & (y <= hi)]), t=np.nanmean(np.nanmean(r[(y >= lo) & (y <= hi)], 1)) / np.nanstd(np.nanmean(r[(y >= lo) & (y <= hi)], 1)) * ((y >= lo) & (y <= hi)).sum() ** .5) for lo, hi in ((2006, 2010), (2011, 2015), (2016, 2019), (2020, 2026))]
            fijo = np.nanmean(np.where(op, Q, np.nan), 0); Q2 = Q - fijo; r2 = np.where(op, np.sign(Q2) * P0, np.nan); G.append(dict(corte="sin el sesgo fijo de cada mercado", valor=np.nanmean(r2), t=np.nanmean(np.nanmean(r2, 1)) / np.nanstd(np.nanmean(r2, 1)) * len(r2) ** .5))
            G = pd.DataFrame(G); G.round(4).to_csv(DIR / "DE_QUE_ESTA_HECHA.csv", index=False, lineterminator="\n"); print(G.round(3).to_string())
    T = pd.DataFrame(F)
    if len(sys.argv) == 1: T.round(4).to_csv(DIR / "JUNTAS.csv", index=False, lineterminator="\n")
    print(T.round(4).to_string())
