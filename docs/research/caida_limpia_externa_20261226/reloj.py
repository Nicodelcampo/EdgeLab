"""Control de datos: cierre local del CFD contra Yahoo, corriendo la hora. El corrimiento correcto da la correlación más alta. Uso: reloj.py <carpeta de json de Yahoo> <csv del Euro Stoxx>"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import medir as ME

for n, y, tz, b in (("DAX", "GDAXI", "Europe/Berlin", 1050), ("FTSE", "FTSE", "Europe/London", 990), ("NIKKEI", "N225", "Asia/Tokyo", 900), ("STOXX", "STOXX50E", "Europe/Berlin", 1050), ("CAC", "FCHI", "Europe/Paris", 1050), ("AUSTRALIA", "AXJO", "Australia/Sydney", 960)):
    if n == "STOXX" and not Path(sys.argv[2]).exists(): continue
    r = json.load(open(f"{sys.argv[1]}/{y}.json"))["chart"]["result"][0]; c = pd.Series(r["indicators"]["quote"][0]["close"], pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(tz).strftime("%Y%m%d").astype(int)).dropna(); c = c[~c.index.duplicated()]
    M = ME.cargar(n, sys.argv[2]); i, j = np.nonzero(np.isfinite(M.C)); t = pd.to_datetime(pd.Series(M.ses[i]).astype(str)) + pd.to_timedelta(j + ME.M0, unit="m"); l = pd.DatetimeIndex(t).tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT").tz_convert(tz); m = np.asarray(l.hour * 60 + l.minute); dia = l.strftime("%Y%m%d"); o = []
    for s in (-120, -60, 0, 60, 120):
        q = (m > b + s - 10) & (m <= b + s) & ~l.isna(); h = pd.Series(M.C[i, j][q], np.asarray(dia[q]).astype(int)).groupby(level=0).last(); z = np.log(pd.concat([h, c], axis=1, keys=["h", "c"]).dropna()); r_ = z.diff().dropna(); o.append(f"{s:+}: {r_.h.corr(r_.c):.3f}")
    print(n, len(M.ses), M.ses[0], M.ses[-1], "| diferencia mediana de nivel", f"{(np.exp(z.h - z.c) - 1).abs().median():.4f}", "|", " ".join(o), flush=True)
