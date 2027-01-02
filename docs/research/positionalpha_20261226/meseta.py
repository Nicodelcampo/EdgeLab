"""Meseta de lo que quedó vivo y familia de momentum lento. Uso: meseta.py SALIDA.pkl. Mismo motor y mismos controles que `biblioteca`."""
# K68: excluye — usa la serie ajustada de `biblioteca`.
import sys, itertools
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from multiprocessing import Pool
import numpy as np, pandas as pd
import biblioteca as B
from biblioteca import Velas, ant, mx, mn, ema, sp

def variantes(D):
    V = {t: Velas(D, t) for t in (60, 240, 1440)}; R = {}
    ev = lambda s, x: np.where(s, x, np.nan)
    for t, n, w, rr in itertools.product((60, 240, 1440), (5, 10, 20), (2., 3., 4.), (1., 2., 3.)):
        v = V[t]; H, L = ant(mx(v.h, n)), ant(mn(v.l, n)); k = (H - L) < w * v.atr
        a, b = k & (v.l < L) & (v.c > L), k & (v.h > H) & (v.c < H); R[f"trampa|{t}|{n}|{w}|{rr}"] = ("P", v, sp(v, bs=ev(a, v.h), ss=ev(b, v.l), sL=v.l, sS=v.h, rr=rr))
    v = V[1440]; hoy = np.r_[v.o[1:], np.nan]; pr = v.h - v.l
    for k, s in itertools.product((.3, .5, .7, .9), (.5, 1.)): R[f"volat|1440|{k}|{s}"] = ("E", v, sp(v, bs=hoy + k * pr, ss=hoy - k * pr, sL=hoy + (k - s) * pr, sS=hoy - (k - s) * pr, flat=1435))
    for t, (n, m), z in itertools.product((240, 1440), ((20, 10), (55, 20), (100, 50)), (2., 4.)):
        v = V[t]; R[f"canal|{t}|{n}|{z}"] = ("P", v, sp(v, v.c > ant(mx(v.h, n)), v.c < ant(mn(v.l, n)), v.c - z * v.atr, v.c + z * v.atr, xl=v.c < ant(mn(v.l, m)), xs=v.c > ant(mx(v.h, m))))
    for t, (a, b), z in itertools.product((240, 1440), ((9, 21), (20, 50), (50, 100)), (2., 4.)):
        v = V[t]; s = ema(v.c, a) > ema(v.c, b); p = np.r_[s[0], s[:-1]]; u, w = s & ~p, ~s & p; R[f"medias|{t}|{a}|{z}"] = ("P", v, sp(v, u, w, v.c - z * v.atr, v.c + z * v.atr, xl=w, xs=u))
    return R

if __name__ == "__main__":
    B.biblioteca = variantes
    with Pool(4) as p: X = pd.concat(p.map(B.mercado, B.Q.FUTUROS_16, chunksize=1))
    X.to_pickle(sys.argv[1]); X = X[X.riesgo > 0]; c = X.costo / X.riesgo; X["b"] = X.bruto / X.riesgo; X["n"] = X.b - c; X["pn"] = X.n - X.deriva / X.riesgo; X["mes"] = X.fecha // 100
    X["g"] = X.sym.map(lambda s: "idx" if s in ("ES", "NQ", "YM", "RTY", "EMD", "NKD") else ("fx" if s[0] == "6" else ("tasas" if s[0] == "Z" else "mat")))
    def t(x, k): v = x.groupby("mes")[k].agg(["sum", "size"]); e = v["sum"] - v["size"] * x[k].mean(); return x[k].sum() / np.sqrt((e ** 2).sum())
    def f(x): e = x[x.fecha >= 20180101]; m = x.groupby("mes").n.sum(); return dict(n=len(x), bruto=x.b.mean(), neto=x.n.mean(), t=t(x, "n"), t_propio=t(x, "pn"), antes=x[x.fecha < 20180101].n.mean(), desde18=e.n.mean(), t18=t(e, "n"), **{g: y.n.mean() for g, y in x.groupby("g")}, merc=(x.groupby("sym").n.mean() > 0).sum())
    pd.set_option("display.width", 230); T = pd.DataFrame({k: f(x) for k, x in X.groupby("regla")}).T; print(T.round(3).to_string())
