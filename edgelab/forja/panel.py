"""Factores conocidos al cierre de cada vela de 5 minutos, disparos con parámetros al azar y motor de operaciones."""
from __future__ import annotations

import numba as nb
import numpy as np
import pandas as pd

from .datos import CLASE, CLASES, particion, velas

VENTANAS = {"NY": 186, "LON": 108, "COMEX": 172, "ASIA": 12}      # vela de inicio (18:00 NY = 0)
LARGO = 78
LIDER = {"IDX": "NQ", "MET": "GC", "ENE": "CL", "BON": "ZN", "FX": "6E"}
# factor: 1 si cambia de signo con el lado de la operación
FACTORES = {"osc": 1, "mov": 1, "vwap": 1, "ruido": 1, "empuje": 1, "velas": 1, "noche": 1, "ayer": 1, "cierre_ayer": 1, "semana": 1, "mes": 1, "lider": 1, "clase": 1, "bonos": 1,
            "dolar": 1, "eficiencia": 0, "rango": 0, "vol_rel": 0, "aceleracion": 0, "vol_ahora": 0, "cruces": 0, "toques_ayer": 0, "rango_ayer": 0, "vol_propia": 0, "vix": 0, "salto_vix": 0}


def _ema(x, n): return pd.DataFrame(x).T.ewm(span=n, adjust=False).mean().T.to_numpy()
def _col(v): return np.asarray(v, float)[:, None]
def _prev(v, k=1): return pd.Series(np.asarray(v, float)).shift(k).to_numpy()
def _media(x, n=20, m=10): return pd.DataFrame(x).shift(1).rolling(n, min_periods=m).mean().to_numpy()
def _movil(x, n, f):
    """Ventana móvil hacia atrás sobre las velas de la misma sesión (al principio usa las que haya)."""
    x = np.asarray(x, float)
    if f in ("sum", "mean"):
        c = np.cumsum(x, 1); r = c.copy(); r[:, n:] -= c[:, :-n]; return r if f == "sum" else r / np.minimum(np.arange(1, x.shape[1] + 1), n)
    w = np.lib.stride_tricks.sliding_window_view(np.c_[np.full((len(x), n - 1), -np.inf if f == "max" else np.inf), x], n, axis=1); return w.max(-1) if f == "max" else w.min(-1)


def borde(S): return np.where(S != np.c_[np.zeros(len(S)), S[:, :-1]], S, 0)


class Base:
    """Lo que no depende de la ventana: sesión, ATR previo, cierres rellenados."""

    def __init__(z, m, origen, cache):
        z.m = m; z.ses, z.A = velas(m, origen, cache); z.n = len(z.ses); c = z.A[:, :, 3]
        P = pd.DataFrame(c).ffill(axis=1).bfill(axis=1).to_numpy(float); z.P = P; z.ap = pd.DataFrame(z.A[:, :, 0]).bfill(axis=1).to_numpy(float)[:, 0]
        z.hi, z.lo = np.nanmax(z.A[:, :, 1], 1).astype(float), np.nanmin(z.A[:, :, 2], 1).astype(float); z.atr = _prev(pd.Series(z.hi - z.lo).rolling(20).mean()); z.parte = np.where(np.isfinite(z.atr) & (z.atr > 0), particion(z.ses), 0)
        z.r = (P[:, -1] - z.ap) / z.atr


class Panel:
    def __init__(z, base, b0, otros, vix=None):
        """`otros`: dict mercado -> Base, para líder, clase, bonos y dólar (se alinean por sesión)."""
        B = z.B = base; z.b0 = b0; K = z.K = min(LARGO, 276 - b0); A = B.A[:, b0:b0 + K]; at = _col(B.atr)
        z.c = B.P[:, b0:b0 + K]; ant = B.P[:, b0 - 1]; z.op = np.where(np.isfinite(A[:, 0, 0]), A[:, 0, 0], ant); z.o = np.c_[z.op, z.c[:, :-1]]; op = _col(z.op)
        z.h, z.l = np.fmax(A[:, :, 1], z.c), np.fmin(A[:, :, 2], z.c); z.v = np.nan_to_num(A[:, :, 4]).astype(float); z.H, z.L = np.maximum.accumulate(z.h, 1), np.minimum.accumulate(z.l, 1)
        cv = np.cumsum(z.v, 1); z.vw = np.where(cv > 0, np.cumsum((z.h + z.l + z.c) / 3 * z.v, 1) / np.maximum(cv, 1), z.c); mv = (z.c - op) / at; z.atr = B.atr
        todo = B.P[:, :b0 + K]; e = _ema(todo, 40)[:, b0:]; z.ema = e; rg = z.h - z.l; F = {}
        F["osc"] = (z.c - e) / at; F["mov"] = mv; F["vwap"] = (z.c - z.vw) / at; F["ruido"] = mv / np.maximum(_media(np.abs(mv), 14), 1e-3)
        F["empuje"] = (z.c - np.c_[np.repeat(op, 6, 1), z.c[:, :-6]]) / at; F["velas"] = _movil(np.sign(z.c - z.o), 6, "sum"); f = lambda v: np.repeat(_col(v), K, 1)
        F["noche"] = f((z.op - B.ap) / B.atr); F["ayer"] = f(_prev(B.r)); F["cierre_ayer"] = f(_prev((B.P[:, -1] - B.lo) / np.maximum(B.hi - B.lo, 1e-9)) - .5); r = pd.Series(np.nan_to_num(B.r))
        F["semana"] = f(_prev(r.rolling(5).sum())); F["mes"] = f(_prev(r.rolling(20).sum()))
        F["eficiencia"] = np.abs(z.c - op) / np.maximum(np.cumsum(np.abs(z.c - z.o), 1), 1e-9); F["rango"] = (z.H - z.L) / at; F["vol_rel"] = cv / np.maximum(_media(cv), 1)
        F["aceleracion"] = _movil(rg, 3, "mean") / np.maximum(_movil(rg, 12, "mean"), 1e-9); v3 = _movil(z.v, 3, "sum"); F["vol_ahora"] = v3 / np.maximum(_media(v3), 1)
        F["cruces"] = np.cumsum(np.c_[np.zeros(B.n), np.abs(np.diff(np.sign(z.c - z.vw), axis=1)) > 1], 1); m20 = _ema(B.P, 60); toca = ((np.fmax(B.A[:, :, 1], B.P) >= m20) & (np.fmin(B.A[:, :, 2], B.P) <= m20))[:, b0:b0 + K].sum(1)
        F["toques_ayer"] = f(_prev(toca)); F["rango_ayer"] = f(_prev((B.hi - B.lo) / B.atr)); F["vol_propia"] = f(pd.Series(B.atr / z.op).rolling(250, min_periods=60).rank(pct=True))
        cl = CLASES[CLASE[B.m]]; otro = lambda j: z._otro(otros.get(j), b0, K); li = LIDER[CLASE[B.m]]; li = li if li != B.m else next((x for x in cl if x != B.m and x in otros), None); z.lider = otro(li)
        comp = [otro(x) for x in cl if x != B.m and x in otros]; F["lider"] = z.lider; F["clase"] = np.nansum(comp, 0) / np.where(np.isfinite(comp).any(0), np.isfinite(comp).sum(0), np.nan) if comp else np.full((B.n, K), np.nan); F["bonos"], F["dolar"] = otro("ZN") if B.m != "ZN" else np.full((B.n, K), np.nan), -otro("6E")
        vx = np.full((2, B.n), np.nan)
        if vix is not None:
            j = np.searchsorted(vix[0], B.ses, side="left") - 1; ok = j >= 1; vx[:, ok] = vix[1][:, j[ok]]
        F["vix"], F["salto_vix"] = f(vx[0]), f(vx[1]); z.F = np.stack([F[k] for k in FACTORES]).astype("float32"); z.Q = percentiles(z)

    def _otro(z, B, b0, K):
        r = np.full((z.B.n, K), np.nan)
        if B is None: return r
        p = pd.Series(np.arange(B.n), B.ses).reindex(z.B.ses).to_numpy(); s = np.isfinite(p); q = p[s].astype(int); r[s] = (B.P[q, b0:b0 + K] - B.P[q, b0 - 1][:, None]) / B.atr[q][:, None]; return r


def _primera(S): return np.where(np.cumsum(S != 0, 1) == 1, S, 0)
def _sobre(x, u): return borde(np.where(x > u, 1, np.where(x < -u, -1, 0)))
def _fuera(c, arr, aba): return np.where(c > arr, 1, np.where(c < aba, -1, 0))


FAMILIAS = ("orb", "orb_retesteo", "orb_fallida", "extension", "banda", "vwap", "canal", "nivel", "reloj", "retroceso", "vela", "lider", "atraso", "compresion", "ayer")


def sortear(fam: str, g: np.random.Generator) -> dict:
    """Parámetros del disparo, la salida y el lado. Continuos o de lista: cada sorteo es una estrategia base distinta."""
    e = lambda *v: v[int(g.integers(len(v)))]; u = lambda a, b: round(float(g.uniform(a, b)), 2)
    p = {"orb": lambda: dict(n=e(1, 2, 3, 4, 6, 9, 12, 18, 24), a=u(0, .1)), "orb_retesteo": lambda: dict(n=e(3, 6, 9, 12), a=u(.01, .08)), "orb_fallida": lambda: dict(n=e(2, 3, 6, 9, 12, 18)),
         "extension": lambda: dict(u=u(.15, .8)), "banda": lambda: dict(u=u(.8, 2.6)), "vwap": lambda: dict(u=u(0, .3)), "canal": lambda: dict(n=e(4, 6, 9, 12, 18, 24, 36)), "nivel": lambda: dict(que=e("ayer", "noche", "cierre", "semana"), a=u(0, .08)),
         "reloj": lambda: dict(k=int(g.integers(0, 66)), n=e(0, 3, 6, 12, 24)), "retroceso": lambda: dict(u=u(.8, 1.8), que=e("vwap", "ema"), a=u(.02, .08)), "vela": lambda: dict(u=u(2., 4.5), v=e(0., 1.5, 2.5)),
         "lider": lambda: dict(u=u(.2, .8)), "atraso": lambda: dict(u=u(.15, .6), n=e(3, 6, 12, 24)), "compresion": lambda: dict(n=e(4, 6, 9, 12), u=u(.4, .8)), "ayer": lambda: dict(k=int(g.integers(0, 60)), que=e("ayer", "cierre", "semana", "noche"), u=u(.1, .8))}[fam]()
    return dict(fam=fam, p=p, lado=e(1, 1, -1), st=e(.25, .4, .4, .7, 1.), hz=e(6, 12, 24, 48, 99, 99), sale=e("hora", "hora", "vwap", "arrastre"), maxn=e(1, 1, 2, 3), desde=e(0, 0, 0, 6, 24), hasta=e(24, 48, 66, 66, 66))


def disparo(z: Panel, fam: str, p: dict) -> np.ndarray:
    c, at = z.c, _col(z.atr); K = z.K; B = z.B; F = dict(zip(FACTORES, z.F))
    if fam.startswith("orb"):
        n = p["n"]; H, L = _col(z.H[:, n - 1]), _col(z.L[:, n - 1]); a = p.get("a", 0) * at if fam == "orb" else 0; S = _fuera(c, H + a, L - a); S[:, :n] = 0; S1 = _primera(S)
        if fam == "orb": return S1
        d = np.c_[np.zeros(B.n), np.cumsum(S1, 1)[:, :-1]]
        if fam == "orb_fallida": return _primera(np.where((d > 0) & (c < L), -1, np.where((d < 0) & (c > H), 1, 0)))
        t = p["a"] * at; return np.where((d > 0) & (z.l <= H + t) & (c > H) & (c > z.o), 1, np.where((d < 0) & (z.h >= L - t) & (c < L) & (c < z.o), -1, 0))
    if fam == "extension": return _sobre(F["osc"], p["u"])
    if fam == "banda": return _sobre(F["ruido"], p["u"])
    if fam == "vwap": return _sobre(F["vwap"], p["u"])
    if fam == "lider": return _sobre(F["lider"], p["u"])
    if fam == "canal": n = p["n"]; h, l = (_movil(x, n, f) for x, f in ((z.h, "max"), (z.l, "min"))); S = np.zeros_like(c); S[:, n:] = _fuera(c[:, n:], h[:, n - 1:-1], l[:, n - 1:-1]); return S
    if fam == "nivel":
        q = p["que"]; ph, pl, pc = _prev(B.hi), _prev(B.lo), _prev(B.P[:, -1])
        if q == "noche": hi, lo = np.nanmax(B.A[:, :z.b0, 1], 1), np.nanmin(B.A[:, :z.b0, 2], 1)
        else: hi, lo = {"ayer": (ph, pl), "cierre": (pc, pc), "semana": (pd.Series(ph).rolling(5).max(), pd.Series(pl).rolling(5).min())}[q]
        S = _fuera(c, _col(hi) + p["a"] * at, _col(lo) - p["a"] * at); return borde(S) if q == "cierre" else _primera(S)
    if fam == "reloj": k = min(p["k"], K - 2); S = np.zeros_like(c); a = z.op if p["n"] == 0 or k < p["n"] else c[:, k - p["n"]]; S[:, k] = np.sign(c[:, k] - a); return S
    if fam == "ayer": k = min(p["k"], K - 2); x = F[{"cierre": "cierre_ayer"}.get(p["que"], p["que"])][:, 0]; S = np.zeros_like(c); S[:, k] = np.where(np.abs(x) > p["u"] * np.nanmedian(np.abs(x)) * 1.5, np.sign(x), 0); return S
    if fam == "retroceso":
        s = np.sign(F["mov"]); e = np.maximum.accumulate(np.abs(np.nan_to_num(F["ruido"])), 1) > p["u"]; m = z.vw if p["que"] == "vwap" else z.ema; t = p["a"] * at
        return np.where(e & (s > 0) & (z.l <= m + t) & (c > m) & (c > z.o), 1, np.where(e & (s < 0) & (z.h >= m - t) & (c < m) & (c < z.o), -1, 0))
    if fam == "vela": r = c - z.o; g = np.abs(r) / np.maximum(_media(np.abs(r)), 1e-9); return np.where((g > p["u"]) & (z.v > p["v"] * _media(z.v)), np.sign(r), 0)
    if fam == "atraso": n = p["n"]; f = lambda x: x - np.c_[np.zeros((B.n, n)), x[:, :-n]]; return borde(np.sign(_sobre_plano(f(F["lider"].astype(float)) - f(F["mov"].astype(float)), p["u"])))
    if fam == "compresion": n = p["n"]; h, l = (_movil(x, n, f) for x, f in ((z.h, "max"), (z.l, "min"))); w = (h - l); q = w < p["u"] * _media(w); S = np.zeros_like(c); S[:, n:] = _fuera(c[:, n:], h[:, n - 1:-1], l[:, n - 1:-1]) * q[:, n - 1:-1]; return S
    raise ValueError(fam)


def _sobre_plano(x, u): return np.where(x > u, 1, np.where(x < -u, -1, 0))


@nb.njit(cache=False)
def operar(A, S, X, usa, atr, b0, K, st, hz, tr, maxn):
    """Señal al cierre de la vela k; entra a la apertura de k+1. Dentro de una vela, primero se toca el freno. Todo en ATR."""
    I = np.zeros((usa.sum() * maxn, 3), np.int64); G = np.zeros(len(I)); j = 0
    for d in range(S.shape[0]):
        if not usa[d]: continue
        a = atr[d]; pos = 0; ent = fr = ult = 0.; n = 0; kk = 0
        for k in range(1, K):
            o, h, l, c = A[d, b0 + k, 0], A[d, b0 + k, 1], A[d, b0 + k, 2], A[d, b0 + k, 3]
            if c != c: continue
            if pos != 0 and (X[d, k - 1] == -pos or k - kk > hz): I[j, 0], I[j, 1], I[j, 2], G[j] = d, kk, pos, pos * (o - ent) / a; j += 1; pos = 0
            if pos == 0 and n < maxn and S[d, k - 1] != 0 and k < K - 2: pos = int(S[d, k - 1]); ent = o; fr = o - pos * st * a; kk = k - 1; n += 1
            if pos == 0: continue
            ult = c
            if (pos > 0 and l <= fr) or (pos < 0 and h >= fr):
                f = fr if pos * (o - fr) > 0 else o; I[j, 0], I[j, 1], I[j, 2], G[j] = d, kk, pos, pos * (f - ent) / a; j += 1; pos = 0; continue
            if tr > 0 and pos * (c - fr) > tr * a: fr = c - pos * tr * a
        if pos != 0: I[j, 0], I[j, 1], I[j, 2], G[j] = d, kk, pos, pos * (ult - ent) / a; j += 1
    return I[:j, 0].copy(), I[:j, 1].copy(), I[:j, 2].copy(), G[:j].copy()


def percentiles(z: Panel) -> np.ndarray:
    """Percentil 0-100 de cada factor contra las 250 sesiones previas a la misma hora (255 = sin dato)."""
    out = np.full(z.F.shape, 255, "uint8")
    for i, x in enumerate(z.F):
        fijo = np.array_equal(np.nan_to_num(x[:, 0]), np.nan_to_num(x[:, -1])) and np.array_equal(np.nan_to_num(x[:, 0]), np.nan_to_num(x[:, x.shape[1] // 2])); y = pd.DataFrame(x[:, :1] if fijo else x)
        p = (y.rolling(250, min_periods=60).rank(pct=True) * 100).to_numpy(); out[i] = np.where(np.isfinite(p), np.nan_to_num(p), 255).astype("uint8")
    return out


SIGNO = np.array(list(FACTORES.values()))[:, None]


def jugar(z: Panel, q: dict, usa: np.ndarray, S: np.ndarray, fuente: np.ndarray | None = None):
    """Operaciones de la estrategia base `q` en las sesiones `usa`. `fuente[d]`: sesión de la que salen señal y factores (doble falso si no es d)."""
    X = np.zeros_like(S)
    if q["sale"] == "vwap": s = np.sign(z.c - z.vw); X = np.where(s == np.c_[np.zeros(len(s)), s[:, :-1]], s, 0).astype("int8")
    f = np.arange(len(S)) if fuente is None else fuente
    d, k, s, g = operar(z.B.A, S[f], X[f], usa, z.atr, z.b0, z.K, q["st"], q["hz"], .75 * q["st"] if q["sale"] == "arrastre" else 0., q["maxn"])
    p = z.Q[:, f[d], k].astype("int16"); p = np.where((SIGNO == 1) & (s < 0) & (p < 255), 100 - p, p); return d, k, s, g, p


def senales(z: Panel, q: dict) -> np.ndarray:
    S = np.nan_to_num(disparo(z, q["fam"], q["p"])).astype("int8") * q["lado"]; S = S.copy(); S[:, :q["desde"]] = 0; S[:, max(q["hasta"], q["desde"] + 6):] = 0; return S.astype("int8")
