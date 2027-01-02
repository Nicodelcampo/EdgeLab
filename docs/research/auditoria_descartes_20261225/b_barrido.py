"""Barrido de descartes intradía con signo flojo: épocas mezcladas, stop minúsculo, precio de CFD o víspera sin ajustar.
Se remide la regla publicada con futuros DESC, costo de micros y víspera ajustada por empalme."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit("/", 1)[0]); from comun import *
Z = {}; N = {}


def suma(k, R): Z.setdefault(k, []).append(R)


def primera(M, sube, baja, a, b):
    """Primer cierre entre los minutos a y b que supera `sube` o pierde `baja`: día, minuto de entrada y lado."""
    W = M.C[:, a + 360:b + 360]; f = np.where(W > sube[:, None], 1, np.where(W < baja[:, None], -1, 0)); d = np.flatnonzero((f != 0).any(1)); j = (f[d] != 0).argmax(1); return d, a + j + 1, f[d, j].astype(float)


def indices(M, m):
    i = np.arange(len(M.ses)); u, o = M.u, M.o930; h, l = M.rango(570, 960); hv, lv, cv = M.nivel(h), M.nivel(l), M.nivel(M.c16)
    adr = media_previa(h - l, M.contigua, 20, 5); mv = M.ultimo(630, 620) - o
    suma("BF1 10:30 a favor, mov>=0,2 rango, stop 1 rango", ops(M, m, i, 630, np.nan_to_num(np.sign(mv) * (abs(mv) >= .2 * adr)), np.nan_to_num(adr, nan=0.)))
    # Dual Thrust de 4 sesiones contiguas, 09:35 a 14:30
    X = pd.DataFrame(dict(h=h + M.off, l=l + M.off, c=M.c16 + M.off)).groupby(np.cumsum(~M.contigua)); r = lambda k, f: getattr(X[k].rolling(4), f)().reset_index(level=0, drop=True).sort_index()
    rg = np.maximum(r("h", "max") - r("c", "min"), r("c", "max") - r("l", "min")).to_numpy(); rg = M.previo(rg)
    for k in (.35, .5):
        d, t, s = primera(M, o + k * rg, o - k * rg, 575, 870); suma(f"Dual Thrust k {k}, stop igual, al cierre", ops(M, m, d, t, s, k * rg[d]))
    gap = o - cv; g = np.nan_to_num(abs(gap) / u)
    for a, b in ((.1, .3), (.3, .6), (.6, 9.9)):
        s = np.nan_to_num(np.sign(gap)) * ((g >= a) & (g < b)); suma(f"Salto {a}-{b} ATR a favor, stop 0,5 ATR", ops(M, m, i, 571, s, .5 * u)); suma(f"Salto {a}-{b} ATR en contra, stop 0,5 ATR, obj cierre", ops(M, m, i, 571, -s, .5 * u, obj_px=cv))
        suma(f"Salto {a}-{b} original: relleno, stop medio salto", ops(M, m, i, 571, -s, stop_px=o + s * .5 * abs(gap), obj_px=cv))
    d, t, s = primera(M, hv, lv, 600, 900); den = (o[d] < hv[d]) & (o[d] > lv[d]); mid = (hv + lv) / 2
    suma("Rompe extremo de ayer, stop mitad de ayer, al cierre", ops(M, m, d, t, s, stop_px=mid[d])); suma("Rompe extremo de ayer, obj 1R", ops(M, m, d, t, s, stop_px=mid[d], obj_px=None, obj=np.nan_to_num(s * (M.ultimo(960)[d] * 0 + np.where(s > 0, hv[d], lv[d]) - mid[d]))))
    suma("Rompe extremo de ayer abriendo adentro, stop 0,5 ATR", ops(M, m, d[den], t[den], s[den], .5 * u[d[den]]))
    H, L = M.rango(492, 552); W1, W2 = M.H[:, 930:1290], M.L[:, 930:1290]; f = np.where(W1 >= H[:, None], 1, np.where(W2 <= L[:, None], -1, 0)); d = np.flatnonzero((f != 0).any(1)); j = (f[d] != 0).argmax(1); s = f[d, j].astype(float); C = M.C[d, 930:1290]; den = (C < H[d, None]) & (C > L[d, None]) & (np.arange(360)[None] >= j[:, None]); k = den.any(1); e = den.argmax(1)
    d, s, e = d[k], s[k], e[k]; R = H - L; suma("Pre-rango 08:12: barre y vuelve al otro extremo", ops(M, m, d, 571 + e, -s, stop_px=np.where(s > 0, H[d] + .25 * R[d], L[d] - .25 * R[d]), obj_px=np.where(s > 0, L[d], H[d])))
    H, L = M.rango(570, 630); d, t, s = primera(M, H, L, 630, 720); suma("ORB60, stop opuesto, al cierre", ops(M, m, d, t, s, stop_px=np.where(s > 0, L[d], H[d])))
    md, mdv = (H + L) / 2, M.nivel((H + L) / 2); k = np.sign(md[d] - mdv[d]) == s; suma("ORB60 con sesgo del medio previo, stop opuesto", ops(M, m, d[k], t[k], s[k], stop_px=np.where(s > 0, L[d], H[d])[k]))
    d, t, s = primera(M, H, L, 630, 780); suma("IB: contra la ruptura, stop 0,5 ATR", ops(M, m, d, t, -s, .5 * u[d]))
    H, L = M.rango(630, 750); d, t, s = primera(M, H, L, 750, 840); suma("Ruptura 10:30-12:30 en la tarde, stop 0,5 ATR", ops(M, m, d, t, s, .5 * u[d]))
    H, L = M.rango(570, 600); d, t, s = primera(M, H, L, 600, 720); suma("ORB30 objetivo 1R", ops(M, m, d, t, s, stop_px=np.where(s > 0, L[d], H[d]), obj=(H - L)[d]))
    iv = Q._de_la_vispera(M, Q._cboe()[Q.IV[m]]) / 100 / 252 ** .5 * cv; d, t, s = primera(M, cv + iv, cv - iv, 600, 900); suma("Rompe 1 movimiento implicito: sigue, stop 0,5 ATR", ops(M, m, d, t, s, .5 * u[d])); suma("Rompe 1 movimiento implicito: en contra, stop 0,5 ATR", ops(M, m, d, t, -s, .5 * u[d]))
    d = np.flatnonzero(Q.pre_fomc(M)["activa"]); suma("Dia de la Fed 09:30-13:55, sin stop", ops(M, m, d, 570, 1, fin=835))
    x = M.primera(M.O, 955, 5) - o; x = M.previo(x / u); q = pd.Series(x).rolling(250, min_periods=60).quantile(1 / 3).shift(1).to_numpy(); d = np.flatnonzero(x < q); suma("Compra 01:30-03:30 tras dia de venta", ops(M, m, d, 90, 1, fin=210))


def oro(M, m):
    i = np.arange(len(M.ses)); u = M.u
    suma("Oro: vende 03:00-10:00 (hacia el fix PM)", ops(M, m, i, 180, -1, .75 * u, fin=600)); suma("Oro: vende 07:00-10:00", ops(M, m, i, 420, -1, .75 * u, fin=600)); suma("Oro: vende 02:00-05:30 (hacia el fix AM)", ops(M, m, i, 120, -1, .75 * u, fin=330))
    x = np.nan_to_num(M.ultimo(570) - M.primera(M.O, -360, 15)) / u; x = np.nan_to_num(x); suma("Oro: noche >0,25 ATR, sigue 09:30-13:30", ops(M, m, i, 570, np.sign(x) * (abs(x) > .25), .75 * u, fin=810)); suma("Oro: noche >0,25 ATR, en contra 09:30-13:30", ops(M, m, i, 570, -np.sign(x) * (abs(x) > .25), .75 * u, fin=810))
    suma("Oro: noche marca la tarde 10:00-15:55", ops(M, m, i, 600, np.sign(x), .75 * u))


def main():
    for m in (("GC",) if sys.argv[1] == "oro" else IND):
        M = abrir(m); N[m] = np.isfinite(M.u).sum(); (oro if m == "GC" else indices)(M, m); del M
    F = []
    for k, R in Z.items():
        F.append(fila(k + " | todos", R, max(N.values())))
        for x in R:
            if len(x) and len(R) > 1: F.append(fila(k + " | " + x.mer.iloc[0], x, N[x.mer.iloc[0]]))
    mostrar(F, __file__.rsplit("/", 1)[0] + f"/B_{sys.argv[1]}.csv"); pd.to_pickle(Z, sys.argv[2] + f"/B_{sys.argv[1]}.pkl")


main()
