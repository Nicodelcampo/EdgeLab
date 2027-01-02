"""Panel, costos y las 116 variantes de LECTURA.md. Minuto 0 = 18:00 NY; precios de apertura del minuto; sólo DESC."""
import json, sys, warnings
from functools import lru_cache
from pathlib import Path
import numpy as np, pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar
RAIZ = Path("/home/user/EdgeLab"); sys.path.insert(0, str(RAIZ))
from edgelab import costos
from edgelab.holdout import a5_bloque
AQUI = Path(__file__).parent; SC = Path("/tmp/claude-0/-home-user-EdgeLab/c1d99ed7-90f8-5ca5-8a93-7e5ff1aefe21/scratchpad"); TMP = SC / "m3"
NM = 1380; MICRO = dict(GC="MGC", SI="SIL", HG="MHG"); warnings.filterwarnings("ignore")
H = lambda s: (int(s[:2]) * 60 + int(s[3:]) - 1080) % 1440
_J = json.loads((RAIZ / "docs/research/spread_no_equity_20261217/RESULTADO.json").read_text())["instrumentos"]


def medio_spread(s, m):
    m = np.asarray(m)
    if s == "GC": return np.select([m < 5, m < 15, m < 30, m < 540, m < 860], [11.7, 6.8, 4.6, 4.0, 3.2], costos.spread_ticks("MGC")) / 2
    h = _J[s]["por_hora_ct"]; t = np.array([h[str((17 + i) % 24)]["media"] if str((17 + i) % 24) in h else 3.0 for i in range(24)]); return t[np.clip(m // 60, 0, 23)] / 2


def costo(s, a, b, u):
    """Costo de ida y vuelta en ATR: comisión y deslizamiento del micro más medio spread en cada punta, a su hora."""
    if s not in MICRO: return np.zeros(np.broadcast(np.asarray(a), u).shape)
    k = MICRO[s]; return (costos.friccion_rt_ticks(k) - costos.spread_ticks(k) + medio_spread(s, a) + medio_spread(s, b)) * costos.tick_size(k) / u


class P: pass


def arma(s, ses, O, Hi, L, C, V, cont, emp):
    p = P(); p.s, p.ses, p.O, p.H, p.L, p.V, p.emp = s, ses, O, Hi, L, np.nan_to_num(V), emp; p.n = len(ses); p.C = pd.DataFrame(C).ffill(axis=1).to_numpy()
    d = pd.to_datetime(ses.astype(str)); p.d = d; p.cont = np.r_[False, (d[1:] - d[:-1]) <= pd.Timedelta(days=4)] & cont
    h, l = np.nanmax(Hi, 1), np.nanmin(L, 1); p.u = pd.Series(h - l).rolling(20, min_periods=10).mean().shift(1).to_numpy(); c = p.C[:, 1364]; p.ibs = (c - l) / (h - l)
    v = pd.DataFrame(O[:, :60]).bfill(axis=1).to_numpy()[:, 0]; ap = pd.DataFrame(O).bfill(axis=1).to_numpy()[:, 0]; p.r = (c - ap) / p.u; p.r_mala = (c - v) / p.u;   # r_mala: primera versión, vacía si no había vela de 18:00 a 18:59
    p.fin = (p.C[:, H("13:24")] - p.C[:, H("12:54")]) / p.u; return p


@lru_cache(None)
def fut(s):
    from edgelab.sdk.senales import cargar
    M = cargar(s, ("DESC",)); k = np.isfinite(M.O).sum(1) > 400; return arma(s, np.asarray(M.ses)[k], *[np.asarray(getattr(M, c))[k, :NM].astype("f4") for c in "OHLCV"], np.asarray(M.contigua)[k], np.asarray(M.empalme)[k])


@lru_cache(None)
def oanda(s):
    d = pd.concat([pd.read_parquet(f) for f in sorted((SC / "n4").glob(f"{s}_*.parquet"))]); ny = pd.to_datetime(d.time, unit="s", utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None) + pd.Timedelta(hours=6)
    ses = ny.dt.strftime("%Y%m%d").astype(int).to_numpy(); m = (ny.dt.hour * 60 + ny.dt.minute).to_numpy(); ok = {x: a5_bloque(int(x)) == "DESC" and pd.Timestamp(str(x)).weekday() < 5 for x in np.unique(ses)}
    k = np.array([ok[x] for x in ses]) & (m < NM); q, i = np.unique(ses[k], return_inverse=True); A = np.full((5, len(q), NM), np.nan, "f4")
    for j, c in enumerate(("open", "high", "low", "close", "volume")): A[j, i, m[k]] = d[c].to_numpy()[k]
    b = np.isfinite(A[0]).sum(1) > 200; return arma(s, q[b], *[x[b] for x in A], np.ones(b.sum(), bool), np.zeros(b.sum(), bool))


def px(O, m, esp=5):
    r = np.full(len(O), np.nan); m = np.broadcast_to(m, len(O)); i = np.arange(len(O))
    for e in range(esp): c = np.minimum(m + e, NM - 1); r = np.where(np.isnan(r), O[i, c], r)
    return r


def ventana(p, a, b, h=1, tarde=0):
    """Comprado desde el minuto a de la sesión i hasta el b de la i+h-1: (bruto en ATR, costo). NaN si hay hueco o cambio de contrato."""
    e, s = px(p.O, a + tarde), px(p.O, b); j = np.arange(p.n) + h - 1; v = j < p.n; j = np.minimum(j, p.n - 1); ok = v.copy()
    for q in range(1, h): t = np.minimum(np.arange(p.n) + q, p.n - 1); ok &= p.cont[t] & ~p.emp[t]
    return np.where(ok, (s[j] - e) / p.u, np.nan), costo(p.s, a, b, p.u)


prev = lambda p, x: np.where(p.cont, np.r_[np.nan, np.asarray(x, float)[:-1]], np.nan)      # valor de ayer, sólo si ayer es contigua


@lru_cache(None)
def impulsor(k):
    """Movimiento de la sesión en desvíos de las 60 previas: ES, 6E, ZN (18:00 a 16:45) o VIX (cierre contra cierre)."""
    if k == "VIX":
        v = pd.read_parquet(RAIZ / "data/m1nt8/cboe_volatility_daily.parquet", columns=["vix_close"]).vix_close.dropna(); s = v.index.strftime("%Y%m%d").astype(int); r = v.pct_change(); x = pd.DataFrame(dict(r=r.to_numpy(), z=(r / r.rolling(60).std().shift(1)).to_numpy()), index=s); return x[[a5_bloque(int(q)) == "DESC" for q in x.index]]
    p = fut(k); r = pd.Series(p.r, index=p.ses); return pd.DataFrame(dict(r=r, z=r / r.rolling(60, min_periods=30).std().shift(1)))


def dia(p):
    """Estados del calendario de cada sesión."""
    fer = USFederalHolidayCalendar().holidays("2004-01-01", "2026-12-31"); b = pd.bdate_range("2004-01-01", "2026-12-31").difference(fer); k = pd.Series(b, index=b); g = k.groupby([b.year, b.month]); n1 = g.cumcount() + 1; n2 = g.cumcount(ascending=False) + 1
    a, z = n1.reindex(p.d).to_numpy(), n2.reindex(p.d).to_numpy(); return dict(ult2=z <= 2, prim3=a <= 3, venc=z == 4, post=z == 3, viernes=p.d.dayofweek.to_numpy() == 4, lunes=p.d.dayofweek.to_numpy() == 0)


def ctx(p):
    """Tres contextos del ORB de NQ, conocidos a las 08:20: ayer de ida y vuelta, VIX sin salto y noche con signo."""
    pct = lambda x: pd.Series(x).rolling(250, min_periods=60).rank(pct=True).to_numpy(); c = pd.DataFrame(p.C[:, 14::15]); e = c.T.ewm(span=20, adjust=False).mean().T.to_numpy(); n = c.shape[1]; w = slice(57, 78)
    hi, lo = np.nanmax(p.H.reshape(p.n, n, 15), 2), np.nanmin(p.L.reshape(p.n, n, 15), 2); t = ((hi[:, w] >= e[:, w]) & (lo[:, w] <= e[:, w])).sum(1).astype(float); x = prev(p, t)
    v = prev(p, impulsor("VIX").r.reindex(p.ses).to_numpy()); return pct(x) > .5, pct(v) < .6, (p.C[:, H("08:20") - 1] - pd.DataFrame(p.O).bfill(axis=1).to_numpy()[:, 0]) / p.u


@lru_cache(None)
def orb(s, n, fin, tarde=0, stop=.4):
    p = fut(s) if s in MICRO else oanda(s); A = H("08:20"); F = H(fin); aye, cal, noc = ctx(p); out = []; hi, lo = np.nanmax(p.H[:, A:A + n], 1), np.nanmin(p.L[:, A:A + n], 1); C5 = p.C[:, A + n + 4:F - 30:5]
    for d in np.flatnonzero(np.isfinite(p.u) & np.isfinite(hi)):
        f = np.flatnonzero((C5[d] > hi[d]) | (C5[d] < lo[d]))
        if not len(f): continue
        m = A + n + 5 * (f[0] + 1); s0 = 1 if C5[d, f[0]] > hi[d] else -1; k = m + tarde; o = p.O[d, k:k + 5]; o = o[np.isfinite(o)]
        if not len(o): continue
        e = float(o[0]); q = p.O[d, F:F + 5]; q = q[np.isfinite(q)]; x = float(q[0]) if len(q) else float(p.C[d, F]); g = []
        for l in (s0, -s0):
            niv = e - l * stop * p.u[d]; t = np.flatnonzero((p.L[d, k:F] <= niv) if l > 0 else (p.H[d, k:F] >= niv)); y = x
            if len(t): a = p.O[d, k + t[0]]; y = min(niv, a) if l > 0 else max(niv, a)
            g.append(l * (y - e) / p.u[d])
        out.append((s, int(p.ses[d]), s0, g[0], g[1], float(costo(s, k, F, p.u[d:d + 1])[0]), int(aye[d]) + int(cal[d]) + int(s0 * noc[d] > .1)))
    return pd.DataFrame(out, columns=["sym", "ses", "lado", "bruto", "otro", "costo", "ctx"])


def ops(p, sel, lado, a, b, h=1, tarde=0):
    g, c = ventana(p, a, b, h, tarde); sel = np.asarray(sel) & np.isfinite(g); l = np.broadcast_to(lado, p.n); return pd.DataFrame(dict(sym=p.s, ses=p.ses[sel], lado=l[sel], bruto=(l * g)[sel], costo=c[sel]))


NOC, DIA_ = (H("18:31"), H("08:15")), (H("08:21"), H("13:25"))


def lista():
    """Nombre -> función(p, tarde) que devuelve operaciones. Las de razón (H) van aparte."""
    V = {}; W = dict(noche=NOC, dia=DIA_)
    for n in (15, 30, 60):
        for f in ("13:25", "15:55"):
            for c in (0, 2): V[f"A|orb{n}|{f}|ctx>={c}"] = lambda p, t=0, n=n, f=f, c=c: orb(p.s, n, f, t).query("ctx>=@c")
    for l in (1, -1):
        for q in (.1, .2):
            for fi in (0, 1):
                for w in W: V[f"B|{'compra' if l > 0 else 'vende'}|ibs{q}|fin{fi}|{w}"] = lambda p, t=0, l=l, q=q, fi=fi, w=w: ops(p, ((prev(p, p.ibs) < q) if l > 0 else (prev(p, p.ibs) > 1 - q)) & ((l * prev(p, p.fin) < -.1) if fi else True), l, *W[w], 1, t)
    def suma10(p): x = pd.Series(p.r).rolling(10).sum().to_numpy(); return prev(p, x)
    CO = dict(siempre=lambda p: np.ones(p.n, bool), ayer_cayo=lambda p: prev(p, p.r) < -.5, alza10=lambda p: suma10(p) > 0, vix=lambda p: prev(p, impulsor("VIX").r.reindex(p.ses)) > .05, dolar=lambda p: prev(p, impulsor("6E").r.reindex(p.ses)) > 0)
    for e in ("18:31", "20:01"):
        for x in ("03:00", "08:15"):
            for c in CO: V[f"C|{e}-{x}|{c}"] = lambda p, t=0, e=e, x=x, c=c: ops(p, CO[c](p), 1, H(e), H(x), 1, t)
    for k in ("ES", "6E", "ZN", "VIX"):
        for w in W:
            for g in (1, -1): V[f"D|{k}|{w}|{'sigue' if g > 0 else 'contra'}"] = lambda p, t=0, k=k, w=w, g=g: (lambda z: ops(p, np.abs(z) > 1.5, g * np.nan_to_num(np.sign(z)), *W[w], 1, t))(prev(p, impulsor(k).z.reindex(p.ses)))
    for th in (.1, .2):
        for x in ("02:00", "08:15"): V[f"E|{th}|{x}"] = lambda p, t=0, th=th, x=x: (lambda z: ops(p, np.abs(z) > th, np.nan_to_num(np.sign(z)), H("21:31"), H(x), 1, t))((p.C[:, H("21:29")] - px(p.O, H("21:00"))) / p.u)
    for k in ("ult2", "prim3", "venc", "post", "viernes", "lunes"):
        for w, z in dict(sesion=(H("18:31"), H("15:55")), dia=DIA_).items():
            for l in (1, -1): V[f"F|{k}|{w}|{'compra' if l > 0 else 'vende'}"] = lambda p, t=0, k=k, z=z, l=l: ops(p, dia(p)[k], l, *z, 1, t)
    def tres(p): n = pd.Series(p.r < 0).rolling(3).sum().to_numpy() == 3; return prev(p, n & p.cont & np.r_[False, p.cont[:-1]]) == 1
    G = dict(ibs=(lambda p: prev(p, p.ibs) < .2, 1), tres=(tres, 1), alza_y_cayo=(lambda p: (suma10(p) > 0) & (prev(p, p.r) < -.3), 1), ibs_vende=(lambda p: prev(p, p.ibs) > .8, -1))
    for k in G:
        for h in (1, 3, 5): V[f"G|{k}|{h}"] = lambda p, t=0, k=k, h=h: ops(p, G[k][0](p), G[k][1], H("18:31"), H("15:55"), h, t)
    return V


def razon(a, b, h, g, tarde=0):
    """g=1: converge (compra el que quedó atrás). Bruto y costo son la suma de las dos patas, cada una de 1 ATR."""
    q = np.intersect1d(a.ses, b.ses); ia, ib = np.searchsorted(a.ses, q), np.searchsorted(b.ses, q); d = pd.Series(a.r[ia] - b.r[ib]); s10 = d.rolling(10).sum(); z = (s10 / s10.rolling(60, min_periods=30).std().shift(1)).shift(1).to_numpy()
    ga, ca = ventana(a, *(H("18:31"), H("15:55")), h, tarde); gb, cb = ventana(b, *(H("18:31"), H("15:55")), h, tarde); x = ga[ia] - gb[ib]; k = (np.abs(z) > 1.5) & np.isfinite(x) & a.cont[ia] & b.cont[ib]; l = -g * np.sign(z)
    return pd.DataFrame(dict(sym=a.s + "/" + b.s, ses=q[k], lado=l[k], bruto=(l * x)[k], costo=(ca[ia] + cb[ib])[k]))


def fila(n, d):
    r = dict(regla=n, ops=len(d), dias=d.ses.nunique())
    if r["dias"] < 15: return r
    y = d.assign(neto=d.bruto - d.costo); f = lambda v: (round(v.mean(), 4), round(v.mean() / v.std() * len(v) ** .5, 2)); D = y.groupby("ses")[["bruto", "neto"]].mean(); r["bruto"], r["t_b"] = f(D.bruto); r["neto"], r["t"] = f(D.neto); r["sin25_26"] = round(D.neto[D.index < 20250101].mean(), 4)
    r["sin10"] = round(D.neto.sort_values().iloc[:-10].mean(), 4); a = D.neto.groupby(D.index // 10000).mean(); r["anios"] = f"{(a > 0).sum()}/{len(a)}"
    for s, g in y.groupby("sym"): r[s] = round(g.neto.mean(), 3)
    return r
