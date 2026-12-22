"""Cuanto vale el mejor resultado del mapa 2 (una pata, senal de la vispera) contra el mejor de 1.767 pruebas con las senales corridas en bloque (maximo de la familia)."""
import json, time, numpy as np
from base import *
A = {s: leer(s) for s in FUT}; me = np.unique(MES); im = np.searchsorted(me, MES); par = SES // 10000 % 2 == 0; K = len(me); S = []; nom = []
for s, m in A.items():
    c = m.L[:, g("15:45")]; d1 = np.where(m.limpia, c - previo(m, c), np.nan); c5 = pd.Series(d1).rolling(5, min_periods=5).sum().to_numpy().copy(); c5[np.convolve((~m.contigua).astype(int), np.ones(4, int))[:N] > 0] = np.nan
    for w, d in (("RTH-1", np.where(m.limpia, r(m, "09:30", "15:45"), np.nan)), ("DIA-1", d1), ("5D-1", c5)): z = previo(m, d / desvio(d)); S.append(np.where(np.isfinite(z) & (np.abs(z) > 1), np.sign(z), 0)); nom.append((s, w))
Y = []; YN = []; no = []; C = []
for s, m in A.items():
    for a, b in (("18:30", "15:45"), ("09:30", "15:45"), ("09:30", "12:00")): y = r(m, a, b); u = desvio(y); x = np.where(m.limpia, y / u, np.nan); Y.append(np.nan_to_num(x)); YN.append(np.isfinite(x)); C.append(np.where(np.isfinite(x), np.nan_to_num(m.costo / u), 0)); no.append((s, a, b))
S, Y, YN, C = (np.array(k, float) for k in (S, Y, YN, C)); MM = np.zeros((K, N)); MM[im, np.arange(N)] = 1
def ts(S):
    # sumas mensuales: (senal, objetivo, mes) bruto y neto en los dos sentidos
    G_ = np.einsum("sn,on,kn->sok", S, Y, MM, optimize=["einsum_path", (0, 1), (0, 1)]) if False else np.stack([(S[:, im == k] @ Y[:, im == k].T) for k in range(K)], -1)
    n = np.stack([(np.abs(S[:, im == k]) @ YN[:, im == k].T) for k in range(K)], -1); co = np.stack([(np.abs(S[:, im == k]) @ C[:, im == k].T) for k in range(K)], -1); lado = np.sign(G_.sum(-1, keepdims=True)); net = lado * G_ - co
    t = lambda X, q=slice(None): X[..., q].mean(-1) / np.maximum(X[..., q].std(-1, ddof=1), 1e-9) * X[..., q].shape[-1] ** .5
    mp = me // 100 % 2 == 0; g1, g2 = t(G_, mp), t(G_, ~mp); mn = np.where(np.sign(g1) == np.sign(g2), np.minimum(abs(g1), abs(g2)), 0); tn = t(net); bad = n.sum(-1) < 200; mn[bad] = 0; tn[bad] = -9; mn[tn <= 0] = 0; return mn, tn
mn, tn = ts(S); rng = np.random.default_rng(7); t0 = time.time(); nul = []
while len(nul) < 300 and time.time() - t0 < 130: a, b = ts(np.roll(S, int(rng.integers(20, N - 20)), 1)); nul.append((a.max(), b.max(), (b > 1.65).sum()))
nul = np.array(nul); print("corridas nulas", len(nul), "nulo p50/p90/p95: min-mitades", np.quantile(nul[:, 0], [.5, .9, .95]).round(2), "t neto", np.quantile(nul[:, 1], [.5, .9, .95]).round(2))
for X, n0, j in ((mn, "min de mitades", 0), (tn, "t neto", 1)):
    print("==", n0)
    for q in np.argsort(X.ravel())[::-1][:8]: i, o = np.unravel_index(q, X.shape); print(nom[i], no[o], round(float(X[i, o]), 2), "p familia", round(float((1 + (nul[:, j] >= X[i, o]).sum()) / (1 + len(nul))), 3))
print("pruebas con t neto>1,65:", int((tn > 1.65).sum()), "nulo medio", nul[:, 2].mean().round(1), "p", (1 + (nul[:, 2] >= (tn > 1.65).sum()).sum()) / (1 + len(nul)))
