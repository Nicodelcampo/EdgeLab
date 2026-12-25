"""Remate de las dos que asoman: REFUGIO_SUELTO (bonos) y HUECO_RECHAZADO (índices). Meseta, azar y stop.
Uso: PYTHONPATH=. python remate.py"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from edgelab import costos
from edgelab.sdk import senales as Q
t_ = lambda x: x.mean() / x.std() * len(x) ** .5 if len(x) > 8 else np.nan
orb = pd.read_csv("docs/estrategias/ORB_NQ.csv.gz"); od = orb.groupby("sesion").R_bruto.sum(); rng = np.random.default_rng(11)
vix = Q._cboe()["vix_close"].dropna(); IN = ("ES", "NQ", "YM", "RTY"); BO = ("ZN", "ZB"); MM = {s: Q.cargar(s) for s in IN + BO}
U = {s: Q.ancho_sesion(M) for s, M in MM.items()}; OK = {s: M.contigua & ~M.empalme & (U[s] > 0) for s, M in MM.items()}; C = {s: costos.friccion_rt_puntos(Q.MICRO.get(s, s)) for s in MM}; CA = {s: costos.friccion_rt_puntos(Q.MICRO.get(s, s), "adverso") for s in MM}


def rend(s, a, b, stop=None):
    M = MM[s]; e = M.primera(M.O, a, 5); x = M.primera(M.O, b, 5); r = {}
    for l in (1, -1):
        g = l * (x - e) / U[s]
        if stop:
            i, j = M.col(a), M.col(b); O, W = M.O[:, i:j], (M.L if l > 0 else M.H)[:, i:j]; niv = (e - l * stop * U[s])[:, None]; toca = l * (W - niv) <= 0; k = toca.argmax(1); h = toca.any(1); ap = O[np.arange(len(O)), k]
            g = np.where(h, l * (np.where(l * (ap - niv[:, 0]) < 0, ap, niv[:, 0]) - e) / U[s], g)
        r[l] = np.where(OK[s], g, np.nan)
    return r


def serie(lado, a, b, stop=None, costo=C, desde=0, bruto=False):
    L = [];
    for s, l in lado.items(): r = rend(s, a, b, stop); y = np.where(l > 0, r[1], np.where(l < 0, r[-1], np.nan)) - (0 if bruto else costo[s] / U[s]); L.append(pd.Series(y, MM[s].ses, name=s))
    X = pd.concat(L, axis=1); return X[X.index >= desde].dropna(how="all")


def di(n, X):
    y = X.mean(axis=1); a = y.index // 10000; o = od.reindex(y.index); m = y.groupby(y.index // 100).sum(); print(f"{n:44s} ops {int(X.count().sum()):4d} días {len(y):4d} neto/op {np.nanmean(X):+.3f} por día {y.mean():+.3f} t {t_(y):+.2f} | par {t_(y[a%2==0]):+.1f} imp {t_(y[a%2==1]):+.1f} años {(y.groupby(a).mean()>0).sum()}/{a.nunique()} sin3m {(y.sum()-m.nlargest(3).sum())/len(y):+.3f} | ORB malo {y[(o<0)].mean():+.3f} (n {(o<0).sum()}) ORB bueno {y[(o>0)].mean():+.3f} sin ORB {y[o.isna()].mean():+.3f} peor {y.min():+.2f}")


def refugio(k=.08, z=.2):
    L = {}
    for s in BO:
        M = MM[s]; c = M.ultimo(960, 900); d = np.where(M.empalme, np.nan, c - M.previo(c)); L[s] = -1. * ((Q._de_la_vispera(M, vix.pct_change()) > k) & (M.previo(d) / U[s] > z))
    return L


def hueco(g=.2, t=630, x=.1):
    L = {}
    for s in IN: M = MM[s]; o = M.primera(M.O, 570, 5); gap = (o - M.previo(M.ultimo(960, 900))) / U[s]; d = (M.ultimo(t, t - 30) - o) / U[s]; L[s] = np.nan_to_num(np.sign(d) * ((abs(gap) > g) & (d * np.sign(gap) < -x)))
    return L


print("REFUGIO_SUELTO"); L = refugio(); di("centro 18:30-15:55", serie(L, -330, 955)); di("un minuto tarde", serie(L, -329, 955)); di("costo adverso", serie(L, -330, 955, costo=CA)); di("bruto", serie(L, -330, 955, bruto=True))
for a, b, n in ((-355, 955, "18:05-15:55"), (-330, 900, "18:30-15:00"), (501, 900, "08:21-15:00"), (571, 955, "09:31-15:55")): di(n, serie(L, a, b))
for q in (.5, 1.): di(f"stop {q}", serie(L, -330, 955, q))
print("meseta neto por día (t): filas VIX 5, 8, 11, 15 %; columnas bono 0, 0,1, 0,2, 0,3, 0,4"); G = []
for k in (.05, .08, .11, .15): f = [serie(refugio(k, z), -330, 955).mean(axis=1) for z in (0, .1, .2, .3, .4)]; print(k, " ".join(f"{x.mean():+.3f}({t_(x):+.1f}; {len(x)})" for x in f))
B = {s: rend(s, -330, 955)[-1] - C[s] / U[s] for s in BO}; real = serie(L, -330, 955).mean(axis=1); N = []
for _ in range(2000): p = rng.uniform(.02, .98); X = pd.concat([pd.Series(np.where(np.roll(L[s], int(p * len(L[s]))) != 0, B[s], np.nan), MM[s].ses) for s in BO], axis=1).mean(axis=1).dropna(); N.append(t_(X))
print("azar de fechas: t real %.2f, azar medio %.2f, p %.4f" % (t_(real), np.nanmean(N), (1 + np.sum(np.array(N) >= t_(real))) / 2001))
pn = pd.read_csv("docs/estrategias/PANICO.csv.gz").sesion.unique(); print("días en común con PANICO: %.2f" % np.isin(real.index, pn).mean()); di("fuera de PANICO", serie({s: L[s] * ~np.isin(MM[s].ses, pn) for s in BO}, -330, 955))

print("HUECO_RECHAZADO"); H = hueco()
for d, n in ((0, "todo"), (20200101, "2020+")): di("4 índices " + n, serie(H, 631, 955, desde=d)); di("NQ " + n, serie({"NQ": H["NQ"]}, 631, 955, desde=d)); di("NQ y ES " + n, serie({k: H[k] for k in ("NQ", "ES")}, 631, 955, desde=d))
E = 20200101; NE = {k: H[k] for k in ("NQ", "ES")}
for q in (.2, .3, .4, .6): di(f"NQ 2020+ stop {q}", serie({"NQ": H["NQ"]}, 631, 955, q, desde=E))
di("NQ 2020+ un minuto tarde", serie({"NQ": H["NQ"]}, 632, 955, desde=E)); di("NQ 2020+ adverso", serie({"NQ": H["NQ"]}, 631, 955, costo=CA, desde=E)); di("NQ 2020+ compras", serie({"NQ": H["NQ"] * (H["NQ"] > 0)}, 631, 955, desde=E)); di("NQ 2020+ ventas", serie({"NQ": H["NQ"] * (H["NQ"] < 0)}, 631, 955, desde=E))
print("meseta NQ 2020+: salto 0,1/0,15/0,2/0,3 × hora 10:00/10:15/10:30/10:45/11:00")
for g in (.1, .15, .2, .3): f = [serie({"NQ": hueco(g, t)["NQ"]}, t + 1, 955, desde=E).NQ for t in (600, 615, 630, 645, 660)]; print(g, " ".join(f"{x.mean():+.3f}({t_(x):+.1f}; {len(x)})" for x in f))
print("lo mismo hasta 2019")
for g in (.1, .2, .3): f = [(lambda x: x[x.index < E])(serie({"NQ": hueco(g, t)["NQ"]}, t + 1, 955).NQ) for t in (600, 615, 630, 645, 660)]; print(g, " ".join(f"{x.mean():+.3f}({t_(x):+.1f}; {len(x)})" for x in f))
M = MM["NQ"]; k = M.ses >= E; r = rend("NQ", 631, 955); l = H["NQ"][k]; c = (C["NQ"] / U["NQ"])[k]; r1, r2 = r[1][k], r[-1][k]; N = []
for _ in range(2000): q = np.roll(l, int(rng.integers(5, k.sum() - 5))); y = np.where(q > 0, r1, np.where(q < 0, r2, np.nan)) - c; N.append(t_(y[np.isfinite(y)]))
y = serie({"NQ": H["NQ"]}, 631, 955, desde=E).NQ; print("azar de fechas NQ 2020+: t %.2f p %.4f" % (t_(y), (1 + np.sum(np.array(N) >= t_(y))) / 2001))
ol = orb.groupby("sesion").lado.first().map({"COMPRA": 1, "VENTA": -1}).reindex(y.index); z = pd.Series(H["NQ"], M.ses).reindex(y.index); print("con ORB el mismo día: %d de %d; mismo lado %d" % (ol.notna().sum(), len(y), (ol == z).sum())); print("NQ por año", y.groupby(y.index // 10000).agg(["count", "mean"]).round(3).T.to_string())
