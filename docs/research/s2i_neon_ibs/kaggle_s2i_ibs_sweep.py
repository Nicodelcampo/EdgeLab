#!/usr/bin/env python3
"""Massive structured Swing-to-Intraday Prop sweep for the IBS family (STRICTLY A5 DESC ONLY).

PREREGISTRO: S2I_NEON_IBS_EXPLORACION_DESC_20261221
FAMILIA = "S2I_NEON_IBS"
HOLDOUT_PRIMERA_SESION = 20261001

Strict anti-leakage guarantees:
1. Cuts all M1 bars strictly < HOLDOUT_APERTURA_UTC_NS (2026-09-30T22:00:00Z) and all daily tables < 2026-10-01.
2. Uses the exact deterministic A5 partition (`a5_bloque`) from `edgelab/holdout.py` and retains ONLY `DESC` sessions.
3. Never touches REP, EMBARGO, HOLDOUT, or TERMINAL.
4. Applies exact K68 roll-exclusion (`roll_nt8` / `saltos_por_empalme`), causal lagged ATR20/IV/IBS/VIX, flat < 16:40 ET.
5. Charges BOTH canonical base friction (micro contracts MES/MNQ/MYM/M2K + EMD) AND real hourly-adjusted spreads
   measured in `docs/research/costo_1805_indices_20261221/MEDICION.md`.
"""
from __future__ import annotations

import datetime as dt
import gc
import hashlib
import json
import math
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from numba import njit

# =============================================================================
# 0. STRICT ANTI-LEAKAGE CONSTANTS & EXACT A5 PARTITION (from edgelab/holdout.py)
# =============================================================================
FAMILIA = "S2I_NEON_IBS"
PREREGISTRO = "S2I_NEON_IBS_EXPLORACION_DESC_20261221"
HOLDOUT_PRIMERA_SESION = 20261001
HOLDOUT_PRIMERA_SESION_INT = 20261001
HOLDOUT_APERTURA_UTC_NS = 1_790_805_600_000_000_000
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))

_A5_CACHE: dict[int, dict[int, str]] = {}


def a5_meses(anio: int) -> dict[int, str]:
    y = int(anio)
    if y in _A5_CACHE:
        return _A5_CACHE[y]
    sem = int.from_bytes(hashlib.sha256(f"{A5_SEMILLA}:{y}".encode()).digest()[:8], "little")
    perm = np.random.default_rng(sem).permutation(np.arange(1, 13))
    out: dict[int, str] = {}
    i = 0
    for nombre, k in A5_REPARTO:
        for m in perm[i : i + k]:
            out[int(m)] = nombre
        i += k
    _A5_CACHE[y] = out
    return out


def _dia_habil(td: int, paso: int) -> int:
    d = dt.date(td // 10000, td // 100 % 100, td % 100) + dt.timedelta(days=paso)
    while d.weekday() >= 5:
        d += dt.timedelta(days=paso)
    return int(d.strftime("%Y%m%d"))


def a5_bloque(trade_date: int) -> str:
    td = int(str(trade_date).replace("-", "")[:8])
    if td >= HOLDOUT_PRIMERA_SESION_INT:
        return "TERMINAL"
    b = a5_meses(td // 10000)[td // 100 % 100]
    if b != "HOLDOUT":
        for v in (_dia_habil(td, 1), _dia_habil(td, -1)):
            if v < HOLDOUT_PRIMERA_SESION_INT and a5_meses(v // 10000)[v // 100 % 100] == "HOLDOUT":
                return "EMBARGO"
    return b


# =============================================================================
# 1. CANONICAL COSTS + REAL HOURLY SPREAD ADJUSTMENT
# =============================================================================
SYMBOLS = ("ES", "NQ", "YM", "RTY", "EMD")
INDICES_4 = ("ES", "NQ", "YM", "RTY")
M0 = -360           # 18:00 ET of previous evening
COLUMNAS_MIN = 1380 # 18:00 .. 16:59 ET
HUECO_MAX_DIAS = 5

# Canonical base RT friction in points (micro MES/MNQ/MYM/M2K for ES/NQ/YM/RTY; EMD full)
TICK_SIZE = {"ES": 0.25, "NQ": 0.25, "YM": 1.0, "RTY": 0.1, "EMD": 0.1}
FRIC_BASE_PT = {"ES": 1.1550, "NQ": 1.9775, "YM": 7.4900, "RTY": 0.5761, "EMD": 0.6266}
FRIC_ADV_PT = {"ES": 1.6550, "NQ": 2.4775, "YM": 9.4900, "RTY": 0.7761, "EMD": 0.8266}
IV_COL = {"ES": "vix_close", "NQ": "vxn_close", "YM": "vxd_close", "RTY": "rvx_close", "EMD": "vix_close"}


def build_hourly_extra_pts(sym: str) -> tuple[np.ndarray, np.ndarray]:
    """Extra spread in points by minute column [0..1379] for (Mon-Thu/Fri, Sunday/Monday-open).

    Calibrated directly to `docs/research/costo_1805_indices_20261221/MEDICION.md`
    and `docs/research/auditoria_hallazgos_desc_20261221/EXPLORACION.md` (`18:30` extras:
    ES +0.09t, NQ +3.665t, YM +1.579t, RTY +1.80t).
    """
    ts = TICK_SIZE[sym]
    # Table of (minute_start, minute_end_excl, extra_ticks_normal, extra_ticks_sun)
    # minutes are session-relative: 18:00 = -360, 00:00 = 0, 09:30 = 570, 16:35 = 995
    tables = {
        "ES": [
            (-360, -355, 0.80, 1.00),
            (-355, -345, 0.23, 0.36),   # 18:05-18:15: 1.33t (Sun 1.46t) vs 1.10t
            (-345, -330, 0.17, 0.28),   # 18:15-18:30: 1.27t
            (-330, -240, 0.09, 0.15),   # 18:30-20:00: 1.18t
            (-240, 180,  0.07, 0.10),   # 20:00-03:00
            (180,  500,  0.04, 0.04),   # 03:00-08:20: 1.14t
            (500,  570,  0.02, 0.02),   # 08:20-09:30
            (570,  960,  0.00, 0.00),   # 09:30-16:00: 1.09t
            (960,  1020, 0.14, 0.14),   # 16:00-16:59: 1.24t
        ],
        "NQ": [
            (-360, -355, 7.62, 8.80),
            (-355, -345, 4.33, 6.62),   # 18:05-18:15: Mon-Thu 7.36t (+4.33), Sun 9.65t (+6.62)
            (-345, -330, 4.70, 5.80),   # 18:15-18:30: 7.73t
            (-330, -240, 3.665, 4.50),  # 18:30-20:00: 6.70t
            (-240, 180,  2.97, 3.30),   # 20:00-03:00
            (180,  500,  2.25, 2.25),   # 03:00-08:20: 5.28t
            (500,  570,  1.37, 1.37),   # 08:20-09:30
            (570,  960,  0.53, 0.53),   # 09:30-16:00: 3.56t vs 3.03t canon
            (960,  1020, 2.50, 2.50),   # 16:00-16:59: 5.53t
        ],
        "YM": [
            (-360, -355, 8.56, 9.50),
            (-355, -345, 2.53, 5.39),   # 18:05-18:15: Mon-Thu 4.22t (+2.53), Sun 7.08t (+5.39)
            (-345, -330, 2.32, 3.50),   # 18:15-18:30: 4.01t
            (-330, -240, 1.579, 2.20),  # 18:30-20:00: 3.27t
            (-240, 180,  1.28, 1.50),   # 20:00-03:00
            (180,  500,  0.98, 0.98),   # 03:00-08:20: 2.67t
            (500,  570,  0.51, 0.51),   # 08:20-09:30
            (570,  960,  0.04, 0.04),   # 09:30-16:00: 1.73t
            (960,  1020, 0.69, 0.69),   # 16:00-16:59: 2.38t
        ],
        "RTY": [
            (-360, -355, 4.50, 5.50),
            (-355, -345, 3.20, 4.20),
            (-345, -330, 2.50, 3.20),
            (-330, -240, 1.80, 2.30),
            (-240, 180,  1.40, 1.60),
            (180,  500,  1.00, 1.00),
            (500,  570,  0.50, 0.50),
            (570,  960,  0.00, 0.00),
            (960,  1020, 0.80, 0.80),
        ],
        "EMD": [
            (-360, -355, 8.00, 9.50),
            (-355, -345, 5.50, 7.50),
            (-345, -330, 4.50, 5.50),
            (-330, -240, 3.50, 4.20),
            (-240, 180,  2.80, 3.20),
            (180,  500,  2.00, 2.00),
            (500,  570,  1.00, 1.00),
            (570,  960,  0.00, 0.00),
            (960,  1020, 1.50, 1.50),
        ],
    }
    norm = np.zeros(COLUMNAS_MIN, dtype=np.float64)
    sun = np.zeros(COLUMNAS_MIN, dtype=np.float64)
    for m0, m1, tn, ts_ in tables[sym]:
        c0 = max(0, m0 - M0)
        c1 = min(COLUMNAS_MIN, m1 - M0)
        norm[c0:c1] = tn * ts
        sun[c0:c1] = ts_ * ts
    return norm, sun


# =============================================================================
# 2. DATA LOADING + K68 ROLL EXCLUSION (exact match with EdgeLab)
# =============================================================================
def find_data_dir() -> Path:
    candidates = [
        Path("/kaggle/input/edgelab-nt8-m1-futuros"),
        Path("/kaggle/input/datasets/nicolasbuttaro/edgelab-nt8-m1-futuros"),
    ]
    for p in candidates:
        if (p / "ES_M1_nonadj_utc.parquet").exists():
            return p
    root = Path("/kaggle/input")
    if root.exists():
        for fp in root.rglob("ES_M1_nonadj_utc.parquet"):
            return fp.parent
    raise FileNotFoundError("Could not locate ES_M1_nonadj_utc.parquet under /kaggle/input")


def fecha_operativa(idx: pd.DatetimeIndex) -> np.ndarray:
    t = idx + pd.Timedelta(hours=6)
    return (t.year * 10000 + t.month * 100 + t.day).to_numpy(dtype=np.int64)


def detectar_empalmes_k68(df: pd.DataFrame) -> dict[int, float]:
    """Exact K68 roll detection for quarterly equity futures (months 3, 6, 9, 12, days 4..18)."""
    t = df.index
    dt_ns = np.diff(t.values)
    idx_r = np.flatnonzero(dt_ns >= np.timedelta64(30, "m")) + 1
    if not len(idx_r):
        return {}
    horas = dt_ns[idx_r - 1] / np.timedelta64(1, "h")
    salto = df["o"].to_numpy(float)[idx_r] - df["c"].to_numpy(float)[idx_r - 1]
    ti = pd.DatetimeIndex(t[idx_r])
    minuto = ti.hour * 60 + ti.minute
    short_mask = horas < 3
    if short_mask.any():
        habitual = pd.Series(minuto[short_mask]).groupby(ti.year[short_mask]).agg(lambda x: x.mode().iloc[0])
        hab = habitual.reindex(ti.year).ffill().bfill().to_numpy()
    else:
        hab = np.full(len(ti), 18 * 60)
    fuera = np.abs(((minuto - hab + 720) % 1440) - 720) >= 120
    tipo = np.where(horas < 3, "corta", np.where(fuera & (horas >= 4), "anomala", np.where(horas >= 22, "larga", "otra")))
    r = pd.DataFrame({"salto": salto, "horas": horas, "tipo": tipo}, index=ti)
    r = r[r["horas"] < 96]
    larga = r["tipo"] == "larga"
    med = float(np.median(np.abs(r.loc[larga, "salto"]))) if larga.any() else 0.0
    v = r[r.index.month.isin((3, 6, 9, 12)) & (r.index.day >= 4) & (r.index.day <= 18)]
    sosp = v[(v["tipo"] == "anomala") | ((v["tipo"] == "larga") & (v["salto"].abs() >= 4.0 * (med or 1e-12)))]
    out: dict[int, float] = {}
    for ts_i, s_val in zip(pd.DatetimeIndex(sosp.index), sosp["salto"].to_numpy(float)):
        fe = int(fecha_operativa(pd.DatetimeIndex([ts_i]))[0])
        if abs(s_val) > abs(out.get(fe, 0.0)):
            out[fe] = float(s_val)
    return out


def minuto_col(hhmm: str) -> int:
    m = int(hhmm[:2]) * 60 + int(hhmm[3:])
    m_rel = m - 1440 if m >= 1080 else m
    return m_rel - M0


def load_market_desc(sym: str, data_dir: Path) -> dict[str, Any]:
    """Load a single futures market strictly in A5 DESC (< 2026-10-01) into dense [N_ses, 1380] arrays."""
    raw = pd.read_parquet(data_dir / f"{sym}_M1_nonadj_utc.parquet")
    t_utc = pd.DatetimeIndex(raw.index if "datetime" not in raw else raw["datetime"]).astype("datetime64[ns]")
    ok_pre = t_utc.asi8 < HOLDOUT_APERTURA_UTC_NS
    raw = raw.loc[ok_pre]
    t_utc = t_utc[ok_pre]
    ny = t_utc.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    df = pd.DataFrame(
        {
            "o": raw["open"].to_numpy(float),
            "h": raw["high"].to_numpy(float),
            "l": raw["low"].to_numpy(float),
            "c": raw["close"].to_numpy(float),
            "v": raw["volume"].to_numpy(float),
        },
        index=ny,
    )
    del raw
    fe_all = fecha_operativa(df.index)
    u_fe = np.unique(fe_all)
    # Hard verification: zero terminal dates
    if len(u_fe) and int(u_fe.max()) >= HOLDOUT_PRIMERA_SESION_INT:
        raise RuntimeError(f"{sym}: TERMINAL session detected!")
    bmap = {int(f): a5_bloque(int(f)) for f in u_fe}
    desc_mask = np.array([bmap[int(f)] == "DESC" for f in fe_all], dtype=bool)
    df = df.loc[desc_mask].sort_index()
    saltos = detectar_empalmes_k68(df)

    idx = pd.DatetimeIndex(df.index)
    f = fecha_operativa(idx)
    hm = idx.hour.to_numpy() * 60 + idx.minute.to_numpy()
    m_rel = np.where(hm >= 1080, hm - 1440, hm)
    ses = np.unique(f)
    n_ses = len(ses)

    # Contiguity and empalme flags
    dts = [dt.date(int(x) // 10000, int(x) // 100 % 100, int(x) % 100) for x in ses]
    dias_diff = np.array([(b - a).days for a, b in zip(dts[:-1], dts[1:])], dtype=np.int64)
    contigua = np.r_[False, dias_diff <= HUECO_MAX_DIAS]
    empalme = np.isin(ses, list(saltos.keys()))
    limpia = contigua & (~empalme) & (~np.r_[False, empalme[:-1]])
    dow = np.array([d.weekday() for d in dts], dtype=np.int64)  # 0=Mon (opens Sun 18:00)..4=Fri

    # Dense matrices [n_ses, 1380]
    ok_col = (m_rel - M0 >= 0) & (m_rel - M0 < COLUMNAS_MIN)
    ri = np.searchsorted(ses, f[ok_col])
    ci = (m_rel[ok_col] - M0).astype(np.int64)
    O = np.full((n_ses, COLUMNAS_MIN), np.nan, dtype=np.float64)
    H = np.full((n_ses, COLUMNAS_MIN), np.nan, dtype=np.float64)
    L = np.full((n_ses, COLUMNAS_MIN), np.nan, dtype=np.float64)
    C = np.full((n_ses, COLUMNAS_MIN), np.nan, dtype=np.float64)
    V = np.full((n_ses, COLUMNAS_MIN), np.nan, dtype=np.float64)
    O[ri, ci] = df["o"].to_numpy(float)[ok_col]
    H[ri, ci] = df["h"].to_numpy(float)[ok_col]
    L[ri, ci] = df["l"].to_numpy(float)[ok_col]
    C[ri, ci] = df["c"].to_numpy(float)[ok_col]
    V[ri, ci] = df["v"].to_numpy(float)[ok_col]
    del df
    gc.collect()

    def primera(X: np.ndarray, col_a: int, tol: int = 5) -> np.ndarray:
        W = X[:, col_a : col_a + tol + 1]
        ok = np.isfinite(W)
        i0 = ok.argmax(1)
        return np.where(ok.any(1), W[np.arange(n_ses), i0], np.nan)

    def rango_col(ca: int, cb: int) -> tuple[np.ndarray, np.ndarray]:
        Hs, Ls = H[:, ca:cb], L[:, ca:cb]
        hay = np.isfinite(Hs).any(1)
        h_max = np.where(hay, np.max(np.where(np.isfinite(Hs), Hs, -np.inf), axis=1), np.nan)
        l_min = np.where(hay, np.min(np.where(np.isfinite(Ls), Ls, np.inf), axis=1), np.nan)
        return h_max, l_min

    def previo(x: np.ndarray) -> np.ndarray:
        y = np.full(n_ses, np.nan, dtype=np.float64)
        y[1:] = x[:-1]
        y[~contigua] = np.nan
        return y

    # RTH [09:30, 15:55) / [09:30, 15:56)
    c_930 = minuto_col("09:30")
    c_1555 = minuto_col("15:55")
    c_1556 = minuto_col("15:56")
    c_1805 = minuto_col("18:05")
    c_1830 = minuto_col("18:30")

    h_rth55, l_rth55 = rango_col(c_930, c_1555)
    c_open1555 = primera(O, c_1555, 5)
    with np.errstate(invalid="ignore", divide="ignore"):
        ibs_today = np.where(h_rth55 > l_rth55, (c_open1555 - l_rth55) / (h_rth55 - l_rth55), np.nan)
    ibs_prev = previo(ibs_today)
    ibs_prev2 = previo(ibs_prev)

    # ATR20 exactly as in edgelab/sdk/fichas.py line 106
    h_rth56, l_rth56 = rango_col(c_930, c_1556)
    rng_rth = np.where(h_rth56 > l_rth56, h_rth56 - l_rth56, np.nan)
    atr20 = pd.Series(rng_rth).rolling(20, min_periods=10).mean().shift(1).to_numpy(dtype=np.float64)

    # Previous RTH levels (for D2 continuation & structural targets)
    prev_h = previo(h_rth55)
    prev_l = previo(l_rth55)
    prev_c = previo(c_open1555)
    prev_mid = 0.5 * (prev_h + prev_l)
    prev2_h = previo(prev_h)
    prev2_c = previo(prev_c)

    # Overnight features known causally at 09:30 ET
    o_930 = primera(O, c_930, 10)
    o_1830 = primera(O, c_1830, 15)
    on_h, on_l = rango_col(c_1805, c_930)
    with np.errstate(invalid="ignore", divide="ignore"):
        on_ret_atr = (o_930 - prev_c) / atr20
        on_dip_atr = (on_l - prev_c) / atr20
        on_reclaim_atr = (o_930 - on_l) / atr20

    ex_norm, ex_sun = build_hourly_extra_pts(sym)

    return dict(
        sym=sym,
        ses=ses,
        dow=dow,
        contigua=contigua,
        empalme=empalme,
        limpia=limpia,
        O=O,
        H=H,
        L=L,
        C=C,
        V=V,
        ibs_today=ibs_today,
        ibs_prev=ibs_prev,
        ibs_prev2=ibs_prev2,
        atr20=atr20,
        prev_h=prev_h,
        prev_l=prev_l,
        prev_c=prev_c,
        prev_mid=prev_mid,
        prev2_h=prev2_h,
        prev2_c=prev2_c,
        o_930=o_930,
        o_1830=o_1830,
        on_ret_atr=on_ret_atr,
        on_dip_atr=on_dip_atr,
        on_reclaim_atr=on_reclaim_atr,
        ex_norm=ex_norm,
        ex_sun=ex_sun,
    )


# =============================================================================
# 3. NUMBA TRIGGERS (exact replica of edgelab/sdk/disparadores.py) & EXECUTION
# =============================================================================
@njit(cache=False)
def _extremo(X: np.ndarray, n: int, signo: float) -> np.ndarray:
    f, c = X.shape
    Y = np.full((f, c), np.nan)
    cola = np.empty(c, np.int64)
    for i in range(f):
        a = 0
        b = 0
        for j in range(c):
            while a < b and cola[a] <= j - n:
                a += 1
            if np.isfinite(X[i, j]):
                while a < b and signo * X[i, cola[b - 1]] <= signo * X[i, j]:
                    b -= 1
                cola[b] = j
                b += 1
            if a < b:
                Y[i, j] = X[i, cola[a]]
    return Y


@njit(cache=False)
def _llenar(X: np.ndarray) -> np.ndarray:
    Y = X.copy()
    for i in range(X.shape[0]):
        for j in range(1, X.shape[1]):
            if not np.isfinite(Y[i, j]):
                Y[i, j] = Y[i, j - 1]
    return Y


@njit(cache=False)
def _nuevo_nb(x: np.ndarray) -> np.ndarray:
    f, c = x.shape
    y = np.zeros((f, c), dtype=np.bool_)
    for i in range(f):
        y[i, 0] = x[i, 0]
        for j in range(1, c):
            y[i, j] = x[i, j] and (not x[i, j - 1])
    return y


@njit(cache=False)
def _vwap_nb(H: np.ndarray, L: np.ndarray, C: np.ndarray, V: np.ndarray) -> np.ndarray:
    f, c = C.shape
    out = np.full((f, c), np.nan)
    for i in range(f):
        av = 0.0
        apv = 0.0
        for j in range(c):
            v = V[i, j]
            if np.isfinite(v) and v > 0.0 and np.isfinite(H[i, j]) and np.isfinite(L[i, j]) and np.isfinite(C[i, j]):
                tp = (H[i, j] + L[i, j] + C[i, j]) / 3.0
                av += v
                apv += v * tp
            if av > 0.0:
                out[i, j] = apv / av
    return out


def trig_giro(H: np.ndarray, L: np.ndarray, C_fill: np.ndarray, u: np.ndarray, atr: float, velas: int, memoria: int) -> np.ndarray:
    max_m = _extremo(H, memoria, 1.0)
    min_v2 = _extremo(L, velas * 2, -1.0)
    max_v = _extremo(H, velas, 1.0)
    prev_max_v = np.full_like(max_v, np.nan)
    prev_max_v[:, 1:] = max_v[:, :-1]
    cayo = (max_m - min_v2) >= (atr * u[:, None])
    return _nuevo_nb(cayo & (C_fill > prev_max_v))


def trig_barrida(L: np.ndarray, C_fill: np.ndarray, u: np.ndarray, memoria: int, espera: int, atr_min: float = 0.0) -> np.ndarray:
    min_m = _extremo(L, memoria, -1.0)
    nivel = np.full_like(min_m, np.nan)
    nivel[:, espera:] = min_m[:, :-espera]
    piso = _extremo(L, espera, -1.0)
    return _nuevo_nb((piso < nivel - atr_min * u[:, None]) & (C_fill > nivel))


def trig_falla_rango(H: np.ndarray, L: np.ndarray, C_fill: np.ndarray, i0: int, rango: int, espera: int) -> np.ndarray:
    b = L[:, i0 : i0 + rango]
    ok = np.isfinite(b).any(1)
    base = np.where(ok, np.min(np.where(np.isfinite(b), b, np.inf), axis=1), np.nan)[:, None]
    piso = _extremo(L, espera, -1.0)
    d = (piso < base) & (C_fill > base)
    d[:, : i0 + rango] = False
    return _nuevo_nb(d)


def trig_vwap_reclamo(C: np.ndarray, C_fill: np.ndarray, L: np.ndarray, W: np.ndarray, u: np.ndarray, min_abajo: int, atr: float) -> np.ndarray:
    diff = np.where(np.isfinite(C), C_fill - W, np.nan)
    abajo = _extremo(diff, min_abajo, 1.0)
    lejos = _extremo(diff, min_abajo, -1.0)
    p_ab = np.full_like(abajo, np.nan)
    p_ab[:, 1:] = abajo[:, :-1]
    p_le = np.full_like(lejos, np.nan)
    p_le[:, 1:] = lejos[:, :-1]
    return _nuevo_nb((C_fill > W) & (p_ab < 0.0) & (p_le <= -atr * u[:, None]))


@njit(cache=False)
def sim_fixed_nb(
    O: np.ndarray,
    H: np.ndarray,
    L: np.ndarray,
    u: np.ndarray,
    dow: np.ndarray,
    valid: np.ndarray,
    i0_arr: np.ndarray,
    i1: int,
    tol: int,
    stop_atr: float,
    tp_r: float,
    tp_level: np.ndarray,
    be_trig_atr: float,
    trail_act_atr: float,
    trail_dist_atr: float,
    fric_base_pt: float,
    ex_norm: np.ndarray,
    ex_sun: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Fixed-time entry simulation (with optional stop, fixed/structural TP, breakeven, trailing stop).
    Returns arrays [n_ses]: (bruto_R, cost_base_R, cost_hor_R, has_trade, stopped).
    """
    n, cols = O.shape
    bruto = np.full(n, np.nan)
    c_base = np.full(n, np.nan)
    c_hor = np.full(n, np.nan)
    has_tr = np.zeros(n, dtype=np.bool_)
    stopped = np.zeros(n, dtype=np.float64)

    for i in range(n):
        if not valid[i]:
            continue
        ui = u[i]
        if not np.isfinite(ui) or ui <= 0.0:
            continue
        i0 = i0_arr[i]
        if i0 >= i1:
            continue
        # Find entry bar in [i0, min(i0+tol, i1)]
        e = -1
        e_lim = min(i0 + tol, i1)
        for j in range(i0, e_lim + 1):
            if np.isfinite(O[i, j]):
                e = j
                break
        if e < 0:
            continue
        # Find exit bar in [i1, min(i1+tol, cols-1)]
        fin = -1
        f_lim = min(i1 + tol, cols - 1)
        for j in range(i1, f_lim + 1):
            if np.isfinite(O[i, j]):
                fin = j
                break
        if fin < 0 or fin <= e:
            continue

        pe = O[i, e]
        px = O[i, fin]
        risk = ui * (stop_atr if stop_atr > 0.0 else 1.0)
        hay_stop = stop_atr > 0.0
        sp = pe - risk if hay_stop else -1e18

        use_tp = False
        tp = 1e18
        if tp_r > 0.0:
            tp = pe + tp_r * risk
            use_tp = True
        elif np.isfinite(tp_level[i]) and tp_level[i] > pe:
            tp = tp_level[i]
            use_tp = True

        sale = px
        toca = 0.0
        cur_sp = sp
        max_h = pe
        be_armed = False
        trail_armed = False

        for m in range(e, fin):
            if not np.isfinite(L[i, m]):
                continue
            # Check stop first (conservative: gap exits at open for m > e)
            if hay_stop or be_armed or trail_armed:
                if L[i, m] <= cur_sp:
                    if m > e and np.isfinite(O[i, m]) and O[i, m] < cur_sp:
                        sale = O[i, m]
                    else:
                        sale = cur_sp
                    toca = 1.0
                    break
            # Check TP (must cross strictly, conservative)
            if use_tp and np.isfinite(H[i, m]) and H[i, m] > tp:
                sale = tp
                break
            # Update high-water mark AFTER checking stop/TP on bar m (strictly causal for bar m+1!)
            if np.isfinite(H[i, m]) and H[i, m] > max_h:
                max_h = H[i, m]
                if be_trig_atr > 0.0 and (max_h - pe) >= be_trig_atr * ui:
                    if pe > cur_sp:
                        cur_sp = pe
                    be_armed = True
                if trail_act_atr > 0.0 and (max_h - pe) >= trail_act_atr * ui:
                    cand = max_h - trail_dist_atr * ui
                    if cand > cur_sp:
                        cur_sp = cand
                    trail_armed = True

        ex_pt = ex_sun[e] if dow[i] == 0 else ex_norm[e]
        bruto[i] = (sale - pe) / risk
        c_base[i] = fric_base_pt / risk
        c_hor[i] = (fric_base_pt + ex_pt) / risk
        has_tr[i] = True
        stopped[i] = toca

    return bruto, c_base, c_hor, has_tr, stopped


@njit(cache=False)
def sim_trigger_nb(
    D: np.ndarray,
    O: np.ndarray,
    H: np.ndarray,
    L: np.ndarray,
    u: np.ndarray,
    dow: np.ndarray,
    valid: np.ndarray,
    i0: int,
    hasta: int,
    i1: int,
    tol: int,
    stop_atr: float,
    tp_r: float,
    tope: int,
    enfriamiento: int,
    daily_loss_cap_r: float,
    be_trig_atr: float,
    fric_base_pt: float,
    ex_norm: np.ndarray,
    ex_sun: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Multi-shot trigger execution matching `edgelab/sdk/disparadores.py` with hourly spread & optional daily loss cap.
    Returns (bruto_R_sum, cost_base_R_sum, cost_hor_R_sum, n_shots, stop_frac).
    Note: R is normalized by `risk = stop_atr * u` (same as `fichas.py::_con_disparador`) AND we ALSO keep
    `risk_scale = stop_atr` so portfolio R/mes is measured in consistent 1-ATR-equivalent OR 1-R-per-shot;
    specifically, to match `ibs_reentradas_control_20261221` (comparable ATR/mes), we scale returns by `risk / u = stop_atr`
    when computing ATR-normalized portfolio metrics OR keep exact R-per-stop. Wait: let's return exact `ATR`-equivalent R
    (divided by `u[i]`) so EVERY strategy with stop=0.5, 0.75, 1.0, 1.5, or no stop has the EXACT SAME risk budget
    per session (1.0 ATR = 1 R base unit)! This makes `R/mes`, `Peor mes`, `Peor dia`, and `Sharpe` 100% apple-to-apple
    comparable across all stop sizes!
    """
    n, cols = O.shape
    bruto = np.full(n, np.nan)
    c_base = np.full(n, np.nan)
    c_hor = np.full(n, np.nan)
    shots = np.zeros(n, dtype=np.int64)
    st_sum = np.zeros(n, dtype=np.float64)

    for i in range(n):
        if not valid[i]:
            continue
        ui = u[i]
        if not np.isfinite(ui) or ui <= 0.0:
            continue
        fin = -1
        f_lim = min(i1 + tol, cols - 1)
        for q in range(i1, f_lim + 1):
            if np.isfinite(O[i, q]):
                fin = q
                break
        if fin < 0 or fin <= i0:
            continue
        px = O[i, fin]
        risk_pts = ui * (stop_atr if stop_atr > 0.0 else 1.0)
        hay_stop = stop_atr > 0.0

        j = i0
        k = 0
        lim_j = min(hasta, fin)
        sum_b = 0.0
        sum_cb = 0.0
        sum_ch = 0.0
        sum_st = 0.0
        cum_net_atr = 0.0

        while j < lim_j and k < tope:
            if not D[i, j]:
                j += 1
                continue
            e = j + 1
            while e < fin and not np.isfinite(O[i, e]):
                e += 1
            if e >= fin or e > j + 15:
                j += 1
                continue
            pe = O[i, e]
            cur_sp = pe - risk_pts if hay_stop else -1e18
            tp = pe + tp_r * risk_pts if tp_r > 0.0 else 1e18
            sale = px
            x = fin
            toca = 0.0
            max_h = pe
            be_armed = False

            for m in range(e, fin):
                if not np.isfinite(L[i, m]):
                    continue
                if (hay_stop or be_armed) and L[i, m] <= cur_sp:
                    if m > e and np.isfinite(O[i, m]) and O[i, m] < cur_sp:
                        sale = O[i, m]
                    else:
                        sale = cur_sp
                    x = m
                    toca = 1.0
                    break
                if tp_r > 0.0 and np.isfinite(H[i, m]) and H[i, m] > tp:
                    sale = tp
                    x = m
                    break
                if be_trig_atr > 0.0 and np.isfinite(H[i, m]) and H[i, m] > max_h:
                    max_h = H[i, m]
                    if (max_h - pe) >= be_trig_atr * ui and pe > cur_sp:
                        cur_sp = pe
                        be_armed = True

            ex_pt = ex_sun[e] if dow[i] == 0 else ex_norm[e]
            # Normalize by `ui` (1 ATR unit) for exact apples-to-apples comparability across stops!
            b_atr = (sale - pe) / ui
            cb_atr = fric_base_pt / ui
            ch_atr = (fric_base_pt + ex_pt) / ui
            sum_b += b_atr
            sum_cb += cb_atr
            sum_ch += ch_atr
            sum_st += toca
            cum_net_atr += b_atr - ch_atr
            k += 1
            if daily_loss_cap_r > 0.0 and cum_net_atr <= -daily_loss_cap_r:
                break
            j = max(x + enfriamiento, j + 1)

        if k > 0:
            bruto[i] = sum_b
            c_base[i] = sum_cb
            c_hor[i] = sum_ch
            shots[i] = k
            st_sum[i] = sum_st / k

    return bruto, c_base, c_hor, shots, st_sum


@njit(cache=False)
def sim_hybrid_nb(
    D_re: np.ndarray,
    O: np.ndarray,
    H: np.ndarray,
    L: np.ndarray,
    u: np.ndarray,
    dow: np.ndarray,
    valid: np.ndarray,
    i0: int,
    re_from: int,
    hasta: int,
    i1: int,
    tol: int,
    stop1_atr: float,
    stop2_atr: float,
    enfriamiento: int,
    fric_base_pt: float,
    ex_norm: np.ndarray,
    ex_sun: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Hybrid prop rescue: Shot 1 enters immediately at i0 with stop1_atr.
    ONLY if Shot 1 is stopped out, Shot 2 enters on causal trigger `D_re` (from max(x+enfriamiento, re_from)) with stop2_atr.
    Max 2 shots -> hard daily drawdown cap = stop1_atr + stop2_atr!
    Returns ATR-normalized (bruto, c_base, c_hor, shots, stop_frac).
    """
    n, cols = O.shape
    bruto = np.full(n, np.nan)
    c_base = np.full(n, np.nan)
    c_hor = np.full(n, np.nan)
    shots = np.zeros(n, dtype=np.int64)
    st_sum = np.zeros(n, dtype=np.float64)

    for i in range(n):
        if not valid[i]:
            continue
        ui = u[i]
        if not np.isfinite(ui) or ui <= 0.0:
            continue
        # Shot 1 entry
        e1 = -1
        for q in range(i0, min(i0 + tol, i1) + 1):
            if np.isfinite(O[i, q]):
                e1 = q
                break
        if e1 < 0:
            continue
        fin = -1
        for q in range(i1, min(i1 + tol, cols - 1) + 1):
            if np.isfinite(O[i, q]):
                fin = q
                break
        if fin < 0 or fin <= e1:
            continue
        px = O[i, fin]
        pe1 = O[i, e1]
        sp1 = pe1 - stop1_atr * ui
        sale1 = px
        x1 = fin
        toca1 = 0.0
        for m in range(e1, fin):
            if not np.isfinite(L[i, m]):
                continue
            if L[i, m] <= sp1:
                sale1 = min(sp1, O[i, m]) if (m > e1 and np.isfinite(O[i, m])) else sp1
                x1 = m
                toca1 = 1.0
                break
        ex1 = ex_sun[e1] if dow[i] == 0 else ex_norm[e1]
        sum_b = (sale1 - pe1) / ui
        sum_cb = fric_base_pt / ui
        sum_ch = (fric_base_pt + ex1) / ui
        k = 1
        sum_st = toca1

        # Shot 2 only if stopped out
        if toca1 > 0.5:
            j = max(x1 + enfriamiento, re_from)
            lim_j = min(hasta, fin)
            while j < lim_j:
                if not D_re[i, j]:
                    j += 1
                    continue
                e2 = j + 1
                while e2 < fin and not np.isfinite(O[i, e2]):
                    e2 += 1
                if e2 >= fin or e2 > j + 15:
                    j += 1
                    continue
                pe2 = O[i, e2]
                sp2 = pe2 - stop2_atr * ui
                sale2 = px
                toca2 = 0.0
                for m in range(e2, fin):
                    if not np.isfinite(L[i, m]):
                        continue
                    if L[i, m] <= sp2:
                        sale2 = min(sp2, O[i, m]) if (m > e2 and np.isfinite(O[i, m])) else sp2
                        toca2 = 1.0
                        break
                ex2 = ex_sun[e2] if dow[i] == 0 else ex_norm[e2]
                sum_b += (sale2 - pe2) / ui
                sum_cb += fric_base_pt / ui
                sum_ch += (fric_base_pt + ex2) / ui
                k = 2
                sum_st += toca2
                break

        bruto[i] = sum_b
        c_base[i] = sum_cb
        c_hor[i] = sum_ch
        shots[i] = k
        st_sum[i] = sum_st / k

    return bruto, c_base, c_hor, shots, st_sum


# =============================================================================
# 4. PORTFOLIO METRICS, BOOTSTRAP, PLACEBO, BH FDR, PROP SURVIVAL
# =============================================================================
def bh_fdr(ps: np.ndarray) -> np.ndarray:
    k = len(ps)
    if k == 0:
        return np.array([], dtype=np.float64)
    p = np.clip(np.asarray(ps, dtype=np.float64), 0.0, 1.0)
    ord_i = np.argsort(p, kind="mergesort")
    p_ord = p[ord_i]
    ranks = np.arange(1, k + 1, dtype=np.float64)
    q_ord = np.minimum.accumulate(np.clip((k * p_ord) / ranks, 0.0, 1.0)[::-1])[::-1]
    qv = np.empty_like(q_ord)
    qv[ord_i] = q_ord
    return qv


def bootstrap_p(m: np.ndarray, reps: int = 4000, seed: int = 20261221) -> float:
    if len(m) < 6:
        return 1.0
    sd = float(np.std(m, ddof=1))
    if sd <= 1e-12:
        return 1.0
    rng = np.random.default_rng(seed)
    mu = float(m.mean())
    b = rng.choice(m - mu, size=(reps, len(m))).mean(axis=1)
    return float((b >= mu).mean())


def sharpe_m(m: np.ndarray) -> float:
    if len(m) < 6:
        return 0.0
    sd = float(np.std(m, ddof=1))
    return 0.0 if sd <= 1e-12 else float(m.mean() / sd * math.sqrt(12.0))


def sharpe_no3(m: np.ndarray) -> float:
    if len(m) < 10:
        return 0.0
    ms = np.sort(m)[:-3]
    return sharpe_m(ms)


def mdd_series(x: np.ndarray) -> float:
    if not len(x):
        return 0.0
    eq = np.cumsum(x)
    pk = np.maximum.accumulate(np.r_[0.0, eq])[1:]
    return float(np.max(pk - eq))


def eval_portfolio(
    master_dates: np.ndarray,
    master_months: np.ndarray,
    unique_months: np.ndarray,
    month_idx: np.ndarray,
    syms: list[str],
    weights: list[float],
    B_mat: np.ndarray,
    CB_mat: np.ndarray,
    CH_mat: np.ndarray,
    E_mat: np.ndarray,
    V_mat: np.ndarray,
    SH_mat: np.ndarray,
    ST_mat: np.ndarray,
    unit_scale: float = 1.0,
    seed: int = 20261221,
) -> dict[str, Any]:
    """Evaluate a portfolio across `syms` with `weights` (summing to 1.0 for 1 ATR/day budget).

    NOTE: `B_mat, CB_mat, CH_mat` are in R units (for fixed stop strategies, multiply by `unit_scale = stop_atr`
    or keep `unit_scale = 1.0` depending on whether the sim already returned ATR-normalized values).
    For strict apples-to-apples comparison with `IBS10` (`FIJA_SIN_STOP` 1 ATR/day = 1 R/day),
    ALL portfolio metrics (`R_mes`, `worst_day`, `worst_month`, `mdd`) are expressed in **1.0 ATR daily risk budget**!
    Per-op metrics (`neto_base`, `neto_hor`) are ALSO reported in ATR units (so `neto_hor` on `stop=1.0` equals exact R/op!).
    """
    w = np.asarray(weights, dtype=np.float64)
    w = w / w.sum()
    n_m = len(unique_months)
    act = E_mat & V_mat
    n_ops = int(act.sum())
    act_days_mask = act.any(axis=1)
    n_days = int(act_days_mask.sum())
    if n_ops < 25 or n_days < 18:
        return dict(ops=n_ops, dias=n_days, valid=False)

    # Convert to ATR-normalized returns so stop=0.75, 1.0, 1.5, none share identical 1 ATR/day budget!
    Rb = (B_mat - CB_mat) * unit_scale
    Rh = (B_mat - CH_mat) * unit_scale
    Br = B_mat * unit_scale
    Cb = CB_mat * unit_scale
    Ch = CH_mat * unit_scale

    # Daily portfolio PnL (each active market gets its fixed weight w[c], matching `fichas.medir_canasta` `/ n`)
    day_base = np.where(act, Rb, 0.0) @ w
    day_hor = np.where(act, Rh, 0.0) @ w

    # Monthly sums across ALL DESC calendar months (zero in quiet months, matching `medir_canasta`)
    m_base = np.bincount(month_idx, weights=day_base, minlength=n_m)
    m_hor = np.bincount(month_idx, weights=day_hor, minlength=n_m)

    sh_base = sharpe_m(m_base)
    sh_hor = sharpe_m(m_hor)
    sh_no3 = sharpe_no3(m_hor)
    p_base = bootstrap_p(m_base, reps=3000, seed=seed)
    p_hor = bootstrap_p(m_hor, reps=3000, seed=seed + 1)

    # Sub-periods (strictly within DESC)
    m22 = unique_months >= 202201
    m_hor_22 = m_hor[m22]
    sh_22 = sharpe_m(m_hor_22)
    r_mes_22 = float(m_hor_22.mean()) if len(m_hor_22) else 0.0

    d22 = (master_dates >= 20220101) & act_days_mask
    act_22 = act & (master_dates[:, None] >= 20220101)
    neto_22_op = float(Rh[act_22].mean()) if act_22.any() else 0.0
    ops_22 = int(act_22.sum())

    act_0613 = act & (master_dates[:, None] <= 20131231)
    act_1421 = act & (master_dates[:, None] >= 20140101) & (master_dates[:, None] <= 20211231)
    neto_0613 = float(Rh[act_0613].mean()) if act_0613.any() else 0.0
    neto_1421 = float(Rh[act_1421].mean()) if act_1421.any() else 0.0

    # Calendar circular-shift placebo (400 reps, preserving market & date clustering)
    obs_op = float(Rh[act].mean())
    Rh_fill = np.where(V_mat, Rh, 0.0)
    rng = np.random.default_rng(seed + 7)
    n_t = len(master_dates)
    shifts = rng.integers(15, n_t - 15, size=400)
    ge = 0
    for shf in shifts:
        wk = np.roll(E_mat, int(shf), axis=0) & V_mat
        cnt = int(wk.sum())
        if cnt > 0:
            val_p = float(Rh_fill[wk].sum() / cnt)
            if val_p >= obs_op:
                ge += 1
    p_placebo = float((1 + ge) / 401.0)

    # Per-market breakdown
    por_mkt = {}
    mkt_pos = 0
    for c_i, s_name in enumerate(syms):
        mc = act[:, c_i]
        mv = float(Rh[mc, c_i].mean()) if mc.any() else 0.0
        por_mkt[s_name] = round(mv, 4)
        if mv > 0:
            mkt_pos += 1

    # Yearly positives
    years = unique_months // 100
    u_yr = np.unique(years)
    yr_pos = sum(1 for y in u_yr if m_hor[years == y].sum() > 0)

    return dict(
        valid=True,
        ops=n_ops,
        ops_22=ops_22,
        dias=n_days,
        dias_mes=round(n_days / n_m, 2),
        disparos_ses=round(float(SH_mat[act].mean()), 2),
        stops=round(float(ST_mat[act].mean()), 3),
        bruto_op=round(float(Br[act].mean()), 4),
        costo_base_op=round(float(Cb[act].mean()), 4),
        costo_hor_op=round(float(Ch[act].mean()), 4),
        neto_base_op=round(float(Rb[act].mean()), 4),
        neto_hor_op=round(obs_op, 4),
        R_mes_base=round(float(m_base.mean()), 4),
        R_mes_hor=round(float(m_hor.mean()), 4),
        sharpe_base=round(sh_base, 3),
        sharpe_hor=round(sh_hor, 3),
        sharpe_no3_hor=round(sh_no3, 3),
        p_boot_base=round(p_base, 4),
        p_boot_hor=round(p_hor, 4),
        p_placebo_hor=round(p_placebo, 4),
        neto_0613_hor=round(neto_0613, 4),
        neto_1421_hor=round(neto_1421, 4),
        neto_2022_hor=round(neto_22_op, 4),
        R_mes_2022_hor=round(r_mes_22, 4),
        sharpe_2022_hor=round(sh_22, 3),
        worst_day_R=round(float(day_hor.min()), 3),
        worst_month_R=round(float(m_hor.min()), 3),
        mdd_R=round(mdd_series(day_hor), 3),
        mercados_pos=f"{mkt_pos}/{len(syms)}",
        anios_pos=f"{yr_pos}/{len(u_yr)}",
        por_mercado=por_mkt,
    )


# =============================================================================
# 5. MAIN SWEEP DRIVER
# =============================================================================
def main() -> None:
    t0 = time.time()
    data_dir = find_data_dir()
    print(f"[{FAMILIA}] Data dir: {data_dir}")

    # Load CBOE & Calendar strictly < 2026-10-01
    cboe = pd.read_parquet(data_dir / "cboe_volatility_daily.parquet")
    cboe.index = pd.to_datetime(cboe.index).tz_localize(None)
    cboe = cboe[cboe.index < pd.Timestamp("2026-10-01")].sort_index()

    cal = pd.read_parquet(data_dir / "us_market_events_calendar_2006_2026.parquet")
    cal.index = pd.to_datetime(cal.index).tz_localize(None)
    cal = cal[cal.index < pd.Timestamp("2026-10-01")].sort_index()
    cal_dates_int = np.array([int(d.strftime("%Y%m%d")) for d in cal.index], dtype=np.int64)
    fomc_dates = set(cal_dates_int[cal["is_fomc_statement_day"].fillna(False).to_numpy(bool)].tolist())
    opex_dates = set(cal_dates_int[cal["is_monthly_opex"].fillna(False).to_numpy(bool)].tolist())
    early_dates = set(cal_dates_int[cal["is_early_close"].fillna(False).to_numpy(bool)].tolist())

    # Load all 5 equity futures in strict A5 DESC
    mkts: dict[str, dict[str, Any]] = {}
    for sym in SYMBOLS:
        mkts[sym] = load_market_desc(sym, data_dir)
        print(f"  Loaded {sym}: {len(mkts[sym]['ses'])} DESC sessions ({mkts[sym]['ses'][0]}..{mkts[sym]['ses'][-1]})")

    # Helper to align CBOE previous-day value strictly causally (last close < session date, <= 4 cal days)
    def align_cboe_prev(ses_arr: np.ndarray, series: pd.Series, max_days: int = 4) -> np.ndarray:
        s = series.dropna()
        t_ses = pd.to_datetime(ses_arr.astype(str), format="%Y%m%d").to_numpy()
        s_idx = s.index.to_numpy()
        k = np.searchsorted(s_idx, t_ses, side="left") - 1
        vals = np.where(k >= 0, s.to_numpy(float)[np.maximum(k, 0)], np.nan)
        diff_d = (t_ses - s_idx[np.maximum(k, 0)]) / np.timedelta64(1, "D")
        return np.where(diff_d <= max_days, vals, np.nan)

    # Precompute causal CBOE series & IV 1-day move for each market
    cboe_vix = cboe["vix_close"]
    cboe_vix_ratio = cboe["vix9d_close"] / cboe["vix_close"]
    cboe_vix_1d = cboe["vix_close"] / cboe["vix_close"].shift(1)
    cboe_vix_ivp = cboe["vix_ivp_252_prev_close"]

    for sym in SYMBOLS:
        M = mkts[sym]
        ses = M["ses"]
        M["vix_prev"] = align_cboe_prev(ses, cboe_vix)
        M["vix9d_ratio"] = align_cboe_prev(ses, cboe_vix_ratio)
        M["vix_1d"] = align_cboe_prev(ses, cboe_vix_1d)
        M["vix_ivp"] = align_cboe_prev(ses, cboe_vix_ivp)
        iv_own = align_cboe_prev(ses, cboe[IV_COL[sym]])
        M["iv_unit"] = M["prev_c"] * iv_own / 100.0 / math.sqrt(252.0)
        M["is_fomc"] = np.isin(ses, list(fomc_dates))
        M["is_opex"] = np.isin(ses, list(opex_dates))
        M["is_early"] = np.isin(ses, list(early_dates))
        # Filled close & VWAP for causal triggers
        M["C_fill"] = _llenar(M["C"])
        M["VWAP"] = _vwap_nb(M["H"], M["L"], M["C"], M["V"])

    # Master DESC calendar across all markets
    master_dates = np.unique(np.concatenate([mkts[s]["ses"] for s in SYMBOLS]))
    master_months = master_dates // 100
    unique_months, month_idx = np.unique(master_months, return_inverse=True)
    n_master = len(master_dates)
    print(f"Master DESC grid: {n_master} sessions, {len(unique_months)} months ({unique_months[0]}..{unique_months[-1]})")

    # Precompute cross-index IBS matrix on master_dates [n_master, 5]
    sym_to_idx = {s: idx for idx, s in enumerate(SYMBOLS)}
    ibs_prev_master = np.full((n_master, len(SYMBOLS)), np.nan, dtype=np.float64)
    pos_map: dict[str, np.ndarray] = {}
    for s in SYMBOLS:
        pm = np.searchsorted(master_dates, mkts[s]["ses"])
        pos_map[s] = pm
        ibs_prev_master[pm, sym_to_idx[s]] = mkts[s]["ibs_prev"]

    # Map breadth arrays back to each market's session array
    mean_ibs_4_master = np.nanmean(ibs_prev_master[:, :4], axis=1)
    valid_4_master = np.sum(np.isfinite(ibs_prev_master[:, :4]), axis=1) >= 3
    for s in SYMBOLS:
        pm = pos_map[s]
        mkts[s]["mean_ibs_4"] = np.where(valid_4_master[pm], mean_ibs_4_master[pm], np.nan)
        for th in (0.10, 0.15, 0.20, 0.25):
            cnt4 = np.sum(ibs_prev_master[:, :4] < th, axis=1)
            cnt5 = np.sum(ibs_prev_master[:, :5] < th, axis=1)
            mkts[s][f"br4_{int(th*100)}"] = cnt4[pm]
            mkts[s][f"br5_{int(th*100)}"] = cnt5[pm]

    # Cache for fixed simulations: key = (sym, win_name, stop_atr, tp_r, tp_mode, be_trig, trail_act, trail_dist, unit_mode, sun_shift)
    fixed_cache: dict[tuple, tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = {}

    def get_fixed_sim(
        sym: str,
        start_hhmm: str,
        end_hhmm: str,
        stop_atr: float,
        tp_r: float = 0.0,
        tp_mode: str = "none",
        be_trig: float = 0.0,
        trail_act: float = 0.0,
        trail_dist: float = 0.0,
        unit_mode: str = "atr20",
        sun_start_hhmm: str = "",
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        key = (sym, start_hhmm, end_hhmm, stop_atr, tp_r, tp_mode, be_trig, trail_act, trail_dist, unit_mode, sun_start_hhmm)
        if key in fixed_cache:
            return fixed_cache[key]
        M = mkts[sym]
        u = M["iv_unit"] if unit_mode == "iv" else M["atr20"]
        i0_base = minuto_col(start_hhmm)
        i0_arr = np.full(len(M["ses"]), i0_base, dtype=np.int64)
        if sun_start_hhmm:
            i0_arr = np.where(M["dow"] == 0, minuto_col(sun_start_hhmm), i0_base)
        i1 = minuto_col(end_hhmm)
        if tp_mode == "prev_h":
            tp_lvl = M["prev_h"]
        elif tp_mode == "prev_mid":
            tp_lvl = M["prev_mid"]
        else:
            tp_lvl = np.full(len(M["ses"]), np.nan, dtype=np.float64)
        res = sim_fixed_nb(
            M["O"], M["H"], M["L"], u, M["dow"], M["limpia"], i0_arr, i1, 15,
            stop_atr, tp_r, tp_lvl, be_trig, trail_act, trail_dist,
            FRIC_BASE_PT[sym], M["ex_norm"], M["ex_sun"],
        )
        fixed_cache[key] = res
        return res

    # Cache for trigger D matrices: key = (sym, trig_name, params_tuple)
    trig_d_cache: dict[tuple, np.ndarray] = {}

    def get_trig_D(sym: str, trig_name: str, params: tuple) -> np.ndarray:
        key = (sym, trig_name, params)
        if key in trig_d_cache:
            return trig_d_cache[key]
        M = mkts[sym]
        if trig_name == "inmediata":
            i0 = params[0]
            D = np.zeros(M["C"].shape, dtype=np.bool_)
            D[:, i0:] = True
        elif trig_name == "giro":
            atr_p, velas, mem = params
            D = trig_giro(M["H"], M["L"], M["C_fill"], M["atr20"], atr_p, velas, mem)
        elif trig_name == "barrida":
            mem, esp, amin = params
            D = trig_barrida(M["L"], M["C_fill"], M["atr20"], mem, esp, amin)
        elif trig_name == "falla_de_rango":
            i0, rng_m, esp = params
            D = trig_falla_rango(M["H"], M["L"], M["C_fill"], i0, rng_m, esp)
        elif trig_name == "vwap_reclamo":
            min_ab, atr_p = params
            D = trig_vwap_reclamo(M["C"], M["C_fill"], M["L"], M["VWAP"], M["atr20"], min_ab, atr_p)
        else:
            raise ValueError(f"Unknown trigger {trig_name}")
        trig_d_cache[key] = D
        return D

    # Cache for trigger simulations
    trig_sim_cache: dict[tuple, tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = {}

    def get_trig_sim(
        sym: str,
        trig_name: str,
        params: tuple,
        start_hhmm: str,
        end_hhmm: str,
        hasta_hhmm: str,
        stop_atr: float,
        tope: int,
        enfriamiento: int = 0,
        tp_r: float = 0.0,
        daily_cap: float = 0.0,
        be_trig: float = 0.0,
    ):
        key = (sym, trig_name, params, start_hhmm, end_hhmm, hasta_hhmm, stop_atr, tope, enfriamiento, tp_r, daily_cap, be_trig)
        if key in trig_sim_cache:
            return trig_sim_cache[key]
        M = mkts[sym]
        D = get_trig_D(sym, trig_name, params)
        res = sim_trigger_nb(
            D, M["O"], M["H"], M["L"], M["atr20"], M["dow"], M["limpia"],
            minuto_col(start_hhmm), minuto_col(hasta_hhmm), minuto_col(end_hhmm), 15,
            stop_atr, tp_r, tope, enfriamiento, daily_cap, be_trig,
            FRIC_BASE_PT[sym], M["ex_norm"], M["ex_sun"],
        )
        trig_sim_cache[key] = res
        return res

    # Helper to evaluate a strategy specification and append to results list
    results: list[dict[str, Any]] = []

    def run_eval_fixed(
        vid: str,
        family: str,
        plateau_grp: str,
        syms: list[str],
        weights: list[float],
        cond_fn,
        start_hhmm: str,
        end_hhmm: str,
        stop_atr: float,
        tp_r: float = 0.0,
        tp_mode: str = "none",
        be_trig: float = 0.0,
        trail_act: float = 0.0,
        trail_dist: float = 0.0,
        unit_mode: str = "atr20",
        sun_start_hhmm: str = "",
        meta: dict[str, Any] | None = None,
    ) -> None:
        k_s = len(syms)
        B_m = np.full((n_master, k_s), np.nan)
        CB_m = np.full((n_master, k_s), np.nan)
        CH_m = np.full((n_master, k_s), np.nan)
        E_m = np.zeros((n_master, k_s), dtype=np.bool_)
        V_m = np.zeros((n_master, k_s), dtype=np.bool_)
        SH_m = np.ones((n_master, k_s), dtype=np.float64)
        ST_m = np.zeros((n_master, k_s), dtype=np.float64)

        for ci, s in enumerate(syms):
            M = mkts[s]
            pm = pos_map[s]
            br, cb, ch, htr, st = get_fixed_sim(
                s, start_hhmm, end_hhmm, stop_atr, tp_r, tp_mode, be_trig, trail_act, trail_dist, unit_mode, sun_start_hhmm
            )
            act_s, val_s = cond_fn(M)
            ok = htr & val_s
            B_m[pm, ci] = br
            CB_m[pm, ci] = cb
            CH_m[pm, ci] = ch
            E_m[pm, ci] = act_s & ok
            V_m[pm, ci] = ok
            ST_m[pm, ci] = st

        # Convert from per-stop R back to 1-ATR daily risk unit so ALL stop sizes are apples-to-apples!
        scale = stop_atr if stop_atr > 0.0 else 1.0
        res = eval_portfolio(
            master_dates, master_months, unique_months, month_idx,
            syms, weights, B_m, CB_m, CH_m, E_m, V_m, SH_m, ST_m, unit_scale=scale,
        )
        res.update(id=vid, family=family, plateau_grp=plateau_grp, meta=meta or {})
        results.append(res)

    def run_eval_trig(
        vid: str,
        family: str,
        plateau_grp: str,
        syms: list[str],
        weights: list[float],
        cond_fn,
        trig_name: str,
        params: tuple,
        start_hhmm: str,
        end_hhmm: str,
        hasta_hhmm: str,
        stop_atr: float,
        tope: int,
        enfriamiento: int = 0,
        tp_r: float = 0.0,
        daily_cap: float = 0.0,
        be_trig: float = 0.0,
        meta: dict[str, Any] | None = None,
    ) -> None:
        k_s = len(syms)
        B_m = np.full((n_master, k_s), np.nan)
        CB_m = np.full((n_master, k_s), np.nan)
        CH_m = np.full((n_master, k_s), np.nan)
        E_m = np.zeros((n_master, k_s), dtype=np.bool_)
        V_m = np.zeros((n_master, k_s), dtype=np.bool_)
        SH_m = np.zeros((n_master, k_s), dtype=np.float64)
        ST_m = np.zeros((n_master, k_s), dtype=np.float64)

        for ci, s in enumerate(syms):
            M = mkts[s]
            pm = pos_map[s]
            br, cb, ch, nsh, st = get_trig_sim(
                s, trig_name, params, start_hhmm, end_hhmm, hasta_hhmm, stop_atr, tope, enfriamiento, tp_r, daily_cap, be_trig
            )
            act_s, val_s = cond_fn(M)
            ok = (nsh > 0) & val_s
            B_m[pm, ci] = br
            CB_m[pm, ci] = cb
            CH_m[pm, ci] = ch
            E_m[pm, ci] = act_s & ok
            V_m[pm, ci] = ok
            SH_m[pm, ci] = nsh
            ST_m[pm, ci] = st

        # sim_trigger_nb already returns ATR-normalized values -> unit_scale = 1.0
        res = eval_portfolio(
            master_dates, master_months, unique_months, month_idx,
            syms, weights, B_m, CB_m, CH_m, E_m, V_m, SH_m, ST_m, unit_scale=1.0,
        )
        res.update(id=vid, family=family, plateau_grp=plateau_grp, meta=meta or {})
        results.append(res)

    def run_eval_hybrid(
        vid: str,
        family: str,
        plateau_grp: str,
        syms: list[str],
        weights: list[float],
        cond_fn,
        trig_name: str,
        params: tuple,
        start_hhmm: str,
        re_from_hhmm: str,
        hasta_hhmm: str,
        end_hhmm: str,
        stop1_atr: float,
        stop2_atr: float,
        enfriamiento: int = 0,
        meta: dict[str, Any] | None = None,
    ) -> None:
        k_s = len(syms)
        B_m = np.full((n_master, k_s), np.nan)
        CB_m = np.full((n_master, k_s), np.nan)
        CH_m = np.full((n_master, k_s), np.nan)
        E_m = np.zeros((n_master, k_s), dtype=np.bool_)
        V_m = np.zeros((n_master, k_s), dtype=np.bool_)
        SH_m = np.zeros((n_master, k_s), dtype=np.float64)
        ST_m = np.zeros((n_master, k_s), dtype=np.float64)

        for ci, s in enumerate(syms):
            M = mkts[s]
            pm = pos_map[s]
            D_re = get_trig_D(s, trig_name, params)
            br, cb, ch, nsh, st = sim_hybrid_nb(
                D_re, M["O"], M["H"], M["L"], M["atr20"], M["dow"], M["limpia"],
                minuto_col(start_hhmm), minuto_col(re_from_hhmm), minuto_col(hasta_hhmm), minuto_col(end_hhmm), 15,
                stop1_atr, stop2_atr, enfriamiento, FRIC_BASE_PT[s], M["ex_norm"], M["ex_sun"],
            )
            act_s, val_s = cond_fn(M)
            ok = (nsh > 0) & val_s
            B_m[pm, ci] = br
            CB_m[pm, ci] = cb
            CH_m[pm, ci] = ch
            E_m[pm, ci] = act_s & ok
            V_m[pm, ci] = ok
            SH_m[pm, ci] = nsh
            ST_m[pm, ci] = st

        res = eval_portfolio(
            master_dates, master_months, unique_months, month_idx,
            syms, weights, B_m, CB_m, CH_m, E_m, V_m, SH_m, ST_m, unit_scale=1.0,
        )
        res.update(id=vid, family=family, plateau_grp=plateau_grp, meta=meta or {})
        results.append(res)

    # Common condition builders
    def c_ibs(th: float):
        return lambda M: (M["ibs_prev"] < th, np.isfinite(M["ibs_prev"]))

    EW4 = [0.25, 0.25, 0.25, 0.25]
    EW5 = [0.20, 0.20, 0.20, 0.20, 0.20]
    ES_HEAVY = [0.50, 0.20, 0.15, 0.15]
    INV_SP_1830 = [0.48, 0.12, 0.18, 0.22]  # inverse to 18:30 spread/ATR cost

    # =========================================================================
    # H1: BASELINE & WINDOW / THRESHOLD / STOP ANATOMY (~84 variants)
    # =========================================================================
    print("Running H1: Baseline & Window/Threshold/Stop Anatomy...")
    h1_wins = [
        ("1805_1635", "18:05", "16:35"),
        ("1830_1635", "18:30", "16:35"),
        ("1900_1635", "19:00", "16:35"),
        ("0300_1635", "03:00", "16:35"),
        ("0830_1635", "08:30", "16:35"),
        ("0930_1635", "09:30", "16:35"),
        ("0930_1555", "09:30", "15:55"),
        ("1830_0925", "18:30", "09:25"),
        ("1830_1555", "18:30", "15:55"),
    ]
    for wname, ws, we in h1_wins:
        for th in (0.10, 0.15, 0.20):
            for st in (0.0, 1.0, 1.5):
                run_eval_fixed(
                    f"H1_{wname}_IBS{int(th*100)}_S{int(st*10):02d}",
                    "H1_WINDOW_BASE", f"H1_{wname}_S{int(st*10):02d}",
                    list(INDICES_4), EW4, c_ibs(th), ws, we, st,
                    meta=dict(win=wname, th=th, stop=st),
                )
    # Extra threshold/stop plateau on 18:30-16:35
    for th in (0.08, 0.12, 0.25):
        for st in (0.0, 0.75, 1.0, 1.25, 1.5, 2.0):
            run_eval_fixed(
                f"H1_1830_1635_IBS{int(th*100):02d}_S{int(st*100):03d}",
                "H1_WINDOW_BASE", f"H1_1830_TH_PLATEAU_S{int(st*100):03d}",
                list(INDICES_4), EW4, c_ibs(th), "18:30", "16:35", st,
                meta=dict(win="1830_1635", th=th, stop=st),
            )
    for st in (0.75, 1.25, 2.0):
        for th in (0.10, 0.15, 0.20):
            run_eval_fixed(
                f"H1_1830_1635_IBS{int(th*100):02d}_S{int(st*100):03d}",
                "H1_WINDOW_BASE", f"H1_1830_TH_PLATEAU_S{int(st*100):03d}",
                list(INDICES_4), EW4, c_ibs(th), "18:30", "16:35", st,
                meta=dict(win="1830_1635", th=th, stop=st),
            )

    # =========================================================================
    # H2: CROSS-INDEX BREADTH SYNCHRONIZATION (~78 variants)
    # =========================================================================
    print("Running H2: Cross-Index Breadth Synchronization...")
    for th in (0.10, 0.15, 0.20, 0.25):
        th_k = int(th * 100)
        for k_br in (2, 3, 4):
            cond_br = lambda M, k=k_br, tk=th_k: (M[f"br4_{tk}"] >= k, np.isfinite(M["mean_ibs_4"]))
            for wname, ws, we in (("1830_1635", "18:30", "16:35"), ("0930_1635", "09:30", "16:35")):
                for st in (0.0, 1.0, 1.5):
                    run_eval_fixed(
                        f"H2_BR4_{k_br}of4_TH{th_k}_{wname}_S{int(st*10):02d}",
                        "H2_BREADTH", f"H2_BR4_{wname}_S{int(st*10):02d}",
                        list(INDICES_4), EW4, cond_br, ws, we, st,
                        meta=dict(k_br=k_br, th=th, win=wname, stop=st),
                    )
    # Mean IBS across 4 indices
    for th in (0.10, 0.15, 0.20, 0.25):
        cond_m = lambda M, t=th: (M["mean_ibs_4"] < t, np.isfinite(M["mean_ibs_4"]))
        for st in (0.0, 1.0, 1.5):
            run_eval_fixed(
                f"H2_MEAN4_LT{int(th*100)}_1830_S{int(st*10):02d}",
                "H2_BREADTH", f"H2_MEAN4_S{int(st*10):02d}",
                list(INDICES_4), EW4, cond_m, "18:30", "16:35", st,
                meta=dict(mean_th=th, stop=st),
            )
    # 5-index breadth (+EMD)
    for th in (0.15, 0.20, 0.25):
        th_k = int(th * 100)
        for k_br in (3, 4, 5):
            cond_br5 = lambda M, k=k_br, tk=th_k: (M[f"br5_{tk}"] >= k, np.isfinite(M["mean_ibs_4"]))
            for st in (1.0, 1.5):
                run_eval_fixed(
                    f"H2_BR5_{k_br}of5_TH{th_k}_1830_S{int(st*10):02d}",
                    "H2_BREADTH", f"H2_BR5_S{int(st*10):02d}",
                    list(SYMBOLS), EW5, cond_br5, "18:30", "16:35", st,
                    meta=dict(k_br=k_br, th=th, stop=st, basket="5EW"),
                )
    # Cross-trigger breadth executed ONLY on ES (cheapest overnight spread!) and ES-heavy
    for th in (0.15, 0.20, 0.25):
        th_k = int(th * 100)
        for k_br in (3, 4):
            cond_br = lambda M, k=k_br, tk=th_k: (M[f"br4_{tk}"] >= k, np.isfinite(M["mean_ibs_4"]))
            for st in (0.0, 1.0, 1.5):
                run_eval_fixed(
                    f"H2_ES_ONLY_BR4_{k_br}of4_TH{th_k}_S{int(st*10):02d}",
                    "H2_BREADTH", f"H2_ES_ONLY_BR4_S{int(st*10):02d}",
                    ["ES"], [1.0], cond_br, "18:30", "16:35", st,
                    meta=dict(exec="ES_only", k_br=k_br, th=th, stop=st),
                )

    # =========================================================================
    # H3: MULTI-DAY SWING CONTINUATION (D2, D1+D2, IBS_2d) (~54 variants)
    # =========================================================================
    print("Running H3: Multi-Day Swing Continuation...")
    for th in (0.10, 0.15, 0.20):
        # D2 continuation only: D-2 had IBS < th AND D-1 did NOT close above D-2 High (or IBS_D1 < 0.50)
        c_d2_h = lambda M, t=th: (
            (M["ibs_prev2"] < t) & (M["prev_c"] < M["prev2_h"]) & (~(M["ibs_prev"] < t)),
            np.isfinite(M["ibs_prev2"]) & np.isfinite(M["prev_c"]) & np.isfinite(M["prev2_h"]),
        )
        c_d2_50 = lambda M, t=th: (
            (M["ibs_prev2"] < t) & (M["ibs_prev"] < 0.50) & (~(M["ibs_prev"] < t)),
            np.isfinite(M["ibs_prev2"]) & np.isfinite(M["ibs_prev"]),
        )
        # Combined D1 + D2 continuation (prop reconstruction of 2-day swing!)
        c_d12_h = lambda M, t=th: (
            (M["ibs_prev"] < t) | ((M["ibs_prev2"] < t) & (M["prev_c"] < M["prev2_h"])),
            np.isfinite(M["ibs_prev"]),
        )
        c_d12_50 = lambda M, t=th: (
            (M["ibs_prev"] < t) | ((M["ibs_prev2"] < t) & (M["ibs_prev"] < 0.50)),
            np.isfinite(M["ibs_prev"]),
        )
        for st in (0.0, 1.0, 1.5):
            run_eval_fixed(
                f"H3_D2ONLY_C1ltH0_IBS{int(th*100)}_S{int(st*10):02d}",
                "H3_MULTIDAY", f"H3_D2ONLY_S{int(st*10):02d}",
                list(INDICES_4), EW4, c_d2_h, "18:30", "16:35", st,
                meta=dict(mode="D2_C1ltH0", th=th, stop=st),
            )
            run_eval_fixed(
                f"H3_D2ONLY_IBS1lt50_IBS{int(th*100)}_S{int(st*10):02d}",
                "H3_MULTIDAY", f"H3_D2ONLY_S{int(st*10):02d}",
                list(INDICES_4), EW4, c_d2_50, "18:30", "16:35", st,
                meta=dict(mode="D2_IBS1lt50", th=th, stop=st),
            )
            run_eval_fixed(
                f"H3_D1D2_C1ltH0_IBS{int(th*100)}_1830_S{int(st*10):02d}",
                "H3_MULTIDAY", f"H3_D1D2_1830_S{int(st*10):02d}",
                list(INDICES_4), EW4, c_d12_h, "18:30", "16:35", st,
                meta=dict(mode="D1D2_C1ltH0", th=th, stop=st),
            )
            run_eval_fixed(
                f"H3_D1D2_IBS1lt50_IBS{int(th*100)}_1830_S{int(st*10):02d}",
                "H3_MULTIDAY", f"H3_D1D2_1830_S{int(st*10):02d}",
                list(INDICES_4), EW4, c_d12_50, "18:30", "16:35", st,
                meta=dict(mode="D1D2_IBS1lt50", th=th, stop=st),
            )
            run_eval_fixed(
                f"H3_D1D2_C1ltH0_IBS{int(th*100)}_0930_S{int(st*10):02d}",
                "H3_MULTIDAY", f"H3_D1D2_0930_S{int(st*10):02d}",
                list(INDICES_4), EW4, c_d12_h, "09:30", "16:35", st,
                meta=dict(mode="D1D2_RTH_C1ltH0", th=th, stop=st),
            )
    # 2-day average IBS & 2 consecutive weak days
    for th in (0.15, 0.20, 0.25):
        c_avg2 = lambda M, t=th: (
            0.5 * (M["ibs_prev"] + M["ibs_prev2"]) < t,
            np.isfinite(M["ibs_prev"]) & np.isfinite(M["ibs_prev2"]),
        )
        for st in (0.0, 1.0, 1.5):
            run_eval_fixed(
                f"H3_IBS2D_AVG_LT{int(th*100)}_S{int(st*10):02d}",
                "H3_MULTIDAY", f"H3_IBS2D_S{int(st*10):02d}",
                list(INDICES_4), EW4, c_avg2, "18:30", "16:35", st,
                meta=dict(mode="IBS2D_avg", th=th, stop=st),
            )

    # =========================================================================
    # H4: INSTRUMENT WEIGHTING & SPREAD ARBITRAGE (~42 variants)
    # =========================================================================
    print("Running H4: Instrument Weighting & Spread Arbitrage...")
    baskets = [
        ("5EW", list(SYMBOLS), EW5),
        ("ES_ONLY", ["ES"], [1.0]),
        ("NQ_ONLY", ["NQ"], [1.0]),
        ("YM_ONLY", ["YM"], [1.0]),
        ("RTY_ONLY", ["RTY"], [1.0]),
        ("EMD_ONLY", ["EMD"], [1.0]),
        ("ES_HEAVY", list(INDICES_4), ES_HEAVY),
        ("INV_SPREAD", list(INDICES_4), INV_SP_1830),
        ("ES_YM", ["ES", "YM"], [0.5, 0.5]),
        ("ES_NQ", ["ES", "NQ"], [0.6, 0.4]),
        ("ES_RTY", ["ES", "RTY"], [0.6, 0.4]),
        ("ES_EMD", ["ES", "EMD"], [0.6, 0.4]),
    ]
    for bname, bsyms, bw in baskets:
        for th in (0.10, 0.15):
            for st in (0.0, 1.5):
                run_eval_fixed(
                    f"H4_{bname}_IBS{int(th*100)}_1830_S{int(st*10):02d}",
                    "H4_WEIGHTING", f"H4_{bname}",
                    bsyms, bw, c_ibs(th), "18:30", "16:35", st,
                    meta=dict(basket=bname, th=th, stop=st),
                )

    # =========================================================================
    # H5: VOLATILITY / VIX TERM STRUCTURE & IV RISK UNIT (~54 variants)
    # =========================================================================
    print("Running H5: Volatility Regimes & IV Risk Unit...")
    vol_conds = [
        ("VIX9D_GE_095", lambda M, th: (M["ibs_prev"] < th) & (M["vix9d_ratio"] >= 0.95), lambda M: np.isfinite(M["ibs_prev"]) & np.isfinite(M["vix9d_ratio"])),
        ("VIX9D_GE_100", lambda M, th: (M["ibs_prev"] < th) & (M["vix9d_ratio"] >= 1.00), lambda M: np.isfinite(M["ibs_prev"]) & np.isfinite(M["vix9d_ratio"])),
        ("VIX9D_GE_105", lambda M, th: (M["ibs_prev"] < th) & (M["vix9d_ratio"] >= 1.05), lambda M: np.isfinite(M["ibs_prev"]) & np.isfinite(M["vix9d_ratio"])),
        ("VIX9D_LT_100_CTRL", lambda M, th: (M["ibs_prev"] < th) & (M["vix9d_ratio"] < 1.00), lambda M: np.isfinite(M["ibs_prev"]) & np.isfinite(M["vix9d_ratio"])),
        ("VIX1D_GE_103", lambda M, th: (M["ibs_prev"] < th) & (M["vix_1d"] >= 1.03), lambda M: np.isfinite(M["ibs_prev"]) & np.isfinite(M["vix_1d"])),
        ("VIX1D_GE_105", lambda M, th: (M["ibs_prev"] < th) & (M["vix_1d"] >= 1.05), lambda M: np.isfinite(M["ibs_prev"]) & np.isfinite(M["vix_1d"])),
        ("VIX1D_GE_108", lambda M, th: (M["ibs_prev"] < th) & (M["vix_1d"] >= 1.08), lambda M: np.isfinite(M["ibs_prev"]) & np.isfinite(M["vix_1d"])),
        ("VIX_GE_15", lambda M, th: (M["ibs_prev"] < th) & (M["vix_prev"] >= 15.0), lambda M: np.isfinite(M["ibs_prev"]) & np.isfinite(M["vix_prev"])),
        ("VIX_GE_18", lambda M, th: (M["ibs_prev"] < th) & (M["vix_prev"] >= 18.0), lambda M: np.isfinite(M["ibs_prev"]) & np.isfinite(M["vix_prev"])),
        ("VIX_LE_35", lambda M, th: (M["ibs_prev"] < th) & (M["vix_prev"] <= 35.0), lambda M: np.isfinite(M["ibs_prev"]) & np.isfinite(M["vix_prev"])),
        ("VIX_15_35", lambda M, th: (M["ibs_prev"] < th) & (M["vix_prev"] >= 15.0) & (M["vix_prev"] <= 35.0), lambda M: np.isfinite(M["ibs_prev"]) & np.isfinite(M["vix_prev"])),
        ("IVP_GE_50", lambda M, th: (M["ibs_prev"] < th) & (M["vix_ivp"] >= 0.50), lambda M: np.isfinite(M["ibs_prev"]) & np.isfinite(M["vix_ivp"])),
        ("IVP_GE_65", lambda M, th: (M["ibs_prev"] < th) & (M["vix_ivp"] >= 0.65), lambda M: np.isfinite(M["ibs_prev"]) & np.isfinite(M["vix_ivp"])),
        ("IVP_LE_90", lambda M, th: (M["ibs_prev"] < th) & (M["vix_ivp"] <= 0.90), lambda M: np.isfinite(M["ibs_prev"]) & np.isfinite(M["vix_ivp"])),
    ]
    for vname, afn, vfn in vol_conds:
        for th in (0.10, 0.15):
            for st in (1.0, 1.5):
                run_eval_fixed(
                    f"H5_{vname}_IBS{int(th*100)}_S{int(st*10):02d}",
                    "H5_VOL_REGIME", f"H5_{vname.split('_')[0]}_S{int(st*10):02d}",
                    list(INDICES_4), EW4, lambda M, a=afn, v=vfn, t=th: (a(M, t), v(M)),
                    "18:30", "16:35", st,
                    meta=dict(vol_filter=vname, th=th, stop=st),
                )
    # IV 1-day implied move as risk unit (adapts immediately to vol shocks!)
    for th in (0.10, 0.15, 0.20):
        for st in (0.75, 1.0, 1.25, 1.5, 2.0):
            run_eval_fixed(
                f"H5_UNIT_IV_IBS{int(th*100)}_S{int(st*100):03d}",
                "H5_VOL_REGIME", "H5_UNIT_IV",
                list(INDICES_4), EW4, c_ibs(th), "18:30", "16:35", st, unit_mode="iv",
                meta=dict(unit="iv", th=th, stop=st),
            )

    # =========================================================================
    # H6: CAUSAL INTRADAY TRIGGERS + RE-ENTRY CONTROLS + HYBRIDS (~150 variants)
    # =========================================================================
    print("Running H6: Causal Triggers, Blind Re-entry Controls & Hybrids...")
    # 6A: Blind re-entry control (`inmediata`)
    for wname, ws, we, ha in (("1830_1635", "18:30", "16:35", "15:00"), ("0930_1635", "09:30", "16:35", "15:00")):
        i0_c = minuto_col(ws)
        for th in (0.10, 0.15):
            for st in (0.75, 1.0, 1.25):
                for tope in (2, 3):
                    for enf in (0, 30):
                        if wname == "0930_1635" and (th == 0.15 or st == 1.25):
                            continue
                        run_eval_trig(
                            f"H6_REENT_{wname}_IBS{int(th*100)}_S{int(st*100):03d}_T{tope}_E{enf}",
                            "H6_TRIGGER_REENT", f"H6_REENT_{wname}_S{int(st*100):03d}",
                            list(INDICES_4), EW4, c_ibs(th), "inmediata", (i0_c,),
                            ws, we, ha, st, tope, enf,
                            meta=dict(trig="inmediata", win=wname, th=th, stop=st, tope=tope, enf=enf),
                        )
    # Blind re-entry with ES_HEAVY & daily loss cap
    for st, cap in ((0.75, 1.5), (1.0, 2.0), (1.0, 1.5)):
        run_eval_trig(
            f"H6_REENT_ESHEAVY_IBS10_S{int(st*100):03d}_CAP{int(cap*10)}",
            "H6_TRIGGER_REENT", "H6_REENT_ESHEAVY",
            list(INDICES_4), ES_HEAVY, c_ibs(0.10), "inmediata", (minuto_col("18:30"),),
            "18:30", "16:35", "15:00", st, 3, 0, daily_cap=cap,
            meta=dict(trig="inmediata", basket="ES_HEAVY", stop=st, cap=cap),
        )

    # 6B: `giro` plateau (test broad neighborhood across atr, velas, mem, stop, tope, th, win!)
    for atr_p in (0.20, 0.30, 0.40, 0.50):
        for velas in (5, 10):
            for mem in (60, 120):
                for st in (0.75, 1.0):
                    for tope in (2, 3):
                        if velas == 10 and mem == 120 and tope == 2:
                            continue  # keep focused plateau (~48)
                        run_eval_trig(
                            f"H6_GIRO_A{int(atr_p*100)}_V{velas}_M{mem}_S{int(st*100):03d}_T{tope}_IBS10",
                            "H6_TRIGGER_GIRO", f"H6_GIRO_1830_S{int(st*100):03d}_T{tope}",
                            list(INDICES_4), EW4, c_ibs(0.10), "giro", (atr_p, velas, mem),
                            "18:30", "16:35", "15:00", st, tope, 0,
                            meta=dict(trig="giro", atr=atr_p, velas=velas, mem=mem, stop=st, tope=tope, th=0.10),
                        )
    # `giro` across IBS thresholds (0.15, 0.20), RTH, ES-heavy, and breadth>=3
    for th in (0.15, 0.20):
        for atr_p in (0.25, 0.40, 0.50):
            for st in (0.75, 1.0):
                run_eval_trig(
                    f"H6_GIRO_A{int(atr_p*100)}_V5_M60_S{int(st*100):03d}_T3_IBS{int(th*100)}",
                    "H6_TRIGGER_GIRO", f"H6_GIRO_TH_S{int(st*100):03d}",
                    list(INDICES_4), EW4, c_ibs(th), "giro", (atr_p, 5, 60),
                    "18:30", "16:35", "15:00", st, 3, 0,
                    meta=dict(trig="giro", atr=atr_p, stop=st, tope=3, th=th),
                )
    for atr_p in (0.25, 0.40, 0.50):
        for st in (0.75, 1.0):
            # RTH giro
            run_eval_trig(
                f"H6_GIRO_RTH_A{int(atr_p*100)}_S{int(st*100):03d}_T3_IBS10",
                "H6_TRIGGER_GIRO", "H6_GIRO_RTH",
                list(INDICES_4), EW4, c_ibs(0.10), "giro", (atr_p, 5, 60),
                "09:30", "16:35", "15:00", st, 3, 0,
                meta=dict(trig="giro", win="0930_1635", atr=atr_p, stop=st),
            )
            # ES_HEAVY giro
            run_eval_trig(
                f"H6_GIRO_ESHEAVY_A{int(atr_p*100)}_S{int(st*100):03d}_T3_IBS10",
                "H6_TRIGGER_GIRO", "H6_GIRO_ESHEAVY",
                list(INDICES_4), ES_HEAVY, c_ibs(0.10), "giro", (atr_p, 5, 60),
                "18:30", "16:35", "15:00", st, 3, 0,
                meta=dict(trig="giro", basket="ES_HEAVY", atr=atr_p, stop=st),
            )
            # Breadth >= 3/4 (th=0.15) + giro
            cond_br3 = lambda M: (M["br4_15"] >= 3, np.isfinite(M["mean_ibs_4"]))
            run_eval_trig(
                f"H6_GIRO_BR3of4_15_A{int(atr_p*100)}_S{int(st*100):03d}_T3",
                "H6_TRIGGER_GIRO", "H6_GIRO_BREADTH",
                list(INDICES_4), EW4, cond_br3, "giro", (atr_p, 5, 60),
                "18:30", "16:35", "15:00", st, 3, 0,
                meta=dict(trig="giro", cond="BR3of4_15", atr=atr_p, stop=st),
            )
            # Daily loss cap on giro (-1.5 R / -2.0 R)
            run_eval_trig(
                f"H6_GIRO_CAP15_A{int(atr_p*100)}_S{int(st*100):03d}_T3_IBS10",
                "H6_TRIGGER_GIRO", "H6_GIRO_CAP",
                list(INDICES_4), EW4, c_ibs(0.10), "giro", (atr_p, 5, 60),
                "18:30", "16:35", "15:00", st, 3, 0, daily_cap=1.5,
                meta=dict(trig="giro", cap=1.5, atr=atr_p, stop=st),
            )

    # 6C: `barrida` plateau
    for mem in (60, 120, 180):
        for esp in (15, 30):
            for st in (0.75, 1.0):
                for wname, ws in (("1830", "18:30"), ("0930", "09:30")):
                    if wname == "0930" and esp == 30:
                        continue
                    run_eval_trig(
                        f"H6_BARR_{wname}_M{mem}_E{esp}_S{int(st*100):03d}_T3_IBS10",
                        "H6_TRIGGER_BARRIDA", f"H6_BARR_{wname}_S{int(st*100):03d}",
                        list(INDICES_4), EW4, c_ibs(0.10), "barrida", (mem, esp, 0.0),
                        ws, "16:35", "15:00", st, 3, 0,
                        meta=dict(trig="barrida", win=wname, mem=mem, esp=esp, stop=st),
                    )

    # 6D: `falla_de_rango` plateau
    for wname, ws in (("1830", "18:30"), ("0930", "09:30")):
        i0_c = minuto_col(ws)
        for rng_m in (30, 60):
            for esp in (60, 120):
                for st in (0.75, 1.0):
                    run_eval_trig(
                        f"H6_FALLA_{wname}_R{rng_m}_E{esp}_S{int(st*100):03d}_T2_IBS10",
                        "H6_TRIGGER_FALLA", f"H6_FALLA_{wname}",
                        list(INDICES_4), EW4, c_ibs(0.10), "falla_de_rango", (i0_c, rng_m, esp),
                        ws, "16:35", "15:00", st, 2, 0,
                        meta=dict(trig="falla_de_rango", win=wname, rng=rng_m, esp=esp, stop=st),
                    )

    # 6E: `vwap_reclamo` plateau
    for min_ab in (20, 30, 60):
        for atr_p in (0.0, 0.15, 0.25):
            for st in (0.75, 1.0):
                run_eval_trig(
                    f"H6_VWAP_MA{min_ab}_A{int(atr_p*100)}_S{int(st*100):03d}_T2_IBS10",
                    "H6_TRIGGER_VWAP", f"H6_VWAP_S{int(st*100):03d}",
                    list(INDICES_4), EW4, c_ibs(0.10), "vwap_reclamo", (min_ab, atr_p),
                    "18:30", "16:35", "15:00", st, 2, 0,
                    meta=dict(trig="vwap_reclamo", min_ab=min_ab, atr=atr_p, stop=st),
                )

    # 6F: Hybrid Prop Rescue (18:30 immediate shot 1 -> conditional shot 2 on stop-out)
    hybrid_specs = [
        ("GIRO_A30", "giro", (0.30, 5, 60), "18:30"),
        ("GIRO_A40", "giro", (0.40, 5, 60), "18:30"),
        ("GIRO_A50", "giro", (0.50, 5, 60), "18:30"),
        ("VWAP_M30", "vwap_reclamo", (30, 0.15), "18:30"),
        ("BARR_M120", "barrida", (120, 15, 0.0), "18:30"),
        ("RTH_0930", "inmediata", (minuto_col("09:30"),), "09:30"),
    ]
    for hname, tname, tparams, refrom in hybrid_specs:
        for st1, st2 in ((0.75, 0.75), (1.0, 1.0), (1.0, 0.75)):
            run_eval_hybrid(
                f"H6_HYB_1830_{hname}_S{int(st1*100):03d}_{int(st2*100):03d}_IBS10",
                "H6_HYBRID", f"H6_HYB_{hname.split('_')[0]}",
                list(INDICES_4), EW4, c_ibs(0.10), tname, tparams,
                "18:30", refrom, "15:00", "16:35", st1, st2, 15,
                meta=dict(hybrid=hname, st1=st1, st2=st2),
            )

    # =========================================================================
    # H7: OVERNIGHT CONDITIONING FOR RTH 09:30-16:35 (~32 variants)
    # =========================================================================
    print("Running H7: Overnight Conditioning for RTH...")
    on_conds = [
        ("ON_NEG", lambda M, th: (M["ibs_prev"] < th) & (M["on_ret_atr"] < 0.0), lambda M: np.isfinite(M["ibs_prev"]) & np.isfinite(M["on_ret_atr"])),
        ("ON_DIP25", lambda M, th: (M["ibs_prev"] < th) & (M["on_ret_atr"] <= -0.25), lambda M: np.isfinite(M["ibs_prev"]) & np.isfinite(M["on_ret_atr"])),
        ("ON_DIP50", lambda M, th: (M["ibs_prev"] < th) & (M["on_ret_atr"] <= -0.50), lambda M: np.isfinite(M["ibs_prev"]) & np.isfinite(M["on_ret_atr"])),
        ("ON_POS", lambda M, th: (M["ibs_prev"] < th) & (M["on_ret_atr"] > 0.0), lambda M: np.isfinite(M["ibs_prev"]) & np.isfinite(M["on_ret_atr"])),
        ("O930_LT_PREVL", lambda M, th: (M["ibs_prev"] < th) & (M["o_930"] < M["prev_l"]), lambda M: np.isfinite(M["ibs_prev"]) & np.isfinite(M["o_930"]) & np.isfinite(M["prev_l"])),
        ("ON_SWEEP_RECL", lambda M, th: (M["ibs_prev"] < th) & (M["on_dip_atr"] <= -0.25) & (M["on_reclaim_atr"] >= 0.20), lambda M: np.isfinite(M["ibs_prev"]) & np.isfinite(M["on_dip_atr"]) & np.isfinite(M["on_reclaim_atr"])),
    ]
    for on_name, afn, vfn in on_conds:
        for th in (0.10, 0.15, 0.20):
            for st in (0.0, 1.0, 1.5):
                if th == 0.20 and st == 0.0:
                    continue
                run_eval_fixed(
                    f"H7_RTH_{on_name}_IBS{int(th*100)}_S{int(st*10):02d}",
                    "H7_OVERNIGHT_RTH", f"H7_{on_name}_S{int(st*10):02d}",
                    list(INDICES_4), EW4, lambda M, a=afn, v=vfn, t=th: (a(M, t), v(M)),
                    "09:30", "16:35", st,
                    meta=dict(on_cond=on_name, th=th, stop=st),
                )

    # =========================================================================
    # H8: ASYMMETRIC EXITS, STRUCTURAL TARGETS, BREAKEVEN & TRAILING (~38 variants)
    # =========================================================================
    print("Running H8: Asymmetric Exits, Targets, Breakeven & Trailing...")
    # Structural targets (Prev High, Prev Mid) & Fixed R targets
    for st in (1.0, 1.5):
        for tp_mode in ("prev_h", "prev_mid"):
            run_eval_fixed(
                f"H8_TP_{tp_mode.upper()}_1830_IBS10_S{int(st*10):02d}",
                "H8_EXITS", f"H8_TP_STRUCT_S{int(st*10):02d}",
                list(INDICES_4), EW4, c_ibs(0.10), "18:30", "16:35", st, tp_mode=tp_mode,
                meta=dict(tp_mode=tp_mode, stop=st),
            )
            run_eval_fixed(
                f"H8_TP_{tp_mode.upper()}_1830_IBS15_S{int(st*10):02d}",
                "H8_EXITS", f"H8_TP_STRUCT_S{int(st*10):02d}",
                list(INDICES_4), EW4, c_ibs(0.15), "18:30", "16:35", st, tp_mode=tp_mode,
                meta=dict(tp_mode=tp_mode, stop=st, th=0.15),
            )
        for tp_r in (0.75, 1.0, 1.25, 1.5, 2.0):
            run_eval_fixed(
                f"H8_TPR{int(tp_r*100):03d}_1830_IBS10_S{int(st*10):02d}",
                "H8_EXITS", f"H8_TPR_S{int(st*10):02d}",
                list(INDICES_4), EW4, c_ibs(0.10), "18:30", "16:35", st, tp_r=tp_r,
                meta=dict(tp_r=tp_r, stop=st),
            )
        for be_t in (0.50, 0.75, 1.0):
            run_eval_fixed(
                f"H8_BE{int(be_t*100):03d}_1830_IBS10_S{int(st*10):02d}",
                "H8_EXITS", f"H8_BE_S{int(st*10):02d}",
                list(INDICES_4), EW4, c_ibs(0.10), "18:30", "16:35", st, be_trig=be_t,
                meta=dict(be_trig=be_t, stop=st),
            )
        for act_t, dist_t in ((0.50, 0.50), (0.75, 0.50), (0.75, 0.75), (1.0, 0.50), (1.0, 0.75), (1.0, 1.0)):
            run_eval_fixed(
                f"H8_TRL_{int(act_t*100)}_{int(dist_t*100)}_1830_IBS10_S{int(st*10):02d}",
                "H8_EXITS", f"H8_TRL_S{int(st*10):02d}",
                list(INDICES_4), EW4, c_ibs(0.10), "18:30", "16:35", st, trail_act=act_t, trail_dist=dist_t,
                meta=dict(trail_act=act_t, trail_dist=dist_t, stop=st),
            )
    # Breakeven on GIRO_3_10
    for be_t in (0.50, 0.75, 1.0):
        run_eval_trig(
            f"H8_GIRO_A40_BE{int(be_t*100):03d}_S100_T3_IBS10",
            "H8_EXITS", "H8_GIRO_BE",
            list(INDICES_4), EW4, c_ibs(0.10), "giro", (0.40, 5, 60),
            "18:30", "16:35", "15:00", 1.0, 3, 0, be_trig=be_t,
            meta=dict(trig="giro", be_trig=be_t),
        )

    # =========================================================================
    # H9: CALENDAR, WEEKDAY & SUNDAY SPREAD MITIGATION (~18 variants)
    # =========================================================================
    print("Running H9: Calendar, Weekday & Sunday Spread Mitigation...")
    for st in (0.0, 1.0, 1.5):
        # Shift Monday session entry (Sunday evening open) to 03:00 or 09:30 to avoid Sun 9.65t NQ spread
        for sun_h in ("03:00", "09:30"):
            run_eval_fixed(
                f"H9_SUNSHIFT_{sun_h.replace(':', '')}_IBS10_S{int(st*10):02d}",
                "H9_CALENDAR", f"H9_SUNSHIFT_S{int(st*10):02d}",
                list(INDICES_4), EW4, c_ibs(0.10), "18:30", "16:35", st, sun_start_hhmm=sun_h,
                meta=dict(sun_shift=sun_h, stop=st),
            )
        # Calendar filters
        cal_filters = [
            ("EX_FOMC", lambda M: (M["ibs_prev"] < 0.10) & (~M["is_fomc"])),
            ("EX_OPEX", lambda M: (M["ibs_prev"] < 0.10) & (~M["is_opex"])),
            ("EX_FRI", lambda M: (M["ibs_prev"] < 0.10) & (M["dow"] != 4)),
            ("MON_TUE", lambda M: (M["ibs_prev"] < 0.10) & (M["dow"] <= 1)),
            ("EX_EARLY", lambda M: (M["ibs_prev"] < 0.10) & (~M["is_early"])),
        ]
        for cname, cfn in cal_filters:
            if st == 1.0 and cname in ("EX_OPEX", "EX_EARLY"):
                continue
            run_eval_fixed(
                f"H9_{cname}_IBS10_S{int(st*10):02d}",
                "H9_CALENDAR", f"H9_{cname}",
                list(INDICES_4), EW4, lambda M, f=cfn: (f(M), np.isfinite(M["ibs_prev"])),
                "18:30", "16:35", st,
                meta=dict(cal_filter=cname, stop=st),
            )

    # =========================================================================
    # 6. GLOBAL BH FDR OVER ALL N_TRIALS + NEIGHBOR PLATEAU CONSISTENCY
    # =========================================================================
    valid_res = [r for r in results if r.get("valid", False)]
    n_trials_total = len(results)
    n_valid = len(valid_res)
    print(f"\nCompleted {n_trials_total} total trials ({n_valid} valid) in {time.time() - t0:.1f}s")

    ps_hor = np.array([r["p_boot_hor"] for r in valid_res], dtype=np.float64)
    ps_base = np.array([r["p_boot_base"] for r in valid_res], dtype=np.float64)
    qs_hor = bh_fdr(ps_hor)
    qs_base = bh_fdr(ps_base)
    for r, qh, qb in zip(valid_res, qs_hor, qs_base):
        r["q_bh_hor"] = round(float(qh), 4)
        r["q_bh_base"] = round(float(qb), 4)

    # Compute neighbor plateau consistency by plateau_grp
    grp_map: dict[str, list[dict[str, Any]]] = {}
    for r in valid_res:
        grp_map.setdefault(r["plateau_grp"], []).append(r)

    for grp, items in grp_map.items():
        sh_arr = np.array([x["sharpe_hor"] for x in items], dtype=np.float64)
        sh22_arr = np.array([x["sharpe_2022_hor"] for x in items], dtype=np.float64)
        med_sh = round(float(np.median(sh_arr)), 3)
        med_sh22 = round(float(np.median(sh22_arr)), 3)
        frac_pos = round(float((sh_arr >= 0.65).mean()), 2)
        frac_22 = round(float((sh22_arr >= 0.30).mean()), 2)
        for x in items:
            x["plateau_n"] = len(items)
            x["plateau_med_sh"] = med_sh
            x["plateau_med_sh22"] = med_sh22
            x["plateau_frac_sh65"] = frac_pos
            x["plateau_frac_22_30"] = frac_22

    # Sort valid results by composite robustness score (Sharpe hor + no3 + 2022+ survival)
    def rank_key(x: dict[str, Any]) -> float:
        # Penalize bad 2022+ or bad no3 or isolated spike
        return (
            x["sharpe_hor"]
            + 0.5 * x["sharpe_no3_hor"]
            + 0.4 * min(x["sharpe_2022_hor"], 1.5)
            - 0.25 * max(0.0, abs(x["worst_month_R"]) - 2.0)
        )

    valid_sorted = sorted(valid_res, key=rank_key, reverse=True)

    # Strict prop-filtered shortlist (must have stop > 0, q_bh_hor <= 0.10, p_placebo <= 0.05,
    # sharpe_no3_hor >= 0.50, sharpe_2022_hor >= 0.30, worst_month_R >= -2.50, plateau_med_sh >= 0.60)
    shortlist = [
        x for x in valid_sorted
        if (x["meta"].get("stop", 1.0) != 0.0)
        and x["q_bh_hor"] <= 0.10
        and x["p_placebo_hor"] <= 0.05
        and x["sharpe_no3_hor"] >= 0.50
        and x["sharpe_2022_hor"] >= 0.30
        and x["worst_month_R"] >= -2.50
        and x["plateau_med_sh"] >= 0.60
    ]

    # Print summary tables to Kaggle stdout
    print("\n=== BASELINE REFERENCE (H1) ===")
    for x in valid_res:
        if x["id"] in (
            "H1_1805_1635_IBS10_S00",
            "H1_1830_1635_IBS10_S00",
            "H1_1830_1635_IBS10_S10",
            "H1_1830_1635_IBS10_S15",
            "H1_0930_1555_IBS10_S00",
        ):
            print(
                f"{x['id']:28s} ops={x['ops']:4d} d/m={x['dias_mes']:4.2f} "
                f"netB={x['neto_base_op']:+.3f} netH={x['neto_hor_op']:+.3f} "
                f"RmH={x['R_mes_hor']:+.3f} ShH={x['sharpe_hor']:+.2f} no3={x['sharpe_no3_hor']:+.2f} "
                f"22Rm={x['R_mes_2022_hor']:+.3f} 22Sh={x['sharpe_2022_hor']:+.2f} "
                f"wm={x['worst_month_R']:+.2f} q={x['q_bh_hor']:.3f} pl={x['p_placebo_hor']:.3f}"
            )

    print(f"\n=== TOP 30 OVERALL BY ROBUSTNESS SCORE (N_trials={n_trials_total}) ===")
    for x in valid_sorted[:30]:
        print(
            f"{x['id']:42s} d/m={x['dias_mes']:4.2f} netH={x['neto_hor_op']:+.3f} "
            f"RmH={x['R_mes_hor']:+.3f} ShH={x['sharpe_hor']:+.2f} no3={x['sharpe_no3_hor']:+.2f} "
            f"22Sh={x['sharpe_2022_hor']:+.2f} wm={x['worst_month_R']:+.2f} wd={x['worst_day_R']:+.2f} "
            f"q={x['q_bh_hor']:.3f} pl={x['p_placebo_hor']:.3f} pMed={x['plateau_med_sh']:.2f}({x['plateau_n']})"
        )

    print(f"\n=== STRICT PROP SHORTLIST ({len(shortlist)} candidates) ===")
    for x in shortlist[:25]:
        print(
            f"{x['id']:42s} d/m={x['dias_mes']:4.2f} netH={x['neto_hor_op']:+.3f} "
            f"RmH={x['R_mes_hor']:+.3f} ShH={x['sharpe_hor']:+.2f} no3={x['sharpe_no3_hor']:+.2f} "
            f"22Rm={x['R_mes_2022_hor']:+.3f} 22Sh={x['sharpe_2022_hor']:+.2f} "
            f"wm={x['worst_month_R']:+.2f} q={x['q_bh_hor']:.3f} pl={x['p_placebo_hor']:.3f} "
            f"pMed={x['plateau_med_sh']:.2f}/22:{x['plateau_med_sh22']:.2f}({x['plateau_n']})"
        )

    # Family summary
    fam_summary = {}
    for fam in sorted({x["family"] for x in valid_res}):
        sub = [x for x in valid_res if x["family"] == fam]
        best = max(sub, key=rank_key)
        fam_summary[fam] = dict(
            n=len(sub),
            n_q10=sum(1 for x in sub if x["q_bh_hor"] <= 0.10),
            n_q10_22=sum(1 for x in sub if x["q_bh_hor"] <= 0.10 and x["sharpe_2022_hor"] >= 0.30),
            med_sh=round(float(np.median([x["sharpe_hor"] for x in sub])), 3),
            med_sh22=round(float(np.median([x["sharpe_2022_hor"] for x in sub])), 3),
            best_id=best["id"],
            best_sh=best["sharpe_hor"],
            best_sh22=best["sharpe_2022_hor"],
            best_wm=best["worst_month_R"],
        )

    payload = dict(
        familia=FAMILIA,
        preregistro=PREREGISTRO,
        bloque="DESC_ONLY_A5",
        holdout_primera_sesion=HOLDOUT_PRIMERA_SESION,
        master_sessions=int(n_master),
        master_months=int(len(unique_months)),
        date_range=[int(master_dates[0]), int(master_dates[-1])],
        n_trials_total=n_trials_total,
        n_trials_valid=n_valid,
        elapsed_sec=round(time.time() - t0, 1),
        family_summary=fam_summary,
        shortlist_count=len(shortlist),
        shortlist=shortlist[:40],
        top50=valid_sorted[:50],
        all_results=valid_res,
    )
    out_path = Path("RESULTADOS_KAGGLE.json")
    out_path.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
