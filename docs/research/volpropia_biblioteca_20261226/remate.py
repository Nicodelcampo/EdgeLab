"""Paso 3: vecinas de lo que sobrevivió: umbral de volatilidad, mercado por mercado, y control con la misma exposición (mismo lado los demás días de volatilidad alta). Uso: PYTHONPATH=. python remate.py <carpeta_temporal>"""
import pickle, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from edgelab.sdk import senales as Q
t = lambda x: f"{x.mean():+.3f} t{x.mean()/x.std()*len(x)**.5:+.1f} n{len(x)}" if len(x) > 9 else f"n{len(x)}"
D, U = {}, {}
for m in ("ZN", "ZB", "EMD", "ES", "NQ", "YM", "RTY"):
    D[m] = pickle.load(open(f"{sys.argv[1]}/{m}.pkl", "rb")); M = Q.cargar(m)
    U[m] = pd.Series(Q.ancho_sesion(M) / M.previo(M.ultimo(955))).rolling(250, min_periods=100).rank(pct=True).to_numpy(); del M
def S(m, k, lo, hi, menos=None):
    d = D[m]; x = d["R"][k] - d["c"]; q = np.isfinite(x) & (U[m] > lo) & (U[m] <= hi)
    if menos: q &= ~np.isfinite(d["R"][menos])
    return pd.Series(x[q], d["ses"][q])
J = lambda ms, *a, **z: pd.concat([S(m, *a, **z) for m in ms], axis=1).mean(axis=1)
for n, ms in (("TESOROS_FIN_MES", ("ZN", "ZB")), ("IBS10*", ("EMD",)), ("IBS10", ("ES", "NQ", "YM", "RTY")), ("CAIDA_FUERTE*", ("EMD",)), ("CAIDA_FUERTE", ("ES", "NQ", "YM", "RTY"))):
    for a, b in ((500, 955), (571, 955), (720, 955)):
        k = (n, a, b); print(n, ms, a, b, "| >0,5", t(J(ms, k, .5, 1)), "| >0,6", t(J(ms, k, .6, 1)), "| >0,7", t(J(ms, k, .7, 1)), "| >0,8", t(J(ms, k, .8, 1)), "| 0-0,35", t(J(ms, k, 0, .35)), "| 0,35-0,7", t(J(ms, k, .35, .7)), "| por mercado", [t(S(m, k, .7, 1)) for m in ms] if len(ms) > 1 else "", "| comprar los demás días de vol alta", t(J(ms, ("SIEMPRE", a, b), .7, 1, menos=k)))
