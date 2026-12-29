"""K68: no aplica, índices de volatilidad sin contratos. Lee los once índices de CBOE (sólo cierres) y arma las medidas de IDEAS.md. Fecha del índice = día del cierre: quien las use tiene que tomar una fecha estrictamente anterior."""
from pathlib import Path
import numpy as np, pandas as pd
CINCO = ["VIX", "VXN", "RVX", "OVX", "GVZ"]


def cierres(car):
    d = {f.name.split("_")[0]: pd.read_parquet(f).close for f in sorted((Path(car) / "ext_2006").glob("*.parquet"))}; X = pd.DataFrame(d); X.index = pd.to_datetime(X.index).tz_localize(None); X = X.sort_index()
    assert len(d) == 11 and X.index.max() < pd.Timestamp("2026-10-01") and X.index.is_unique; return X[X.VIX.notna()].where(X > 0)


def percentil(x, n=250): return x.rolling(n + 1, min_periods=n // 2).rank(pct=True)


def zetas(X): d = np.log(X).diff(); return d / d.rolling(60, min_periods=40).std().shift(1)


def medidas(X):
    r = lambda a, b: percentil(np.log(X[a] / X[b])); return pd.DataFrame({"VXN/VIX": r("VXN", "VIX"), "RVX/VIX": r("RVX", "VIX"), "OVX/VIX": r("OVX", "VIX"), "GVZ/VIX": r("GVZ", "VIX"), "VIX/VIX3M": r("VIX", "VIX3M"), "VIX3M/VIX1Y": r("VIX3M", "VIX1Y"), "SKEW": percentil(X.SKEW), "Z5": percentil(zetas(X)[CINCO].mean(axis=1, skipna=False))})


def vispera(x, fechas, dias=4):
    """Último valor de una fecha estrictamente anterior a cada sesión, de hace no más de `dias` días."""
    x = x.dropna(); t = pd.DatetimeIndex(fechas); k = np.searchsorted(x.index, t, side="left") - 1; v = x.to_numpy(float)[np.maximum(k, 0)]; ok = (k >= 0) & ((t - x.index[np.maximum(k, 0)]).days <= dias); return np.where(ok, v, np.nan)
