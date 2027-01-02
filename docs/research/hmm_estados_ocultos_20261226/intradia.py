"""Prueba C: estados ocultos en velas de 15 minutos y lo que sigue. Uso: intradia.py MATRICES"""
# K68: ajusta — matrices de momentum_con_motivo_20261226/base.py (corrimiento del contrato quitado; sesión del empalme sin operar).
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
AQUI = Path(__file__).parent; sys.path[:0] = [str(AQUI), str(AQUI.parent / "momentum_con_motivo_20261226")]
import base as B, hmm as Z
PASO, DESDE, FIN = 15, B.m("03:00"), B.m("15:55"); BORDES = np.arange(DESDE, B.m("15:46"), PASO); CORTES = (2010, 2013, 2016, 2019, 2022, 2025, 2028); HOR = {"15 min": 15, "60 min": 60, "hasta 15:55": 0}


def mundo(s):
    M = B.Mkt(s, Path(sys.argv[1])); F = np.array([M.p(b) for b in np.r_[BORDES, BORDES[-1] + PASO]]).T; R = np.diff(F, axis=1) / M.u[:, None]; G = np.array([np.subtract(*M.rango(a, a + PASO)) for a in BORDES]).T / M.u[:, None]
    O = np.asarray(M.O, float); y, c = {}, {}
    for n, h in HOR.items():
        e = BORDES + PASO; x = np.minimum(e + h, FIN) if h else np.full(len(e), FIN); pe, px = O[:, e - B.M0], O[:, x - B.M0]; Y = (px - pe) / M.u[:, None]; Y[:, (e < B.m("09:30")) | (e > B.m("15:30")) | (x <= e)] = np.nan; y[n] = Y; c[n] = np.array([B.costo(s, np.array([a]), np.array([b]))[0][0] for a, b in zip(e, x)])[None] / M.u[:, None]
    return M, R, G, y, c


def trabajo(x):
    s, K = x; M, R, G, y, c = mundo(s); an = M.ses // 10000; nb = len(BORDES); S = []; vale = M.ok & np.isfinite(R).all(1) & (G > 0).all(1) & np.isfinite(G).all(1)
    for h, sig in zip(CORTES[:-1], CORTES[1:]):
        en, te = np.flatnonzero(vale & (M.ses < h * 10000 - 8800)), np.flatnonzero(vale & (an >= h) & (an < sig))
        if len(en) < 250 or not len(te): continue
        sr = R[en].std(0); lg = np.log(G); mg, sg = lg[en].mean(0), lg[en].std(0); X = np.stack([np.clip(R / sr, -8, 8), (lg - mg) / sg], 2); ini = lambda n: np.tile(np.arange(nb) == 0, n)
        if K: p = Z.ajustar(X[en].reshape(-1, 2), ini(len(en)), K, 2, 40, 1, 1e-5)[:4]; f = lambda i: Z.filtrar(X[i].reshape(-1, 2), ini(len(i)), *p)[0].reshape(len(i), nb, K)
        else: q1, q2 = np.quantile(X[en][..., 0], [1 / 3, 2 / 3]), np.quantile(X[en][..., 1], [1 / 3, 2 / 3]); f = lambda i: np.eye(9)[np.digitize(X[i][..., 0], q1) * 3 + np.digitize(X[i][..., 1], q2)]
        Pe, Pt = f(en), f(te)
        for n in HOR:
            v = np.isfinite(y[n][en]); ho = np.nanmean(y[n][en], 0); d = np.where(v, y[n][en] - ho, 0.); w = (Pe * d[..., None]).sum((0, 1)) / ((Pe * v[..., None]).sum((0, 1)) + 500)          # valor del estado sin la deriva propia de cada hora
            fe, ft = Pe @ w, Pt @ w; lim = np.quantile(np.abs(fe[v]), .8); paso = max(1, HOR[n] // PASO) if HOR[n] else nb
            for corre in (0, 41, 97, 151, 211):
                g = np.roll(ft, corre, 0) if corre else ft
                if corre >= len(te): continue
                on = (np.abs(g) >= lim) & np.isfinite(y[n][te]); I, J = [], []
                for i in np.flatnonzero(on.any(1)):          # una posición por vez
                    j = -99
                    for k in np.flatnonzero(on[i]):
                        if k >= j + paso or j < 0: I.append(i); J.append(k); j = k
                I, J = np.array(I, int), np.array(J, int); S.append(pd.DataFrame(dict(sym=s, K=K, h=n, corre=corre, fecha=M.ses[te][I], bruto=np.sign(g[I, J]) * y[n][te][I, J], costo=c[n][te][I, J])))
    return pd.concat(S) if S else None


if __name__ == "__main__":
    with Pool(4) as p: S = pd.concat(p.map(trabajo, [(s, K) for K in (5, 3, 0) for s in B.TODOS], chunksize=1))
    L = []; S["cl"] = "todos"
    for k, g in S.groupby(["K", "h"]):
        a = g[g.corre == 0]; n = a.bruto - a.costo; q = g[g.corre != 0].groupby("corre").bruto.mean(); ps = a.groupby("sym").apply(lambda t: pd.Series(dict(b=t.bruto.mean(), n=(t.bruto - t.costo).mean()))); L.append(dict(estados=k[0] or "casilleros", horizonte=k[1], n=len(a), bruto=a.bruto.mean(), t=B.t_dia(a.bruto, a.fecha), neto=n.mean(), placebo=q.mean(), placebo_max=q.max(), de20=n[a.fecha >= 20200000].mean(), bruto_mas=f"{(ps.b > 0).sum()}/{len(ps)}", neto_mas=f"{(ps.n > 0).sum()}/{len(ps)}", mejor=f"{ps.b.idxmax()} {ps.b.max():+.3f}/{ps.n[ps.b.idxmax()]:+.3f}"))
    print(pd.DataFrame(L).to_string(index=False, float_format="%.4f"))
