"""Matriz sesión x hora de reloj NY o local a partir de las velas de 30 min. Todo DESC."""
import numpy as np, pandas as pd
from pathlib import Path
from edgelab import costos, holdout
from edgelab.sdk.stats import bh_fdr, bootstrap_p_mensual, mdd_acumulado
D = Path(__file__).parent / "cache"
TZ = dict(DEUIDXEUR="Europe/Berlin", FRAIDXEUR="Europe/Berlin", GBRIDXGBP="Europe/London", JPNIDXJPY="Asia/Tokyo", AUSIDXAUD="Australia/Sydney", HKGIDXHKD="Asia/Hong_Kong", USA30IDXUSD="America/New_York")
MIC = dict(ES="MES", NQ="MNQ", YM="MYM", RTY="M2K")
def dias_q(ses):
    """Días corridos desde el último fin de trimestre hasta el LUNES de esa semana (definición de la regla madre)."""
    t = pd.to_datetime(np.asarray(ses).astype(str)); lu = t - pd.to_timedelta(t.weekday, unit="D"); q = (lu.month - 1) // 3 * 3
    fin = pd.to_datetime(dict(year=lu.year, month=q + 1, day=1)) - pd.Timedelta(days=1)
    return (lu - pd.DatetimeIndex(fin)).days.to_numpy()
class Mk:
    def __init__(s, sym, reloj=None):
        """reloj: tz local o NY. Columnas = minuto del reloj desde -360 (18:00 víspera) en NY, o 0-1439 en hora local (día local)."""
        x = pd.read_parquet(D / f"{sym}.parquet"); s.sym = sym; s.dk = "slot" in x
        if s.dk:
            t = x.slot.dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.tz_localize(None); x["m"] = ((t - pd.to_datetime(x.ses.astype(str))).dt.total_seconds() // 60).astype(int)
            if reloj:
                t = x.slot.dt.tz_localize("UTC").dt.tz_convert(TZ[sym]).dt.tz_localize(None); x["ml"] = t.dt.hour * 60 + t.dt.minute; x["fl"] = t.dt.year * 10000 + t.dt.month * 100 + t.dt.day
        r = x.groupby("ses").agg(h=("h", "max"), l=("l", "min"), c=("c", "last"), n=("m", "size")); r = r[(pd.to_datetime(r.index.astype(str)).weekday < 5) & (r.n >= 20)]
        t = pd.to_datetime(r.index.astype(str)); gap = np.r_[99, np.diff(t).astype("timedelta64[D]").astype(int)]; cp = np.r_[np.nan, r.c.to_numpy()[:-1]]; emp = x.groupby("ses").empalme.first().reindex(r.index).to_numpy(bool) if "empalme" in x else np.zeros(len(r), bool)
        cp[(gap > 5) | emp] = np.nan; tr = np.fmax(r.h, np.where(np.isnan(cp), r.h, cp)) - np.fmin(r.l, np.where(np.isnan(cp), r.l, cp))
        s.atr = pd.Series(tr).rolling(20, min_periods=15).mean().shift(1).to_numpy(); s.ses = r.index.to_numpy(); s.gap = gap; s.emp = emp; s.dow = t.weekday.to_numpy(); s.me = s.ses // 100; s.dq = dias_q(s.ses); s.temp = (s.dq >= 10) & (s.dq <= 45)
        k = "ml" if (reloj and s.dk) else "m"; p = x[x.ses.isin(s.ses)]
        if k == "ml": p = p[p.fl == p.ses]
        s.P = {q: p.pivot_table(index="ses", columns=k, values=q, aggfunc="first").reindex(s.ses) for q in ("o", "h", "l", "c", *(("sp",) if s.dk else ()))}
    def ret(s, a, b, stop=None):
        """Largo de la apertura de la vela `a` al cierre de la vela que termina en `b`; en ATR. Devuelve bruto, costo, neto/stop."""
        o = s.P["o"].reindex(columns=[a]).to_numpy()[:, 0]; c = s.P["c"].reindex(columns=[b - 30]).to_numpy()[:, 0]; g = (c - o) / s.atr
        if stop:
            col = [k for k in s.P["l"].columns if a <= k < b]; mn = np.nanmin(s.P["l"][col].to_numpy(), 1); tocado = mn <= o - stop * s.atr; g = np.where(tocado, -stop, g)
        co = s.P["sp"].reindex(columns=[a, b - 30]).to_numpy().mean(1) / s.atr if s.dk else np.full(len(o), costos.friccion_rt_puntos(MIC[s.sym])) / s.atr
        ok = np.isfinite(g) & np.isfinite(co) & np.isfinite(s.atr); return np.where(ok, g, np.nan), np.where(ok, co, np.nan)
def t_(x): x = x[np.isfinite(x)]; return x.mean() / x.std(ddof=1) * np.sqrt(len(x)) if len(x) > 5 else np.nan
def mensual(ses, r, todos): return pd.Series(r).groupby(np.asarray(ses) // 100).sum().reindex(np.unique(np.asarray(todos) // 100)).fillna(0.0)
def resumen(ses, r, todos, bruto=None):
    ok = np.isfinite(r); ses, r = np.asarray(ses)[ok], np.asarray(r)[ok]; m = mensual(ses, r, todos); v = m.to_numpy(); sh = lambda z: float(z.mean() / z.std(ddof=1) * 12 ** .5) if z.std() > 0 else 0.0
    q = m[m.index >= 202200].to_numpy(); s3 = np.delete(v, np.argsort(v)[-3:]); an = pd.Series(r).groupby(ses // 10000).sum()
    return dict(n=len(r), ops_mes=round(len(r) / len(v), 1), bruto=round(float(np.nanmean(np.asarray(bruto)[ok])), 4) if bruto is not None else None, neto=round(float(r.mean()), 4), sh=round(sh(v), 2), sh22=round(sh(q), 2), sin3=round(sh(s3), 2), p=round(float(bootstrap_p_mensual(v, reps=4000)), 4), mdd=round(float(mdd_acumulado(v)), 2), anios=f"{int((an > 0).sum())}/{len(an)}")
