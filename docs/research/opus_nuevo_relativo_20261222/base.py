"""Lectura del panel y utilidades comunes (solo DESC)."""
from pathlib import Path
import numpy as np, pandas as pd
from edgelab import costos
from edgelab.sdk.senales import MICRO
from edgelab.sdk.stats import bootstrap_p_mensual, sharpe_ic90_bloques
AQUI = Path(__file__).parent; G = np.arange(-345, 1006, 15)
FUT = ["ES", "NQ", "YM", "RTY", "EMD", "GC", "SI", "HG", "CL", "NG", "ZN", "ZB", "6E", "6B", "6J", "NKD"]; CFD = ["DEUIDXEUR", "FRAIDXEUR", "JPNIDXJPY"]
def g(h):
    m = int(h[:2]) * 60 + int(h[3:]); m = m - 1440 if m >= 1080 else m; assert (m + 345) % 15 == 0; return (m + 345) // 15
_ses = np.load(AQUI / "panel" / "ES.npz")["ses"]
SES = np.unique(np.concatenate([np.load(AQUI / "panel" / f"{s}.npz")["ses"] for s in FUT[:15]])); N = len(SES); MES = SES // 100
def _poner(ses, x, relleno=np.nan):
    i = np.searchsorted(SES, ses); ok = (i < N) & (SES[np.minimum(i, N - 1)] == ses); y = np.full((N, *x.shape[1:]), relleno, dtype=float); y[i[ok]] = x[ok]; return y
class M: pass
def leer(s):
    z = np.load(AQUI / "panel" / f"{s}.npz"); m = M(); m.s = s; m.P = _poner(z["ses"], z["P"]); m.L = np.log(m.P)
    if "sp" in z: m.sp = _poner(z["ses"], z["sp"]); m.limpia = np.ones(N, bool); m.costo = np.nanmedian(m.sp[:, g("09:30"):g("11:30")] / m.P[:, g("09:30"):g("11:30")]) + 0.00002; m.prev_ok = None
    else:
        m.limpia = _poner(z["ses"], z["limpia"], 0.0) > 0; m.atr = _poner(z["ses"], z["atr"]); m.ibs = _poner(z["ses"], z["ibs"]); m.contigua = _poner(z["ses"], z["contigua"], 0.0) > 0; m.empalme = _poner(z["ses"], z["empalme"], 0.0) > 0
        m.costo = costos.friccion_rt_puntos(MICRO.get(s, s)) / m.P[:, g("12:00")]      # fraccion del precio, ida y vuelta, una pata
    return m
def r(m, a, b): return m.L[:, g(b)] - m.L[:, g(a)]
def desvio(x, v=60):
    """Desvio de las v observaciones validas ANTERIORES (solo DESC)."""
    s = pd.Series(x); k = s.dropna(); return k.pow(2).rolling(v, min_periods=v // 2).mean().pow(.5).shift(1).reindex(s.index).to_numpy()
def previo(m, x):
    y = np.full(N, np.nan); y[1:] = x[:-1]; y[~m.contigua] = np.nan; return y       # sesion anterior contigua del propio mercado
def medir(pnl, activo, boot=False):
    """pnl neto por sesion (0 si no opera) -> resumen mensual."""
    d = np.where(activo, np.nan_to_num(pnl), 0.0); me = np.unique(MES); m = pd.Series(d).groupby(MES).sum().reindex(me).to_numpy(); sd = m.std(ddof=1); n = int(activo.sum())
    x = dict(ops=n, ops_mes=round(n / len(me), 1), por_op=round(float(d[activo].mean()) if n else np.nan, 4), sharpe=round(float(m.mean() / sd * 12 ** .5) if sd > 0 else 0, 2))
    r22 = m[me >= 202201]; x["sh22"] = round(float(r22.mean() / r22.std(ddof=1) * 12 ** .5) if r22.std() > 0 else 0, 2); o = np.sort(m)[:-3]; x["sin3"] = round(float(o.mean() / o.std(ddof=1) * 12 ** .5) if o.std() > 0 else 0, 2)
    if boot: x["p"] = round(float(bootstrap_p_mensual(m)), 4)
    return x
