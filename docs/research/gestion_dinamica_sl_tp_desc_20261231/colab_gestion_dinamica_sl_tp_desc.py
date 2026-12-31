#!/usr/bin/env python3
"""Colab Study: Gestión Dinámica SL <-> TP (Precio, Tiempo y Volumen Horizontal — M1 + Ticks).

STRICTLY A5 DESC ONLY (< 2026-09-30T22:00:00Z).
ZERO REP, ZERO HOLDOUT, ZERO EMBARGO, ZERO HOLDOUT_SELLADO (>= 2026-10-01).
"""
from __future__ import annotations

import gc
import hashlib
import io
import json
import math
import os
import re
import subprocess
import time
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

try:
    from numba import njit
except ImportError:
    def njit(*args, **kwargs):
        def deco(fn):
            return fn
        return deco(args[0]) if (args and callable(args[0])) else deco

# ---------------------------------------------------------------------------
# 1. Exact EdgeLab HOLDOUT-A4 / A5 guards (single source of truth copy)
# ---------------------------------------------------------------------------
HOLDOUT_PRIMERA_SESION_INT = 20261001
HOLDOUT_APERTURA_UTC_NS = 1_790_805_600_000_000_000
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}


def a5_meses(anio: int) -> dict[int, str]:
    anio = int(anio)
    if anio not in _A5_CACHE:
        sem = int.from_bytes(hashlib.sha256(f"{A5_SEMILLA}:{anio}".encode()).digest()[:8], "little")
        perm = np.random.default_rng(sem).permutation(np.arange(1, 13))
        out: dict[int, str] = {}
        i = 0
        for nombre, k in A5_REPARTO:
            for m in perm[i:i + k]:
                out[int(m)] = nombre
            i += k
        _A5_CACHE[anio] = out
    return _A5_CACHE[anio]


def _dia_habil(td: int, paso: int) -> int:
    import datetime as dt
    d = dt.date(td // 10000, td // 100 % 100, td % 100) + dt.timedelta(days=paso)
    while d.weekday() >= 5:
        d += dt.timedelta(days=paso)
    return int(d.strftime("%Y%m%d"))


def a5_bloque(td: int) -> str:
    td = int(td)
    if td >= HOLDOUT_PRIMERA_SESION_INT:
        return "TERMINAL"
    b = a5_meses(td // 10000)[td // 100 % 100]
    if b != "HOLDOUT":
        # Check embargo: day before/after any HOLDOUT month
        prev_d = _dia_habil(td, -1)
        next_d = _dia_habil(td, 1)
        if prev_d < HOLDOUT_PRIMERA_SESION_INT and a5_meses(prev_d // 10000)[prev_d // 100 % 100] == "HOLDOUT":
            return "EMBARGO"
        if next_d < HOLDOUT_PRIMERA_SESION_INT and a5_meses(next_d // 10000)[next_d // 100 % 100] == "HOLDOUT":
            return "EMBARGO"
    return b


def enderezar_reloj(t: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """K76: 2020-10-18 10:00..2020-10-23 09:49 UTC exported -672 min early by NT8."""
    a = pd.Timestamp("2020-10-18 10:00")
    b = pd.Timestamp("2020-10-23 09:49")
    c = pd.Timestamp("2020-10-23 12:00")
    d = pd.Timestamp("2020-10-23 21:30")
    q = (t >= a) & (t < b)
    if not q.any() or ((t >= c) & (t < d)).sum() > 10:
        return t
    return t.where(~q, t + pd.Timedelta(minutes=672))


def leer_m1nt8(fp: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Returns sorted (ny_ns_int64, o, h, l, c, v) strictly < HOLDOUT_APERTURA_UTC_NS."""
    df = pd.read_parquet(fp)
    t = pd.DatetimeIndex(df.index if "datetime" not in df.columns else df["datetime"]).as_unit("ns")
    ok = t.asi8 < HOLDOUT_APERTURA_UTC_NS
    df, t = df.loc[ok], t[ok]
    t = enderezar_reloj(t)
    cols = {c.lower(): c for c in df.columns}
    ohlc = df[[cols["open"], cols["high"], cols["low"], cols["close"]]].to_numpy(np.float64)
    uno = (~t.duplicated()) & (ohlc != 0.0).all(axis=1)
    ohlc = ohlc[uno]
    vol = df[cols["volume"]].to_numpy(np.float64)[uno] if "volume" in cols else np.ones(len(ohlc), np.float64)
    vol = np.where(np.isfinite(vol) & (vol > 0.0), vol, 0.0)
    t = t[uno]
    ny = t.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None).as_unit("ns")
    habil = (ny + pd.Timedelta(hours=6)).dayofweek < 5
    ny_ns = ny.asi8[habil]
    ohlc = ohlc[habil]
    vol = vol[habil]
    order = np.argsort(ny_ns, kind="mergesort")
    return (
        ny_ns[order],
        np.ascontiguousarray(ohlc[order, 0]),
        np.ascontiguousarray(ohlc[order, 1]),
        np.ascontiguousarray(ohlc[order, 2]),
        np.ascontiguousarray(ohlc[order, 3]),
        np.ascontiguousarray(vol[order]),
    )


# ---------------------------------------------------------------------------
# 2. Universe, archetypes & 24 frozen primary rules
# ---------------------------------------------------------------------------
EXCL_STRATS = {"YA_LEIDAS", "YEN_PAGO", "METALES_03"}
MOMENTUM_SET = {
    "ORB_NQ", "RUPTURA_PREVIA", "ORO_MADRUGADA", "BCE_SIGUE",
    "SIGUE_FED", "PRE_FOMC", "TESTIMONIO", "TERCER_VIERNES", "TESOROS_FIN_MES",
}
REVERSION_SET = {
    "C2VZ", "IBS_SESION", "IBS_US2", "IBS_US2_1555", "IBS_CON_MIEDO",
    "SKEW25", "PCR30", "DEVUELVE", "DEVUELVE_CON_MIEDO", "REVERSION_DE_DIA",
    "PRIMA_QQQ", "NOCHE_ARRIBA", "NOCHE_ARRIBA_CON_MIEDO", "PANICO",
    "ENERGIA_AL_REVES", "METALES_02",
}
PROP_B2_SET = {"ORB_NQ", "RUPTURA_PREVIA", "ORO_MADRUGADA", "BCE_SIGUE"}

M1_SOURCE = {
    "NQ": ("nicolasbuttaro/edgelab-nt8-m1-v2-20261222", "NQ_M1_nonadj_utc.parquet"),
    "ES": ("nicolasbuttaro/edgelab-nt8-m1-v2-20261222", "ES_M1_nonadj_utc.parquet"),
    "YM": ("nicolasbuttaro/edgelab-nt8-m1-v2-20261222", "YM_M1_nonadj_utc.parquet"),
    "RTY": ("nicolasbuttaro/edgelab-nt8-m1-v2-20261222", "RTY_M1_nonadj_utc.parquet"),
    "6E": ("nicolasbuttaro/edgelab-nt8-m1-v2-20261222", "6E_M1_nonadj_utc.parquet"),
    "6B": ("nicolasbuttaro/edgelab-nt8-m1-v2-20261222", "6B_M1_nonadj_utc.parquet"),
    "ZN": ("nicolasbuttaro/edgelab-nt8-m1-v2-20261222", "ZN_M1_nonadj_utc.parquet"),
    "GC": ("nicolasbuttaro/edgelab-nt8-m1-futuros", "GC_M1_nonadj_utc.parquet"),
    "SI": ("nicolasbuttaro/edgelab-nt8-m1-futuros", "SI_M1_nonadj_utc.parquet"),
    "HG": ("nicolasbuttaro/edgelab-nt8-m1-futuros", "HG_M1_nonadj_utc.parquet"),
    "CL": ("nicolasbuttaro/edgelab-nt8-m1-futuros", "CL_M1_nonadj_utc.parquet"),
    "NG": ("nicolasbuttaro/edgelab-nt8-m1-futuros", "NG_M1_nonadj_utc.parquet"),
    "ZB": ("nicolasbuttaro/edgelab-nt8-m1-futuros", "ZB_M1_nonadj_utc.parquet"),
}

# Rule codes (0 = BASE, 1..24 = 24 frozen primary rules)
RULE_NAMES = [
    "BASE",
    # Familia 1: Precio (SL <-> TP) [12]
    "P_SL2TP_SHRINK_LIN_05",
    "P_SL2TP_SHRINK_LIN_10",
    "P_SL2TP_BE_50",
    "P_SL2TP_BE_70",
    "P_SL2TP_WIDEN_05",
    "P_TP2SL_TIGHT_LIN_05",
    "P_TP2SL_TIGHT_LIN_10",
    "P_TP2SL_BE_50",
    "P_TP2SL_BE_70",
    "P_TP2SL_TRAIL_LOCK50",
    "P_DUAL_SHRINK05_TIGHT05",
    "P_DUAL_BE50_BE50",
    # Familia 2: Tiempo [6]
    "T_TP_DECAY_05",
    "T_SL_TIGHT_05",
    "T_RED_TP_SHRINK",
    "T_GREEN_SL_TIGHT",
    "T_DUAL_ASYM",
    "T_STOP_EARLY_50",
    # Familia 3: Volumen horizontal penetrado [6]
    "V_ADV_TP_SHRINK_NORM",
    "V_ADV_TP_BE_50",
    "V_FAV_SL_TIGHT_NORM",
    "V_SHARE_DUAL",
    "V_DUAL_NORM",
    "V_UNWEIGHTED_ADV_TP",
]
N_RULES = len(RULE_NAMES)

RULE_FAMILY = {
    nm: ("BASE" if nm == "BASE" else ("PRECIO" if nm.startswith("P_") else ("TIEMPO" if nm.startswith("T_") else "VOL_HORIZ")))
    for nm in RULE_NAMES
}


# ---------------------------------------------------------------------------
# 3. Numba causal bar-by-bar simulator (strictly O(bars), zero lookahead)
# ---------------------------------------------------------------------------
@njit(cache=False)
def _update_hv_bar(p0, side, r_pts, lo_b, hi_b, cl_b, vol_b):
    """Exact analytical horizontal volume integral on bar [lo_b, hi_b].
    Returns (v_adv, w_adv, v_fav, w_fav) where w_* is weighted by depth/R clipped to [0, 1].
    """
    if vol_b <= 0.0:
        return 0.0, 0.0, 0.0, 0.0
    rng = hi_b - lo_b
    if rng <= 1e-12:
        d = side * (cl_b - p0) / r_pts
        if d < 0.0:
            wt = min(-d, 1.0)
            return vol_b, vol_b * wt, 0.0, 0.0
        elif d > 0.0:
            wt = min(d, 1.0)
            return 0.0, 0.0, vol_b, vol_b * wt
        return 0.0, 0.0, 0.0, 0.0

    if side == 1:
        # Adverse: [lo_b, min(hi_b, p0)]
        a_adv = lo_b
        b_adv = hi_b if hi_b < p0 else p0
        # Favorable: [max(lo_b, p0), hi_b]
        a_fav = lo_b if lo_b > p0 else p0
        b_fav = hi_b
    else:
        # Short: Adverse is above p0: [max(lo_b, p0), hi_b]
        a_adv = lo_b if lo_b > p0 else p0
        b_adv = hi_b
        # Favorable is below p0: [lo_b, min(hi_b, p0)]
        a_fav = lo_b
        b_fav = hi_b if hi_b < p0 else p0

    v_adv = 0.0
    w_adv = 0.0
    if b_adv > a_adv:
        frac = (b_adv - a_adv) / rng
        v_adv = vol_b * frac
        d1 = abs(p0 - a_adv) / r_pts
        d2 = abs(p0 - b_adv) / r_pts
        # Mean depth capped at 1.0 (conservative integration of min(d, 1.0))
        d_lo = d1 if d1 < d2 else d2
        d_hi = d2 if d2 > d1 else d1
        if d_hi <= 1.0:
            w_d = 0.5 * (d_lo + d_hi)
        elif d_lo >= 1.0:
            w_d = 1.0
        else:
            # Split at 1.0
            span = d_hi - d_lo
            w_d = ((1.0 - d_lo) * 0.5 * (d_lo + 1.0) + (d_hi - 1.0) * 1.0) / span
        w_adv = v_adv * w_d

    v_fav = 0.0
    w_fav = 0.0
    if b_fav > a_fav:
        frac = (b_fav - a_fav) / rng
        v_fav = vol_b * frac
        d1 = abs(p0 - a_fav) / r_pts
        d2 = abs(p0 - b_fav) / r_pts
        d_lo = d1 if d1 < d2 else d2
        d_hi = d2 if d2 > d1 else d1
        if d_hi <= 1.0:
            w_d = 0.5 * (d_lo + d_hi)
        elif d_lo >= 1.0:
            w_d = 1.0
        else:
            span = d_hi - d_lo
            w_d = ((1.0 - d_lo) * 0.5 * (d_lo + 1.0) + (d_hi - 1.0) * 1.0) / span
        w_fav = v_fav * w_d

    return v_adv, w_adv, v_fav, w_fav


@njit(cache=False)
def _next_sl_tp(rule_id, p0, side, r_pts, tp_m, mae_r, mfe_r, tau, t_red, t_green,
                c_rel_r, hv_sh_adv, hv_sh_fav, hv_n_adv, hv_n_fav, v_n_adv, cur_sl_r, cur_tp_r):
    """Given causal state at END of bar i, return (new_sl_r, new_tp_r) relative to p0 in R units
    for bar i+1. Note: SL_r is signed (e.g., -1.0 is initial SL, 0.0 is BE, +0.5 is locked profit).
    TP_r is signed (e.g., +2.0 is initial TP, 0.0 is BE rescue). Returns TP_r = 1e9 if no TP.
    """
    sl_r = -1.0
    tp_r = tp_m
    has_tp = tp_m < 1e8
    q_fav = mfe_r / tp_m if (has_tp and tp_m > 0.0) else (mfe_r / 2.0)
    if q_fav > 1.0:
        q_fav = 1.0
    if q_fav < 0.0:
        q_fav = 0.0
    mae_c = mae_r if mae_r < 1.0 else 1.0

    if rule_id == 0:
        return sl_r, tp_r

    # --- Familia 1: Precio (SL <-> TP) ---
    elif rule_id == 1:  # P_SL2TP_SHRINK_LIN_05
        if has_tp:
            fac = 1.0 - 0.5 * mae_c
            tp_r = tp_m * (fac if fac > 0.1 else 0.1)
    elif rule_id == 2:  # P_SL2TP_SHRINK_LIN_10
        if has_tp:
            fac = 1.0 - 1.0 * mae_c
            tp_r = tp_m * (fac if fac > 0.1 else 0.1)
    elif rule_id == 3:  # P_SL2TP_BE_50
        if mae_r >= 0.50:
            tp_r = 0.0
    elif rule_id == 4:  # P_SL2TP_BE_70
        if mae_r >= 0.70:
            tp_r = 0.0
    elif rule_id == 5:  # P_SL2TP_WIDEN_05 (control signo opuesto)
        if has_tp:
            tp_r = tp_m * (1.0 + 0.5 * mae_c)
    elif rule_id == 6:  # P_TP2SL_TIGHT_LIN_05
        sl_r = -(1.0 - 0.5 * q_fav)
    elif rule_id == 7:  # P_TP2SL_TIGHT_LIN_10
        sl_r = -(1.0 - 1.0 * q_fav)
    elif rule_id == 8:  # P_TP2SL_BE_50
        if q_fav >= 0.50:
            sl_r = 0.0
    elif rule_id == 9:  # P_TP2SL_BE_70
        if q_fav >= 0.70:
            sl_r = 0.0
    elif rule_id == 10:  # P_TP2SL_TRAIL_LOCK50
        if q_fav >= 0.70:
            sl_r = 0.35 * (tp_m if has_tp else 2.0)
    elif rule_id == 11:  # P_DUAL_SHRINK05_TIGHT05
        if has_tp:
            fac = 1.0 - 0.5 * mae_c
            tp_r = tp_m * (fac if fac > 0.1 else 0.1)
        sl_r = -(1.0 - 0.5 * q_fav)
    elif rule_id == 12:  # P_DUAL_BE50_BE50
        if mae_r >= 0.50:
            tp_r = 0.0
        if q_fav >= 0.50:
            sl_r = 0.0

    # --- Familia 2: Tiempo ---
    elif rule_id == 13:  # T_TP_DECAY_05
        if has_tp:
            fac = 1.0 - 0.5 * tau
            tp_r = tp_m * (fac if fac > 0.1 else 0.1)
    elif rule_id == 14:  # T_SL_TIGHT_05
        sl_r = -(1.0 - 0.5 * tau)
    elif rule_id == 15:  # T_RED_TP_SHRINK
        if has_tp:
            fac = 1.0 - 1.0 * t_red
            tp_r = tp_m * (fac if fac > 0.1 else 0.1)
    elif rule_id == 16:  # T_GREEN_SL_TIGHT
        sl_r = -(1.0 - 1.0 * t_green)
        if sl_r > 0.0:
            sl_r = 0.0
    elif rule_id == 17:  # T_DUAL_ASYM
        if has_tp:
            fac = 1.0 - 1.0 * t_red
            tp_r = tp_m * (fac if fac > 0.1 else 0.1)
        sl_r = -(1.0 - 1.0 * t_green)
        if sl_r > 0.0:
            sl_r = 0.0
    elif rule_id == 18:  # T_STOP_EARLY_50
        if tau >= 0.50 and c_rel_r < 0.0:
            tp_r = 0.0

    # --- Familia 3: Volumen horizontal penetrado ---
    elif rule_id == 19:  # V_ADV_TP_SHRINK_NORM
        if has_tp:
            hn = hv_n_adv if hv_n_adv < 1.0 else 1.0
            fac = 1.0 - 0.75 * hn
            tp_r = tp_m * (fac if fac > 0.1 else 0.1)
    elif rule_id == 20:  # V_ADV_TP_BE_50
        if hv_n_adv >= 0.50 and mae_r >= 0.25:
            tp_r = 0.0
    elif rule_id == 21:  # V_FAV_SL_TIGHT_NORM
        hn = hv_n_fav if hv_n_fav < 1.0 else 1.0
        sl_r = -(1.0 - 0.75 * hn)
        if sl_r > 0.0:
            sl_r = 0.0
    elif rule_id == 22:  # V_SHARE_DUAL
        if has_tp and mae_r >= 0.25:
            fac = 1.0 - 0.75 * hv_sh_adv
            tp_r = tp_m * (fac if fac > 0.1 else 0.1)
        if mfe_r >= 0.25:
            sl_r = -(1.0 - 0.75 * hv_sh_fav)
            if sl_r > 0.0:
                sl_r = 0.0
    elif rule_id == 23:  # V_DUAL_NORM
        if has_tp:
            hna = hv_n_adv if hv_n_adv < 1.0 else 1.0
            fac = 1.0 - 0.75 * hna
            tp_r = tp_m * (fac if fac > 0.1 else 0.1)
        hnf = hv_n_fav if hv_n_fav < 1.0 else 1.0
        sl_r = -(1.0 - 0.75 * hnf)
        if sl_r > 0.0:
            sl_r = 0.0
    elif rule_id == 24:  # V_UNWEIGHTED_ADV_TP (control sin ponderar por profundidad)
        if has_tp:
            vn = v_n_adv if v_n_adv < 1.0 else 1.0
            fac = 1.0 - 0.75 * vn
            tp_r = tp_m * (fac if fac > 0.1 else 0.1)

    # Monotonic ratchet safety for stops (SL only tightens, never loosens)
    if sl_r < cur_sl_r:
        sl_r = cur_sl_r
    # Allow TP to widen ONLY for rule 5 (explicit opposite-sign control)
    if rule_id != 5 and tp_r > cur_tp_r:
        tp_r = cur_tp_r
    return sl_r, tp_r


@njit(cache=False)
def sim_trade_rule(o, h, l, c, v, i_ent, i_fin, side, p0, r_pts, tp_m, v_ref, rule_id):
    """Simulates a single trade with strictly causal stop/TP updates at bar close.
    Returns (r_exit, exit_reason, exit_bar_offset, w_adv_tot, w_fav_tot, v_adv_tot, v_fav_tot).
      exit_reason: 0=TIME, 1=SL, 2=TP, 3=GAP_SL, 4=OPEN_TP_MARKETABLE
    """
    n = len(o)
    if i_fin >= n:
        i_fin = n - 1
    if i_ent > i_fin:
        return 0.0, 0, 0, 0.0, 0.0, 0.0, 0.0

    t_max = i_fin - i_ent + 1
    sl_r = -1.0
    tp_r = tp_m
    mae_r = 0.0
    mfe_r = 0.0
    n_red = 0
    n_green = 0
    v_adv_acc = 0.0
    w_adv_acc = 0.0
    v_fav_acc = 0.0
    w_fav_acc = 0.0
    vr = v_ref if v_ref > 1e-9 else 1.0

    for i in range(i_ent, i_fin + 1):
        sl_px = p0 + side * sl_r * r_pts
        has_tp = tp_r < 1e8
        tp_px = p0 + side * tp_r * r_pts

        # 1. Open check (strictly causal: orders placed at end of bar i-1)
        if i > i_ent:
            if side == 1:
                if o[i] <= sl_px:
                    return (o[i] - p0) / r_pts, 3, i - i_ent, w_adv_acc, w_fav_acc, v_adv_acc, v_fav_acc
                if has_tp and o[i] >= tp_px:
                    return (o[i] - p0) / r_pts, 4, i - i_ent, w_adv_acc, w_fav_acc, v_adv_acc, v_fav_acc
            else:
                if o[i] >= sl_px:
                    return (p0 - o[i]) / r_pts, 3, i - i_ent, w_adv_acc, w_fav_acc, v_adv_acc, v_fav_acc
                if has_tp and o[i] <= tp_px:
                    return (p0 - o[i]) / r_pts, 4, i - i_ent, w_adv_acc, w_fav_acc, v_adv_acc, v_fav_acc

        # 2. Intrabar conservative worst-case order: SL FIRST, then TP
        if side == 1:
            if l[i] <= sl_px:
                return sl_r, 1, i - i_ent, w_adv_acc, w_fav_acc, v_adv_acc, v_fav_acc
            if has_tp and h[i] >= tp_px:
                return tp_r, 2, i - i_ent, w_adv_acc, w_fav_acc, v_adv_acc, v_fav_acc
        else:
            if h[i] >= sl_px:
                return sl_r, 1, i - i_ent, w_adv_acc, w_fav_acc, v_adv_acc, v_fav_acc
            if has_tp and l[i] <= tp_px:
                return tp_r, 2, i - i_ent, w_adv_acc, w_fav_acc, v_adv_acc, v_fav_acc

        # 3. Still open at bar i close -> update causal states for bar i+1
        if side == 1:
            adv_r = (p0 - l[i]) / r_pts
            fav_r = (h[i] - p0) / r_pts
            c_rel_r = (c[i] - p0) / r_pts
        else:
            adv_r = (h[i] - p0) / r_pts
            fav_r = (p0 - l[i]) / r_pts
            c_rel_r = (p0 - c[i]) / r_pts

        if adv_r > mae_r:
            mae_r = adv_r
        if fav_r > mfe_r:
            mfe_r = fav_r
        if c_rel_r < 0.0:
            n_red += 1
        elif c_rel_r > 0.0:
            n_green += 1

        va, wa, vf, wf = _update_hv_bar(p0, side, r_pts, l[i], h[i], c[i], v[i])
        v_adv_acc += va
        w_adv_acc += wa
        v_fav_acc += vf
        w_fav_acc += wf

        if rule_id != 0 and i < i_fin:
            tau = (i - i_ent + 1) / float(t_max)
            t_red = n_red / float(t_max)
            t_green = n_green / float(t_max)
            w_tot = w_adv_acc + w_fav_acc + 1e-12
            hv_sh_adv = w_adv_acc / w_tot
            hv_sh_fav = w_fav_acc / w_tot
            hv_n_adv = w_adv_acc / vr
            if hv_n_adv > 1.5:
                hv_n_adv = 1.5
            hv_n_fav = w_fav_acc / vr
            if hv_n_fav > 1.5:
                hv_n_fav = 1.5
            v_n_adv = v_adv_acc / vr
            if v_n_adv > 1.5:
                v_n_adv = 1.5
            sl_r, tp_r = _next_sl_tp(
                rule_id, p0, side, r_pts, tp_m, mae_r, mfe_r, tau, t_red, t_green,
                c_rel_r, hv_sh_adv, hv_sh_fav, hv_n_adv, hv_n_fav, v_n_adv, sl_r, tp_r
            )

    # Time exit at close of i_fin
    r_exit = side * (c[i_fin] - p0) / r_pts
    return r_exit, 0, i_fin - i_ent, w_adv_acc, w_fav_acc, v_adv_acc, v_fav_acc


@njit(cache=False)
def sim_trade_all_rules(o, h, l, c, v, i_ent, i_fin, side, p0, r_pts, tp_m, v_ref, out_r):
    for rid in range(25):
        rr, _, _, _, _, _, _ = sim_trade_rule(o, h, l, c, v, i_ent, i_fin, side, p0, r_pts, tp_m, v_ref, rid)
        out_r[rid] = rr


@njit(cache=False)
def sim_trade_overlay_native(o, h, l, c, v, i_ent, i_fin, side, p0, r_pts, v_ref, mode):
    """Overlay rules for native exit (no initial TP, SL_0 = -1R, close at i_fin).
    mode:
      0 = BASE (SL=-1R, no TP)
      1 = RESCUE_TP0_MAE50 (if mae>=0.50 -> TP=0R)
      2 = RESCUE_TP0_MAE70 (if mae>=0.70 -> TP=0R)
      3 = RESCUE_TP05_MAE50 (if mae>=0.50 -> TP=+0.5R)
      4 = RESCUE_TP0_TRED40 (if t_red>=0.40 & c<p0 -> TP=0R)
      5 = RESCUE_TP0_HV50 (if hv_n_adv>=0.50 & mae>=0.25 -> TP=0R)
      6 = RATCHET_BE_MFE075 (if mfe>=0.75R -> SL=0R)
      7 = RATCHET_BE_MFE100 (if mfe>=1.00R -> SL=0R)
      8 = RATCHET_BE_MFE150 (if mfe>=1.50R -> SL=0R)
      9 = RATCHET_BE_TGRN40 (if t_green>=0.40 & c>p0 -> SL=0R)
     10 = RATCHET_BE_HVF50 (if hv_n_fav>=0.50 & mfe>=0.25 -> SL=0R)
     11 = DUAL_RESCUE0_BE100 (MAE>=0.50 -> TP=0R, MFE>=1.0 -> SL=0R)
    """
    n = len(o)
    if i_fin >= n:
        i_fin = n - 1
    if i_ent > i_fin:
        return 0.0
    t_max = i_fin - i_ent + 1
    sl_r = -1.0
    tp_r = 1e9
    mae_r = 0.0
    mfe_r = 0.0
    n_red = 0
    n_green = 0
    w_adv_acc = 0.0
    w_fav_acc = 0.0
    vr = v_ref if v_ref > 1e-9 else 1.0

    for i in range(i_ent, i_fin + 1):
        sl_px = p0 + side * sl_r * r_pts
        has_tp = tp_r < 1e8
        tp_px = p0 + side * tp_r * r_pts

        if i > i_ent:
            if side == 1:
                if o[i] <= sl_px:
                    return (o[i] - p0) / r_pts
                if has_tp and o[i] >= tp_px:
                    return (o[i] - p0) / r_pts
            else:
                if o[i] >= sl_px:
                    return (p0 - o[i]) / r_pts
                if has_tp and o[i] <= tp_px:
                    return (p0 - o[i]) / r_pts

        if side == 1:
            if l[i] <= sl_px:
                return sl_r
            if has_tp and h[i] >= tp_px:
                return tp_r
        else:
            if h[i] >= sl_px:
                return sl_r
            if has_tp and l[i] <= tp_px:
                return tp_r

        if side == 1:
            adv_r = (p0 - l[i]) / r_pts
            fav_r = (h[i] - p0) / r_pts
            c_rel_r = (c[i] - p0) / r_pts
        else:
            adv_r = (h[i] - p0) / r_pts
            fav_r = (p0 - l[i]) / r_pts
            c_rel_r = (p0 - c[i]) / r_pts

        if adv_r > mae_r:
            mae_r = adv_r
        if fav_r > mfe_r:
            mfe_r = fav_r
        if c_rel_r < 0.0:
            n_red += 1
        elif c_rel_r > 0.0:
            n_green += 1

        _, wa, _, wf = _update_hv_bar(p0, side, r_pts, l[i], h[i], c[i], v[i])
        w_adv_acc += wa
        w_fav_acc += wf

        if mode != 0 and i < i_fin:
            t_red = n_red / float(t_max)
            t_green = n_green / float(t_max)
            hv_n_adv = w_adv_acc / vr
            hv_n_fav = w_fav_acc / vr
            if mode == 1 and mae_r >= 0.50:
                tp_r = 0.0 if tp_r > 0.0 else tp_r
            elif mode == 2 and mae_r >= 0.70:
                tp_r = 0.0 if tp_r > 0.0 else tp_r
            elif mode == 3 and mae_r >= 0.50:
                tp_r = 0.5 if tp_r > 0.5 else tp_r
            elif mode == 4 and t_red >= 0.40 and c_rel_r < 0.0:
                tp_r = 0.0 if tp_r > 0.0 else tp_r
            elif mode == 5 and hv_n_adv >= 0.50 and mae_r >= 0.25:
                tp_r = 0.0 if tp_r > 0.0 else tp_r
            elif mode == 6 and mfe_r >= 0.75:
                sl_r = 0.0 if sl_r < 0.0 else sl_r
            elif mode == 7 and mfe_r >= 1.00:
                sl_r = 0.0 if sl_r < 0.0 else sl_r
            elif mode == 8 and mfe_r >= 1.50:
                sl_r = 0.0 if sl_r < 0.0 else sl_r
            elif mode == 9 and t_green >= 0.40 and c_rel_r > 0.0:
                sl_r = 0.0 if sl_r < 0.0 else sl_r
            elif mode == 10 and hv_n_fav >= 0.50 and mfe_r >= 0.25:
                sl_r = 0.0 if sl_r < 0.0 else sl_r
            elif mode == 11:
                if mae_r >= 0.50:
                    tp_r = 0.0 if tp_r > 0.0 else tp_r
                if mfe_r >= 1.00:
                    sl_r = 0.0 if sl_r < 0.0 else sl_r

    return side * (c[i_fin] - p0) / r_pts


OVERLAY_NAMES = [
    "BASE_NATIVE_SL1",
    "RESCUE_TP0_MAE50",
    "RESCUE_TP0_MAE70",
    "RESCUE_TP05_MAE50",
    "RESCUE_TP0_TRED40",
    "RESCUE_TP0_HV50",
    "RATCHET_BE_MFE075",
    "RATCHET_BE_MFE100",
    "RATCHET_BE_MFE150",
    "RATCHET_BE_TGRN40",
    "RATCHET_BE_HVF50",
    "DUAL_RESCUE0_BE100",
]


@njit(cache=False)
def sim_trade_stage0_profile(o, h, l, c, v, i_ent, i_fin, side, p0, r_pts, tp_m, v_ref):
    """Model-free conditional drift audit on base bracket SL=1R, TP=tp_m.
    Records first-entry snapshots into state bins (0..3) and returns:
      r_final, hit_tp (0/1),
      mae_bin_hit[4], mae_bin_c_r[4],
      mfe_bin_hit[4], mfe_bin_c_r[4],
      tau_bin_hit[4], tau_bin_c_r[4],
      hva_bin_hit[4], hva_bin_c_r[4],
      hvf_bin_hit[4], hvf_bin_c_r[4]
    """
    n = len(o)
    if i_fin >= n:
        i_fin = n - 1
    mae_seen = np.zeros(4, np.int8)
    mae_cr = np.zeros(4, np.float64)
    mfe_seen = np.zeros(4, np.int8)
    mfe_cr = np.zeros(4, np.float64)
    tau_seen = np.zeros(4, np.int8)
    tau_cr = np.zeros(4, np.float64)
    hva_seen = np.zeros(4, np.int8)
    hva_cr = np.zeros(4, np.float64)
    hvf_seen = np.zeros(4, np.int8)
    hvf_cr = np.zeros(4, np.float64)

    t_max = i_fin - i_ent + 1
    sl_px = p0 - side * r_pts
    tp_px = p0 + side * tp_m * r_pts
    mae_r = 0.0
    mfe_r = 0.0
    w_adv_acc = 0.0
    w_fav_acc = 0.0
    vr = v_ref if v_ref > 1e-9 else 1.0
    r_final = 0.0
    hit_tp = 0

    for i in range(i_ent, i_fin + 1):
        if i > i_ent:
            if side == 1:
                if o[i] <= sl_px:
                    r_final = (o[i] - p0) / r_pts
                    hit_tp = 0
                    break
                if o[i] >= tp_px:
                    r_final = (o[i] - p0) / r_pts
                    hit_tp = 1
                    break
            else:
                if o[i] >= sl_px:
                    r_final = (p0 - o[i]) / r_pts
                    hit_tp = 0
                    break
                if o[i] <= tp_px:
                    r_final = (p0 - o[i]) / r_pts
                    hit_tp = 1
                    break
        if side == 1:
            if l[i] <= sl_px:
                r_final = -1.0
                hit_tp = 0
                break
            if h[i] >= tp_px:
                r_final = tp_m
                hit_tp = 1
                break
            adv_r = (p0 - l[i]) / r_pts
            fav_r = (h[i] - p0) / r_pts
            c_rel_r = (c[i] - p0) / r_pts
        else:
            if h[i] >= sl_px:
                r_final = -1.0
                hit_tp = 0
                break
            if l[i] <= tp_px:
                r_final = tp_m
                hit_tp = 1
                break
            adv_r = (h[i] - p0) / r_pts
            fav_r = (p0 - l[i]) / r_pts
            c_rel_r = (p0 - c[i]) / r_pts

        if adv_r > mae_r:
            mae_r = adv_r
        if fav_r > mfe_r:
            mfe_r = fav_r
        _, wa, _, wf = _update_hv_bar(p0, side, r_pts, l[i], h[i], c[i], v[i])
        w_adv_acc += wa
        w_fav_acc += wf
        tau = (i - i_ent + 1) / float(t_max)
        hv_na = w_adv_acc / vr
        hv_nf = w_fav_acc / vr

        # Record FIRST close entering each band (strictly causal)
        if i < i_fin:
            # MAE bands: [0-0.25), [0.25-0.50), [0.50-0.75), [0.75-0.95]
            if mae_r < 0.25:
                b = 0
            elif mae_r < 0.50:
                b = 1
            elif mae_r < 0.75:
                b = 2
            else:
                b = 3
            if mae_seen[b] == 0:
                mae_seen[b] = 1
                mae_cr[b] = c_rel_r

            # MFE bands normalized to tp_m
            q = mfe_r / tp_m
            if q < 0.25:
                b = 0
            elif q < 0.50:
                b = 1
            elif q < 0.75:
                b = 2
            else:
                b = 3
            if mfe_seen[b] == 0:
                mfe_seen[b] = 1
                mfe_cr[b] = c_rel_r

            # Tau bands
            if tau < 0.25:
                b = 0
            elif tau < 0.50:
                b = 1
            elif tau < 0.75:
                b = 2
            else:
                b = 3
            if tau_seen[b] == 0:
                tau_seen[b] = 1
                tau_cr[b] = c_rel_r

            # hv_norm_adv bands: [0-0.1), [0.1-0.3), [0.3-0.7), >=0.7
            if hv_na < 0.10:
                b = 0
            elif hv_na < 0.30:
                b = 1
            elif hv_na < 0.70:
                b = 2
            else:
                b = 3
            if hva_seen[b] == 0:
                hva_seen[b] = 1
                hva_cr[b] = c_rel_r

            if hv_nf < 0.10:
                b = 0
            elif hv_nf < 0.30:
                b = 1
            elif hv_nf < 0.70:
                b = 2
            else:
                b = 3
            if hvf_seen[b] == 0:
                hvf_seen[b] = 1
                hvf_cr[b] = c_rel_r
        else:
            r_final = c_rel_r
            hit_tp = 1 if c_rel_r > 0.0 else 0

    return r_final, hit_tp, mae_seen, mae_cr, mfe_seen, mfe_cr, tau_seen, tau_cr, hva_seen, hva_cr, hvf_seen, hvf_cr


# ---------------------------------------------------------------------------
# 4. Exact Tick Simulator (for Exp C parity audit)
# ---------------------------------------------------------------------------
@njit(cache=False)
def sim_trade_ticks(px, vol, i_ent, i_fin, side, p0, r_pts, tp_m, v_ref, rule_id):
    """Exact tick-by-tick simulation of rule_id (subset) + exact horizontal volume."""
    if i_ent > i_fin:
        return 0.0, 0.0, 0.0, 0.0, 0.0
    n_tot = i_fin - i_ent + 1
    sl_r = -1.0
    tp_r = tp_m
    mae_r = 0.0
    mfe_r = 0.0
    n_red = 0
    n_green = 0
    v_adv_acc = 0.0
    w_adv_acc = 0.0
    v_fav_acc = 0.0
    w_fav_acc = 0.0
    vr = v_ref if v_ref > 1e-9 else 1.0

    for i in range(i_ent, i_fin + 1):
        p = px[i]
        vv = vol[i]
        rel_r = side * (p - p0) / r_pts

        # Check current active orders against tick price
        if i > i_ent:
            if rel_r <= sl_r:
                return rel_r, w_adv_acc, w_fav_acc, v_adv_acc, v_fav_acc
            if tp_r < 1e8 and rel_r >= tp_r:
                return rel_r, w_adv_acc, w_fav_acc, v_adv_acc, v_fav_acc

        # Update causal states AFTER checking tick
        if -rel_r > mae_r:
            mae_r = -rel_r
        if rel_r > mfe_r:
            mfe_r = rel_r
        if rel_r < 0.0:
            n_red += 1
            v_adv_acc += vv
            d = -rel_r
            w_adv_acc += vv * (d if d < 1.0 else 1.0)
        elif rel_r > 0.0:
            n_green += 1
            v_fav_acc += vv
            d = rel_r
            w_fav_acc += vv * (d if d < 1.0 else 1.0)

        if rule_id != 0 and i < i_fin:
            tau = (i - i_ent + 1) / float(n_tot)
            t_red = n_red / float(n_tot)
            t_green = n_green / float(n_tot)
            w_tot = w_adv_acc + w_fav_acc + 1e-12
            hv_sh_adv = w_adv_acc / w_tot
            hv_sh_fav = w_fav_acc / w_tot
            hv_n_adv = min(1.5, w_adv_acc / vr)
            hv_n_fav = min(1.5, w_fav_acc / vr)
            v_n_adv = min(1.5, v_adv_acc / vr)
            sl_r, tp_r = _next_sl_tp(
                rule_id, p0, side, r_pts, tp_m, mae_r, mfe_r, tau, t_red, t_green,
                rel_r, hv_sh_adv, hv_sh_fav, hv_n_adv, hv_n_fav, v_n_adv, sl_r, tp_r
            )

    return side * (px[i_fin] - p0) / r_pts, w_adv_acc, w_fav_acc, v_adv_acc, v_fav_acc


# ---------------------------------------------------------------------------
# 5. Fast Numba day-clustered max_null permutation test
# ---------------------------------------------------------------------------
@njit(cache=False)
def _max_null_sign_flip(day_mat, n_perms, seed):
    """day_mat: (n_days, n_rules) daily sums of paired diffs (rule - BASE).
    Returns (obs_t[n_rules], max_null[n_perms]).
    """
    n_days, n_rules = day_mat.shape
    obs_t = np.zeros(n_rules, np.float64)
    col_ss = np.zeros(n_rules, np.float64)
    for r in range(n_rules):
        s = 0.0
        ss = 0.0
        for d in range(n_days):
            x = day_mat[d, r]
            s += x
            ss += x * x
        col_ss[r] = ss
        mu = s / n_days
        var = (ss / n_days) - mu * mu
        if var > 1e-18:
            obs_t[r] = mu / math.sqrt(var / n_days)
        else:
            obs_t[r] = 0.0

    np.random.seed(seed)
    max_null = np.zeros(n_perms, np.float64)
    for p in range(n_perms):
        sgn = np.random.randint(0, 2, n_days)
        mx = 0.0
        for r in range(n_rules):
            s = 0.0
            for d in range(n_days):
                x = day_mat[d, r]
                if sgn[d] == 0:
                    s -= x
                else:
                    s += x
            mu = s / n_days
            var = (col_ss[r] / n_days) - mu * mu
            if var > 1e-18:
                t_abs = abs(mu / math.sqrt(var / n_days))
                if t_abs > mx:
                    mx = t_abs
        max_null[p] = mx
    return obs_t, max_null


# ---------------------------------------------------------------------------
# 6. Sanity 0A: Exact Doob Martingale test (5,000 synthetic zero-drift paths)
# ---------------------------------------------------------------------------
def run_sanity_0a_martingale(n_paths: int = 5000, n_bars: int = 120, substeps: int = 8) -> dict:
    """Generates n_paths random-walk bars with realistic sub-step OHLC & gamma volume.
    Under Doob's Optional Stopping Theorem, EVERY causal rule must have E[dR_bruto] ~ 0.
    """
    print(f"[SANITY 0A] Running Martingale test ({n_paths} paths x {n_bars} bars x {substeps} substeps)...", flush=True)
    rng = np.random.default_rng(20261231)
    r_mat = np.zeros((n_paths, N_RULES), dtype=np.float64)
    sigma_sub = 1.0 / math.sqrt(n_bars * substeps * 0.45)  # ~1.5 R typical total excursion
    v_ref = float(n_bars * 0.5 * 100.0)

    for k in range(n_paths):
        steps = rng.normal(0.0, sigma_sub, size=(n_bars, substeps))
        # Path starts at 100.0 exactly
        px = 100.0 + np.cumsum(steps.ravel()).reshape(n_bars, substeps)
        o = np.empty(n_bars, np.float64)
        o[0] = 100.0
        o[1:] = px[:-1, -1]
        h = np.maximum(o, px.max(axis=1))
        l = np.minimum(o, px.min(axis=1))
        c = px[:, -1]
        v = rng.gamma(shape=2.0, scale=50.0, size=n_bars)
        side = 1 if (k % 2 == 0) else -1
        sim_trade_all_rules(o, h, l, c, v, 0, n_bars - 1, side, 100.0, 1.0, 2.0, v_ref, r_mat[k])

    base = r_mat[:, 0]
    rows = []
    worst_abs_dr = 0.0
    worst_abs_t = 0.0
    failed = []
    for rid, nm in enumerate(RULE_NAMES):
        if rid == 0:
            continue
        diff = r_mat[:, rid] - base
        mu = float(diff.mean())
        sd = float(diff.std(ddof=1))
        t_val = float(mu / (sd / math.sqrt(n_paths))) if sd > 1e-12 else 0.0
        ok = (abs(mu) < 0.025) and (abs(t_val) < 3.0)
        worst_abs_dr = max(worst_abs_dr, abs(mu))
        worst_abs_t = max(worst_abs_t, abs(t_val))
        if not ok:
            failed.append({"rule": nm, "mean_dr": round(mu, 5), "t": round(t_val, 3)})
        rows.append({
            "rule": nm, "base_mean": round(float(base.mean()), 5),
            "mod_mean": round(float(r_mat[:, rid].mean()), 5),
            "mean_dr": round(mu, 5), "sd_dr": round(sd, 5), "t": round(t_val, 3), "pass": ok,
        })
    passed = len(failed) == 0
    print(f"  [SANITY 0A] base_mean={base.mean():.5f} | worst|dR|={worst_abs_dr:.5f} | worst|t|={worst_abs_t:.3f} | PASS={passed}", flush=True)
    if not passed:
        print(f"  [FAILURES]: {failed}", flush=True)
    return {
        "n_paths": n_paths,
        "n_bars": n_bars,
        "base_mean": round(float(base.mean()), 5),
        "worst_abs_dr": round(worst_abs_dr, 5),
        "worst_abs_t": round(worst_abs_t, 3),
        "passed": passed,
        "failed_rules": failed,
        "rules": rows,
    }


# ---------------------------------------------------------------------------
# 7. Kaggle download helpers
# ---------------------------------------------------------------------------
def dl_file(slug: str, fname: str, dest: Path) -> Path:
    dest.mkdir(parents=True, exist_ok=True)
    target = dest / Path(fname).name
    if target.exists() and target.stat().st_size > 0:
        return target
    r = subprocess.run(
        ["kaggle", "datasets", "download", "-d", slug, "-f", fname, "-p", str(dest), "--unzip", "-q"],
        capture_output=True, text=True,
    )
    if r.returncode != 0:
        raise RuntimeError(f"Kaggle download failed {slug}::{fname}: {r.stderr} {r.stdout}")
    # Sometimes unzip places file in subdir
    if not target.exists():
        cand = list(dest.rglob(Path(fname).name))
        if cand:
            return cand[0]
        # Sometimes single .zip
        zips = list(dest.glob("*.zip"))
        for z in zips:
            with zipfile.ZipFile(z) as zf:
                zf.extractall(dest)
            z.unlink()
        cand = list(dest.rglob(Path(fname).name))
        if cand:
            return cand[0]
        raise FileNotFoundError(f"Downloaded {fname} not found in {dest}")
    return target


def list_all_kaggle_files(slug: str) -> list[str]:
    files: list[str] = []
    page_token: str | None = None
    for _ in range(10):
        cmd = ["kaggle", "datasets", "files", slug, "--page-size", "200", "--csv"]
        if page_token:
            cmd += ["--page-token", page_token]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            break
        nxt = None
        for ln in r.stdout.splitlines():
            s = ln.strip()
            if not s or s.startswith("Warning:"):
                continue
            if s.startswith("Next Page Token"):
                nxt = s.split("=", 1)[1].strip()
                continue
            if s.startswith("name,"):
                continue
            files.append(s.split(",", 1)[0].strip())
        if not nxt:
            break
        page_token = nxt
    return files


# ---------------------------------------------------------------------------
# 8. Statistical helpers
# ---------------------------------------------------------------------------
def paired_stats_by_day(diff: np.ndarray, days: np.ndarray) -> dict:
    """Trade-level mean & day-clustered t-stat / SE / MDE (80% power, alpha=0.05)."""
    n = len(diff)
    if n < 5:
        return {"n": int(n), "mean": 0.0, "t_cl": 0.0, "p_2s": 1.0, "mde80": 0.0}
    mu = float(diff.mean())
    df_tmp = pd.DataFrame({"d": days, "x": diff})
    g = df_tmp.groupby("d")["x"].sum().to_numpy(np.float64)
    k = len(g)
    g_cnt = df_tmp.groupby("d")["x"].count().to_numpy(np.float64)
    # Cluster-robust SE of trade mean: sqrt(sum((sum_d (x - mu))^2)) / n
    resid_day = g - mu * g_cnt
    se_mu = math.sqrt(float(np.sum(resid_day * resid_day))) / n
    t_cl = mu / se_mu if se_mu > 1e-12 else 0.0
    p_2s = float(math.erfc(abs(t_cl) / math.sqrt(2.0)))
    mde80 = float(2.8016 * se_mu)  # (z_0.975 + z_0.80) * SE
    return {
        "n": int(n),
        "n_days": int(k),
        "mean": round(mu, 5),
        "sd_trade": round(float(diff.std(ddof=1)), 5),
        "se_cl": round(se_mu, 5),
        "t_cl": round(t_cl, 3),
        "p_2s": round(p_2s, 6),
        "mde80": round(mde80, 5),
    }


def delta_sharpe_boot(r_base: np.ndarray, r_mod: np.ndarray, days: np.ndarray, n_boot: int = 2000, seed: int = 7) -> dict:
    """Day-aggregated Sharpe diff with circular/i.i.d. day block bootstrap CI95."""
    df_b = pd.DataFrame({"d": days, "b": r_base, "m": r_mod}).groupby("d")[["b", "m"]].sum()
    xb = df_b["b"].to_numpy(np.float64)
    xm = df_b["m"].to_numpy(np.float64)
    nd = len(xb)
    if nd < 20:
        return {"sh_base": 0.0, "sh_mod": 0.0, "dsh": 0.0, "ci95_lo": 0.0, "ci95_hi": 0.0}
    ann = math.sqrt(252.0)
    sb = float(xb.mean() / xb.std(ddof=1) * ann) if xb.std(ddof=1) > 1e-12 else 0.0
    sm = float(xm.mean() / xm.std(ddof=1) * ann) if xm.std(ddof=1) > 1e-12 else 0.0
    rng = np.random.default_rng(seed)
    boots = np.empty(n_boot, np.float64)
    for b in range(n_boot):
        idx = rng.integers(0, nd, size=nd)
        bb = xb[idx]
        mm = xm[idx]
        s_b = bb.mean() / bb.std(ddof=1) * ann if bb.std(ddof=1) > 1e-12 else 0.0
        s_m = mm.mean() / mm.std(ddof=1) * ann if mm.std(ddof=1) > 1e-12 else 0.0
        boots[b] = s_m - s_b
    return {
        "sh_base": round(sb, 3),
        "sh_mod": round(sm, 3),
        "dsh": round(sm - sb, 3),
        "ci95_lo": round(float(np.quantile(boots, 0.025)), 3),
        "ci95_hi": round(float(np.quantile(boots, 0.975)), 3),
    }


def summarize_exp_a(df_meta: pd.DataFrame, r_mat: np.ndarray, tp_label: str, n_perms: int = 10000) -> dict:
    base_br = r_mat[:, 0]
    costo = df_meta["costo"].to_numpy(np.float64)
    days = df_meta["ymd"].to_numpy(np.int64)
    years = df_meta["year"].to_numpy(np.int64)
    strats = df_meta["strat"].to_numpy(str)
    archs = df_meta["arch"].to_numpy(str)

    base_net = base_br - costo
    uniq_days, day_inv = np.unique(days, return_inverse=True)
    n_days = len(uniq_days)
    uniq_strats = sorted(set(strats.tolist()))

    # Build day_mat (n_days, 24) for rules 1..24
    day_mat = np.zeros((n_days, N_RULES - 1), dtype=np.float64)
    for rid in range(1, N_RULES):
        np.add.at(day_mat[:, rid - 1], day_inv, r_mat[:, rid] - base_br)

    obs_t_arr, max_null = _max_null_sign_flip(day_mat, n_perms, seed=20261231 + int(len(df_meta)))
    q95 = float(np.quantile(max_null, 0.95))
    q99 = float(np.quantile(max_null, 0.99))

    # Base stats
    base_stats = {
        "n_trades": int(len(base_br)),
        "n_days": int(n_days),
        "n_strats": len(uniq_strats),
        "r_bruto_mean": round(float(base_br.mean()), 5),
        "r_neto_mean": round(float(base_net.mean()), 5),
        "r_neto_q05": round(float(np.quantile(base_net, 0.05)), 4),
        "wr_pct": round(100.0 * float((base_net > 0).mean()), 2),
        "mde80_trade_pool": paired_stats_by_day(r_mat[:, 1] - base_br, days)["mde80"],
    }

    rules_out = []
    # Precompute strategy-level & archetype-level
    mom_mask = archs == "MOMENTUM_RUPTURA"
    rev_mask = archs == "REVERSION_MIEDO"

    for rid in range(1, N_RULES):
        nm = RULE_NAMES[rid]
        diff = r_mat[:, rid] - base_br
        mod_net = r_mat[:, rid] - costo
        st_pool = paired_stats_by_day(diff, days)
        t_null = float(obs_t_arr[rid - 1])
        p_max = float((1 + int((max_null >= abs(t_null)).sum())) / (n_perms + 1))

        # Per-strategy equal-weight mean & breadth
        strat_means = []
        strat_pos = 0
        por_strat = {}
        for s_nm in uniq_strats:
            m = strats == s_nm
            sm_val = float(diff[m].mean())
            strat_means.append(sm_val)
            if sm_val > 0.0:
                strat_pos += 1
            por_strat[s_nm] = round(sm_val, 4)

        # LOSO: worst delta if dropping any single strategy
        tot_sum = float(diff.sum())
        tot_n = len(diff)
        loso_means = []
        for s_nm in uniq_strats:
            m = strats == s_nm
            loso_means.append((tot_sum - float(diff[m].sum())) / max(1, tot_n - int(m.sum())))
        loso_min = float(min(loso_means))
        loso_max = float(max(loso_means))

        # LOYO: fraction of years positive
        yr_pos = 0
        yr_tot = 0
        yr_means = {}
        for y in sorted(set(years.tolist())):
            m = years == y
            if m.sum() >= 20:
                ym = float(diff[m].mean())
                yr_means[str(y)] = round(ym, 4)
                yr_tot += 1
                if ym > 0.0:
                    yr_pos += 1

        # Archetype split
        st_mom = paired_stats_by_day(diff[mom_mask], days[mom_mask]) if mom_mask.any() else {}
        st_rev = paired_stats_by_day(diff[rev_mask], days[rev_mask]) if rev_mask.any() else {}
        sh_cmp = delta_sharpe_boot(base_net, mod_net, days, n_boot=2000, seed=100 + rid)

        rules_out.append({
            "rule": nm,
            "family": RULE_FAMILY[nm],
            "r_bruto_mod": round(float(r_mat[:, rid].mean()), 5),
            "r_neto_mod": round(float(mod_net.mean()), 5),
            "wr_mod_pct": round(100.0 * float((mod_net > 0).mean()), 2),
            "q05_mod": round(float(np.quantile(mod_net, 0.05)), 4),
            "dr_mean": st_pool["mean"],
            "se_cl": st_pool["se_cl"],
            "t_cl_trade": st_pool["t_cl"],
            "t_day_sum": round(t_null, 3),
            "p_max_null": round(p_max, 5),
            "sig_q95": bool(abs(t_null) > q95),
            "mde80": st_pool["mde80"],
            "eqw_strat_dr": round(float(np.mean(strat_means)), 5),
            "breadth_pos": f"{strat_pos}/{len(uniq_strats)}",
            "strat_pos_cnt": int(strat_pos),
            "loso_min_dr": round(loso_min, 5),
            "loso_max_dr": round(loso_max, 5),
            "years_pos": f"{yr_pos}/{yr_tot}",
            "dsh": sh_cmp["dsh"],
            "sh_base": sh_cmp["sh_base"],
            "sh_mod": sh_cmp["sh_mod"],
            "dsh_ci95": [sh_cmp["ci95_lo"], sh_cmp["ci95_hi"]],
            "mom_dr": st_mom.get("mean", 0.0),
            "mom_t": st_mom.get("t_cl", 0.0),
            "mom_mde80": st_mom.get("mde80", 0.0),
            "rev_dr": st_rev.get("mean", 0.0),
            "rev_t": st_rev.get("t_cl", 0.0),
            "rev_mde80": st_rev.get("mde80", 0.0),
            "por_strat": por_strat,
            "por_anio": yr_means,
        })

    rules_out.sort(key=lambda r: r["dr_mean"], reverse=True)
    survivors_pos = [r["rule"] for r in rules_out if r["sig_q95"] and r["dr_mean"] > 0]
    survivors_neg = [r["rule"] for r in rules_out if r["sig_q95"] and r["dr_mean"] < 0]

    return {
        "tp_label": tp_label,
        "base": base_stats,
        "max_null": {
            "n_rules": N_RULES - 1,
            "n_perms": n_perms,
            "q95": round(q95, 3),
            "q99": round(q99, 3),
            "survivors_pos_gt_q95": survivors_pos,
            "survivors_neg_lt_neg_q95": survivors_neg,
        },
        "rules": rules_out,
    }


# ---------------------------------------------------------------------------
# 9. Main pipeline
# ---------------------------------------------------------------------------
def main() -> None:
    t0 = time.time()
    print("=== ESTUDIO GESTION DINAMICA SL <-> TP (PRECIO, TIEMPO, VOL HORIZ) — SOLO DESC ===", flush=True)

    # STEP 0A: Exact Martingale control (must PASS before touching real data!)
    sanity_0a = run_sanity_0a_martingale(n_paths=5000, n_bars=120, substeps=8)
    out_path = Path("/content/gestion_dinamica_sl_tp_desc.json")
    prop_path = Path("/content/prop_b2_series_desc.json")
    if not sanity_0a["passed"]:
        out_path.write_text(json.dumps({"sanity_0a_failed": True, "sanity_0a": sanity_0a}, indent=2), encoding="utf-8")
        raise RuntimeError(f"Sanity 0A Martingale FAILED: {sanity_0a['failed_rules']}")

    # Load 25 strategies from uploaded zip
    zip_fp = Path("/content/estrategias.zip")
    strat_dir = Path("/content/estrategias")
    strat_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_fp) as zf:
        zf.extractall(strat_dir)

    all_trades = []
    for gz in sorted(strat_dir.glob("*.csv.gz")):
        nm = gz.name.replace(".csv.gz", "")
        if nm in EXCL_STRATS:
            continue
        df = pd.read_csv(gz)
        assert "R_puntos" in df.columns, f"Missing R_puntos in {nm}"
        assert df["R_puntos"].dtype != bool, f"R_puntos is bool in {nm}"
        df["ymd"] = df["sesion"].astype(int)
        df = df[(df["ymd"] >= 20060101) & (df["ymd"] < HOLDOUT_PRIMERA_SESION_INT)].copy()
        blk = df["ymd"].map(a5_bloque)
        df = df[blk == "DESC"].copy()
        if df.empty:
            continue
        assert (df["R_puntos"].astype(float) > 0).all(), f"Non-positive R_puntos in {nm}"
        assert df["lado"].isin(["COMPRA", "VENTA"]).all(), f"Bad lado in {nm}"
        df["strat"] = nm
        df["arch"] = "MOMENTUM_RUPTURA" if nm in MOMENTUM_SET else "REVERSION_MIEDO"
        df["year"] = df["ymd"] // 10000
        df["side"] = np.where(df["lado"] == "COMPRA", 1, -1).astype(np.int8)
        df["p0"] = df["precio_entrada"].astype(float)
        df["p_exit_nat"] = df["precio_salida"].astype(float)
        df["r_pts"] = df["R_puntos"].astype(float)
        df["r_bruto_nat"] = df["R_bruto"].astype(float)
        df["costo"] = df["costo"].astype(float)
        df["stop_nat"] = df["stop"].astype(bool)
        df["ent_ns"] = pd.DatetimeIndex(pd.to_datetime(df["entra_ny"])).as_unit("ns").asi8
        df["sal_ns"] = pd.DatetimeIndex(pd.to_datetime(df["sale_ny"])).as_unit("ns").asi8
        all_trades.append(df[[
            "strat", "arch", "mercado", "ymd", "year", "side", "p0", "p_exit_nat",
            "r_pts", "r_bruto_nat", "costo", "stop_nat", "ent_ns", "sal_ns",
            "entra_ny", "sale_ny",
        ]])

    trades_df = pd.concat(all_trades, ignore_index=True)
    trades_df = trades_df.sort_values(["mercado", "ent_ns"]).reset_index(drop=True)
    print(f"[DATA] Loaded {len(trades_df)} DESC trades across {trades_df['strat'].nunique()} strategies and {trades_df['mercado'].nunique()} markets", flush=True)

    # Download & process market by market (memory-safe)
    dl_dir = Path("/content/m1_nt8")
    m1_markets = sorted(trades_df["mercado"].unique())

    # Accumulators
    meta_rows = []
    r_tp2_list = []
    r_tp1_list = []
    r_ov_list = []
    hv_m1_lookup: dict[tuple[str, int, str], dict] = {}
    parity_rows = []

    # Stage 0 accumulators: (2 + 1? Total, Mom, Rev) x 5 features x 4 bins
    feat_names = ["mae", "mfe", "tau", "hva", "hvf"]
    s0_counts = {g: {fn: np.zeros(4, np.int64) for fn in feat_names} for g in ("ALL", "MOMENTUM_RUPTURA", "REVERSION_MIEDO")}
    s0_hit_sum = {g: {fn: np.zeros(4, np.float64) for fn in feat_names} for g in ("ALL", "MOMENTUM_RUPTURA", "REVERSION_MIEDO")}
    s0_drift_sum = {g: {fn: np.zeros(4, np.float64) for fn in feat_names} for g in ("ALL", "MOMENTUM_RUPTURA", "REVERSION_MIEDO")}
    s0_cr_sum = {g: {fn: np.zeros(4, np.float64) for fn in feat_names} for g in ("ALL", "MOMENTUM_RUPTURA", "REVERSION_MIEDO")}

    # Store per-trade arrays for PROP_B2_LIMPIA native overlay + tick matching
    prop_b2_records = []

    for mkt in m1_markets:
        slug, fname = M1_SOURCE[mkt]
        fp = dl_file(slug, fname, dl_dir / mkt)
        ny_ns, o, h, l, c, v = leer_m1nt8(fp)
        sub = trades_df[trades_df["mercado"] == mkt].sort_values(["strat", "ent_ns"]).reset_index(drop=True)
        print(f"  [M1] {mkt:3}: {len(ny_ns):,} bars | {len(sub):4} DESC trades", flush=True)

        # Match indices & compute strictly causal V_ref per (strat, market)
        ent_idx = np.searchsorted(ny_ns, sub["ent_ns"].to_numpy(np.int64), side="left")
        sal_idx = np.searchsorted(ny_ns, sub["sal_ns"].to_numpy(np.int64), side="left")
        n_bars = len(ny_ns)

        # Track per-strategy causal rolling 20-trade median of weighted volume (shift(1)!)
        strat_hist_w: dict[str, list[float]] = {}
        strat_hist_bar_v: dict[str, list[float]] = {}

        matched_mkt = 0
        for row_i in range(len(sub)):
            row = sub.iloc[row_i]
            ie = int(ent_idx[row_i])
            if ie >= n_bars:
                continue
            # Require entry bar within 10 min of entra_ny
            if abs(int(ny_ns[ie]) - int(row["ent_ns"])) > 10 * 60 * 1_000_000_000:
                continue
            isf = int(sal_idx[row_i])
            if isf >= n_bars:
                isf = n_bars - 1
            if isf < ie:
                isf = ie
            # Also exclude if native exit timestamp is > 15 min off (missing bar / roll gap)
            if abs(int(ny_ns[isf]) - int(row["sal_ns"])) > 15 * 60 * 1_000_000_000:
                # Cap gracefully if gap is moderate? Better skip broken gaps for clean parity
                continue

            side = int(row["side"])
            p0 = float(row["p0"])
            r_pts = float(row["r_pts"])
            s_nm = str(row["strat"])
            arch = str(row["arch"])
            # Reject obvious roll-price mismatches (if M1 open/close nowhere near p0)
            bar_mid = 0.5 * (o[ie] + c[ie])
            if abs(bar_mid - p0) / r_pts > 0.75:
                continue

            # Causal V_ref from previous 20 completed trades in same (strat, mkt)
            hist_w = strat_hist_w.setdefault(s_nm, [])
            if len(hist_w) >= 10:
                v_ref = float(np.median(hist_w[-20:]))
            else:
                # Fallback: causal lookback of preceding 2000 M1 bars in same market
                j0 = max(0, ie - 2000)
                med_bv = float(np.median(v[j0:ie])) if ie > j0 else 10.0
                v_ref = max(1.0, med_bv * math.sqrt(max(1.0, float(isf - ie + 1))) * 2.0)

            # Use actual entry price p0 (and bar index ie+1..isf? Wait: check native parity first!)
            # Native CSV records entra_ny as bar open time; run from ie to isf using p0.
            rr_tp2 = np.empty(N_RULES, dtype=np.float64)
            rr_tp1 = np.empty(N_RULES, dtype=np.float64)
            sim_trade_all_rules(o, h, l, c, v, ie, isf, side, p0, r_pts, 2.0, v_ref, rr_tp2)
            sim_trade_all_rules(o, h, l, c, v, ie, isf, side, p0, r_pts, 1.0, v_ref, rr_tp1)

            # Native base parity (mode 0 = SL -1R, exit at isf)
            r_rec_nat, _, _, w_a, w_f, v_a, v_f = sim_trade_rule(
                o, h, l, c, v, ie, isf, side, p0, r_pts, 1e9, v_ref, 0
            )
            # Also track raw hold-to-exit for strategies without native stop
            r_rec_nostop = side * (c[isf] - p0) / r_pts
            r_nat_csv = float(row["r_bruto_nat"])
            has_nat_stop = bool(row["stop_nat"]) or (r_nat_csv <= -0.999)
            parity_rows.append({
                "strat": s_nm,
                "mkt": mkt,
                "r_csv": r_nat_csv,
                "r_m1_sl1": float(r_rec_nat),
                "r_m1_nostop": float(r_rec_nostop),
                "stop_nat": bool(row["stop_nat"]),
                "err_sl1": float(r_rec_nat - r_nat_csv),
                "err_nostop": float(r_rec_nostop - r_nat_csv),
            })

            # Overlay native (modes 0..11)
            rr_ov = np.empty(len(OVERLAY_NAMES), dtype=np.float64)
            for md in range(len(OVERLAY_NAMES)):
                rr_ov[md] = sim_trade_overlay_native(o, h, l, c, v, ie, isf, side, p0, r_pts, v_ref, md)

            # Stage 0 model-free drift audit on TP=2R
            rf, htp, ms, mcr, fs, fcr, ts, tcr, has, hacr, hfs, hfcr = sim_trade_stage0_profile(
                o, h, l, c, v, ie, isf, side, p0, r_pts, 2.0, v_ref
            )
            for grp in ("ALL", arch):
                for fn, seen_a, cr_a in (
                    ("mae", ms, mcr), ("mfe", fs, fcr), ("tau", ts, tcr), ("hva", has, hacr), ("hvf", hfs, hfcr)
                ):
                    for b in range(4):
                        if seen_a[b] == 1:
                            s0_counts[grp][fn][b] += 1
                            s0_hit_sum[grp][fn][b] += float(htp)
                            s0_cr_sum[grp][fn][b] += float(cr_a[b])
                            s0_drift_sum[grp][fn][b] += float(rf - cr_a[b])

            # Update causal history AFTER trade completes!
            hist_w.append(max(1.0, 0.5 * (w_a + w_f)))

            meta_rows.append({
                "strat": s_nm,
                "arch": arch,
                "mercado": mkt,
                "ymd": int(row["ymd"]),
                "year": int(row["year"]),
                "side": side,
                "p0": p0,
                "r_pts": r_pts,
                "costo": float(row["costo"]),
                "stop_nat": bool(row["stop_nat"]),
                "r_bruto_nat": r_nat_csv,
                "ent_ns": int(row["ent_ns"]),
                "sal_ns": int(row["sal_ns"]),
                "entra_ny": str(row["entra_ny"]),
                "sale_ny": str(row["sale_ny"]),
                "v_ref": v_ref,
                "w_adv_m1": float(w_a),
                "w_fav_m1": float(w_f),
                "v_adv_m1": float(v_a),
                "v_fav_m1": float(v_f),
            })
            r_tp2_list.append(rr_tp2)
            r_tp1_list.append(rr_tp1)
            r_ov_list.append(rr_ov)
            if s_nm in PROP_B2_SET:
                prop_b2_records.append({
                    "strat": s_nm,
                    "ymd": int(row["ymd"]),
                    "costo": float(row["costo"]),
                    "r_ov": rr_ov.tolist(),
                    "r_tp2": rr_tp2.tolist(),
                })
            # Save lookup for Exp C tick audit (2025-2026 DESC) — include mkt in key to avoid cross-market overwrite!
            if int(row["ymd"]) >= 20250101 and mkt in ("NQ", "ES", "GC", "YM", "6E", "6B"):
                key = (s_nm, mkt, int(row["ymd"]), str(row["entra_ny"]))
                hv_m1_lookup[key] = {
                    "mkt": mkt, "side": side, "p0": p0, "r_pts": r_pts,
                    "ent_ns": int(row["ent_ns"]), "sal_ns": int(row["sal_ns"]),
                    "v_ref": v_ref,
                    "w_adv_m1": float(w_a), "w_fav_m1": float(w_f),
                    "v_adv_m1": float(v_a), "v_fav_m1": float(v_f),
                    "r_m1_subset": {
                        "BASE": float(rr_tp2[0]),
                        "P_SL2TP_BE_50": float(rr_tp2[3]),
                        "P_TP2SL_BE_50": float(rr_tp2[8]),
                        "P_DUAL_SHRINK05_TIGHT05": float(rr_tp2[11]),
                        "V_ADV_TP_SHRINK_NORM": float(rr_tp2[19]),
                        "V_DUAL_NORM": float(rr_tp2[23]),
                    },
                }
            matched_mkt += 1

        print(f"    -> matched {matched_mkt}/{len(sub)} ({100.0*matched_mkt/max(1,len(sub)):.1f}%)", flush=True)
        del ny_ns, o, h, l, c, v
        fp.unlink(missing_ok=True)
        gc.collect()

    df_meta = pd.DataFrame(meta_rows)
    r_tp2 = np.vstack(r_tp2_list)
    r_tp1 = np.vstack(r_tp1_list)
    r_ov = np.vstack(r_ov_list)
    print(f"\n[MATCHED TOTAL] {len(df_meta)}/{len(trades_df)} trades ({100.0*len(df_meta)/len(trades_df):.1f}%)", flush=True)

    # -----------------------------------------------------------------------
    # SANITY 0B: Native reconstruction parity
    # -----------------------------------------------------------------------
    par_df = pd.DataFrame(parity_rows)
    sl_strats = ["RUPTURA_PREVIA", "ORO_MADRUGADA", "BCE_SIGUE", "SIGUE_FED", "C2VZ", "IBS_SESION", "SKEW25", "PCR30"]
    sub_sl = par_df[par_df["strat"].isin(sl_strats)]
    corr_sl = float(np.corrcoef(sub_sl["r_csv"], sub_sl["r_m1_sl1"])[0, 1]) if len(sub_sl) > 10 else 0.0
    bias_sl = float(sub_sl["err_sl1"].mean())
    mae_sl = float(sub_sl["err_sl1"].abs().mean())
    # Overall
    corr_all_sl = float(np.corrcoef(par_df["r_csv"], par_df["r_m1_sl1"])[0, 1])
    por_strat_par = {}
    for s_nm, grp in par_df.groupby("strat"):
        c_sl = float(np.corrcoef(grp["r_csv"], grp["r_m1_sl1"])[0, 1]) if (len(grp) > 5 and grp["r_csv"].std() > 1e-9) else 0.0
        c_ns = float(np.corrcoef(grp["r_csv"], grp["r_m1_nostop"])[0, 1]) if (len(grp) > 5 and grp["r_csv"].std() > 1e-9) else 0.0
        por_strat_par[s_nm] = {
            "n": int(len(grp)),
            "corr_sl1": round(c_sl, 4),
            "bias_sl1": round(float(grp["err_sl1"].mean()), 4),
            "corr_nostop": round(c_ns, 4),
            "bias_nostop": round(float(grp["err_nostop"].mean()), 4),
        }
    sanity_0b = {
        "n_total": int(len(par_df)),
        "sl_strats_n": int(len(sub_sl)),
        "sl_strats_corr": round(corr_sl, 4),
        "sl_strats_bias_r": round(bias_sl, 4),
        "sl_strats_mae_r": round(mae_sl, 4),
        "all_corr_sl1": round(corr_all_sl, 4),
        "por_strat": por_strat_par,
    }
    print(f"[SANITY 0B] SL-strats corr={corr_sl:.4f}, bias={bias_sl:+.4f} R, MAE={mae_sl:.4f} R | all_corr={corr_all_sl:.4f}", flush=True)

    # -----------------------------------------------------------------------
    # STAGE 0: Model-Free Conditional Drift Audit
    # -----------------------------------------------------------------------
    band_labels = {
        "mae": ["[0.00-0.25)", "[0.25-0.50)", "[0.50-0.75)", "[0.75-1.00)"],
        "mfe": ["[0.00-0.25)", "[0.25-0.50)", "[0.50-0.75)", "[0.75-1.00)"],
        "tau": ["[0.00-0.25)", "[0.25-0.50)", "[0.50-0.75)", "[0.75-1.00)"],
        "hva": ["[0.00-0.10)", "[0.10-0.30)", "[0.30-0.70)", "[0.70+)"],
        "hvf": ["[0.00-0.10)", "[0.10-0.30)", "[0.30-0.70)", "[0.70+)"],
    }
    stage0_out = {}
    for grp in ("ALL", "MOMENTUM_RUPTURA", "REVERSION_MIEDO"):
        stage0_out[grp] = {}
        for fn in feat_names:
            rows = []
            for b in range(4):
                cnt = int(s0_counts[grp][fn][b])
                if cnt == 0:
                    rows.append({"band": band_labels[fn][b], "n": 0})
                    continue
                p_tp = float(s0_hit_sum[grp][fn][b] / cnt)
                avg_cr = float(s0_cr_sum[grp][fn][b] / cnt)
                drift = float(s0_drift_sum[grp][fn][b] / cnt)
                # Random walk benchmark P(hit +2 before -1 | current = avg_cr)
                p_rw = max(0.0, min(1.0, (avg_cr - (-1.0)) / (2.0 - (-1.0))))
                rows.append({
                    "band": band_labels[fn][b],
                    "n": cnt,
                    "avg_c_rel_r": round(avg_cr, 4),
                    "p_win_emp_pct": round(100.0 * p_tp, 2),
                    "p_rw_bench_pct": round(100.0 * p_rw, 2),
                    "excess_win_pp": round(100.0 * (p_tp - p_rw), 2),
                    "cond_drift_r": round(drift, 4),
                })
            stage0_out[grp][fn] = rows

    # -----------------------------------------------------------------------
    # EXP A: Universal Bracket (TP=2R primary, TP=1R sensitivity)
    # -----------------------------------------------------------------------
    print("[EXP A] Summarizing TP=2R primary & TP=1R sensitivity with 10k max_null...", flush=True)
    exp_a_tp2 = summarize_exp_a(df_meta, r_tp2, "SL1_TP2", n_perms=10000)
    exp_a_tp1 = summarize_exp_a(df_meta, r_tp1, "SL1_TP1", n_perms=10000)
    print(f"  [EXP A TP=2R] q95={exp_a_tp2['max_null']['q95']} | pos_surv={exp_a_tp2['max_null']['survivors_pos_gt_q95']} | neg_surv={exp_a_tp2['max_null']['survivors_neg_lt_neg_q95']}", flush=True)
    for r in exp_a_tp2["rules"][:5]:
        print(f"    TOP {r['rule']:26} dR={r['dr_mean']:+.5f} t_cl={r['t_cl_trade']:+6.2f} dSh={r['dsh']:+.3f} breadth={r['breadth_pos']} loso_min={r['loso_min_dr']:+.4f} q95={r['sig_q95']}", flush=True)
    print(f"  [EXP A TP=1R] q95={exp_a_tp1['max_null']['q95']} | pos_surv={exp_a_tp1['max_null']['survivors_pos_gt_q95']}", flush=True)

    # -----------------------------------------------------------------------
    # EXP B: Overlay on Native Exit (all 25 + subset of 11 native-stop strats)
    # -----------------------------------------------------------------------
    print("[EXP B] Summarizing Native-Exit Overlay...", flush=True)
    days_all = df_meta["ymd"].to_numpy(np.int64)
    costo_all = df_meta["costo"].to_numpy(np.float64)
    strats_all = df_meta["strat"].to_numpy(str)
    nat_stop_strats = sorted(set(df_meta.loc[df_meta["stop_nat"], "strat"].tolist()))

    def summarize_ov(mask, label):
        r_b = r_ov[mask, 0]
        c_m = costo_all[mask]
        d_m = days_all[mask]
        s_m = strats_all[mask]
        u_s = sorted(set(s_m.tolist()))
        rows = []
        base_net = r_b - c_m
        for md, nm in enumerate(OVERLAY_NAMES):
            if md == 0:
                continue
            diff = r_ov[mask, md] - r_b
            mod_net = r_ov[mask, md] - c_m
            st = paired_stats_by_day(diff, d_m)
            sh = delta_sharpe_boot(base_net, mod_net, d_m, n_boot=1500, seed=300 + md)
            pos_s = sum(1 for sn in u_s if float(diff[s_m == sn].mean()) > 0)
            rows.append({
                "mode": nm,
                "dr_mean": st["mean"],
                "t_cl": st["t_cl"],
                "p_2s": st["p_2s"],
                "dsh": sh["dsh"],
                "dsh_ci95": [sh["ci95_lo"], sh["ci95_hi"]],
                "breadth": f"{pos_s}/{len(u_s)}",
                "r_neto_mod": round(float(mod_net.mean()), 5),
                "q05_mod": round(float(np.quantile(mod_net, 0.05)), 4),
            })
        rows.sort(key=lambda x: x["dr_mean"], reverse=True)
        return {
            "label": label,
            "n": int(mask.sum()),
            "base_r_neto": round(float(base_net.mean()), 5),
            "base_q05": round(float(np.quantile(base_net, 0.05)), 4),
            "modes": rows,
        }

    exp_b = {
        "ALL_25": summarize_ov(np.ones(len(df_meta), bool), "ALL_25 (SL=1R ref + native time)"),
        "NATIVE_STOP_STRATS": summarize_ov(df_meta["strat"].isin(nat_stop_strats).to_numpy(), f"{len(nat_stop_strats)} strats with native stop"),
        "MOMENTUM_RUPTURA": summarize_ov((df_meta["arch"] == "MOMENTUM_RUPTURA").to_numpy(), "MOMENTUM_RUPTURA"),
        "REVERSION_MIEDO": summarize_ov((df_meta["arch"] == "REVERSION_MIEDO").to_numpy(), "REVERSION_MIEDO"),
    }

    # Export daily PROP_B2_LIMPIA series for local --estres-vivo
    pb_df = pd.DataFrame([
        {
            "ymd": r["ymd"],
            "strat": r["strat"],
            "costo": r["costo"],
            **{f"ov_{OVERLAY_NAMES[k]}": r["r_ov"][k] - r["costo"] for k in range(len(OVERLAY_NAMES))},
            **{f"tp2_{RULE_NAMES[k]}": r["r_tp2"][k] - r["costo"] for k in (0, 1, 3, 6, 8, 11, 13, 15, 17, 19, 23)},
        }
        for r in prop_b2_records
    ])
    daily_pb = {}
    if not pb_df.empty:
        num_df = pb_df.drop(columns=["strat", "costo"], errors="ignore")
        g_sum = num_df.groupby("ymd").sum()
        g_neg = num_df.groupby("ymd").agg(lambda s: float(np.minimum(s.to_numpy(float), 0.0).sum()))
        daily_pb = {
            "ymds": g_sum.index.astype(int).tolist(),
            "sum": {col: np.round(g_sum[col].to_numpy(float), 5).tolist() for col in g_sum.columns},
            "neg": {col: np.round(g_neg[col].to_numpy(float), 5).tolist() for col in g_neg.columns},
        }
    prop_path.write_text(json.dumps(daily_pb, ensure_ascii=False), encoding="utf-8")

    # Checkpoint save Exp A + Exp B BEFORE Exp C (prevents losing results if ticks OOM)
    partial_out = {
        "generado_utc": pd.Timestamp.now("UTC").isoformat(),
        "particion": "SOLO DESC A5 (< 2026-09-30T22:00:00Z); CERO REP, CERO HOLDOUT, CERO EMBARGO, CERO >= 2026-10-01",
        "elapsed_s": round(time.time() - t0, 1),
        "n_trades_loaded": int(len(trades_df)),
        "n_trades_matched_m1": int(len(df_meta)),
        "sanity_0a_martingale": sanity_0a,
        "sanity_0b_native_parity": sanity_0b,
        "stage_0_model_free_drift": stage0_out,
        "exp_a_tp2_primary": exp_a_tp2,
        "exp_a_tp1_sensitivity": exp_a_tp1,
        "exp_b_native_overlay": exp_b,
        "exp_c_tick_parity": {"status": "PENDING"},
    }
    out_path.write_text(json.dumps(partial_out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[CHECKPOINT] Saved Exp A+B to {out_path} ({out_path.stat().st_size} B)", flush=True)

    # -----------------------------------------------------------------------
    # EXP C: Exact Tick Parity Audit (edgelab-ticks-nt8-canonical) — RAM-SAFE row-group streaming
    # -----------------------------------------------------------------------
    print("[EXP C] Inspecting & auditing edgelab-ticks-nt8-canonical (2025-2026 DESC, row-group streaming)...", flush=True)
    tick_audit: dict[str, Any] = {"status": "PENDING"}
    try:
        import pyarrow.parquet as pq
        t_slug = "nicolasbuttaro/edgelab-ticks-nt8-canonical"
        t_files = list_all_kaggle_files(t_slug)
        parquets = [f for f in t_files if f.lower().endswith(".parquet")]
        print(f"  Canonical tick dataset has {len(t_files)} total files, {len(parquets)} parquets", flush=True)
        map_root = {"MNQ": "NQ", "NQ": "NQ", "MES": "ES", "ES": "ES", "MGC": "GC", "GC": "GC", "MYM": "YM", "YM": "YM", "6E": "6E", "6B": "6B"}
        cand_files = []
        for f in parquets:
            bn = Path(f).name.upper()
            if "_12-26_" in bn:
                continue  # post-holdout contract
            root_found = None
            for pref, mkt in map_root.items():
                if bn.startswith(pref + "_") or bn.startswith(pref + " "):
                    root_found = mkt
                    break
            if root_found is not None:
                cand_files.append((root_found, f))
        print(f"  Matched {len(cand_files)} pre-holdout candidate contract parquets: {[Path(f).name for _, f in cand_files[:12]]}", flush=True)

        tick_dir = Path("/content/ticks_canon")
        subset_rules = [
            (0, "BASE"),
            (3, "P_SL2TP_BE_50"),
            (8, "P_TP2SL_BE_50"),
            (11, "P_DUAL_SHRINK05_TIGHT05"),
            (19, "V_ADV_TP_SHRINK_NORM"),
            (23, "V_DUAL_NORM"),
        ]
        tick_pairs = []
        schema_seen = {}

        by_mkt: dict[str, list[tuple[tuple, dict]]] = {}
        for ky, val in hv_m1_lookup.items():
            by_mkt.setdefault(val["mkt"], []).append((ky, val))
        print(f"  Candidate 2025-2026 DESC trades by market: { {k: len(v) for k, v in sorted(by_mkt.items())} }", flush=True)

        for mkt_t, tf in cand_files:
            if mkt_t not in by_mkt:
                continue
            cands = by_mkt[mkt_t]
            print(f"  DL tick {tf} (for {mkt_t}, {len(cands)} candidate trades)...", flush=True)
            lp = dl_file(t_slug, tf, tick_dir / mkt_t)
            pf = pq.ParquetFile(lp)
            names = pf.schema_arrow.names
            cols_l = {col.lower(): col for col in names}
            if mkt_t not in schema_seen:
                schema_seen[mkt_t] = list(names)
            ts_col = next((cols_l[k] for k in ("ts_utc_ns", "timestamp_ns", "ts_ns", "datetime", "timestamp", "time", "ts") if k in cols_l), None)
            px_col = next((cols_l[k] for k in ("price", "last", "close", "px") if k in cols_l), None)
            vl_col = next((cols_l[k] for k in ("volume", "vol", "qty", "size") if k in cols_l), None)
            if ts_col is None or px_col is None:
                print(f"    [SKIP] Missing ts/px column in {tf}: {names}", flush=True)
                lp.unlink(missing_ok=True)
                continue
            use_cols = [c for c in (ts_col, px_col, vl_col) if c is not None]
            # Per-trade window slices collected across row groups (RAM < 100 MB!)
            win_pad = 60 * 1_000_000_000
            buf_t: dict[int, list[np.ndarray]] = {}
            buf_p: dict[int, list[np.ndarray]] = {}
            buf_v: dict[int, list[np.ndarray]] = {}
            e_arr_c = np.array([val["ent_ns"] for _, val in cands], np.int64)
            s_arr_c = np.array([val["sal_ns"] for _, val in cands], np.int64)

            for rg in range(pf.num_row_groups):
                tbl = pf.read_row_group(rg, columns=use_cols)
                sr = tbl.column(ts_col).to_pandas()
                if np.issubdtype(sr.dtype, np.integer):
                    t_raw = pd.DatetimeIndex(pd.to_datetime(sr.to_numpy(np.int64), unit="ns", utc=True)).as_unit("ns")
                else:
                    t_raw = pd.DatetimeIndex(pd.to_datetime(sr, utc=True)).as_unit("ns")
                ok_h = t_raw.asi8 < HOLDOUT_APERTURA_UTC_NS
                if not ok_h.any():
                    del tbl, sr, t_raw
                    continue
                t_raw = t_raw[ok_h]
                ny_rg = t_raw.tz_convert("America/New_York").tz_localize(None).as_unit("ns").asi8
                rg_min, rg_max = int(ny_rg.min()), int(ny_rg.max())
                hits = np.nonzero((s_arr_c + win_pad >= rg_min) & (e_arr_c - win_pad <= rg_max))[0]
                if len(hits) == 0:
                    del tbl, sr, t_raw, ny_rg
                    continue
                px_rg = tbl.column(px_col).to_numpy(zero_copy_only=False).astype(np.float64)[ok_h]
                vl_rg = (
                    tbl.column(vl_col).to_numpy(zero_copy_only=False).astype(np.float64)[ok_h]
                    if vl_col is not None else np.ones(len(px_rg), np.float64)
                )
                for hi in hits:
                    m_w = (ny_rg >= e_arr_c[hi] - win_pad) & (ny_rg <= s_arr_c[hi] + win_pad)
                    if m_w.any():
                        buf_t.setdefault(int(hi), []).append(ny_rg[m_w])
                        buf_p.setdefault(int(hi), []).append(px_rg[m_w])
                        buf_v.setdefault(int(hi), []).append(vl_rg[m_w])
                del tbl, sr, t_raw, ny_rg, px_rg, vl_rg

            matched_c = 0
            for hi, ts_parts in buf_t.items():
                ky, info = cands[hi]
                ny_t_ns = np.concatenate(ts_parts)
                px_arr = np.concatenate(buf_p[hi])
                vl_arr = np.concatenate(buf_v[hi])
                order_t = np.argsort(ny_t_ns, kind="mergesort")
                ny_t_ns = ny_t_ns[order_t]
                px_arr = np.ascontiguousarray(px_arr[order_t])
                vl_arr = np.ascontiguousarray(np.where(np.isfinite(vl_arr[order_t]) & (vl_arr[order_t] > 0), vl_arr[order_t], 0.0))
                i0 = int(np.searchsorted(ny_t_ns, info["ent_ns"], side="left"))
                i1 = int(np.searchsorted(ny_t_ns, info["sal_ns"], side="right")) - 1
                if i0 >= len(ny_t_ns) or i1 <= i0 + 5:
                    continue
                if abs(px_arr[i0] - info["p0"]) / info["r_pts"] > 0.5:
                    continue
                if abs(ny_t_ns[i0] - info["ent_ns"]) > 60 * 1_000_000_000:
                    continue
                rec = {
                    "strat": ky[0], "mkt": ky[1], "ymd": ky[2],
                    "w_adv_m1": info["w_adv_m1"], "w_fav_m1": info["w_fav_m1"],
                    "v_adv_m1": info["v_adv_m1"], "v_fav_m1": info["v_fav_m1"],
                }
                for rid, rname in subset_rules:
                    rt, wa_t, wf_t, va_t, vf_t = sim_trade_ticks(
                        px_arr, vl_arr, i0, i1, info["side"], info["p0"], info["r_pts"], 2.0, info["v_ref"], rid
                    )
                    rec[f"dr_tk_{rname}"] = float(rt)
                    rec[f"dr_m1_{rname}"] = info["r_m1_subset"][rname]
                    if rid == 0:
                        rec["w_adv_tk"] = float(wa_t)
                        rec["w_fav_tk"] = float(wf_t)
                        rec["v_adv_tk"] = float(va_t)
                        rec["v_fav_tk"] = float(vf_t)
                tick_pairs.append(rec)
                matched_c += 1
            print(f"    -> matched {matched_c} trades tick-by-tick (row-group safe)", flush=True)
            del pf, buf_t, buf_p, buf_v
            lp.unlink(missing_ok=True)
            gc.collect()

        if len(tick_pairs) >= 10:
            tp_df = pd.DataFrame(tick_pairs)
            # Deduplicate if two contracts overlapped (keep closest volume ratio)
            tp_df["hv_ratio"] = np.abs(np.log((tp_df["v_adv_tk"] + tp_df["v_fav_tk"] + 1.0) / (tp_df["v_adv_m1"] + tp_df["v_fav_m1"] + 1.0)))
            tp_df = tp_df.sort_values("hv_ratio").drop_duplicates(subset=["strat", "mkt", "ymd"]).reset_index(drop=True)
            hv_corr = {}
            for col_b in ("w_adv", "w_fav", "v_adv", "v_fav"):
                a = tp_df[f"{col_b}_m1"].to_numpy(float)
                b = tp_df[f"{col_b}_tk"].to_numpy(float)
                ok_ab = (a > 0) | (b > 0)
                if ok_ab.sum() >= 5:
                    sp = float(pd.Series(a[ok_ab]).corr(pd.Series(b[ok_ab]), method="spearman"))
                    pe = float(np.corrcoef(a[ok_ab], b[ok_ab])[0, 1]) if (a[ok_ab].std() > 0 and b[ok_ab].std() > 0) else 0.0
                    # Scale-normalized MAE
                    rel_mae = float(np.median(np.abs(a[ok_ab] - b[ok_ab]) / np.maximum(b[ok_ab], 1.0)))
                    hv_corr[col_b] = {"spearman": round(sp, 4), "pearson": round(pe, 4), "med_rel_err": round(rel_mae, 4)}
            rule_par = {}
            base_tk = tp_df["dr_tk_BASE"].to_numpy(float)
            base_m1 = tp_df["dr_m1_BASE"].to_numpy(float)
            for rid, rname in subset_rules:
                tk_v = tp_df[f"dr_tk_{rname}"].to_numpy(float)
                m1_v = tp_df[f"dr_m1_{rname}"].to_numpy(float)
                d_tk = tk_v - base_tk
                d_m1 = m1_v - base_m1
                rule_par[rname] = {
                    "mean_r_tk": round(float(tk_v.mean()), 4),
                    "mean_r_m1": round(float(m1_v.mean()), 4),
                    "mean_diff_tk": round(float(d_tk.mean()), 4),
                    "mean_diff_m1": round(float(d_m1.mean()), 4),
                    "mean_abs_gap_dr": round(float(np.abs(d_tk - d_m1).mean()), 4),
                }
            tick_audit = {
                "status": "OK",
                "n_trades_matched": int(len(tp_df)),
                "markets": tp_df["mkt"].value_counts().to_dict(),
                "schema_seen": schema_seen,
                "hv_m1_vs_tick_corr": hv_corr,
                "rule_parity_tick_vs_m1": rule_par,
            }
        else:
            tick_audit = {
                "status": "LOW_OVERLAP",
                "n_trades_matched": int(len(tick_pairs)),
                "schema_seen": schema_seen,
                "cand_files_count": len(cand_files),
            }
        print(f"  [EXP C] status={tick_audit['status']} n={tick_audit['n_trades_matched']}", flush=True)
    except Exception as exc:
        tick_audit = {"status": "ERROR", "error": repr(exc)}
        print(f"  [EXP C WARN] {exc!r}", flush=True)

    # Save full output
    out = {
        "generado_utc": pd.Timestamp.now("UTC").isoformat(),
        "particion": "SOLO DESC A5 (< 2026-09-30T22:00:00Z); CERO REP, CERO HOLDOUT, CERO EMBARGO, CERO >= 2026-10-01",
        "elapsed_s": round(time.time() - t0, 1),
        "n_trades_loaded": int(len(trades_df)),
        "n_trades_matched_m1": int(len(df_meta)),
        "sanity_0a_martingale": sanity_0a,
        "sanity_0b_native_parity": sanity_0b,
        "stage_0_model_free_drift": stage0_out,
        "exp_a_tp2_primary": exp_a_tp2,
        "exp_a_tp1_sensitivity": exp_a_tp1,
        "exp_b_native_overlay": exp_b,
        "exp_c_tick_parity": tick_audit,
    }
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[SAVED] {out_path} ({out_path.stat().st_size} B) in {time.time()-t0:.1f}s", flush=True)
    print(f"[SAVED] {prop_path} ({prop_path.stat().st_size} B)", flush=True)


if __name__ == "__main__":
    main()
