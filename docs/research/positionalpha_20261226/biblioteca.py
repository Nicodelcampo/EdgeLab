"""Las estrategias públicas de positionalpha.io, reescritas desde su descripción y medidas en 16 futuros (sólo DESC).

Uso: biblioteca.py SALIDA.pkl [SYM ...]. No se copió código de la web: sólo reglas descritas en páginas abiertas. `P` = descrita en la web;
`E` = la web publica nombre y vela, y la regla es la de manual. Velas armadas desde M1 con el reloj de ellos (NY + 7 h).
Ejecución sobre M1: si una vela toca stop y objetivo, cuenta el stop; un hueco se paga al precio de apertura; una operación por vez.
Los indicadores usan todo el pasado; sólo se abre en DESC y se cierra al terminar cada tramo DESC."""
# K68: excluye — serie ajustada hacia atrás en cada cambio de contrato (roll_nt8.ajustar, suma): sólo se usan diferencias de precio.
from __future__ import annotations
import sys, pickle
from multiprocessing import Pool
import numpy as np, pandas as pd
from numba import njit
from edgelab import costos
from edgelab.metasimu.roll_nt8 import ajustar, detectar_rolls
from edgelab.sdk import senales as Q
from edgelab.sdk.datos import sesiones_y_velas_nt8
N = np.nan

def costo(sym):
    k = Q.MICRO.get(sym, sym)
    try: return costos.friccion_rt_puntos(k, "base"), 0
    except costos.CostoNoMedido:
        with costos.estimados_permitidos("exploración 2026-12-26: sólo pista, se marca en la tabla"): return costos.friccion_rt_puntos(k, "base"), 1

@njit(cache=True)
def correr(o, h, l, c, bar, ini, puede, corta, minu, lado, sL, sS, bs, ss, exp, rr, tL, tS, xl, xs, maxb, flat):
    """Cada vela i decide con su cierre; rige desde la primera vela M1 de i+1. Devuelve entrada, salida, lado, precios y riesgo."""
    out = []; pos = 0; pe = st = st0 = tp = 0.0; e = 0; be = 0; PB = PS = SB = SS = np.nan; vence = -1; b0 = -1
    for k in range(len(o)):
        b = bar[k]
        if b != b0:
            i = b - 1; b0 = b
            if i >= 0:
                if pos != 0 and ((pos > 0 and xl[i]) or (pos < 0 and xs[i]) or (maxb > 0 and b - be >= maxb)):
                    out.append((e, k, pos, pe, o[k], abs(pe - st0))); pos = 0
                if b > vence: PB = PS = np.nan
                if pos == 0 and puede[k]:
                    if lado[i] != 0:
                        s = sL[i] if lado[i] > 0 else sS[i]
                        if (o[k] - s) * lado[i] > 0:
                            pos = int(lado[i]); pe = o[k]; st = st0 = s; e = k; be = b; g = tL[i] if pos > 0 else tS[i]
                            tp = g if g == g else (pe + pos * rr * abs(pe - s) if rr > 0 else np.nan)
                    if bs[i] == bs[i] or ss[i] == ss[i]: PB, PS, SB, SS, vence = bs[i], ss[i], sL[i], sS[i], i + exp
        if flat >= 0 and minu[k] >= flat:
            PB = PS = np.nan
            if pos != 0: out.append((e, k, pos, pe, o[k], abs(pe - st0))); pos = 0
            continue
        nueva = False
        if pos == 0 and puede[k]:
            up = h[k] >= PB; dn = l[k] <= PS
            if up and dn:                                   # las dos en el mismo minuto: entra por la más cercana a la apertura y pierde
                if abs(o[k] - PB) > abs(o[k] - PS): up = False
                else: dn = False
            if up or dn:
                pos = 1 if up else -1; pe = max(o[k], PB) if up else min(o[k], PS); st = st0 = SB if up else SS; e = k; be = b; nueva = True
                if (pe - st) * pos <= 0: pos = 0
                tp = pe + pos * rr * abs(pe - st) if rr > 0 else np.nan; PB = PS = np.nan
        if pos != 0:
            if (pos > 0 and l[k] <= st) or (pos < 0 and h[k] >= st):
                p = st if nueva or e == k else (min(o[k], st) if pos > 0 else max(o[k], st)); out.append((e, k, pos, pe, p, abs(pe - st0))); pos = 0
            elif not nueva and ((pos > 0 and h[k] >= tp) or (pos < 0 and l[k] <= tp)):
                out.append((e, k, pos, pe, tp, abs(pe - st0))); pos = 0
            elif corta[k]: out.append((e, k, pos, pe, c[k], abs(pe - st0))); pos = 0
        if corta[k]: PB = PS = np.nan
    return out

def ema(x, n): return pd.Series(x).ewm(span=n, adjust=False).mean().to_numpy()
def sma(x, n): return pd.Series(x).rolling(n).mean().to_numpy()
def mx(x, n): return pd.Series(x).rolling(n).max().to_numpy()
def mn(x, n): return pd.Series(x).rolling(n).min().to_numpy()
def ant(x, k=1): y = np.full(len(x), np.nan); y[k:] = np.asarray(x, float)[:-k]; return y
def wil(x, n): return pd.Series(x).ewm(alpha=1 / n, adjust=False).mean().to_numpy()
def rsi(c, n):
    d = np.diff(c, prepend=c[0]); a, b = wil(np.maximum(d, 0), n), wil(np.maximum(-d, 0), n); return 100 * a / np.maximum(a + b, 1e-12)

@njit(cache=True)
def supert(h, l, c, a, k):
    n = len(c); d = np.ones(n); up = np.zeros(n); dn = np.zeros(n)
    for i in range(n):
        m = (h[i] + l[i]) / 2; up[i], dn[i] = m + k * a[i], m - k * a[i]
        if i:
            if not (up[i] < up[i-1] or c[i-1] > up[i-1]): up[i] = up[i-1]
            if not (dn[i] > dn[i-1] or c[i-1] < dn[i-1]): dn[i] = dn[i-1]
            d[i] = 1 if c[i] > up[i-1] else (-1 if c[i] < dn[i-1] else d[i-1])
    return d, up, dn

class Velas:
    def __init__(s, D, tf):
        ts = D.t.to_numpy("datetime64[m]").astype(np.int64) + 420; s.dia1 = ts // 1440; key = ts // tf
        ini = np.flatnonzero(np.r_[True, key[1:] != key[:-1]]); s.bar = np.cumsum(np.r_[True, key[1:] != key[:-1]]) - 1; s.ini = ini
        s.o = D.o.to_numpy()[ini]; s.h = np.maximum.reduceat(D.h.to_numpy(), ini); s.l = np.minimum.reduceat(D.l.to_numpy(), ini); s.c = D.c.to_numpy()[np.r_[ini[1:], len(D)] - 1]
        s.dia = key[ini] * tf // 1440; s.min = (key[ini] * tf) % 1440; s.n = len(ini); s.tf = tf; s.dow = (s.dia + 3) % 7
        p = ant(s.c); tr = np.fmax(s.h, p) - np.fmin(s.l, p); s.atr = sma(tr, 14); s.atr20 = sma(tr, 20)
    def de_dia(s, x, d):           # valor del último día YA cerrado
        j = np.searchsorted(d.dia, s.dia) - 1; return np.where(j >= 0, np.asarray(x, float)[np.maximum(j, 0)], np.nan)

def sp(v, up=None, dn=None, sL=None, sS=None, bs=None, ss=None, exp=1, rr=0., tL=None, tS=None, xl=None, xs=None, maxb=0, flat=-1):
    z = np.zeros(v.n, bool); q = np.full(v.n, np.nan); up = z if up is None else up; dn = z if dn is None else dn
    f = lambda x: q if x is None else np.asarray(x, float); g = lambda x: z if x is None else np.asarray(x, bool)
    return dict(lado=(up.astype(np.int64) - dn.astype(np.int64)), sL=f(sL), sS=f(sS), bs=f(bs), ss=f(ss), exp=exp, rr=float(rr), tL=f(tL), tS=f(tS), xl=g(xl), xs=g(xs), maxb=maxb, flat=flat)

def rango_dia(v, a, b):            # máximo y mínimo de las velas del día que arrancan en [a, b); se conoce en la última
    m = (v.min >= a) & (v.min < b); g = pd.DataFrame(dict(d=v.dia, h=np.where(m, v.h, -np.inf), l=np.where(m, v.l, np.inf))).groupby("d")
    H, L = g.h.transform("max").to_numpy(), g.l.transform("min").to_numpy(); return np.where(np.isfinite(H), H, np.nan), np.where(np.isfinite(L), L, np.nan)

def ruptura(v, d, a, b, rr, flat, tope):
    H, L = rango_dia(v, a, b); u = (v.min + v.tf == b) & tope(H - L); q = lambda x: np.where(u, x, np.nan); return sp(v, bs=q(H), ss=q(L), sL=L, sS=H, exp=99, rr=rr, flat=flat)

def orb(v, fin, rr, corte):
    H, L = rango_dia(v, 990, fin); x = (v.min >= fin) & (v.min < corte); u, w = x & (v.c > H), x & (v.c < L)
    f = pd.Series(u | w).groupby(v.dia).cumsum().to_numpy() == 1; return sp(v, u & f, w & f, L, H, rr=rr, flat=1380)

def biblioteca(D):
    V = {t: Velas(D, t) for t in (5, 30, 60, 240, 1440)}; m5, m30, h1, h4, d1 = V.values(); R = {}
    def pon(nom, fuente, v, **k): R[nom] = (fuente, v, sp(v, **k))
    def cruce(a, b): s = a > b; p = np.r_[s[0], s[:-1]]; return s & ~p, ~s & p
    # --- publicadas con parámetros
    dA = h1.de_dia(d1.atr, d1); R["Rango asiático"] = ("P", h1, ruptura(h1, d1, 0, 420, 1.5, 1260, lambda r: r <= 1.5 * dA))
    R["Ruptura de Londres"] = ("P", h1, ruptura(h1, d1, 120, 600, 3., 1320, lambda r: r <= 5 * h1.atr))
    R["Rango de NY 15 min"] = ("P", m5, orb(m5, 1005, 2., 1140))
    v = h4; u, w = cruce(ema(v.c, 9), ema(v.c, 21)); pon("Medias 9/21", "P", v, up=u, dn=w, sL=v.c - 2 * v.atr, sS=v.c + 2 * v.atr, xl=w, xs=u)
    v = h1; pon("Donchian 55/20", "P", v, up=v.c > ant(mx(v.h, 55)), dn=v.c < ant(mn(v.l, 55)), sL=v.c - 2 * v.atr, sS=v.c + 2 * v.atr, xl=v.c < ant(mn(v.l, 20)), xs=v.c > ant(mx(v.h, 20)))
    v = h4; pon("Tortugas 20/10", "P", v, up=v.c > ant(mx(v.h, 20)), dn=v.c < ant(mn(v.l, 20)), sL=v.c - 2 * v.atr20, sS=v.c + 2 * v.atr20, xl=v.c < ant(mn(v.l, 10)), xs=v.c > ant(mx(v.h, 10)))
    v = h1; T, K = (mx(v.h, 9) + mn(v.l, 9)) / 2, (mx(v.h, 26) + mn(v.l, 26)) / 2; A, B = ant((T + K) / 2, 26), ant((mx(v.h, 52) + mn(v.l, 52)) / 2, 26)
    u, w = cruce(T, K); pon("Ichimoku", "P", v, up=u & (v.c > np.maximum(A, B)), dn=w & (v.c < np.minimum(A, B)), sL=v.c - 2.5 * v.atr, sS=v.c + 2.5 * v.atr, xl=v.c < K, xs=v.c > K)
    v = h4; ih, il = ant(v.h), ant(v.l); s = (v.h < ih) & (v.l > il) & (ih - il >= .3 * v.atr); q = lambda x: np.where(s, x, np.nan); pon("Vela interna", "P", v, bs=q(ih), ss=q(il), sL=il, sS=ih, exp=2, rr=2.)
    v = h1; m, sd = sma(v.c, 20), pd.Series(v.c).rolling(20).std(ddof=0).to_numpy(); lo = m - 2 * sd; s = (v.c < lo) & (ant(v.c) > ant(lo)) & (v.min >= 900) & (v.min < 1260)
    pon("Caída en NY (sólo compra)", "P", v, up=s, sL=v.c - 3 * v.atr, rr=1., maxb=48)
    v = d1; r = rsi(v.c, 14); u, w = cruce(r, np.full(v.n, 50.)); pon("RSI cruza 50", "P", v, up=u, dn=w, sL=v.c - 1.5 * v.atr, sS=v.c + 1.5 * v.atr, rr=3.)
    v = m5; e8, e21, e2 = ema(v.c, 8), ema(v.c, 21), ema(v.c, 200); u, w = cruce(e8, e21); hs = (v.min >= 540) & (v.min < 1260); pon("Medias de 5 min", "P", v, up=u & hs & (v.c > e2), dn=w & hs & (v.c < e2), sL=v.c - 1.5 * v.atr, sS=v.c + 1.5 * v.atr, rr=1.5)
    # hueco invertido: el último hueco (a lo sumo 20 velas) que un cierre atraviesa
    def huecos(v): return v.l > ant(v.h, 2), v.h < ant(v.l, 2)
    def vigente(x, s, n): y = pd.Series(np.where(s, x, np.nan)).ffill(limit=n).to_numpy(); return ant(y)
    v = h1; ga, gb = huecos(v); bT, bB = vigente(ant(v.l, 2), gb, 20), vigente(v.h, gb, 20); aT, aB = vigente(v.l, ga, 20), vigente(ant(v.h, 2), ga, 20)
    pon("Hueco invertido (tu enlace)", "P", v, up=(v.c > bT) & (ant(v.c) <= bT), dn=(v.c < aB) & (ant(v.c) >= aB), sL=bB, sS=aT, rr=2.)
    # patrones diarios
    v = d1; ph, pl = ant(v.h), ant(v.l); ev = lambda s, x: np.where(s, x, np.nan)
    a, b = v.c < pl, v.c > ph; pon("Smash day", "P", v, bs=ev(a, v.h), ss=ev(b, v.l), sL=v.l, sS=v.h, rr=2.)
    pos = (v.c - v.l) / np.maximum(v.h - v.l, 1e-12); a, b = (pos <= .25) & (v.l > pl), (pos >= .75) & (v.h < ph); pon("Smash oculto", "P", v, bs=ev(a, v.h), ss=ev(b, v.l), sL=v.l, sS=v.h, rr=2.)
    f = (v.h > ph) & (v.l < pl); pon("Día envolvente", "P", v, bs=ev(f & (v.c < v.o), v.h), ss=ev(f & (v.c > v.o), v.l), sL=v.l, sS=v.h, rr=2.)
    rg = v.h - v.l; s = rg <= mn(rg, 7); pon("Compresión de 7 días", "P", v, bs=ev(s, v.h), ss=ev(s, v.l), sL=v.l, sS=v.h, rr=2.)
    H, L = ant(mx(v.h, 10)), ant(mn(v.l, 10)); caja = (H - L) < 3 * v.atr; pon("Trampa del rango", "P", v, bs=ev(caja & (v.l < L) & (v.c > L), v.h), ss=ev(caja & (v.h > H) & (v.c < H), v.l), sL=v.l, sS=v.h, rr=2.)
    W = 100 * (v.c - mn(v.l, 14)) / np.maximum(mx(v.h, 14) - mn(v.l, 14), 1e-12); t = sma(v.c, 100); pon("Williams invertido", "P", v, up=(W > 20) & (ant(W) <= 20) & (v.c > t), dn=(W < 80) & (ant(W) >= 80) & (v.c < t), sL=mn(v.l, 5), sS=mx(v.h, 5), xl=W > 80, xs=W < 20)
    # Oops: hueco de apertura del contado (09:30) contra el rango del contado de ayer; entra al recuperar el nivel
    v = m5; rth = (v.min >= 990) & (v.min < 1380); g = pd.DataFrame(dict(d=v.dia, h=np.where(rth, v.h, np.nan), l=np.where(rth, v.l, np.nan), o=np.where(v.min == 990, v.o, np.nan))).groupby("d").agg(h=("h", "max"), l=("l", "min"), o=("o", "max")); g = g[g.h.notna()]
    j = pd.DataFrame(dict(h=g.h.shift(), l=g.l.shift(), o=g.o)).reindex(v.dia); PH, PL, OP = j.h.to_numpy(), j.l.to_numpy(), j.o.to_numpy()
    cH = pd.Series(np.where(rth, v.h, -np.inf)).groupby(v.dia).cummax().to_numpy(); cL = pd.Series(np.where(rth, v.l, np.inf)).groupby(v.dia).cummin().to_numpy()
    u, w = rth & (OP < PL) & (v.c > PL), rth & (OP > PH) & (v.c < PH); f = pd.Series(u | w).groupby(v.dia).cumsum().to_numpy() == 1; R["Oops"] = ("P", v, sp(v, u & f, w & f, cL, cH, flat=1375))
    # --- de manual (la web da nombre y vela)
    v = h1; a = wil(np.fmax(v.h, ant(v.c)) - np.fmin(v.l, ant(v.c)), 10).copy(); a[0] = v.h[0] - v.l[0]; a = pd.Series(a).bfill().to_numpy(); dr, U, Dn = supert(v.h, v.l, v.c, a, 3.); u, w = cruce(dr, np.zeros(v.n)); pon("Supertrend", "E", v, up=u, dn=w, sL=np.where(u, np.minimum(Dn, v.c - .1 * a), v.c - 3 * a), sS=np.where(w, np.maximum(U, v.c + .1 * a), v.c + 3 * a), xl=w, xs=u)
    R["Rango de NY 30 min"] = ("E", m5, orb(m5, 1020, 2., 1140))
    v = m5; ga, gb = huecos(v); s = (v.min >= 1030) & (v.min < 1080); fx = pd.Series((ga | gb) & s).groupby(v.dia).cumsum().to_numpy() == 1; pon("Silver bullet", "E", v, up=ga & s & fx, dn=gb & s & fx, sL=ant(v.l, 2), sS=ant(v.h, 2), rr=2., flat=1380)
    v = m30; H, L = ant(mx(v.h, 20)), ant(mn(v.l, 20)); pon("Barrida de liquidez", "E", v, up=(v.l < L) & (v.c > L), dn=(v.h > H) & (v.c < H), sL=v.l, sS=v.h, rr=2.)
    v = h4; m, sd = sma(v.c, 20), pd.Series(v.c).rolling(20).std(ddof=0).to_numpy(); lo, hi = m - 2 * sd, m + 2 * sd
    pon("Rebote de Bollinger", "E", v, up=(v.c > lo) & (ant(v.c) < ant(lo)), dn=(v.c < hi) & (ant(v.c) > ant(hi)), sL=v.c - 2 * v.atr, sS=v.c + 2 * v.atr, tL=m, tS=m)
    an = (hi - lo) / 1.; s = ant(an <= mn(an, 120) * 1.1) == 1; pon("Bollinger apretado", "E", v, up=s & (v.c > hi), dn=s & (v.c < lo), sL=m, sS=m, rr=2.)
    v = h1; r = rsi(v.c, 14); l20, h20 = ant(mn(v.l, 20)), ant(mx(v.h, 20)); rl, rh = ant(mn(r, 20)), ant(mx(r, 20)); pon("Divergencia de RSI", "E", v, up=(v.l < l20) & (r > rl + 5) & (r < 40), dn=(v.h > h20) & (r < rh - 5) & (r > 60), sL=v.c - 2 * v.atr, sS=v.c + 2 * v.atr, rr=2.)
    mc = ema(v.c, 12) - ema(v.c, 26); u, w = cruce(mc, ema(mc, 9)); e2 = ema(v.c, 200); pon("MACD con tendencia", "E", v, up=u & (v.c > e2) & (mc < 0), dn=w & (v.c < e2) & (mc > 0), sL=v.c - 2 * v.atr, sS=v.c + 2 * v.atr, rr=2.)
    u, w = cruce(sma(v.c, 50), sma(v.c, 200)); pon("Cruce dorado", "E", v, up=u, dn=w, sL=v.c - 3 * v.atr, sS=v.c + 3 * v.atr, xl=w, xs=u)
    v = h4; ga, gb = huecos(v); aT, aB = vigente(v.l, ga, 20), vigente(ant(v.h, 2), ga, 20); bT, bB = vigente(ant(v.l, 2), gb, 20), vigente(v.h, gb, 20)
    pon("Hueco (FVG)", "E", v, up=(v.l <= aT) & (v.c > aT) & (ant(v.l) > aT), dn=(v.h >= bB) & (v.c < bB) & (ant(v.h) < bB), sL=aB, sS=bT, rr=2.)
    H, L = ant(mx(v.h, 20)), ant(mn(v.l, 20)); rH, rL = vigente(H, v.c > H, 10), vigente(L, v.c < L, 10); pon("Ruptura y retesteo", "E", v, up=(v.l <= rH) & (v.c > rH) & (v.c < H), dn=(v.h >= rL) & (v.c < rL) & (v.c > L), sL=v.c - 1.5 * v.atr, sS=v.c + 1.5 * v.atr, rr=2.)
    r = rsi(v.c, 14); pon("RSI 30/70", "E", v, up=(r > 30) & (ant(r) <= 30), dn=(r < 70) & (ant(r) >= 70), sL=v.c - 2 * v.atr, sS=v.c + 2 * v.atr, rr=2.)
    po, pc = ant(v.o), ant(v.c); pon("Vela envolvente", "E", v, up=(pc < po) & (v.c > po) & (v.o <= pc), dn=(pc > po) & (v.c < po) & (v.o >= pc), sL=v.l, sS=v.h, rr=2.)
    v = d1; pr = v.h - v.l; hoy = np.r_[v.o[1:], np.nan]; pon("Ruptura de volatilidad", "E", v, bs=hoy + .5 * pr, ss=hoy - .5 * pr, sL=hoy - .5 * pr, sS=hoy + .5 * pr, flat=1435)
    pon("Viernes (compra)", "E", v, up=v.dow == 3, sL=v.c - 2 * v.atr, maxb=1)
    dc = v.c < ant(v.c); t3 = dc & (ant(dc) == 1) & (ant(dc, 2) == 1); pon("Tres días de baja", "E", v, up=t3 & (v.c > sma(v.c, 200)), sL=v.c - 2 * v.atr, xl=v.c > sma(v.c, 5), maxb=10)
    r2 = rsi(v.c, 2); t = sma(v.c, 200); pon("RSI(2)", "E", v, up=(r2 < 10) & (v.c > t), dn=(r2 > 90) & (v.c < t), sL=v.c - 3 * v.atr, sS=v.c + 3 * v.atr, xl=v.c > sma(v.c, 5), xs=v.c < sma(v.c, 5))
    cu = np.abs(v.c - v.o); mi, ma = np.minimum(v.c, v.o), np.maximum(v.c, v.o); pon("Pin bar", "E", v, up=(mi - v.l > 2 * cu) & (mi - v.l > .6 * pr) & (v.l < pl), dn=(v.h - ma > 2 * cu) & (v.h - ma > .6 * pr) & (v.h > ph), sL=v.l, sS=v.h, rr=2.)
    pon("Teoría del rango (CRT)", "E", v, up=(v.l < pl) & (v.c > pl) & (v.c < ph), dn=(v.h > ph) & (v.c < ph) & (v.c > pl), sL=v.l, sS=v.h, tL=ph, tS=pl)
    return R

def mercado(sym):
    _, D = sesiones_y_velas_nt8(sym, Q.PASADO); D = D.sort_values("t").reset_index(drop=True)
    I = D.set_index("t")[["o", "h", "l", "c"]]; rolls = detectar_rolls(I, sym); A = ajustar(I, rolls)
    for k in "ohlc": D[k] = A[k].to_numpy()
    fs = D.f.to_numpy(); u, j = np.unique(fs, return_inverse=True); from_ = np.array([Q_b(x) for x in u]); des = (from_ == "DESC")[j]
    corta = des & ~np.r_[des[1:], False]; ts = D.t.to_numpy("datetime64[m]").astype(np.int64) + 420; mi = ts % 1440
    con, est = costo(sym); o, h, l, c = (D[k].to_numpy(float) for k in "ohlc"); F = []
    for nom, (fu, v, k) in biblioteca(D).items():
        r = correr(o, h, l, c, v.bar, v.ini, des, corta, mi, k["lado"], k["sL"], k["sS"], k["bs"], k["ss"], k["exp"], k["rr"], k["tL"], k["tS"], k["xl"], k["xs"], k["maxb"], k["flat"])
        if not r: continue
        x = pd.DataFrame(r, columns=["e", "s", "lado", "pe", "ps", "riesgo"]); x["fecha"] = fs[x.e]; x["noche"] = fs[x.e] != fs[x.s]; x["atr"] = v.atr[np.maximum(v.bar[x.e] - 1, 0)]
        x["min"] = ts[x.s] - ts[x.e]; x["hora"] = mi[x.e]; x["bruto"] = (x.ps - x.pe) * x.lado; x["costo"] = con; x["est"] = est; x["sym"] = sym; x["regla"] = nom; x["fuente"] = fu; F.append(x)
    d = c[des]; dias = len(u[from_ == "DESC"]); drift = np.nansum(np.where(des[1:] & des[:-1], np.diff(c), 0)) / max((np.minimum(np.diff(ts), 4320) * (des[1:] & des[:-1])).sum(), 1)
    F = pd.concat(F); F["deriva"] = drift * F.lado * F["min"].clip(upper=99999); F["dias"] = dias; return F.reset_index(drop=True)

def Q_b(x):
    from edgelab import holdout
    return holdout.a5_bloque(int(x))

if __name__ == "__main__":
    ss = sys.argv[2:] or list(Q.FUTUROS_16)
    with Pool(4) as p: X = pd.concat(p.map(mercado, ss, chunksize=1)); X.to_pickle(sys.argv[1]); print(len(X), X.sym.nunique(), X.regla.nunique(), X.fecha.max())
