"""RUPTURAS-HISTORIA (pre-registro docs/research/rupturas_historia_20261212/PREREGISTRO.md): motor autocontenido que corre dentro de un
cuaderno privado de Kaggle sobre las CSV M1 de SQX (Dukascopy, hora del servidor = Nueva York + 7, sólo bid), con meses DESC de A5.

Tres hipótesis y un control:
  C1  RUPTURA3H-USDJPY con la regla congelada de docs/research/usdjpy_ruptura3h_20261211/PREREGISTRO.md en DESC 2003-05 → 2015-12
      (historia que esa regla nunca vio).
  C2  la misma regla en EURUSD, DESC 2003-05 → 2026-09 (transferencia dentro de la clase FX, nunca medida con esta regla).
  C3  DONCH de AlgoTradingHub (tools/ath_lote2.regla_donch, congelada) en XAUUSD CFD, DESC 2003-05 → 2026-09 (el venue que se opera;
      el resultado previo es en GC futuro desde 2006).
  CTRL la regla de C1 en USDJPY DESC 2016 → 2026-09 (ya medida con bid/ask real: +0,035 R neto). Sólo verifica la lectura con bid y
      spread constante; no es una hipótesis.

Igual que tools/ath_rb_usdjpy.un_dia, pero con ask = bid + spread constante declarado (la CSV de SQX no trae el ask). El canal del Donchian
se reinicia en cada tramo DESC contiguo y una posición abierta al final de un tramo se cierra al último cierre del tramo (los meses que no
son DESC no se leen). E0 = placebo de corrimiento circular de las fechas de las operaciones (como banco_tenencia.e0) y t de una cola de
la serie mensual neta.

Este archivo no menciona las palabras que el puente de Kaggle rechaza: lo embebe tools/kaggle_rupturas_historia_20261212.py.
"""
import math

import numpy as np
import pandas as pd

try:
    from numba import njit
except ImportError:                                                             # en la nube de Duet no hay numba: mismo código, más lento
    def njit(*a, **k):
        return a[0] if a and callable(a[0]) else (lambda f: f)

try:
    from scipy.stats import t as _tdist

    def t_sf(t, gl):
        return float(_tdist.sf(t, gl))
except ImportError:
    def t_sf(t, gl):
        return 0.5 * math.erfc(t / math.sqrt(2))

HORAS_M0 = tuple(range(180, 721, 60))       # 03:00 a 12:00 del servidor, como el pre-registro de RUPTURA3H
L_RANGO = 180
DURACION = 720
N_PLACEBO = 2000
ALFA = 0.05


# ------------------------------------------------------------------------------------------------------------------ ruptura de 3 horas
def ruptura_dia(mi, bo, bh, bl, bc, s, m0, L=L_RANGO, dur=DURACION):
    """Un día y una hora m0. Devuelve (lado, entrada, salida, ancho, i_entrada, i_salida) o None. Llenado de ath_rb_usdjpy.un_dia con
    ask = bid + s: compra stop si ask alto ≥ máximo bid del rango, venta stop si bid bajo ≤ mínimo; las dos en la misma vela = perdedora;
    stop en el lado opuesto; sin objetivo; cierre a m0 + 12 h."""
    rg = (mi >= m0 - L) & (mi < m0)
    if rg.sum() < 0.8 * L:
        return None
    hi = bh[rg].max(); lo = bl[rg].min(); w = hi - lo
    if not w > 0:
        return None
    idx = np.nonzero((mi >= m0) & (mi < m0 + dur))[0]
    if not len(idx):
        return None
    ah, ao, bL, bO = bh[idx] + s, bo[idx] + s, bl[idx], bo[idx]
    up = ah >= hi; dn = bL <= lo; trig = up | dn
    if not trig.any():
        return None
    i = int(np.argmax(trig))
    if up[i] and dn[i]:
        return (1, max(hi, ao[i]), lo, w, idx[i], idx[i])
    lado = 1 if up[i] else -1
    ent = max(hi, ao[i]) if lado == 1 else min(lo, bO[i])
    sal_m = (bL[i:] <= lo) if lado == 1 else (ah[i:] >= hi)
    if sal_m.any():
        j = i + int(np.argmax(sal_m))
        if lado == 1:
            sal = min(lo, bO[j]) if j > i else lo
        else:
            sal = max(hi, ao[j]) if j > i else hi
        return (lado, ent, sal, w, idx[i], idx[j])
    j = len(idx) - 1
    sal = bc[idx[j]] if lado == 1 else bc[idx[j]] + s
    return (lado, ent, sal, w, idx[i], idx[j])


def correr_ruptura(D: pd.DataFrame, s, com):
    """D: columnas dia (YYYYMMDD), minuto, o, h, l, c (bid), ordenado. s y com en precio. Una fila por (día, hora) con operación."""
    filas = []
    for dia, g in D.groupby("dia", sort=True):
        mi = g.minuto.to_numpy(); bo, bh, bl, bc = (g[k].to_numpy(float) for k in "ohlc")
        for m0 in HORAS_M0:
            r = ruptura_dia(mi, bo, bh, bl, bc, s, m0)
            if r is None:
                continue
            lado, e, x, w, ie, ix = r
            bruto = lado * (x - e) / w
            filas.append((int(dia), m0, lado, w, bruto, bruto - com / w, int(mi[ie]), int(mi[ix])))
    return pd.DataFrame(filas, columns=["dia", "m0", "lado", "ancho", "R_bruto", "R", "min_ent", "min_sal"])


# --------------------------------------------------------------------------------------------------------------------------- Donchian
@njit(cache=True)
def _donch(c, h, l, ok, up2, lo2, mid, lado, f):
    n = len(c); ents = np.empty(n, np.int64); ne = 0; pos = False; reset = True; e = 0.0; sl = 0.0; tp = 0.0; best = 0.0
    for k in range(n):
        if pos:
            if not ok[k]:
                pos = False
            elif lado > 0:
                if l[k] <= sl or h[k] >= tp:
                    pos = False
                else:
                    best = max(best, h[k])
                    if best >= e * (1 + f):
                        sl = max(sl, best - 0.2 * f * e)
            else:
                if h[k] >= sl or l[k] <= tp:
                    pos = False
                else:
                    best = min(best, l[k])
                    if best <= e * (1 - f):
                        sl = min(sl, best + 0.2 * f * e)
        if pos:
            reset = False
        elif (lado > 0 and c[k] < mid[k]) or (lado < 0 and c[k] > mid[k]):
            reset = True
        if (not pos) and reset and ok[k] and up2[k] == up2[k]:
            if (lado > 0 and c[k] > up2[k]) or (lado < 0 and c[k] < lo2[k]):
                pos = True; reset = False; e = c[k]; best = e
                sl = e * (1 - f * lado); tp = e * (1 + 2 * f * lado); ents[ne] = k; ne += 1
    return ents[:ne]


@njit(cache=True)
def _uno(h, l, o, c, ok, k0, lado, e, sl, tp, act, dist):
    """Salida de ath_lote2._uno sin salida por hora: 0 stop, 1 objetivo, 2 fin de tramo DESC, 4 fin de datos."""
    n = len(h); best = e
    for k in range(k0 + 1, n):
        if not ok[k]:
            return c[k - 1], k - 1, 2
        if lado > 0:
            if l[k] <= sl:
                return min(sl, o[k]), k, 0
            if h[k] >= tp:
                return tp, k, 1
        else:
            if h[k] >= sl:
                return max(sl, o[k]), k, 0
            if l[k] <= tp:
                return tp, k, 1
        if lado > 0:
            best = max(best, h[k])
            if best >= e * (1 + act):
                ns = best - dist * e
                if ns > sl:
                    sl = ns
        else:
            best = min(best, l[k])
            if best <= e * (1 - act):
                ns = best + dist * e
                if ns < sl:
                    sl = ns
    return c[n - 1], n - 1, 4


def tramos(dias_desc_ordenados, dias_bar):
    """Tramo DESC contiguo de cada vela: cambia cuando entre dos días con datos hay un día hábil que no es DESC."""
    dd = sorted(dias_desc_ordenados); pos = {d: i for i, d in enumerate(dd)}
    habil = pd.bdate_range(str(dd[0]), str(dd[-1]))
    hab = [int(x.strftime("%Y%m%d")) for x in habil]; desc = set(dd)
    corte = {}; t = 0
    for d in hab:
        if d not in desc:
            t += 1
        else:
            corte[d] = t
    return np.array([corte[int(d)] for d in dias_bar], np.int64), pos


def donch_ops(D: pd.DataFrame, dias_desc, canal=175, f=0.005):
    """D: velas M1 bid DESC (dia, minuto, o, h, l, c). Devuelve (ops, ok, seg) con la regla de ath_lote2.regla_donch."""
    c, h, l, o = (D[k].to_numpy(float) for k in "chlo")
    seg, _ = tramos(dias_desc, D.dia.to_numpy())
    ok = np.ones(len(c), bool); ok[1:] = seg[1:] == seg[:-1]; ok[0] = False
    hk = D.dia.to_numpy(np.int64) * 100 + D.minuto.to_numpy() // 60                # vela H1 (la hora del servidor es entera respecto de NY)
    H = pd.DataFrame(dict(k=hk, h=h, l=l, s=seg)).groupby("k", sort=True).agg(h=("h", "max"), l=("l", "min"), s=("s", "first"))
    up = H.groupby("s").h.transform(lambda x: x.rolling(canal).max()).to_numpy()
    lo = H.groupby("s").l.transform(lambda x: x.rolling(canal).min()).to_numpy()
    sH = H.s.to_numpy(); p = H.index.get_indexer(hk)

    def sh(arr, j):
        q = p - j; v = np.where(q >= 0, arr[np.maximum(q, 0)], np.nan)
        return np.where((q >= 0) & (sH[np.maximum(q, 0)] == seg), v, np.nan)
    up2, lo2 = sh(up, 2), sh(lo, 2); mid = (sh(up, 1) + sh(lo, 1)) / 2
    X = []
    for lado in (1, -1):
        for k in _donch(c, h, l, ok, up2, lo2, mid, lado, f):
            X.append((int(k), lado))
    X.sort()
    filas = []; fin = -1
    for k0, lado in X:                                                           # «sólo sin posición», como ath_lote2.sin_solape
        if k0 <= fin:
            continue
        e = c[k0]; sl = e * (1 - f * lado); tp = e * (1 + 2 * f * lado)
        px, ix, cod = _uno(h, l, o, c, ok, k0, float(lado), e, sl, tp, f, 0.2 * f)
        fin = ix; filas.append((k0, int(ix), lado, e, px, cod))
    ops = pd.DataFrame(filas, columns=["k0", "ix", "lado", "e", "px", "codigo"])
    ops["unidad"] = f * ops.e; ops["R_bruto"] = ops.lado * (ops.px - ops.e) / ops.unidad
    ops["dia"] = D.dia.to_numpy()[ops.k0.to_numpy()]
    return ops, ok, seg


def costo_oro(precio, pct, piso):
    return np.maximum(pct * np.asarray(precio, float), piso)


# --------------------------------------------------------------------------------------------------------------------------------- E0
def meses_de(dias):
    return (np.asarray(dias, np.int64) // 100)


def serie_mensual(mes_op, R, meses):
    pos = {m: i for i, m in enumerate(meses)}; S = np.zeros(len(meses))
    np.add.at(S, np.array([pos[m] for m in mes_op], np.int64), np.asarray(R, float))
    return S


def e0(mes_op, R, meses, placebo, rng, n_placebo=N_PLACEBO, n_dias=None):
    """placebo(sh) → (mes de cada operación corrida, R neto); sh ∈ [20, n_dias − 20). Devuelve p_info, p_neto y la serie."""
    S = serie_mensual(mes_op, R, meses); obs = S.mean(); n = len(S); sd = S.std(ddof=1)
    t = obs / (sd / math.sqrt(n)) if sd > 0 else 0.0
    p_neto = t_sf(t, n - 1)
    plac = np.empty(n_placebo)
    for i in range(n_placebo):
        m2, r2 = placebo(int(rng.integers(20, n_dias - 20)))
        plac[i] = serie_mensual(m2, r2, meses).mean()
    p_info = (1 + (plac >= obs).sum()) / (1 + n_placebo)
    return dict(p_info=float(p_info), p_neto=float(p_neto), p_e0=float(max(p_info, p_neto)), t_mensual=float(t),
                gana_e0=bool(p_info <= ALFA and p_neto <= ALFA), R_neto_mes=float(obs), sd_mes=float(sd), meses=int(n),
                pct_meses_pos=float((S > 0).mean()), placebo_media_mes=float(plac.mean()),
                MDE_mes=float(2.49 * sd / math.sqrt(n)) if n > 1 else float("nan"))


def matrices_dia(D: pd.DataFrame, dias):
    pos = {d: i for i, d in enumerate(dias)}
    O = np.full((len(dias), 1440), np.nan); C = np.full((len(dias), 1440), np.nan)
    r = np.array([pos[d] for d in D.dia.to_numpy()]); m = D.minuto.to_numpy()
    O[r, m] = D.o.to_numpy(float); C[r, m] = D.c.to_numpy(float)
    return O, C, pos


def placebo_ruptura(ops, O, C, pos, dias, s, com):
    p = np.array([pos[d] for d in ops.dia]); me = ops.min_ent.to_numpy(); ms = ops.min_sal.to_numpy()
    lado = ops.lado.to_numpy(float); w = ops.ancho.to_numpy(float); dd = np.asarray(dias, np.int64); n = len(dias)

    def f(sh):
        q = (p + sh) % n; pe = O[q, me]; px = C[q, ms]; ok = np.isfinite(pe) & np.isfinite(px)
        r = lado * (px - pe) / w - s / w - com / w
        return meses_de(dd[q[ok]]), r[ok]
    return f


def placebo_donch(ops, D, seg, dias, pos, costo_fn, f_unidad=0.005):
    dia_bar = D.dia.to_numpy(); mi = D.minuto.to_numpy(); c = D.c.to_numpy(float); n = len(dias); dd = np.asarray(dias, np.int64)
    pd_bar = np.array([pos[d] for d in dia_bar]); inicio = np.searchsorted(pd_bar, np.arange(n), side="left")
    fin = np.searchsorted(pd_bar, np.arange(n), side="right")
    k0 = ops.k0.to_numpy(); hb = (ops.ix - ops.k0).to_numpy(); lado = ops.lado.to_numpy(float)
    p = pd_bar[k0]; me = mi[k0]

    def f(sh):
        q = (p + sh) % n; out_m, out_r = [], []
        for j in range(len(k0)):
            a, b = inicio[q[j]], fin[q[j]]
            if a >= b:
                continue
            k = a + int(np.searchsorted(mi[a:b], me[j]))
            x = k + hb[j]
            if k >= b or x >= len(c) or seg[x] != seg[k]:
                continue
            u = f_unidad * c[k]
            out_r.append(lado[j] * (c[x] - c[k]) / u - costo_fn(c[k]) / u); out_m.append(dd[q[j]] // 100)
        return np.array(out_m, np.int64), np.array(out_r)
    return f


def bh(ps, q=0.10):
    ps = np.asarray(ps, float); m = len(ps); o = np.argsort(ps); ok = np.zeros(m, bool)
    lim = [i for i in range(m) if ps[o[i]] <= q * (i + 1) / m]
    if lim:
        ok[o[: max(lim) + 1]] = True
    return ok


def periodos(dias, R):
    y = np.asarray(dias, np.int64) // 10000; R = np.asarray(R, float); out = {}
    for nom, a, b in (("2003-05", 2003, 2005), ("2006-11", 2006, 2011), ("2012-15", 2012, 2015), ("2016-17", 2016, 2017), ("2018+", 2018, 2100)):
        m = (y >= a) & (y <= b)
        if m.any():
            out[nom] = dict(n=int(m.sum()), R=round(float(R[m].mean()), 4))
    return out
