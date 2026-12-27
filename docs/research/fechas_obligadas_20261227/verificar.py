"""Rehace desde el parquet crudo los retornos de rueda en días de fecha. Uso: verificar.py. K68: excluye — un solo contrato por sesión."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path.insert(0, str(DIR)); import fechas as Q  # noqa: E402

for s in ("CL", "ES", "GC"):
    ses, X, _ = Q.mercado(s); M = Q.S.cargar_con_pasado(s, ("DESC",)); at = np.asarray(Q.S.ancho_sesion(M), float); d = pd.read_parquet(Q.ROOT / f"data/m1nt8/{s}_M1_nonadj_utc.parquet"); c = {x.lower(): x for x in d.columns}
    ts = pd.to_datetime(d[c["ts"]] if "ts" in c else d[c["timestamp"]] if "timestamp" in c else d.index, utc=True); ny = pd.DatetimeIndex(ts).tz_convert("America/New_York"); m = ny.hour * 60 + ny.minute; f = ny.year * 10000 + ny.month * 100 + ny.day; o = d[c["open"]].to_numpy()
    q = (m >= 571) & (m <= 576); a = pd.Series(o[q], f[q]).groupby(level=0).first(); q = (m >= 955) & (m <= 960); b = pd.Series(o[q], f[q]).groupby(level=0).first(); r = ((b - a).reindex(ses).to_numpy()) / at; k = np.isfinite(X[:, 1]); print(s, "días", k.sum(), "iguales", int(np.isclose(r[k], X[k, 1], atol=1e-6).sum()))
