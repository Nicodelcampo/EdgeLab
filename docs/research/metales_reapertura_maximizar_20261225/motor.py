"""Regla de la reapertura en metales, con sus variantes. Minuto 0 = 18:00 NY. Sólo DESC. Sirve igual para futuros (elección) y OANDA (prueba)."""
import json, sys, warnings
from functools import lru_cache
from pathlib import Path
import numpy as np, pandas as pd
RAIZ = Path("/home/user/EdgeLab"); sys.path.insert(0, str(RAIZ))
from edgelab import costos
from edgelab.holdout import a5_bloque
AQUI = Path(__file__).parent; TMP = Path("/tmp/claude-0/-home-user-EdgeLab/c1d99ed7-90f8-5ca5-8a93-7e5ff1aefe21/scratchpad/m1"); NM = 1380; warnings.filterwarnings("ignore", message="All-NaN")
MICRO = dict(GC="MGC", SI="SIL", HG="MHG"); USD = dict(GC=10., SI=1000., HG=2500.)      # USD por punto del micro
_J = json.loads((RAIZ / "docs/research/spread_no_equity_20261217/RESULTADO.json").read_text())["instrumentos"]


def medio_spread(s, m):
    """Medio spread en ticks al minuto m (desde 18:00), medido por hora."""
    m = np.asarray(m)
    if s == "GC": return np.select([m < 5, m < 15, m < 30, m < 120, m < 360], [11.7, 6.82, 4.6, 3.97, 3.97], 3.17) / 2
    h = {int(k): v["media"] for k, v in _J[s]["por_hora_ct"].items()}; t = np.array([h.get((17 + i) % 24, 3.0) for i in range(24)]); return t[np.clip(m // 60, 0, 23)] / 2


def fijo(s): return costos.friccion_rt_ticks(MICRO[s]) - costos.spread_ticks(MICRO[s])   # comisión del micro + 2 ticks


class Panel: pass


def _arma(s, ses, O, H, L, C, V, contigua=None, empalme=None):
    O, H, L, C = (np.array(x, "f8") for x in (O, H, L, C)); q = px(O, 5)[1]          # la referencia puede llegar tarde: lo anterior a ella no dispara
    p = Panel(); p.s, p.ses = s, ses; p.q0 = q; n = np.isfinite(O).sum(1); p.O, p.H, p.L, p.C, p.V = O, H, L, C, np.nan_to_num(V); p.n = len(ses)
    r = np.nanmax(H, 1) - np.nanmin(L, 1); p.rango = r; p.u = pd.Series(r).rolling(20, min_periods=10).mean().shift(1).to_numpy()
    f = np.nanmax(H[:, 6:120], 1) - np.nanmin(L[:, 6:120], 1); p.uf = pd.Series(f).rolling(20, min_periods=10).mean().shift(1).to_numpy()
    d = pd.to_datetime(ses.astype(str)); p.dow = d.dayofweek.to_numpy(); p.sig = np.r_[False, (d[1:] - d[:-1]) <= pd.Timedelta(days=4)] if contigua is None else contigua
    p.emp = np.zeros(p.n, bool) if empalme is None else empalme; p.pos = {x: i for i, x in enumerate(ses)}
    p.F = pd.DataFrame(C).ffill(axis=1).to_numpy(); vc = np.cumsum(p.V[:, :130], 1); p.vr = vc / pd.DataFrame(vc).rolling(20, min_periods=10).mean().shift(1).to_numpy()
    return p


@lru_cache(None)
def futuro(s):
    f = TMP / f"{s}.npz"
    if not f.exists():
        from edgelab.sdk.senales import cargar
        M = cargar(s, ("DESC",)); k = np.isfinite(M.O).sum(1) > 400
        np.savez(f, ses=M.ses[k], **{c: getattr(M, c)[k, :NM].astype("f4") for c in "OHLCV"}, cont=M.contigua[k], emp=M.empalme[k])
    z = np.load(f); return _arma(s, z["ses"], *[z[c].astype("f8") for c in "OHLCV"], z["cont"], z["emp"])


FIN = dict(XAUUSD=20080220, XAGUSD=20080304, XCUUSD=20120506)


@lru_cache(None)
def oanda(s, carpeta):
    d = pd.concat([pd.read_parquet(f) for f in sorted(Path(carpeta).glob(f"{s}_*.parquet"))])
    ny = pd.to_datetime(d.time, unit="s", utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None) + pd.Timedelta(hours=6)
    ses = ny.dt.strftime("%Y%m%d").astype(int).to_numpy(); m = (ny.dt.hour * 60 + ny.dt.minute).to_numpy()
    ok = {x: a5_bloque(int(x)) == "DESC" and x <= FIN.get(s, 99999999) and pd.Timestamp(str(x)).weekday() < 5 for x in np.unique(ses)}
    k = np.array([ok[x] for x in ses]) & (m < NM); q, i = np.unique(ses[k], return_inverse=True); P = np.full((5, len(q), NM), np.nan)
    for j, c in enumerate(("open", "high", "low", "close", "volume")): P[j, i, m[k]] = d[c].to_numpy()[k]
    b = np.isfinite(P[0]).sum(1) > 200; return _arma(s, q[b], *[x[b] for x in P])


def px(O, m, esp=5):
    r = np.full(len(O), np.nan); m = np.broadcast_to(m, len(O)); i = np.arange(len(O)); q = m.copy()
    for e in range(esp): c = np.minimum(m + e, NM - 1); n = np.isnan(r); r = np.where(n, O[i, c], r); q = np.where(n & np.isfinite(r), c, q)
    return r, q


def cruza(p, p0, dist, ini, fin):
    """Primer minuto en [ini, fin) cuyo rango atraviesa p0 ± dist. Devuelve (minuto o -1, lado contrario al golpe)."""
    vale = np.arange(ini, fin)[None, :] > p.q0[:, None]
    with np.errstate(invalid="ignore"): c, v = (p.L[:, ini:fin] < (p0 - dist)[:, None]) & vale, (p.H[:, ini:fin] > (p0 + dist)[:, None]) & vale
    jc, jv = np.where(c.any(1), c.argmax(1), 9999), np.where(v.any(1), v.argmax(1), 9999); l = np.where(jc < jv, 1, np.where(jv < jc, -1, 0)); j = np.minimum(jc, jv); return np.where(l != 0, j + ini, -1), l


def ops(p, k=.2, unidad="atr", ini=6, fin=120, sal=480, atraso=1, modo="mercado", ref="1805", giro=None, objetivo=None, stop=None, k2=None, x=None, costo=True):
    """Una tabla de operaciones. objetivo: fracción del camino a la referencia (1 = referencia) o 'mas' (0,1 ATR más allá). k2: nivel de entrada con límite distinto del gatillo.
    x: matriz de precios relativos ya hecha (se dispara con cierres)."""
    n = np.arange(p.n); r5, _ = px(p.O, 5)
    if ref == "1659": a = np.r_[np.nan, p.F[:-1, 1379]]; p0 = np.where(p.sig & ~p.emp, a, np.nan)
    else: p0 = r5
    u = p.u; dist = k * (u if unidad == "atr" else p.uf)
    if x is None: j, l = cruza(p, p0, dist, ini, fin)
    else:
        with np.errstate(invalid="ignore"): z = np.abs(x[:, ini:fin]) > k
        j = np.where(z.any(1), z.argmax(1) + ini, -1); l = -np.sign(np.nan_to_num(x[n, np.maximum(j, 0)])).astype(int); l = np.where(j < 0, 0, l)
    if giro:
        W = 180                                                                 # el giro tiene hasta las 21:00
        for a in n[l != 0]:
            jj = j[a]; O, C, H, L = p.O[a, jj:W], p.C[a, jj:W], p.H[a, jj:W], p.L[a, jj:W]; s = l[a]
            if giro == "vela": q = s * (C - O) > 0
            elif giro == "retro": e = np.fmin.accumulate(L) if s > 0 else np.fmax.accumulate(H); q = s * (C - e) > .05 * u[a]
            else: q = s * (C - (p0[a] - s * dist[a])) > 0
            q = np.nan_to_num(q).astype(bool); j[a], l[a] = (jj + q.argmax(), s) if q.any() else (-1, 0)
    T = costos.tick_size(MICRO[p.s]) if p.s in MICRO else 0.
    if modo == "mercado": ent, me = px(p.O, np.where(l != 0, np.minimum(j + atraso, NM - 1), 0))
    else:                                                                       # límite en el nivel; se llena si lo pasa por un tick más; si abre ya pasado, a la apertura
        jl, ll = cruza(p, p0, dist + T, ini, fin); l, j = ll, jl; niv = p0 - l * dist; o = p.O[n, np.maximum(j, 0)]; ent = np.where(l * (o - niv) < 0, o, niv); me = j
    ex, ms = px(p.O, sal); val = (l != 0) & np.isfinite(ent) & np.isfinite(ex) & (u > 0) & ~p.emp & (me < sal); motivo = np.zeros(p.n, int)
    if objetivo is not None or stop is not None:
        for a in n[val]:
            s, i0 = l[a], me[a]; H, L, O = p.H[a, i0:sal], p.L[a, i0:sal], p.O[a, i0:sal]
            tg = np.inf if objetivo is None else s * (p0[a] - ent[a]) * (1 if objetivo == "mas" else objetivo) + (.1 * u[a] if objetivo == "mas" else 0)
            fav, con = (H - ent[a], L - ent[a]) if s > 0 else (ent[a] - L, ent[a] - H); f = np.nan_to_num(fav, nan=-9e9) > tg + T; c = np.nan_to_num(con, nan=9e9) < -(np.inf if stop is None else stop * u[a])
            if modo != "mercado": f[0] = False
            jf, jc = f.argmax() if f.any() else 9999, c.argmax() if c.any() else 9999
            if jf < jc and tg > 0: ex[a], ms[a], motivo[a] = ent[a] + s * tg, i0 + jf, 1
            elif jc < 9999: ex[a] = ent[a] - s * max(stop * u[a], -s * (O[jc] - ent[a]) if np.isfinite(O[jc]) and jc > 0 else 0); ms[a] = i0 + jc; motivo[a] = 2
    g = l * (ex - ent) / u; c = np.zeros(p.n)
    if costo and p.s in MICRO: c = (fijo(p.s) - 2 * (0.5 * (modo != "mercado") + 0.5 * (motivo == 1)) + medio_spread(p.s, np.maximum(me, 0)) * (modo == "mercado") + medio_spread(p.s, ms) * (motivo != 1)) * T / u
    return pd.DataFrame(dict(sym=p.s, i=n, ses=p.ses, lado=l, j=j, me=me, ent=ent, ex=ex, ms=ms, g=g, c=c, u=u, golpe=np.abs(ent - p0) / u, golpef=np.abs(ent - p0) / p.uf, mot=motivo))[val]


def anota(d, P, metales):
    """Contexto conocido al cierre del minuto j (se entra en j+1 o después). `P`: {símbolo: panel}; `metales`: los compañeros posibles."""
    d = d.copy()

    def mov(s, r):
        q = P[s]; a = q.pos.get(int(r.ses))
        if a is None or not q.u[a] > 0: return np.nan
        b = q.F[a, 5]; return -r.lado * (q.F[a, int(r.j)] - b) / q.u[a]                   # positivo = mismo sentido que el golpe
    R = [r for r in d.itertuples()]
    def media(v): v = [x for x in v if np.isfinite(x)]; return np.mean(v) if v else np.nan
    d["comp"] = [media([mov(s, r) for s in metales if s != r.sym]) for r in R]
    d["eur"] = [mov("6E", r) for r in R]; d["es"] = [abs(mov("ES", r)) for r in R]
    p = {s: P[s] for s in d.sym.unique()}; ev = pd.read_parquet(RAIZ / "data/m1nt8/us_market_events_calendar_2006_2026.parquet"); fed = {int(pd.Timestamp(x).strftime("%Y%m%d")) for x in ev.index[ev.is_fomc_statement_day.astype(bool)]}
    X = []
    for r in R:
        q = p[r.sym]; a = r.i; o = {}; o["vol"] = q.vr[a, int(r.j)]; o["dom"] = q.dow[a] == 0
        ok = a > 0 and q.sig[a] and not q.emp[a]; o["previo_r"] = q.rango[a - 1] / q.u[a] if ok else np.nan
        o["previo_d"] = -r.lado * (q.F[a - 1, 1379] - px(q.O[a - 1:a], 0, 10)[0][0]) / q.u[a] if ok else np.nan
        o["tarde"] = -r.lado * (q.F[a - 1, 1379] - q.F[a - 1, 1320]) / q.u[a] if ok else np.nan
        o["fed"] = (int(q.ses[a - 1]) in fed) if ok else False; X.append(o)
    return pd.concat([d.reset_index(drop=True), pd.DataFrame(X)], axis=1)


def noche(d, col=None, peso=None, reparto=True):
    """Serie por noche en ATR. reparto: promedio de los metales de esa noche; si no, suma."""
    v = (d.g - d.c) if col is None else d[col]; w = np.ones(len(d)) if peso is None else np.asarray(peso, float)
    a = (v * w).groupby(d.ses).sum(); return a / pd.Series(w, d.index).groupby(d.ses).sum() if reparto else a


def tt(x): x = np.asarray(x, float); x = x[np.isfinite(x)]; return x.mean() / x.std(ddof=1) * len(x) ** .5 if len(x) > 5 and x.std() > 0 else np.nan
