"""Piezas comunes: ETF diarios sólo DESC (filtrados por día al leer) y estados de las 5 familias sin rellenar con otros bloques."""
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.holdout import a5_bloque
from edgelab.sdk.stats import bh_fdr, bootstrap_p_mensual, sharpe_ic90_bloques
AQUI = Path(__file__).parent
D = Path("E:/EdgeLab-rev1206/data")
ETF = ("SPY", "QQQ", "EFA", "EEM", "GLD", "TLT", "IEF", "IEI", "SHY", "HYG", "LQD", "DBC")

def etf(campo="c", syms=ETF):
    X = {}
    for s in syms:
        d = pd.read_parquet(D / f"fabrica_primas_prop/{s}.parquet", columns=[campo]); d.index = pd.to_datetime(d.index).tz_localize(None).normalize()
        d = d[[a5_bloque(int(i.strftime("%Y%m%d"))) == "DESC" for i in d.index]]; X[s] = d[campo]
    return pd.DataFrame(X).sort_index()

def rf(idx):
    c = pd.read_parquet(D / "m1nt8/cboe_volatility_daily.parquet", columns=["risk_free_dtb3_prev"])["risk_free_dtb3_prev"]
    c.index = pd.to_datetime(c.index).tz_localize(None).normalize(); c = c[[a5_bloque(int(i.strftime("%Y%m%d"))) == "DESC" for i in c.index]]
    return (c.reindex(idx).ffill().fillna(0) / 25200).clip(lower=0)

def contigua(idx):
    """La fila anterior es la rueda previa (mismo tramo DESC): hueco de hasta 5 días corridos."""
    return np.r_[False, np.diff(idx.values).astype("timedelta64[D]").astype(int) <= 5]

def atras(C, ruedas):
    """Precio de `ruedas` ruedas atrás por calendario (1 rueda = 365,25/252 días); si ese día no es DESC, la última fila DESC anterior."""
    t = C.index - pd.to_timedelta(int(round(ruedas * 365.25 / 252)), "D"); k = C.index.searchsorted(t, side="right") - 1
    V = C.to_numpy(float); R = np.where((k >= 0)[:, None], V[np.maximum(k, 0)], np.nan)
    return pd.DataFrame(R, index=C.index, columns=C.columns)

def retornos(C):
    R = C.pct_change(fill_method=None).clip(-.2, .2); R[~contigua(C.index)] = np.nan
    return R.sub(rf(C.index), axis=0)

def score(C, n):
    m = C / atras(C, n) - 1; return m.sub(m["SHY"], axis=0)

def mensual(x, idx=None):
    s = pd.Series(np.asarray(x, float), index=pd.DatetimeIndex(idx if idx is not None else x.index)); return s.groupby(s.index.to_period("M")).sum()

def resumen(m, p=True):
    m = m.to_numpy(float) if hasattr(m, "to_numpy") else m; sh, ic = sharpe_ic90_bloques(m, reps=500 if p else 2)
    return dict(meses=len(m), media=float(m.mean()), sharpe=round(sh, 3), ic90=[round(v, 2) for v in ic] if p else None, p=bootstrap_p_mensual(m, 4000) if p else None,
                no3=round(float((lambda y: y.mean() / y.std(ddof=1) * 12 ** .5)(np.sort(m)[:-3])), 3))
