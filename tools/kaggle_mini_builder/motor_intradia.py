#!/usr/bin/env python3
"""Mini-Builder INTRADÍA con bloques de mecanismos con señal conocida (MOTOR_MINI_BUILDER_INTRADIA, 2026-12-05).

Pre-registro: docs/research/motor_mini_builder_intradia_20261205/PREREGISTRO.md. Catálogo: config/mini_builder/catalogo_intradia.json.
Revisión que lo motiva: docs/research/motor_prop_20261205/REVISION_SALIDAS_ENTRADAS.md (el Mini-Builder H1 elegía reglas compradas de
varios días; acá todo cierra dentro de la sesión, como exige una prop de futuros).

Piezas (todas causales; la señal se evalúa al cierre de la vela k y se entra a la apertura de k+1):
- Velas de 5 min en hora de Nueva York armadas con el M1 de NT8 (sello = apertura de la vela). Sesión CME = (hora NY + 6 h).fecha.
- GATILLOS (mecanismos con evidencia en FACTORES.jsonl; una señal por sesión como mucho, separados en _L y _S):
    SOM       09:30–09:35: cierre > EMA12 de 5 min → compra; < → venta (F-SOM-QUANTLAB-NQ).
    FRANKLIN  cierre de las 10:00: arriba del máximo de Londres (03:00–09:30) y del VWAP de sesión → compra; abajo de ambos → venta
              (F-FRANKLIN-NY-LONDRES-VWAP).
    RQ5       banda de ruido de Zarattini, fábrica L60 · m1,0 · corte 11:30: |c − apertura 09:30| ≥ media del mismo movimiento en el mismo
              slot de las 60 sesiones previas, del lado del VWAP; primer slot del día (F-RQ5-REGIMEN-ROBUSTO).
    NYO       09:30–12:00: cierre > máximo de las 276 velas previas (≈ un día de Globex) → compra; < mínimo → venta
              (F de NYO_RUPTURA: informa en ES y YM).
    IBS       al cierre de las 09:30 (vela 09:25): IBS de la sesión CME previa < 0,2 → compra; > 0,8 → venta
              (F-MINI-BUILDER-BLOQUES-NATIVOS-IBS-CALIBRA).
- CONTEXTOS (por sesión, sólo con sesiones previas o velas ya cerradas): sin filtro; cierre previo > SMA 50 / 200 de sesiones;
  compresión ATR5/ATR50 < 0,8; sin gap (|cierre 09:25 − cierre RTH previo| < 0,25 ATR14).
- SALIDAS (todas dentro de la sesión; escala x = 0,5 × ATR14 diario previo):
    CIERRE_RTH(stop 1x | 2x) al cierre de las 16:00 · STOP_OBJ(stop 1x, objetivo 1x | 2x, tope 16:00) ·
    N_MIN(60 | 120 min, stop 2x, tope 16:00) · CIERRE_PLANO(stop 1x, hasta las 16:40).
  R neto = (lado × (salida − entrada) − fricción canónica) / x. Stop y objetivo en la misma vela: cuenta el stop; con gap se llena en
  la apertura.
- Selección (motor congelado): en DESC, combos con ≥ 2 operaciones por mes; orden por t del R por operación; Top-K = 6 con ≤ 2 por
  mecanismo.
- Nulo del motor: permutación por FRANJA (cada vela de 5 min se reemplaza por la de la misma franja horaria de otra sesión DESC al azar):
  conserva la deriva media y la volatilidad de cada franja, destruye toda dependencia dentro del día y entre días (lo que explotan los
  mecanismos). El mismo motor elige en la serie sintética y lo elegido se evalúa en REP real.
- Comparador de exposición: cada operación contra la media de la misma franja de entrada, lado y salida en TODAS las sesiones REP.

Uso:
  python tools/kaggle_mini_builder/motor_intradia.py contar <INST>          # frecuencia en DESC, sin retornos (potencia previa)
  python tools/kaggle_mini_builder/motor_intradia.py correr <INST> [nulos]  # 1 real + nulos (99) -> RESULTADO_<INST>.json
  python tools/kaggle_mini_builder/motor_intradia.py juntar                 # Fisher + exceso sobre exposición -> RESULTADO.json
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

try:
    from numba import njit
except Exception:  # noqa: BLE001
    def njit(*a, **k):
        def dec(f):
            return f
        return dec if not (a and callable(a[0])) else a[0]

OUT = ROOT / "docs/research/motor_mini_builder_intradia_20261205"
INST = ("NQ", "ES", "YM", "RTY")
DESDE, HASTA = "2008-01-01", "2025-07-31"
TOP_K, MAX_POR_MEC, OPS_MES_MIN, N_NULOS = 6, 2, 2.0, 99
SEMILLA_BASE = 20261205

MECANISMOS = ("SOM", "FRANKLIN", "RQ5", "NYO", "IBS")
GATILLOS = [f"{m}_{s}" for m in MECANISMOS for s in ("L", "S")]
CONTEXTOS = ["SIN_FILTRO", "TEND_SMA50", "TEND_SMA200", "COMP_ATR", "SIN_GAP"]
SALIDAS = {  # nombre: (tipo, stop_k, obj_k, minutos, minuto_tope)  · minuto_tope = minuto NY de APERTURA de la última vela permitida
    "CIERRE_RTH_s1": ("tope", 1.0, 0.0, 0, 955),
    "CIERRE_RTH_s2": ("tope", 2.0, 0.0, 0, 955),
    "STOP_OBJ_tp1": ("tope", 1.0, 1.0, 0, 955),
    "STOP_OBJ_tp2": ("tope", 1.0, 2.0, 0, 955),
    "N_MIN_60": ("nmin", 2.0, 0.0, 60, 955),
    "N_MIN_120": ("nmin", 2.0, 0.0, 120, 955),
    "CIERRE_PLANO": ("tope", 1.0, 0.0, 0, 995),
}


# ------------------------------------------------------------------------------------------------------------------------- datos
def cargar_5m(inst: str, carpeta: Path | None = None, bloques: tuple = ("DESC",), hasta: str = HASTA) -> pd.DataFrame:
    """M1 de NT8 (UTC) → velas de 5 min en hora NY, sólo las sesiones de A5 en `bloques` (por omisión sólo DESC: hasta el 2026-12-30 traía también REP y quien exploraba lo leía sin darse cuenta; HOLDOUT y EMBARGO
    sólo los pide un lector de holdout con apertura registrada, y TERMINAL nunca)."""
    if "TERMINAL" in bloques: raise ValueError("TERMINAL no se lee")
    from edgelab.holdout import a5_bloque
    carpeta = carpeta or ROOT / "data/m1nt8"
    df = pd.read_parquet(carpeta / f"{inst}_M1_nonadj_utc.parquet")
    idx = pd.DatetimeIndex(df.index if "datetime" not in df.columns else df["datetime"])
    if idx.tz is None:
        idx = idx.tz_localize("UTC")
    # el parquet M1 de NT8 viene sellado en la APERTURA de la vela (verificado: el volumen máximo cae en 09:30 y en 15:59, el minuto
    # del cierre de contado), así que no se corre
    ny = idx.tz_convert("America/New_York").tz_localize(None)
    m1 = pd.DataFrame({"o": df["open"].to_numpy(), "h": df["high"].to_numpy(), "l": df["low"].to_numpy(),
                       "c": df["close"].to_numpy(), "v": df["volume"].to_numpy(float)}, index=ny)
    m1 = m1[(m1.index >= DESDE) & (m1.index < pd.Timestamp(hasta) + pd.Timedelta(days=1))]
    b = m1.resample("5min").agg({"o": "first", "h": "max", "l": "min", "c": "last", "v": "sum"}).dropna(subset=["o", "h", "l", "c"])
    ses = (b.index + pd.Timedelta(hours=6)).strftime("%Y%m%d").astype(np.int64)
    blq = pd.Series(ses).map({s: a5_bloque(int(s)) for s in np.unique(ses)}).to_numpy()
    sel = np.isin(blq, bloques)
    b = b[sel].copy()
    b["ses"] = ses[sel]
    b["blq"] = blq[sel]
    return b


class Serie:
    """Arreglos de una serie de 5 min (real o sintética) y sus rasgos de sesión, todos causales."""

    def __init__(self, t: pd.DatetimeIndex, o, h, l, c, v, ses, blq):
        self.t = pd.DatetimeIndex(t)
        self.o, self.h, self.l, self.c = (np.asarray(x, float) for x in (o, h, l, c))
        self.v = np.maximum(np.asarray(v, float), 1e-9)
        self.ses = np.asarray(ses, np.int64)
        self.blq = np.asarray(blq)
        self.mins = (self.t.hour * 60 + self.t.minute).to_numpy(np.int64)
        self.fecha = self.t.strftime("%Y%m%d").to_numpy().astype(np.int64)
        self.n = len(self.c)
        self.us, self.sid = np.unique(self.ses, return_inverse=True)        # sesiones en orden y su índice por vela
        self._diarios()

    def _diarios(self):
        S = len(self.us)
        g = pd.DataFrame({"s": self.sid, "h": self.h, "l": self.l, "c": self.c, "m": self.mins})
        agg = g.groupby("s").agg(H=("h", "max"), L=("l", "min"), C=("c", "last"))
        H, L, C = (agg[k].to_numpy() for k in ("H", "L", "C"))
        pc = np.r_[np.nan, C[:-1]]
        tr = np.nanmax(np.vstack([H - L, np.abs(H - pc), np.abs(L - pc)]), axis=0)
        sh = lambda x: np.r_[np.nan, x[:-1]]                            # noqa: E731  (valor de la sesión previa)
        atr = lambda n: sh(pd.Series(tr).rolling(n, min_periods=n).mean().to_numpy())  # noqa: E731
        self.atr14, atr5, atr50 = atr(14), atr(5), atr(50)
        self.escala = 0.5 * self.atr14
        self.cierre_prev = sh(C)
        self.sma50 = sh(pd.Series(C).rolling(50, min_periods=50).mean().to_numpy())
        self.sma200 = sh(pd.Series(C).rolling(200, min_periods=200).mean().to_numpy())
        self.comp = atr5 / atr50
        rng = H - L
        self.ibs_prev = sh(np.where(rng > 0, (C - L) / np.where(rng > 0, rng, 1), np.nan))
        # cierre RTH (vela que abre a las 15:55) de la sesión previa
        rth_c = np.full(S, np.nan)
        k = np.flatnonzero(self.mins == 955)
        rth_c[self.sid[k]] = self.c[k]
        self.rth_c_prev = sh(rth_c)
        # primera/última vela de cada sesión
        self.ini = np.r_[0, np.flatnonzero(np.diff(self.sid)) + 1]
        self.fin = np.r_[self.ini[1:] - 1, self.n - 1]
        # vela por (sesión, minuto) para las franjas fijas
        self._pos = {}

    def vela(self, minuto: int) -> np.ndarray:
        """Índice de la vela que abre en `minuto` (NY) en cada sesión, o −1."""
        if minuto not in self._pos:
            out = np.full(len(self.us), -1, np.int64)
            k = np.flatnonzero(self.mins == minuto)
            out[self.sid[k]] = k
            self._pos[minuto] = out
        return self._pos[minuto]


# ------------------------------------------------------------------------------------------------------------------------- gatillos
def _ema(x: np.ndarray, n: int) -> np.ndarray:
    return pd.Series(x).ewm(span=n, adjust=False).mean().to_numpy()


def _vwap_sesion(S: Serie) -> np.ndarray:
    tp = (S.h + S.l + S.c) / 3
    df = pd.DataFrame({"s": S.sid, "pv": tp * S.v, "v": S.v})
    g = df.groupby("s")
    return (g.pv.cumsum() / g.v.cumsum()).to_numpy()


def gatillos(S: Serie) -> dict[str, np.ndarray]:
    """{gatillo: índice de la vela de señal por sesión (−1 = sin señal)}. Todo con datos ≤ cierre de esa vela."""
    nS = len(S.us)
    out = {g: np.full(nS, -1, np.int64) for g in GATILLOS}
    vw = _vwap_sesion(S)
    # SOM: vela 09:30
    k = S.vela(570); ok = k >= 0
    ema = _ema(S.c, 12)
    ks = k[ok]
    out["SOM_L"][np.flatnonzero(ok)[S.c[ks] > ema[ks]]] = ks[S.c[ks] > ema[ks]]
    out["SOM_S"][np.flatnonzero(ok)[S.c[ks] < ema[ks]]] = ks[S.c[ks] < ema[ks]]
    # FRANKLIN: vela 09:55 (cierra 10:00); Londres = 03:00–09:30 de la misma fecha NY
    lon = (S.mins >= 180) & (S.mins < 570)
    df = pd.DataFrame({"s": S.sid[lon], "h": S.h[lon], "l": S.l[lon]}).groupby("s")
    LH = np.full(nS, np.nan); LL = np.full(nS, np.nan)
    LH[df.h.max().index] = df.h.max().to_numpy(); LL[df.l.min().index] = df.l.min().to_numpy()
    k = S.vela(595); ok = np.flatnonzero(k >= 0); ks = k[ok]
    up = (S.c[ks] > LH[ok]) & (S.c[ks] > vw[ks]); dn = (S.c[ks] < LL[ok]) & (S.c[ks] < vw[ks])
    out["FRANKLIN_L"][ok[up]] = ks[up]; out["FRANKLIN_S"][ok[dn]] = ks[dn]
    # RQ5: slots que cierran 10:00, 10:30, 11:00, 11:30 (velas 595, 625, 655, 685); sigma del slot = media de las 60 sesiones previas
    k0 = S.vela(570); o930 = np.where(k0 >= 0, S.o[np.maximum(k0, 0)], np.nan)
    hecho_L = np.zeros(nS, bool); hecho_S = np.zeros(nS, bool)
    for m in (595, 625, 655, 685):
        k = S.vela(m)
        mov = np.where(k >= 0, np.abs(S.c[np.maximum(k, 0)] - o930), np.nan)
        sig = pd.Series(mov).rolling(60, min_periods=60).mean().shift(1).to_numpy()   # sesiones previas (las que tienen el slot)
        cm = np.where(k >= 0, S.c[np.maximum(k, 0)], np.nan); vwk = np.where(k >= 0, vw[np.maximum(k, 0)], np.nan)
        dispara = np.isfinite(sig) & (mov >= 1.0 * sig) & (k >= 0)
        L = dispara & (cm > o930) & (cm > vwk) & ~hecho_L & ~hecho_S
        Sx = dispara & (cm < o930) & (cm < vwk) & ~hecho_L & ~hecho_S
        out["RQ5_L"][L] = k[L]; out["RQ5_S"][Sx] = k[Sx]
        hecho_L |= L; hecho_S |= Sx
    # NYO: 09:30–11:55, cierre > máximo de las 276 velas previas (≈ 23 h de Globex); primera del día
    mx = pd.Series(S.h).rolling(276, min_periods=276).max().shift(1).to_numpy()
    mn = pd.Series(S.l).rolling(276, min_periods=276).min().shift(1).to_numpy()
    ven = (S.mins >= 570) & (S.mins <= 715)
    for g, cond in (("NYO_L", ven & (S.c > mx)), ("NYO_S", ven & (S.c < mn))):
        k = np.flatnonzero(cond)
        s_, prim = np.unique(S.sid[k], return_index=True)
        out[g][s_] = k[prim]
    # IBS de la sesión CME previa, señal al cierre de la vela 09:25
    k = S.vela(565); ok = k >= 0
    out["IBS_L"][ok & (S.ibs_prev < 0.2)] = k[ok & (S.ibs_prev < 0.2)]
    out["IBS_S"][ok & (S.ibs_prev > 0.8)] = k[ok & (S.ibs_prev > 0.8)]
    return out


def contextos(S: Serie) -> dict[str, np.ndarray]:
    """{contexto: bool por sesión}, conocido antes de las 09:30 (SIN_GAP usa el cierre de la vela 09:25)."""
    k = S.vela(565)
    c925 = np.where(k >= 0, S.c[np.maximum(k, 0)], np.nan)
    return {
        "SIN_FILTRO": np.ones(len(S.us), bool),
        "TEND_SMA50": S.cierre_prev > S.sma50,
        "TEND_SMA200": S.cierre_prev > S.sma200,
        "COMP_ATR": S.comp < 0.8,
        "SIN_GAP": np.abs(c925 - S.rth_c_prev) < 0.25 * S.atr14,
    }


# ------------------------------------------------------------------------------------------------------------------------- salidas
@njit(cache=True)
def _simular(o, h, l, c, mins, fin_ses, entradas, lados, escalas, stop_k, obj_k, n_velas, tope, fric):
    """R neto por entrada (NaN = no simulable). Entrada a la apertura de `e`; salida por stop/objetivo/tiempo/tope dentro de la sesión."""
    out = np.full(len(entradas), np.nan)
    for i in range(len(entradas)):
        e = entradas[i]; d = lados[i]; x = escalas[i]
        if e < 0 or not (x > 0) or mins[e] > tope:
            continue
        p0 = o[e]; st = p0 - d * stop_k * x; ob = p0 + d * obj_k * x if obj_k > 0 else np.nan
        ult = fin_ses[i]
        lim = e + n_velas - 1 if n_velas > 0 else ult
        px = np.nan
        j = e
        while j <= ult:
            if mins[j] > tope:
                px = c[j - 1] if j > e else o[e]
                break
            # stop primero (conservador); con gap, la apertura
            if (d > 0 and l[j] <= st) or (d < 0 and h[j] >= st):
                px = o[j] if ((d > 0 and o[j] < st) or (d < 0 and o[j] > st)) else st
                break
            if obj_k > 0 and ((d > 0 and h[j] >= ob) or (d < 0 and l[j] <= ob)):
                px = o[j] if ((d > 0 and o[j] > ob) or (d < 0 and o[j] < ob)) else ob
                break
            if j == lim or j == ult or mins[j] == tope:
                px = c[j]
                break
            j += 1
        if px == px:
            out[i] = (d * (px - p0) - fric) / x
    return out


def resultado(S: Serie, senal_k: np.ndarray, lado: int, salida: str, fric: float) -> np.ndarray:
    """R por sesión para señales en `senal_k` (−1 = sin operación → NaN)."""
    tipo, sk, ok_, nmin, tope = SALIDAS[salida]
    ses_i = np.flatnonzero(senal_k >= 0)
    k = senal_k[ses_i]
    e = k + 1
    valido = (e <= S.fin[ses_i])                                       # la entrada tiene que caer en la misma sesión
    out = np.full(len(senal_k), np.nan)
    if not valido.any():
        return out
    ses_i, e = ses_i[valido], e[valido]
    r = _simular(S.o, S.h, S.l, S.c, S.mins, S.fin[ses_i].astype(np.int64), e.astype(np.int64), np.full(len(e), float(lado)),
                 S.escala[ses_i].astype(float), sk, ok_, (nmin // 5) if tipo == "nmin" else 0, tope, float(fric))
    out[ses_i] = r
    return out


# ------------------------------------------------------------------------------------------------------------------------- motor
def todas_las_reglas(S: Serie, fric: float) -> dict[str, np.ndarray]:
    """{firma: R por sesión} para contexto × gatillo × salida."""
    G, C = gatillos(S), contextos(S)
    base = {}
    for g in GATILLOS:
        lado = 1 if g.endswith("_L") else -1
        for s in SALIDAS:
            base[(g, s)] = resultado(S, G[g], lado, s, fric)
    reglas = {}
    for c, m in C.items():
        for (g, s), r in base.items():
            reglas[f"{c}|{g}|{s}"] = np.where(m, r, np.nan)
    return reglas


def _t(x: np.ndarray) -> float:
    x = x[np.isfinite(x)]
    if len(x) < 3 or x.std(ddof=1) <= 0:
        return 0.0
    return float(x.mean() / x.std(ddof=1) * math.sqrt(len(x)))


def elegir(reglas: dict[str, np.ndarray], mascara: np.ndarray, meses: float) -> list[str]:
    """Motor congelado: ≥ 2 ops/mes en la máscara, orden por t, Top-K con ≤ 2 por mecanismo."""
    filas = []
    for f, r in reglas.items():
        x = r[mascara]
        n = int(np.isfinite(x).sum())
        if n / meses < OPS_MES_MIN:
            continue
        filas.append((_t(x), f))
    filas.sort(reverse=True)
    elegidas, cuenta = [], {}
    for t, f in filas:
        mec = f.split("|")[1].rsplit("_", 1)[0]
        if cuenta.get(mec, 0) >= MAX_POR_MEC:
            continue
        elegidas.append(f); cuenta[mec] = cuenta.get(mec, 0) + 1
        if len(elegidas) == TOP_K:
            break
    return elegidas


def nulo_por_franja(S: Serie, mascara_ses: np.ndarray, semilla: int) -> Serie:
    """Serie sintética de las sesiones en `mascara_ses`: cada vela toma el retorno y la forma de la vela de la misma franja (minutos
    desde las 18:00) de otra sesión al azar. Conserva deriva y volatilidad por franja; destruye dependencias dentro y entre días."""
    rng = np.random.default_rng(semilla)
    sel = np.flatnonzero(mascara_ses[S.sid])
    t = S.t[sel]; o, h, l, c, v = S.o[sel], S.h[sel], S.l[sel], S.c[sel], S.v[sel]
    dt = np.diff(t.asi8) / 6e10
    ref = np.r_[o[0], c[:-1]]
    ref = np.where(np.r_[False, dt > 4 * 1440], o, ref)                # tras un hueco entre bloques no hay retorno: referencia = apertura
    lr = np.log(np.vstack([o / ref, h / ref, l / ref, c / ref]))
    franja = (S.mins[sel] - 1080) % 1440
    src = np.arange(len(sel))
    for fr in np.unique(franja):
        ix = np.flatnonzero(franja == fr)
        src[ix] = ix[rng.permutation(len(ix))]
    lr = lr[:, src]
    nc = np.empty(len(sel)); no = np.empty(len(sel)); nh = np.empty(len(sel)); nl = np.empty(len(sel))
    prev = c[0] / math.exp(lr[3, 0])
    for i in range(len(sel)):
        no[i] = prev * math.exp(lr[0, i]); nh[i] = prev * math.exp(lr[1, i]); nl[i] = prev * math.exp(lr[2, i])
        nc[i] = prev * math.exp(lr[3, i]); prev = nc[i]
    nh = np.maximum.reduce([nh, no, nc]); nl = np.minimum.reduce([nl, no, nc])
    return Serie(t, no, nh, nl, nc, v[src], S.ses[sel], S.blq[sel])


def comparador(S: Serie, firma: str, fric: float, mascara: np.ndarray) -> np.ndarray:
    """Por sesión con operación: media del R de la misma franja de entrada, lado y salida en todas las sesiones de `mascara`."""
    c, g, s = firma.split("|")
    lado = 1 if g.endswith("_L") else -1
    k = gatillos(S)[g]
    r_regla = resultado(S, k, lado, s, fric)
    r_regla = np.where(contextos(S)[c], r_regla, np.nan)
    out = np.full(len(k), np.nan)
    cache = {}
    for i in np.flatnonzero(np.isfinite(r_regla) & mascara):
        m = int(S.mins[k[i]])
        if m not in cache:
            kk = S.vela(m)
            r = resultado(S, kk, lado, s, fric)
            cache[m] = float(np.nanmean(r[mascara])) if np.isfinite(r[mascara]).any() else np.nan
        out[i] = cache[m]
    return out


def _resumen_rep(S: Serie, firmas: list[str], fric: float, rep: np.ndarray, con_comparador: bool) -> dict:
    reglas = todas_las_reglas(S, fric)
    filas = []
    for f in firmas:
        x = reglas[f][rep]
        fila = dict(firma=f, n=int(np.isfinite(x).sum()), R_op=float(np.nanmean(x)) if np.isfinite(x).any() else None, t=_t(x))
        if con_comparador:
            comp = comparador(S, f, fric, rep)[rep]
            dif = x - comp
            fila.update(R_comp=float(np.nanmean(comp)) if np.isfinite(comp).any() else None,
                        exceso=float(np.nanmean(dif)) if np.isfinite(dif).any() else None, t_exceso=_t(dif))
        filas.append(fila)
    rs = [f["R_op"] for f in filas if f["R_op"] is not None]
    return dict(reglas=filas, mediana_R_op=float(np.median(rs)) if rs else None)


def correr(inst: str, n_nulos: int = N_NULOS) -> dict:
    from a5_campana import _fric
    t0 = time.time()
    b = cargar_5m(inst, bloques=("DESC", "REP"))      # campaña registrada con los dos bloques
    S = Serie(b.index, b.o, b.h, b.l, b.c, b.v, b.ses, b.blq)
    fric = float(_fric(inst))
    desc_ses = np.array([S.blq[S.ini[i]] == "DESC" for i in range(len(S.us))])
    rep_ses = ~desc_ses
    meses_desc = len({int(s) // 100 for s in S.us[desc_ses]})
    reglas = todas_las_reglas(S, fric)
    real = elegir(reglas, desc_ses, meses_desc)
    ev_real = _resumen_rep(S, real, fric, rep_ses, con_comparador=True)
    # episodios: R neto medio por año de REP de la canasta elegida (todas sus operaciones) y operaciones
    anio = S.us // 10000
    tod = np.vstack([np.where(rep_ses, reglas[f], np.nan) for f in real]) if real else np.zeros((0, len(S.us)))
    ev_real["episodios_por_anio"] = {int(a): dict(ops=int(np.isfinite(tod[:, anio == a]).sum()),
                                                  R_op=float(np.nanmean(tod[:, anio == a])) if np.isfinite(tod[:, anio == a]).any() else None)
                                     for a in np.unique(anio[rep_ses])}
    print(inst, "real", real, ev_real["mediana_R_op"], f"{time.time()-t0:.0f}s", flush=True)
    nulos = []
    for j in range(1, n_nulos + 1):
        Sn = nulo_por_franja(S, desc_ses, SEMILLA_BASE + j)
        dn = np.ones(len(Sn.us), bool)
        mn = len({int(s) // 100 for s in Sn.us})
        el = elegir(todas_las_reglas(Sn, fric), dn, mn)
        ev = _resumen_rep(S, el, fric, rep_ses, con_comparador=False)
        nulos.append(dict(semilla=SEMILLA_BASE + j, firmas=el, mediana_R_op=ev["mediana_R_op"]))
        print(inst, "nulo", j, ev["mediana_R_op"], f"{time.time()-t0:.0f}s", flush=True)
    rn = [x["mediana_R_op"] for x in nulos if x["mediana_R_op"] is not None]
    r = ev_real["mediana_R_op"]
    p = (1 + sum(1 for x in rn if x >= r)) / (1 + len(rn))
    res = dict(instrumento=inst, friccion_pts=fric, sesiones_desc=int(desc_ses.sum()), sesiones_rep=int(rep_ses.sum()),
               meses_desc=meses_desc, top_k=TOP_K, n_nulos=len(rn), real=dict(firmas=real, **ev_real), nulos=nulos,
               mediana_nulos=float(np.median(rn)) if rn else None, p_motor=p)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"RESULTADO_{inst}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def contar(inst: str) -> dict:
    """Frecuencia en DESC sin retornos: operaciones por mes de cada gatillo y por contexto (para la potencia previa)."""
    b = cargar_5m(inst, bloques=("DESC", "REP"))      # campaña registrada con los dos bloques
    S = Serie(b.index, b.o, b.h, b.l, b.c, b.v, b.ses, b.blq)
    desc = np.array([S.blq[S.ini[i]] == "DESC" for i in range(len(S.us))])
    rep = ~desc
    meses = {"DESC": len({int(s) // 100 for s in S.us[desc]}), "REP": len({int(s) // 100 for s in S.us[rep]})}
    G, C = gatillos(S), contextos(S)
    out = {"meses": meses, "sesiones": {"DESC": int(desc.sum()), "REP": int(rep.sum())}, "gatillos": {}}
    for g, k in G.items():
        out["gatillos"][g] = {blq: round(float(((k >= 0) & m).sum()) / meses[blq], 2) for blq, m in (("DESC", desc), ("REP", rep))}
    out["contextos_frac_desc"] = {c: round(float(np.nanmean(m[desc])), 3) for c, m in C.items()}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"FRECUENCIA_{inst}.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return out


def juntar() -> dict:
    R = {i: json.loads((OUT / f"RESULTADO_{i}.json").read_text()) for i in INST if (OUT / f"RESULTADO_{i}.json").exists()}
    ps = [r["p_motor"] for r in R.values()]
    chi = -2 * sum(math.log(p) for p in ps)
    # supervivencia de chi² con gl = 2k (forma cerrada; sin scipy): exp(−x/2) Σ_{i<k} (x/2)^i / i!
    pf = float(math.exp(-chi / 2) * sum((chi / 2) ** i / math.factorial(i) for i in range(len(ps)))) if ps else None
    exceso = {i: [f["exceso"] for f in r["real"]["reglas"] if f.get("exceso") is not None] for i, r in R.items()}
    out = dict(instrumentos=list(R), p_por_instrumento={i: r["p_motor"] for i, r in R.items()},
               mediana_real={i: r["real"]["mediana_R_op"] for i, r in R.items()},
               mediana_nulos={i: r["mediana_nulos"] for i, r in R.items()},
               chi2=chi, gl=2 * len(ps), p_fisher=pf,
               exceso_sobre_exposicion_mediana={i: float(np.median(v)) if v else None for i, v in exceso.items()},
               indices_con_exceso_positivo=sum(1 for v in exceso.values() if v and np.median(v) > 0))
    (OUT / "RESULTADO.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "contar":
        contar(a[1])
    elif a[0] == "correr":
        correr(a[1], int(a[2]) if len(a) > 2 else N_NULOS)
    else:
        juntar()
