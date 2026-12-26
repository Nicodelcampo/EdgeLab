"""Sin mirar resultados: en qué minuto cae la publicación, cuántos días la muestran y cuánto mide el golpe. Uso: PYTHONPATH=. python previa.py"""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
for m, mi, d in (("CL", "MCL", 2), ("NG", "NG", 3)):
    M = Q.cargar(m); u = np.asarray(Q.ancho_sesion(M), float); w = pd.to_datetime(M.ses.astype(str)).dayofweek.to_numpy(); R = M.H - M.L
    print(m, "sesiones", len(u), M.ses[0], M.ses[-1], "bloques", set(M.bloque), "con ATR", np.isfinite(u).sum(), "costo base/ATR", round(np.nanmedian(costo_puntos(mi, "base") / u), 4), "desde 2020", round(np.nanmedian((costo_puntos(mi, "base") / u)[M.ses >= 20200000]), 4))
    for k in range(5): print("  día", k, "rango/ATR por minuto 10:28..10:36", np.round(np.nanmean((R / u[:, None])[w == k][:, M.col(628):M.col(637)], 0), 3), "volumen", np.round(np.nanmedian(M.V[w == k][:, M.col(628):M.col(637)], 0)))
    g = np.abs(M.ultimo(636, 631) - M.ultimo(631, 615)) / u; print("  |golpe|/ATR cuantiles 20/33/50/67/80, evento", np.round(np.nanquantile(g[w == d], [.2, .33, .5, .67, .8]), 3), "otros", np.round(np.nanquantile(g[w != d], [.2, .33, .5, .67, .8]), 3)); del M
