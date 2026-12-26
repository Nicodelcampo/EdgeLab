"""Panel y medición de flujos a hora fija. Sólo DESC. Precio = apertura del primer minuto con dato en [T, T+5) (etiqueta = inicio de vela).

Unidad (ATR) = rango medio 18:00-16:40 NY de las 20 sesiones DESC previas. Minuto de sesión en hora de Nueva York: 18:00 = -360, 16:55 = 1015.
"""
import functools, sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, "/home/user/EdgeLab")
from edgelab import costos
from edgelab.holdout import a5_bloque

N3 = Path("/tmp/claude-0/-home-user-EdgeLab/c1d99ed7-90f8-5ca5-8a93-7e5ff1aefe21/scratchpad/n3")
AQUI = Path("/home/user/EdgeLab/docs/research/futuros_flujos_hora_fija_20261225")
CACHE = N3 / "panel2"; CACHE.mkdir(exist_ok=True)
M0, NM = -360, 1380
MICRO = dict(ES="MES", NQ="MNQ", YM="MYM", RTY="M2K", GC="MGC", CL="MCL", SI="SIL", HG="MHG")
COSTO_SPOT = {"usdsek": 0.06, "usdnok": 0.06}                     # ATR, supuesto (no medido); los demás pares 0,034, el costo medio de la idea original


class Panel:
    def __init__(s, sym, ses, P, u, mala, c, L=None):
        s.sym, s.ses, s.P, s.u, s.mala, s.c = sym, ses, P, u, mala, c
        s.q = pd.to_datetime(ses.astype(str), format="%Y%m%d"); s.n = len(ses)

    def px(s, m, espera=5):
        m = np.broadcast_to(np.asarray(m, float), (s.n,)); j = np.where(np.isfinite(m), m, -9999).astype(int) - M0; o = np.full(s.n, np.nan); i = np.arange(s.n)
        for k in range(espera):
            jj = j + k; ok = (jj >= 0) & (jj < NM) & np.isnan(o); o[ok] = s.P[i[ok], jj[ok]]
        return o

    def mv(s, a, b): return (s.px(b) - s.px(a)) / s.u

    def hora(s, tz, h, mi=0):
        t = (s.q + pd.Timedelta(hours=h, minutes=mi)).tz_localize(tz).tz_convert("America/New_York").tz_localize(None)
        return ((t - s.q) / pd.Timedelta(minutes=1)).to_numpy()


def _unidad(P):
    ini, fin = 0, 1000 - M0; W = P[:, ini:fin]; hay = np.isfinite(W).sum(1) > 200
    with np.errstate(all="ignore"): r = np.where(hay, np.nanmax(np.where(np.isfinite(W), W, -np.inf), 1) - np.nanmin(np.where(np.isfinite(W), W, np.inf), 1), np.nan)
    return r, pd.Series(r).rolling(20, min_periods=8).mean().shift(1).to_numpy()


@functools.lru_cache(None)
def panel(sym):
    f = CACHE / f"{sym}.npz"
    if not f.exists():
        if sym.islower():                                            # spot de histdata
            d = pd.concat([pd.read_parquet(x) for x in sorted((N3 / "hd").glob(f"{sym}_*.parquet"))]).drop_duplicates("t").sort_values("t")
            loc = pd.to_datetime(d.t.to_numpy("i8") * 60 - 5 * 3600, unit="s")   # la etiqueta de histdata es hora LOCAL de Nueva York todo el año, no EST fija (control_reloj.py)
            dia = (loc + pd.Timedelta(hours=6)).normalize(); m = ((loc - dia) / pd.Timedelta(minutes=1)).to_numpy().astype(int); s = dia.strftime("%Y%m%d").to_numpy().astype(int)
            k = (m - M0 >= 0) & (m - M0 < NM); ses, i = np.unique(s[k], return_inverse=True); P = np.full((len(ses), NM), np.nan, "f4"); P[i, m[k] - M0] = d.o.to_numpy()[k]
            bien = np.isfinite(P).sum(1) > 300; ses, P = ses[bien], P[bien]; P = np.where(np.abs(P / np.nanmedian(P, 1, keepdims=True) - 1) > .06, np.nan, P)   # ticks rotos
            mala = np.zeros(len(ses), bool)
        else:                                                        # futuros m1nt8
            from edgelab.sdk.senales import cargar
            M = cargar(sym, ("DESC",)); ses, P, mala = M.ses, M.O[:, :NM].astype("f4"), M.empalme | ~M.contigua
        assert all(a5_bloque(int(x)) == "DESC" for x in ses)
        r, u = _unidad(P); np.savez_compressed(f, ses=ses, P=P, u=u, mala=mala, r=r)
    z = np.load(f); c = COSTO_SPOT.get(sym, 0.034) if sym.islower() else None
    p = Panel(sym, z["ses"], z["P"].astype("f8"), z["u"], z["mala"], c); p.r = z["r"]
    if c is None: p.c = costos.friccion_rt_puntos(MICRO.get(sym, sym)) / p.u
    else: p.c = np.full(p.n, c)
    return p


def op(p, ent, sal, lado, atraso=0):
    """Operaciones: entra en ent+atraso, sale en sal, lado (+1 compra la serie). Descarta sesiones con empalme."""
    lado = np.broadcast_to(np.nan_to_num(np.asarray(lado, float)), (p.n,)); g = lado * (p.px(sal) - p.px(np.asarray(ent, float) + atraso)) / p.u
    k = (lado != 0) & np.isfinite(g) & np.isfinite(p.u) & (p.u > 0) & ~p.mala
    return pd.DataFrame(dict(sym=p.sym, ses=p.ses[k], g=g[k], c=np.broadcast_to(p.c, (p.n,))[k], pts=(g * p.u)[k]))


def med(d, nombre=""):
    if len(d) < 5: return dict(regla=nombre, n=len(d))
    y = d.assign(x=d.g - d.c).groupby("ses")[["g", "x"]].mean().dropna(); t = lambda v: v.mean() / v.std() * len(v) ** 0.5 if len(v) > 3 else np.nan
    a = y.index.to_numpy() // 10000; an = y.x.groupby(a).sum(); mes = y.x.groupby(y.index.to_numpy() // 100).sum()
    return dict(regla=nombre, n=len(d), dias=len(y), bruto=round(y.g.mean(), 4), tb=round(t(y.g), 2), neto=round(y.x.mean(), 4), tn=round(t(y.x), 2),
                anios=f"{(an > 0).sum()}/{len(an)}", sin10=round(y.x.sort_values()[:-10].mean(), 4) if len(y) > 15 else np.nan)


def habil_desde_fin(p):
    """1 = último día hábil (lunes a viernes) del mes."""
    f = p.q + pd.offsets.MonthEnd(0); return np.array([np.busday_count(a, b) for a, b in zip(p.q.values.astype("M8[D]"), (f + pd.Timedelta(days=1)).values.astype("M8[D]"))])


def habil_desde_inicio(p):
    return np.array([np.busday_count(a, b) + 1 for a, b in zip(p.q.values.astype("M8[M]").astype("M8[D]"), p.q.values.astype("M8[D]"))])


def firma_usd(sym):
    """+1 si comprar la serie es vender dólares."""
    return -1 if sym.startswith("usd") else 1


@functools.lru_cache(None)
def acciones_mes():
    """Movimiento del mes de las acciones de EE. UU. hasta la víspera, en rangos medios. ES desde 2006; S&P 500 al contado antes."""
    e = panel("ES"); o = pd.Series(e.px(-360, 30), e.ses); c = pd.Series(e.px(1000, 10), e.ses); r = pd.Series((c - o).to_numpy() / e.u, e.ses)
    a = r.fillna(0).groupby(r.index // 100).cumsum(); a = a.groupby(a.index // 100).shift(1)
    x = pd.read_csv(N3 / "spx.csv").set_index("ses"); m = x.index // 100; ini = x.o.groupby(m).transform("first"); rg = (x.h - x.l).groupby(m).expanding().mean().droplevel(0)
    s = ((x.c - ini) / rg).groupby(m).shift(1); s = s[s.index < 20060201]; return pd.concat([s, a[a.index >= 20060201]])
