"""Lectura del panel DESC y medicion comun. 1 R = rango medio (18:00-16:40) de las 20 sesiones previas, por el multiplo del stop si lo hay.
La senal usa precios hasta el minuto T; se entra en la apertura de la vela de 5 min que empieza en T+5 (nunca antes)."""
import numpy as np, pandas as pd, datetime as dt
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo
from edgelab import costos, holdout
from edgelab.sdk.senales import MICRO
from edgelab.sdk.stats import bootstrap_p_mensual, bh_fdr
A = Path(__file__).parent; NY = ZoneInfo("America/New_York")
def mi(h): x = int(h[:2]) * 60 + int(h[3:]); return x - 1440 if x >= 1080 else x
class P:
    def __init__(s, sym):
        z = np.load(A / "panel" / f"{sym}.npz"); s.sym = sym
        for k in z.files: setattr(s, k, z[k])
        s.ses = s.ses.astype(int); assert s.ses.max() < 20261001; s.n = len(s.ses); s.fila = np.arange(s.n)
        s.f = pd.to_datetime(s.ses.astype(str)); s.dow = s.f.dayofweek.to_numpy(); s.costo = costos.friccion_rt_puntos(MICRO.get(sym, sym), "base"); s.adv = costos.friccion_rt_puntos(MICRO.get(sym, sym), "adverso")
    def m(s, h): return np.full(s.n, mi(h)) if isinstance(h, str) else np.asarray(h) + np.zeros(s.n, int)
    def px(s, h, X=None):
        """apertura de la vela de 5 min en `h` (o la siguiente si falta)"""
        j = (s.m(h) + 360) // 5; X = s.o if X is None else X; a = X[s.fila, np.clip(j, 0, 275)]; b = X[s.fila, np.clip(j + 1, 0, 275)]; return np.where(np.isfinite(a), a, b).astype(float)
    def previo(s, x): y = np.full(s.n, np.nan); y[1:] = np.asarray(x, float)[:-1]; y[~s.contigua] = np.nan; return y
@lru_cache(None)
def panel(sym): return P(sym)
@lru_cache(None)
def _loc(f, tz, h): d = dt.datetime(f // 10000, f // 100 % 100, f % 100, int(h[:2]), int(h[3:]), tzinfo=ZoneInfo(tz)).astimezone(NY); x = d.hour * 60 + d.minute; return x - 1440 if x >= 1080 else x
def lon(p, h): return np.array([_loc(int(f), "Europe/London", h) for f in p.ses])
def tok(p, h): return np.array([_loc(int(f), "Asia/Tokyo", h) for f in p.ses])
def ops(p, lado, ent, sal, filtro=None, stop=None):
    """lado: +1/-1/0 por sesion. Devuelve fecha, R bruto, costo, adverso."""
    e, x = p.px(ent), p.px(sal); je, jx = (p.m(ent) + 360) // 5, (p.m(sal) + 360) // 5; lado = np.nan_to_num(np.asarray(lado, float)); u = p.u * (stop or 1.0)
    ok = p.limpia & np.isfinite(e) & np.isfinite(x) & np.isfinite(u) & (u > 0) & (lado != 0) & (jx > je)
    if filtro is not None: ok &= np.asarray(filtro, bool)
    g = lado * (x - e); st = np.zeros(p.n, bool)
    if stop:
        J = np.arange(276)[None, :]; W = (J >= je[:, None]) & (J < jx[:, None]); ad = np.where(lado[:, None] > 0, p.l, -p.h); ap = lado[:, None] * p.o; niv = lado * e - u
        T = W & (ad <= niv[:, None]); st = T.any(1); t = T.argmax(1); q = np.minimum(niv, np.where(t > je, ap[p.fila, t], np.inf)); g = np.where(st, q - lado * e, g)
    return pd.DataFrame(dict(fecha=p.ses, sym=p.sym, lado=lado, bruto=g / u, costo=p.costo / u, adv=p.adv / u, stop=st))[ok]
MESES = None
def mide(D, meses=None):
    if len(D) < 30: return dict(n=len(D))
    D = D.assign(net=D.bruto - D.costo); me = D.fecha // 100; k = D.sym.nunique(); ms = np.unique(np.concatenate([panel(s).ses // 100 for s in D.sym.unique()])); ms = ms[(ms >= me.min())]
    dia = D.groupby("fecha")[["bruto", "net"]].mean(); m = dia.net.groupby(dia.index // 100).sum().reindex(ms, fill_value=0.).to_numpy(); t = dia.bruto.mean() / dia.bruto.std() * len(dia) ** .5
    sh = m.mean() / m.std(ddof=1) * 12 ** .5; r = m[ms >= 202201]; s3 = np.sort(m)[:-3]; an = pd.Series(m).groupby(ms // 100).sum()
    return dict(n=len(D), dm=round(len(dia) / len(ms), 2), bruto=round(D.bruto.mean(), 4), costo=round(D.costo.mean(), 4), neto=round(D.net.mean(), 4), adv=round((D.bruto - D.adv).mean(), 4), t_b=round(t, 2), sh=round(sh, 2),
        sh22=round(r.mean() / r.std(ddof=1) * 12 ** .5, 2) if len(r) > 3 and r.std() > 0 else None, no3=round(s3.mean() / s3.std(ddof=1) * 12 ** .5, 2), p=round(bootstrap_p_mensual(m, 4000), 4), anios=f"{int((an > 0).sum())}/{len(an)}", merc=f"{int((D.groupby('sym').net.mean() > 0).sum())}/{k}")
