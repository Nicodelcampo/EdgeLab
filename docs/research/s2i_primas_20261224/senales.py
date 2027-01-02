"""Señales swing de la víspera (ETF diarios, sólo filas DESC) llevadas a futuros. Cada una da (lado, fuerza) por sesión."""
from base import *
def _etf():
    X = {}
    for d, L in ((ROOT / "data/fabrica_primas_prop", ("GLD", "TLT", "IEF", "SHY", "HYG", "LQD", "DBC")), (ROOT / "data/macro_risk_premia", ("SLV", "USO", "FXE", "FXB", "UUP", "IDX_TNX", "IDX_IRX"))):
        for s in L:
            x = pd.read_parquet(d / f"{s}.parquet"); x.index = pd.to_datetime(x.index).tz_localize(None).normalize(); c = next(k for k in ("c", "close", "Close", "px", x.columns[0]) if k in x); x = x[x.index < "2026-10-01"]
            X[s] = x.loc[desc(x.index.strftime("%Y%m%d")), c].astype(float)
    return pd.DataFrame(X).sort_index()
C = _etf(); t0_ = C.index
def atras(n):   # precio de n ruedas atrás por calendario; si ese día no es DESC, la última fila DESC anterior (igual que opus_primas_canasta)
    k = t0_.searchsorted(t0_ - pd.to_timedelta(int(round(n * 365.25 / 252)), "D"), side="right") - 1; V = C.ffill().to_numpy(); return pd.DataFrame(np.where((k >= 0)[:, None], V[np.maximum(k, 0)], np.nan), index=t0_, columns=C.columns)
R = C.pct_change(fill_method=None); R[~np.r_[False, np.diff(t0_.to_numpy()).astype("timedelta64[D]").astype(int) <= 5]] = np.nan; V63 = R.rolling(63, min_periods=25).std()
mom = {n: C / atras(n) - 1 for n in (21, 63, 126, 252)}
sc = .5 * mom[21].sub(mom[21].SHY, axis=0) + .5 * mom[63].sub(mom[63].SHY, axis=0); BM = sc / V63
TS = sum(np.tanh((mom[n] / (V63 * n ** .5)) / 1.5) for n in mom) / 4
ra = C.HYG / C.LQD; rm = ra.rolling(63, min_periods=30).mean(); CR = (ra / rm - 1) / (ra / rm - 1).rolling(250, min_periods=60).std()
sl = (C.IDX_TNX - C.IDX_IRX).ffill(); up = (sl > 0) & (sl > sl.rolling(63, min_periods=30).mean()); st = ra < rm; W4 = pd.DataFrame(dict(ZN=.125 * up + .2 * st, ZB=.125 * up - .25 * ~up, GC=.075 * ~up + .2 * st, E6=-.1 * st)).where(rm.notna()).rename(columns={"E6": "6E"})
DE = dict(ZN="IEF", ZB="TLT", GC="GLD", SI="GLD", HG="DBC", CL="DBC"); DT = dict(ZN="IEF", ZB="TLT", GC="GLD", SI="SLV", HG="DBC", CL="USO", **{"6E": "FXE", "6B": "FXB"}); MES = dict(GC=(8, 12, 1), SI=(8, 12, 1), CL=(2, 3, 4, 5))
def vispera(p, x):   # último dato estrictamente anterior a la fecha de la sesión, de no más de 4 días
    x = x.dropna(); t = p.dt.to_numpy(); k = np.searchsorted(x.index.to_numpy(), t, "left") - 1; ok = k >= 0; k = np.maximum(k, 0); return np.where(ok & ((t - x.index.to_numpy()[k]) / np.timedelta64(1, "D") <= 4), x.to_numpy(float)[k], np.nan)
def senal(p, fam):
    s = p.sym; z = np.full(p.n, np.nan)
    if fam == "MOM_BONOS_METALES" and s in DE: v = vispera(p, BM[DE[s]]); return np.where(v > 0, 1., 0.) * np.isfinite(v), v
    if fam == "TENDENCIA_MVC1" and s in DT: v = vispera(p, TS[DT[s]]); return np.nan_to_num(np.sign(v)), np.abs(v)
    if fam == "ESTACION" and s in MES: return np.isin(p.mes % 100, MES[s]).astype(float), z
    if fam == "CREDITO" and s in ("ES", "RTY", "ZN", "ZB"): v = vispera(p, CR); return (np.where(v > 0, 1., 0.) if s in ("ES", "RTY") else np.where(v < 0, 1., 0.)), np.abs(v)
    if fam == "MACRO_RP" and s in W4: v = vispera(p, W4[s].astype(float)); return np.nan_to_num(np.sign(v)), np.abs(v)
    return None
FAMS = ("MOM_BONOS_METALES", "ESTACION", "CREDITO", "MACRO_RP", "TENDENCIA_MVC1")
