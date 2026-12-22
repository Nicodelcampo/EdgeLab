"""Mapa 2: (a) senal de la vispera (1 y 5 sesiones) de A sobre B en la sesion siguiente; (b) pares como objetivo, con dos patas y dos costos."""
import numpy as np, pandas as pd
from base import *
A = {s: leer(s) for s in FUT}; anio = SES // 10000; par = anio % 2 == 0; me = np.unique(MES); im = np.searchsorted(me, MES); rng = np.random.default_rng(2)
def t_mes(x, ok):
    m = np.bincount(im[ok], x[ok], len(me)); c = np.bincount(im[ok], minlength=len(me)) > 0; m = m[c]; return m.mean() / m.std(ddof=1) * len(m) ** .5 if len(m) > 24 and m.std() > 0 else np.nan
def norm(x, m): return np.where(m.limpia, x / desvio(x), np.nan)
SIG = {}
for s, m in A.items():
    d = r(m, "09:30", "15:45"); c = m.L[:, g("15:45")]; d1 = c - previo(m, c); d1[~m.limpia] = np.nan; d5 = sum(previo(m, np.roll(d1, k)) if k else d1 for k in range(1)); q = pd.Series(d1)
    c5 = q.rolling(5, min_periods=5).sum().to_numpy().copy(); salto = np.convolve((~m.contigua).astype(int), np.ones(4, int))[:N] > 0; c5[salto] = np.nan
    SIG[s, "RTH-1"] = previo(m, norm(d, m)); SIG[s, "DIA-1"] = previo(m, norm(d1, m)); SIG[s, "5D-1"] = previo(m, norm(c5, m))
    for a, b in (("18:15", "03:00"), ("18:15", "09:15"), ("08:15", "09:45"), ("09:30", "10:30"), ("09:30", "12:00"), ("09:30", "14:00")): SIG[s, f"{a}|{b}"] = norm(r(m, a, b), m)
OBJ = {(s,): None for s in FUT}
PARES = [("NQ", "ES"), ("NQ", "YM"), ("NQ", "RTY"), ("ES", "RTY"), ("ES", "YM"), ("YM", "RTY"), ("GC", "SI"), ("GC", "HG"), ("SI", "HG"), ("CL", "HG"), ("6E", "6B"), ("6E", "6J"), ("ES", "ZN"), ("NQ", "ZN"), ("NKD", "ES"), ("ES", "GC")]
OBJ |= {p: None for p in PARES}; F = []
def objetivo(o, a, b):
    if len(o) == 1: m = A[o[0]]; y = r(m, a, b); u = desvio(y); return np.where(m.limpia, y / u, np.nan), m.costo / u
    x, z = (A[k] for k in o); rx, rz = r(x, a, b), r(z, a, b); ux, uz = desvio(rx), desvio(rz); y = rx / ux - rz / uz; u = desvio(np.where(x.limpia & z.limpia, y, np.nan)); return np.where(x.limpia & z.limpia, y / u, np.nan), (x.costo / ux + z.costo / uz) / u
cache = {}
for (sa, w), z in SIG.items():
    ent = [("18:30", "15:45"), ("09:30", "15:45"), ("09:30", "12:00")] if w.endswith("-1") else [(w.split("|")[1], "15:45")] if w.split("|")[1] >= "09:15" and w.split("|")[1] < "18" else [("03:00", "15:45"), ("03:00", "09:30")]
    for o in OBJ:
        if len(o) == 1 and not w.endswith("-1"): continue
        if len(o) == 1 and False: continue
        for a, b in ent:
            if (o, a, b) not in cache: cache[o, a, b] = objetivo(o, a, b)
            y, c = cache[o, a, b]
            zs = {"solo": z}
            if len(o) == 2 and sa == o[0]: zs["propio"] = (SIG[o[0], w] - SIG[o[1], w]) / 2 ** .5
            for modo, zz in zs.items():
                ok = np.isfinite(zz) & np.isfinite(y) & (np.abs(zz) > 1); 
                if ok.sum() < 200: continue
                q = np.sign(zz) * y; k = np.sign(np.roll(zz, 7)); okn = ok & np.isfinite(k) & (k != 0)
                F.append((sa, "-".join(o), w, a, b, modo, int(ok.sum()), t_mes(q, ok & par), t_mes(q, ok & ~par), q[ok].mean(), np.nanmean(np.broadcast_to(c, N)[ok]), t_mes(k * y, okn & par), t_mes(k * y, okn & ~par)))
T = pd.DataFrame(F, columns="A B senal desde hasta modo ops t_par t_impar bruto costo n_par n_impar".split()); T.to_parquet(AQUI / "mapa2.parquet"); T["net"] = T.bruto.abs() - T.costo
for nom, X in (("uno", T[~T.B.str.contains("-")]), ("par", T[T.B.str.contains("-")]), ("par propio", T[T.modo == "propio"])):
    X = X.copy(); X["min"] = np.where(np.sign(X.t_par) == np.sign(X.t_impar), np.minimum(X.t_par.abs(), X.t_impar.abs()), 0); nm = np.where(np.sign(X.n_par) == np.sign(X.n_impar), np.minimum(X.n_par.abs(), X.n_impar.abs()), 0)
    print("==", nom, len(X), "corr mitades", round(X.t_par.corr(X.t_impar), 3), "nulo", round(X.n_par.corr(X.n_impar), 3), "nulo top", np.sort(nm)[-5:].round(2)); print(X[X.net > 0].sort_values("min", ascending=False).head(22).round(3).drop(columns=["n_par", "n_impar"]).to_string())
