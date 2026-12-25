"""Remedición de las ideas nombradas: última media hora (Gao), C2_VZ intradía, ORB de 5 y 30 minutos, EMA20, VWAP a 3 desvíos, ruptura de 24 horas y banda de ruido."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit("/", 1)[0]); from comun import *
que = sys.argv[1]; F = []; Z = {}; N = {}


def suma(k, R, m): Z.setdefault(k, []).append(R)


def eod(M, m):
    c10, c15, c1530, cp = M.ultimo(600, 590), M.ultimo(900, 890), M.ultimo(930, 920), M.nivel(M.c16); i = np.arange(len(M.ses)); r1, rp, rod = np.sign(c10 - cp), np.sign(c1530 - c15), np.sign(c1530 - cp)
    r1, rp, rod = (np.nan_to_num(x) for x in (r1, rp, rod))
    for k, s in dict(R1=r1, RP=rp, AMBAS=np.where(r1 == rp, r1, 0), DIA=rod).items(): suma("EOD " + k, ops(M, m, i, 930, s, .5 * M.u, fin=960), m)
    # causa: rebalanceo y coberturas pesan sólo si el día se movió mucho (Baltussen 2021)
    suma("EOD DIA, mov>0,5ATR", ops(M, m, i, 930, rod * (abs(c1530 - cp) > .5 * M.u), .5 * M.u, fin=960), m)


def c2vz(M, m):
    q = Q.c2_vz(M); i = np.flatnonzero(q["activa"])
    for st in (.5, 1., 0.): suma(f"C2VZ 09:31-15:55 stop {st}", ops(M, m, i, 571, 1, st * M.u[i]), m)


def orb(M, m):
    i = np.arange(len(M.ses)); H, L = M.rango(570, 575); c = M.ultimo(575, 570); o = M.o930; s = np.sign(c - o) * (abs(c - o) >= .05 * (H - L)); s = np.nan_to_num(s); full = np.isfinite(M.C[:, 930:935]).all(1); s = s * full
    suma("ORB5 stop rango", ops(M, m, i, 575, s, stop_px=np.where(s > 0, L, H)), m)
    suma("ORB5 stop 0,3 ATR", ops(M, m, i, 575, s, .3 * M.u), m); suma("ORB5 stop 0,6 ATR", ops(M, m, i, 575, s, .6 * M.u), m)
    ema = pd.DataFrame(M.C[:, 840:]).ffill(axis=1)                     # desde las 08:00, como el original
    c2 = ema.iloc[:, 1::2].T.ewm(span=20, adjust=False).mean().T.to_numpy()   # cierres de 2 minutos: 08:01, 08:03…
    for a, nom in ((15, "ORB15"), (30, "ORB30")):
        H, L = M.rango(570, 570 + a); W = M.C[:, 930 + a:1315]; f = np.where(W > H[:, None], 1, np.where(W < L[:, None], -1, 0)); hay = (f != 0).any(1); j = (f != 0).argmax(1); s = np.where(hay, f[i, j], 0).astype(float); t = 570 + a + j + 1   # se entra en el minuto siguiente al cierre que rompe
        d = np.flatnonzero((s != 0) & (t < 950)); op = np.where(s > 0, L, H); mid = (H + L) / 2
        suma(nom + " ruptura, stop opuesto", ops(M, m, d, t[d], s[d], stop_px=op[d]), m); suma(nom + " ruptura, stop mitad", ops(M, m, d, t[d], s[d], stop_px=mid[d]), m)
        if a == 30:
            k = (t[d] - 480) // 2 - 1; ev = c2[d, k]; b = (s[d] * (ev - op[d]) > 0); d2 = d[b]; suma("ORB30 retroceso EMA20, stop opuesto", ops(M, m, d2, t[d2], s[d2], lim=ev[b], stop_px=op[d2]), m)
            b = (s[d] * (ev - mid[d]) > 0); d2 = d[b]; suma("ORB30 retroceso EMA20, stop mitad", ops(M, m, d2, t[d2], s[d2], lim=ev[b], stop_px=mid[d2]), m)


def vwap(M, m):
    a, z = 930, 1315; H, L, C, V = (X[:, a:z] for X in (M.H, M.L, M.C, M.V)); tp = np.nan_to_num((H + L + C) / 3); v = np.nan_to_num(V); w = np.cumsum(v, 1); vw = np.cumsum(tp * v, 1) / w; sd = np.sqrt(np.maximum(np.cumsum(v * (tp - M.o930[:, None]) ** 2, 1) / w - (vw - M.o930[:, None]) ** 2, 0)); q = (C - vw) / np.where(sd > 0, sd, np.nan)
    HH = np.fmax.accumulate(H, 1); LL = np.fmin.accumulate(L, 1); i = np.arange(len(M.ses))
    for K in (2, 3):
        f = np.abs(q[:, 30:]) >= K; hay = f.any(1); j = 30 + f.argmax(1); d = np.flatnonzero(hay & (j < 370)); jj = j[d]; s = np.sign(q[d, jj]); VW, SD = vw[d, jj], sd[d, jj]; ex = np.where(s > 0, HH[d, jj], LL[d, jj]); t = 570 + jj + 1
        for no, ob in (("VWAP", VW), ("B1", VW + s * SD)):
            for ns, sp in (("K+1", VW + s * (K + 1) * SD), ("EXT", ex + s * .5 * SD)):
                R = ops(M, m, d, t, -s, stop_px=sp, obj_px=ob); suma(f"VWAP banda {K} rev, obj {no}, stop {ns}", R, m)
        suma(f"VWAP banda {K} rev, obj VWAP, stop 0,5 ATR", ops(M, m, d, t, -s, .5 * M.u[d], obj_px=VW), m)
        suma(f"VWAP banda {K} a favor, stop 0,5 ATR", ops(M, m, d, t, s, .5 * M.u[d]), m)


def nyo(M, m):
    # máximo y mínimo desde las t de ayer hasta las t de hoy, con el salto de empalme corregido
    i = np.arange(len(M.ses))
    for lado in (1, -1):
        s = np.zeros(len(i)); t = np.zeros(len(i), int); s0 = np.zeros(len(i)); t0 = np.full(len(i), 600)
        for h in (600, 660, 720):
            hoy, ay = M.rango(-360, h - 60), M.rango(h - 60, 1020); hi = np.fmax(hoy[0], M.nivel(ay[0])); lo = np.fmin(hoy[1], M.nivel(ay[1])); val = M.contigua; c = M.ultimo(h, h - 10); r = (c > hi) if lado > 0 else (c < lo); k = r & val & (s == 0); s[k] = lado; t[k] = h
        n = "compra" if lado > 0 else "venta"; suma(f"Ruptura 24 h {n} 10-12, stop 0,5 ATR", ops(M, m, i, t, s, .5 * M.u), m); suma(f"Ruptura 24 h {n} 10-12, stop 1 ATR", ops(M, m, i, t, s, 1. * M.u), m)


def ruido(M, m):
    """RQ5 público (Zarattini): |cierre − apertura| en 10:00, 10:30, 11:00 u 11:30 mayor que su media de 14 o 60 sesiones, del lado del VWAP."""
    tp = np.nan_to_num((M.H + M.L + M.C) / 3); v = np.nan_to_num(M.V); pv, w = np.cumsum((tp * v)[:, 930:], 1), np.cumsum(v[:, 930:], 1)
    for mem in (14, 60):
        s = np.zeros(len(M.ses)); t = np.zeros(len(M.ses), int)
        for h in (600, 630, 660, 690):
            c = M.ultimo(h, h - 10); mv = (c - M.o930) / M.o930; sg = pd.Series(abs(mv)).rolling(mem, min_periods=min(mem, 14)).mean().shift(1).to_numpy(); vw = pv[:, h - 571] / w[:, h - 571]; k = (abs(mv) > sg) & (np.sign(mv) == np.sign(c - vw)) & (s == 0); s[k] = np.sign(mv[k]); t[k] = h
        suma(f"Banda de ruido {mem} ses., stop 0,5 ATR", ops(M, m, np.arange(len(s)), t, s, .5 * M.u), m)


for m in IND:
    M = abrir(m); N[m] = np.isfinite(M.u).sum(); globals()[que](M, m); del M
for k, R in Z.items():
    F.append(fila(k + " | 4 índices", R, N["NQ"]))
    for x in R:
        if len(x): F.append(fila(k + " | " + x.mer.iloc[0], x, N[x.mer.iloc[0]]))
mostrar(F, __file__.rsplit("/", 1)[0] + f"/A_{que}.csv"); pd.to_pickle(Z, sys.argv[2] + f"/{que}.pkl")
