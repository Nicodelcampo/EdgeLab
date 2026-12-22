"""Mapa adelanto-rezago: la sorpresa de A en una ventana (sola o neta de B) predice a B despues? Seleccion en anios pares, lectura en impares y al reves."""
import json, itertools, numpy as np, pandas as pd
from base import *
A = {s: leer(s) for s in FUT + CFD}
V = [("18:15", "03:00"), ("03:00", "08:15"), ("18:15", "09:30"), ("08:15", "09:45"), ("09:30", "10:30"), ("10:30", "12:00"), ("09:30", "12:00"), ("12:00", "14:00"), ("09:30", "14:00")]
OB = list(A); fil = []; anio = SES // 10000; par = anio % 2 == 0; me = np.unique(MES); im = np.searchsorted(me, MES)
def t_mes(x, ok):
    m = np.bincount(im[ok], x[ok], len(me)); c = np.bincount(im[ok], minlength=len(me)) > 0; m = m[c]; return m.mean() / m.std(ddof=1) * len(m) ** .5 if len(m) > 24 and m.std() > 0 else np.nan
nulo = []; rng = np.random.default_rng(1)
for a, b in V:
    Z = {}
    for s, m in A.items(): x = r(m, a, b); Z[s] = np.where(m.limpia, x / desvio(x), np.nan)
    hor = ["15:45"] + ([f"{int(b[:2]) + 2:02d}:{b[3:]}"] if int(b[:2]) + 2 < 15 else [])
    for sb in OB:
        B = A[sb]
        for h in hor:
            y = r(B, b, h); u = desvio(y); yn = np.where(B.limpia, y / u, np.nan); c = B.costo / u
            for sa in OB:
                if sa == sb: continue
                for modo in ("solo", "neto"):
                    z = Z[sa] if modo == "solo" else (Z[sa] - Z[sb]) / 2 ** .5
                    ok = np.isfinite(z) & np.isfinite(yn) & (np.abs(z) > 1)
                    if ok.sum() < 200: continue
                    q = np.sign(z) * yn; tp, ti = t_mes(q, ok & par), t_mes(q, ok & ~par); w = np.sign(np.nansum(q[ok]))
                    corr = np.roll(np.sign(z), 7); okn = np.isfinite(corr) & (corr != 0) & ok
                    fil.append((sa, sb, a, b, h, modo, int(ok.sum()), tp, ti, float(q[ok].mean()), float(np.nanmean(np.broadcast_to(c, N)[ok])), t_mes(corr * yn, okn & par), t_mes(corr * yn, okn & ~par)))
T = pd.DataFrame(fil, columns="A B desde hasta sale modo ops t_par t_impar bruto costo n_par n_impar".split()); T.to_parquet(AQUI / "mapa.parquet")
print("pruebas", len(T), "corr t entre mitades", round(T.t_par.corr(T.t_impar), 3), "nulo", round(T.n_par.corr(T.n_impar), 3))
for k in (2, 2.5, 3): 
    s = T[T.t_par.abs() > k]; n = T[T.n_par.abs() > k]; print(f"|t_par|>{k}: {len(s)} casos, acierta signo {np.mean(np.sign(s.t_par) == np.sign(s.t_impar)):.2f}, t otra mitad {np.mean(np.sign(s.t_par) * s.t_impar):.2f} | nulo {len(n)}, {np.mean(np.sign(n.n_par) * n.n_impar):.2f}")
T["net"] = T.bruto.abs() - T.costo; T["min"] = np.where(np.sign(T.t_par) == np.sign(T.t_impar), np.minimum(T.t_par.abs(), T.t_impar.abs()), 0)
print(T[(T.net > 0)].sort_values("min", ascending=False).head(45).round(3).drop(columns=["n_par", "n_impar"]).to_string())
print("nulo max min", np.sort(np.where(np.sign(T.n_par) == np.sign(T.n_impar), np.minimum(T.n_par.abs(), T.n_impar.abs()), 0))[-10:].round(2))
print("por tipo de fuente", T.groupby("A")["min"].mean().round(2).to_dict())
