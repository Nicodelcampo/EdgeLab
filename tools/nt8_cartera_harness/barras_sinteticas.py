"""Velas M1 sinteticas tipo NQ (paseo aleatorio con volatilidad intradia y rachas de tendencia) en horario CME Globex.
Solo para probar la maquina de ordenes del libro; no son datos de mercado. Sello = cierre de la vela (como NT8)."""
import sys, numpy as np, pandas as pd
from zoneinfo import ZoneInfo
desde, hasta, salida, semilla = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
rng = np.random.default_rng(semilla)
ny = ZoneInfo("America/New_York")
idx = pd.date_range(pd.Timestamp(desde, tz=ny), pd.Timestamp(hasta, tz=ny), freq="1min", inclusive="left")
wd, hm = idx.weekday, idx.hour * 100 + idx.minute
abierto = ~((wd == 5) | ((wd == 4) & (hm >= 1700)) | ((wd == 6) & (hm < 1800)) | ((hm >= 1700) & (hm < 1800)))
idx = idx[abierto]
n = len(idx); hm = idx.hour * 100 + idx.minute
sig = np.where((hm >= 930) & (hm < 1600), 6.0, 2.0)            # pts por minuto: RTH mas volatil
sig = sig * np.exp(rng.normal(0, 0.35, n // 390 + 1).repeat(390)[:n])   # regimen diario
deriva = np.cumsum(rng.normal(0, 0.02, n)); deriva = 0.3 * np.tanh(deriva)   # rachas de tendencia
r = rng.standard_t(4, n) * sig / np.sqrt(2) + deriva
c = 18000 + np.cumsum(r)
o = np.r_[c[0], c[:-1]]
h = np.maximum(o, c) + np.abs(rng.normal(0, 0.6, n)) * sig
l = np.minimum(o, c) - np.abs(rng.normal(0, 0.6, n)) * sig
q = lambda x: np.round(x / 0.25) * 0.25
t = ((idx.tz_convert("UTC") - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta("1s")).to_numpy() + 60
pd.DataFrame({"t": t, "o": q(o), "h": q(h), "l": q(l), "c": q(c), "v": rng.integers(50, 3000, n)}).to_csv(salida, index=False)
print(salida, n, "velas")
