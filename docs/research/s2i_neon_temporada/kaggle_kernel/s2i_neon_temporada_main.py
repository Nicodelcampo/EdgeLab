#!/usr/bin/env python3
"""Massive structured Swing-to-Intraday Prop Conversion sweep for TEMPORADA_INTL4 & TEMPORADA_RESULTADOS.

STRICTLY A5 DESC ONLY (< 2026-10-01). Zero access to REP, HOLDOUT, EMBARGO, or TERMINAL.
All strategies are 100% flat daily (ZERO overnight carry), with real bid/ask execution on DEUIDXEUR
and canonical EdgeLab micro futures friction (base & adverse) on ES, NQ, YM, RTY, EMD.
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

try:
    from numba import njit
except ImportError:
    def njit(*a, **k):
        return (lambda f: f) if not (a and callable(a[0])) else a[0]

# --- MANDATORY HOLDOUT-A5 / PUERTA_KERNEL CONSTANTS ---
FAMILIA = "S2I_NEON_TEMPORADA"
PREREGISTRO = "S2I_NEON_TEMPORADA_DESC_EXPLORACION_20261221"
HOLDOUT_PRIMERA_SESION = 20261001
HOLDOUT_PRIMERA_SESION_INT = 20261001
HOLDOUT_APERTURA_UTC_NS = 1_790_805_600_000_000_000

A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))

_A5_CACHE: dict[int, dict[int, str]] = {}


def a5_meses(anio: int) -> dict[int, str]:
    """Exact copy from edgelab/holdout.py: {mes: 'DESC'|'REP'|'HOLDOUT'}."""
    anio = int(anio)
    if anio in _A5_CACHE:
        return _A5_CACHE[anio]
    sem = int.from_bytes(hashlib.sha256(f"{A5_SEMILLA}:{anio}".encode()).digest()[:8], "little")
    perm = np.random.default_rng(sem).permutation(np.arange(1, 13))
    out, i = {}, 0
    for nombre, k in A5_REPARTO:
        for m in perm[i:i + k]:
            out[int(m)] = nombre
        i += k
    _A5_CACHE[anio] = out
    return out


def _dia_habil(td: int, paso: int) -> int:
    d = dt.date(td // 10000, td // 100 % 100, td % 100) + dt.timedelta(days=paso)
    while d.weekday() >= 5:
        d += dt.timedelta(days=paso)
    return int(d.strftime("%Y%m%d"))


def a5_bloque(trade_date: int) -> str:
    """Exact copy from edgelab/holdout.py: 'DESC'|'REP'|'HOLDOUT'|'EMBARGO'|'TERMINAL'."""
    td = int(str(trade_date).replace("-", "")[:8])
    if td >= HOLDOUT_PRIMERA_SESION_INT:
        return "TERMINAL"
    b = a5_meses(td // 10000)[td // 100 % 100]
    if b != "HOLDOUT":
        for v in (_dia_habil(td, 1), _dia_habil(td, -1)):
            if v < HOLDOUT_PRIMERA_SESION_INT and a5_meses(v // 10000)[v // 100 % 100] == "HOLDOUT":
                return "EMBARGO"
    return b


# Canonical EdgeLab micro/futures round-trip friction in price points (from edgelab/costos.py)
# Base = spread + max prop commission + 2 ticks; Adverse = +2 ticks extra slippage
FUT_COSTS = {
    "ES": (1.1550, 1.6550),    # MES canonical
    "NQ": (1.9775, 2.4775),    # MNQ canonical
    "YM": (7.4900, 9.4900),    # MYM canonical
    "RTY": (0.5761, 0.7761),   # M2K canonical
    "EMD": (0.6266, 0.8266),   # EMD canonical
}

TRIMESTRAL = (3, 6, 9, 12)
ROLL_CAL = {s: (TRIMESTRAL, (4, 18)) for s in ("ES", "NQ", "YM", "RTY", "EMD")}
K_MEDIANA = 4.0


def find_input_file(filename: str) -> Path:
    root = Path("/kaggle/input")
    for p in root.rglob(filename):
        s_low = str(p).lower()
        if "sellado" in s_low or "holdout" in s_low:
            continue
        return p
    raise FileNotFoundError(f"Input file not found under /kaggle/input: {filename}")


def dias_post_trimestre(d: dt.date) -> int:
    """Monday of d's week minus previous quarter-end date (exact edgelab.live_swing.senales logic)."""
    lunes = d - dt.timedelta(days=d.weekday())
    qm = (lunes.month - 1) // 3 * 3
    fin_q = dt.date(lunes.year - 1, 12, 31) if qm == 0 else dt.date(lunes.year, qm + 1, 1) - dt.timedelta(days=1)
    return int((lunes - fin_q).days)


def season_mask_dates(fechas: np.ndarray, d_min: int = 10, d_max: int = 45, shift_days: int = 0, ex_25_31: bool = False) -> np.ndarray:
    out = np.zeros(len(fechas), dtype=bool)
    for i, f in enumerate(fechas):
        d = dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100)
        if d.weekday() >= 5:
            continue
        d_eff = d - dt.timedelta(days=shift_days)
        dq = dias_post_trimestre(d_eff)
        ok = (d_min <= dq <= d_max)
        if ex_25_31 and (25 <= dq <= 31):
            ok = False
        out[i] = ok
    return out


# --- NUMBA CAUSAL TRIGGERS & EXECUTION ---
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


def _atras(X: np.ndarray, k: int) -> np.ndarray:
    Y = np.full(X.shape, np.nan)
    Y[:, k:] = X[:, :-k]
    return Y


def _nuevo(x: np.ndarray) -> np.ndarray:
    y = x.copy()
    y[:, 1:] &= ~x[:, :-1]
    return y


def _desde_inicio_max(X: np.ndarray, i0: int) -> np.ndarray:
    Y = np.full(X.shape, np.nan)
    sub = np.where(np.isfinite(X[:, i0:]), X[:, i0:], -np.inf)
    acc = np.maximum.accumulate(sub, axis=1)
    Y[:, i0:] = np.where(np.isfinite(acc), acc, np.nan)
    return Y


def _del_rango(H: np.ndarray, L: np.ndarray, i0: int, rango: int) -> tuple[np.ndarray, np.ndarray]:
    a = H[:, i0:i0 + rango]
    b = L[:, i0:i0 + rango]
    ok = np.isfinite(a).any(1)
    hi = np.where(ok, np.max(np.where(np.isfinite(a), a, -np.inf), 1), np.nan)[:, None]
    lo = np.where(ok, np.min(np.where(np.isfinite(b), b, np.inf), 1), np.nan)[:, None]
    return hi, lo


def _vwap_matrix(H: np.ndarray, L: np.ndarray, C: np.ndarray, V: np.ndarray, i0: int) -> np.ndarray:
    v = np.nan_to_num(V, nan=0.0).copy()
    v[:, :i0] = 0.0
    tp = np.nan_to_num((H + L + C) / 3.0, nan=0.0)
    cv = np.cumsum(v, axis=1)
    return np.where(cv > 0.0, np.cumsum(v * tp, axis=1) / np.where(cv > 0.0, cv, 1.0), np.nan)


def build_trigger(name: str, O: np.ndarray, H: np.ndarray, L: np.ndarray, C: np.ndarray, V: np.ndarray, u: np.ndarray, i0: int) -> tuple[np.ndarray, np.ndarray]:
    C_f = _llenar(C)
    u2 = u[:, None]
    if name == "retroceso_025":
        ref = _desde_inicio_max(H, i0)
        return _nuevo(C_f <= ref - 0.25 * u2), C_f - 0.25 * u2
    if name == "retroceso_040":
        ref = _desde_inicio_max(H, i0)
        return _nuevo(C_f <= ref - 0.40 * u2), C_f - 0.40 * u2
    if name == "giro_025":
        piso = _extremo(L, 60, -1.0)
        cayo = _extremo(H, 60, 1.0) - _extremo(L, 10, -1.0) >= 0.25 * u2
        return _nuevo(cayo & (C_f > _atras(_extremo(H, 5, 1.0), 1))), piso
    if name == "barrida_120":
        nivel = _atras(_extremo(L, 120, -1.0), 15)
        piso = _extremo(L, 15, -1.0)
        return _nuevo((piso < nivel) & (C_f > nivel)), piso
    if name == "falla_rango_30":
        _, base = _del_rango(H, L, i0, 30)
        piso = _extremo(L, 60, -1.0)
        d = (piso < base) & (C_f > base)
        d[:, :i0 + 30] = False
        return _nuevo(d), piso
    if name == "ruptura_30":
        techo, base = _del_rango(H, L, i0, 30)
        d = C_f > techo
        d[:, :i0 + 30] = False
        return _nuevo(d), np.broadcast_to(base, C_f.shape)
    if name == "vwap_reclamo":
        w = _vwap_matrix(H, L, C, V, i0)
        diff = np.where(np.isfinite(C), C_f - w, np.nan)
        abajo = _extremo(diff, 30, 1.0)
        return _nuevo((C_f > w) & (_atras(abajo, 1) < 0.0)), _extremo(L, 30, -1.0)
    if name == "vwap_toque_025":
        w = _vwap_matrix(H, L, C, V, i0)
        return _nuevo(C_f <= w - 0.25 * u2), C_f - 0.25 * u2
    if name == "inmediata":
        d = np.zeros(C_f.shape, dtype=np.bool_)
        d[:, i0:] = True
        return d, C_f - u2
    raise ValueError(f"Unknown trigger: {name}")


@njit(cache=False)
def sim_window_simple_fut(
    O: np.ndarray, H: np.ndarray, L: np.ndarray, C: np.ndarray,
    u: np.ndarray, valid: np.ndarray, i0: int, i1: int, tol: int,
    stop_atr: float, cost_base: float, cost_adv: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Simple long entry at i0 open, exit at i1 open (or last bar <= i1), flat daily, NT8 futures."""
    n = O.shape[0]
    ncols = O.shape[1]
    gross = np.full(n, np.nan)
    net = np.full(n, np.nan)
    net_adv = np.full(n, np.nan)
    cost_r = np.full(n, np.nan)
    stopped = np.zeros(n, np.bool_)
    for i in range(n):
        if not valid[i] or not np.isfinite(u[i]) or u[i] <= 0.0:
            continue
        e = -1
        lim_e = min(i0 + tol + 1, i1)
        for j in range(i0, lim_e):
            if np.isfinite(O[i, j]):
                e = j
                break
        if e < 0:
            continue
        # Exit bar
        x = -1
        lim_x = min(i1 + tol + 1, ncols)
        for j in range(i1, lim_x):
            if np.isfinite(O[i, j]):
                x = j
                break
        if x < 0:
            # Fallback last finite close before i1
            for j in range(min(i1, ncols) - 1, max(e, i1 - tol - 1) - 1, -1):
                if np.isfinite(C[i, j]):
                    x = j
                    break
            if x < 0:
                continue
            px = C[i, x]
            x_end = x + 1
        else:
            px = O[i, x]
            x_end = x
        pe = O[i, e]
        risk = u[i] * (stop_atr if stop_atr > 0.0 else 1.0)
        sale = px
        toca = False
        if stop_atr > 0.0:
            sp = pe - risk
            for m in range(e, x_end):
                if not np.isfinite(L[i, m]):
                    continue
                if L[i, m] <= sp:
                    sale = min(sp, O[i, m]) if m > e else sp
                    toca = True
                    break
        g_r = (sale - pe) / risk
        cb = cost_base / risk
        ca = cost_adv / risk
        gross[i] = g_r
        cost_r[i] = cb
        net[i] = g_r - cb
        net_adv[i] = g_r - ca
        stopped[i] = toca
    return gross, net, net_adv, cost_r, stopped


@njit(cache=False)
def sim_window_simple_dk(
    AO: np.ndarray, BO: np.ndarray, BH: np.ndarray, BL: np.ndarray, BC: np.ndarray,
    MO: np.ndarray, MC: np.ndarray,
    u: np.ndarray, valid: np.ndarray, i0: int, i1: int, tol: int, stop_atr: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Exact real bid/ask long execution on Dukascopy M1: buy at ask_open, sell at bid_open/close, stop vs bid_low."""
    n = AO.shape[0]
    ncols = AO.shape[1]
    gross = np.full(n, np.nan)
    net = np.full(n, np.nan)
    net_adv = np.full(n, np.nan)
    cost_r = np.full(n, np.nan)
    stopped = np.zeros(n, np.bool_)
    for i in range(n):
        if not valid[i] or not np.isfinite(u[i]) or u[i] <= 0.0:
            continue
        e = -1
        lim_e = min(i0 + tol + 1, i1)
        for j in range(i0, lim_e):
            if np.isfinite(AO[i, j]) and np.isfinite(BO[i, j]):
                e = j
                break
        if e < 0:
            continue
        x = -1
        lim_x = min(i1 + tol + 1, ncols)
        for j in range(i1, lim_x):
            if np.isfinite(BO[i, j]) and np.isfinite(AO[i, j]):
                x = j
                break
        if x < 0:
            for j in range(min(i1, ncols) - 1, max(e, i1 - tol - 1) - 1, -1):
                if np.isfinite(BC[i, j]) and np.isfinite(MC[i, j]):
                    x = j
                    break
            if x < 0:
                continue
            px_bid = BC[i, x]
            px_mid = MC[i, x]
            x_end = x + 1
            sp_exit = 2.0 * (px_mid - px_bid)
        else:
            px_bid = BO[i, x]
            px_mid = MO[i, x]
            x_end = x
            sp_exit = AO[i, x] - BO[i, x]
        pe_ask = AO[i, e]
        pe_mid = MO[i, e]
        sp_entry = AO[i, e] - BO[i, e]
        risk = u[i] * (stop_atr if stop_atr > 0.0 else 1.0)
        sale_bid = px_bid
        sale_mid = px_mid
        toca = False
        if stop_atr > 0.0:
            sp_lvl = pe_ask - risk
            for m in range(e, x_end):
                if not np.isfinite(BL[i, m]):
                    continue
                if BL[i, m] <= sp_lvl:
                    sale_bid = min(sp_lvl, BO[i, m]) if m > e else sp_lvl
                    sale_mid = sale_bid + 0.5 * (AO[i, m] - BO[i, m])
                    sp_exit = AO[i, m] - BO[i, m]
                    toca = True
                    break
        g_r = (sale_mid - pe_mid) / risk
        n_r = (sale_bid - pe_ask) / risk
        c_real = g_r - n_r
        extra_sp = max(0.5 * (sp_entry + sp_exit), 0.0) / risk
        gross[i] = g_r
        cost_r[i] = c_real
        net[i] = n_r
        net_adv[i] = n_r - extra_sp
        stopped[i] = toca
    return gross, net, net_adv, cost_r, stopped


@njit(cache=False)
def sim_trigger_fut(
    D: np.ndarray, S: np.ndarray, O: np.ndarray, H: np.ndarray, L: np.ndarray, C: np.ndarray,
    u: np.ndarray, valid: np.ndarray, i0: int, hasta: int, i1: int, tol: int,
    stop_atr: float, estructural: bool, objetivo: float, tope: int, enfriamiento: int,
    cost_base: float, cost_adv: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    n = O.shape[0]
    ncols = O.shape[1]
    gross = np.full(n, np.nan)
    net = np.full(n, np.nan)
    net_adv = np.full(n, np.nan)
    cost_r = np.full(n, np.nan)
    stopped = np.zeros(n, np.bool_)
    for i in range(n):
        if not valid[i] or not np.isfinite(u[i]) or u[i] <= 0.0:
            continue
        x_end = -1
        px = np.nan
        lim_x = min(i1 + tol + 1, ncols)
        for jj in range(i1, lim_x):
            if np.isfinite(O[i, jj]):
                x_end = jj
                px = O[i, jj]
                break
        if x_end < 0:
            for jj in range(min(i1, ncols) - 1, max(i0, i1 - tol - 1) - 1, -1):
                if np.isfinite(C[i, jj]):
                    x_end = jj + 1
                    px = C[i, jj]
                    break
            if x_end < 0:
                continue
        j = i0
        k = 0
        g_sum = 0.0
        n_sum = 0.0
        a_sum = 0.0
        c_sum = 0.0
        any_stop = False
        lim_h = min(hasta, x_end)
        while j < lim_h and k < tope:
            if not D[i, j]:
                j += 1
                continue
            e = j + 1
            while e < x_end and not np.isfinite(O[i, e]):
                e += 1
            if e >= x_end or e > j + 15:
                j += 1
                continue
            pe = O[i, e]
            if estructural:
                riesgo = pe - S[i, j]
                if not np.isfinite(riesgo) or riesgo > 1.5 * u[i]:
                    j += 1
                    continue
                if riesgo < 0.10 * u[i]:
                    riesgo = 0.10 * u[i]
            else:
                riesgo = (stop_atr if stop_atr > 0.0 else 1.0) * u[i]
            hay_stop = estructural or stop_atr > 0.0
            sp = pe - riesgo
            tp = pe + objetivo * riesgo
            sale = px
            xm = x_end
            toca = False
            for m in range(e, x_end):
                if not np.isfinite(L[i, m]):
                    continue
                if hay_stop and L[i, m] <= sp:
                    sale = min(sp, O[i, m]) if m > e else sp
                    xm = m
                    toca = True
                    break
                if objetivo > 0.0 and H[i, m] > tp:
                    sale = tp
                    xm = m
                    break
            g_t = (sale - pe) / riesgo
            cb = cost_base / riesgo
            ca = cost_adv / riesgo
            g_sum += g_t
            c_sum += cb
            n_sum += g_t - cb
            a_sum += g_t - ca
            if toca:
                any_stop = True
            k += 1
            j = max(xm + enfriamiento, j + 1)
        if k > 0:
            gross[i] = g_sum
            cost_r[i] = c_sum
            net[i] = n_sum
            net_adv[i] = a_sum
            stopped[i] = any_stop
    return gross, net, net_adv, cost_r, stopped


@njit(cache=False)
def sim_trigger_dk(
    D: np.ndarray, S: np.ndarray,
    AO: np.ndarray, BO: np.ndarray, BH: np.ndarray, BL: np.ndarray, BC: np.ndarray,
    MO: np.ndarray, MC: np.ndarray,
    u: np.ndarray, valid: np.ndarray, i0: int, hasta: int, i1: int, tol: int,
    stop_atr: float, estructural: bool, objetivo: float, tope: int, enfriamiento: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    n = AO.shape[0]
    ncols = AO.shape[1]
    gross = np.full(n, np.nan)
    net = np.full(n, np.nan)
    net_adv = np.full(n, np.nan)
    cost_r = np.full(n, np.nan)
    stopped = np.zeros(n, np.bool_)
    for i in range(n):
        if not valid[i] or not np.isfinite(u[i]) or u[i] <= 0.0:
            continue
        x_end = -1
        px_bid = np.nan
        px_mid = np.nan
        sp_end = 0.0
        lim_x = min(i1 + tol + 1, ncols)
        for jj in range(i1, lim_x):
            if np.isfinite(BO[i, jj]) and np.isfinite(AO[i, jj]):
                x_end = jj
                px_bid = BO[i, jj]
                px_mid = MO[i, jj]
                sp_end = AO[i, jj] - BO[i, jj]
                break
        if x_end < 0:
            for jj in range(min(i1, ncols) - 1, max(i0, i1 - tol - 1) - 1, -1):
                if np.isfinite(BC[i, jj]) and np.isfinite(MC[i, jj]):
                    x_end = jj + 1
                    px_bid = BC[i, jj]
                    px_mid = MC[i, jj]
                    sp_end = 2.0 * (px_mid - px_bid)
                    break
            if x_end < 0:
                continue
        j = i0
        k = 0
        g_sum = 0.0
        n_sum = 0.0
        a_sum = 0.0
        c_sum = 0.0
        any_stop = False
        lim_h = min(hasta, x_end)
        while j < lim_h and k < tope:
            if not D[i, j]:
                j += 1
                continue
            e = j + 1
            while e < x_end and not (np.isfinite(AO[i, e]) and np.isfinite(BO[i, e])):
                e += 1
            if e >= x_end or e > j + 15:
                j += 1
                continue
            pe_ask = AO[i, e]
            pe_mid = MO[i, e]
            sp_in = AO[i, e] - BO[i, e]
            if estructural:
                riesgo = pe_ask - S[i, j]
                if not np.isfinite(riesgo) or riesgo > 1.5 * u[i]:
                    j += 1
                    continue
                if riesgo < 0.10 * u[i]:
                    riesgo = 0.10 * u[i]
            else:
                riesgo = (stop_atr if stop_atr > 0.0 else 1.0) * u[i]
            hay_stop = estructural or stop_atr > 0.0
            sp = pe_ask - riesgo
            tp = pe_ask + objetivo * riesgo
            sale_bid = px_bid
            sale_mid = px_mid
            sp_out = sp_end
            xm = x_end
            toca = False
            for m in range(e, x_end):
                if not np.isfinite(BL[i, m]):
                    continue
                if hay_stop and BL[i, m] <= sp:
                    sale_bid = min(sp, BO[i, m]) if m > e else sp
                    sp_out = AO[i, m] - BO[i, m]
                    sale_mid = sale_bid + 0.5 * sp_out
                    xm = m
                    toca = True
                    break
                if objetivo > 0.0 and BH[i, m] > tp:
                    sale_bid = tp
                    sp_out = AO[i, m] - BO[i, m]
                    sale_mid = sale_bid + 0.5 * sp_out
                    xm = m
                    break
            g_t = (sale_mid - pe_mid) / riesgo
            n_t = (sale_bid - pe_ask) / riesgo
            c_t = g_t - n_t
            extra = max(0.5 * (sp_in + sp_out), 0.0) / riesgo
            g_sum += g_t
            c_sum += c_t
            n_sum += n_t
            a_sum += n_t - extra
            if toca:
                any_stop = True
            k += 1
            j = max(xm + enfriamiento, j + 1)
        if k > 0:
            gross[i] = g_sum
            cost_r[i] = c_sum
            net[i] = n_sum
            net_adv[i] = a_sum
            stopped[i] = any_stop
    return gross, net, net_adv, cost_r, stopped


# --- DATA LOADERS (STRICTLY A5 DESC ONLY) ---
def load_cboe_calendar() -> tuple[pd.DataFrame, pd.DataFrame]:
    vp = find_input_file("cboe_volatility_daily.parquet")
    v = pd.read_parquet(vp)
    v.index = pd.to_datetime(v.index)
    v = v.sort_index()
    v = v[v.index < pd.Timestamp("2026-10-01")].copy()
    v_fe = np.array([int(d.strftime("%Y%m%d")) for d in v.index], dtype=np.int64)
    # Anti-leakage: CBOE features are lagged strictly < session date t; we also never use >= 20261001
    vc = pd.to_numeric(v["vix_close"], errors="coerce").to_numpy(float)
    v9 = pd.to_numeric(v["vix9d_close"], errors="coerce").to_numpy(float) if "vix9d_close" in v else np.full(len(v), np.nan)
    rvx = pd.to_numeric(v["rvx_close"], errors="coerce").to_numpy(float) if "rvx_close" in v else np.full(len(v), np.nan)
    v_sma20 = pd.Series(vc).rolling(20, min_periods=15).mean().to_numpy(float)
    rvx_sma20 = pd.Series(rvx).rolling(20, min_periods=15).mean().to_numpy(float)
    v_chg = np.r_[np.nan, np.diff(vc)]
    vdf = pd.DataFrame({
        "fecha": v_fe,
        "vix": vc,
        "vix_sma20": v_sma20,
        "vix_chg": v_chg,
        "vix9d": v9,
        "rvx": rvx,
        "rvx_sma20": rvx_sma20,
    }).dropna(subset=["vix"]).reset_index(drop=True)

    cp = find_input_file("us_market_events_calendar_2006_2026.parquet")
    cal = pd.read_parquet(cp)
    cal.index = pd.to_datetime(cal.index)
    cal = cal.sort_index()
    cal = cal[cal.index < pd.Timestamp("2026-10-01")].copy()
    cal["fecha"] = np.array([int(d.strftime("%Y%m%d")) for d in cal.index], dtype=np.int64)
    return vdf, cal.reset_index(drop=True)


def attach_causal_cboe_cal(S: pd.DataFrame, vdf: pd.DataFrame, cal: pd.DataFrame) -> None:
    fe = S["fecha"].to_numpy(np.int64)
    vf = vdf["fecha"].to_numpy(np.int64)
    pos = np.searchsorted(vf, fe, side="left") - 1
    ok = pos >= 0
    idx = np.maximum(pos, 0)
    for col in ("vix", "vix_sma20", "vix_chg", "vix9d", "rvx", "rvx_sma20"):
        S[col] = np.where(ok, vdf[col].to_numpy(float)[idx], np.nan)
    fomc_col = "is_fomc_statement_day" if "is_fomc_statement_day" in cal.columns else "is_fomc_day"
    fomc_set = set(cal.loc[cal[fomc_col].astype(bool), "fecha"].to_numpy(np.int64))
    opex_set = set(cal.loc[cal["is_monthly_opex"].astype(bool), "fecha"].to_numpy(np.int64)) if "is_monthly_opex" in cal.columns else set()
    S["is_fomc"] = np.isin(fe, list(fomc_set))
    S["is_opex"] = np.isin(fe, list(opex_set))


def load_deuidxeur_desc(vdf: pd.DataFrame, cal: pd.DataFrame) -> dict[str, Any]:
    p = find_input_file("DEUIDXEUR_m1.parquet")
    d = pd.read_parquet(p)
    d = d[d["time_utc_ns"] < HOLDOUT_APERTURA_UTC_NS].copy()
    t = pd.to_datetime(d["time_utc_ns"].to_numpy(np.int64), unit="ns", utc=True).tz_convert("Europe/Berlin").tz_localize(None)
    f_all = (t.year * 10000 + t.month * 100 + t.day).to_numpy(np.int64)
    u_f = np.unique(f_all)
    # STRICT A5 DESC FILTER
    desc_dates = sorted(int(x) for x in u_f if a5_bloque(int(x)) == "DESC")
    assert all(x < HOLDOUT_PRIMERA_SESION for x in desc_dates), "Anti-leakage violation in DEUIDXEUR"
    desc_set = set(desc_dates)
    keep = np.isin(f_all, desc_dates)
    d = d.loc[keep].reset_index(drop=True)
    t = t[keep]
    f = f_all[keep]
    hm = (t.hour * 60 + t.minute).to_numpy(np.int64)

    # Filter to valid cash days (>= 250 bars in 09:00-17:30 Berlin)
    bo = d["bid_open"].to_numpy(float)
    bh = d["bid_high"].to_numpy(float)
    bl = d["bid_low"].to_numpy(float)
    bc = d["bid_close"].to_numpy(float)
    ao = d["ask_open"].to_numpy(float)
    ah = d["ask_high"].to_numpy(float)
    al = d["ask_low"].to_numpy(float)
    ac = d["ask_close"].to_numpy(float)
    mo = 0.5 * (bo + ao)
    mh = 0.5 * (bh + ah)
    ml = 0.5 * (bl + al)
    mc = 0.5 * (bc + ac)
    vol = (d["bid_vol"].to_numpy(float) + d["ask_vol"].to_numpy(float)) if "ask_vol" in d else d["bid_vol"].to_numpy(float)

    df_tmp = pd.DataFrame({"f": f, "hm": hm, "o": mo, "h": mh, "l": ml, "c": mc})
    cash = df_tmp[(df_tmp["hm"] >= 540) & (df_tmp["hm"] < 1050)].groupby("f")
    S = pd.DataFrame({
        "o": cash["o"].first(),
        "h": cash["h"].max(),
        "l": cash["l"].min(),
        "c": cash["c"].last(),
        "n_cash": cash["c"].count(),
    })
    S = S[S["n_cash"] >= 250].sort_index()
    S["fecha"] = S.index.to_numpy(np.int64)
    S = S.reset_index(drop=True)

    fe = S["fecha"].to_numpy(np.int64)
    dts = [dt.date(int(x) // 10000, int(x) // 100 % 100, int(x) % 100) for x in fe]
    gaps = np.array([99] + [(dts[i] - dts[i - 1]).days for i in range(1, len(dts))])
    contig = gaps <= 5
    S["contig"] = contig
    S["dow"] = np.array([x.weekday() for x in dts], dtype=np.int64)

    h, l, c, o = S["h"].to_numpy(float), S["l"].to_numpy(float), S["c"].to_numpy(float), S["o"].to_numpy(float)
    cp = np.r_[np.nan, c[:-1]]
    tr = np.where(contig & np.isfinite(cp), np.maximum(h, cp) - np.minimum(l, cp), h - l)
    atr = pd.Series(tr).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
    S["atr"] = atr

    # State features (strictly causal: prior session or before 15:30)
    rng_prev = np.r_[np.nan, (h - l)[:-1]]
    S["prev_red"] = contig & np.isfinite(cp) & (cp < np.r_[np.nan, o[:-1]])
    prev_ibs = np.r_[np.nan, (c[:-1] - l[:-1]) / np.maximum(h[:-1] - l[:-1], 1e-9)]
    S["prev_ibs"] = np.where(contig, prev_ibs, np.nan)
    nr7 = np.zeros(len(S), dtype=bool)
    for i in range(7, len(S)):
        if contig[i] and all(contig[i - 5:i + 1]):
            prev7 = (h - l)[i - 7:i]
            if prev7[-1] <= np.min(prev7):
                nr7[i] = True
    S["nr7"] = nr7
    S["prev_rng_small"] = contig & np.isfinite(atr) & (rng_prev < 0.80 * atr)
    S["gap_r"] = np.where(contig & np.isfinite(cp) & np.isfinite(atr) & (atr > 0), (o - cp) / atr, np.nan)
    sma20 = pd.Series(c).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
    S["above_sma20"] = contig & np.isfinite(cp) & np.isfinite(sma20) & (cp > sma20)
    S["below_sma20"] = contig & np.isfinite(cp) & np.isfinite(sma20) & (cp < sma20)

    attach_causal_cboe_cal(S, vdf, cal)

    # Build dense [N_days, 1440] matrices (minute 0..1439 Berlin time)
    f_to_row = {int(fv): idx for idx, fv in enumerate(fe)}
    rows = np.array([f_to_row.get(int(fv), -1) for fv in f], dtype=np.int64)
    ok_r = rows >= 0
    rows = rows[ok_r]
    cols = hm[ok_r]
    n_days = len(fe)
    shape = (n_days, 1440)
    AO = np.full(shape, np.nan)
    BO = np.full(shape, np.nan)
    BH = np.full(shape, np.nan)
    BL = np.full(shape, np.nan)
    BC = np.full(shape, np.nan)
    MO = np.full(shape, np.nan)
    MH = np.full(shape, np.nan)
    ML = np.full(shape, np.nan)
    MC = np.full(shape, np.nan)
    VV = np.full(shape, np.nan)

    AO[rows, cols] = ao[ok_r]
    BO[rows, cols] = bo[ok_r]
    BH[rows, cols] = bh[ok_r]
    BL[rows, cols] = bl[ok_r]
    BC[rows, cols] = bc[ok_r]
    MO[rows, cols] = mo[ok_r]
    MH[rows, cols] = mh[ok_r]
    ML[rows, cols] = ml[ok_r]
    MC[rows, cols] = mc[ok_r]
    VV[rows, cols] = vol[ok_r]

    # Intra-session EU_AM return (09:00..15:25) known strictly BEFORE 15:30!
    p_0900 = np.full(n_days, np.nan)
    p_1525 = np.full(n_days, np.nan)
    for i in range(n_days):
        for m in range(540, 560):
            if np.isfinite(MO[i, m]):
                p_0900[i] = MO[i, m]
                break
        for m in range(925, 905, -1):
            if np.isfinite(MC[i, m]):
                p_1525[i] = MC[i, m]
                break
    S["eu_am_r"] = np.where(np.isfinite(p_0900) & np.isfinite(p_1525) & np.isfinite(atr) & (atr > 0), (p_1525 - p_0900) / atr, np.nan)

    print(f"[DEUIDXEUR] Loaded DESC days={n_days}, range={int(fe[0])}..{int(fe[-1])}, valid_atr={int(np.isfinite(atr).sum())}")
    return dict(sym="DEUIDXEUR", is_dk=True, S=S, AO=AO, BO=BO, BH=BH, BL=BL, BC=BC, MO=MO, MH=MH, ML=ML, MC=MC, V=VV)


def detect_rolls_nt8(M: pd.DataFrame, sym: str) -> dict[int, float]:
    t = M.index
    dt_ns = np.diff(t.values)
    idx_p = np.flatnonzero(dt_ns >= np.timedelta64(30, "m")) + 1
    if len(idx_p) == 0:
        return {}
    horas = dt_ns[idx_p - 1] / np.timedelta64(1, "h")
    salto = M["o"].to_numpy()[idx_p] - M["c"].to_numpy()[idx_p - 1]
    ti = pd.DatetimeIndex(t[idx_p])
    minuto = ti.hour * 60 + ti.minute
    corta = horas < 3.0
    if not corta.any():
        return {}
    hab_s = pd.Series(minuto[corta]).groupby(ti.year[corta]).agg(lambda x: x.mode().iloc[0])
    hab = hab_s.reindex(ti.year).ffill().bfill().to_numpy()
    fuera = np.abs(((minuto - hab + 720) % 1440) - 720) >= 120
    tipo = np.where(horas < 3.0, "corta", np.where(fuera & (horas >= 4.0), "anomala", np.where(horas >= 22.0, "larga", "otra")))
    # Ignore gaps >= 96h (DESC month boundaries)
    ok_h = horas < 96.0
    ti = ti[ok_h]
    salto = salto[ok_h]
    tipo = tipo[ok_h]
    larga = tipo == "larga"
    med = float(np.median(np.abs(salto[larga]))) if larga.any() else 0.0
    meses, (d0, d1) = ROLL_CAL[sym]
    in_w = np.isin(ti.month, meses) & (ti.day >= d0) & (ti.day <= d1)
    sosp = in_w & ((tipo == "anomala") | ((tipo == "larga") & (np.abs(salto) >= K_MEDIANA * (med or 1e-12))))
    out: dict[int, float] = {}
    for ts, s_val in zip(ti[sosp], salto[sosp]):
        fe_ts = ts + pd.Timedelta(hours=6)
        fe_i = int(fe_ts.year * 10000 + fe_ts.month * 100 + fe_ts.day)
        if abs(s_val) > abs(out.get(fe_i, 0.0)):
            out[fe_i] = float(s_val)
    return out


def load_nt8_desc(sym: str, vdf: pd.DataFrame, cal: pd.DataFrame) -> dict[str, Any]:
    p = find_input_file(f"{sym}_M1_nonadj_utc.parquet")
    D = pd.read_parquet(p)
    t_utc = pd.DatetimeIndex(D.index if "datetime" not in D else D["datetime"]).astype("datetime64[ns]")
    ok_h = t_utc.asi8 < HOLDOUT_APERTURA_UTC_NS
    D = D.loc[ok_h]
    t_utc = t_utc[ok_h]
    ny = t_utc.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    t_op = ny + pd.Timedelta(hours=6)
    f_all = (t_op.year * 10000 + t_op.month * 100 + t_op.day).to_numpy(np.int64)
    u_f = np.unique(f_all)
    # STRICT A5 DESC FILTER
    desc_dates = sorted(int(x) for x in u_f if a5_bloque(int(x)) == "DESC")
    assert all(x < HOLDOUT_PRIMERA_SESION for x in desc_dates), f"Anti-leakage violation in {sym}"
    keep = np.isin(f_all, desc_dates)
    M = pd.DataFrame({
        "o": D["open"].to_numpy(float)[keep],
        "h": D["high"].to_numpy(float)[keep],
        "l": D["low"].to_numpy(float)[keep],
        "c": D["close"].to_numpy(float)[keep],
        "v": D["volume"].to_numpy(float)[keep],
    }, index=ny[keep]).sort_index()
    f = f_all[keep]
    # Re-extract f after sort_index
    t_op2 = M.index + pd.Timedelta(hours=6)
    f = (t_op2.year * 10000 + t_op2.month * 100 + t_op2.day).to_numpy(np.int64)
    ny_m = (M.index.hour * 60 + M.index.minute).to_numpy(np.int64)
    # Session minute offset from 18:00 NY (0..1379: 18:00->0, 00:00->360, 09:30->930, 16:00->1320, 16:59->1379)
    sm = np.where(ny_m >= 1080, ny_m - 1080, ny_m + 360)

    saltos = detect_rolls_nt8(M, sym)
    df_tmp = pd.DataFrame({"f": f, "sm": sm, "o": M["o"].to_numpy(float), "h": M["h"].to_numpy(float), "l": M["l"].to_numpy(float), "c": M["c"].to_numpy(float)})
    g = df_tmp.groupby("f", sort=True)
    S = pd.DataFrame({"o": g["o"].first(), "h": g["h"].max(), "l": g["l"].min(), "c": g["c"].last(), "n_bars": g["c"].count()})
    rth_bars = df_tmp[(df_tmp["sm"] >= 930) & (df_tmp["sm"] <= 1320)].groupby("f")["c"].count()
    S["n_rth"] = rth_bars.reindex(S.index).fillna(0).astype(int)
    S = S[S["n_rth"] >= 180].sort_index()

    # Back-adjust daily session summary for state features (ATR, SMA20, gaps) and mark empalme
    S["empalme"] = False
    offs = np.zeros(len(S))
    fe_idx = S.index.to_numpy(np.int64)
    for fe_r, sv in saltos.items():
        j = np.searchsorted(fe_idx, int(fe_r))
        if j < len(fe_idx) and fe_idx[j] == int(fe_r):
            offs[:j] += float(sv)
            S.iloc[j, S.columns.get_loc("empalme")] = True
    for col in ("o", "h", "l", "c"):
        S[col + "_adj"] = S[col].to_numpy(float) + offs

    S["fecha"] = fe_idx
    S = S.reset_index(drop=True)
    fe = S["fecha"].to_numpy(np.int64)
    dts = [dt.date(int(x) // 10000, int(x) // 100 % 100, int(x) % 100) for x in fe]
    gaps = np.array([99] + [(dts[i] - dts[i - 1]).days for i in range(1, len(dts))])
    contig = gaps <= 5
    emp = S["empalme"].to_numpy(bool)
    S["contig"] = contig
    S["clean"] = contig & (~emp) & (~np.r_[False, emp[:-1]])
    S["dow"] = np.array([x.weekday() for x in dts], dtype=np.int64)

    # ATR20 on RTH range (consistent with EdgeLab fichas.py) or full TR
    h_a, l_a, c_a, o_a = S["h_adj"].to_numpy(float), S["l_adj"].to_numpy(float), S["c_adj"].to_numpy(float), S["o_adj"].to_numpy(float)
    cp = np.r_[np.nan, c_a[:-1]]
    tr = np.where(contig & np.isfinite(cp), np.maximum(h_a, cp) - np.minimum(l_a, cp), h_a - l_a)
    atr = pd.Series(tr).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
    S["atr"] = atr

    # State features (strictly causal)
    rng_prev = np.r_[np.nan, (h_a - l_a)[:-1]]
    S["prev_red"] = contig & np.isfinite(cp) & (cp < np.r_[np.nan, o_a[:-1]])
    prev_ibs = np.r_[np.nan, (c_a[:-1] - l_a[:-1]) / np.maximum(h_a[:-1] - l_a[:-1], 1e-9)]
    S["prev_ibs"] = np.where(contig, prev_ibs, np.nan)
    nr7 = np.zeros(len(S), dtype=bool)
    for i in range(7, len(S)):
        if contig[i] and all(contig[i - 5:i + 1]):
            prev7 = (h_a - l_a)[i - 7:i]
            if prev7[-1] <= np.min(prev7):
                nr7[i] = True
    S["nr7"] = nr7
    S["prev_rng_small"] = contig & np.isfinite(atr) & (rng_prev < 0.80 * atr)
    sma20 = pd.Series(c_a).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
    S["above_sma20"] = contig & np.isfinite(cp) & np.isfinite(sma20) & (cp > sma20)
    S["below_sma20"] = contig & np.isfinite(cp) & np.isfinite(sma20) & (cp < sma20)
    attach_causal_cboe_cal(S, vdf, cal)

    # Dense [N_days, 1380] session matrices (session minute 0..1379, raw non-adjusted within-day prices exact!)
    f_to_row = {int(fv): idx for idx, fv in enumerate(fe)}
    rows = np.array([f_to_row.get(int(fv), -1) for fv in f], dtype=np.int64)
    ok_r = (rows >= 0) & (sm >= 0) & (sm < 1380)
    rows = rows[ok_r]
    cols = sm[ok_r]
    n_days = len(fe)
    shape = (n_days, 1380)
    O = np.full(shape, np.nan)
    H = np.full(shape, np.nan)
    L = np.full(shape, np.nan)
    C = np.full(shape, np.nan)
    V = np.full(shape, np.nan)
    O[rows, cols] = M["o"].to_numpy(float)[ok_r]
    H[rows, cols] = M["h"].to_numpy(float)[ok_r]
    L[rows, cols] = M["l"].to_numpy(float)[ok_r]
    C[rows, cols] = M["c"].to_numpy(float)[ok_r]
    V[rows, cols] = M["v"].to_numpy(float)[ok_r]

    # Globex overnight return (18:05..09:25) strictly causal before RTH 09:30!
    p_ov0 = np.full(n_days, np.nan)
    p_ov1 = np.full(n_days, np.nan)
    for i in range(n_days):
        for m in range(5, 35):
            if np.isfinite(O[i, m]):
                p_ov0[i] = O[i, m]
                break
        for m in range(925, 895, -1):
            if np.isfinite(C[i, m]):
                p_ov1[i] = C[i, m]
                break
    S["ov_r"] = np.where(np.isfinite(p_ov0) & np.isfinite(p_ov1) & np.isfinite(atr) & (atr > 0), (p_ov1 - p_ov0) / atr, np.nan)

    print(f"[{sym}] Loaded DESC days={n_days}, range={int(fe[0])}..{int(fe[-1])}, empalmes={int(emp.sum())}")
    return dict(sym=sym, is_dk=False, S=S, O=O, H=H, L=L, C=C, V=V, costs=FUT_COSTS[sym])


# --- STATISTICAL & PROP EVALUATION ENGINE ---
def bh_fdr(ps: list[float], q: float = 0.10) -> list[float]:
    k = len(ps)
    if k == 0:
        return []
    p = np.clip(np.asarray(ps, dtype=float), 0.0, 1.0)
    ord_i = np.argsort(p, kind="mergesort")
    p_ord = p[ord_i]
    ranks = np.arange(1, k + 1, dtype=float)
    q_ord = np.minimum.accumulate(np.clip((k * p_ord) / ranks, 0.0, 1.0)[::-1])[::-1]
    qv = np.empty_like(q_ord)
    qv[ord_i] = q_ord
    return qv.tolist()


def eval_series(
    combo_id: str,
    family: str,
    market: str,
    meta: dict[str, Any],
    fechas: np.ndarray,
    gross_all: np.ndarray,
    net_all: np.ndarray,
    adv_all: np.ndarray,
    cost_all: np.ndarray,
    stopped_all: np.ndarray,
    state_mask: np.ndarray,
    season_mask: np.ndarray,
    placebo_3w_mask: np.ndarray,
    all_months: np.ndarray,
    seed: int = 20261221,
) -> dict[str, Any]:
    """Compute full statistical + prop + 3w-placebo + weekday-preserving circular-placebo metrics."""
    ok_val = np.isfinite(net_all)
    act = ok_val & state_mask & season_mask
    n_ops = int(act.sum())
    if n_ops < 20:
        return {
            "id": combo_id, "family": family, "market": market, "meta": meta,
            "ops": n_ops, "status": "FEW_OPS"
        }

    r_net = net_all[act]
    r_gross = gross_all[act]
    r_adv = adv_all[act]
    r_cost = cost_all[act]
    f_act = fechas[act]
    st_act = stopped_all[act]

    # Monthly series across ALL DESC months of this market
    m_all_idx = fechas // 100
    m_act = f_act // 100
    m_s = pd.Series(r_net).groupby(m_act).sum().reindex(all_months).fillna(0.0).to_numpy(float)
    n_m = len(all_months)
    m_std = float(m_s.std(ddof=1))
    sharpe = float(m_s.mean() / m_std * math.sqrt(12.0)) if m_std > 0 else 0.0

    # Sharpe ex-top-3 months (no3)
    if n_m > 6:
        m_no3 = np.sort(m_s)[:-3]
        sd_no3 = float(m_no3.std(ddof=1))
        sharpe_no3 = float(m_no3.mean() / sd_no3 * math.sqrt(12.0)) if sd_no3 > 0 else 0.0
        r_mes_no3 = float(m_no3.mean())
    else:
        sharpe_no3 = 0.0
        r_mes_no3 = 0.0

    # 2022-2026 recent regime within DESC
    rec_mask = f_act >= 20220101
    n_rec = int(rec_mask.sum())
    net_rec = float(r_net[rec_mask].mean()) if n_rec >= 5 else float("nan")
    m_rec_months = all_months[all_months >= 202201]
    if len(m_rec_months) >= 6 and n_rec >= 5:
        m_rec = pd.Series(r_net[rec_mask]).groupby(m_act[rec_mask]).sum().reindex(m_rec_months).fillna(0.0).to_numpy(float)
        sd_rec = float(m_rec.std(ddof=1))
        sharpe_rec = float(m_rec.mean() / sd_rec * math.sqrt(12.0)) if sd_rec > 0 else 0.0
    else:
        sharpe_rec = float("nan")

    # Bootstrap p-value on monthly series
    rng = np.random.default_rng(seed)
    if m_std > 0:
        b = rng.choice(m_s - m_s.mean(), size=(5000, n_m)).mean(1)
        p_boot = float((b >= m_s.mean()).mean())
    else:
        p_boot = 1.0

    # 3-week shifted calendar placebo (+21 calendar days, exact same state_mask & execution!)
    pl3_act = ok_val & state_mask & placebo_3w_mask
    n_pl3 = int(pl3_act.sum())
    pl3_net = float(net_all[pl3_act].mean()) if n_pl3 >= 10 else float("nan")
    # Non-season comparison (all other days matching state_mask)
    non_act = ok_val & state_mask & (~season_mask)
    non_net = float(net_all[non_act].mean()) if int(non_act.sum()) >= 10 else float("nan")

    # Weekday-preserving circular placebo: shift season_mask by random multiples of 5 trading days
    # so Mon stays Mon, Tue stays Tue, state_mask stays aligned to real market days!
    obs_mean = float(r_net.mean())
    n_days = len(fechas)
    max_w = max((n_days - 20) // 5, 2)
    shifts = rng.integers(3, max_w, size=400) * 5
    base_ok = ok_val & state_mask
    net_z = np.where(base_ok, net_all, 0.0)
    cnt_ge = 0
    for sh in shifts:
        sm_rot = np.roll(season_mask, int(sh)) & base_ok
        c_s = int(sm_rot.sum())
        if c_s >= 10:
            pl_m = float(net_z[sm_rot].sum() / c_s)
        else:
            pl_m = -999.0
        if pl_m >= obs_mean:
            cnt_ge += 1
    p_placebo_circ = float((1 + cnt_ge) / (len(shifts) + 1))

    # Also exact +21d placebo bootstrap p-value (difference obs - pl3)
    if n_pl3 >= 10:
        r_pl3 = net_all[pl3_act]
        diff_obs = obs_mean - float(r_pl3.mean())
        # Two-sample Welch t-stat approximation -> one-sided p
        se_d = math.sqrt(float(r_net.var(ddof=1)) / n_ops + float(r_pl3.var(ddof=1)) / n_pl3)
        if se_d > 0:
            z_3w = diff_obs / se_d
            p_placebo_3w = float(0.5 * math.erfc(z_3w / math.sqrt(2.0)))
        else:
            p_placebo_3w = 1.0
    else:
        p_placebo_3w = 1.0

    # Prop metrics
    eq = np.cumsum(r_net)
    peak = np.maximum.accumulate(np.r_[0.0, eq])[1:]
    mdd_r = float(np.max(peak - eq))
    worst_day_r = float(np.min(r_net))
    worst_month_r = float(np.min(m_s))
    yr_s = pd.Series(r_net).groupby(f_act // 10000).sum()
    pct_pos_yr = float((yr_s > 0).mean()) if len(yr_s) else 0.0

    return {
        "id": combo_id,
        "family": family,
        "market": market,
        "meta": meta,
        "status": "OK",
        "ops": n_ops,
        "n_months": n_m,
        "ops_mes": round(n_ops / n_m, 2),
        "gross_R": round(float(r_gross.mean()), 4),
        "cost_R": round(float(r_cost.mean()), 4),
        "net_R": round(obs_mean, 4),
        "net_adv_R": round(float(r_adv.mean()), 4),
        "R_mes": round(float(m_s.mean()), 4),
        "sharpe": round(sharpe, 3),
        "sharpe_no3": round(sharpe_no3, 3),
        "R_mes_no3": round(r_mes_no3, 4),
        "n_2022_2026": n_rec,
        "net_2022_2026": None if not np.isfinite(net_rec) else round(net_rec, 4),
        "sharpe_2022_2026": None if not np.isfinite(sharpe_rec) else round(sharpe_rec, 3),
        "pl3w_R": None if not np.isfinite(pl3_net) else round(pl3_net, 4),
        "non_season_R": None if not np.isfinite(non_net) else round(non_net, 4),
        "p_boot": round(p_boot, 4),
        "p_placebo_3w": round(p_placebo_3w, 4),
        "p_placebo_circ": round(p_placebo_circ, 4),
        "worst_day_R": round(worst_day_r, 3),
        "worst_month_R": round(worst_month_r, 3),
        "mdd_R": round(mdd_r, 3),
        "win_rate": round(float((r_net > 0).mean()), 3),
        "stop_rate": round(float(st_act.mean()), 3),
        "pos_years": f"{int((yr_s > 0).sum())}/{len(yr_s)}",
        "pct_pos_years": round(pct_pos_yr, 3),
    }


def make_dow_mask(dow: np.ndarray, key: str) -> np.ndarray:
    if key == "ALL":
        return np.ones(len(dow), dtype=bool)
    if key == "Mon":
        return dow == 0
    if key == "Tue":
        return dow == 1
    if key == "Fri":
        return dow == 4
    if key == "MonTue":
        return (dow == 0) | (dow == 1)
    if key == "TueFri":
        return (dow == 1) | (dow == 4)
    if key == "MonTueFri":
        return (dow == 0) | (dow == 1) | (dow == 4)
    if key == "exWed":
        return dow != 2
    if key == "exWedThu":
        return (dow != 2) & (dow != 3)
    raise ValueError(key)


def make_state_mask(S: pd.DataFrame, key: str) -> np.ndarray:
    n = len(S)
    if key == "NONE":
        return np.ones(n, dtype=bool)
    if key == "prev_red":
        return S["prev_red"].to_numpy(bool)
    if key == "prev_ibs_30":
        v = S["prev_ibs"].to_numpy(float)
        return np.isfinite(v) & (v < 0.30)
    if key == "prev_ibs_50":
        v = S["prev_ibs"].to_numpy(float)
        return np.isfinite(v) & (v < 0.50)
    if key == "nr7":
        return S["nr7"].to_numpy(bool)
    if key == "rng_small":
        return S["prev_rng_small"].to_numpy(bool)
    if key == "gap_dn":
        g = S["gap_r"].to_numpy(float)
        return np.isfinite(g) & (g < -0.15)
    if key == "gap_up":
        g = S["gap_r"].to_numpy(float)
        return np.isfinite(g) & (g > 0.15)
    if key == "vix_calm":
        return np.isfinite(S["vix"]) & np.isfinite(S["vix_sma20"]) & (S["vix"] < S["vix_sma20"])
    if key == "vix_high":
        return np.isfinite(S["vix"]) & np.isfinite(S["vix_sma20"]) & (S["vix"] > S["vix_sma20"])
    if key == "vix_down":
        return np.isfinite(S["vix_chg"]) & (S["vix_chg"] < 0.0)
    if key == "vix_contango":
        return np.isfinite(S["vix9d"]) & np.isfinite(S["vix"]) & (S["vix9d"] < S["vix"])
    if key == "vix_inv":
        return np.isfinite(S["vix9d"]) & np.isfinite(S["vix"]) & (S["vix9d"] > S["vix"])
    if key == "rvx_calm":
        return np.isfinite(S["rvx"]) & np.isfinite(S["rvx_sma20"]) & (S["rvx"] < S["rvx_sma20"])
    if key == "above_sma20":
        return S["above_sma20"].to_numpy(bool)
    if key == "below_sma20":
        return S["below_sma20"].to_numpy(bool)
    if key == "ex_fomc":
        return ~S["is_fomc"].to_numpy(bool)
    if key == "ex_opex":
        return ~S["is_opex"].to_numpy(bool)
    if key == "eu_am_dn":
        r = S["eu_am_r"].to_numpy(float)
        return np.isfinite(r) & (r < 0.0)
    if key == "eu_am_up":
        r = S["eu_am_r"].to_numpy(float)
        return np.isfinite(r) & (r > 0.0)
    if key == "eu_am_dn25":
        r = S["eu_am_r"].to_numpy(float)
        return np.isfinite(r) & (r < -0.25)
    if key == "eu_am_up25":
        r = S["eu_am_r"].to_numpy(float)
        return np.isfinite(r) & (r > 0.25)
    if key == "ov_dn":
        r = S["ov_r"].to_numpy(float)
        return np.isfinite(r) & (r < 0.0)
    if key == "ov_up":
        r = S["ov_r"].to_numpy(float)
        return np.isfinite(r) & (r > 0.0)
    if key == "ov_dn25":
        r = S["ov_r"].to_numpy(float)
        return np.isfinite(r) & (r < -0.25)
    if key == "ov_up25":
        r = S["ov_r"].to_numpy(float)
        return np.isfinite(r) & (r > 0.25)
    raise ValueError(f"Unknown state key: {key}")


def combine_basket(
    combo_id: str,
    family: str,
    market_label: str,
    meta: dict[str, Any],
    items: list[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]],
) -> dict[str, Any]:
    """Equal-risk daily basket across multiple markets (1 R split across active markets on each day)."""
    all_dates = sorted({int(f) for it in items for f in it[0]})
    fe = np.array(all_dates, dtype=np.int64)
    n_d = len(fe)
    f_map = {int(f): i for i, f in enumerate(fe)}
    n_m = len(items)

    G = np.full((n_d, n_m), np.nan)
    N = np.full((n_d, n_m), np.nan)
    A = np.full((n_d, n_m), np.nan)
    C = np.full((n_d, n_m), np.nan)
    ST = np.zeros((n_d, n_m), dtype=bool)
    SM = np.zeros((n_d, n_m), dtype=bool)
    SE = np.zeros((n_d, n_m), dtype=bool)
    PL = np.zeros((n_d, n_m), dtype=bool)

    for j, (f_i, g_i, n_i, a_i, c_i, st_i, sm_i, se_i, pl_i) in enumerate(items):
        idx = np.array([f_map[int(fv)] for fv in f_i], dtype=np.int64)
        G[idx, j] = g_i
        N[idx, j] = n_i
        A[idx, j] = a_i
        C[idx, j] = c_i
        ST[idx, j] = st_i
        SM[idx, j] = sm_i
        SE[idx, j] = se_i
        PL[idx, j] = pl_i

    # For each day, average across markets where valid & state_mask holds
    valid_m = np.isfinite(N) & SM
    cnt = valid_m.sum(axis=1)
    has_day = cnt > 0
    gross_b = np.where(has_day, np.nansum(np.where(valid_m, G, 0.0), axis=1) / np.maximum(cnt, 1), np.nan)
    net_b = np.where(has_day, np.nansum(np.where(valid_m, N, 0.0), axis=1) / np.maximum(cnt, 1), np.nan)
    adv_b = np.where(has_day, np.nansum(np.where(valid_m, A, 0.0), axis=1) / np.maximum(cnt, 1), np.nan)
    cost_b = np.where(has_day, np.nansum(np.where(valid_m, C, 0.0), axis=1) / np.maximum(cnt, 1), np.nan)
    st_b = (ST & valid_m).any(axis=1)
    se_b = SE.any(axis=1)
    pl_b = PL.any(axis=1)
    all_months = np.unique(fe // 100)
    res = eval_series(
        combo_id, family, market_label, meta, fe,
        gross_b, net_b, adv_b, cost_b, st_b,
        has_day, se_b, pl_b, all_months
    )
    # Also attach per-market positive count
    mkt_pos = 0
    for j in range(n_m):
        act_j = np.isfinite(N[:, j]) & SM[:, j] & SE[:, j]
        if act_j.sum() >= 10 and float(N[act_j, j].mean()) > 0:
            mkt_pos += 1
    res["markets_pos"] = f"{mkt_pos}/{n_m}"
    return res


def main() -> None:
    t0 = time.perf_counter()
    print(f"=== {FAMILIA} | {PREREGISTRO} | HOLDOUT_PRIMERA_SESION={HOLDOUT_PRIMERA_SESION} ===")
    vdf, cal = load_cboe_calendar()

    # Load DEUIDXEUR + US5 Futures (strictly DESC)
    deu = load_deuidxeur_desc(vdf, cal)
    futs: dict[str, dict[str, Any]] = {}
    for sym in ("RTY", "ES", "NQ", "YM", "EMD"):
        futs[sym] = load_nt8_desc(sym, vdf, cal)

    results: list[dict[str, Any]] = []

    # Precompute season masks per market
    def get_season_masks(fe: np.ndarray) -> dict[str, tuple[np.ndarray, np.ndarray]]:
        out = {}
        specs = {
            "10_45": (10, 45, False),
            "10_24": (10, 24, False),
            "10_25": (10, 25, False),
            "15_35": (15, 35, False),
            "25_45": (25, 45, False),
            "ex25_31": (10, 45, True),
        }
        for k, (a, b, ex) in specs.items():
            out[k] = (
                season_mask_dates(fe, a, b, shift_days=0, ex_25_31=ex),
                season_mask_dates(fe, a, b, shift_days=21, ex_25_31=ex),
            )
        return out

    # =========================================================================
    # BLOCK A: DEUIDXEUR (REAL BID/ASK, BERLIN TIME, 100% FLAT DAILY)
    # =========================================================================
    S_d = deu["S"]
    fe_d = S_d["fecha"].to_numpy(np.int64)
    u_d = S_d["atr"].to_numpy(float)
    val_d = np.isfinite(u_d) & (u_d > 0)
    dow_d = S_d["dow"].to_numpy(np.int64)
    months_d = np.unique(fe_d[val_d] // 100)
    sm_d = get_season_masks(fe_d)

    deu_windows = {
        "0800_2155": (480, 1315),
        "0900_2155": (540, 1315),
        "0900_1725": (540, 1045),
        "0900_1200": (540, 720),
        "1430_2155": (870, 1315),
        "1530_2155": (930, 1315),
        "1530_1725": (930, 1045),
        "1730_2155": (1050, 1315),
    }

    # Cache simple window runs on DEU
    deu_sim_cache: dict[tuple[str, float], tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = {}
    for wname, (i0, i1) in deu_windows.items():
        for st in (0.0, 1.0, 1.5):
            deu_sim_cache[(wname, st)] = sim_window_simple_dk(
                deu["AO"], deu["BO"], deu["BH"], deu["BL"], deu["BC"],
                deu["MO"], deu["MC"], u_d, val_d, i0, i1, 15, st
            )

    # F1: DEU Time Windows x Stops (24 combos)
    for wname in deu_windows:
        for st in (0.0, 1.0, 1.5):
            g, n, a, c, stp = deu_sim_cache[(wname, st)]
            cid = f"DEU_F1_{wname}_S{int(st*10):02d}"
            results.append(eval_series(
                cid, "F1_WINDOW", "DEUIDXEUR", {"win": wname, "stop": st, "dow": "ALL", "sub": "10_45", "state": "NONE"},
                fe_d, g, n, a, c, stp, np.ones(len(fe_d), bool), sm_d["10_45"][0], sm_d["10_45"][1], months_d
            ))

    # F2: DEU Day-of-Week Cycle (42 combos)
    for wname in ("0800_2155", "0900_2155", "1530_2155", "0900_1725"):
        for st in (1.5, 1.0) if wname in ("0800_2155", "1530_2155") else (1.5,):
            g, n, a, c, stp = deu_sim_cache[(wname, st)]
            for dk in ("MonTue", "Tue", "TueFri", "MonTueFri", "Fri", "exWed", "exWedThu"):
                cid = f"DEU_F2_{wname}_S{int(st*10):02d}_{dk}"
                results.append(eval_series(
                    cid, "F2_DOW", "DEUIDXEUR", {"win": wname, "stop": st, "dow": dk, "sub": "10_45", "state": "NONE"},
                    fe_d, g, n, a, c, stp, make_dow_mask(dow_d, dk), sm_d["10_45"][0], sm_d["10_45"][1], months_d
                ))

    # F3: DEU Sub-Season Windows (15 combos)
    for wname in ("0800_2155", "1530_2155", "0900_1725"):
        g, n, a, c, stp = deu_sim_cache[(wname, 1.5)]
        for sk in ("10_24", "10_25", "15_35", "25_45", "ex25_31"):
            cid = f"DEU_F3_{wname}_SUB_{sk}"
            results.append(eval_series(
                cid, "F3_SUBSEASON", "DEUIDXEUR", {"win": wname, "stop": 1.5, "dow": "ALL", "sub": sk, "state": "NONE"},
                fe_d, g, n, a, c, stp, np.ones(len(fe_d), bool), sm_d[sk][0], sm_d[sk][1], months_d
            ))

    # F4: DEU State Filters (45 combos)
    deu_states = (
        "prev_red", "prev_ibs_30", "prev_ibs_50", "nr7", "rng_small",
        "gap_dn", "gap_up", "vix_calm", "vix_high", "vix_down",
        "vix_contango", "vix_inv", "above_sma20", "below_sma20", "ex_fomc"
    )
    for wname in ("0800_2155", "1530_2155", "0900_1725"):
        g, n, a, c, stp = deu_sim_cache[(wname, 1.5)]
        for stk in deu_states:
            cid = f"DEU_F4_{wname}_{stk}"
            results.append(eval_series(
                cid, "F4_STATE", "DEUIDXEUR", {"win": wname, "stop": 1.5, "dow": "ALL", "sub": "10_45", "state": stk},
                fe_d, g, n, a, c, stp, make_state_mask(S_d, stk), sm_d["10_45"][0], sm_d["10_45"][1], months_d
            ))

    # F6: DEU Intra-Session Momentum / Dip Confirmation -> 15:30-21:55 (12 combos)
    for st in (0.0, 1.0, 1.5):
        g, n, a, c, stp = deu_sim_cache[("1530_2155", st)]
        for stk in ("eu_am_dn", "eu_am_up", "eu_am_dn25", "eu_am_up25"):
            cid = f"DEU_F6_1530_2155_S{int(st*10):02d}_{stk}"
            results.append(eval_series(
                cid, "F6_INTRACONF", "DEUIDXEUR", {"win": "1530_2155", "stop": st, "state": stk},
                fe_d, g, n, a, c, stp, make_state_mask(S_d, stk), sm_d["10_45"][0], sm_d["10_45"][1], months_d
            ))

    # F5: DEU Causal Intraday Triggers (disparadores.py) with REAL BID/ASK! (30 combos)
    deu_trig_specs = [
        ("retroceso_025", 1.0, False, 0.0, 1, 0),
        ("retroceso_025", 0.0, True, 0.0, 2, 15),
        ("retroceso_040", 1.0, False, 0.0, 1, 0),
        ("giro_025", 1.0, False, 0.0, 1, 0),
        ("giro_025", 0.0, True, 0.0, 2, 15),
        ("barrida_120", 1.0, False, 0.0, 1, 0),
        ("barrida_120", 0.0, True, 0.0, 2, 15),
        ("falla_rango_30", 1.0, False, 0.0, 1, 0),
        ("falla_rango_30", 0.0, True, 0.0, 2, 15),
        ("ruptura_30", 1.0, False, 0.0, 1, 0),
        ("vwap_reclamo", 1.0, False, 0.0, 1, 0),
        ("vwap_toque_025", 1.0, False, 0.0, 1, 0),
        ("inmediata", 0.75, False, 0.0, 2, 15),
        ("inmediata", 1.0, False, 0.0, 2, 15),
        ("inmediata", 0.75, False, 2.0, 3, 15),
    ]
    for wname, (i0, i1, hasta) in [("0800_2155", (480, 1315, 1140)), ("1530_2155", (930, 1315, 1230))]:
        trig_cache: dict[str, tuple[np.ndarray, np.ndarray]] = {}
        for tname, st_a, est, obj, tope, cool in deu_trig_specs:
            if tname not in trig_cache:
                trig_cache[tname] = build_trigger(tname, deu["MO"], deu["MH"], deu["ML"], deu["MC"], deu["V"], u_d, i0)
            D_m, S_m = trig_cache[tname]
            g, n, a, c, stp = sim_trigger_dk(
                np.ascontiguousarray(D_m), np.ascontiguousarray(S_m),
                deu["AO"], deu["BO"], deu["BH"], deu["BL"], deu["BC"], deu["MO"], deu["MC"],
                u_d, val_d, i0, hasta, i1, 15, st_a, est, obj, tope, cool
            )
            tag = f"{'EST' if est else f'S{int(st_a*100):03d}'}_TP{int(obj)}_R{tope}"
            cid = f"DEU_F5_{wname}_{tname}_{tag}"
            results.append(eval_series(
                cid, "F5_TRIGGER", "DEUIDXEUR",
                {"win": wname, "trigger": tname, "stop": "est" if est else st_a, "tp": obj, "tope": tope},
                fe_d, g, n, a, c, stp, np.ones(len(fe_d), bool), sm_d["10_45"][0], sm_d["10_45"][1], months_d
            ))
    print(f"Block A (DEUIDXEUR) complete: {len(results)} combos ({time.perf_counter()-t0:.1f}s)")

    # =========================================================================
    # BLOCK B: US FUTURES (RTY, ES, NQ, YM, EMD + US5 BASKET, 100% FLAT DAILY)
    # =========================================================================
    fut_windows = {
        "FULL_1805_1635": (5, 1355),
        "GLOBEX_1805_0925": (5, 925),
        "ASIA_1805_0300": (5, 540),
        "EU_0300_0925": (540, 925),
        "RTH_0930_1555": (930, 1315),
        "PM_1330_1555": (1170, 1315),
    }

    fut_sim_cache: dict[tuple[str, str, float], tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = {}
    fut_sm_cache: dict[str, dict[str, tuple[np.ndarray, np.ndarray]]] = {}
    fut_months: dict[str, np.ndarray] = {}

    for sym, fd in futs.items():
        S_f = fd["S"]
        fe_f = S_f["fecha"].to_numpy(np.int64)
        u_f = S_f["atr"].to_numpy(float)
        val_f = S_f["clean"].to_numpy(bool) & np.isfinite(u_f) & (u_f > 0)
        fut_sm_cache[sym] = get_season_masks(fe_f)
        fut_months[sym] = np.unique(fe_f[val_f] // 100)
        cb, ca = fd["costs"]
        for wname, (i0, i1) in fut_windows.items():
            for st in (0.0, 1.0, 1.5):
                fut_sim_cache[(sym, wname, st)] = sim_window_simple_fut(
                    fd["O"], fd["H"], fd["L"], fd["C"], u_f, val_f, i0, i1, 15, st, cb, ca
                )

    us_syms = ("RTY", "ES", "NQ", "YM", "EMD")

    def eval_us5_basket(cid: str, family: str, meta: dict[str, Any], wname: str, st: float, dow_k: str = "ALL", sub_k: str = "10_45", state_k: str = "NONE", syms: tuple[str, ...] = us_syms, label: str = "US5") -> dict[str, Any]:
        items = []
        for s in syms:
            S_f = futs[s]["S"]
            fe_f = S_f["fecha"].to_numpy(np.int64)
            g, n, a, c, stp = fut_sim_cache[(s, wname, st)]
            m_st = make_dow_mask(S_f["dow"].to_numpy(np.int64), dow_k) & make_state_mask(S_f, state_k)
            se, pl = fut_sm_cache[s][sub_k]
            items.append((fe_f, g, n, a, c, stp, m_st, se, pl))
        return combine_basket(cid, family, label, meta, items)

    # F1: US Windows x Markets + US5 Basket (48 combos)
    for wname in fut_windows:
        for sym in us_syms:
            S_f = futs[sym]["S"]
            fe_f = S_f["fecha"].to_numpy(np.int64)
            g, n, a, c, stp = fut_sim_cache[(sym, wname, 1.5)]
            results.append(eval_series(
                f"{sym}_F1_{wname}_S15", "F1_WINDOW", sym, {"win": wname, "stop": 1.5},
                fe_f, g, n, a, c, stp, np.ones(len(fe_f), bool), fut_sm_cache[sym]["10_45"][0], fut_sm_cache[sym]["10_45"][1], fut_months[sym]
            ))
        for st in (0.0, 1.0, 1.5):
            results.append(eval_us5_basket(
                f"US5_F1_{wname}_S{int(st*10):02d}", "F1_WINDOW", {"win": wname, "stop": st}, wname, st
            ))

    # F2: US Day-of-Week Cycle (MonTue, Mon, Tue, MonTueFri, exWed, exWedThu) on RTY, ES, NQ, YM, US5 (54 combos)
    for wname in ("FULL_1805_1635", "GLOBEX_1805_0925", "RTH_0930_1555"):
        for dk in ("MonTue", "Mon", "Tue", "MonTueFri", "exWed", "exWedThu"):
            # US5 basket
            results.append(eval_us5_basket(
                f"US5_F2_{wname}_{dk}", "F2_DOW", {"win": wname, "stop": 1.5, "dow": dk}, wname, 1.5, dow_k=dk
            ))
            # Individual RTY and NQ (key targets)
            for sym in ("RTY", "NQ"):
                S_f = futs[sym]["S"]
                fe_f = S_f["fecha"].to_numpy(np.int64)
                g, n, a, c, stp = fut_sim_cache[(sym, wname, 1.5)]
                results.append(eval_series(
                    f"{sym}_F2_{wname}_{dk}", "F2_DOW", sym, {"win": wname, "stop": 1.5, "dow": dk},
                    fe_f, g, n, a, c, stp, make_dow_mask(S_f["dow"].to_numpy(np.int64), dk),
                    fut_sm_cache[sym]["10_45"][0], fut_sm_cache[sym]["10_45"][1], fut_months[sym]
                ))

    # F3: US Sub-Season Windows on US5 & RTY (24 combos)
    for wname in ("FULL_1805_1635", "GLOBEX_1805_0925", "RTH_0930_1555"):
        for sk in ("10_24", "10_25", "15_35", "25_45"):
            results.append(eval_us5_basket(
                f"US5_F3_{wname}_SUB_{sk}", "F3_SUBSEASON", {"win": wname, "stop": 1.5, "sub": sk}, wname, 1.5, sub_k=sk
            ))
            S_f = futs["RTY"]["S"]
            fe_f = S_f["fecha"].to_numpy(np.int64)
            g, n, a, c, stp = fut_sim_cache[("RTY", wname, 1.5)]
            results.append(eval_series(
                f"RTY_F3_{wname}_SUB_{sk}", "F3_SUBSEASON", "RTY", {"win": wname, "stop": 1.5, "sub": sk},
                fe_f, g, n, a, c, stp, np.ones(len(fe_f), bool),
                fut_sm_cache["RTY"][sk][0], fut_sm_cache["RTY"][sk][1], fut_months["RTY"]
            ))

    # F4: US State Filters on US5 & RTY (56 combos)
    us_states = (
        "prev_red", "prev_ibs_30", "prev_ibs_50", "nr7", "rng_small",
        "vix_calm", "vix_high", "vix_down", "vix_contango", "vix_inv",
        "rvx_calm", "above_sma20", "below_sma20", "ex_fomc"
    )
    for wname in ("FULL_1805_1635", "GLOBEX_1805_0925"):
        for stk in us_states:
            results.append(eval_us5_basket(
                f"US5_F4_{wname}_{stk}", "F4_STATE", {"win": wname, "stop": 1.5, "state": stk}, wname, 1.5, state_k=stk
            ))
            S_f = futs["RTY"]["S"]
            fe_f = S_f["fecha"].to_numpy(np.int64)
            g, n, a, c, stp = fut_sim_cache[("RTY", wname, 1.5)]
            results.append(eval_series(
                f"RTY_F4_{wname}_{stk}", "F4_STATE", "RTY", {"win": wname, "stop": 1.5, "state": stk},
                fe_f, g, n, a, c, stp, make_state_mask(S_f, stk),
                fut_sm_cache["RTY"]["10_45"][0], fut_sm_cache["RTY"]["10_45"][1], fut_months["RTY"]
            ))

    # F6: US Overnight -> RTH Intra-session confirmation (12 combos)
    for stk in ("ov_dn", "ov_up", "ov_dn25", "ov_up25"):
        results.append(eval_us5_basket(
            f"US5_F6_RTH_{stk}", "F6_INTRACONF", {"win": "RTH_0930_1555", "stop": 1.0, "state": stk}, "RTH_0930_1555", 1.0, state_k=stk
        ))
        for sym in ("RTY", "ES"):
            S_f = futs[sym]["S"]
            fe_f = S_f["fecha"].to_numpy(np.int64)
            g, n, a, c, stp = fut_sim_cache[(sym, "RTH_0930_1555", 1.0)]
            results.append(eval_series(
                f"{sym}_F6_RTH_{stk}", "F6_INTRACONF", sym, {"win": "RTH_0930_1555", "stop": 1.0, "state": stk},
                fe_f, g, n, a, c, stp, make_state_mask(S_f, stk),
                fut_sm_cache[sym]["10_45"][0], fut_sm_cache[sym]["10_45"][1], fut_months[sym]
            ))

    # F5: US Causal Intraday Triggers (disparadores.py) on US5 & RTY (36 combos)
    us_trig_specs = [
        ("retroceso_025", 1.0, False, 0.0, 1, 0),
        ("retroceso_040", 1.0, False, 0.0, 1, 0),
        ("giro_025", 1.0, False, 0.0, 1, 0),
        ("giro_025", 0.0, True, 0.0, 2, 15),
        ("barrida_120", 1.0, False, 0.0, 1, 0),
        ("barrida_120", 0.0, True, 0.0, 2, 15),
        ("falla_rango_30", 1.0, False, 0.0, 1, 0),
        ("ruptura_30", 1.0, False, 0.0, 1, 0),
        ("vwap_reclamo", 1.0, False, 0.0, 1, 0),
        ("vwap_toque_025", 1.0, False, 0.0, 1, 0),
        ("inmediata", 0.75, False, 0.0, 2, 15),
        ("inmediata", 1.0, False, 2.0, 2, 15),
    ]
    for wname, (i0, i1, hasta) in [("RTH_0930_1555", (930, 1315, 1260)), ("FULL_1805_1635", (5, 1355, 1200))]:
        # Build triggers per symbol
        sym_trig_res: dict[tuple[str, int], tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = {}
        for sym in us_syms:
            fd = futs[sym]
            S_f = fd["S"]
            u_f = S_f["atr"].to_numpy(float)
            val_f = S_f["clean"].to_numpy(bool) & np.isfinite(u_f) & (u_f > 0)
            cb, ca = fd["costs"]
            t_cache: dict[str, tuple[np.ndarray, np.ndarray]] = {}
            for ti, (tname, st_a, est, obj, tope, cool) in enumerate(us_trig_specs):
                if tname not in t_cache:
                    t_cache[tname] = build_trigger(tname, fd["O"], fd["H"], fd["L"], fd["C"], fd["V"], u_f, i0)
                D_m, S_m = t_cache[tname]
                sym_trig_res[(sym, ti)] = sim_trigger_fut(
                    np.ascontiguousarray(D_m), np.ascontiguousarray(S_m),
                    fd["O"], fd["H"], fd["L"], fd["C"], u_f, val_f,
                    i0, hasta, i1, 15, st_a, est, obj, tope, cool, cb, ca
                )
        for ti, (tname, st_a, est, obj, tope, cool) in enumerate(us_trig_specs):
            tag = f"{'EST' if est else f'S{int(st_a*100):03d}'}_TP{int(obj)}_R{tope}"
            # US5 basket
            b_items = []
            for sym in us_syms:
                fe_f = futs[sym]["S"]["fecha"].to_numpy(np.int64)
                g, n, a, c, stp = sym_trig_res[(sym, ti)]
                se, pl = fut_sm_cache[sym]["10_45"]
                b_items.append((fe_f, g, n, a, c, stp, np.ones(len(fe_f), bool), se, pl))
            results.append(combine_basket(
                f"US5_F5_{wname}_{tname}_{tag}", "F5_TRIGGER", "US5",
                {"win": wname, "trigger": tname, "stop": "est" if est else st_a, "tp": obj, "tope": tope}, b_items
            ))
            # RTY solo for RTH triggers
            if wname == "RTH_0930_1555":
                fe_r = futs["RTY"]["S"]["fecha"].to_numpy(np.int64)
                g, n, a, c, stp = sym_trig_res[("RTY", ti)]
                se, pl = fut_sm_cache["RTY"]["10_45"]
                results.append(eval_series(
                    f"RTY_F5_{wname}_{tname}_{tag}", "F5_TRIGGER", "RTY",
                    {"win": wname, "trigger": tname, "stop": "est" if est else st_a, "tp": obj, "tope": tope},
                    fe_r, g, n, a, c, stp, np.ones(len(fe_r), bool), se, pl, fut_months["RTY"]
                ))

    # =========================================================================
    # BLOCK C: CROSS-REGION BASKETS (DEUIDXEUR + US FUTURES) & JOINT COMBOS (18 combos)
    # =========================================================================
    # Combine DEU extended/US-cash with US Globex / Full / MonTue / State filters
    for label_c, d_win, u_win, dk, stk in [
        ("DEU_US5_EXT_FULL_ALL", "0800_2155", "FULL_1805_1635", "ALL", "NONE"),
        ("DEU_US5_US_GLOBEX_ALL", "1530_2155", "GLOBEX_1805_0925", "ALL", "NONE"),
        ("DEU_US5_EXT_FULL_MonTue", "0800_2155", "FULL_1805_1635", "MonTue", "NONE"),
        ("DEU_US5_US_FULL_MonTue", "1530_2155", "FULL_1805_1635", "MonTue", "NONE"),
        ("DEU_US5_EXT_FULL_MonTueFri", "0800_2155", "FULL_1805_1635", "MonTueFri", "NONE"),
        ("DEU_US5_EXT_FULL_exWed", "0800_2155", "FULL_1805_1635", "exWed", "NONE"),
        ("DEU_US5_EXT_FULL_exWedThu", "0800_2155", "FULL_1805_1635", "exWedThu", "NONE"),
        ("DEU_US5_EXT_FULL_prev_red", "0800_2155", "FULL_1805_1635", "ALL", "prev_red"),
        ("DEU_US5_EXT_FULL_ibs30", "0800_2155", "FULL_1805_1635", "ALL", "prev_ibs_30"),
        ("DEU_US5_EXT_FULL_vix_calm", "0800_2155", "FULL_1805_1635", "ALL", "vix_calm"),
        ("DEU_US5_EXT_FULL_vix_down", "0800_2155", "FULL_1805_1635", "ALL", "vix_down"),
        ("DEU_US5_US_GLOBEX_MonTue", "1530_2155", "GLOBEX_1805_0925", "MonTue", "NONE"),
        ("DEU_RTY_EXT_FULL_ALL", "0800_2155", "FULL_1805_1635", "ALL", "NONE"),
        ("DEU_RTY_EXT_FULL_MonTue", "0800_2155", "FULL_1805_1635", "MonTue", "NONE"),
        ("DEU_RTY_US_FULL_MonTue", "1530_2155", "FULL_1805_1635", "MonTue", "NONE"),
        ("DEU_RTY_EXT_FULL_exWedThu", "0800_2155", "FULL_1805_1635", "exWedThu", "NONE"),
    ]:
        syms_c = ("RTY",) if "DEU_RTY" in label_c else us_syms
        items = []
        # DEU leg
        gd, nd, ad, cd, stpd = deu_sim_cache[(d_win, 1.5)]
        md = make_dow_mask(dow_d, dk) & make_state_mask(S_d, stk)
        items.append((fe_d, gd, nd, ad, cd, stpd, md, sm_d["10_45"][0], sm_d["10_45"][1]))
        # US leg(s)
        for s in syms_c:
            S_f = futs[s]["S"]
            fe_f = S_f["fecha"].to_numpy(np.int64)
            gf, nf, af, cf, stpf = fut_sim_cache[(s, u_win, 1.5)]
            mf = make_dow_mask(S_f["dow"].to_numpy(np.int64), dk) & make_state_mask(S_f, stk)
            items.append((fe_f, gf, nf, af, cf, stpf, mf, fut_sm_cache[s]["10_45"][0], fut_sm_cache[s]["10_45"][1]))
        results.append(combine_basket(
            f"XREG_F7_{label_c}", "F7_BASKET", "DEU+RTY" if "RTY" in label_c else "DEU+US5",
            {"d_win": d_win, "u_win": u_win, "dow": dk, "state": stk}, items
        ))

    # --- BH FDR CORRECTION OVER ALL VALID TRIALS ---
    ok_idx = [i for i, r in enumerate(results) if r.get("status") == "OK"]
    q_boot = bh_fdr([results[i]["p_boot"] for i in ok_idx], q=0.10)
    q_pl_circ = bh_fdr([results[i]["p_placebo_circ"] for i in ok_idx], q=0.10)
    q_pl_3w = bh_fdr([results[i]["p_placebo_3w"] for i in ok_idx], q=0.10)
    for idx_r, qb, qpc, qp3 in zip(ok_idx, q_boot, q_pl_circ, q_pl_3w):
        results[idx_r]["q_bh_boot"] = round(float(qb), 4)
        results[idx_r]["q_bh_placebo_circ"] = round(float(qpc), 4)
        results[idx_r]["q_bh_placebo_3w"] = round(float(qp3), 4)

    # Sort by Sharpe descending for top summary
    ok_res = [results[i] for i in ok_idx]
    ok_res_sorted = sorted(ok_res, key=lambda x: (x["sharpe"], x["net_R"]), reverse=True)

    # Strict survivors check
    survivors = [
        r for r in ok_res_sorted
        if r["net_R"] > 0
        and r["net_adv_R"] > 0
        and r["sharpe"] >= 0.60
        and r["sharpe_no3"] >= 0.35
        and (r["net_2022_2026"] is not None and r["net_2022_2026"] > 0)
        and (r["p_placebo_circ"] < 0.05 or r["p_placebo_3w"] < 0.05)
    ]

    summary = {
        "familia": FAMILIA,
        "preregistro": PREREGISTRO,
        "particion": "A5_DESC_ONLY",
        "holdout_primera_sesion": HOLDOUT_PRIMERA_SESION,
        "elapsed_sec": round(time.perf_counter() - t0, 1),
        "total_trials": len(results),
        "valid_trials": len(ok_idx),
        "n_survivors_strict": len(survivors),
        "top30_by_sharpe": ok_res_sorted[:30],
        "survivors_strict": survivors[:40],
        "all_results": results,
    }

    out_path = Path("RESULTADOS_KAGGLE.json")
    out_path.write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"\nDONE in {summary['elapsed_sec']}s | total={len(results)} | valid={len(ok_idx)} | strict_survivors={len(survivors)}")
    print("\n--- TOP 20 BY SHARPE (DESC ONLY) ---")
    for r in ok_res_sorted[:20]:
        print(
            f"{r['id']:42s} | ops={r['ops']:4d} ({r['ops_mes']:4.1f}/m) | net={r['net_R']:+.4f} adv={r['net_adv_R']:+.4f} "
            f"| Sh={r['sharpe']:+.2f} no3={r['sharpe_no3']:+.2f} | 22+={str(r['net_2022_2026']):>7s} "
            f"| p={r['p_boot']:.3f} pPlC={r['p_placebo_circ']:.3f} pPl3w={r['p_placebo_3w']:.3f} q={r['q_bh_boot']:.3f}"
        )
    print("\n--- STRICT SURVIVORS (net>0, adv>0, Sh>=0.60, no3>=0.35, 22+>0, p_placebo<0.05) ---")
    for r in survivors[:20]:
        print(
            f"{r['id']:42s} | ops={r['ops']:4d} ({r['ops_mes']:4.1f}/m) | net={r['net_R']:+.4f} adv={r['net_adv_R']:+.4f} "
            f"| Sh={r['sharpe']:+.2f} no3={r['sharpe_no3']:+.2f} | 22+={str(r['net_2022_2026']):>7s} "
            f"| p={r['p_boot']:.3f} pPlC={r['p_placebo_circ']:.3f} pPl3w={r['p_placebo_3w']:.3f} q={r['q_bh_boot']:.3f} MDD={r['mdd_R']:.2f}R"
        )


if __name__ == "__main__":
    main()
