"""Motor Swing Multi-Activo CME D1 Enfocado en Props (MOTOR_SWING_MULTIACTIVO_PROP).

Evalua 14 futuros CME en 5 clases (Equity, Metals, Energy, Bonds, FX) desde datos reales M1NT8
agregados a barras diarias de sesion CME (<= 2026-09-29; HOLDOUT A5 y >= 2026-10-01 sellados).
Implementa 5 mecanismos D1 estrictamente causales (shift-1) con unidad de riesgo R = 2.0 * ATR20_prev,
ejecucion conservadora K40 (prioridad SL y hueco de apertura), friccion canonica K34 (con permiso
explicito K33 en estimados) y seleccion walk-forward causal decorrelacionada con topes por clase.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from numba import njit

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.research import sqx_catalogo as Q  # noqa: E402
from m1_largo import cargar as cargar_m1  # noqa: E402

CLASE_ACTIVO: dict[str, str] = {
    "ES": "Equity",
    "NQ": "Equity",
    "YM": "Equity",
    "RTY": "Equity",
    "EMD": "Equity",
    "GC": "Metals",
    "SI": "Metals",
    "HG": "Metals",
    "CL": "Energy",
    "NG": "Energy",
    "ZB": "Bonds",
    "ZN": "Bonds",
    "6E": "FX",
    "6B": "FX",
}
INSTRUMENTOS_SWING: tuple[str, ...] = tuple(CLASE_ACTIVO.keys())
MECANISMOS_SWING: tuple[str, ...] = (
    "SWING_TSMOM_3H",
    "SWING_DONCHIAN_55_20",
    "SWING_IBS_LONG_TREND",
    "SWING_TOM_LONG",
    "SWING_VOL_EXP_CONT",
)


def _marcar_tom_mes(fechas_int: np.ndarray) -> np.ndarray:
    """Devuelve (is_tom_start, is_tom_end, in_tom) para ventana [ultimos 2, primeros 2] dias habiles."""
    n = len(fechas_int)
    ym = fechas_int // 100
    in_tom = np.zeros(n, dtype=np.int8)
    tom_start = np.zeros(n, dtype=np.int8)
    tom_end = np.zeros(n, dtype=np.int8)
    if n < 4:
        return tom_start, tom_end, in_tom

    # Inicio y fin de cada mes en el calendario de sesiones reales
    starts = np.flatnonzero(np.r_[True, ym[1:] != ym[:-1]])
    ends = np.r_[starts[1:] - 1, n - 1]
    for m_idx in range(len(starts) - 1):
        e_prev = int(ends[m_idx])
        s_next = int(starts[m_idx + 1])
        i0 = max(int(starts[m_idx]), e_prev - 1)
        i1 = min(int(ends[m_idx + 1]), s_next + 1)
        if i1 >= i0:
            in_tom[i0 : i1 + 1] = 1
            tom_start[i0] = 1
            tom_end[i1] = 1
    return tom_start, tom_end, in_tom


@njit(cache=False)
def _acumular_trade_mtm(
    i0: int,
    i1: int,
    side: int,
    entry_px: float,
    exit_px: float,
    rg: float,
    fric_pts: float,
    o: np.ndarray,
    h: np.ndarray,
    l: np.ndarray,
    c: np.ndarray,
    mtm_net: np.ndarray,
    low_net: np.ndarray,
) -> float:
    """Reparto telescopico exacto en R netos (incluyendo minimo intradia K40)."""
    fric_r = fric_pts / rg
    r_tr = side * (exit_px - entry_px) / rg - fric_r
    v_prev = 0.0
    for k in range(i0, i1 + 1):
        v_curr = r_tr if k == i1 else (side * (c[k] - entry_px) / rg - fric_r)
        dv = v_curr - v_prev
        adv_px = l[k] if side == 1 else h[k]
        if k == i0:
            d_low = min(dv, side * (adv_px - entry_px) / rg - fric_r)
        else:
            d_low = min(dv, side * (adv_px - c[k - 1]) / rg)
        if k == i1 and dv < d_low:
            d_low = dv
        mtm_net[k] += dv
        low_net[k] += min(d_low, dv)
        v_prev = v_curr
    return r_tr


@njit(cache=False)
def _eval_5_mecanismos_d1(
    o: np.ndarray,
    h: np.ndarray,
    l: np.ndarray,
    c: np.ndarray,
    tom_start: np.ndarray,
    tom_end: np.ndarray,
    fric_pts: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Evalua los 5 mecanismos D1 causales para un activo con stop R = 2.0 * ATR20_prev."""
    n = len(o)
    mtm_net = np.zeros((5, n), dtype=np.float64)
    mtm_br = np.zeros((5, n), dtype=np.float64)
    low_net = np.zeros((5, n), dtype=np.float64)
    dummy_low = np.zeros(n, dtype=np.float64)
    tr_exit_idx = np.full((5, n), -1, dtype=np.int32)
    tr_r_net = np.zeros((5, n), dtype=np.float64)
    n_tr = np.zeros(5, dtype=np.int32)
    # tr_r_net stores trades linearly up to n slots in row m using tr_exit_idx[m, k] as exit bar

    # True Range y ATR5 / ATR20 / SMA200 causales
    tr = np.empty(n, dtype=np.float64)
    tr[0] = h[0] - l[0]
    for t in range(1, n):
        r1 = h[t] - l[t]
        r2 = abs(h[t] - c[t - 1])
        r3 = abs(l[t] - c[t - 1])
        tr[t] = max(r1, max(r2, r3))

    atr20 = np.full(n, np.nan, dtype=np.float64)
    atr5 = np.full(n, np.nan, dtype=np.float64)
    sma200 = np.full(n, np.nan, dtype=np.float64)
    s_tr20 = 0.0
    s_tr5 = 0.0
    s_c200 = 0.0
    for t in range(n):
        s_tr20 += tr[t]
        s_tr5 += tr[t]
        s_c200 += c[t]
        if t >= 20:
            s_tr20 -= tr[t - 20]
        if t >= 19:
            atr20[t] = s_tr20 / 20.0
        if t >= 5:
            s_tr5 -= tr[t - 5]
        if t >= 4:
            atr5[t] = s_tr5 / 5.0
        if t >= 200:
            s_c200 -= c[t - 200]
        if t >= 199:
            sma200[t] = s_c200 / 200.0

    # --- 0. SWING_TSMOM_3H ---
    pos_prev = 0.0
    tr0_cnt = 0
    for t in range(127, n):
        a20 = atr20[t - 1]
        if not np.isfinite(a20) or a20 <= 0.0:
            pos_prev = 0.0
            continue
        rg = 2.0 * a20
        s21 = 1.0 if c[t - 1] > c[t - 22] else (-1.0 if c[t - 1] < c[t - 22] else 0.0)
        s63 = 1.0 if c[t - 1] > c[t - 64] else (-1.0 if c[t - 1] < c[t - 64] else 0.0)
        s126 = 1.0 if c[t - 1] > c[t - 127] else (-1.0 if c[t - 1] < c[t - 127] else 0.0)
        pos_t = (s21 + s63 + s126) / 3.0
        d_pos = abs(pos_t - pos_prev)
        pnl_br = pos_prev * (o[t] - c[t - 1]) + pos_t * (c[t] - o[t])
        cost_t = 0.5 * fric_pts * d_pos
        r_b = pnl_br / rg
        r_n = (pnl_br - cost_t) / rg
        adv_intra = 0.0
        if pos_t > 0.0:
            adv_intra = pos_t * (l[t] - o[t])
        elif pos_t < 0.0:
            adv_intra = pos_t * (h[t] - o[t])
        d_low_day = pos_prev * (o[t] - c[t - 1]) + min(pos_t * (c[t] - o[t]), adv_intra)
        mtm_br[0, t] = r_b
        mtm_net[0, t] = r_n
        low_net[0, t] = min(r_n, (d_low_day - cost_t) / rg)
        if d_pos > 0.0:
            tr_exit_idx[0, tr0_cnt] = t
            tr_r_net[0, tr0_cnt] = r_n
            tr0_cnt += 1
        pos_prev = pos_t
    n_tr[0] = tr0_cnt

    # --- 1. SWING_DONCHIAN_55_20 ---
    side = 0
    i0 = -1
    ent = 0.0
    rg_tr = 0.0
    stop_px = 0.0
    cnt = 0
    for t in range(56, n):
        a20 = atr20[t - 1]
        if side != 0:
            exit_flag = False
            ex_px = c[t]
            # K40 gap-open stop primero
            if side == 1 and o[t] <= stop_px:
                exit_flag, ex_px = True, o[t]
            elif side == -1 and o[t] >= stop_px:
                exit_flag, ex_px = True, o[t]
            else:
                # Salida por canal opuesto 20d al cierre t-1 -> ejecuta en o[t]
                if side == 1:
                    lo20 = l[t - 21]
                    for j in range(t - 20, t - 1):
                        if l[j] < lo20:
                            lo20 = l[j]
                    if c[t - 1] < lo20:
                        exit_flag, ex_px = True, o[t]
                else:
                    hi20 = h[t - 21]
                    for j in range(t - 20, t - 1):
                        if h[j] > hi20:
                            hi20 = h[j]
                    if c[t - 1] > hi20:
                        exit_flag, ex_px = True, o[t]
            # Stop intradia K40 si sigue abierto
            if not exit_flag:
                if side == 1 and l[t] <= stop_px:
                    exit_flag, ex_px = True, stop_px
                elif side == -1 and h[t] >= stop_px:
                    exit_flag, ex_px = True, stop_px
            if exit_flag:
                r_net = _acumular_trade_mtm(i0, t, side, ent, ex_px, rg_tr, fric_pts, o, h, l, c, mtm_net[1], low_net[1])
                _acumular_trade_mtm(i0, t, side, ent, ex_px, rg_tr, 0.0, o, h, l, c, mtm_br[1], dummy_low)
                tr_exit_idx[1, cnt] = t
                tr_r_net[1, cnt] = r_net
                cnt += 1
                side = 0

        if side == 0 and np.isfinite(a20) and a20 > 0.0:
            hi55 = h[t - 56]
            lo55 = l[t - 56]
            for j in range(t - 55, t - 1):
                if h[j] > hi55:
                    hi55 = h[j]
                if l[j] < lo55:
                    lo55 = l[j]
            new_side = 1 if c[t - 1] > hi55 else (-1 if c[t - 1] < lo55 else 0)
            if new_side != 0:
                side = new_side
                i0 = t
                ent = o[t]
                rg_tr = 2.0 * a20
                stop_px = ent - side * rg_tr
                if (side == 1 and l[t] <= stop_px) or (side == -1 and h[t] >= stop_px):
                    ex_px = stop_px
                    r_net = _acumular_trade_mtm(i0, t, side, ent, ex_px, rg_tr, fric_pts, o, h, l, c, mtm_net[1], low_net[1])
                    _acumular_trade_mtm(i0, t, side, ent, ex_px, rg_tr, 0.0, o, h, l, c, mtm_br[1], dummy_low)
                    tr_exit_idx[1, cnt] = t
                    tr_r_net[1, cnt] = r_net
                    cnt += 1
                    side = 0
    if side != 0:
        r_net = _acumular_trade_mtm(i0, n - 1, side, ent, c[n - 1], rg_tr, fric_pts, o, h, l, c, mtm_net[1], low_net[1])
        _acumular_trade_mtm(i0, n - 1, side, ent, c[n - 1], rg_tr, 0.0, o, h, l, c, mtm_br[1], dummy_low)
        tr_exit_idx[1, cnt] = n - 1
        tr_r_net[1, cnt] = r_net
        cnt += 1
    n_tr[1] = cnt

    # --- 2. SWING_IBS_LONG_TREND ---
    side = 0
    i0 = -1
    ent = 0.0
    rg_tr = 0.0
    stop_px = 0.0
    cnt = 0
    for t in range(200, n):
        if side == 1:
            exit_flag = False
            ex_px = c[t]
            if o[t] <= stop_px:
                exit_flag, ex_px = True, o[t]
            elif l[t] <= stop_px:
                exit_flag, ex_px = True, stop_px
            elif c[t] > h[t - 1] or (t - i0) >= 4:
                exit_flag, ex_px = True, c[t]
            if exit_flag:
                r_net = _acumular_trade_mtm(i0, t, 1, ent, ex_px, rg_tr, fric_pts, o, h, l, c, mtm_net[2], low_net[2])
                _acumular_trade_mtm(i0, t, 1, ent, ex_px, rg_tr, 0.0, o, h, l, c, mtm_br[2], dummy_low)
                tr_exit_idx[2, cnt] = t
                tr_r_net[2, cnt] = r_net
                cnt += 1
                side = 0
            continue

        a20 = atr20[t - 1]
        s200 = sma200[t - 1]
        rng_prev = h[t - 1] - l[t - 1]
        if np.isfinite(a20) and a20 > 0.0 and np.isfinite(s200) and rng_prev > 0.0:
            ibs_prev = (c[t - 1] - l[t - 1]) / rng_prev
            if ibs_prev < 0.25 and c[t - 1] > s200:
                side = 1
                i0 = t
                ent = o[t]
                rg_tr = 2.0 * a20
                stop_px = ent - rg_tr
                if l[t] <= stop_px:
                    r_net = _acumular_trade_mtm(i0, t, 1, ent, stop_px, rg_tr, fric_pts, o, h, l, c, mtm_net[2], low_net[2])
                    _acumular_trade_mtm(i0, t, 1, ent, stop_px, rg_tr, 0.0, o, h, l, c, mtm_br[2], dummy_low)
                    tr_exit_idx[2, cnt] = t
                    tr_r_net[2, cnt] = r_net
                    cnt += 1
                    side = 0
                elif c[t] > h[t - 1]:
                    r_net = _acumular_trade_mtm(i0, t, 1, ent, c[t], rg_tr, fric_pts, o, h, l, c, mtm_net[2], low_net[2])
                    _acumular_trade_mtm(i0, t, 1, ent, c[t], rg_tr, 0.0, o, h, l, c, mtm_br[2], dummy_low)
                    tr_exit_idx[2, cnt] = t
                    tr_r_net[2, cnt] = r_net
                    cnt += 1
                    side = 0
    if side == 1:
        r_net = _acumular_trade_mtm(i0, n - 1, 1, ent, c[n - 1], rg_tr, fric_pts, o, h, l, c, mtm_net[2], low_net[2])
        _acumular_trade_mtm(i0, n - 1, 1, ent, c[n - 1], rg_tr, 0.0, o, h, l, c, mtm_br[2], dummy_low)
        tr_exit_idx[2, cnt] = n - 1
        tr_r_net[2, cnt] = r_net
        cnt += 1
    n_tr[2] = cnt

    # --- 3. SWING_TOM_LONG ---
    side = 0
    i0 = -1
    ent = 0.0
    rg_tr = 0.0
    stop_px = 0.0
    cnt = 0
    for t in range(21, n):
        if side == 1:
            exit_flag = False
            ex_px = c[t]
            if o[t] <= stop_px:
                exit_flag, ex_px = True, o[t]
            elif l[t] <= stop_px:
                exit_flag, ex_px = True, stop_px
            elif tom_end[t] == 1 or (t - i0) >= 6:
                exit_flag, ex_px = True, c[t]
            if exit_flag:
                r_net = _acumular_trade_mtm(i0, t, 1, ent, ex_px, rg_tr, fric_pts, o, h, l, c, mtm_net[3], low_net[3])
                _acumular_trade_mtm(i0, t, 1, ent, ex_px, rg_tr, 0.0, o, h, l, c, mtm_br[3], dummy_low)
                tr_exit_idx[3, cnt] = t
                tr_r_net[3, cnt] = r_net
                cnt += 1
                side = 0
            continue

        a20 = atr20[t - 1]
        if tom_start[t] == 1 and np.isfinite(a20) and a20 > 0.0:
            side = 1
            i0 = t
            ent = o[t]
            rg_tr = 2.0 * a20
            stop_px = ent - rg_tr
            if l[t] <= stop_px:
                r_net = _acumular_trade_mtm(i0, t, 1, ent, stop_px, rg_tr, fric_pts, o, h, l, c, mtm_net[3], low_net[3])
                _acumular_trade_mtm(i0, t, 1, ent, stop_px, rg_tr, 0.0, o, h, l, c, mtm_br[3], dummy_low)
                tr_exit_idx[3, cnt] = t
                tr_r_net[3, cnt] = r_net
                cnt += 1
                side = 0
            elif tom_end[t] == 1:
                r_net = _acumular_trade_mtm(i0, t, 1, ent, c[t], rg_tr, fric_pts, o, h, l, c, mtm_net[3], low_net[3])
                _acumular_trade_mtm(i0, t, 1, ent, c[t], rg_tr, 0.0, o, h, l, c, mtm_br[3], dummy_low)
                tr_exit_idx[3, cnt] = t
                tr_r_net[3, cnt] = r_net
                cnt += 1
                side = 0
    if side == 1:
        r_net = _acumular_trade_mtm(i0, n - 1, 1, ent, c[n - 1], rg_tr, fric_pts, o, h, l, c, mtm_net[3], low_net[3])
        _acumular_trade_mtm(i0, n - 1, 1, ent, c[n - 1], rg_tr, 0.0, o, h, l, c, mtm_br[3], dummy_low)
        tr_exit_idx[3, cnt] = n - 1
        tr_r_net[3, cnt] = r_net
        cnt += 1
    n_tr[3] = cnt

    # --- 4. SWING_VOL_EXP_CONT ---
    side = 0
    i0 = -1
    ent = 0.0
    rg_tr = 0.0
    stop_px = 0.0
    cnt = 0
    for t in range(22, n):
        if side != 0:
            exit_flag = False
            ex_px = c[t]
            if side == 1 and o[t] <= stop_px:
                exit_flag, ex_px = True, o[t]
            elif side == -1 and o[t] >= stop_px:
                exit_flag, ex_px = True, o[t]
            elif (side == 1 and l[t] <= stop_px) or (side == -1 and h[t] >= stop_px):
                exit_flag, ex_px = True, stop_px
            elif (t - i0) >= 4:
                exit_flag, ex_px = True, c[t]
            if exit_flag:
                r_net = _acumular_trade_mtm(i0, t, side, ent, ex_px, rg_tr, fric_pts, o, h, l, c, mtm_net[4], low_net[4])
                _acumular_trade_mtm(i0, t, side, ent, ex_px, rg_tr, 0.0, o, h, l, c, mtm_br[4], dummy_low)
                tr_exit_idx[4, cnt] = t
                tr_r_net[4, cnt] = r_net
                cnt += 1
                side = 0
            continue

        a20_m2 = atr20[t - 2]
        a5_m2 = atr5[t - 2]
        a20_m1 = atr20[t - 1]
        if np.isfinite(a20_m2) and a20_m2 > 0.0 and np.isfinite(a5_m2) and np.isfinite(a20_m1) and a20_m1 > 0.0:
            ret1 = c[t - 1] - c[t - 2]
            if (a5_m2 / a20_m2) < 0.75 and abs(ret1) > 0.75 * a20_m1:
                side = 1 if ret1 > 0.0 else -1
                i0 = t
                ent = o[t]
                rg_tr = 2.0 * a20_m1
                stop_px = ent - side * rg_tr
                if (side == 1 and l[t] <= stop_px) or (side == -1 and h[t] >= stop_px):
                    r_net = _acumular_trade_mtm(i0, t, side, ent, stop_px, rg_tr, fric_pts, o, h, l, c, mtm_net[4], low_net[4])
                    _acumular_trade_mtm(i0, t, side, ent, stop_px, rg_tr, 0.0, o, h, l, c, mtm_br[4], dummy_low)
                    tr_exit_idx[4, cnt] = t
                    tr_r_net[4, cnt] = r_net
                    cnt += 1
                    side = 0
    if side != 0:
        r_net = _acumular_trade_mtm(i0, n - 1, side, ent, c[n - 1], rg_tr, fric_pts, o, h, l, c, mtm_net[4], low_net[4])
        _acumular_trade_mtm(i0, n - 1, side, ent, c[n - 1], rg_tr, 0.0, o, h, l, c, mtm_br[4], dummy_low)
        tr_exit_idx[4, cnt] = n - 1
        tr_r_net[4, cnt] = r_net
        cnt += 1
    n_tr[4] = cnt

    return mtm_net, mtm_br, low_net, tr_exit_idx, tr_r_net, n_tr


def evaluar_activo_d1(
    o: np.ndarray,
    h: np.ndarray,
    l: np.ndarray,
    c: np.ndarray,
    fechas_int: np.ndarray,
    inst: str,
    fric_pts: float | None = None,
) -> dict[str, Any]:
    """Calcula las 5 reglas swing D1 sobre series OHLC diarias para pruebas y produccion."""
    if fric_pts is None:
        with costos.estimados_permitidos("MOTOR_SWING_MULTIACTIVO_PROP: K33 spreads estimados"):
            fric_pts = float(costos.friccion_rt_puntos(inst, "base"))
    tom_start, tom_end, _ = _marcar_tom_mes(fechas_int)
    mtm_net, mtm_br, low_net, tr_ex, tr_r, n_tr = _eval_5_mecanismos_d1(
        np.ascontiguousarray(o, dtype=np.float64),
        np.ascontiguousarray(h, dtype=np.float64),
        np.ascontiguousarray(l, dtype=np.float64),
        np.ascontiguousarray(c, dtype=np.float64),
        tom_start,
        tom_end,
        float(fric_pts),
    )

    # ATR20_prev mediana para fric_r_med realista en R = 2.0 * ATR20_prev
    prev_c = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - prev_c), np.abs(l - prev_c)))
    atr20_prev = pd.Series(tr).rolling(20, min_periods=20).mean().shift(1).to_numpy(dtype=np.float64)
    valid_a = atr20_prev[np.isfinite(atr20_prev) & (atr20_prev > 0)]
    r_med = 2.0 * float(np.median(valid_a)) if len(valid_a) else 1.0
    fric_r_med = float(fric_pts / r_med) if r_med > 0 else 1.0

    res = {}
    for m_i, mec in enumerate(MECANISMOS_SWING):
        cnt = int(n_tr[m_i])
        ex_i = tr_ex[m_i, :cnt]
        ex_dates = pd.to_datetime(fechas_int[ex_i].astype(str), format="%Y%m%d") if cnt else pd.DatetimeIndex([])
        res[mec] = {
            "mtm_net": mtm_net[m_i],
            "mtm_br": mtm_br[m_i],
            "low_net": low_net[m_i],
            "tr_dates": ex_dates,
            "tr_r_net": tr_r[m_i, :cnt].copy(),
            "n_ops": cnt,
            "fric_r_med": round(fric_r_med, 4),
        }
    return res


def construir_panel_swing_d1(
    instrumentos: tuple[str, ...] = INSTRUMENTOS_SWING,
    fecha_ini: str = "2008-01-01",
    fecha_fin: str = "2026-09-29",
    m1_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Construye barras D1 desde M1NT8 y arma panel DESC+REP (HOLDOUT A5 en NaN)."""
    data_dir = str(m1_dir or (ROOT / "data/m1nt8"))
    f_ini_i = int(fecha_ini.replace("-", ""))
    f_fin_i = int(fecha_fin.replace("-", ""))
    if f_fin_i >= 20261001:
        raise ValueError(f"Violacion TERMINAL en fecha_fin={fecha_fin}")

    series_net: dict[str, pd.Series] = {}
    series_br: dict[str, pd.Series] = {}
    series_low: dict[str, pd.Series] = {}
    celdas: dict[str, dict[str, Any]] = {}

    for inst in instrumentos:
        D = cargar_m1(inst, data_dir)
        B = Q.barras_desde_m1(D, "D1")
        del D
        B = B[(B["fecha"] >= f_ini_i) & (B["fecha"] <= f_fin_i)].sort_values("fecha").reset_index(drop=True)
        fechas_int = B["fecha"].to_numpy(dtype=np.int64)
        idx_inst = pd.to_datetime(fechas_int.astype(str), format="%Y%m%d")

        ev = evaluar_activo_d1(
            B["o"].to_numpy(dtype=np.float64),
            B["h"].to_numpy(dtype=np.float64),
            B["l"].to_numpy(dtype=np.float64),
            B["c"].to_numpy(dtype=np.float64),
            fechas_int,
            inst,
        )

        blq_inst = pd.Series([a5_bloque(int(d)) for d in fechas_int], index=idx_inst)
        mask_dr_inst = blq_inst.isin(["DESC", "REP"]).to_numpy()

        for mec, cdata in ev.items():
            cid = f"{mec}__{inst}"
            # Sellado estricto: cualquier sesion HOLDOUT A5 queda en NaN
            s_net = pd.Series(np.where(mask_dr_inst, cdata["mtm_net"], np.nan), index=idx_inst, name=cid)
            s_br = pd.Series(np.where(mask_dr_inst, cdata["mtm_br"], np.nan), index=idx_inst, name=cid)
            s_low = pd.Series(np.where(mask_dr_inst, cdata["low_net"], np.nan), index=idx_inst, name=cid)
            series_net[cid] = s_net
            series_br[cid] = s_br
            series_low[cid] = s_low

            in_dr = cdata["tr_dates"].isin(idx_inst[mask_dr_inst]) if len(cdata["tr_dates"]) else np.zeros(0, dtype=bool)
            celdas[cid] = {
                "celda": cid,
                "mecanismo": mec,
                "inst": inst,
                "clase": CLASE_ACTIVO.get(inst, "Otro"),
                "fric_r_med": cdata["fric_r_med"],
                "tr_dates_dr": cdata["tr_dates"][in_dr],
                "tr_r_net_dr": cdata["tr_r_net"][in_dr],
                "n_ops_dr": int(in_dr.sum()),
            }

    panel_net = pd.DataFrame(series_net).sort_index()
    panel_br = pd.DataFrame(series_br).sort_index()
    panel_low = pd.DataFrame(series_low).sort_index()
    idx = panel_net.index
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in idx], index=idx, name="bloque")

    return {
        "idx": idx,
        "blq": blq,
        "panel_net": panel_net,
        "panel_br": panel_br,
        "panel_low": panel_low,
        "celdas": celdas,
    }


def seleccionar_cartera_swing_causal(
    panel_is: pd.DataFrame,
    celdas_meta: dict[str, dict[str, Any]],
    fecha_corte: pd.Timestamp,
    max_fric_r: float = 0.05,
    min_ops: int = 25,
    min_t_is: float = 1.0,
    min_pct_years: float = 55.0,
    max_corr_port: float = 0.30,
    max_corr_member: float = 0.45,
    cap_inst: int = 2,
    cap_clase: int = 3,
    cap_mec: int = 4,
    k_max: int = 12,
) -> dict[str, float]:
    """Selecciona cartera causal decorrelacionada con pesos 1/vol sobre IS DESC+REP < fecha_corte."""
    cands: list[tuple[float, str, float]] = []
    for cid in panel_is.columns:
        meta = celdas_meta[cid]
        if meta["fric_r_med"] > max_fric_r:
            continue
        tr_dates = meta["tr_dates_dr"]
        n_is = int((tr_dates < fecha_corte).sum()) if len(tr_dates) else 0
        if n_is < min_ops:
            continue
        s = panel_is[cid].dropna()
        if len(s) < 252:
            continue
        arr = s.to_numpy(dtype=np.float64)
        sd = float(np.std(arr, ddof=1))
        if sd <= 1e-12:
            continue
        t_st = float(np.mean(arr) / (sd / math.sqrt(len(arr))))
        if t_st < min_t_is:
            continue
        yrs = s.groupby(s.index.year).agg(["sum", "count"])
        yrs = yrs[yrs["count"] >= 20]
        if not len(yrs):
            continue
        pct_y = float((yrs["sum"] > 0).mean() * 100.0)
        if pct_y < min_pct_years:
            continue
        cands.append((t_st, cid, sd))

    cands.sort(key=lambda x: x[0], reverse=True)
    if not cands:
        return {}

    mat_is = panel_is.fillna(0.0)
    elegidos: list[tuple[str, float]] = []
    c_inst: dict[str, int] = {}
    c_clase: dict[str, int] = {}
    c_mec: dict[str, int] = {}
    port_sum = np.zeros(len(mat_is), dtype=np.float64)

    for _, cid, sd in cands:
        if len(elegidos) >= k_max:
            break
        meta = celdas_meta[cid]
        inst, clase, mec = meta["inst"], meta["clase"], meta["mecanismo"]
        if c_inst.get(inst, 0) >= cap_inst:
            continue
        if c_clase.get(clase, 0) >= cap_clase:
            continue
        if c_mec.get(mec, 0) >= cap_mec:
            continue

        cand_arr = (mat_is[cid].to_numpy(dtype=np.float64)) / sd
        ok_corr = True
        if elegidos:
            sd_p = float(np.std(port_sum, ddof=1))
            sd_c = float(np.std(cand_arr, ddof=1))
            if sd_p > 1e-12 and sd_c > 1e-12:
                cp = float(np.corrcoef(port_sum, cand_arr)[0, 1])
                if abs(cp) > max_corr_port:
                    ok_corr = False
            if ok_corr:
                for m_id, _ in elegidos:
                    m_arr = mat_is[m_id].to_numpy(dtype=np.float64)
                    if float(np.std(m_arr, ddof=1)) > 1e-12 and sd_c > 1e-12:
                        cm = float(np.corrcoef(m_arr, cand_arr)[0, 1])
                        if abs(cm) > max_corr_member:
                            ok_corr = False
                            break
        if not ok_corr:
            continue

        elegidos.append((cid, 1.0 / sd))
        port_sum = port_sum + cand_arr
        c_inst[inst] = c_inst.get(inst, 0) + 1
        c_clase[clase] = c_clase.get(clase, 0) + 1
        c_mec[mec] = c_mec.get(mec, 0) + 1

    if not elegidos:
        return {}
    inv_sum = sum(w for _, w in elegidos)
    return {cid: w / inv_sum for cid, w in elegidos}


def correr_wf_motor_swing(
    panel: dict[str, Any],
    origenes: tuple[int, ...] = tuple(range(2014, 2027)),
    n_placebos: int = 50,
    seed: int = 20261206,
) -> dict[str, Any]:
    """Walk-forward anual causal (DESC+REP < origen) + placebos por bloque de signo."""
    idx = panel["idx"]
    blq = panel["blq"]
    p_net = panel["panel_net"].fillna(0.0)
    p_low = panel["panel_low"].fillna(0.0)
    mask_dr = blq.isin(["DESC", "REP"]).to_numpy()

    wf_net = pd.Series(np.nan, index=idx, dtype=np.float64)
    wf_low = pd.Series(np.nan, index=idx, dtype=np.float64)
    historial: list[dict[str, Any]] = []

    for y in origenes:
        t_cut = pd.Timestamp(f"{y}-01-01")
        t_end = pd.Timestamp(f"{y}-12-31")
        m_is = mask_dr & (idx < t_cut)
        m_oos = mask_dr & (idx >= t_cut) & (idx <= t_end)
        if not m_oos.any():
            continue

        weights = seleccionar_cartera_swing_causal(panel["panel_net"].loc[m_is], panel["celdas"], t_cut)
        if not weights:
            wf_net.loc[m_oos] = 0.0
            wf_low.loc[m_oos] = 0.0
            historial.append({"anio": y, "n_sel": 0, "seleccion": {}, "clases": [], "sharpe_oos": 0.0})
            continue

        # Normalizar al desvio diario de la cartera en IS para estabilidad entre anios
        is_port = np.zeros(int(m_is.sum()), dtype=np.float64)
        oos_port = np.zeros(int(m_oos.sum()), dtype=np.float64)
        oos_low = np.zeros(int(m_oos.sum()), dtype=np.float64)
        for cid, w in weights.items():
            is_port += w * p_net.loc[m_is, cid].to_numpy(dtype=np.float64)
            oos_port += w * p_net.loc[m_oos, cid].to_numpy(dtype=np.float64)
            oos_low += w * p_low.loc[m_oos, cid].to_numpy(dtype=np.float64)

        sd_is = max(float(np.std(is_port, ddof=1)), 1e-9)
        oos_scaled = oos_port / sd_is
        oos_low_scaled = np.minimum(oos_low / sd_is, oos_scaled)
        wf_net.loc[m_oos] = oos_scaled
        wf_low.loc[m_oos] = oos_low_scaled

        sd_o = float(np.std(oos_scaled, ddof=1))
        sh_o = float(np.mean(oos_scaled) / sd_o * math.sqrt(252.0)) if sd_o > 1e-12 else 0.0
        clases = sorted({panel["celdas"][cid]["clase"] for cid in weights})
        historial.append({
            "anio": int(y),
            "n_sel": len(weights),
            "clases": clases,
            "seleccion": {k: round(v, 4) for k, v in weights.items()},
            "sharpe_oos": round(sh_o, 3),
        })

    # Placebos por cambio de signo en bloques de 10 dias sobre la serie WF OOS DESC+REP
    oos_vals = wf_net.dropna().to_numpy(dtype=np.float64)
    sd_real = float(np.std(oos_vals, ddof=1)) if len(oos_vals) > 10 else 0.0
    sh_real = float(np.mean(oos_vals) / sd_real * math.sqrt(252.0)) if sd_real > 1e-12 else 0.0
    rng = np.random.default_rng(seed)
    null_shs: list[float] = []
    blk = 10
    n_b = max(1, (len(oos_vals) + blk - 1) // blk)
    for _ in range(n_placebos):
        signs = rng.choice(np.array([-1.0, 1.0]), size=n_b)
        rep = np.repeat(signs, blk)[: len(oos_vals)]
        perm = oos_vals * rep
        sdp = float(np.std(perm, ddof=1))
        null_shs.append(float(np.mean(perm) / sdp * math.sqrt(252.0)) if sdp > 1e-12 else 0.0)

    p_plac = float((sum(1 for x in null_shs if x >= sh_real) + 1.0) / (len(null_shs) + 1.0)) if null_shs else 1.0
    med_nulo = float(np.median(null_shs)) if null_shs else 0.0

    return {
        "wf_net_r": wf_net,
        "wf_low_r": wf_low,
        "historial_anual": historial,
        "p_placebo_wf": round(p_plac, 4),
        "placebo_med_sh": round(med_nulo, 3),
    }
