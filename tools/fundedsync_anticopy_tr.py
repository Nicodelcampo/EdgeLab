#!/usr/bin/env python3
"""Fast, strictly causal anti-copy-trading study for FundedSync modules T, R, N, W.

Governance:
- Reads ONLY data/m1nt8/{NQ,ES}_M1_nonadj_utc.parquet strictly < 2026-10-01.
- Reports ONLY a5_bloque(trade_date) == 'DESC' (NEVER reads REP, HOLDOUT, EMBARGO, TERMINAL,
  or docs/research/HOLDOUT_VENTANAS.jsonl).
- Respects docs/incidents/RELOJ_M1_NT8_INICIO_2026-12-25.md:
  data/m1nt8 timestamps mark bar START; bar close is known at open + 60s.
- Uses canonical costs from `edgelab.costos` (NQ/MNQ and ES/MES).
- Writes outputs ONLY to:
  - docs/research/fundedsync_anticopy_tr_20261225/RESULTADO.json
  - docs/research/fundedsync_anticopy_tr_20261225/RESULTADO.md
- Uses pure-NumPy vectorized US DST arithmetic (100% exact vs ZoneInfo America/New_York &
  America/Chicago, asserted at startup) to avoid slow pandas ZoneInfo conversions on 6M rows.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys
import time
from dataclasses import replace
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab import costos
from edgelab.holdout import HOLDOUT_PRIMERA_SESION, a5_bloque
from edgelab.research import diagnostico_grilla as DG
from edgelab.research.fundedsyncstack import (
    AtrPhaseConfig,
    FtmConfig,
    NDayConfig,
    VwapCrossConfig,
    round_tick,
)
from edgelab.research.fundedsyncstack.modulos_w_n_t import (
    FTM_CONTRACT_ROLL_EXCLUSION_DATE_KEYS,
    FTM_DEGRADED_DATA_EXCLUSION_DATE_KEYS,
    _DirectionTrainingRow,
    _PendingEntryDecision,
    _PendingFinalEntryDecision,
    _QuarterDirectionModel,
    _ShadowPairState,
    _ShadowTradeState,
    _date_key_to_date,
    _date_to_key,
    _ftm_fit_quarter_model,
    _ftm_lag_return_bps,
    _ftm_linear_percentile,
    _ftm_predict_knn,
    _ftm_quarter_key_and_cutoff,
    _ftm_round_price_offset_ticks,
    _ftm_safe_return_bps,
    _ftm_select_management_plan,
)

_NS_PER_SEC = 1_000_000_000
_NS_PER_MIN = 60 * _NS_PER_SEC
_NS_PER_DAY = 86_400 * _NS_PER_SEC
_TZ_ET = ZoneInfo("America/New_York")
_TZ_CT = ZoneInfo("America/Chicago")

OUT_DIR = ROOT / "docs/research/fundedsync_anticopy_tr_20261225"
DATA_DIR = ROOT / "data/m1nt8"

EVAL_START_TD = 20200101
EVAL_END_TD_EXCL = 20261001
R_UNIT_ATR_MULT = {"R": 0.50, "N": 0.50, "W": 0.25}


# ---------------------------------------------------------------------------
# Fast exact vectorized US DST calendar math (post-2007 Energy Policy Act)
# ---------------------------------------------------------------------------


def _nth_sunday(year: int, month: int, n: int) -> dt.date:
    d = dt.date(year, month, 1)
    offset = (6 - d.weekday()) % 7
    return d + dt.timedelta(days=offset + 7 * (n - 1))


def _build_dst_transitions(years: range, start_utc_hour: int, end_utc_hour: int) -> np.ndarray:
    """Sorted UTC ns transitions (even index -> DST start, odd index -> DST end)."""
    pts: List[int] = []
    for y in years:
        d_s = _nth_sunday(y, 3, 2)
        d_e = _nth_sunday(y, 11, 1)
        t_s = int(dt.datetime(d_s.year, d_s.month, d_s.day, start_utc_hour, 0, tzinfo=dt.timezone.utc).timestamp()) * _NS_PER_SEC
        t_e = int(dt.datetime(d_e.year, d_e.month, d_e.day, end_utc_hour, 0, tzinfo=dt.timezone.utc).timestamp()) * _NS_PER_SEC
        pts.append(t_s)
        pts.append(t_e)
    return np.asarray(pts, dtype=np.int64)


_ET_TRANS = _build_dst_transitions(range(2007, 2028), 7, 6)  # 02:00 EST=07Z, 02:00 EDT=06Z
_CT_TRANS = _build_dst_transitions(range(2007, 2028), 8, 7)  # 02:00 CST=08Z, 02:00 CDT=07Z


def _utc_offset_sec(ts_ns: np.ndarray, tz: str) -> np.ndarray:
    if tz == "ET":
        idx = np.searchsorted(_ET_TRANS, ts_ns, side="right")
        return np.where((idx & 1) == 1, -4 * 3600, -5 * 3600).astype(np.int64)
    idx = np.searchsorted(_CT_TRANS, ts_ns, side="right")
    return np.where((idx & 1) == 1, -5 * 3600, -6 * 3600).astype(np.int64)


def _civil_from_days(z: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Howard Hinnant's exact vectorized Gregorian calendar conversion from Unix day index."""
    z = z.astype(np.int64) + 719468
    era = np.floor_divide(z, 146097)
    doe = z - era * 146097
    yoe = np.floor_divide(doe - doe // 1460 + doe // 36524 - doe // 146096, 365)
    y = yoe + era * 400
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = np.floor_divide(5 * doy + 2, 153)
    d = doy - np.floor_divide(153 * mp + 2, 5) + 1
    m = np.where(mp < 10, mp + 3, mp - 9)
    y = np.where(m <= 2, y + 1, y)
    return y.astype(np.int32), m.astype(np.int32), d.astype(np.int32)


def _local_fields(ts_ns: np.ndarray, tz: str) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (yyyymmdd int32, min_of_day int32, dow_0mon int8) in ET or CT."""
    sec = (ts_ns // _NS_PER_SEC) + (_utc_offset_sec(ts_ns, tz))
    days = np.floor_divide(sec, 86400)
    sod = sec - days * 86400
    min_of_day = (sod // 60).astype(np.int32)
    dow = ((days + 3) % 7).astype(np.int8)  # 1970-01-01 was Thursday (3)
    y, m, d = _civil_from_days(days)
    ymd = (y * 10000 + m * 100 + d).astype(np.int32)
    return ymd, min_of_day, dow


def _utc_fields(ts_ns: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    sec = ts_ns // _NS_PER_SEC
    days = np.floor_divide(sec, 86400)
    sod = sec - days * 86400
    hhmm = ((sod // 3600) * 100 + ((sod % 3600) // 60)).astype(np.int32)
    y, m, d = _civil_from_days(days)
    ymd = (y * 10000 + m * 100 + d).astype(np.int32)
    hm_min = (sod // 60).astype(np.int32)
    return ymd, hhmm, hm_min


def _trade_date_from_open(open_ns: np.ndarray) -> np.ndarray:
    """CME ETH trade_date YYYYMMDD: open_ct >= 17:00 rolls to next calendar day."""
    sec = (open_ns // _NS_PER_SEC) + _utc_offset_sec(open_ns, "CT")
    days = np.floor_divide(sec, 86400)
    sod = sec - days * 86400
    days = days + (sod >= 17 * 3600).astype(np.int64)
    y, m, d = _civil_from_days(days)
    return (y * 10000 + m * 100 + d).astype(np.int32)


def _assert_dst_exact() -> None:
    """Verify pure-NumPy DST matches ZoneInfo on regular + DST transition days."""
    samples = [
        "2020-03-08T06:59:00Z", "2020-03-08T07:00:00Z", "2020-03-08T08:00:00Z",
        "2020-11-01T05:59:00Z", "2020-11-01T06:00:00Z", "2020-11-01T07:00:00Z",
        "2023-07-14T13:30:00Z", "2024-01-15T14:30:00Z", "2025-03-09T07:00:00Z",
        "2025-11-02T06:00:00Z", "2026-06-15T20:00:00Z", "2026-09-29T21:59:00Z",
    ]
    arr = np.array([int(pd.Timestamp(s).value) for s in samples], dtype=np.int64)
    ymd_et, min_et, dow_et = _local_fields(arr, "ET")
    ymd_ct, min_ct, dow_ct = _local_fields(arr, "CT")
    for k, s in enumerate(samples):
        dt_u = pd.Timestamp(s)
        e = dt_u.tz_convert(_TZ_ET)
        c = dt_u.tz_convert(_TZ_CT)
        assert ymd_et[k] == e.year * 10000 + e.month * 100 + e.day and min_et[k] == e.hour * 60 + e.minute and dow_et[k] == e.dayofweek, s
        assert ymd_ct[k] == c.year * 10000 + c.month * 100 + c.day and min_ct[k] == c.hour * 60 + c.minute and dow_ct[k] == c.dayofweek, s


# ---------------------------------------------------------------------------
# Fast ETH M1 loader (strictly < 2026-10-01; bar_open_utc -> close = open+60s)
# ---------------------------------------------------------------------------


def load_eth_m1(pq_path: Path, start_iso: str, tick_size: float) -> Dict[str, Any]:
    """Load data/m1nt8 parquet strictly < 2026-10-01, filter CME ETH, compute fast fields."""
    df = pd.read_parquet(pq_path)
    t_idx = df.index
    if t_idx.tz is not None:
        t_idx = t_idx.tz_convert("UTC").tz_localize(None)
    start_ts = pd.Timestamp(start_iso)
    end_ts = pd.Timestamp(HOLDOUT_PRIMERA_SESION)  # strictly < 2026-10-01
    mask_t = (t_idx >= start_ts) & (t_idx < end_ts)
    df = df.loc[mask_t]
    open_ns = t_idx[mask_t].as_unit("ns").asi8.copy()
    o = df["open"].to_numpy(np.float64, copy=False)
    h = df["high"].to_numpy(np.float64, copy=False)
    l = df["low"].to_numpy(np.float64, copy=False)
    c = df["close"].to_numpy(np.float64, copy=False)
    v = df["volume"].to_numpy(np.float64, copy=False)

    # Sort/dedupe defensively
    if not np.all(open_ns[:-1] < open_ns[1:]):
        order = np.argsort(open_ns, kind="mergesort")
        open_ns, o, h, l, c, v = open_ns[order], o[order], h[order], l[order], c[order], v[order]
        keep = np.r_[open_ns[:-1] != open_ns[1:], True]
        open_ns, o, h, l, c, v = open_ns[keep], o[keep], h[keep], l[keep], c[keep], v[keep]

    # CME US Index Futures ETH filter: Sun 17:00 -> Fri 16:00 CT, no [16:00, 17:00) break
    _, omin_ct, odow_ct = _local_fields(open_ns, "CT")
    eth = (
        ((odow_ct <= 3) & ((omin_ct < 960) | (omin_ct >= 1020)))
        | ((odow_ct == 4) & (omin_ct < 960))
        | ((odow_ct == 6) & (omin_ct >= 1020))
    )
    open_ns = open_ns[eth].copy()
    close_ns = open_ns + _NS_PER_MIN
    o, h, l, c, v = o[eth].copy(), h[eth].copy(), l[eth].copy(), c[eth].copy(), v[eth].copy()

    # Local fields
    open_date_et, open_min_et, open_dow_et = _local_fields(open_ns, "ET")
    close_date_et, close_min_et, _ = _local_fields(close_ns, "ET")
    open_date_ct, open_min_ct, open_dow_ct = _local_fields(open_ns, "CT")
    close_date_ct, close_min_ct, close_dow_ct = _local_fields(close_ns, "CT")
    open_date_utc, open_hhmm_utc, _ = _utc_fields(open_ns)
    trade_date = _trade_date_from_open(open_ns)

    # Session bounds
    n = len(open_ns)
    is_new_ses = np.r_[True, trade_date[1:] != trade_date[:-1]]
    starts = np.flatnonzero(is_new_ses)
    ends = np.r_[starts[1:] - 1, n - 1]
    ses_bounds: Dict[int, Tuple[int, int]] = {int(trade_date[s]): (int(s), int(e)) for s, e in zip(starts, ends)}

    # Daily ETH bars (bip8 equivalent)
    d_td = trade_date[starts].astype(np.int32)
    d_o = o[starts]
    d_h = np.maximum.reduceat(h, starts)
    d_l = np.minimum.reduceat(l, starts)
    d_c = c[ends]
    d_v = np.add.reduceat(v, starts)
    nd = len(d_td)
    tr = np.empty(nd, dtype=np.float64)
    tr[0] = d_h[0] - d_l[0]
    for i in range(1, nd):
        tr[i] = max(d_h[i] - d_l[i], abs(d_h[i] - d_c[i - 1]), abs(d_l[i] - d_c[i - 1]))
    atr20_arr = pd.Series(tr).rolling(20, min_periods=20).mean().to_numpy()
    prior_atr20: Dict[int, float] = {}
    for i in range(1, nd):
        val = atr20_arr[i - 1]
        if math.isfinite(val) and val > 0.0:
            prior_atr20[int(d_td[i])] = float(val)

    return {
        "n": n, "tick_size": float(tick_size),
        "open_ns": open_ns, "close_ns": close_ns,
        "open": o, "high": h, "low": l, "close": c, "volume": v,
        "open_date_et": open_date_et, "open_min_et": open_min_et, "open_dow_et": open_dow_et,
        "close_date_et": close_date_et, "close_min_et": close_min_et,
        "open_date_ct": open_date_ct, "open_min_ct": open_min_ct, "open_dow_ct": open_dow_ct,
        "close_date_ct": close_date_ct, "close_min_ct": close_min_ct, "close_dow_ct": close_dow_ct,
        "open_date_utc": open_date_utc, "open_hhmm_utc": open_hhmm_utc,
        "trade_date": trade_date, "is_new_ses": is_new_ses,
        "ses_starts": starts, "ses_ends": ends, "ses_bounds": ses_bounds,
        "d_td": d_td, "d_open": d_o, "d_high": d_h, "d_low": d_l, "d_close": d_c, "d_vol": d_v,
        "prior_atr20": prior_atr20,
    }


def _trades_df_from_rows(rows: List[Dict[str, Any]]) -> pd.DataFrame:
    cols = [
        "module", "trade_date", "side", "weight", "entry_time_utc", "exit_time_utc",
        "entry_price", "exit_price", "risk_pts", "pnl_pts", "exit_name", "instrument",
    ]
    if not rows:
        return pd.DataFrame(columns=cols)
    return pd.DataFrame(rows)[cols].sort_values(["entry_time_utc", "exit_time_utc"], kind="mergesort").reset_index(drop=True)


def _filter_desc(df: pd.DataFrame, desc_set: set[int]) -> pd.DataFrame:
    if df.empty:
        return df.copy()
    return df.loc[df["trade_date"].isin(desc_set)].reset_index(drop=True)


def _get_costs(inst: str) -> Dict[str, float]:
    return {
        "base_pts": float(costos.friccion_rt_puntos(inst, "base")),
        "adv_pts": float(costos.friccion_rt_puntos(inst, "adverso")),
        "base_ticks": float(costos.friccion_rt_ticks(inst, "base")),
        "adv_ticks": float(costos.friccion_rt_ticks(inst, "adverso")),
        "tick_size": float(costos.tick_size(inst)),
    }


# ---------------------------------------------------------------------------
# Generic strictly causal M1 single-leg execution simulator
# ---------------------------------------------------------------------------


def _simulate_single_leg(
    *,
    md: Dict[str, Any],
    sig_idx: int,
    ses_end: int,
    side: int,
    trade_date: int,
    delay_bars: int = 0,
    limit_offset_pts: Optional[float] = None,
    limit_timeout_bars: int = 0,
    limit_fallback_market: bool = True,
    confirm_bars: int = 0,
    stop_dist_pts: Optional[float] = None,
    target_dist_pts: Optional[float] = None,
    step_lock_trigger_r: Optional[float] = None,
    step_lock_r: float = 0.0,
    step_lock_mod15: bool = False,
    cond_exit_min_et: Optional[int] = None,
    hard_exit_min_et: int = 960,
    forced_exit_idx: Optional[int] = None,
    ema_trail_period: Optional[int] = None,
    ema_trail_act_r: float = 0.5,
    risk_pts_override: Optional[float] = None,
    weight: float = 1.0,
    module_name: str = "X",
    instrument: str = "NQ",
    exit_label_eod: str = "EOD_CLOCK",
) -> Optional[Dict[str, Any]]:
    opens = md["open"]
    highs = md["high"]
    lows = md["low"]
    closes = md["close"]
    ts_ns = md["close_ns"]
    close_min_et = md["close_min_et"]
    tick_size = md["tick_size"]

    base_entry_idx = sig_idx + 1
    if base_entry_idx > ses_end or int(close_min_et[base_entry_idx]) > hard_exit_min_et:
        return None

    if confirm_bars > 0:
        c_idx = sig_idx + confirm_bars
        if c_idx >= ses_end or int(close_min_et[c_idx]) >= hard_exit_min_et:
            return None
        if side * (float(closes[c_idx]) - float(closes[sig_idx])) <= 0.0:
            return None
        base_entry_idx = c_idx + 1
        if base_entry_idx > ses_end:
            return None

    entry_idx = -1
    entry_px = 0.0
    filled_by_limit = False

    if limit_offset_pts is not None and limit_offset_pts > 0.0 and limit_timeout_bars > 0:
        start_lim = base_entry_idx + delay_bars
        if start_lim > ses_end:
            return None
        lim_px = round_tick(float(closes[sig_idx]) - side * limit_offset_pts, tick_size)
        end_lim = min(start_lim + limit_timeout_bars - 1, ses_end)
        for j in range(start_lim, end_lim + 1):
            if int(close_min_et[j]) >= hard_exit_min_et:
                end_lim = j - 1
                break
            if (side == 1 and float(lows[j]) < lim_px) or (side == -1 and float(highs[j]) > lim_px):
                entry_idx = j
                entry_px = lim_px
                filled_by_limit = True
                break
        if entry_idx < 0:
            if not limit_fallback_market:
                return None
            fb_idx = end_lim + 1
            if fb_idx > ses_end or int(close_min_et[fb_idx]) >= hard_exit_min_et:
                return None
            entry_idx = fb_idx
            entry_px = float(opens[fb_idx])
    else:
        entry_idx = base_entry_idx + delay_bars
        if entry_idx > ses_end or int(close_min_et[entry_idx]) >= hard_exit_min_et:
            return None
        entry_px = float(opens[entry_idx])

    if forced_exit_idx is not None and entry_idx >= forced_exit_idx:
        return None

    stop_px = round_tick(entry_px - side * stop_dist_pts, tick_size) if (stop_dist_pts and stop_dist_pts > 0.0) else math.nan
    target_px = round_tick(entry_px + side * target_dist_pts, tick_size) if (target_dist_pts and target_dist_pts > 0.0) else math.nan
    risk_pts = risk_pts_override if (risk_pts_override and risk_pts_override > 0.0) else (abs(entry_px - stop_px) if math.isfinite(stop_px) else float("nan"))
    if not (math.isfinite(risk_pts) and risk_pts > 0.0):
        return None

    ema_val = float(closes[entry_idx])
    ema_alpha = (2.0 / (ema_trail_period + 1.0)) if (ema_trail_period and ema_trail_period > 0) else 0.0
    if ema_alpha > 0.0:
        s0 = max(0, entry_idx - 3 * int(ema_trail_period))
        ema_val = float(closes[s0])
        for m in range(s0 + 1, entry_idx):
            ema_val = ema_alpha * float(closes[m]) + (1.0 - ema_alpha) * ema_val

    managed_activated = False
    ema_trail_activated = False
    pending_exit: Optional[str] = None
    exit_idx = ses_end
    exit_px = float(closes[ses_end])
    exit_name = "SESSION_END"

    has_stop = math.isfinite(stop_px)
    has_tgt = math.isfinite(target_px)
    end_scan = min(ses_end, forced_exit_idx) if forced_exit_idx is not None else ses_end

    for j in range(entry_idx, end_scan + 1):
        op_j, hi_j, lo_j, cl_j = float(opens[j]), float(highs[j]), float(lows[j]), float(closes[j])
        cm = int(close_min_et[j])

        if pending_exit is not None:
            exit_idx, exit_px, exit_name = j, op_j, pending_exit
            break
        if forced_exit_idx is not None and j == forced_exit_idx:
            exit_idx, exit_px, exit_name = j, op_j, "FORCED_SIGNAL"
            break

        allow_tgt = has_tgt and not (filled_by_limit and j == entry_idx)
        if has_stop:
            if (side == 1 and lo_j <= stop_px) or (side == -1 and hi_j >= stop_px):
                exit_idx = j
                exit_px = min(stop_px, op_j) if side == 1 else max(stop_px, op_j)
                exit_name = "STOP"
                break
        if allow_tgt:
            if (side == 1 and hi_j >= target_px) or (side == -1 and lo_j <= target_px):
                exit_idx = j
                exit_px = max(target_px, op_j) if side == 1 else min(target_px, op_j)
                exit_name = "TARGET"
                break

        if cm >= hard_exit_min_et:
            pending_exit = exit_label_eod
            if j == end_scan:
                exit_idx, exit_px, exit_name = j, cl_j, exit_label_eod
            continue

        if ema_alpha > 0.0:
            ema_val = ema_alpha * cl_j + (1.0 - ema_alpha) * ema_val
            if side * (cl_j - entry_px) / risk_pts >= ema_trail_act_r:
                ema_trail_activated = True
            if ema_trail_activated and ((side == 1 and cl_j < ema_val) or (side == -1 and cl_j > ema_val)):
                pending_exit = f"EMA{ema_trail_period}_TRAIL"
                continue

        if step_lock_trigger_r is not None and has_stop and not managed_activated:
            if (not step_lock_mod15) or (cm % 15 == 0 and cm >= 600 and cm < hard_exit_min_et):
                if side * (cl_j - entry_px) / risk_pts >= step_lock_trigger_r:
                    new_s = round_tick(entry_px + side * risk_pts * step_lock_r, tick_size)
                    stop_px = max(stop_px, new_s) if side == 1 else min(stop_px, new_s)
                    managed_activated = True

        if cond_exit_min_et is not None and cm == cond_exit_min_et:
            cr = side * (cl_j - entry_px) / risk_pts
            if cr < 0.0 or cr >= 1.0:
                pending_exit = f"COND_{cond_exit_min_et}"
                continue

        if j == end_scan:
            exit_idx, exit_px = j, cl_j
            exit_name = exit_label_eod if forced_exit_idx is None else "FORCED_SIGNAL"

    return {
        "module": module_name, "trade_date": int(trade_date), "side": int(side), "weight": float(weight),
        "entry_time_utc": int(ts_ns[entry_idx]), "exit_time_utc": int(ts_ns[exit_idx]),
        "entry_price": float(entry_px), "exit_price": float(exit_px),
        "risk_pts": float(risk_pts), "pnl_pts": float(side) * (exit_px - entry_px),
        "exit_name": str(exit_name), "instrument": str(instrument),
    }


# ---------------------------------------------------------------------------
# Module T (FtmOrb) faithful runner + signal logger (iterates cleanly over RTH)
# ---------------------------------------------------------------------------


def run_t_fast(md: Dict[str, Any], cfg: Optional[FtmConfig] = None) -> Tuple[pd.DataFrame, List[Dict[str, Any]]]:
    """Faithful 1:1 FtmOrb/FtmEngine runner (matching modulos_w_n_t.run_t) using fast arrays."""
    cfg = FtmConfig() if cfg is None else cfg
    tick_size = md["tick_size"]
    ts_ns = md["close_ns"]
    open_ns = md["open_ns"]
    opens = md["open"]
    highs = md["high"]
    lows = md["low"]
    closes = md["close"]
    volumes = md["volume"]
    open_date_et = md["open_date_et"]
    close_date_et = md["close_date_et"]
    open_min_et = md["open_min_et"]
    close_min_et = md["close_min_et"]
    open_date_utc = md["open_date_utc"]
    open_hhmm_utc = md["open_hhmm_utc"]
    trade_date_arr = md["trade_date"]
    ses_starts = md["ses_starts"]
    ses_ends = md["ses_ends"]

    eligible_orb_history_bps: List[float] = []
    eligible_rth_close_history: List[float] = []
    eligible_session_return_history_bps: List[float] = []
    direction_training_rows: List[_DirectionTrainingRow] = []
    training_sequence = 0
    active_quarter_key = 0
    active_quarter_model: Optional[_QuarterDirectionModel] = None

    trades_rows: List[Dict[str, Any]] = []
    signals: List[Dict[str, Any]] = []

    for s_start, s_end in zip(ses_starts, ses_ends):
        s_start = int(s_start)
        s_end = int(s_end)
        cash_key = int(trade_date_arr[s_start])
        d_cash = _date_key_to_date(cash_key)
        if d_cash.weekday() >= 5:
            continue
        if cfg.use_exclusion_calendars and (cash_key in FTM_DEGRADED_DATA_EXCLUSION_DATE_KEYS or cash_key in FTM_CONTRACT_ROLL_EXCLUSION_DATE_KEYS):
            continue
        prev_day_key = _date_to_key(d_cash - dt.timedelta(days=1))

        req_open_ns = int(dt.datetime(d_cash.year, d_cash.month, d_cash.day, 9, 30, tzinfo=_TZ_ET).timestamp()) * _NS_PER_SEC
        req_close_ns = int(dt.datetime(d_cash.year, d_cash.month, d_cash.day, 16, 0, tzinfo=_TZ_ET).timestamp()) * _NS_PER_SEC
        if int(open_ns[s_start]) > req_open_ns or int(ts_ns[s_end]) < req_close_ns:
            continue

        # Capture reference session open (23:00 UTC prev day)
        ref_open = 0.0
        ref_ok = False
        sub_utc_h = open_hhmm_utc[s_start:s_end + 1]
        sub_utc_d = open_date_utc[s_start:s_end + 1]
        m_ref = np.flatnonzero((sub_utc_h == 2300) & (sub_utc_d == prev_day_key))
        if len(m_ref) > 0:
            op0 = float(opens[s_start + int(m_ref[0])])
            if op0 > 0.0 and math.isfinite(op0):
                ref_open = op0
                ref_ok = True

        # Slice strictly to RTH window [orb_start, cash_close]
        sub_om = open_min_et[s_start:s_end + 1]
        sub_cm = close_min_et[s_start:s_end + 1]
        sub_od = open_date_et[s_start:s_end + 1]
        sub_cd = close_date_et[s_start:s_end + 1]
        rth_pos = np.flatnonzero((sub_od == cash_key) & (sub_cd == cash_key) & (sub_om >= cfg.orb_start_minute_et) & (sub_cm <= cfg.cash_close_minute_et))
        if len(rth_pos) < cfg.orb_bars + 5:
            continue
        r0 = s_start + int(rth_pos[0])
        r1 = s_start + int(rth_pos[-1])

        # Prior 21-day trend
        if len(eligible_rth_close_history) >= cfg.rth_close_history_window:
            oldest, newest = eligible_rth_close_history[0], eligible_rth_close_history[-1]
            prior_trend_avail = oldest > 0.0 and newest > 0.0
            prior_trend_bps = _ftm_safe_return_bps(newest, oldest) if prior_trend_avail else 0.0
        else:
            prior_trend_avail, prior_trend_bps = False, 0.0

        day_blocked = False
        orb_finalized = False
        breakout_consumed = False
        orb_bar_count = 0
        expected_next_orb_open = cfg.orb_start_minute_et
        orb_high, orb_low, orb_open, orb_close = -math.inf, math.inf, 0.0, 0.0
        current_orb_bps = 0.0
        q75_avail, q75_bps = False, 0.0
        rth_closes: List[float] = []
        typ_vol_sum = 0.0
        vol_sum = 0.0
        last_close_ns: Optional[int] = None

        active_shadow_pair: Optional[_ShadowPairState] = None
        ped: Optional[_PendingEntryDecision] = None
        pfed: Optional[_PendingFinalEntryDecision] = None
        in_pos = False
        pos_side = 0
        entry_idx = -1
        entry_px = 0.0
        active_stop = math.nan
        active_tgt = math.nan
        initial_risk_pts = 0.0
        active_stop_ticks = 0
        active_trig_r = 0.0
        active_lock_r = 0.0
        managed_act = False
        cond_req = False
        pending_submit: Optional[Tuple[int, int, float, float]] = None
        pending_exit: Optional[str] = None

        def record_label() -> None:
            nonlocal active_shadow_pair, training_sequence
            sp = active_shadow_pair
            if sp is None or sp.invalid or sp.label_recorded or not sp.initialized:
                return
            if not sp.breakout.complete or not sp.fade.complete:
                return
            bn = float(sp.breakout.side) * (sp.breakout.exit_price - sp.breakout.entry) * 20.0 - cfg.shadow_round_turn_commission_usd
            fn = float(sp.fade.side) * (sp.fade.exit_price - sp.fade.entry) * 20.0 - cfg.shadow_round_turn_commission_usd
            fw = fn > 0.0
            if (bn > 0.0) != fw:
                direction_training_rows.append(_DirectionTrainingRow(sp.session_key, sp.features.copy(), fw, training_sequence))
                training_sequence += 1
            sp.label_recorded = True
            active_shadow_pair = None

        def mk_shadow(side: int, op_i: float) -> _ShadowTradeState:
            ep = op_i + float(side) * float(cfg.shadow_slippage_ticks) * tick_size
            rd = max(cfg.stop_min_points, min(cfg.stop_max_points, (orb_high - orb_low) * cfg.stop_orb_multiplier))
            spx = round_tick(ep - float(side) * rd, tick_size)
            rp = float(side) * (ep - spx)
            tr_r, trig_r, lock_r, _ = _ftm_select_management_plan(side, prior_trend_avail, prior_trend_bps, q75_avail, current_orb_bps, q75_bps, cfg)
            tpx = round_tick(ep + float(side) * rd * tr_r, tick_size)
            st = _ShadowTradeState(side, ep, spx, tpx, rp, trig_r, lock_r)
            if not (rp > 0.0):
                st.complete = True; st.exit_price = ep
            return st

        def proc_shadow(st: _ShadowTradeState, idx: int, cm: int) -> None:
            if st.complete:
                return
            slip = float(cfg.shadow_slippage_ticks) * tick_size
            op, hi, lo, cl = float(opens[idx]), float(highs[idx]), float(lows[idx]), float(closes[idx])
            if st.pending_conditional_exit:
                st.exit_price = op - float(st.side) * slip; st.complete = True; st.pending_conditional_exit = False; return
            if (st.side == 1 and lo <= st.active_stop) or (st.side == -1 and hi >= st.active_stop):
                fp = min(st.active_stop, op) if st.side == 1 else max(st.active_stop, op)
                st.exit_price = fp - float(st.side) * slip; st.complete = True; st.pending_conditional_exit = False; return
            if (st.side == 1 and hi >= st.target) or (st.side == -1 and lo <= st.target):
                st.exit_price = max(st.target, op) if st.side == 1 else min(st.target, op)
                st.complete = True; st.pending_conditional_exit = False; return
            if cm < cfg.cash_close_minute_et and ((cm - cfg.orb_end_minute_et) % 15) == 0:
                cr = float(st.side) * (cl - st.entry) / st.risk_points
                if cr >= st.managed_trigger_r:
                    ns = round_tick(st.entry + float(st.side) * st.risk_points * st.managed_lock_r, tick_size)
                    st.active_stop = max(st.active_stop, ns) if st.side == 1 else min(st.active_stop, ns)
                if cm == cfg.conditional_exit_minute_et and (cr < 0.0 or cr >= 1.0):
                    st.pending_conditional_exit = True

        def do_submit(sig_idx: int, side: int, dsrc: str, rpath: str) -> None:
            nonlocal active_stop_ticks, active_trig_r, active_lock_r, managed_act, cond_req, pending_submit
            if in_pos or pending_submit is not None:
                return
            is_l = side == 1
            orb_r = orb_high - orb_low
            rd = max(cfg.stop_min_points, min(cfg.stop_max_points, orb_r * cfg.stop_orb_multiplier))
            st_tk = _ftm_round_price_offset_ticks(rd, is_l, tick_size)
            t_r, tr_r, lk_r, pl = _ftm_select_management_plan(side, prior_trend_avail, prior_trend_bps, q75_avail, current_orb_bps, q75_bps, cfg)
            tg_tk = _ftm_round_price_offset_ticks(rd * t_r, not is_l, tick_size)
            active_stop_ticks, active_trig_r, active_lock_r = st_tk, tr_r, lk_r
            managed_act = cond_req = False
            s_dist, t_dist = float(st_tk) * tick_size, float(tg_tk) * tick_size
            pending_submit = (side, st_tk, s_dist, t_dist)
            signals.append({
                "sig_idx": int(sig_idx), "trade_date": cash_key, "side": int(side),
                "orb_range": float(orb_r), "stop_dist": s_dist, "target_dist": t_dist,
                "target_r": float(t_r), "trig_r": float(tr_r), "lock_r": float(lk_r),
                "plan": pl, "direction_source": dsrc, "refinement_path": rpath,
                "sig_close_ns": int(ts_ns[sig_idx]),
            })

        def apply_final(sig_idx: int, rside: int, obs_ns: int, dsrc: str, rpath: str, sub_act: bool, bside: int, feat: np.ndarray, sig_cl: float) -> None:
            nonlocal pfed, day_blocked
            orb_r = orb_high - orb_low
            if not (orb_r > 0.0):
                day_blocked = True; return
            sf = float(rside * bside)
            ap = sf * float(feat[1])
            ar30 = sf * float(feat[5])
            obody = float(rside) * (orb_close - orb_open) / orb_r
            edge = orb_high if rside == 1 else orb_low
            sext = float(rside) * (sig_cl - edge) / orb_r
            if (ap > cfg.final_prior_disagreement_min_bps) and not (obody > 0.0):
                br, rb = "prior_session_disagreement", cfg.final_prior_disagreement_bars
            elif (ar30 > cfg.final_intraday_min_ret30_bps) and not (sext > cfg.final_intraday_max_extension):
                br, rb = "intraday_continuation", cfg.final_intraday_bars
            else:
                if sub_act:
                    do_submit(sig_idx, rside, dsrc, f"{rpath}->entry_condition_not_met")
                return
            pfed = _PendingFinalEntryDecision(obs_ns, rside, rb, sub_act, br, dsrc, rpath)

        for i in range(r0, min(r1 + 2, s_end + 1)):
            # 1. Process fills & intrabar stop/target
            if pending_exit is not None and in_pos:
                trades_rows.append({
                    "module": "T", "trade_date": cash_key, "side": pos_side, "weight": 1.0,
                    "entry_time_utc": int(ts_ns[entry_idx]), "exit_time_utc": int(ts_ns[i]),
                    "entry_price": entry_px, "exit_price": float(opens[i]),
                    "risk_pts": initial_risk_pts,
                    "pnl_pts": float(pos_side) * (float(opens[i]) - entry_px),
                    "exit_name": pending_exit, "instrument": "NQ",
                })
                in_pos = False; pos_side = 0; pending_exit = None
                if i > r1:
                    break
            else:
                if pending_submit is not None and not in_pos:
                    ss, _, sd, td_ = pending_submit
                    pending_submit = None; in_pos = True; pos_side = ss; entry_idx = i
                    entry_px = float(opens[i])
                    active_stop = round_tick(entry_px - float(pos_side) * sd, tick_size)
                    active_tgt = round_tick(entry_px + float(pos_side) * td_, tick_size)
                    initial_risk_pts = abs(entry_px - active_stop)
                if in_pos:
                    op_i, hi_i, lo_i = float(opens[i]), float(highs[i]), float(lows[i])
                    hs = (lo_i <= active_stop) if pos_side == 1 else (hi_i >= active_stop)
                    ht = (hi_i >= active_tgt) if pos_side == 1 else (lo_i <= active_tgt)
                    if hs:
                        epx = min(active_stop, op_i) if pos_side == 1 else max(active_stop, op_i)
                        trades_rows.append({
                            "module": "T", "trade_date": cash_key, "side": pos_side, "weight": 1.0,
                            "entry_time_utc": int(ts_ns[entry_idx]), "exit_time_utc": int(ts_ns[i]),
                            "entry_price": entry_px, "exit_price": epx, "risk_pts": initial_risk_pts,
                            "pnl_pts": float(pos_side) * (epx - entry_px), "exit_name": "STOP", "instrument": "NQ",
                        })
                        in_pos = False; pos_side = 0
                    elif ht:
                        epx = max(active_tgt, op_i) if pos_side == 1 else min(active_tgt, op_i)
                        trades_rows.append({
                            "module": "T", "trade_date": cash_key, "side": pos_side, "weight": 1.0,
                            "entry_time_utc": int(ts_ns[entry_idx]), "exit_time_utc": int(ts_ns[i]),
                            "entry_price": entry_px, "exit_price": epx, "risk_pts": initial_risk_pts,
                            "pnl_pts": float(pos_side) * (epx - entry_px), "exit_name": "TARGET", "instrument": "NQ",
                        })
                        in_pos = False; pos_side = 0
            if i > r1:
                break

            o_ns, c_ns = int(open_ns[i]), int(ts_ns[i])
            o_m, c_m = int(open_min_et[i]), int(close_min_et[i])
            if last_close_ns is not None and o_ns != last_close_ns:
                day_blocked = True; ped = None; pfed = None; active_shadow_pair = None
                if in_pos and pending_exit is None:
                    pending_exit = "CashDataGap"
                continue
            last_close_ns = c_ns
            if not day_blocked:
                vi, ci = float(volumes[i]), float(closes[i])
                rth_closes.append(ci)
                typ_vol_sum += ((float(highs[i]) + float(lows[i]) + ci) / 3.0) * vi
                vol_sum += vi

            if active_shadow_pair is not None:
                sp = active_shadow_pair
                if not sp.invalid and not sp.label_recorded:
                    if not sp.initialized and o_ns >= sp.expected_parent_fill_open_utc_ns:
                        if o_ns != sp.expected_parent_fill_open_utc_ns:
                            sp.invalid = True
                        else:
                            sp.breakout = mk_shadow(sp.baseline_side, float(opens[i]))
                            sp.fade = mk_shadow(-sp.baseline_side, float(opens[i]))
                            sp.initialized = True
                    if sp.initialized and not sp.invalid:
                        proc_shadow(sp.breakout, i, c_m)
                        proc_shadow(sp.fade, i, c_m)
                        record_label()

            if ped is not None and not day_blocked and o_ns >= ped.expected_obs_open_utc_ns:
                if o_ns != ped.expected_obs_open_utc_ns:
                    ped = None; day_blocked = True
                else:
                    if ped.observed_bars == 0:
                        ped.first_obs_open = float(opens[i])
                    ped.observed_bars += 1; ped.expected_obs_open_utc_ns = c_ns
                    if ped.observed_bars >= ped.required_obs_bars:
                        rs, rp_ = ped.direction_side, ped.branch
                        if ped.branch == "high_vol_touch_vote":
                            mv = float(rs) * (float(closes[i]) - ped.first_obs_open)
                            orb_r = orb_high - orb_low
                            if not ((mv / orb_r if orb_r > 0.0 else 0.0) > 0.0):
                                rs = -rs; rp_ = "high_vol_vote_flip"
                            else:
                                rp_ = "high_vol_vote_keep"
                        p_tmp = ped; ped = None
                        apply_final(i, rs, c_ns, p_tmp.direction_source, rp_, p_tmp.submit_actual_order, p_tmp.baseline_side, p_tmp.features, p_tmp.signal_close)

            if pfed is not None and not day_blocked and o_ns >= pfed.expected_obs_open_utc_ns:
                if o_ns != pfed.expected_obs_open_utc_ns:
                    pfed = None; day_blocked = True
                else:
                    if pfed.observed_bars == 0:
                        pfed.first_obs_open = float(opens[i])
                    pfed.observed_bars += 1; pfed.expected_obs_open_utc_ns = c_ns
                    if pfed.observed_bars >= pfed.required_obs_bars:
                        omv = float(pfed.refined_side) * (float(closes[i]) - pfed.first_obs_open)
                        if pfed.branch == "prior_session_disagreement":
                            fs, al = -pfed.refined_side, "prior_session_disagreement_reverse"
                        elif omv > 0.0:
                            fs, al = -pfed.refined_side, "intraday_continuation_reverse"
                        else:
                            fs, al = pfed.refined_side, "intraday_continuation_keep"
                        pt = pfed; pfed = None
                        if pt.submit_actual_order:
                            do_submit(i, fs, f"{pt.direction_source}+{pt.branch}", f"{pt.refinement_path}->{al}")

            if c_m >= cfg.cash_close_minute_et:
                cl_i = float(closes[i])
                if active_shadow_pair is not None:
                    sp = active_shadow_pair
                    if sp.invalid or not sp.initialized:
                        active_shadow_pair = None
                    else:
                        if not sp.breakout.complete:
                            sp.breakout.exit_price = cl_i - float(sp.breakout.side) * float(cfg.shadow_slippage_ticks) * tick_size
                            sp.breakout.complete = True
                        if not sp.fade.complete:
                            sp.fade.exit_price = cl_i - float(sp.fade.side) * float(cfg.shadow_slippage_ticks) * tick_size
                            sp.fade.complete = True
                        record_label()
                if (not day_blocked) and orb_finalized and ref_ok:
                    eligible_orb_history_bps.append(current_orb_bps)
                    if len(eligible_orb_history_bps) > cfg.orb_history_window:
                        eligible_orb_history_bps.pop(0)
                    if cl_i > 0.0 and math.isfinite(cl_i):
                        sret = _ftm_safe_return_bps(cl_i, ref_open)
                        eligible_rth_close_history.append(cl_i)
                        if len(eligible_rth_close_history) > cfg.rth_close_history_window:
                            eligible_rth_close_history.pop(0)
                        eligible_session_return_history_bps.append(sret)
                        if len(eligible_session_return_history_bps) > 1:
                            eligible_session_return_history_bps.pop(0)
                if in_pos and pending_exit is None:
                    pending_exit = "CashClose1600ET"
                day_blocked = True
                continue

            is_qh = ((cfg.orb_end_minute_et + 15) <= c_m < cfg.cash_close_minute_et) and (((c_m - cfg.orb_end_minute_et) % 15) == 0)
            if in_pos:
                if is_qh and not managed_act and active_stop_ticks >= 1 and entry_px > 0.0:
                    rp_ = float(active_stop_ticks) * tick_size
                    if float(pos_side) * (float(closes[i]) - entry_px) / rp_ >= active_trig_r:
                        active_stop = round_tick(entry_px + float(pos_side) * rp_ * active_lock_r, tick_size)
                        managed_act = True
                if c_m == cfg.conditional_exit_minute_et and not cond_req and active_stop_ticks >= 1 and entry_px > 0.0:
                    rp_ = float(active_stop_ticks) * tick_size
                    cr = float(pos_side) * (float(closes[i]) - entry_px) / rp_
                    if cr < 0.0 or cr >= 1.0:
                        cond_req = True
                        if pending_exit is None:
                            pending_exit = "Conditional1530ET"
                continue

            if day_blocked:
                continue
            if not orb_finalized:
                if cfg.orb_start_minute_et <= o_m < cfg.orb_end_minute_et:
                    if o_m != expected_next_orb_open or c_m != o_m + 1:
                        day_blocked = True; continue
                    if orb_bar_count == 0:
                        orb_open = float(opens[i]); orb_high = float(highs[i]); orb_low = float(lows[i])
                    else:
                        if float(highs[i]) > orb_high: orb_high = float(highs[i])
                        if float(lows[i]) < orb_low: orb_low = float(lows[i])
                    orb_close = float(closes[i]); orb_bar_count += 1; expected_next_orb_open += 1
                    if c_m == cfg.orb_end_minute_et:
                        if orb_bar_count != cfg.orb_bars or orb_high < orb_low:
                            day_blocked = True; continue
                        orb_finalized = True
                        mid = 0.5 * (orb_high + orb_low)
                        current_orb_bps = ((orb_high - orb_low) / mid) * 10000.0 if mid > 0.0 else 0.0
                        q75_avail = len(eligible_orb_history_bps) == cfg.orb_history_window
                        if q75_avail:
                            q75_bps = _ftm_linear_percentile(eligible_orb_history_bps, cfg.orb_high_vol_quantile)
                elif c_m > cfg.orb_end_minute_et:
                    day_blocked = True; continue
            if day_blocked or not orb_finalized or breakout_consumed or not is_qh:
                continue
            cl_i = float(closes[i])
            buf = float(cfg.breakout_buffer_ticks) * tick_size
            lb = cl_i >= round_tick(orb_high + buf, tick_size)
            sb = cl_i <= round_tick(orb_low - buf, tick_size)
            if not lb and not sb:
                continue
            bside = 1 if lb else -1
            if i < 14:
                day_blocked = True; continue
            sig_open = float(opens[i - 14])
            sig_h, sig_l = -math.inf, math.inf
            gap_bad = False
            for k in range(15):
                if int(ts_ns[i - k]) != c_ns - k * _NS_PER_MIN:
                    gap_bad = True; break
                hv, lv = float(highs[i - k]), float(lows[i - k])
                if hv > sig_h: sig_h = hv
                if lv < sig_l: sig_l = lv
            if gap_bad or not (sig_h > sig_l):
                day_blocked = True; continue
            srng = sig_h - sig_l
            body = float(bside) * (cl_i - sig_open) / srng
            cloc = ((cl_i - sig_l) / srng) if bside == 1 else ((sig_h - cl_i) / srng)
            if body < cfg.admission_min_body_ratio or cloc < cfg.admission_min_close_location:
                continue
            clvl = (orb_high + buf) if bside == 1 else (orb_low - buf)
            touches = 0
            for k in range(15):
                if (bside == 1 and float(highs[i - k]) >= clvl) or (bside == -1 and float(lows[i - k]) <= clvl):
                    touches += 1
            if touches < cfg.admission_min_touches:
                breakout_consumed = True; continue
            if vol_sum <= 0.0 or not rth_closes:
                day_blocked = True; continue
            prev_c = eligible_rth_close_history[-1] if eligible_rth_close_history else orb_open
            psess = eligible_session_return_history_bps[-1] if eligible_session_return_history_bps else 0.0
            pret5 = _ftm_lag_return_bps(eligible_rth_close_history, 5)
            pret20 = _ftm_lag_return_bps(eligible_rth_close_history, 20)
            vwap_now = typ_vol_sum / vol_sum
            c30 = orb_close if len(rth_closes) <= 30 else rth_closes[-31]
            elapsed = float(c_m - cfg.orb_end_minute_et) / 15.0
            wk, mo, tp = d_cash.weekday(), d_cash.month, 6.2831853071795862
            feat = np.array([
                float(bside) * _ftm_safe_return_bps(orb_open, prev_c),
                float(bside) * psess, float(bside) * pret5, float(bside) * pret20,
                float(bside) * _ftm_safe_return_bps(cl_i, vwap_now),
                float(bside) * _ftm_safe_return_bps(cl_i, c30),
                float(bside), elapsed, current_orb_bps, float(touches),
                math.sin(tp * wk / 5.0), math.cos(tp * wk / 5.0),
                math.sin(tp * (mo - 1) / 12.0), math.cos(tp * (mo - 1) / 12.0),
            ], dtype=np.float64)
            if not np.all(np.isfinite(feat)):
                day_blocked = True; continue
            breakout_consumed = True
            p_ovr = (float(bside) * psess) < cfg.prior_session_override_bps
            k_ovr = False
            if cash_key >= cfg.knn_min_session_date:
                qk, cut = _ftm_quarter_key_and_cutoff(cash_key)
                if active_quarter_key != qk:
                    active_quarter_model = _ftm_fit_quarter_model(direction_training_rows, cut, cfg)
                    active_quarter_key = qk
                mav, fprob, _, _ = _ftm_predict_knn(active_quarter_model, feat, cfg)
                k_ovr = mav and (fprob > cfg.knn_flip_probability_threshold)
            dside = -bside if (p_ovr or k_ovr) else bside
            dsrc = "prior_session_and_quarterly_knn" if (p_ovr and k_ovr) else ("prior_session" if p_ovr else ("quarterly_knn" if k_ovr else "breakout"))
            if cash_key >= cfg.shadow_min_session_date:
                active_shadow_pair = _ShadowPairState(cash_key, c_ns, bside, feat.copy(), prior_trend_avail, prior_trend_bps)
            sub_act = (cash_key >= cfg.portfolio_start_cash_date) and q75_avail and prior_trend_avail
            if elapsed == cfg.direct_first_signal_elapsed_15m and not (float(feat[4]) > cfg.direct_first_signal_max_vwap_bps):
                if sub_act:
                    do_submit(i, bside, "rc1_breakout_shadow", "direct_first_signal_near_vwap")
                continue
            weak = not ((float(dside) * (cl_i - sig_open) / srng) > cfg.weak_signal_max_body_ratio)
            hv_ = q75_avail and (current_orb_bps > q75_bps)
            dcl = (orb_high + buf) if dside == 1 else (orb_low - buf)
            dtouches = sum(1 for k in range(15) if (dside == 1 and float(highs[i - k]) >= dcl) or (dside == -1 and float(lows[i - k]) <= dcl))
            hvt = hv_ and not (dtouches > cfg.high_vol_max_direction_touches)
            if weak or hvt:
                ped = _PendingEntryDecision(c_ns, dside, cfg.weak_signal_delay_bars if weak else cfg.high_vol_vote_bars, sub_act, "weak_signal_delay_keep" if weak else "high_vol_touch_vote", dsrc, bside, feat.copy(), cl_i)
            else:
                apply_final(i, dside, c_ns, dsrc, "condition_not_met", sub_act, bside, feat, cl_i)

    return _trades_df_from_rows(trades_rows), signals


def replay_t_signals(
    signals: List[Dict[str, Any]],
    md_nq: Dict[str, Any],
    md_es: Optional[Dict[str, Any]] = None,
    es_ts_map: Optional[Dict[int, int]] = None,
    es_orb_map: Optional[Dict[int, float]] = None,
    *,
    tranches: Optional[List[Dict[str, Any]]] = None,
    delay_bars: int = 0,
    confirm_bars: int = 0,
    limit_orb_mult: Optional[float] = None,
    limit_atr_mult: Optional[float] = None,
    limit_timeout_bars: int = 0,
    limit_fallback_market: bool = True,
    stop_mult_scale: float = 1.0,
    target_r_override: Optional[float] = None,
    disable_target: bool = False,
    disable_step_lock: bool = False,
    disable_cond_exit: bool = False,
    cond_exit_min_et: int = 930,
    hard_exit_min_et: int = 960,
    ema_trail_period: Optional[int] = None,
    ema_trail_act_r: float = 0.5,
    cross_exec_es: bool = False,
) -> pd.DataFrame:
    if tranches is None:
        tranches = [{"weight": 1.0, "delay_bars": delay_bars, "limit_orb_mult": limit_orb_mult, "limit_atr_mult": limit_atr_mult, "limit_timeout_bars": limit_timeout_bars, "limit_fallback_market": limit_fallback_market}]
    rows: List[Dict[str, Any]] = []
    for sig in signals:
        td = int(sig["trade_date"])
        if td < EVAL_START_TD or td >= EVAL_END_TD_EXCL or a5_bloque(td) != "DESC":
            continue
        if cross_exec_es:
            if md_es is None or es_ts_map is None or es_orb_map is None or td not in md_es["ses_bounds"] or td not in es_orb_map:
                continue
            ei = es_ts_map.get(int(sig["sig_close_ns"]))
            if ei is None:
                continue
            use_md, use_sig, inst = md_es, ei, "ES"
            orb_u = es_orb_map[td]
            base_stop = max(0.5, min(30.0, orb_u * 1.25)) * stop_mult_scale
            atr_u = orb_u
        else:
            if td not in md_nq["ses_bounds"]:
                continue
            use_md, use_sig, inst = md_nq, int(sig["sig_idx"]), "NQ"
            orb_u = float(sig["orb_range"])
            base_stop = float(sig["stop_dist"]) * stop_mult_scale
            atr_u = md_nq["prior_atr20"].get(td, float("nan"))
        _, ses_end = use_md["ses_bounds"][td]
        tgt_d = None if disable_target else base_stop * (target_r_override if target_r_override is not None else float(sig["target_r"]))
        for tr in tranches:
            lp = None
            if tr.get("limit_orb_mult") is not None:
                lp = float(tr["limit_orb_mult"]) * orb_u
            elif tr.get("limit_atr_mult") is not None and math.isfinite(atr_u):
                lp = float(tr["limit_atr_mult"]) * atr_u
            res = _simulate_single_leg(
                md=use_md, sig_idx=use_sig, ses_end=ses_end, side=int(sig["side"]), trade_date=td,
                delay_bars=int(tr.get("delay_bars", 0)), confirm_bars=confirm_bars,
                limit_offset_pts=lp, limit_timeout_bars=int(tr.get("limit_timeout_bars", 0)),
                limit_fallback_market=bool(tr.get("limit_fallback_market", True)),
                stop_dist_pts=base_stop, target_dist_pts=tgt_d,
                step_lock_trigger_r=(None if disable_step_lock else float(sig["trig_r"])),
                step_lock_r=float(sig["lock_r"]), step_lock_mod15=True,
                cond_exit_min_et=(None if disable_cond_exit else cond_exit_min_et),
                hard_exit_min_et=hard_exit_min_et, ema_trail_period=ema_trail_period,
                ema_trail_act_r=ema_trail_act_r, weight=float(tr.get("weight", 1.0)),
                module_name="T", instrument=inst,
            )
            if res is not None:
                rows.append(res)
    return _trades_df_from_rows(rows)


# ---------------------------------------------------------------------------
# Module R (AtrPhase) fast runner (arbitrary bar_min, phase_min, exec tweaks)
# ---------------------------------------------------------------------------


def extract_r_signals(md: Dict[str, Any], cfg: AtrPhaseConfig, *, bar_min: int = 10, phase_min: int = 0, hard_exit_min_et: int = 960, start_idx: int = 0) -> List[Dict[str, Any]]:
    o_m = md["open_min_ct"][start_idx:]
    sess_min = np.where(o_m >= 1020, o_m - 1020, o_m + 420).astype(np.int64)
    bucket = np.floor_divide(sess_min - int(phase_min), int(bar_min))
    td_s = md["trade_date"][start_idx:].astype(np.int64)
    keys = td_s * 4096 + (bucket + 100)
    ch = np.empty(len(keys), dtype=bool); ch[0] = True; ch[1:] = keys[1:] != keys[:-1]
    starts = np.flatnonzero(ch); ends = np.r_[starts[1:] - 1, len(keys) - 1]
    ho = md["open"][start_idx:][starts]
    hh = np.maximum.reduceat(md["high"][start_idx:], starts)
    hl = np.minimum.reduceat(md["low"][start_idx:], starts)
    hc = md["close"][start_idx:][ends]
    hv = np.add.reduceat(md["volume"][start_idx:], starts)
    m1_ends = ends + start_idx
    m1_starts = starts + start_idx
    op_min_et = md["open_min_et"][m1_starts]
    cl_min_et = md["close_min_et"][m1_ends]
    op_date_et = md["open_date_et"][m1_starts]
    op_utc_hm = md["open_hhmm_utc"][m1_starts]
    td_bar = md["trade_date"][m1_ends]

    blocked = frozenset(cfg.blocked_sessions)
    ema_a = 2.0 / (cfg.ema_period + 1.0)
    p_cl_r = osc_r = atr_r = ema_r = False
    tr_sum = p_cl = osc = atr14 = ema21 = 0.0
    tr_cnt = shadow = 0
    v_date = -1; v_vol = v_pv = 0.0
    raw: List[Dict[str, Any]] = []
    open_sig: Optional[Dict[str, Any]] = None

    def flush(x_idx: int) -> None:
        nonlocal open_sig
        if open_sig is not None:
            open_sig["forced_exit_idx"] = int(x_idx)
            raw.append(open_sig); open_sig = None

    for k in range(1, len(hc)):
        me = int(m1_ends[k]); tdk = int(td_bar[k]); sd = int(op_date_et[k])
        if sd in blocked:
            shadow = 0; flush(me + 1); continue
        op, hi, lo, cl, vol = float(ho[k]), float(hh[k]), float(hl[k]), float(hc[k]), float(hv[k])
        if int(op_utc_hm[k]) == 0 and p_cl_r and abs(op - p_cl) > cfg.roll_gap_ticks * md["tick_size"]:
            had = shadow != 0
            p_cl_r = osc_r = atr_r = ema_r = False; tr_sum = p_cl = osc = atr14 = ema21 = 0.0; tr_cnt = shadow = 0
            v_date = -1; v_vol = v_pv = 0.0
            if had: flush(me + 1)
            continue
        p_osc, p_osc_r = osc, osc_r
        ema21 = cl if not ema_r else (ema_a * cl + (1.0 - ema_a) * ema21); ema_r = True
        tr = (hi - lo) if not p_cl_r else max(hi - lo, abs(hi - p_cl), abs(lo - p_cl))
        p_cl = cl; p_cl_r = True
        if not atr_r:
            tr_cnt += 1; tr_sum += tr
            if tr_cnt == cfg.atr_period:
                atr14 = tr_sum / float(cfg.atr_period); atr_r = True
        else:
            atr14 = (float(cfg.atr_period - 1) * atr14 + tr) / float(cfg.atr_period)
        ready = atr_r and atr14 > 0.0 and math.isfinite(atr14)
        if ready:
            rosc = (cfg.osc_scale * (cl - ema21)) / (cfg.osc_atr_mult * atr14)
            osc = rosc if not osc_r else (cfg.osc_smooth_alpha * rosc + (1.0 - cfg.osc_smooth_alpha) * osc)
            osc_r = True
        vwap_ok = False
        om = int(op_min_et[k])
        if cfg.rth_vwap_start_min_et <= om < cfg.rth_vwap_end_min_et:
            if v_date != sd:
                v_date = sd; v_vol = v_pv = 0.0
            v_pv += ((hi + lo + cl) / 3.0) * vol; v_vol += vol
            if v_vol > 0.0 and atr_r:
                vwap_ok = abs(cl - v_pv / v_vol) < cfg.vwap_atr_mult * atr14
        cm = int(cl_min_et[k])
        if (cm >= hard_exit_min_et and om < hard_exit_min_et) or cm >= cfg.cash_close_min_et:
            shadow = 0; flush(me + 1); continue
        if not p_osc_r or not ready:
            continue
        bull = p_osc <= cfg.upper_threshold and osc > cfg.upper_threshold
        bear = p_osc >= cfg.lower_threshold and osc < cfg.lower_threshold
        if not bull and not bear:
            continue
        nside = 1 if bull else -1
        if shadow == nside:
            continue
        in_win = cfg.entry_start_min_et <= cm < cfg.entry_end_min_et
        if shadow == 0:
            if not in_win:
                continue
            shadow = nside
            if vwap_ok and open_sig is None:
                open_sig = {"sig_idx": me, "side": nside, "trade_date": tdk}
            continue
        if not in_win:
            shadow = 0; flush(me + 1); continue
        shadow = nside
        if open_sig is not None:
            flush(me + 1)
            if vwap_ok:
                open_sig = {"sig_idx": me + 1, "side": nside, "trade_date": tdk}
        elif vwap_ok:
            open_sig = {"sig_idx": me, "side": nside, "trade_date": tdk}
    return raw


def replay_r_signals(raw: List[Dict[str, Any]], md: Dict[str, Any], *, hard_exit_min_et: int = 960, delay_bars: int = 0, limit_atr_mult: Optional[float] = None, limit_timeout_bars: int = 0, limit_fallback_market: bool = True, stop_atr_daily_mult: Optional[float] = None, ema_trail_period: Optional[int] = None, ema_trail_act_r: float = 0.5) -> pd.DataFrame:
    rows: List[Dict[str, Any]] = []
    for s in raw:
        td = int(s["trade_date"])
        if td < EVAL_START_TD or td >= EVAL_END_TD_EXCL or a5_bloque(td) != "DESC" or td not in md["ses_bounds"]:
            continue
        atr_d = md["prior_atr20"].get(td, float("nan"))
        if not (math.isfinite(atr_d) and atr_d > 0.0):
            continue
        _, ses_end = md["ses_bounds"][td]
        lp = (limit_atr_mult * atr_d) if limit_atr_mult is not None else None
        sp = (stop_atr_daily_mult * atr_d) if stop_atr_daily_mult is not None else None
        rp = sp if sp is not None else (R_UNIT_ATR_MULT["R"] * atr_d)
        res = _simulate_single_leg(
            md=md, sig_idx=int(s["sig_idx"]), ses_end=ses_end, side=int(s["side"]), trade_date=td,
            delay_bars=delay_bars, limit_offset_pts=lp, limit_timeout_bars=limit_timeout_bars,
            limit_fallback_market=limit_fallback_market, stop_dist_pts=sp, hard_exit_min_et=hard_exit_min_et,
            forced_exit_idx=s.get("forced_exit_idx"), ema_trail_period=ema_trail_period,
            ema_trail_act_r=ema_trail_act_r, risk_pts_override=rp, module_name="R", instrument="NQ",
        )
        if res is not None:
            rows.append(res)
    return _trades_df_from_rows(rows)


# ---------------------------------------------------------------------------
# Modules N (NDayLong) and W (VwapCross) fast runners (bar_min = 1, 4, 6, 7...)
# ---------------------------------------------------------------------------


def run_n_signals(md: Dict[str, Any], cfg: Optional[NDayConfig] = None, *, bar_min: int = 1, hard_exit_min_et: int = 960) -> List[Dict[str, Any]]:
    cfg = NDayConfig() if cfg is None else cfg
    d_td, d_h, d_l = md["d_td"], md["d_high"], md["d_low"]
    d_hi_map: Dict[int, Tuple[float, float]] = {}
    for i in range(cfg.num_days, len(d_td)):
        d_hi_map[int(d_td[i])] = (float(np.max(d_h[i - cfg.num_days:i])), float(d_h[i - 1] - d_l[i - 1]))
    o_min_et, c_min_et = md["open_min_et"], md["close_min_et"]
    hi_a, lo_a, cl_a, vo_a = md["high"], md["low"], md["close"], md["volume"]
    events: List[Dict[str, Any]] = []
    lb_steps = max(1, cfg.vwap_slope_lookback_minutes // bar_min)
    acc_req = cfg.acceptance_confirmation_bars if bar_min == 1 else 1
    fail_req = cfg.failure_confirmation_bars if bar_min == 1 else max(1, round(cfg.failure_confirmation_bars / bar_min))

    for td, (s, e) in md["ses_bounds"].items():
        if td < EVAL_START_TD or td >= EVAL_END_TD_EXCL or a5_bloque(td) != "DESC" or td not in d_hi_map:
            continue
        day_hi, prior_rng = d_hi_map[td]
        rth = np.flatnonzero((o_min_et[s:e + 1] >= 570) & (c_min_et[s:e + 1] <= hard_exit_min_et)) + s
        if len(rth) < max(20, bar_min * 3):
            continue
        typ = (hi_a[rth] + lo_a[rth] + cl_a[rth]) / 3.0
        vol = np.maximum(0.0, vo_a[rth])
        cv = np.cumsum(vol)
        vwap = np.where(cv > 0.0, np.cumsum(typ * vol) / np.where(cv > 0.0, cv, 1.0), cl_a[rth])
        steps = np.arange(bar_min - 1, len(rth), bar_min)
        acc = fail = 0
        open_sig: Optional[Dict[str, Any]] = None
        for k, p in enumerate(steps):
            bi = int(rth[p]); cm = int(c_min_et[bi]); cl = float(cl_a[bi])
            if cm >= hard_exit_min_et:
                if open_sig is not None:
                    open_sig["forced_exit_idx"] = None
                    events.append(open_sig); open_sig = None
                break
            if open_sig is not None:
                if cfg.use_volatility_scaled_loss_exit and prior_rng > 0.0:
                    ep_est = float(md["open"][open_sig["sig_idx"] + 1])
                    if cl <= ep_est - cfg.maximum_loss_prior_range_fraction * prior_rng:
                        open_sig["forced_exit_idx"] = bi + 1
                        events.append(open_sig); open_sig = None; fail = 0; continue
                if cfg.use_failed_breakout_exit:
                    fail = (fail + 1) if (cl < day_hi - cfg.failure_buffer_points) else 0
                    if fail >= fail_req:
                        open_sig["forced_exit_idx"] = bi + 1
                        events.append(open_sig); open_sig = None; fail = 0
                continue
            if cm >= 945 or k < lb_steps:
                continue
            vw_now, vw_prev = float(vwap[p]), float(vwap[steps[k - lb_steps]])
            if cl > vw_now and vw_now > vw_prev and cl > day_hi + cfg.acceptance_buffer_points:
                acc += 1
            else:
                acc = 0
            if acc >= acc_req:
                open_sig = {"sig_idx": bi, "side": 1, "trade_date": td}
                acc = fail = 0
        if open_sig is not None:
            open_sig["forced_exit_idx"] = None
            events.append(open_sig)
    return events


def run_w_signals(md: Dict[str, Any], cfg: Optional[VwapCrossConfig] = None, *, bar_min: int = 1, hard_exit_min_et: int = 960) -> List[Dict[str, Any]]:
    cfg = VwapCrossConfig() if cfg is None else cfg
    o_min_et, c_min_et = md["open_min_et"], md["close_min_et"]
    hi_a, lo_a, cl_a, vo_a = md["high"], md["low"], md["close"], md["volume"]
    events: List[Dict[str, Any]] = []
    slope_lb = max(1, cfg.vwap_slope_lookback_bars // bar_min) if cfg.use_vwap_slope_filter else 0
    for td, (s, e) in md["ses_bounds"].items():
        if td < EVAL_START_TD or td >= EVAL_END_TD_EXCL or a5_bloque(td) != "DESC":
            continue
        rth = np.flatnonzero((o_min_et[s:e + 1] >= 570) & (c_min_et[s:e + 1] <= hard_exit_min_et)) + s
        if len(rth) < max(10, bar_min * 2):
            continue
        typ = (hi_a[rth] + lo_a[rth] + cl_a[rth]) / 3.0
        vol = np.maximum(0.0, vo_a[rth])
        cv = np.cumsum(vol)
        vwap = np.where(cv > 0.0, np.cumsum(typ * vol) / np.where(cv > 0.0, cv, 1.0), cl_a[rth])
        steps = np.arange(bar_min - 1, len(rth), bar_min)
        sig_state = 0
        last_exit_k = -999
        open_sig: Optional[Dict[str, Any]] = None
        for k, p in enumerate(steps):
            bi = int(rth[p]); cm = int(c_min_et[bi]); cl = float(cl_a[bi]); vw = float(vwap[p])
            if cm >= hard_exit_min_et:
                if open_sig is not None:
                    open_sig["forced_exit_idx"] = None
                    events.append(open_sig); open_sig = None
                break
            above, below = cl > vw, cl < vw
            if sig_state == 0:
                if above and cm < 900:
                    sig_state = 1
                    slope_ok = (not cfg.use_vwap_slope_filter) or (k >= slope_lb and vw >= float(vwap[steps[k - slope_lb]]))
                    if slope_ok:
                        open_sig = {"sig_idx": bi, "side": 1, "trade_date": td}
                elif below:
                    sig_state = 2
            elif sig_state == 1 and below:
                sig_state = 2
                if open_sig is not None and cfg.exit_on_vwap_cross:
                    open_sig["forced_exit_idx"] = bi + 1
                    events.append(open_sig); open_sig = None; last_exit_k = k
            elif sig_state == 2 and above:
                sig_state = 1
                cd_ok = (not cfg.use_cooldown_filter) or ((k - last_exit_k) * bar_min >= cfg.cooldown_bars)
                slope_ok = (not cfg.use_vwap_slope_filter) or (k >= slope_lb and vw >= float(vwap[steps[k - slope_lb]]))
                if cfg.allow_reentries and open_sig is None and cm < 900 and cd_ok and slope_ok:
                    open_sig = {"sig_idx": bi, "side": 1, "trade_date": td}
        if open_sig is not None:
            open_sig["forced_exit_idx"] = None
            events.append(open_sig)
    return events


def replay_nw_signals(events: List[Dict[str, Any]], md: Dict[str, Any], mod: str, *, delay_bars: int = 0, limit_atr_mult: Optional[float] = None, limit_timeout_bars: int = 0, limit_fallback_market: bool = True, hard_exit_min_et: int = 960, stop_atr_daily_mult: Optional[float] = None, ema_trail_period: Optional[int] = None, ema_trail_act_r: float = 0.5) -> pd.DataFrame:
    rows: List[Dict[str, Any]] = []
    for ev in events:
        td = int(ev["trade_date"])
        if td not in md["ses_bounds"]:
            continue
        atr_d = md["prior_atr20"].get(td, float("nan"))
        if not (math.isfinite(atr_d) and atr_d > 0.0):
            continue
        _, ses_end = md["ses_bounds"][td]
        lp = (limit_atr_mult * atr_d) if limit_atr_mult is not None else None
        sp = (stop_atr_daily_mult * atr_d) if stop_atr_daily_mult is not None else None
        rp = sp if sp is not None else (R_UNIT_ATR_MULT[mod] * atr_d)
        res = _simulate_single_leg(
            md=md, sig_idx=int(ev["sig_idx"]), ses_end=ses_end, side=int(ev["side"]), trade_date=td,
            delay_bars=delay_bars, limit_offset_pts=lp, limit_timeout_bars=limit_timeout_bars,
            limit_fallback_market=limit_fallback_market, stop_dist_pts=sp, hard_exit_min_et=hard_exit_min_et,
            forced_exit_idx=ev.get("forced_exit_idx"), ema_trail_period=ema_trail_period,
            ema_trail_act_r=ema_trail_act_r, risk_pts_override=rp, module_name=mod, instrument="NQ",
        )
        if res is not None:
            rows.append(res)
    return _trades_df_from_rows(rows)


# ---------------------------------------------------------------------------
# Metrics: Profitability + Anti-copy-trading telemetry
# ---------------------------------------------------------------------------


def _trade_net_r(df: pd.DataFrame, escenario: str = "base", use_micro: bool = False) -> np.ndarray:
    if df.empty:
        return np.zeros(0, dtype=np.float64)
    imap = {"NQ": "MNQ" if use_micro else "NQ", "ES": "MES" if use_micro else "ES"}
    c_pts = np.array([costos.friccion_rt_puntos(imap.get(i, i), escenario) for i in df["instrument"].astype(str)], dtype=np.float64)
    return df["weight"].to_numpy(np.float64) * (df["pnl_pts"].to_numpy(np.float64) - c_pts) / df["risk_pts"].to_numpy(np.float64)


def _daily_r_series(df: pd.DataFrame, desc_dates: List[int], escenario: str = "base", use_micro: bool = False) -> pd.Series:
    if df.empty:
        return pd.Series(0.0, index=desc_dates, dtype=np.float64)
    nr = _trade_net_r(df, escenario, use_micro)
    s = pd.Series(nr, index=df["trade_date"].to_numpy(np.int64)).groupby(level=0).sum()
    return s.reindex(desc_dates, fill_value=0.0)


def _perf_stats(df: pd.DataFrame, desc_dates: List[int], desc_months: List[str], orig_sum_r: Optional[float] = None) -> Dict[str, Any]:
    nm, nd = len(desc_months), len(desc_dates)
    if df.empty:
        return {k: 0.0 for k in ("n_ops", "n_legs", "ops_mes", "sum_r_1x", "net_r_op_1x", "r_mes_1x", "t_mensual_1x", "pct_meses_pos_1x", "sharpe_1x", "maxdd_r_1x", "retencion_pct", "sum_r_adv", "net_r_op_adv", "r_mes_adv", "sum_r_micro_1x", "net_r_op_micro_1x", "r_mes_micro_1x", "sum_r_micro_adv", "net_r_op_micro_adv")}
    n_ops = float(df["weight"].sum())
    r1 = _trade_net_r(df, "base", False)
    ra = _trade_net_r(df, "adverso", False)
    rm1 = _trade_net_r(df, "base", True)
    rma = _trade_net_r(df, "adverso", True)
    d_arr = _daily_r_series(df, desc_dates, "base", False).to_numpy(np.float64)
    eq = np.cumsum(d_arr)
    peak = np.maximum.accumulate(np.r_[0.0, eq])[1:]
    maxdd = float(np.min(eq - peak))
    sd_d = float(np.std(d_arr, ddof=1)) if nd > 1 else 0.0
    sharpe = float((np.mean(d_arr) / sd_d) * math.sqrt(252.0)) if sd_d > 0 else 0.0
    m_keys = [f"{td // 10000:04d}-{(td // 100) % 100:02d}" for td in desc_dates]
    m_arr = pd.Series(d_arr, index=m_keys).groupby(level=0).sum().reindex(desc_months, fill_value=0.0).to_numpy(np.float64)
    sd_m = float(np.std(m_arr, ddof=1)) if nm > 1 else 0.0
    t_m = float((np.mean(m_arr) / sd_m) * math.sqrt(nm)) if sd_m > 0 else 0.0
    sum1 = float(r1.sum())
    ret = (100.0 * sum1 / orig_sum_r) if (orig_sum_r is not None and abs(orig_sum_r) > 1e-6) else 100.0
    return {
        "n_ops": round(n_ops, 1), "n_legs": int(len(df)), "ops_mes": round(n_ops / nm, 2),
        "sum_r_1x": round(sum1, 2), "net_r_op_1x": round(sum1 / n_ops, 4),
        "r_mes_1x": round(sum1 / nm, 3), "t_mensual_1x": round(t_m, 2),
        "pct_meses_pos_1x": round(float(np.mean(m_arr > 0.0) * 100.0), 1),
        "sharpe_1x": round(sharpe, 2), "maxdd_r_1x": round(maxdd, 2),
        "retencion_pct": round(ret, 1),
        "sum_r_adv": round(float(ra.sum()), 2), "net_r_op_adv": round(float(ra.sum()) / n_ops, 4),
        "r_mes_adv": round(float(ra.sum()) / nm, 3),
        "sum_r_micro_1x": round(float(rm1.sum()), 2), "net_r_op_micro_1x": round(float(rm1.sum()) / n_ops, 4),
        "r_mes_micro_1x": round(float(rm1.sum()) / nm, 3),
        "sum_r_micro_adv": round(float(rma.sum()), 2), "net_r_op_micro_adv": round(float(rma.sum()) / n_ops, 4),
    }


def _open_minutes_sets(df: pd.DataFrame) -> Tuple[set[int], set[Tuple[int, int]]]:
    mins: set[int] = set()
    mins_s: set[Tuple[int, int]] = set()
    if df.empty:
        return mins, mins_s
    for a, b, s in zip(
        (df["entry_time_utc"].to_numpy(np.int64) // _NS_PER_MIN).tolist(),
        (df["exit_time_utc"].to_numpy(np.int64) // _NS_PER_MIN).tolist(),
        df["side"].to_numpy(np.int64).tolist(),
    ):
        hi = min(max(a + 1, b), a + 1440)
        for m in range(a, hi):
            mins.add(m); mins_s.add((m, s))
    return mins, mins_s


def _anticopy_telemetry(df_var: pd.DataFrame, df_orig: pd.DataFrame, desc_dates: List[int]) -> Dict[str, float]:
    if df_var.empty or df_orig.empty:
        return {"pct_entry_pm60s": 0.0, "pct_exit_pm60s": 0.0, "pct_exact_entry_px": 0.0, "jaccard_open_min": 0.0, "jaccard_open_min_signed": 0.0, "corr_daily_pnl": 0.0, "pct_entry_pm60s_any_side": 0.0}
    in_s = {s: np.sort(df_orig[df_orig["side"] == s]["entry_time_utc"].to_numpy(np.int64)) for s in (-1, 1)}
    out_s = {s: np.sort(df_orig[df_orig["side"] == s]["exit_time_utc"].to_numpy(np.int64)) for s in (-1, 1)}
    in_all = np.sort(df_orig["entry_time_utc"].to_numpy(np.int64))
    px_map: Dict[Tuple[int, int, str], List[float]] = {}
    for r in df_orig.itertuples(index=False):
        px_map.setdefault((int(r.trade_date), int(r.side), str(r.instrument)), []).append(float(r.entry_price))
    w_tot = float(df_var["weight"].sum())
    eh = xh = ph = ah = 0.0
    for r in df_var.itertuples(index=False):
        w, s, ein, xout = float(r.weight), int(r.side), int(r.entry_time_utc), int(r.exit_time_utc)
        ref_i = in_s[s]
        if len(ref_i):
            p = int(np.searchsorted(ref_i, ein))
            if (p < len(ref_i) and ref_i[p] - ein <= _NS_PER_MIN) or (p > 0 and ein - ref_i[p - 1] <= _NS_PER_MIN):
                eh += w
        ref_o = out_s[s]
        if len(ref_o):
            p = int(np.searchsorted(ref_o, xout))
            if (p < len(ref_o) and ref_o[p] - xout <= _NS_PER_MIN) or (p > 0 and xout - ref_o[p - 1] <= _NS_PER_MIN):
                xh += w
        pa = int(np.searchsorted(in_all, ein))
        if (pa < len(in_all) and in_all[pa] - ein <= _NS_PER_MIN) or (pa > 0 and ein - in_all[pa - 1] <= _NS_PER_MIN):
            ah += w
        cand = px_map.get((int(r.trade_date), s, str(r.instrument)))
        if cand and any(abs(float(r.entry_price) - op) < 1e-6 for op in cand):
            ph += w
    mv, mvs = _open_minutes_sets(df_var)
    mo, mos = _open_minutes_sets(df_orig)
    jac = len(mv & mo) / len(mv | mo) if (mv or mo) else 0.0
    jac_s = len(mvs & mos) / len(mvs | mos) if (mvs or mos) else 0.0
    dv = _daily_r_series(df_var, desc_dates, "base", False).to_numpy(np.float64)
    do = _daily_r_series(df_orig, desc_dates, "base", False).to_numpy(np.float64)
    corr = float(np.corrcoef(dv, do)[0, 1]) if (np.std(dv) > 1e-12 and np.std(do) > 1e-12) else 0.0
    return {
        "pct_entry_pm60s": round(100.0 * eh / w_tot, 1),
        "pct_exit_pm60s": round(100.0 * xh / w_tot, 1),
        "pct_exact_entry_px": round(100.0 * ph / w_tot, 1),
        "jaccard_open_min": round(float(jac), 3),
        "jaccard_open_min_signed": round(float(jac_s), 3),
        "corr_daily_pnl": round(corr, 3),
        "pct_entry_pm60s_any_side": round(100.0 * ah / w_tot, 1),
    }


def _evaluate(name: str, family: str, df_var: pd.DataFrame, df_orig: pd.DataFrame, desc_dates: List[int], desc_months: List[str], orig_sum_r: float) -> Dict[str, Any]:
    return {"name": name, "family": family, **_perf_stats(df_var, desc_dates, desc_months, orig_sum_r=orig_sum_r), **_anticopy_telemetry(df_var, df_orig, desc_dates)}


def _ops_for_diag(name: str, df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["variante", "R", "mes"])
    return pd.DataFrame({
        "variante": name,
        "R": _trade_net_r(df, "base", False),
        "mes": [f"{int(td) // 10000:04d}-{(int(td) // 100) % 100:02d}" for td in df["trade_date"].to_numpy(np.int64)],
    })


def _pick_best(rows: List[Dict[str, Any]], orig_name: str, sync_limit: float = 15.0) -> Tuple[Dict[str, Any], str]:
    cands = [r for r in rows if r["name"] != orig_name and r["n_ops"] >= 30]
    strict = [r for r in cands if r["pct_entry_pm60s"] < sync_limit and r["pct_exit_pm60s"] < sync_limit]
    if strict:
        return max(strict, key=lambda r: (r["retencion_pct"], r["sum_r_1x"])), "strict_both_lt15"
    one = [r for r in cands if (r["pct_entry_pm60s"] < sync_limit or r["pct_exit_pm60s"] < sync_limit) and r["retencion_pct"] >= 80.0]
    if one:
        return max(one, key=lambda r: r["retencion_pct"] - 0.5 * (r["pct_entry_pm60s"] + r["pct_exit_pm60s"])), "one_side_lt15_ret_ge80"
    low = [r for r in cands if 0.5 * (r["pct_entry_pm60s"] + r["pct_exit_pm60s"]) < 25.0]
    if low:
        return max(low, key=lambda r: r["sum_r_1x"]), "mean_sync_lt25"
    return max(cands, key=lambda r: r["sum_r_1x"] - 0.1 * (r["pct_entry_pm60s"] + r["pct_exit_pm60s"])), "pareto_fallback"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    _assert_dst_exact()
    print("=== EdgeLab FundedSync Anti-Copy-Trading Study (DESC < 2026-10-01) ===", flush=True)

    # [1/6] Load NQ (2009-10..2026-09-30 for T KNN warmup since 2010) & ES (2019-06..2026-09-30)
    print("[1/6] Loading NQ and ES M1 parquets with exact vectorized DST...", flush=True)
    md_nq = load_eth_m1(DATA_DIR / "NQ_M1_nonadj_utc.parquet", "2009-10-01", 0.25)
    md_es = load_eth_m1(DATA_DIR / "ES_M1_nonadj_utc.parquet", "2019-06-01", 0.25)
    desc_dates = sorted([int(td) for td in md_nq["d_td"] if EVAL_START_TD <= int(td) < EVAL_END_TD_EXCL and a5_bloque(int(td)) == "DESC"])
    desc_set = set(desc_dates)
    desc_months = sorted({f"{td // 10000:04d}-{(td // 100) % 100:02d}" for td in desc_dates})
    print(f"  Loaded in {time.perf_counter()-t0:.1f}s | NQ={md_nq['n']:,} bars | ES={md_es['n']:,} bars | DESC POST_2020={len(desc_dates)} sessions ({desc_dates[0]}..{desc_dates[-1]}), {len(desc_months)} months", flush=True)

    # ES lookup maps for cross-execution
    cut_ns = int(pd.Timestamp("2019-12-01", tz="UTC").value)
    es_mask = md_es["close_ns"] >= cut_ns
    es_idxs = np.flatnonzero(es_mask)
    es_ts_map = dict(zip(md_es["close_ns"][es_idxs].tolist(), es_idxs.tolist()))
    es_orb_map: Dict[int, float] = {}
    for td, (s, e) in md_es["ses_bounds"].items():
        if EVAL_START_TD <= td < EVAL_END_TD_EXCL:
            m = (md_es["open_min_et"][s:e + 1] >= 570) & (md_es["close_min_et"][s:e + 1] <= 585)
            if m.sum() >= 10:
                es_orb_map[td] = float(np.max(md_es["high"][s:e + 1][m]) - np.min(md_es["low"][s:e + 1][m]))

    costs_info = {sym: _get_costs(sym) for sym in ("NQ", "MNQ", "ES", "MES", "YM", "MYM")}
    print("  Canonical costs (pts base/adv):", {k: (round(v["base_pts"], 4), round(v["adv_pts"], 4)) for k, v in costs_info.items()}, flush=True)

    # [2/6] Baselines & parity sanity
    print(f"[2/6] Running baselines (T, R, N, W)... (t={time.perf_counter()-t0:.1f}s)", flush=True)
    t_all, t_signals = run_t_fast(md_nq)
    t_orig = _filter_desc(t_all, desc_set)
    t_rep0 = replay_t_signals(t_signals, md_nq, delay_bars=0)
    print(f"  T_ORIG={len(t_orig)} DESC trades (sumR={_perf_stats(t_orig, desc_dates, desc_months)['sum_r_1x']:+.2f}); replay(d=0)={len(t_rep0)} (sumR={_perf_stats(t_rep0, desc_dates, desc_months)['sum_r_1x']:+.2f}); signals={len(t_signals)}", flush=True)

    r_start_idx = int(np.searchsorted(md_nq["close_ns"], int(pd.Timestamp("2019-06-01", tz="UTC").value)))
    r_sig_cache: Dict[Tuple[int, int, int], List[Dict[str, Any]]] = {}
    def _rr(bar_min=10, phase_min=0, hard_exit_min_et=960, **kw):
        ck = (int(bar_min), int(phase_min), int(hard_exit_min_et))
        if ck not in r_sig_cache:
            r_sig_cache[ck] = extract_r_signals(md_nq, AtrPhaseConfig(), bar_min=bar_min, phase_min=phase_min, hard_exit_min_et=hard_exit_min_et, start_idx=r_start_idx)
        return replay_r_signals(r_sig_cache[ck], md_nq, hard_exit_min_et=hard_exit_min_et, **kw)

    r_orig = _rr()
    n_ev_orig = run_n_signals(md_nq, bar_min=1)
    n_orig = replay_nw_signals(n_ev_orig, md_nq, "N")
    w_ev_orig = run_w_signals(md_nq, bar_min=1)
    w_orig = replay_nw_signals(w_ev_orig, md_nq, "W")
    print(f"  R_ORIG={len(r_orig)} | N_ORIG={len(n_orig)} | W_ORIG={len(w_orig)} DESC trades (t={time.perf_counter()-t0:.1f}s)", flush=True)

    dfs_T: Dict[str, pd.DataFrame] = {"T_ORIG": t_orig}
    dfs_R: Dict[str, pd.DataFrame] = {"R_ORIG": r_orig}
    dfs_N: Dict[str, pd.DataFrame] = {"N_ORIG": n_orig}
    dfs_W: Dict[str, pd.DataFrame] = {"W_ORIG": w_orig}

    # [3/6] Module T variants
    print(f"[3/6] Evaluating Module T variants... (t={time.perf_counter()-t0:.1f}s)", flush=True)
    t_orig_sum = _perf_stats(t_orig, desc_dates, desc_months)["sum_r_1x"]
    t_results = [_evaluate("T_ORIG", "baseline", t_orig, t_orig, desc_dates, desc_months, t_orig_sum)]
    t_diag_ops = [_ops_for_diag("T_ORIG", t_orig)]

    def add_t(name: str, fam: str, df_t: pd.DataFrame) -> None:
        dfs_T[name] = df_t
        t_results.append(_evaluate(name, fam, df_t, t_orig, desc_dates, desc_months, t_orig_sum))
        t_diag_ops.append(_ops_for_diag(name, df_t))

    for d in (1, 2, 3, 5, 10, 15):
        add_t(f"T_delay_{d}m", "exec_delay", replay_t_signals(t_signals, md_nq, delay_bars=d))
    for k, to in ((0.15, 15), (0.25, 20), (0.35, 30), (0.50, 45)):
        add_t(f"T_lim_orb{int(k*100):03d}_t{to}", "limit_nofb", replay_t_signals(t_signals, md_nq, limit_orb_mult=k, limit_timeout_bars=to, limit_fallback_market=False))
    for k, to in ((0.15, 15), (0.25, 20), (0.35, 30)):
        add_t(f"T_lim_orb{int(k*100):03d}_t{to}_fb", "limit_fb", replay_t_signals(t_signals, md_nq, limit_orb_mult=k, limit_timeout_bars=to, limit_fallback_market=True))
    for k, to in ((0.10, 20), (0.15, 30)):
        add_t(f"T_lim_atr{int(k*100):03d}_t{to}_fb", "limit_fb", replay_t_signals(t_signals, md_nq, limit_atr_mult=k, limit_timeout_bars=to, limit_fallback_market=True))
    add_t("T_tr2_d0_d5", "tranche2", replay_t_signals(t_signals, md_nq, tranches=[{"weight": 0.5, "delay_bars": 0}, {"weight": 0.5, "delay_bars": 5}]))
    add_t("T_tr2_d2_d8", "tranche2", replay_t_signals(t_signals, md_nq, tranches=[{"weight": 0.5, "delay_bars": 2}, {"weight": 0.5, "delay_bars": 8}]))
    add_t("T_tr2_d2_lim025fb", "tranche2", replay_t_signals(t_signals, md_nq, tranches=[{"weight": 0.5, "delay_bars": 2}, {"weight": 0.5, "limit_orb_mult": 0.25, "limit_timeout_bars": 20, "limit_fallback_market": True}]))
    add_t("T_tr2_d3_lim035fb", "tranche2", replay_t_signals(t_signals, md_nq, tranches=[{"weight": 0.5, "delay_bars": 3}, {"weight": 0.5, "limit_orb_mult": 0.35, "limit_timeout_bars": 30, "limit_fallback_market": True}]))
    for lbl, st, en, nb in (
        ("T_orb_0930_0942", 570, 582, 12),
        ("T_orb_0931_0946", 571, 586, 15),
        ("T_orb_0932_0947", 572, 587, 15),
        ("T_orb_0933_0948", 573, 588, 15),
        ("T_orb_0930_0948", 570, 588, 18),
    ):
        cfg_sh = replace(FtmConfig(), orb_start_minute_et=st, orb_end_minute_et=en, orb_bars=nb, quarter_hour_start_minute_et=en + 15)
        df_sh, _ = run_t_fast(md_nq, cfg=cfg_sh)
        add_t(lbl, "shifted_orb", _filter_desc(df_sh, desc_set))
    add_t("T_conf_3m", "confirm_bar", replay_t_signals(t_signals, md_nq, confirm_bars=3))
    add_t("T_conf_4m", "confirm_bar", replay_t_signals(t_signals, md_nq, confirm_bars=4))
    add_t("T_exit_1547", "exit_mod", replay_t_signals(t_signals, md_nq, disable_cond_exit=True, hard_exit_min_et=947))
    add_t("T_exit_1552", "exit_mod", replay_t_signals(t_signals, md_nq, disable_cond_exit=True, hard_exit_min_et=952))
    add_t("T_exit_eod1552_notgt", "exit_mod", replay_t_signals(t_signals, md_nq, disable_target=True, disable_step_lock=True, disable_cond_exit=True, hard_exit_min_et=952))
    add_t("T_exit_tgt20_1547", "exit_mod", replay_t_signals(t_signals, md_nq, target_r_override=2.0, disable_cond_exit=True, hard_exit_min_et=947))
    add_t("T_exit_tgt40_1547", "exit_mod", replay_t_signals(t_signals, md_nq, target_r_override=4.0, disable_cond_exit=True, hard_exit_min_et=947))
    add_t("T_exit_ema30_1547", "exit_mod", replay_t_signals(t_signals, md_nq, disable_cond_exit=True, hard_exit_min_et=947, ema_trail_period=30, ema_trail_act_r=0.5))
    add_t("T_stop_150x", "stop_mod", replay_t_signals(t_signals, md_nq, stop_mult_scale=1.5))
    df_t_es = replay_t_signals(t_signals, md_nq, md_es, es_ts_map, es_orb_map, cross_exec_es=True)
    add_t("T_xexec_ES", "cross_exec", df_t_es)
    df_t_es_ac = replay_t_signals(t_signals, md_nq, md_es, es_ts_map, es_orb_map, cross_exec_es=True, delay_bars=2, disable_cond_exit=True, hard_exit_min_et=947)
    add_t("T_xexec_ES_d2_1547", "cross_exec", df_t_es_ac)
    add_t("T_ac_d2_1547", "combined_ac", replay_t_signals(t_signals, md_nq, delay_bars=2, disable_cond_exit=True, hard_exit_min_et=947))
    add_t("T_ac_d3_1547", "combined_ac", replay_t_signals(t_signals, md_nq, delay_bars=3, disable_cond_exit=True, hard_exit_min_et=947))
    add_t("T_ac_d2_lim025fb_1547", "combined_ac", replay_t_signals(t_signals, md_nq, delay_bars=2, limit_orb_mult=0.25, limit_timeout_bars=20, limit_fallback_market=True, disable_cond_exit=True, hard_exit_min_et=947))
    add_t("T_ac_d2_eod1552_notgt", "combined_ac", replay_t_signals(t_signals, md_nq, delay_bars=2, disable_target=True, disable_step_lock=True, disable_cond_exit=True, hard_exit_min_et=952))
    add_t("T_ac_tr2_d2_lim025_1547", "combined_ac", replay_t_signals(t_signals, md_nq, disable_cond_exit=True, hard_exit_min_et=947, tranches=[{"weight": 0.5, "delay_bars": 2}, {"weight": 0.5, "limit_orb_mult": 0.25, "limit_timeout_bars": 20, "limit_fallback_market": True}]))
    add_t("T_ac_lim025fb_tgt40_1547", "combined_ac", replay_t_signals(t_signals, md_nq, limit_orb_mult=0.25, limit_timeout_bars=20, limit_fallback_market=True, target_r_override=4.0, disable_cond_exit=True, hard_exit_min_et=947))
    dnq = dfs_T["T_ac_d2_1547"].copy(); dnq["weight"] *= 0.5
    des = df_t_es_ac.copy(); des["weight"] *= 0.5
    add_t("T_hybrid_50NQ_50ES_ac", "hybrid_ac", pd.concat([dnq, des], ignore_index=True))

    # [4/6] Module R variants
    print(f"[4/6] Evaluating Module R variants... (t={time.perf_counter()-t0:.1f}s)", flush=True)
    r_orig_sum = _perf_stats(r_orig, desc_dates, desc_months)["sum_r_1x"]
    r_results = [_evaluate("R_ORIG", "baseline", r_orig, r_orig, desc_dates, desc_months, r_orig_sum)]
    r_diag_ops = [_ops_for_diag("R_ORIG", r_orig)]
    def add_r(name: str, fam: str, df_r: pd.DataFrame) -> None:
        dfs_R[name] = df_r
        r_results.append(_evaluate(name, fam, df_r, r_orig, desc_dates, desc_months, r_orig_sum))
        r_diag_ops.append(_ops_for_diag(name, df_r))

    for ph, lbl in ((-2, "m2"), (-1, "m1"), (1, "p1"), (2, "p2"), (3, "p3")):
        add_r(f"R_bar10_ph_{lbl}", "clock_shift", _rr(bar_min=10, phase_min=ph))
    for bm in (6, 7, 8, 9, 11, 12, 13):
        add_r(f"R_bar{bm:02d}", "bar_size", _rr(bar_min=bm))
    for d in (2, 5):
        add_r(f"R_delay_{d}m", "exec_delay", _rr(delay_bars=d))
    for k, to, fb in ((0.10, 20, True), (0.15, 30, True), (0.20, 30, True), (0.20, 30, False)):
        add_r(f"R_lim_atr{int(k*100):03d}_t{to}_{'fb' if fb else 'nofb'}", "limit_entry", _rr(limit_atr_mult=k, limit_timeout_bars=to, limit_fallback_market=fb))
    add_r("R_exit_1547", "exit_mod", _rr(hard_exit_min_et=947))
    add_r("R_exit_1552", "exit_mod", _rr(hard_exit_min_et=952))
    add_r("R_exit_1535", "exit_mod", _rr(hard_exit_min_et=935))
    add_r("R_exit_ema60_1552", "exit_mod", _rr(hard_exit_min_et=952, ema_trail_period=60, ema_trail_act_r=0.5))
    for sm in (0.35, 0.50, 0.75, 1.00):
        add_r(f"R_stop_{int(sm*100):03d}atr", "stop_mod", _rr(stop_atr_daily_mult=sm))
    add_r("R_ac_ph_p2_1547", "combined_ac", _rr(bar_min=10, phase_min=2, hard_exit_min_et=947))
    add_r("R_ac_b12_1547", "combined_ac", _rr(bar_min=12, hard_exit_min_et=947))
    add_r("R_ac_b11_1552", "combined_ac", _rr(bar_min=11, hard_exit_min_et=952))
    add_r("R_ac_d2_lim010fb_1547", "combined_ac", _rr(delay_bars=2, limit_atr_mult=0.10, limit_timeout_bars=20, limit_fallback_market=True, hard_exit_min_et=947))
    add_r("R_ac_ph_p2_lim010fb_1547", "combined_ac", _rr(bar_min=10, phase_min=2, limit_atr_mult=0.10, limit_timeout_bars=20, limit_fallback_market=True, hard_exit_min_et=947))
    add_r("R_ac_b12_lim010fb_1552", "combined_ac", _rr(bar_min=12, limit_atr_mult=0.10, limit_timeout_bars=20, limit_fallback_market=True, hard_exit_min_et=952))

    # [5/6] Module N & W variants
    print(f"[5/6] Evaluating Module N and W variants... (t={time.perf_counter()-t0:.1f}s)", flush=True)
    n_orig_sum = _perf_stats(n_orig, desc_dates, desc_months)["sum_r_1x"]
    n_results = [_evaluate("N_ORIG", "baseline", n_orig, n_orig, desc_dates, desc_months, n_orig_sum)]
    n_diag_ops = [_ops_for_diag("N_ORIG", n_orig)]
    def add_n(name: str, fam: str, df_n: pd.DataFrame) -> None:
        dfs_N[name] = df_n
        n_results.append(_evaluate(name, fam, df_n, n_orig, desc_dates, desc_months, n_orig_sum))
        n_diag_ops.append(_ops_for_diag(name, df_n))

    for d in (2, 3, 5):
        add_n(f"N_delay_{d}m", "exec_delay", replay_nw_signals(n_ev_orig, md_nq, "N", delay_bars=d))
    for bm in (4, 6, 7):
        add_n(f"N_bar{bm:02d}", "bar_size", replay_nw_signals(run_n_signals(md_nq, bar_min=bm), md_nq, "N"))
    for k, to, fb in ((0.10, 20, True), (0.15, 30, True), (0.15, 30, False)):
        add_n(f"N_lim_atr{int(k*100):03d}_t{to}_{'fb' if fb else 'nofb'}", "limit_entry", replay_nw_signals(n_ev_orig, md_nq, "N", limit_atr_mult=k, limit_timeout_bars=to, limit_fallback_market=fb))
    add_n("N_exit_1547", "exit_mod", replay_nw_signals(n_ev_orig, md_nq, "N", hard_exit_min_et=947))
    add_n("N_exit_1552", "exit_mod", replay_nw_signals(n_ev_orig, md_nq, "N", hard_exit_min_et=952))
    add_n("N_exit_ema60_1552", "exit_mod", replay_nw_signals(n_ev_orig, md_nq, "N", hard_exit_min_et=952, ema_trail_period=60, ema_trail_act_r=0.5))
    for sm in (0.35, 0.50, 0.75, 1.00):
        add_n(f"N_stop_{int(sm*100):03d}atr", "stop_mod", replay_nw_signals(n_ev_orig, md_nq, "N", stop_atr_daily_mult=sm))
    add_n("N_ac_d2_1547", "combined_ac", replay_nw_signals(n_ev_orig, md_nq, "N", delay_bars=2, hard_exit_min_et=947))
    add_n("N_ac_d3_lim010fb_1547", "combined_ac", replay_nw_signals(n_ev_orig, md_nq, "N", delay_bars=3, limit_atr_mult=0.10, limit_timeout_bars=20, limit_fallback_market=True, hard_exit_min_et=947))
    add_n("N_ac_b6_1547", "combined_ac", replay_nw_signals(run_n_signals(md_nq, bar_min=6, hard_exit_min_et=947), md_nq, "N", hard_exit_min_et=947))
    add_n("N_ac_b7_1552", "combined_ac", replay_nw_signals(run_n_signals(md_nq, bar_min=7, hard_exit_min_et=952), md_nq, "N", hard_exit_min_et=952))

    w_orig_sum = _perf_stats(w_orig, desc_dates, desc_months)["sum_r_1x"]
    w_results = [_evaluate("W_ORIG", "baseline", w_orig, w_orig, desc_dates, desc_months, w_orig_sum)]
    w_diag_ops = [_ops_for_diag("W_ORIG", w_orig)]
    def add_w(name: str, fam: str, df_w: pd.DataFrame) -> None:
        dfs_W[name] = df_w
        w_results.append(_evaluate(name, fam, df_w, w_orig, desc_dates, desc_months, w_orig_sum))
        w_diag_ops.append(_ops_for_diag(name, df_w))

    for d in (1, 2, 3):
        add_w(f"W_delay_{d}m", "exec_delay", replay_nw_signals(w_ev_orig, md_nq, "W", delay_bars=d))
    for bm in (4, 6, 7):
        add_w(f"W_bar{bm:02d}", "bar_size", replay_nw_signals(run_w_signals(md_nq, bar_min=bm), md_nq, "W"))
    for k, to in ((0.05, 15), (0.10, 20)):
        add_w(f"W_lim_atr{int(k*100):03d}_t{to}_fb", "limit_entry", replay_nw_signals(w_ev_orig, md_nq, "W", limit_atr_mult=k, limit_timeout_bars=to, limit_fallback_market=True))
    add_w("W_exit_1547", "exit_mod", replay_nw_signals(w_ev_orig, md_nq, "W", hard_exit_min_et=947))
    add_w("W_exit_1552", "exit_mod", replay_nw_signals(w_ev_orig, md_nq, "W", hard_exit_min_et=952))
    for sm in (0.15, 0.25, 0.50):
        add_w(f"W_stop_{int(sm*100):03d}atr", "stop_mod", replay_nw_signals(w_ev_orig, md_nq, "W", stop_atr_daily_mult=sm))
    add_w("W_ac_b6_1547", "combined_ac", replay_nw_signals(run_w_signals(md_nq, bar_min=6, hard_exit_min_et=947), md_nq, "W", hard_exit_min_et=947))
    add_w("W_ac_b7_1552", "combined_ac", replay_nw_signals(run_w_signals(md_nq, bar_min=7, hard_exit_min_et=952), md_nq, "W", hard_exit_min_et=952))
    add_w("W_ac_d2_1547", "combined_ac", replay_nw_signals(w_ev_orig, md_nq, "W", delay_bars=2, hard_exit_min_et=947))
    cfg_ws = VwapCrossConfig(allow_reentries=False, use_vwap_slope_filter=True)
    add_w("W_struct_noreent_slope_b6_1547", "struct_ac", replay_nw_signals(run_w_signals(md_nq, cfg=cfg_ws, bar_min=6, hard_exit_min_et=947), md_nq, "W", hard_exit_min_et=947))

    # [6/6] Best selections, combined baskets, K55/K56 diagnostics
    print(f"[6/6] Building baskets & diagnostics... (t={time.perf_counter()-t0:.1f}s)", flush=True)
    best_T, crit_T = _pick_best(t_results, "T_ORIG")
    best_R, crit_R = _pick_best(r_results, "R_ORIG")
    best_N, crit_N = _pick_best(n_results, "N_ORIG")
    best_W, crit_W = _pick_best([x for x in w_results if x["family"] != "struct_ac"], "W_ORIG")

    def _combine(dfs: List[pd.DataFrame]) -> pd.DataFrame:
        ne = [d for d in dfs if not d.empty]
        return pd.concat(ne, ignore_index=True).sort_values(["entry_time_utc", "exit_time_utc"], kind="mergesort").reset_index(drop=True) if ne else _trades_df_from_rows([])

    b_orig_trnw = _combine([dfs_T["T_ORIG"], dfs_R["R_ORIG"], dfs_N["N_ORIG"], dfs_W["W_ORIG"]])
    b_ac_trnw = _combine([dfs_T[best_T["name"]], dfs_R[best_R["name"]], dfs_N[best_N["name"]], dfs_W[best_W["name"]]])
    b_ac_trnw_ws = _combine([dfs_T[best_T["name"]], dfs_R[best_R["name"]], dfs_N[best_N["name"]], dfs_W["W_struct_noreent_slope_b6_1547"]])
    b_orig_tr = _combine([dfs_T["T_ORIG"], dfs_R["R_ORIG"]])
    b_ac_tr = _combine([dfs_T[best_T["name"]], dfs_R[best_R["name"]]])
    b_ac_tr_es = _combine([dfs_T["T_xexec_ES_d2_1547"], dfs_R[best_R["name"]]])
    b_ac_tr_hyb = _combine([dfs_T["T_hybrid_50NQ_50ES_ac"], dfs_R[best_R["name"]]])

    trnw_s = _perf_stats(b_orig_trnw, desc_dates, desc_months)["sum_r_1x"]
    tr_s = _perf_stats(b_orig_tr, desc_dates, desc_months)["sum_r_1x"]
    baskets = [
        _evaluate("BASKET_ORIG_TRNW", "basket_orig", b_orig_trnw, b_orig_trnw, desc_dates, desc_months, trnw_s),
        _evaluate(f"BASKET_AC_TRNW ({best_T['name']}+{best_R['name']}+{best_N['name']}+{best_W['name']})", "basket_ac", b_ac_trnw, b_orig_trnw, desc_dates, desc_months, trnw_s),
        _evaluate(f"BASKET_AC_TRNW_Wstruct ({best_T['name']}+{best_R['name']}+{best_N['name']}+W_struct)", "basket_ac", b_ac_trnw_ws, b_orig_trnw, desc_dates, desc_months, trnw_s),
        _evaluate("BASKET_ORIG_TR", "basket_orig", b_orig_tr, b_orig_tr, desc_dates, desc_months, tr_s),
        _evaluate(f"BASKET_AC_TR ({best_T['name']}+{best_R['name']})", "basket_ac", b_ac_tr, b_orig_tr, desc_dates, desc_months, tr_s),
        _evaluate(f"BASKET_AC_TR_ES (T_xexec_ES_d2_1547+{best_R['name']})", "basket_ac", b_ac_tr_es, b_orig_tr, desc_dates, desc_months, tr_s),
        _evaluate(f"BASKET_AC_TR_HYBRID (T_hybrid_50NQ_50ES_ac+{best_R['name']})", "basket_ac", b_ac_tr_hyb, b_orig_tr, desc_dates, desc_months, tr_s),
    ]

    diags = {}
    for mod, olist, bname, df_b in (("T", t_diag_ops, best_T["name"], dfs_T[best_T["name"]]), ("R", r_diag_ops, best_R["name"], dfs_R[best_R["name"]]), ("N", n_diag_ops, best_N["name"], dfs_N[best_N["name"]]), ("W", w_diag_ops, best_W["name"], dfs_W[best_W["name"]])):
        oa = pd.concat([o for o in olist if not o.empty], ignore_index=True)
        ob = _ops_for_diag(bname, df_b)
        diags[mod] = {
            "grilla": DG.diagnostico(oa, variante="variante", valor="R", mes="mes")["linea"],
            "episodios": DG.episodios(ob, valor="R", mes="mes", k=3)["linea"],
            "frecuencia": DG.frecuencia(ob, meses_totales=len(desc_months))["linea"],
        }
    for btag, bdf in (("BASKET_AC_TR", b_ac_tr), ("BASKET_AC_TRNW", b_ac_trnw)):
        ob = _ops_for_diag(btag, bdf)
        diags[btag] = {
            "episodios": DG.episodios(ob, valor="R", mes="mes", k=3)["linea"],
            "frecuencia": DG.frecuencia(ob, meses_totales=len(desc_months))["linea"],
        }

    print("\n=== BEST ANTI-COPY PER MODULE (DESC POST_2020) ===")
    for mod, b, cr in (("T", best_T, crit_T), ("R", best_R, crit_R), ("N", best_N, crit_N), ("W", best_W, crit_W)):
        print(f"  {mod}: {b['name']} [{cr}] | n={b['n_ops']} ({b['ops_mes']}/mo) | R/op={b['net_r_op_1x']:+.4f} | R/mo={b['r_mes_1x']:+.3f} | t={b['t_mensual_1x']:.2f} | ret={b['retencion_pct']:.1f}% | e±60s={b['pct_entry_pm60s']:.1f}% | x±60s={b['pct_exit_pm60s']:.1f}% | exactPx={b['pct_exact_entry_px']:.1f}% | jac={b['jaccard_open_min']:.3f} | corr={b['corr_daily_pnl']:.3f}")
    print("\n=== BASKETS (DESC POST_2020) ===")
    for b in baskets:
        print(f"  {b['name']} | sumR={b['sum_r_1x']:+.2f} | R/mo={b['r_mes_1x']:+.3f} | t={b['t_mensual_1x']:.2f} | Sh={b['sharpe_1x']:.2f} | DD={b['maxdd_r_1x']:.2f} | ret={b['retencion_pct']:.1f}% | e±60s={b['pct_entry_pm60s']:.1f}% | x±60s={b['pct_exit_pm60s']:.1f}% | exactPx={b['pct_exact_entry_px']:.1f}% | jac={b['jaccard_open_min']:.3f} | corr={b['corr_daily_pnl']:.3f}")

    elapsed = time.perf_counter() - t0
    payload = {
        "meta": {
            "script": "tools/fundedsync_anticopy_tr.py",
            "date_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "elapsed_sec": round(elapsed, 2),
            "partition": "HOLDOUT-A5 DESC strictly (< 2026-10-01; NO REP/HOLDOUT/EMBARGO/TERMINAL)",
            "eval_window": f"{EVAL_START_TD}..{EVAL_END_TD_EXCL - 1}",
            "desc_sessions": len(desc_dates), "desc_months": len(desc_months),
            "first_desc_session": desc_dates[0], "last_desc_session": desc_dates[-1],
            "clock_convention": "data/m1nt8 bar timestamps mark bar START; close = open + 60s (RELOJ_M1_NT8_INICIO_2026-12-25.md)",
            "r_unit_definition": {"T": "initial stop |entry - stop|", "R": "0.50 * prior ATR20_daily (or stop_pts on stop_mod)", "N": "0.50 * prior ATR20_daily (or stop_pts on stop_mod)", "W": "0.25 * prior ATR20_daily (or stop_pts on stop_mod)"},
            "costs_canonicos_pts": costs_info,
        },
        "selection": {
            "T": {"best": best_T["name"], "criterion": crit_T},
            "R": {"best": best_R["name"], "criterion": crit_R},
            "N": {"best": best_N["name"], "criterion": crit_N},
            "W": {"best": best_W["name"], "criterion": crit_W},
        },
        "modules": {"T": t_results, "R": r_results, "N": n_results, "W": w_results},
        "baskets": baskets,
        "diagnostics": diags,
    }
    jp = OUT_DIR / "RESULTADO.json"
    jp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved {jp} in {elapsed:.1f}s.", flush=True)


if __name__ == "__main__":
    main()
