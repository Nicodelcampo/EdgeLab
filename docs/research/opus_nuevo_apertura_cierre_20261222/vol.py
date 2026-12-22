"""VIX y VIX9D al cierre de la sesión anterior, leídos sólo en fechas DESC (la anterior contigua)."""
import numpy as np, pandas as pd
from edgelab.sdk.datos import raiz_datos
def vix(P):
    d = pd.read_parquet(raiz_datos() / "m1nt8" / "cboe_volatility_daily.parquet", columns=["vix_close", "vix9d_close"]); d.index = pd.to_datetime(d.index).tz_localize(None); d = d.reindex(P.t)
    f = lambda x: P.previo(np.repeat(np.where(np.isfinite(P.px("15:55")[:, 0]), x, np.nan)[:, None], len(P.syms), 1))
    return f(d.vix_close.to_numpy(float)), f((d.vix9d_close / d.vix_close).to_numpy(float))
