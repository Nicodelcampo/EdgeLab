"""Cuánto deja cada pista propia si se la corta en una sola parte de la sesión, y cuánto se parecen los días. Neto por día, ATR, micros."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from edgelab import costos
from edgelab.sdk import senales as Q
t_ = lambda x: x.mean() / x.std() * len(x) ** .5
P = "PANICO REVERSION_DE_DIA DEVUELVE SKEW25 PRIMA_QQQ NOCHE_ARRIBA IBS_CON_MIEDO ORB_NQ".split(); IN = ("ES", "NQ", "YM", "RTY"); MM = {s: Q.cargar(s) for s in IN}; O = {e: pd.read_csv(f"docs/estrategias/{e}.csv.gz") for e in P}
vix = Q._cboe()["vix_close"].dropna(); G = {}; S = {}
for e in P:
    f = []
    for a, b, n in ((-355, 180, "18:05-03:00"), (-355, 565, "18:05-09:25"), (571, 955, "09:31-15:55"), (840, 930, "14:00-15:30")):
        L = []
        for s, M in MM.items():
            x = O[e][O[e].mercado == s].drop_duplicates("sesion").set_index("sesion").lado.map({"COMPRA": 1., "VENTA": -1.}).reindex(M.ses).to_numpy(); u = Q.ancho_sesion(M); L.append(pd.Series((x * (M.primera(M.O, b, 5) - M.primera(M.O, a, 5)) - costos.friccion_rt_puntos(Q.MICRO[s])) / u, M.ses))
        y = pd.concat(L, axis=1).mean(axis=1).dropna(); r = y[y.index >= 20200101]; f.append(f"{n} {y.mean():+.3f} (t {t_(y):+.1f}; 2020+ {r.mean():+.3f})")
        if n == "09:31-15:55": G[e] = y
    v = pd.Series(Q._de_la_vispera(MM["ES"], vix / vix.rolling(10).mean()), MM["ES"].ses); w = O[e].groupby("sesion").R_bruto.mean(); S[e] = w; q = v.reindex(w.index) > 1.1; print(f"{e:17s} días con miedo {q.mean():.2f}; R bruto con {w[q].mean():+.3f} sin {w[~q].mean():+.3f} | " + " | ".join(f))
o = S["ORB_NQ"]; print("en días malos de ORB, R bruto de cada pista:", {e: (round(x[x.index.isin(o[o < 0].index)].mean(), 3), int(x.index.isin(o[o < 0].index).sum())) for e, x in S.items() if e != "ORB_NQ"})
F = pd.DataFrame(S).reindex(MM["ES"].ses).fillna(0); print("correlación diaria con ceros\n" + F.corr().round(2).to_string())
