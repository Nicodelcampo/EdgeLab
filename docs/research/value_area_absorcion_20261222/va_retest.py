"""Entrada por retesteo del value area (máquina de estados causal) y disparadores de absorción aproximados con M1.

Convenciones: velas M1 con índice = APERTURA en hora de NY. Toda decisión usa velas cerradas; la entrada es la apertura M1
siguiente al cierre de la vela (de marco `tf`) que la dispara. No remuestrea ni mira la vela en formación.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
import numpy as np
import pandas as pd
from numba import njit

from edgelab.research.indicadores_agt_lite import construir_perfil_volumen
from edgelab.research import catalogo_condiciones as CC

RTH = {"NQ": (570, 960), "ES": (570, 960), "YM": (570, 960), "RTY": (570, 960), "GC": (500, 810), "CL": (540, 870)}
FILA = {"NQ": 4, "ES": 2, "YM": 4, "RTY": 5, "GC": 5, "CL": 5}          # ticks por fila del perfil
TICK = {"NQ": .25, "ES": .25, "YM": 1.0, "RTY": .1, "GC": .1, "CL": .01}
ENTRADA_DESDE, ENTRADA_HASTA, CIERRE = 571, 900, 960                    # minutos NY

RECHAZOS = ("close", "wick", "absorb", "vol_sin_abs", "mecha_sin_vol")


@dataclass(frozen=True)
class Cfg:
    fuente: str = "rth_prev"       # rth_prev | full_prev | dev
    tf: int = 5                    # minutos
    tend: str = "ema"              # no | ema
    d: float = 0.25                # distancia mínima de ruptura, en ATR del marco
    tol: float = 0.15              # tolerancia del retesteo, ATR
    n_min: int = 90                # minutos máximos entre ruptura y toque
    m_velas: int = 3               # velas tras el toque para rechazar
    inval: float = 0.5             # cierre de vuelta adentro más de inval*ATR anula
    rechazo: str = "close"
    rvol: float = 1.5
    mecha: float = 0.4
    retesteo: bool = True          # False = control "misma ruptura sin esperar"

    def dic(self):
        return asdict(self)


def atr_wilder(h, l, c, n=14):
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    return pd.Series(tr).ewm(alpha=1 / n, adjust=False).mean().to_numpy()


def con_piso(atr, ventana):
    """Piso causal: nunca menos que la mitad de la mediana de los últimos 5 días (en límites diarios el ATR tiende a 0)."""
    med = pd.Series(atr).rolling(ventana, min_periods=1).median().to_numpy()
    return np.maximum(atr, 0.5 * med)


def preparar(df: pd.DataFrame, sym: str, excluir_empalmes=True) -> dict:
    """df M1 (o,h,l,c,v; índice apertura NY), ya filtrado a las sesiones permitidas."""
    idx = pd.DatetimeIndex(df.index)
    fe = CC.fecha_operativa(idx)
    mn = (idx.hour * 60 + idx.minute).to_numpy(np.int64)
    a = {k: df[k].to_numpy(float) for k in ("o", "h", "l", "c", "v")}
    u, ini = np.unique(fe, return_index=True)
    P = dict(sym=sym, fe=fe, mn=mn, dias=u, ini=ini, fin=np.r_[ini[1:], len(fe)], **a)
    P["empalme"] = set()
    if excluir_empalmes:
        from edgelab.metasimu import roll_nt8 as RN
        if sym in RN.CALENDARIO:
            P["empalme"] = set(CC.saltos_por_empalme(df, sym, RN))
    P["atr5"] = marco(P, 5)["atr_m1"]
    return P


def marco(P: dict, tf: int) -> dict:
    """Velas de `tf` minutos sin cruzar sesiones. `i1` = índice M1 de la última vela base; la vela se conoce en su cierre."""
    cache = P.setdefault("_marcos", {})
    if tf in cache:
        return cache[tf]
    n = len(P["fe"])
    b = P["mn"] // tf
    nuevo = np.ones(n, bool)
    nuevo[1:] = (b[1:] != b[:-1]) | (P["fe"][1:] != P["fe"][:-1])
    st = np.flatnonzero(nuevo)
    i1 = np.r_[st[1:], n] - 1
    T = dict(o=P["o"][st], c=P["c"][i1], h=np.maximum.reduceat(P["h"], st), l=np.minimum.reduceat(P["l"], st),
             v=np.add.reduceat(P["v"], st), mn=b[st] * tf, fe=P["fe"][st], i0=st, i1=i1)
    T["atr"] = con_piso(atr_wilder(T["h"], T["l"], T["c"]), 1380 // tf * 5)
    ema = pd.Series(T["c"]).ewm(span=50, adjust=False).mean().to_numpy()
    T["ema"] = ema
    # tendencia conocida al cierre de cada vela: pendiente de la EMA50 en 10 velas y cierre del mismo lado
    slope = ema - np.r_[np.full(10, np.nan), ema[:-10]]
    T["tend"] = np.where((slope > 0) & (T["c"] > ema), 1, np.where((slope < 0) & (T["c"] < ema), -1, 0))
    T["rvol"] = T["v"] / pd.Series(T["v"]).shift(1).rolling(20, min_periods=20).mean().to_numpy()
    # ATR de la última vela CERRADA antes de cada vela M1 (unidad de medida)
    pos = np.searchsorted(T["i1"], np.arange(n), "left") - 1
    T["atr_m1"] = np.where(pos >= 0, T["atr"][np.maximum(pos, 0)], np.nan)
    cache[tf] = T
    return T


def _va(P, ii, sym):
    r = construir_perfil_volumen(P["h"][ii], P["l"][ii], P["c"][ii], P["v"][ii], tick_size=TICK[sym], row_ticks=FILA[sym])
    return (r["vah"], r["val"]) if r["valid"] else (np.nan, np.nan)


def niveles(P: dict, fuente: str) -> tuple[np.ndarray, np.ndarray]:
    """VAH/VAL por vela M1, conocidos ANTES de esa vela."""
    cache = P.setdefault("_niv", {})
    if fuente in cache:
        return cache[fuente]
    sym = P["sym"]
    ap, ci = RTH[sym]
    n = len(P["fe"])
    vah, val = np.full(n, np.nan), np.full(n, np.nan)
    prev = None
    for d, a, b in zip(P["dias"], P["ini"], P["fin"]):
        ii = np.arange(a, b)
        m = P["mn"][a:b]
        rth = ii[(m >= ap) & (m < ci)]
        if fuente == "dev":
            for t0 in range(ap + 30, CIERRE, 30):
                pas = rth[P["mn"][rth] < t0]
                sel = ii[(m >= t0) & (m < t0 + 30)]
                if len(pas) >= 25 and len(sel):
                    vah[sel], val[sel] = _va(P, pas, sym)
        else:
            base = rth if fuente == "rth_prev" else ii
            hoy = pd.Timestamp(str(d))
            if prev is not None and (hoy - prev[0]).days <= 4 and int(d) not in P["empalme"]:
                vah[a:b], val[a:b] = prev[1]
            prev = (hoy, _va(P, base, sym)) if len(base) >= 200 else None
    cache[fuente] = (vah, val)
    return vah, val


def nivel_falso(P, fuente, modo, semilla=7):
    """modo '+'/'-': value area corrida medio ancho; 'otro': la de otro día puesta relativa a la apertura RTH de hoy."""
    vah, val = niveles(P, fuente)
    if modo in ("+", "-"):
        s = (0.5 if modo == "+" else -0.5) * (vah - val)
        return vah + s, val + s
    sym = P["sym"]
    ap = RTH[sym][0]
    ap_dia = np.full(len(P["dias"]), np.nan)
    for k, (a, b) in enumerate(zip(P["ini"], P["fin"])):
        j = np.flatnonzero(P["mn"][a:b] == ap)
        if len(j):
            ap_dia[k] = P["o"][a + j[0]]
    dia = np.searchsorted(P["dias"], P["fe"])
    rvah, rval = vah - ap_dia[dia], val - ap_dia[dia]
    # representante de cada día: valores a las 12:00 (para 'dev' cambia dentro del día; se permuta el día entero)
    validos = np.unique(dia[np.isfinite(rvah)])
    rng = np.random.default_rng(semilla)
    perm = validos[rng.permutation(len(validos))]
    dona = dict(zip(validos.tolist(), perm.tolist()))
    ovah, oval = np.full(len(vah), np.nan), np.full(len(val), np.nan)
    for k, j in dona.items():
        a, b, a2, b2 = P["ini"][k], P["fin"][k], P["ini"][j], P["fin"][j]
        if fuente == "dev":
            tab = np.full((1440, 2), np.nan)
            tab[P["mn"][a2:b2]] = np.c_[rvah[a2:b2], rval[a2:b2]]
            x = tab[P["mn"][a:b]]
        else:
            f = a2 + np.flatnonzero(np.isfinite(rvah[a2:b2]))[0]
            x = np.array([rvah[f], rval[f]])[None, :]
        ovah[a:b], oval[a:b] = ap_dia[k] + x[:, 0], ap_dia[k] + x[:, 1]
    ovah[P["mn"] < ap] = np.nan
    oval[P["mn"] < ap] = np.nan
    return ovah, oval


@njit(cache=False)
def _maquina(o, h, l, c, atr, tend, rvol, mn, fe, lv_hi, lv_lo, tf, usa_tend, d, tol, n_velas, m_velas, inval,
             tipo, rv_min, mecha_min, retest, desde, hasta):
    """Una señal como máximo por día y lado. Devuelve (vela, lado, nivel, extremo del retesteo)."""
    n = len(c)
    out = np.empty((n // 10 + 10, 4))
    k = 0
    for lado in (1, -1):
        est = 0
        hecho = -1
        niv = 0.0
        tb = 0
        tt = 0
        ext = 0.0
        for i in range(1, n):
            if fe[i] != fe[i - 1]:
                est = 0
            if fe[i] == hecho or not atr[i - 1] > 0:
                continue
            a = atr[i - 1]
            ini_vela = mn[i]
            if ini_vela >= 1080 or ini_vela < desde - tf or ini_vela + tf > hasta:
                est = 0
                continue
            if est == 0:
                niv = lv_hi[i] if lado == 1 else lv_lo[i]
                if not np.isfinite(niv):
                    continue
                um = niv + lado * d * a
                if (c[i] - um) * lado > 0 and (c[i - 1] - um) * lado <= 0:
                    if usa_tend and tend[i - 1] != lado:
                        continue
                    if not retest:
                        out[k, 0] = i; out[k, 1] = lado; out[k, 2] = niv; out[k, 3] = niv
                        k += 1
                        hecho = fe[i]
                        continue
                    est = 1
                    tb = i
                continue
            # anulación: cerró de vuelta adentro
            if (niv - c[i]) * lado > inval * a:
                est = 0
                continue
            x = l[i] if lado == 1 else h[i]
            if est == 1:
                if i - tb > n_velas:
                    est = 0
                    continue
                if (x - niv) * lado <= tol * a:
                    est = 2
                    tt = i
                    ext = x
                else:
                    continue
            if (ext - x) * lado > 0:
                ext = x
            rg = h[i] - l[i]
            ok = False
            if rg > 0 and (c[i] - niv) * lado > 0:
                mecha = (min(o[i], c[i]) - l[i]) / rg if lado == 1 else (h[i] - max(o[i], c[i])) / rg
                favor = (c[i] - o[i]) * lado > 0
                alto = rvol[i] >= rv_min
                largo = mecha >= mecha_min
                if tipo == 0:
                    ok = favor
                elif tipo == 1:
                    ok = largo
                elif tipo == 2:
                    ok = alto and largo
                elif tipo == 3:
                    ok = alto and not largo
                else:
                    ok = largo and not alto
            if ok:
                out[k, 0] = i; out[k, 1] = lado; out[k, 2] = niv; out[k, 3] = ext
                k += 1
                hecho = fe[i]
                est = 0
            elif i - tt >= m_velas:
                est = 0
    return out[:k]


def _a_m1(P, T, filas, atr_tf):
    """Pasa (vela, lado, ...) a índice M1 de entrada (apertura siguiente, misma sesión, dentro de la ventana)."""
    i = filas[:, 0].astype(np.int64)
    e = T["i1"][i] + 1
    ok = e < len(P["fe"])
    ok[ok] &= (P["fe"][e[ok]] == T["fe"][i[ok]]) & (P["mn"][e[ok]] >= ENTRADA_DESDE) & (P["mn"][e[ok]] < ENTRADA_HASTA)
    return dict(e=e[ok], lado=filas[ok, 1].astype(np.int64), nivel=filas[ok, 2], ext=filas[ok, 3], atr_tf=atr_tf[i[ok]])


def senales(P: dict, cfg: Cfg, lv=None) -> dict:
    T = marco(P, cfg.tf)
    vah, val = niveles(P, cfg.fuente) if lv is None else lv
    hi, lo = vah[T["i0"]], val[T["i0"]]        # nivel vigente al abrir cada vela
    s = _maquina(T["o"], T["h"], T["l"], T["c"], T["atr"], T["tend"], np.nan_to_num(T["rvol"]), T["mn"], T["fe"], hi, lo,
                 cfg.tf, cfg.tend == "ema", cfg.d, cfg.tol, cfg.n_min // cfg.tf, cfg.m_velas, cfg.inval,
                 RECHAZOS.index(cfg.rechazo), cfg.rvol, cfg.mecha, cfg.retesteo, ENTRADA_DESDE, ENTRADA_HASTA)
    return _a_m1(P, T, s, T["atr"])


def absorcion_sola(P: dict, tf: int, tipo: str, rvol=2.0, mecha=0.4, ext=1.5, enfriar=30) -> dict:
    """Sin value area. tipo: abs (volumen alto + rechazo) | vol_sin_abs | mecha_sin_vol. Exige extensión previa contraria de
    `ext` ATR en 12 velas. Largo tras caída, corto tras suba. Enfriamiento de `enfriar` minutos por lado."""
    T = marco(P, tf)
    c, o, h, l = T["c"], T["o"], T["h"], T["l"]
    atr_p = np.r_[np.nan, T["atr"][:-1]]
    rg = np.where(h > l, h - l, np.nan)
    mov = np.full(len(c), np.nan)
    mov[13:] = c[12:-1] - c[:-13]
    mn = T["mn"]
    rv = T["rvol"]
    filas = []
    for lado in (1, -1):
        m = ((np.minimum(o, c) - l) if lado == 1 else (h - np.maximum(o, c))) / rg
        alto, largo = rv >= rvol, m >= mecha
        sel = {"abs": alto & largo, "vol_sin_abs": alto & ~largo, "mecha_sin_vol": largo & (rv < 1.0)}[tipo]
        sel &= (-lado * mov >= ext * atr_p) & (mn >= ENTRADA_DESDE - tf) & (mn + tf <= ENTRADA_HASTA)
        ult = -10 ** 9
        for i in np.flatnonzero(sel):
            if T["i1"][i] - ult >= enfriar:
                ult = T["i1"][i]
                filas.append((i, lado, l[i] if lado == 1 else h[i], l[i] if lado == 1 else h[i]))
    f = np.array(filas, float).reshape(-1, 4)
    f = f[np.argsort(f[:, 0], kind="stable")]
    return _a_m1(P, T, f, T["atr"])


HORIZONTES = (15, 30, 60, 120, 0)               # 0 = cierre 16:00


def matriz_dia(P):
    """(días x 1440) con índice M1 por minuto del día y del último M1 anterior a las 16:00 de cada sesión."""
    dia = np.searchsorted(P["dias"], P["fe"])
    cierre = np.full(len(P["dias"]), -1)
    m = P["mn"] < CIERRE
    cierre[dia[m]] = np.flatnonzero(m)          # queda el último
    return dia, cierre


def retornos(P, e, dia, cierre):
    """Retorno (largo) desde la apertura de e a cada horizonte, en ATR5 causal. NaN si no hay cierre."""
    out = np.full((len(e), len(HORIZONTES)), np.nan)
    if not len(e):
        return out
    clave = dia * 1440 + (P["mn"] + 360) % 1440          # minuto desde las 18:00: creciente
    cl = cierre[dia[e]]
    ok = (cl >= e) & (P["mn"][e] < CIERRE)
    for j, H in enumerate(HORIZONTES):
        # última vela M1 que abre antes de t+H (un hueco de minutos no corre el horizonte)
        f = np.minimum(np.searchsorted(clave, clave[e] + H, "left") - 1, cl) if H else cl
        out[ok, j] = (P["c"][f[ok]] - P["o"][e[ok]]) / P["atr5"][e[ok]]
    return out


@njit(cache=False)
def _salida(o, h, l, c, mn, e, lado, stop, obj, t_max, cierre_i):
    n = len(e)
    r = np.empty(n)
    for k in range(n):
        i0 = e[k]
        s = lado[k]
        px = np.nan
        for i in range(i0, cierre_i[k] + 1):
            if t_max > 0 and mn[i] - mn[i0] >= t_max:
                px = o[i]
                break
            if (l[i] <= stop[k]) if s == 1 else (h[i] >= stop[k]):
                px = min(o[i], stop[k]) if s == 1 else max(o[i], stop[k])      # stop antes que objetivo
                break
            if np.isfinite(obj[k]) and ((h[i] > obj[k]) if s == 1 else (l[i] < obj[k])):
                px = obj[k]
                break
        if not np.isfinite(px):
            px = c[cierre_i[k]]
        r[k] = s * (px - o[i0])
    return r


def salidas(P, S, dia, cierre, stop_tipo: str, rr: float = 0.0, t_max: int = 0):
    """stop_tipo 'extremo' (extremo del retesteo - 0,1 ATR) o 'nivel' (nivel - 0,5 ATR). Riesgo mínimo 0,5 ATR del marco.
    rr>0 objetivo en R; t_max>0 salida por minutos; siempre cierre 16:00. Devuelve (puntos, riesgo, válido)."""
    e, s = S["e"], S["lado"]
    ent = P["o"][e]
    a = S["atr_tf"]
    st = S["ext"] - s * 0.1 * a if stop_tipo == "extremo" else S["nivel"] - s * 0.5 * a
    riesgo = np.maximum((ent - st) * s, 0.5 * a)
    st = ent - s * riesgo
    obj = ent + s * rr * riesgo if rr else np.full(len(e), np.nan)
    cl = cierre[dia[e]]
    ok = cl >= e
    pts = np.full(len(e), np.nan)
    if ok.any():
        pts[ok] = _salida(P["o"], P["h"], P["l"], P["c"], P["mn"], e[ok], s[ok], st[ok], obj[ok], t_max, cl[ok])
    return pts, riesgo, ok
