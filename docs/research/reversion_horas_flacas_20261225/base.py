"""Motor chico: golpe en una franja, entrada en contra al minuto siguiente, salida a hora fija. Sólo DESC. Minutos: 18:05 = -355, 09:30 = 570."""
import functools, json, os, sys, warnings
from pathlib import Path
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
RAIZ = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(RAIZ))
from edgelab import costos
from edgelab.holdout import a5_bloque
AQUI = Path(__file__).parent; TMP = Path(os.environ.get("M2", "/tmp/claude-0/-home-user-EdgeLab/c1d99ed7-90f8-5ca5-8a93-7e5ff1aefe21/scratchpad/m2")); M0, NM = -360, 1380
CLASE = dict(energia=["CL", "NG"], bonos=["ZN", "ZB"], indices=["ES", "NQ", "YM", "RTY"], metales=["GC", "SI", "HG"], divisas=["6E", "6B"]); FUT = sum(CLASE.values(), []); DE = {s: c for c, l in CLASE.items() for s in l}
MICRO = dict(GC="MGC", SI="SIL", HG="MHG", CL="MCL", ES="MES", NQ="MNQ", YM="MYM", RTY="M2K")
_D = RAIZ / "docs/research"; _L2 = json.loads((_D / "spread_no_equity_20261217/RESULTADO_LOTE2.json").read_text())["instrumentos"]; _V = json.loads((_D / "costo_1805_multiactivo_20261221/RESUMEN.json").read_text())["instrumentos"]
_I = dict(ES=[1.90, 1.33, 1.27, 1.18, 1.14, 1.09, 1.24], NQ=[10.65, 8.45, 7.73, 6.70, 5.28, 3.56, 5.53], YM=[10.25, 6.40, 4.01, 3.27, 2.67, 1.73, 2.38])   # costo_1805_indices_20261221/MEDICION.md


@functools.lru_cache(None)
def spread_minuto(s):
    """Spread medio medido (ticks) para cada minuto de la sesión, del contrato que se opera."""
    m = np.arange(M0, M0 + NM); c = MICRO.get(s, s)
    if c in _L2: h = {int(k): v["media"] for k, v in _L2[c]["por_hora_ct"].items()}; r = np.array([h.get((x // 60 - 1) % 24, max(h.values())) for x in m]); return r
    v = _I[s] if s in _I else [x["media_ticks"] for x in _V[c]["ventanas"].values()]
    if s in ("ES", "NQ"): v = np.array(v) / v[5] * costos.spread_ticks(c)                                                                                          # perfil del grande, nivel del micro
    return np.select([m < -355, m < -345, m < -330, m < -240, m < 570, m < 960], [v[0], v[1], v[2], v[3], np.where(m < 180, max(v[3], v[4]), v[4]), v[5]], v[6])


@functools.lru_cache(None)
def fr_fija(s): c = MICRO.get(s, s); return costos.friccion_rt_ticks(c) - costos.spread_ticks(c), costos.tick_size(c)


class P: pass


@functools.lru_cache(None)
def panel(s):
    f = TMP / f"{s}.npz"
    if not f.exists():
        from edgelab.sdk.senales import cargar
        M = cargar(s, ("DESC",)); n = M.O.shape[1]; k = min(n, 1360); np.savez_compressed(f, ses=M.ses, emp=M.empalme, **{x: getattr(M, x)[:, :k].astype("f4") for x in "OHLCV"})
    z = np.load(f); p = P(); p.s = s; p.ses = z["ses"]; emp = z["emp"]
    for x in "OHLCV": a = z[x].astype("f8"); setattr(p, x, a if a.shape[1] == NM else np.pad(a, ((0, 0), (0, NM - a.shape[1])), constant_values=np.nan))
    assert all(a5_bloque(int(q)) == "DESC" for q in p.ses); return termina(p, emp)


def movil(p, X, como):
    """Media o mediana de las 20 sesiones previas SEGUIDAS (mínimo 10). Los días DESC vienen en tramos: sin este corte, tras un hueco de meses se usaba el rango de otra época."""
    g = pd.DataFrame(X).groupby(p.tramo); return g.transform(lambda c: getattr(c.rolling(20, min_periods=10), como)().shift(1)).to_numpy()


def termina(p, emp):
    p.tramo = np.r_[0, np.cumsum(np.diff(pd.to_datetime(p.ses.astype(str)).to_numpy()) > np.timedelta64(6, "D"))]
    if os.environ.get("RANGO_VIEJO"): p.tramo = np.zeros(len(p.ses), int)                                                    # reproduce T1 a T9, medidas antes de encontrar el error
    fin = np.isfinite(p.O).sum(1); r = np.nanmax(np.where(np.isfinite(p.H), p.H, -np.inf), 1) - np.nanmin(np.where(np.isfinite(p.L), p.L, np.inf), 1); r = np.where((fin > 200) & ~emp & np.isfinite(r), r, np.nan)
    p.u = movil(p, r, "mean")[:, 0]; p.ok = (fin > 100) & ~emp & (p.u > 0); p.V = np.nan_to_num(p.V); p.n = len(p.ses)
    p.vm = movil(p, p.V.reshape(p.n, -1, 30).sum(2), "median"); p.vr = p.vm / np.nanmean(p.vm, 1, keepdims=True)                                  # volumen relativo esperado por media hora
    p.vc = p.V.cumsum(1); p.dow = pd.to_datetime(p.ses.astype(str)).dayofweek.to_numpy(); return p


def px(p, m, esp=5):
    """Primera apertura en [m, m+esp). m entero o vector."""
    m = np.broadcast_to(np.asarray(m) - M0, p.n); i = np.arange(p.n); r = np.full(p.n, np.nan)
    for e in range(esp): c = np.clip(m + e, 0, NM - 1); r = np.where(np.isnan(r), p.O[i, c], r)
    return r


def vuelve(p, desde, tope=930):
    """Primera media hora posterior a `desde` cuyo volumen mediano previo alcanza el promedio de la sesión."""
    b = np.arange(p.vr.shape[1]) * 30 + M0; k = (b >= desde) & (b < tope); a = np.nan_to_num(p.vr) * k >= 1; return np.where(a.any(1), b[a.argmax(1)], tope)


def ACUM(p, a, b, R):
    """Volumen acumulado típico desde R. Se calcula por tramo de sesiones, una vez por franja."""
    k = (a, b, R); p.ac = getattr(p, "ac", {})
    if k not in p.ac:
        X = pd.DataFrame(p.vc[:, a:b] - p.vc[:, [R - M0]]); p.ac = {k: pd.concat([x.rolling(20, min_periods=10).median().shift(1) for _, x in X.groupby(p.tramo)]).to_numpy()}
    return p.ac[k]


def golpe(p, R, T, K, sal, atraso=1, sigma=False):
    """T = duración máxima del golpe. sal: minuto, o 'vuelve'. K en ATR o en movimientos medios de la franja (sigma)."""
    p0 = px(p, R); u = p.u; d = K * u
    if sigma: d = K * movil(p, np.abs(px(p, R + T) - p0), "mean")[:, 0]
    d = np.where(d > 0, d, np.nan); a, b = R - M0 + 1, R + T - M0; lo, hi = p0 - d, p0 + d
    c, v = p.L[:, a:b] < lo[:, None], p.H[:, a:b] > hi[:, None]; jc, jv = np.where(c.any(1), c.argmax(1), 9999), np.where(v.any(1), v.argmax(1), 9999)
    lado = np.where(jc < jv, 1, np.where(jv < jc, -1, 0)); j = np.minimum(jc, jv); mj = np.where(j < 9999, j + R + 1, R + 1); ms = vuelve(p, R + T) if isinstance(sal, str) else np.full(p.n, sal)
    en, ex = px(p, mj + atraso), px(p, ms); sp = spread_minuto(p.s) if p.s in DE else np.zeros(NM); fija, tk = fr_fija(p.s) if p.s in DE else (0, 0)
    ct = fija + (sp[np.clip(mj + atraso - M0, 0, NM - 1)] + sp[np.clip(ms - M0, 0, NM - 1)]) / 2; i = np.arange(p.n); jj = np.clip(mj - M0, 0, NM - 1); vg = p.vc[i, jj] - p.vc[i, R - M0]
    acum = ACUM(p, a, b, R); esp = acum[i, np.clip(jj - a, 0, b - a - 1)]
    q = pd.DataFrame(dict(sym=p.s, i=i, ses=p.ses, lado=lado, me=mj + atraso, ms=ms, ent=en, sal=ex, u=u, g=lado * (ex - en) / u, c=ct * tk / u, sp=sp[jj] * tk / u, pts=lado * (ex - en), cpts=ct * tk, vol=vg / esp, dow=p.dow))
    q["flaca"] = np.nanmean(p.vr[:, (R - M0) // 30:max((R + T - M0) // 30, (R - M0) // 30 + 1)], 1)
    return q[p.ok & (lado != 0) & np.isfinite(q.g) & (ms > mj + atraso)]


def dia(x, s): return x.groupby(s).mean()


def tt(x): x = np.asarray(x, float); x = x[np.isfinite(x)]; return (x.mean(), x.mean() / x.std(ddof=1) * len(x) ** .5) if len(x) > 5 else (np.nan, np.nan)


def fila(d, **k):
    b, n = dia(d.g, d.ses), dia(d.g - d.c, d.ses); r = dict(k, ops=len(d), dias=len(b)); r["bruto"], r["tb"] = tt(b); r["neto"], r["tn"] = tt(n); r["costo"] = d.c.mean(); a = n.groupby(n.index // 10000).mean(); r["anios"] = f"{(a > 0).sum()}/{len(a)}"; return {x: round(v, 4) if isinstance(v, float) else v for x, v in r.items()}
