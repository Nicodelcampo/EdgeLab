"""Diez mecanismos públicos en índices: se rehacen con otro motor, primero igual que el original y después corregidos.
Correcciones: víspera ajustada por empalme, volatilidad implícita propia de cada índice, ventanas que no cruzan tramos, ATR desde 5 sesiones (sin ATR queda 1 de cada 8 días en vez de 1 de cada 3) y objetivo en el cierre previo para el salto."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit("/", 1)[0]); from comun import *


def ideas(M, m, corr):
    u = M.u; n = len(u); pv = M.nivel if corr else M.previo; h, l = M.rango(570, 960); hv, lv, cv, o = pv(h), pv(l), pv(M.c16), M.o930; T = np.arange(600, 871, 15); C = np.column_stack([M.ultimo(int(x), int(x) - 10) for x in T]); r = h - l; D = {}
    tr = np.cumsum(~M.contigua) if corr else np.zeros(n); rod = lambda x, k, f, mi: getattr(pd.Series(x).groupby(tr).rolling(k, min_periods=mi), f)().reset_index(level=0, drop=True).sort_index().to_numpy()
    def pri(f, t=T): j = (f != 0).argmax(1); return t[j], f[np.arange(n), j].astype(float)
    F = lambda t, s: (np.full(n, t), np.nan_to_num(s))
    H, L = M.rango(570, 600); f = np.where(C > H[:, None], 1, np.where(C < L[:, None], -1, 0)); f[:, 0] = 0; nr = lambda k: M.previo((r <= rod(r, k, "min", k) + 1e-9).astype(float)) == 1; h2, l2 = pv(hv), pv(lv)
    D["1 NR4: sigue ruptura 30m"] = pri(f * nr(4)[:, None]); D["1 NR7: sigue ruptura 30m"] = pri(f * nr(7)[:, None]); D["2 día interior: sigue ruptura 30m"] = pri(f * ((hv < h2) & (lv > l2))[:, None]); D["2 ayer rango > 1,3 ATR: contra ruptura 30m"] = pri(-f * ((hv - lv) > 1.3 * u)[:, None])
    up = np.column_stack([M.rango(570, int(b))[0] for b in T]); dn = np.column_stack([M.rango(570, int(b))[1] for b in T]); z = .05 * u[:, None]; den = ((o < hv) & (o > lv))[:, None]; a, b = hv[:, None], lv[:, None]
    D["3 falla del extremo de ayer"] = pri(np.where((up > a + z) & (C < a), -1, np.where((dn < b - z) & (C > b), 1, 0)) * den); D["4 rompe y sostiene el extremo de ayer"] = pri(np.where(C > a + z, 1, np.where(C < b - z, -1, 0)) * den)
    iv = Q._de_la_vispera(M, Q._cboe()[Q.IV[m] if corr else "vix_close"].dropna()); imp = cv * iv / 100 / 252 ** .5
    for k in (.75, 1., 1.25): x = (C - cv[:, None]) / imp[:, None]; D[f"5 pasa {k} movimientos implícitos: en contra"] = pri(np.where(x > k, -1, np.where(x < -k, 1, 0)))
    g = (o - cv) / u; D["6 salto chico 0,1-0,35: se cierra"] = F(571, -np.sign(g) * ((abs(g) > .1) & (abs(g) < .35))); D["6 salto grande >0,5: sigue"] = F(571, np.sign(g) * (abs(g) > .5))
    V = np.nansum(M.V[:, 930:960], 1); s = pd.Series(V).groupby(tr).shift(1); rv = V / rod(s, 20, "mean", 10 if not corr else 5); c10 = M.ultimo(600); d = np.sign(c10 - o) * (abs(c10 - o) > .1 * u); D["7 volumen inicial >1,3: sigue"] = F(601, d * (rv > 1.3)); D["7 volumen inicial <0,8: en contra"] = F(601, -d * (rv < .8))
    hm, lm = M.rango(690, 810); w = (hm - lm) / u; an = w < pd.Series(w).shift(1).rolling(60, min_periods=30).quantile(.4).to_numpy(); T2 = np.arange(825, 901, 15); C2 = np.column_stack([M.ultimo(int(x), int(x) - 10) for x in T2]); D["8 mediodía angosto: sigue ruptura"] = pri(np.where(C2 > hm[:, None], 1, np.where(C2 < lm[:, None], -1, 0)) * an[:, None], T2)
    x = (M.ultimo(690) - o) / u; D["9 cierre de Europa 11:30: en contra >0,4"] = F(691, -np.sign(x) * (abs(x) > .4)); D["9 cierre de Europa 11:30: a favor >0,4"] = F(691, np.sign(x) * (abs(x) > .4)); return D, cv


S = sys.argv[1]; P = pd.read_pickle(sys.argv[2]); Z = {}; N = {}; MM = {}; dif = []
for m in IND:
    M = abrir(m); N[m] = np.isfinite(M.u).sum(); i = np.arange(len(M.ses)); uc = M.u; M.u = M.u20; D, _ = ideas(M, m, False)
    for k, (t, s) in D.items():
        for st in (.3, .6):
            R = ops(M, m, i, t, s, st * M.u, K=1).set_index("ses"); q = P[k, st, m]; c = R.index.intersection(q.index); dif.append((len(R), len(q), len(c), np.abs(R.g[c] - q.g[c]).max(), (np.abs(R.g[c] - q.g[c]) > 1e-9).sum()))
    M.u = uc; D, cv = ideas(M, m, True)
    for k, (t, s) in D.items():
        for st in (.3, .6): Z.setdefault(f"{k}, stop {st}", []).append(ops(M, m, i, t, s, st * M.u))
        if k.startswith("6 salto chico"):
            for st in (.3, .6): Z.setdefault(f"{k}, stop {st}, obj cierre previo", []).append(ops(M, m, i, t, s, st * M.u, obj_px=cv))
    if m in ("NQ", "ES"): MM[m] = M
    else: del M
x = np.array(dif, float); print("igual que el original: ops mías", x[:, 0].sum(), "originales", x[:, 1].sum(), "comunes", x[:, 2].sum(), "distintas", x[:, 4].sum(), "máx dif", x[:, 3].max())
a, b = MM["NQ"], MM["ES"]; c = np.intersect1d(a.ses, b.ses); ia, ib = np.searchsorted(a.ses, c), np.searchsorted(b.ses, c); q = lambda M, i, y: (y / M.u)[i]
for corte in (600, 630, 690):
    for l, nom in ((1, "sigue"), (-1, "se cierra")):
        z = q(a, ia, a.ultimo(corte) - a.o930) - q(b, ib, b.ultimo(corte) - b.o930); s = np.nan_to_num(np.sign(z) * (abs(z) > .12) * l); y = q(a, ia, a.ultimo(955) - a.primera(a.O, corte, 5)) - q(b, ib, b.ultimo(955) - b.primera(b.O, corte, 5)); co = a.fr / a.u[ia] + b.fr / b.u[ib]; cm = a.frm / a.u[ia] + b.frm / b.u[ib]; k = (s != 0) & np.isfinite(y); nv = c >= 20200101
        me = np.where(nv, np.nanmean(y[nv]), np.nanmean(y[~nv])) * s; Z[f"10 par NQ-ES {corte}: {nom}"] = [pd.DataFrame(dict(ses=c, mer="PAR", g=s * y, n=s * y - co, nm=s * y - cm, pl=me))[k]]
F = [fila(k, R, N["NQ"]) for k, R in Z.items()] + [fila(k + " | NQ", R[0], N["NQ"]) for k, R in Z.items() if len(R) > 1]; mostrar(F, __file__.rsplit("/", 1)[0] + "/C_mecanismos.csv"); pd.to_pickle(Z, S + "/C.pkl")
