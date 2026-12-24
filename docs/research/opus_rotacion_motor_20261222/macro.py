"""Estados macro diarios con cierres de ETF/monedas, SÓLO filas DESC. Los retrasos y medias no cruzan huecos de bloque: se cortan al inicio de cada tramo."""
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.holdout import a5_bloque
from edgelab.sdk.datos import raiz_datos
AQ = Path(__file__).parent
SYMS = "SPY QQQ XLB XLE XLF XLI XLK XLP XLU XLV XLY EFA EEM SHY IEI IEF TLT LQD HYG GLD DBC EURUSD GBPUSD AUDUSD JPYUSD CADUSD CHFUSD NZDUSD".split()
def cargar():
    X = {}
    for s in SYMS:
        d = pd.read_parquet(raiz_datos() / "fabrica_primas_prop" / f"{s}.parquet", columns=["fecha", "c"]); f = d.fecha.astype(int).to_numpy()
        X[s] = pd.Series(d.c.to_numpy(float), index=f)
        X[s] = X[s][[x >= 20080101 and a5_bloque(int(x)) == "DESC" for x in f]]
    spy = pd.read_parquet(raiz_datos() / "fabrica_primas_prop/SPY.parquet", columns=["fecha"]).fecha.astype(int).to_numpy()   # calendario (sólo fechas)
    P = pd.DataFrame(X).reindex([x for x in spy if x in set(X["SPY"].index)]); pos = np.searchsorted(spy, P.index.to_numpy())
    tramo = pd.Series(np.cumsum(np.r_[1, np.diff(pos) != 1]), index=P.index); P = P.groupby(tramo).ffill(limit=2)
    return P, tramo
def mom(x, tramo, L, minp=10):
    """log-retorno de L ruedas, acortado al inicio del tramo si hay al menos minp."""
    lx = np.log(x); g = lx.groupby(tramo); k = g.cumcount(); a = g.shift(L); ini = g.transform("first")
    return (lx - a.where(k >= L, ini)).where(k >= min(L, minp))
def sobre_media(x, tramo, L, minp=10): return np.log(x / x.groupby(tramo).transform(lambda v: v.rolling(L, min_periods=minp).mean()))
def ret(x, tramo): return np.log(x).groupby(tramo).diff()
def z(r, n=60):
    v = r.dropna(); return (r / v.rolling(n, min_periods=min(30, n)).std().shift(1).reindex(r.index))
def estados(P, T):
    R = pd.DataFrame({c: ret(P[c], T) for c in P}); usd = np.exp(-(np.log(P[["EURUSD", "GBPUSD", "AUDUSD", "JPYUSD"]]).mean(axis=1))); cic = np.exp(np.log(P[["XLY", "XLK", "XLI"]]).mean(axis=1) - np.log(P[["XLP", "XLU", "XLV"]]).mean(axis=1))
    c60 = pd.concat([R.SPY, R.TLT], axis=1).dropna(); corr = c60.SPY.rolling(60, min_periods=30).corr(c60.TLT).reindex(P.index)
    E = {}
    for L in (5, 21, 63):
        E[f"CRED_{L}"] = mom(P.HYG / P.LQD, T, L); E[f"HYGIEF_{L}"] = mom(P.HYG / P.IEF, T, L); E[f"TLT_{L}"] = mom(P.TLT, T, L); E[f"USDBAJA_{L}"] = -mom(usd, T, L)
        E[f"DBC_{L}"] = mom(P.DBC, T, L); E[f"GLD_{L}"] = mom(P.GLD, T, L); E[f"CURVA_{L}"] = mom(P.IEI / P.TLT, T, L); E[f"CICLICO_{L}"] = mom(cic, T, L); E[f"EMFUERA_{L}"] = mom(P.EEM / P.SPY, T, L)
        E[f"SPY_{L}"] = mom(P.SPY, T, L); E[f"BONOCORR_{L}"] = E[f"TLT_{L}"] * np.sign(corr)
        v = sum(np.sign(E[f"{k}_{L}"]) for k in ("HYGIEF", "USDBAJA", "DBC", "CICLICO")); E[f"VOTO_{L}"] = v.where(v.abs() >= 2, 0).where(v.notna())
    E = pd.DataFrame(E); usdr = ret(usd, T)
    Z = pd.DataFrame(dict(TLT=z(R.TLT), HYGIEF=z(R.HYG - R.IEF), CRED=z(R.HYG - R.LQD), USD=z(usdr), GLD=z(R.GLD), DBC=z(R.DBC), CICLICO=z(ret(cic, T)), SPY=z(R.SPY), EEMSPY=z(R.EEM - R.SPY)))
    return E, Z, R
def a_sesion(x, ses, tope=4):
    """Último cierre ANTERIOR a la sesión (la sesión empieza 18:00 de la víspera), hasta `tope` días de calendario."""
    f = x.index.to_numpy(); i = np.searchsorted(f, ses, "left") - 1; ok = i >= 0; d = pd.to_datetime(ses.astype(str)); a = pd.to_datetime(f[np.maximum(i, 0)].astype(str))
    ok &= np.asarray((d - a).days) <= tope; return np.where(ok, x.to_numpy(float)[np.maximum(i, 0)], np.nan)
