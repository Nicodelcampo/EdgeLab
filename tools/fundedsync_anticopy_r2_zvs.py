#!/usr/bin/env python3
"""Round 2 Anti-Copy-Trading Engineering (STRICTLY DESC, < 2026-10-01) for FundedSync
core modules Z (ZetaTrendDay), V (VaultBreak: V_ORIG + V25_ORIG), and SOMEOD (S).
Explicitly excludes A20 from core stack.

Governance guarantees:
  - Strictly DESC only (a5_bloque(ses) == 'DESC', < 2026-10-01) via pyarrow predicate pushdown.
    ZERO access to REP, HOLDOUT, EMBARGO, TERMINAL, or HOLDOUT_VENTANAS.jsonl.
  - Clock rule (docs/incidents/RELOJ_M1_NT8_INICIO_2026-12-25.md): data/m1nt8 bar timestamps
    mark bar START; close of bar t is known at t + 1 min. Zero look-ahead (K48).
  - Range/ATR gap rule (docs/incidents/RANGO_MEDIO_CRUZA_HUECOS_DESC_2026-12-25.md):
    R2 variants use segment-aware ATR20 (reset when calendar gap > 5 days) and strictly
    contiguous prior-day checks. Long lookbacks (126/252d percentiles/bands) cannot fit
    inside 23d DESC chunks and are explicitly disclosed.
  - Canonical costs strictly from edgelab.costos (MNQ/NQ base & adv). Limit fills pay full taker friction.
  - CME roll sessions excluded (K68) via edgelab.metasimu.roll_nt8.detectar_rolls.
  - No vendor source copied; does NOT modify any existing repo file.

Outputs (ONLY allowed paths):
  docs/research/fundedsync_anticopy_r2_zvs_20261225/RESULTADO.md
  docs/research/fundedsync_anticopy_r2_zvs_20261225/RESULTADO.json
  docs/research/fundedsync_anticopy_r2_zvs_20261225/DAILY_R.json
"""
from __future__ import annotations

import datetime as dt
import gc
import json
import math
import sys
import time
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

# Reuse audited Round 1 read-only helpers for exact DESC loading, parity, and base metrics
import fundedsync_anticopy_zv as r1
from edgelab import costos
from edgelab.metasimu.roll_nt8 import detectar_rolls
from edgelab.research.fundedsyncstack.modulos_r_z_e_q import round_zeta_target

OUT_DIR = ROOT / "docs" / "research" / "fundedsync_anticopy_r2_zvs_20261225"
NQ_PARQUET = ROOT / "data" / "m1nt8" / "NQ_M1_nonadj_utc.parquet"
VIX_PARQUET = ROOT / "data" / "m1nt8" / "cboe_volatility_daily.parquet"

TICK = 0.25
MIN_NS = 60_000_000_000
SEC_NS = 1_000_000_000
DESDE_DATA = 20080101
HASTA_DATA = 20260930

# Evaluation windows (all strictly DESC)
WIN_LONG = (20100102, 20260731)   # 116 DESC months
WIN_PRIM = (20180102, 20260731)   # 60 DESC months (matches Round 1 Group B)
WIN_REC = (20200102, 20260731)    # 46 DESC months (aligns 1:1 with Group A)

# Canonical costs from edgelab.costos
FRIC_MNQ_BASE = float(costos.friccion_rt_puntos("MNQ", "base"))
FRIC_MNQ_ADV = float(costos.friccion_rt_puntos("MNQ", "adverso"))
FRIC_NQ_BASE = float(costos.friccion_rt_puntos("NQ", "base"))
FRIC_NQ_ADV = float(costos.friccion_rt_puntos("NQ", "adverso"))

TRADE_COLS = [
    "ses", "ses_out", "t_in_ns", "t_out_ns", "side",
    "p_in", "p_out", "risk_pts", "pnl_pts", "weight", "exit_name",
]


def _empty_trades() -> pd.DataFrame:
    return pd.DataFrame(columns=TRADE_COLS)


def _round_tick(px: float) -> float:
    return round(px / TICK) * TICK


def _yyyymmdd_to_date(f: int) -> dt.date:
    return dt.date(f // 10000, (f // 100) % 100, f % 100)


# =============================================================================
# 1. GAP-AWARE DAILY TABLES, ATR20_SEG, RTH VWAP, & CANONICAL CONTEXTO_RUPTURA
# =============================================================================

@dataclass
class R2Data:
    M: r1.PreparedM1                    # Round 1 PreparedM1 (with atr20_orig & ctx for ORIG parity)
    atr20_seg_map: Dict[int, float]     # Gap-aware ATR20 (resets when gap > 5d calendar)
    atr20_seg_min1_map: Dict[int, float]
    atr_gap_info: Dict[str, Any]
    contig_prev: Dict[int, int]         # cur_ses -> prev_ses ONLY if calendar gap <= 5 days
    contig_prev2: Dict[int, int]        # cur_ses -> prev2_ses ONLY if both gaps <= 5 days
    rth_daily: Dict[int, Dict[str, float]]  # ny_date -> {o,h,l,c,v,pv,vwap,rng,ibs,eff,ret}
    rth_vwap_cum: Dict[int, Tuple[float, float]]  # ny_date -> (cum_pv, cum_vol)
    ctx_r2: Dict[str, Any]              # Canonical CONTEXTO_RUPTURA using yesterday RTH (09:30-16:00 NY)
    # Fast RTH M1 arrays (09:30..16:00 ET, ny_min in [570, 960))
    rth_idx: np.ndarray
    rth_ses_starts: Dict[int, Tuple[int, int]]  # ny_date -> (start_pos, end_pos) in M arrays
    # Latency +1m lookup: bar-open ts_ns -> next bar open price (within same session)
    ts_to_m1_idx: Dict[int, int]


def build_r2_data(D: pd.DataFrame, roll_ses: set[int]) -> R2Data:
    # 1. Round 1 parity structures (cross-gap ATR20 used ONLY by ORIG parity runs)
    atr20_orig = r1.compute_atr20_causal(D, roll_ses)
    ctx_r1 = r1.build_context_tables(D, atr20_orig, VIX_PARQUET)
    M = r1.prepare_m1(D, atr20_orig, ctx_r1)

    # 2. Daily CME session H-L ranges and gap-aware ATR20 (docs/incidents/RANGO_MEDIO_CRUZA_HUECOS_DESC_2026-12-25.md)
    ses_arr = M.ses
    tmp = pd.DataFrame({"ses": ses_arr, "h": M.h, "l": M.l})
    daily = tmp.groupby("ses", sort=True).agg(h=("h", "max"), l=("l", "min"))
    daily["rng"] = daily["h"] - daily["l"]
    all_ses = daily.index.to_numpy(np.int64)
    all_dates = [_yyyymmdd_to_date(int(s)) for s in all_ses]

    # Contiguity flag (gap <= 5 calendar days from previous DESC session)
    contig_flag = np.zeros(len(all_ses), dtype=bool)
    n_gaps = 0
    for i in range(1, len(all_ses)):
        if (all_dates[i] - all_dates[i - 1]).days <= 5:
            contig_flag[i] = True
        else:
            n_gaps += 1
    seg_id = np.cumsum(~contig_flag)

    # Non-roll range per session, rolling strictly inside contiguous segment
    rng_clean = daily["rng"].where(~daily.index.isin(roll_ses), np.nan)
    atr_seg_5 = (
        rng_clean.groupby(seg_id)
        .transform(lambda y: y.rolling(20, min_periods=5).mean().shift(1))
    )
    atr_seg_1 = (
        rng_clean.groupby(seg_id)
        .transform(lambda y: y.rolling(20, min_periods=1).mean().shift(1))
    )
    # Forward fill ONLY within same contiguous segment
    atr_seg_5 = atr_seg_5.groupby(seg_id).ffill()
    atr_seg_1 = atr_seg_1.groupby(seg_id).ffill()

    atr20_seg_map = {int(s): float(v) for s, v in zip(all_ses, atr_seg_5.to_numpy()) if np.isfinite(v) and v > 0}
    atr20_seg_min1_map = {int(s): float(v) for s, v in zip(all_ses, atr_seg_1.to_numpy()) if np.isfinite(v) and v > 0}

    # Count warmup exclusions in 2018-2026 DESC
    m_18 = (all_ses >= WIN_PRIM[0]) & (all_ses <= WIN_PRIM[1])
    n_18_tot = int(m_18.sum())
    n_18_ok5 = int(sum(1 for s in all_ses[m_18] if int(s) in atr20_seg_map))
    n_18_ok1 = int(sum(1 for s in all_ses[m_18] if int(s) in atr20_seg_min1_map))
    n_18_gaps = int(np.sum(~contig_flag[m_18]))
    atr_gap_info = {
        "n_gaps_total_2008_2026": n_gaps,
        "n_gaps_2018_2026": n_18_gaps,
        "sessions_2018_2026": n_18_tot,
        "sessions_valid_atr20_min5": n_18_ok5,
        "sessions_excluded_warmup_min5": n_18_tot - n_18_ok5,
        "sessions_valid_atr20_min1": n_18_ok1,
        "sessions_excluded_warmup_min1": n_18_tot - n_18_ok1,
    }

    # 3. RTH daily summary (09:30 <= ny_min < 16:00 ET -> ny_min in [570, 960))
    rth_mask = (M.ny_min >= 570) & (M.ny_min < 960)
    rth_idx = np.flatnonzero(rth_mask)
    rth_dates = M.ny_date[rth_idx]
    chg = np.flatnonzero(rth_dates[1:] != rth_dates[:-1]) + 1
    starts = np.concatenate(([0], chg))
    ends = np.concatenate((chg, [len(rth_dates)]))

    rth_daily: Dict[int, Dict[str, float]] = {}
    rth_vwap_cum: Dict[int, Tuple[float, float]] = {}
    rth_ses_starts: Dict[int, Tuple[int, int]] = {}
    rth_ses_list: List[int] = []
    for st, en in zip(starts, ends):
        d_i = int(rth_dates[st])
        i0 = int(rth_idx[st])
        i1 = int(rth_idx[en - 1]) + 1
        rth_ses_starts[d_i] = (i0, i1)
        if en - st < 300:  # skip half-days / severely incomplete RTH sessions for daily qualifiers
            continue
        o_s = float(M.o[rth_idx[st]])
        h_s = float(np.max(M.h[rth_idx[st:en]]))
        l_s = float(np.min(M.l[rth_idx[st:en]]))
        c_s = float(M.c[rth_idx[en - 1]])
        v_arr = np.maximum(0.0, M.v[rth_idx[st:en]])
        tp_arr = (M.h[rth_idx[st:en]] + M.l[rth_idx[st:en]] + M.c[rth_idx[st:en]]) / 3.0
        pv_s = float(np.sum(tp_arr * v_arr))
        vol_s = float(np.sum(v_arr))
        rng = h_s - l_s
        ibs = ((c_s - l_s) / rng) if rng > 0 else 0.5
        eff = (100.0 * abs(c_s - o_s) / rng) if rng > 0 else 0.0
        vwap_s = (pv_s / vol_s) if vol_s > 0 else c_s
        rth_daily[d_i] = {
            "o": o_s, "h": h_s, "l": l_s, "c": c_s,
            "v": vol_s, "pv": pv_s, "vwap": vwap_s,
            "rng": rng, "ibs": ibs, "eff": eff, "ret": c_s - o_s,
            "n_bars": float(en - st),
        }
        rth_vwap_cum[d_i] = (pv_s, vol_s)
        rth_ses_list.append(d_i)

    # Strictly contiguous prev / prev2 maps among full RTH sessions (excluding rolls)
    contig_prev: Dict[int, int] = {}
    contig_prev2: Dict[int, int] = {}
    rth_ses_arr = sorted(rth_ses_list)
    rth_dt_arr = [_yyyymmdd_to_date(s) for s in rth_ses_arr]
    for i in range(1, len(rth_ses_arr)):
        cur_s = rth_ses_arr[i]
        prv_s = rth_ses_arr[i - 1]
        if (rth_dt_arr[i] - rth_dt_arr[i - 1]).days <= 5 and (prv_s not in roll_ses):
            contig_prev[cur_s] = prv_s
            if i >= 2:
                prv2_s = rth_ses_arr[i - 2]
                if (rth_dt_arr[i - 1] - rth_dt_arr[i - 2]).days <= 5 and (prv2_s not in roll_ses):
                    contig_prev2[cur_s] = prv2_s

    # 4. Canonical CONTEXTO_RUPTURA using strictly yesterday's RTH window (09:30-16:00 NY, q in [62, 88))
    #    Matches edgelab/sdk/senales.py:contexto_ruptura EXACTLY (with gap-aware ATR20_seg option)
    ms_ny = ((M.ny_min + 360) % 1440)  # 18:00 NY -> 0; 09:30 NY -> 930; 16:00 NY -> 1320
    q15 = ms_ny // 15
    u = pd.DataFrame({"ses": M.ses, "q": q15, "h": M.h, "l": M.l, "c": M.c})
    g15 = u.groupby(["ses", "q"], sort=True).agg(h=("h", "max"), l=("l", "min"), c=("c", "last")).reset_index()
    g15["ema20"] = g15["c"].ewm(span=20, adjust=False).mean()
    # Strictly yesterday's RTH window: q in [62, 88) <=> 09:30-16:00 NY
    g15["touch"] = (g15["h"] >= g15["ema20"]) & (g15["l"] <= g15["ema20"]) & (g15["q"] >= 62) & (g15["q"] < 88)
    toq = g15.groupby("ses")["touch"].sum().reindex(all_ses).dropna()
    pt_ayer = toq.rolling(250, min_periods=60).rank(pct=True).shift(1)

    # Overnight move known strictly at 09:30 ET open (uses gap-aware atr20_seg where available)
    x = pd.DataFrame({"ses": M.ses, "ms": ms_ny, "o": M.o, "c": M.c})
    rth_op = x[x["ms"] >= 930].groupby("ses")["o"].first()
    first_bar = x.groupby("ses").agg(o=("o", "first"), ms=("ms", "first"))
    prev_rth_cl = x[x["ms"] < 1320].groupby("ses")["c"].last().shift(1)
    base_px = first_bar["o"].where(first_bar["ms"] < 720, prev_rth_cl.reindex(first_bar.index))
    atr_for_noche = pd.Series({int(s): atr20_seg_map.get(int(s), np.nan) for s in all_ses})
    noche_seg = ((rth_op - base_px) / atr_for_noche.reindex(rth_op.index))
    # Cross-gap fallback ONLY for comparison diagnostics (we track exact key presence)
    noche_orig = ((rth_op - base_px) / pd.Series({int(s): M.atr20_map.get(int(s), np.nan) for s in all_ses}).reindex(rth_op.index))

    # VIX daily strictly < 2026-10-01
    vdf = pd.read_parquet(VIX_PARQUET, columns=["vix_close"])
    vdf = vdf.loc[vdf.index < "2026-10-01", "vix_close"].dropna()
    dv = vdf.pct_change()
    dp = dv.rolling(250, min_periods=60).rank(pct=True)
    v_dates = pd.to_datetime(vdf.index).strftime("%Y%m%d").astype(np.int64).to_numpy()
    dp_vals = dp.to_numpy(np.float64)
    j = np.searchsorted(v_dates, all_ses) - 1
    vs = np.where(j >= 0, dp_vals[np.maximum(j, 0)], np.nan)

    ctx_r2 = {
        "a": {int(s): bool(v > 0.5) if np.isfinite(v) else False for s, v in pt_ayer.reindex(all_ses).items()},
        "b": {int(s): bool(v < 0.6) if np.isfinite(v) else False for s, v in zip(all_ses, vs)},
        "noche_seg": {int(s): float(v) if np.isfinite(v) else np.nan for s, v in noche_seg.reindex(all_ses).items()},
        "noche_orig": {int(s): float(v) if np.isfinite(v) else np.nan for s, v in noche_orig.reindex(all_ses).items()},
    }

    # Build fast ts -> m1 idx lookup for +1m latency stress
    ts_to_m1_idx = {int(t): int(i) for i, t in enumerate(M.ts_open_ns)}

    return R2Data(
        M=M,
        atr20_seg_map=atr20_seg_map,
        atr20_seg_min1_map=atr20_seg_min1_map,
        atr_gap_info=atr_gap_info,
        contig_prev=contig_prev,
        contig_prev2=contig_prev2,
        rth_daily=rth_daily,
        rth_vwap_cum=rth_vwap_cum,
        ctx_r2=ctx_r2,
        rth_idx=rth_idx,
        rth_ses_starts=rth_ses_starts,
        ts_to_m1_idx=ts_to_m1_idx,
    )


def ctx_score_r2(R: R2Data, ses: int, side: int, use_seg_atr: bool = True) -> int:
    """Canonical CONTEXTO_RUPTURA score (0..3) known strictly at 09:30 ET."""
    a = 1 if R.ctx_r2["a"].get(ses, False) else 0
    b = 1 if R.ctx_r2["b"].get(ses, False) else 0
    nmap = R.ctx_r2["noche_seg"] if use_seg_atr else R.ctx_r2["noche_orig"]
    nv = nmap.get(ses, np.nan)
    n = 1 if (np.isfinite(nv) and (side * nv > 0.1)) else 0
    return a + b + n


# =============================================================================
# 2. METRICS, ANTI-COPY TELEMETRY (WITH DAY JACCARD), & +1m LATENCY STRESS
# =============================================================================

def _convert_r1_df(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return _empty_trades()
    out = df.copy()
    if "weight" not in out.columns:
        out["weight"] = 1.0
    return out[TRADE_COLS]


def _filter_trades(df: pd.DataFrame, desc_set: set[int], roll_ses: set[int], d0: int, d1: int) -> Tuple[pd.DataFrame, int]:
    if df.empty:
        return df, 0
    m = df["ses"].isin(desc_set) & df["ses_out"].isin(desc_set) & (df["ses"] >= d0) & (df["ses"] <= d1)
    sub = df.loc[m].copy()
    n_roll = int((sub["ses"].isin(roll_ses) | sub["ses_out"].isin(roll_ses)).sum())
    sub = sub.loc[~sub["ses"].isin(roll_ses) & ~sub["ses_out"].isin(roll_ses)].copy()
    sub = sub.loc[sub["risk_pts"] > 0].sort_values("t_in_ns").reset_index(drop=True)
    return sub, n_roll


def _perf_weighted(df: pd.DataFrame, desc_months: List[int], fric_pts: float) -> Dict[str, Any]:
    n_m = len(desc_months)
    if df.empty or n_m == 0:
        return {
            "n_ops": 0, "ops_mes": 0.0, "sum_r": 0.0, "net_r_op": 0.0,
            "r_mes": 0.0, "t_mensual": 0.0, "pct_meses_pos": 0.0,
            "sharpe": 0.0, "max_dd_r": 0.0, "max_dd_mensual_r": 0.0,
            "sin_mejor_mes_r_mes": 0.0, "win_rate": 0.0, "eff_units": 0.0,
        }
    w = df["weight"].to_numpy(np.float64)
    r_unit = (df["pnl_pts"].to_numpy(np.float64) - fric_pts) / df["risk_pts"].to_numpy(np.float64)
    r = w * r_unit
    mes = df["ses"].to_numpy(np.int64) // 100
    m_ser = pd.Series(r, index=mes).groupby(level=0).sum().reindex(desc_months, fill_value=0.0)
    mean_m = float(m_ser.mean())
    std_m = float(m_ser.std(ddof=1)) if n_m > 1 else 0.0
    t_m = (mean_m / (std_m / math.sqrt(n_m))) if std_m > 0 else 0.0
    sh = (mean_m / std_m * math.sqrt(12.0)) if std_m > 0 else 0.0
    eq = m_ser.cumsum()
    dd_m = float((eq - eq.cummax().clip(lower=0.0)).min())
    tr_eq = np.cumsum(r)
    tr_peak = np.maximum.accumulate(np.maximum(tr_eq, 0.0))
    tr_dd = float(np.min(tr_eq - tr_peak))
    best_m = float(m_ser.max())
    sin_mejor = float((m_ser.sum() - best_m) / max(n_m - 1, 1))
    return {
        "n_ops": int(len(df)),
        "ops_mes": round(len(df) / n_m, 2),
        "eff_units": round(float(w.sum()), 1),
        "sum_r": round(float(r.sum()), 3),
        "net_r_op": round(float(r.sum() / max(w.sum(), 1e-9)), 4),
        "r_mes": round(mean_m, 4),
        "t_mensual": round(t_m, 2),
        "pct_meses_pos": round(100.0 * float((m_ser > 0).mean()), 1),
        "sharpe": round(sh, 2),
        "max_dd_r": round(tr_dd, 2),
        "max_dd_mensual_r": round(dd_m, 2),
        "sin_mejor_mes_r_mes": round(sin_mejor, 4),
        "win_rate": round(100.0 * float((r > 0).mean()), 1),
    }


def compute_sync_full(
    var_df: pd.DataFrame,
    orig_df: pd.DataFrame,
    desc_days: List[int],
    fric_pts: float = FRIC_MNQ_BASE,
) -> Dict[str, Any]:
    if var_df.empty or orig_df.empty:
        return {
            "pct_entry_60s": 0.0, "pct_exit_60s": 0.0,
            "pct_entry_60s_sameside": 0.0, "pct_exact_entry_px": 0.0,
            "jaccard_open_min": 0.0, "jaccard_day": 0.0,
            "daily_pnl_corr": 0.0, "avg_abs_dt_in_min": None, "avg_abs_dt_out_min": None,
            "n_days_var": 0, "n_days_orig": 0, "n_days_inter": 0,
        }
    vt_in = var_df["t_in_ns"].to_numpy(np.int64)
    vt_out = var_df["t_out_ns"].to_numpy(np.int64)
    vp_in = var_df["p_in"].to_numpy(np.float64)
    v_side = var_df["side"].to_numpy(np.int64)
    v_ses = var_df["ses"].to_numpy(np.int64)
    vw = var_df["weight"].to_numpy(np.float64)

    ot_in = np.sort(orig_df["t_in_ns"].to_numpy(np.int64))
    ot_out = np.sort(orig_df["t_out_ns"].to_numpy(np.int64))
    ow = orig_df["weight"].to_numpy(np.float64)

    def _nearest_within(vals: np.ndarray, ref_sorted: np.ndarray, tol_ns: int) -> np.ndarray:
        idx = np.searchsorted(ref_sorted, vals)
        d = np.full(len(vals), np.iinfo(np.int64).max, dtype=np.int64)
        ok_r = idx < len(ref_sorted)
        d[ok_r] = np.minimum(d[ok_r], np.abs(ref_sorted[idx[ok_r]] - vals[ok_r]))
        ok_l = idx > 0
        d[ok_l] = np.minimum(d[ok_l], np.abs(ref_sorted[idx[ok_l] - 1] - vals[ok_l]))
        return d <= tol_ns

    tol_60s = 60 * SEC_NS
    e60 = _nearest_within(vt_in, ot_in, tol_60s)
    x60 = _nearest_within(vt_out, ot_out, tol_60s)

    e60_ss = np.zeros(len(vt_in), dtype=bool)
    for sd in (-1, 1):
        vm = v_side == sd
        om = orig_df["side"].to_numpy(np.int64) == sd
        if np.any(vm) and np.any(om):
            e60_ss[vm] = _nearest_within(vt_in[vm], np.sort(orig_df["t_in_ns"].to_numpy(np.int64)[om]), tol_60s)

    orig_px_by_ses: Dict[int, List[float]] = {}
    orig_tin_by_ses: Dict[int, List[int]] = {}
    orig_tout_by_ses: Dict[int, List[int]] = {}
    for s, pi, ti, to in zip(
        orig_df["ses"].to_numpy(np.int64),
        orig_df["p_in"].to_numpy(np.float64),
        orig_df["t_in_ns"].to_numpy(np.int64),
        orig_df["t_out_ns"].to_numpy(np.int64),
    ):
        si = int(s)
        orig_px_by_ses.setdefault(si, []).append(float(pi))
        orig_tin_by_ses.setdefault(si, []).append(int(ti))
        orig_tout_by_ses.setdefault(si, []).append(int(to))

    exact_px = 0
    dt_in_list: List[float] = []
    dt_out_list: List[float] = []
    for s, pi, ti, to in zip(v_ses, vp_in, vt_in, vt_out):
        si = int(s)
        if si in orig_px_by_ses:
            if any(abs(pi - op) < 1e-2 for op in orig_px_by_ses[si]):
                exact_px += 1
            dt_in_list.append(min(abs(int(ti) - oti) for oti in orig_tin_by_ses[si]) / 60e9)
            dt_out_list.append(min(abs(int(to) - oto) for oto in orig_tout_by_ses[si]) / 60e9)

    jac_min = r1.interval_jaccard(r1._merged_minute_intervals(var_df), r1._merged_minute_intervals(orig_df))

    # Active-day Jaccard
    vd = set(int(x) for x in np.unique(v_ses))
    od = set(int(x) for x in np.unique(orig_df["ses"].to_numpy(np.int64)))
    inter_d = len(vd & od)
    union_d = len(vd | od)
    jac_day = float(inter_d / union_d) if union_d > 0 else 0.0

    # Daily weighted net R correlation
    vr = vw * (var_df["pnl_pts"].to_numpy(np.float64) - fric_pts) / var_df["risk_pts"].to_numpy(np.float64)
    orr = ow * (orig_df["pnl_pts"].to_numpy(np.float64) - fric_pts) / orig_df["risk_pts"].to_numpy(np.float64)
    s_var = pd.Series(vr, index=v_ses).groupby(level=0).sum().reindex(desc_days, fill_value=0.0)
    s_orig = pd.Series(orr, index=orig_df["ses"].to_numpy(np.int64)).groupby(level=0).sum().reindex(desc_days, fill_value=0.0)
    corr = float(s_var.corr(s_orig)) if (s_var.std() > 0 and s_orig.std() > 0) else 0.0

    n = len(var_df)
    return {
        "pct_entry_60s": round(100.0 * float(e60.mean()), 2),
        "pct_exit_60s": round(100.0 * float(x60.mean()), 2),
        "pct_entry_60s_sameside": round(100.0 * float(e60_ss.mean()), 2),
        "pct_exact_entry_px": round(100.0 * exact_px / max(n, 1), 2),
        "jaccard_open_min": round(jac_min, 4),
        "jaccard_day": round(jac_day, 4),
        "daily_pnl_corr": round(corr, 4),
        "avg_abs_dt_in_min": round(float(np.mean(dt_in_list)), 2) if dt_in_list else None,
        "avg_abs_dt_out_min": round(float(np.mean(dt_out_list)), 2) if dt_out_list else None,
        "n_days_var": len(vd),
        "n_days_orig": len(od),
        "n_days_inter": inter_d,
    }


def apply_latency_1m(df: pd.DataFrame, R: R2Data) -> pd.DataFrame:
    """Apply causal +1m execution latency stress on market entries and non-stop/target exits.
    (Reprices entry to open of t_in + 1 min bar, and TIME/EOD/VWAP exits to open of t_out + 1 min bar,
    keeping STOP/TARGET fills untouched as resting exchange orders.)
    """
    if df.empty:
        return df.copy()
    M = R.M
    ts_map = R.ts_to_m1_idx
    n_m = len(M.o)
    out = df.copy()
    ti_arr = out["t_in_ns"].to_numpy(np.int64).copy()
    to_arr = out["t_out_ns"].to_numpy(np.int64).copy()
    pi_arr = out["p_in"].to_numpy(np.float64).copy()
    po_arr = out["p_out"].to_numpy(np.float64).copy()
    sd_arr = out["side"].to_numpy(np.int64)
    ex_arr = out["exit_name"].astype(str).to_numpy()
    ses_arr = out["ses"].to_numpy(np.int64)

    for k in range(len(out)):
        idx_in = ts_map.get(int(ti_arr[k]), -1)
        if idx_in >= 0 and idx_in + 1 < n_m and int(M.ny_date[idx_in + 1]) == int(M.ny_date[idx_in]):
            if int(M.ts_open_ns[idx_in + 1]) < int(to_arr[k]):
                pi_arr[k] = float(M.o[idx_in + 1])
                ti_arr[k] = int(M.ts_open_ns[idx_in + 1])
        ex_name = ex_arr[k]
        if ex_name not in ("STOP", "TARGET", "SL_TRAIL", "INIT_SL"):
            idx_out = ts_map.get(int(to_arr[k]), -1)
            if idx_out >= 0 and idx_out + 1 < n_m and int(M.ny_date[idx_out + 1]) == int(M.ny_date[idx_out]):
                po_arr[k] = float(M.o[idx_out + 1])
                to_arr[k] = int(M.ts_open_ns[idx_out + 1])
    out["t_in_ns"] = ti_arr
    out["t_out_ns"] = to_arr
    out["p_in"] = pi_arr
    out["p_out"] = po_arr
    out["pnl_pts"] = (po_arr - pi_arr) * sd_arr
    return out


def eval_variant(
    name: str,
    df: pd.DataFrame,
    orig_df: pd.DataFrame,
    desc_set: set[int],
    roll_ses: set[int],
    window: Tuple[int, int],
    R: Optional[R2Data] = None,
    orig_mnq_sum_r: Optional[float] = None,
    orig_nq_sum_r: Optional[float] = None,
    extra: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    d0, d1 = window
    sub, n_roll = _filter_trades(df, desc_set, roll_ses, d0, d1)
    osub, _ = _filter_trades(orig_df, desc_set, roll_ses, d0, d1)
    months = r1.desc_months_in(desc_set, d0, d1)
    days = r1.desc_sessions_in(desc_set, d0, d1)

    mnq_1x = _perf_weighted(sub, months, FRIC_MNQ_BASE)
    mnq_adv = _perf_weighted(sub, months, FRIC_MNQ_ADV)
    nq_1x = _perf_weighted(sub, months, FRIC_NQ_BASE)
    nq_adv = _perf_weighted(sub, months, FRIC_NQ_ADV)
    bruto = _perf_weighted(sub, months, 0.0)

    if orig_mnq_sum_r is None:
        orig_mnq_sum_r = _perf_weighted(osub, months, FRIC_MNQ_BASE)["sum_r"]
    if orig_nq_sum_r is None:
        orig_nq_sum_r = _perf_weighted(osub, months, FRIC_NQ_BASE)["sum_r"]

    ret_mnq = (100.0 * mnq_1x["sum_r"] / orig_mnq_sum_r) if orig_mnq_sum_r and orig_mnq_sum_r > 0 else None
    ret_nq = (100.0 * nq_1x["sum_r"] / orig_nq_sum_r) if orig_nq_sum_r and orig_nq_sum_r > 0 else None

    if name == "ORIG" or name.endswith("_ORIG"):
        sync = {
            "pct_entry_60s": 100.0, "pct_exit_60s": 100.0,
            "pct_entry_60s_sameside": 100.0, "pct_exact_entry_px": 100.0,
            "jaccard_open_min": 1.0, "jaccard_day": 1.0, "daily_pnl_corr": 1.0,
            "avg_abs_dt_in_min": 0.0, "avg_abs_dt_out_min": 0.0,
            "n_days_var": int(sub["ses"].nunique()) if not sub.empty else 0,
            "n_days_orig": int(osub["ses"].nunique()) if not osub.empty else 0,
            "n_days_inter": int(sub["ses"].nunique()) if not sub.empty else 0,
        }
    else:
        sync = compute_sync_full(sub, osub, days, FRIC_MNQ_BASE)

    lat1m = None
    if R is not None:
        sub_l = apply_latency_1m(sub, R)
        lat1m = _perf_weighted(sub_l, months, FRIC_MNQ_BASE)

    return {
        "name": name,
        "window": [d0, d1],
        "desc_months": len(months),
        "n_roll_excl": n_roll,
        "bruto": bruto,
        "mnq_1x": mnq_1x,
        "mnq_adv": mnq_adv,
        "nq_1x": nq_1x,
        "nq_adv": nq_adv,
        "lat_1m_mnq_1x": lat1m,
        "retention_mnq_pct": round(ret_mnq, 1) if ret_mnq is not None else None,
        "retention_nq_pct": round(ret_nq, 1) if ret_nq is not None else None,
        "sync": sync,
        "params": extra or {},
    }


def meets_r2_targets(r: Dict[str, Any], min_ret: float = 100.0, max_e: float = 10.0, max_x: float = 10.0, max_px: float = 2.0, max_corr: float = 0.55, max_jday: float = 0.60, max_jmin: float = 0.60) -> Tuple[bool, int]:
    sy = r["sync"]
    ret = r["retention_mnq_pct"] or -999.0
    checks = [
        ret >= min_ret,
        sy["pct_entry_60s"] < max_e,
        sy["pct_exit_60s"] < max_x,
        sy["pct_exact_entry_px"] < max_px,
        abs(sy["daily_pnl_corr"]) < max_corr,
        sy["jaccard_day"] < max_jday,
        sy["jaccard_open_min"] < max_jmin,
    ]
    return all(checks), sum(int(c) for c in checks)


def pick_r2_winner(results: List[Dict[str, Any]], orig_key: str, min_ret: float = 100.0, max_corr: float = 0.55, max_jday: float = 0.60, min_ops: int = 60) -> Dict[str, Any]:
    cands = [r for r in results if r["name"] != orig_key and r["mnq_1x"]["n_ops"] >= min_ops and r["mnq_1x"]["sum_r"] > 0]
    if not cands:
        cands = [r for r in results if r["name"] != orig_key and r["mnq_1x"]["n_ops"] > 0]
    scored = []
    for r in cands:
        all_ok, n_ok = meets_r2_targets(r, min_ret=min_ret, max_corr=max_corr, max_jday=max_jday)
        # Also score strict pass ignoring jaccard_open_min only as secondary tier
        sy = r["sync"]
        ret = r["retention_mnq_pct"] or 0.0
        anti_pen = (
            max(0.0, sy["pct_entry_60s"] - 10.0) * 3.0
            + max(0.0, sy["pct_exit_60s"] - 10.0) * 3.0
            + max(0.0, sy["pct_exact_entry_px"] - 2.0) * 5.0
            + max(0.0, abs(sy["daily_pnl_corr"]) - max_corr) * 150.0
            + max(0.0, sy["jaccard_day"] - max_jday) * 100.0
            + max(0.0, sy["jaccard_open_min"] - 0.60) * 80.0
        )
        ret_bonus = min(ret, 250.0) + 15.0 * r["mnq_1x"]["sharpe"]
        scored.append((int(all_ok), n_ok, ret_bonus - anti_pen, r))
    scored.sort(key=lambda t: (t[0], t[1], t[2]), reverse=True)
    best = scored[0]
    tier = "PASS_ALL_R2" if best[0] == 1 else f"NEAR_R2_{best[1]}_OF_7"
    return {"tier": tier, "n_checks": best[1], "pick": best[3]}


# =============================================================================
# 3. MODULE Z_V2: ALTERNATIVE TREND QUALIFIERS + DYNAMIC EQUILIBRIUM TARGETS
# =============================================================================

def _kama_step(prev_kama: float, closes: List[float], er_len: int, fast: float = 2.0, slow: float = 30.0) -> float:
    if len(closes) < er_len + 1:
        return closes[-1]
    change = abs(closes[-1] - closes[-1 - er_len])
    vol = sum(abs(closes[k] - closes[k - 1]) for k in range(len(closes) - er_len, len(closes)))
    er = (change / vol) if vol > 0 else 0.0
    fast_sc = 2.0 / (fast + 1.0)
    slow_sc = 2.0 / (slow + 1.0)
    sc = (er * (fast_sc - slow_sc) + slow_sc) ** 2
    return prev_kama + sc * (closes[-1] - prev_kama)


def _wma_val(closes: List[float], period: int) -> float:
    sub = closes[-period:]
    w_sum = period * (period + 1) / 2.0
    return sum((i + 1) * v for i, v in enumerate(sub)) / w_sum


def run_z_v2(
    R: R2Data,
    *,
    qualifier: str = "IBS_RNG",       # IBS_RNG | RET | STR2D | EFF_RNG | IBS_OR_RET | COMBO_ALL | ZORIG_EFF
    ibs_hi: float = 0.78,
    ibs_rng_atr: float = 0.85,
    ret_atr: float = 0.65,
    str2d_atr: float = 1.10,
    eff_min: float = 35.0,
    eff_rng_atr: float = 1.00,
    target_mode: str = "VWAP2D",      # VWAP2D | VWAP3D | PREV_VWAP | PREV_MID | EMA | WMA | KAMA
    bucket_minutes: int = 13,
    ma_period: int = 21,
    entry_mode: str = "TIME_0935",    # TIME_0933 | TIME_0935 | TIME_0937 | TIME_0938 | REV5 | REV7
    entry_min_et: int = 575,          # 09:35 ET
    eod_min_et: int = 947,            # 15:47 ET
    stop_atr_mult: float = 0.30,
    use_seg_atr: bool = True,
    require_open_stretched: bool = True,
    weight: float = 1.0,
    min_gap_atr: float = 0.0,         # optional min distance from entry to target (in ATR20)
    target_blend_vwap2d: float = 0.0, # 0..1 blend with VWAP2D
    max_open_stretch_atr: float = 99.0,
    use_ctx_k2: bool = False,
) -> pd.DataFrame:
    """Causal Z_V2 engine: fades stretched prior trend days back toward an alternative dynamic
    equilibrium target (Anchored 2d/3d VWAP, Prev RTH VWAP, Prev Mid, EMA/WMA/KAMA on coprime buckets).
    """
    M = R.M
    atr_map = R.atr20_seg_map if use_seg_atr else M.atr20_map
    rth_d = R.rth_daily
    c_prev = R.contig_prev
    c_prev2 = R.contig_prev2
    vwap_cum = R.rth_vwap_cum
    ses_starts = R.rth_ses_starts

    # Precompute continuous MA series on coprime buckets across contiguous RTH sessions (causal)
    ma_needed = target_mode in ("EMA", "WMA", "KAMA")
    alpha = 2.0 / (float(ma_period) + 1.0)
    ma_state_val = 0.0
    ma_closes: deque[float] = deque(maxlen=max(ma_period + 5, 40))
    ma_ready = False
    last_ses_for_ma: Optional[int] = None

    trades = []
    all_rth_days = sorted(ses_starts.keys())

    # Precompute daily bar arrays for speed
    o_a, h_a, l_a, c_a, v_a = M.o, M.h, M.l, M.c, M.v
    nym_a, ts_o_a, ts_c_a = M.ny_min, M.ts_open_ns, M.ts_close_ns

    for d_i in all_rth_days:
        i0, i1 = ses_starts[d_i]
        # Advance MA reset if gap > 5d (strictly respects gap rule!)
        prv_s = c_prev.get(d_i)
        if ma_needed and (last_ses_for_ma is None or prv_s != last_ses_for_ma):
            ma_state_val = 0.0
            ma_closes.clear()
            ma_ready = False

        # Snapshot yesterday's MA equilibrium BEFORE today's bars run (strictly causal!)
        eq_ma_prev = ma_state_val if ma_ready else math.nan

        # Evaluate qualifier strictly from yesterday's contiguous RTH session (and prev2 for STR2D/VWAP3D)
        qual_dir = 0  # -1 = short fade (after up trend day), +1 = long fade (after down trend day)
        atr20 = atr_map.get(d_i, 0.0)
        pd_info = rth_d.get(prv_s) if prv_s is not None else None
        p2_s = c_prev2.get(d_i)
        p2_info = rth_d.get(p2_s) if p2_s is not None else None

        if pd_info is not None and atr20 > 0:
            rng_p = pd_info["rng"]
            ret_p = pd_info["ret"]
            ibs_p = pd_info["ibs"]
            eff_p = pd_info["eff"]

            ok_ibs_up = (ibs_p > ibs_hi) and (rng_p >= ibs_rng_atr * atr20)
            ok_ibs_dn = (ibs_p < (1.0 - ibs_hi)) and (rng_p >= ibs_rng_atr * atr20)

            ok_ret_up = ret_p >= ret_atr * atr20
            ok_ret_dn = ret_p <= -ret_atr * atr20

            ok_str2_up = ok_str2_dn = False
            if p2_info is not None:
                s2 = pd_info["c"] - p2_info["o"]
                ok_str2_up = s2 >= str2d_atr * atr20
                ok_str2_dn = s2 <= -str2d_atr * atr20

            ok_eff_up = (eff_p >= eff_min) and (rng_p >= eff_rng_atr * atr20) and (ret_p > 0)
            ok_eff_dn = (eff_p >= eff_min) and (rng_p >= eff_rng_atr * atr20) and (ret_p < 0)

            if qualifier == "IBS_RNG":
                qual_dir = -1 if ok_ibs_up else (1 if ok_ibs_dn else 0)
            elif qualifier == "RET":
                qual_dir = -1 if ok_ret_up else (1 if ok_ret_dn else 0)
            elif qualifier == "STR2D":
                qual_dir = -1 if ok_str2_up else (1 if ok_str2_dn else 0)
            elif qualifier == "EFF_RNG":
                qual_dir = -1 if ok_eff_up else (1 if ok_eff_dn else 0)
            elif qualifier == "IBS_OR_RET":
                qual_dir = -1 if (ok_ibs_up or ok_ret_up) else (1 if (ok_ibs_dn or ok_ret_dn) else 0)
            elif qualifier == "IBS_AND_RET":
                qual_dir = -1 if (ok_ibs_up and ok_ret_up) else (1 if (ok_ibs_dn and ok_ret_dn) else 0)
            elif qualifier == "IBS_OR_STR2":
                qual_dir = -1 if (ok_ibs_up or ok_str2_up) else (1 if (ok_ibs_dn or ok_str2_dn) else 0)
            elif qualifier == "RET_OR_STR2":
                qual_dir = -1 if (ok_ret_up or ok_str2_up) else (1 if (ok_ret_dn or ok_str2_dn) else 0)
            elif qualifier == "COMBO_ALL":
                up_votes = int(ok_ibs_up) + int(ok_ret_up) + int(ok_str2_up) + int(ok_eff_up)
                dn_votes = int(ok_ibs_dn) + int(ok_ret_dn) + int(ok_str2_dn) + int(ok_eff_dn)
                if up_votes >= 2 and up_votes > dn_votes:
                    qual_dir = -1
                elif dn_votes >= 2 and dn_votes > up_votes:
                    qual_dir = 1
            elif qualifier == "IBS_STRICT_NO_EFF":
                # Pure IBS extreme days explicitly NOT pure Z_ORIG eff>=45 days
                qual_dir = -1 if (ok_ibs_up and eff_p < 55.0) else (1 if (ok_ibs_dn and eff_p < 55.0) else 0)
            elif qualifier == "STR2D_ONLY_NONZ":
                qual_dir = -1 if (ok_str2_up and eff_p < 45.0) else (1 if (ok_str2_dn and eff_p < 45.0) else 0)

        if qual_dir != 0 and use_ctx_k2:
            if ctx_score_r2(R, d_i, qual_dir, use_seg_atr=use_seg_atr) < 2:
                qual_dir = 0

        # Anchored VWAP accumulators (seeded from contiguous prior RTH session(s))
        pv_anchor = 0.0
        vol_anchor = 0.0
        if target_mode == "VWAP2D" or target_blend_vwap2d > 0.0:
            if prv_s is not None and prv_s in vwap_cum:
                pv_anchor, vol_anchor = vwap_cum[prv_s]
        elif target_mode == "VWAP3D":
            if prv_s is not None and prv_s in vwap_cum:
                pv1, v1 = vwap_cum[prv_s]
                pv_anchor += pv1; vol_anchor += v1
            if p2_s is not None and p2_s in vwap_cum:
                pv2, v2 = vwap_cum[p2_s]
                pv_anchor += pv2; vol_anchor += v2

        prev_vwap_static = pd_info["vwap"] if pd_info is not None else math.nan
        prev_mid_static = 0.5 * (pd_info["h"] + pd_info["l"]) if pd_info is not None else math.nan

        # Today's trading state
        pos_side = 0
        pos_entry_ts = 0
        pos_entry_px = 0.0
        pos_stop = math.nan
        pos_tgt = math.nan
        pos_risk = 0.0
        entered_today = False
        pending_entry: Optional[Tuple[int, float, float]] = None
        pending_exit: Optional[str] = None

        # Reversal bar tracking
        rev_len = 5 if entry_mode == "REV5" else (7 if entry_mode == "REV7" else 0)
        rev_open = math.nan
        rev_bars = 0
        rev_window_max = 595 if rev_len > 0 else 0  # up to 09:55 ET

        # Coprime bucket tracking for MA update
        cur_bkt = -1
        bkt_cl = 0.0
        bkt_cnt = 0

        cum_pv = pv_anchor
        cum_vol = vol_anchor

        def _current_target(close_px: float) -> float:
            vwap_now = (cum_pv / cum_vol) if cum_vol > 0 else math.nan
            if target_mode in ("VWAP2D", "VWAP3D"):
                return vwap_now
            if target_mode == "PREV_VWAP":
                return prev_vwap_static
            if target_mode == "PREV_MID":
                return prev_mid_static
            # MA modes
            base = ma_state_val if ma_ready else math.nan
            if target_blend_vwap2d > 0.0 and np.isfinite(base) and np.isfinite(vwap_now):
                return (1.0 - target_blend_vwap2d) * base + target_blend_vwap2d * vwap_now
            return base

        # Check initial target eligibility at session open (for stretched check)
        if qual_dir != 0 and i0 < i1:
            eq_open = prev_vwap_static if target_mode == "PREV_VWAP" else (
                prev_mid_static if target_mode == "PREV_MID" else (
                    (pv_anchor / vol_anchor) if (target_mode in ("VWAP2D", "VWAP3D") and vol_anchor > 0) else eq_ma_prev
                )
            )
            if not np.isfinite(eq_open):
                qual_dir = 0
            elif require_open_stretched:
                op0 = float(o_a[i0])
                dist = (op0 - eq_open) if qual_dir < 0 else (eq_open - op0)
                if dist <= min_gap_atr * atr20 or dist > max_open_stretch_atr * atr20:
                    qual_dir = 0

        for idx in range(i0, i1):
            op = float(o_a[idx]); hi = float(h_a[idx]); lo = float(l_a[idx]); cl = float(c_a[idx])
            vol = max(0.0, float(v_a[idx]))
            m_et = int(nym_a[idx])
            t_o = int(ts_o_a[idx]); t_c = int(ts_c_a[idx])

            # 1) Execute pending market exit / entry at OPEN of bar idx (= close of bar idx-1)
            if pending_exit is not None and pos_side != 0:
                pnl = (op - pos_entry_px) * pos_side
                trades.append((d_i, d_i, pos_entry_ts, t_o, pos_side, pos_entry_px, op, pos_risk, pnl, weight, pending_exit))
                pos_side = 0
                pending_exit = None
            elif pending_entry is not None and pos_side == 0:
                sd, tgt, rsk = pending_entry
                pending_entry = None
                pos_side = sd
                pos_entry_ts = t_o
                pos_entry_px = op
                pos_risk = rsk
                pos_stop = round_zeta_target(-sd, op - sd * rsk, TICK)
                pos_tgt = round_zeta_target(sd, tgt, TICK)
                entered_today = True

            # 2) Intrabar stop / target check (NT8 heuristic, conservative)
            if pos_side != 0:
                has_sl = np.isfinite(pos_stop)
                has_tp = np.isfinite(pos_tgt)
                if pos_side > 0:
                    if has_sl and lo <= pos_stop and not (has_tp and hi > pos_tgt and hi - op < op - lo):
                        px = min(op, pos_stop)
                        trades.append((d_i, d_i, pos_entry_ts, t_c, pos_side, pos_entry_px, px, pos_risk, (px - pos_entry_px), weight, "STOP"))
                        pos_side = 0
                    elif has_tp and hi > pos_tgt:
                        trades.append((d_i, d_i, pos_entry_ts, t_c, pos_side, pos_entry_px, pos_tgt, pos_risk, (pos_tgt - pos_entry_px), weight, "TARGET"))
                        pos_side = 0
                else:
                    if has_sl and hi >= pos_stop and not (has_tp and lo < pos_tgt and op - lo < hi - op):
                        px = max(op, pos_stop)
                        trades.append((d_i, d_i, pos_entry_ts, t_c, pos_side, pos_entry_px, px, pos_risk, (pos_entry_px - px), weight, "STOP"))
                        pos_side = 0
                    elif has_tp and lo < pos_tgt:
                        trades.append((d_i, d_i, pos_entry_ts, t_c, pos_side, pos_entry_px, pos_tgt, pos_risk, (pos_entry_px - pos_tgt), weight, "TARGET"))
                        pos_side = 0

            # 3) Update anchored VWAP
            if vol > 0:
                cum_pv += ((hi + lo + cl) / 3.0) * vol
                cum_vol += vol

            # 4) Update coprime bucket MA on close
            bkt_closed = False
            if ma_needed:
                moff = m_et - 570
                bi = moff // bucket_minutes
                bm = moff % bucket_minutes
                if bi != cur_bkt:
                    cur_bkt = bi
                    bkt_cnt = 1
                    bkt_cl = cl
                else:
                    bkt_cnt += 1
                    bkt_cl = cl
                if bm == bucket_minutes - 1 and bkt_cnt == bucket_minutes:
                    ma_closes.append(bkt_cl)
                    if target_mode == "EMA":
                        if not ma_ready:
                            if len(ma_closes) >= ma_period:
                                ma_state_val = sum(list(ma_closes)[-ma_period:]) / float(ma_period)
                                ma_ready = True
                        else:
                            ma_state_val = ma_state_val + alpha * (bkt_cl - ma_state_val)
                    elif target_mode == "WMA":
                        if len(ma_closes) >= ma_period:
                            ma_state_val = _wma_val(list(ma_closes), ma_period)
                            ma_ready = True
                    elif target_mode == "KAMA":
                        if not ma_ready:
                            if len(ma_closes) >= ma_period + 1:
                                ma_state_val = bkt_cl
                                ma_ready = True
                        else:
                            ma_state_val = _kama_step(ma_state_val, list(ma_closes), ma_period)
                    bkt_closed = True

            # Update dynamic target (on bucket close for MA modes, or every 7m for VWAP2D/3D)
            if pos_side != 0:
                upd = bkt_closed if ma_needed else (target_mode in ("VWAP2D", "VWAP3D") and ((m_et - 570) % 7 == 6))
                if upd:
                    nt = _current_target(cl)
                    if np.isfinite(nt):
                        pos_tgt = round_zeta_target(pos_side, nt, TICK)

            # 5) EOD exit
            if pos_side != 0 and m_et >= eod_min_et - 1 and pending_exit is None:
                pending_exit = "EOD"

            # 6) Entry trigger (strictly causal: signal on close of bar m_et, fills open of m_et + 1)
            if qual_dir != 0 and (not entered_today) and pos_side == 0 and pending_entry is None:
                trig = False
                if rev_len == 0:
                    if m_et == entry_min_et - 1:
                        trig = True
                else:
                    if m_et <= rev_window_max:
                        ro = (m_et - 570) % rev_len
                        if ro == 0:
                            rev_open = op
                            rev_bars = 1
                        elif np.isfinite(rev_open):
                            rev_bars += 1
                            if ro == rev_len - 1 and rev_bars == rev_len:
                                # First reversal bar closing in fade direction
                                if (qual_dir < 0 and cl < rev_open) or (qual_dir > 0 and cl > rev_open):
                                    trig = True
                if trig:
                    tgt_now = _current_target(cl)
                    if np.isfinite(tgt_now):
                        still_ok = (cl > tgt_now + min_gap_atr * atr20) if qual_dir < 0 else (cl < tgt_now - min_gap_atr * atr20)
                        if still_ok and atr20 > 0:
                            rsk = stop_atr_mult * atr20
                            pending_entry = (qual_dir, tgt_now, rsk)
                            # One chance per day for TIME entries; REV gets up to rev_window_max
                            if rev_len == 0:
                                qual_dir = 0

        # Close any leftover position at last RTH bar close (safety)
        if pos_side != 0:
            idx_last = i1 - 1
            cl_last = float(c_a[idx_last])
            pnl = (cl_last - pos_entry_px) * pos_side
            trades.append((d_i, d_i, pos_entry_ts, int(ts_c_a[idx_last]), pos_side, pos_entry_px, cl_last, pos_risk, pnl, weight, "EOD"))

        # Track last session seen for MA contiguity
        if ma_needed and d_i in rth_d:
            last_ses_for_ma = d_i

    if not trades:
        return _empty_trades()
    return pd.DataFrame(trades, columns=TRADE_COLS)


def combine_legs(legs: List[Tuple[pd.DataFrame, float]]) -> pd.DataFrame:
    """Combine multiple strategy legs with explicit R weights (e.g. 0.5R + 0.5R ensemble)."""
    parts = []
    for df, w in legs:
        if df.empty:
            continue
        c = df.copy()
        c["weight"] = float(w)
        parts.append(c)
    if not parts:
        return _empty_trades()
    return pd.concat(parts, ignore_index=True).sort_values("t_in_ns").reset_index(drop=True)


# =============================================================================
# 4. MODULE V_V2: COPRIME BARS, CANONICAL CONTEXT (k==3 -> 1.5x), BIDIRECTIONAL, ALT BANDS
# =============================================================================

def run_v_v2(
    R: R2Data,
    *,
    tf_min: int = 7,
    phase_min: int = 2,
    band_mode: str = "ATR",           # ATR | QUANTILE | STD | HYBRID_ATR_Q
    noise_mult: float = 0.30,
    band_q: float = 0.60,             # quantile of prior daily range / open (when band_mode == QUANTILE)
    band_q_mult: float = 0.50,
    daily_len: int = 126,
    allow_short: bool = True,
    use_ctx: bool = True,
    size_k3: float = 1.5,             # 1.5x sizing when CONTEXTO_RUPTURA == 3/3
    flatten_min_et: int = 946,        # 15:46 ET
    earliest_min_et: int = 588,       # 09:48 ET
    latest_min_et: int = 900,         # 15:00 ET
    max_trades_day: int = 2,
    vwap_exit_bars: int = 2,          # 0 disables VWAP exit (pure TIME + SL)
    block_hour_ct: Optional[int] = 9, # 10 ET chop hour
    stop_atr_mult: float = 0.30,      # catastrophe stop = stop_atr_mult * atr20_seg
    sl_pts: float = 0.0,              # >0 uses fixed bracket
    tp_pts: float = 0.0,
    use_seg_atr_stop: bool = True,
    only_ctx_k3: bool = False,
    long_nm_mult: float = 1.0,        # optional asymmetry: short uses short_nm_mult * noise_mult
    short_nm_mult: float = 1.0,
    use_vwap_filter: bool = True,
) -> pd.DataFrame:
    """Causal V_V2 VaultBreak/NoiseBand engine with coprime phase-shifted bars,
    canonical CONTEXTO_RUPTURA (RTH yesterday), optional 3/3=1.5x sizing,
    bidirectional (LONG+SHORT with context), and alternative volatility bands.
    """
    M = R.M
    rth_start = 570
    rth_end = 960
    idx = np.flatnonzero((M.ny_min >= rth_start) & (M.ny_min < rth_end))
    if len(idx) == 0:
        return _empty_trades()

    ny_d = M.ny_date[idx]
    bkt = (M.ny_min[idx] - rth_start - phase_min) // tf_min
    bkey = ny_d * 10000 + (bkt + 100)
    chg = np.flatnonzero(bkey[1:] != bkey[:-1]) + 1
    starts = np.concatenate(([0], chg))
    ends = np.concatenate((chg, [len(bkey)]))

    b_o = M.o[idx[starts]]
    b_h = np.maximum.reduceat(M.h[idx], starts)
    b_l = np.minimum.reduceat(M.l[idx], starts)
    b_c = M.c[idx[ends - 1]]
    b_v = np.add.reduceat(M.v[idx], starts)
    b_date = ny_d[starts]
    b_close_min_et = M.ny_min[idx[ends - 1]] + 1
    b_close_min_ct = M.ct_min[idx[ends - 1]] + 1
    b_open_ts = M.ts_open_ns[idx[starts]]
    b_m1_start = idx[starts]
    b_m1_end = idx[ends - 1]
    is_new_sess = np.concatenate(([True], b_date[1:] != b_date[:-1]))

    completed_ranges: deque[float] = deque()
    completed_pct_ranges: deque[float] = deque()
    rolling_sum = 0.0
    band_pts = 0.0
    sess_open = sess_hi = sess_lo = 0.0
    noise_up = noise_dn = 0.0
    cum_vol = cum_pv = sess_vwap = 0.0
    trades_today = 0
    bars_against_vwap = 0
    has_sess = False

    pos_side = 0
    pos_entry_ts = 0
    pos_entry_ses = 0
    pos_entry_px = 0.0
    pos_stop = math.nan
    pos_tgt = math.nan
    pos_risk = 0.0
    pos_w = 1.0
    pending_entry: Optional[Tuple[int, float]] = None  # (side, weight)
    pending_exit: Optional[str] = None
    trades = []

    m1_o, m1_h, m1_l, m1_tc = M.o, M.h, M.l, M.ts_close_ns
    atr_map = R.atr20_seg_map if use_seg_atr_stop else M.atr20_map
    use_fixed = sl_pts > 0.0

    def close_trade(ts_ns: int, ses_out: int, px: float, reason: str):
        nonlocal pos_side
        pnl = (px - pos_entry_px) * pos_side
        trades.append((pos_entry_ses, ses_out, pos_entry_ts, ts_ns, pos_side, pos_entry_px, px, pos_risk, pnl, pos_w, reason))
        pos_side = 0

    def check_m1_sl_tp(ms_i: int, me_i: int, ses_now: int):
        nonlocal pos_side
        has_sl = not math.isnan(pos_stop)
        has_tp = not math.isnan(pos_tgt)
        for m in range(ms_i, me_i + 1):
            if pos_side == 0:
                return
            om = float(m1_o[m]); hm = float(m1_h[m]); lm = float(m1_l[m]); tcm = int(m1_tc[m])
            if pos_side > 0:
                if has_sl and lm <= pos_stop and not (has_tp and hm > pos_tgt and hm - om < om - lm):
                    close_trade(tcm, ses_now, min(om, pos_stop), "STOP")
                    return
                if has_tp and hm > pos_tgt:
                    close_trade(tcm, ses_now, pos_tgt, "TARGET")
                    return
            else:
                if has_sl and hm >= pos_stop and not (has_tp and lm < pos_tgt and om - lm < hm - om):
                    close_trade(tcm, ses_now, max(om, pos_stop), "STOP")
                    return
                if has_tp and lm < pos_tgt:
                    close_trade(tcm, ses_now, pos_tgt, "TARGET")
                    return

    n = len(b_c)
    for i in range(n):
        oi = float(b_o[i]); hi = float(b_h[i]); li = float(b_l[i]); ci = float(b_c[i])
        di = int(b_date[i])
        ms_i = int(b_m1_start[i]); me_i = int(b_m1_end[i])

        # 1) Pending orders / intrabar SL-TP
        if pending_exit is not None and pos_side != 0:
            close_trade(int(b_open_ts[i]), di, oi, pending_exit)
            pending_exit = None
        elif pending_entry is not None and pos_side == 0:
            sd, wt = pending_entry
            pending_entry = None
            pos_side = sd
            pos_w = wt
            pos_entry_ts = int(b_open_ts[i])
            pos_entry_ses = di
            pos_entry_px = oi
            if use_fixed:
                pos_risk = sl_pts
                pos_stop = _round_tick(oi - sd * sl_pts)
                pos_tgt = _round_tick(oi + sd * tp_pts) if tp_pts > 0 else math.nan
            else:
                a20 = atr_map.get(di, 0.0)
                if a20 <= 0.0:
                    pos_side = 0
                else:
                    pos_risk = stop_atr_mult * a20
                    pos_stop = _round_tick(oi - sd * pos_risk)
                    pos_tgt = math.nan
            if pos_side != 0:
                bars_against_vwap = 0
                check_m1_sl_tp(ms_i, me_i, di)
        elif pos_side != 0:
            check_m1_sl_tp(ms_i, me_i, di)

        # 2) Session rollover
        if is_new_sess[i]:
            if pos_side != 0:
                close_trade(int(b_open_ts[i]), di, oi, "TIME")
                pending_exit = None
            if has_sess and sess_open > 0:
                pr = sess_hi - sess_lo
                if pr > 0.0:
                    completed_ranges.append(pr)
                    completed_pct_ranges.append(pr / sess_open)
                    rolling_sum += pr
                    if len(completed_ranges) > daily_len:
                        rolling_sum -= completed_ranges.popleft()
                        completed_pct_ranges.popleft()
            if len(completed_ranges) >= daily_len:
                if band_mode == "ATR":
                    band_pts = noise_mult * (rolling_sum / len(completed_ranges))
                elif band_mode == "QUANTILE":
                    q_val = float(np.quantile(np.fromiter(completed_pct_ranges, dtype=np.float64), band_q))
                    band_pts = band_q_mult * q_val * oi
                elif band_mode == "STD":
                    arr = np.fromiter(completed_pct_ranges, dtype=np.float64)
                    band_pts = noise_mult * (float(np.mean(arr)) + 0.5 * float(np.std(arr))) * oi
                elif band_mode == "ATR_SEG":
                    a20_b = atr_map.get(di, 0.0)
                    band_pts = noise_mult * a20_b if a20_b > 0 else 0.0
                else:
                    q_val = float(np.quantile(np.fromiter(completed_pct_ranges, dtype=np.float64), band_q))
                    band_pts = 0.5 * (noise_mult * (rolling_sum / len(completed_ranges)) + band_q_mult * q_val * oi)
            elif band_mode == "ATR_SEG":
                a20_b = atr_map.get(di, 0.0)
                band_pts = noise_mult * a20_b if a20_b > 0 else 0.0
            else:
                band_pts = 0.0

            sess_open = oi; sess_hi = hi; sess_lo = li
            noise_up = sess_open + band_pts * long_nm_mult if band_pts > 0 else math.inf
            noise_dn = sess_open - band_pts * short_nm_mult if band_pts > 0 else -math.inf
            cum_vol = cum_pv = 0.0; sess_vwap = ci
            trades_today = 0; bars_against_vwap = 0; has_sess = True
        elif not has_sess:
            continue

        # 3) Update session H/L & RTH VWAP
        if hi > sess_hi: sess_hi = hi
        if li < sess_lo: sess_lo = li
        vi = max(0.0, float(b_v[i]))
        if vi > 0.0:
            cum_pv += ((hi + li + ci) / 3.0) * vi
            cum_vol += vi
        sess_vwap = ci if cum_vol <= 0.0 else (cum_pv / cum_vol)

        t_et = int(b_close_min_et[i])
        t_ct_hr = int(b_close_min_ct[i]) // 60

        # 4) Exits
        if pos_side != 0:
            if (pos_side > 0 and ci < sess_vwap) or (pos_side < 0 and ci > sess_vwap):
                bars_against_vwap += 1
            else:
                bars_against_vwap = 0
            if t_et >= flatten_min_et:
                pending_exit = "TIME"
            elif vwap_exit_bars > 0 and bars_against_vwap >= vwap_exit_bars:
                pending_exit = "VWAP"
            continue

        # 5) Entries (LONG + optional SHORT, both strictly gated by canonical CONTEXTO_RUPTURA)
        if band_pts <= 0.0 or trades_today >= max_trades_day:
            continue
        if (not use_fixed) and (di not in atr_map):
            continue
        if block_hour_ct is not None and t_ct_hr == block_hour_ct:
            continue
        if t_et < earliest_min_et or t_et > latest_min_et:
            continue

        sig_side = 0
        if ci > noise_up and ((not use_vwap_filter) or ci > sess_vwap):
            sig_side = 1
        elif allow_short and ci < noise_dn and ((not use_vwap_filter) or ci < sess_vwap):
            sig_side = -1
        if sig_side == 0:
            continue

        wt = 1.0
        if use_ctx:
            sc = ctx_score_r2(R, di, sig_side, use_seg_atr=True)
            if only_ctx_k3:
                if sc < 3:
                    continue
            elif sc < 2:
                continue
            if sc == 3:
                wt = size_k3

        pending_entry = (sig_side, wt)
        trades_today += 1

    if not trades:
        return _empty_trades()
    return pd.DataFrame(trades, columns=TRADE_COLS)


# =============================================================================
# 5. MODULE S_V2 (SOMEOD): COPRIME OPENING BAR + IMPULSE + CONTEXTO_RUPTURA + VWAP/TIME EXIT
# =============================================================================

def run_s_v2(
    R: R2Data,
    *,
    bar_start_et: int = 572,          # 09:32 ET (570=09:30, 572=09:32, 573=09:33)
    bar_len_min: int = 7,             # coprime 7m / 11m / 13m
    min_impulse_atr: float = 0.08,    # |bar_ret| >= min_impulse_atr * atr20_seg
    ctx_mode: str = "K2",             # NONE | K2 | K3 | K2_ALIGN_NOCHE | AB_ONLY
    size_k3: float = 1.0,             # 1.0 or 1.5x sizing when ctx == 3/3
    eod_min_et: int = 947,            # 15:47 ET
    vwap_exit_bars: int = 0,          # 0 = pure EOD; 2 = 2-bar RTH VWAP exit
    vwap_tf_min: int = 7,             # TF for VWAP exit confirmation
    sl_atr_mult: float = 0.45,        # risk unit & catastrophe stop (0.45*ATR20_seg ~= 8*ATR14(5m))
    use_seg_atr: bool = True,
    fade_mode: bool = False,          # sanity control (keep False for momentum!)
    day_parity_mode: str = "ALL",     # ALL | ODD | EVEN (structural anti-copy diagnostic)
    require_vwap_side: bool = False,  # opening bar close must be on impulse side of RTH VWAP
    require_noche_align: bool = False,
    min_body_pct: float = 0.0,        # |c-o|/(h-l) >= min_body_pct (convincing impulse bar)
) -> pd.DataFrame:
    """Causal S_V2 (SOMEOD redesign): NO EMA12, NO EMA120 trailing.
    Measures pure opening momentum over a coprime bar `[bar_start_et, bar_start_et + bar_len_min)`,
    applies minimum impulse & causal CONTEXTO_RUPTURA filters to break Day Jaccard (< 0.55)
    and daily correlation (< 0.50), and exits at decoupled EOD (15:43/15:47 ET) or 2-bar RTH VWAP.
    """
    M = R.M
    atr_map = R.atr20_seg_map if use_seg_atr else M.atr20_map
    ses_starts = R.rth_ses_starts
    o_a, h_a, l_a, c_a, v_a = M.o, M.h, M.l, M.c, M.v
    nym_a, ts_o_a, ts_c_a = M.ny_min, M.ts_open_ns, M.ts_close_ns

    bar_end_et = bar_start_et + bar_len_min  # close known at bar_end_et -> fills open of bar_end_et
    trades = []

    for d_i in sorted(ses_starts.keys()):
        if day_parity_mode == "ODD" and (d_i % 2 == 0):
            continue
        if day_parity_mode == "EVEN" and (d_i % 2 == 1):
            continue
        atr20 = atr_map.get(d_i, 0.0)
        if atr20 <= 0.0:
            continue
        i0, i1 = ses_starts[d_i]
        if i1 - i0 < 60:
            continue

        # Accumulate RTH VWAP and opening momentum bar
        cum_pv = cum_vol = 0.0
        ob_o = ob_h = ob_l = ob_c = math.nan
        ob_cnt = 0

        pos_side = 0
        pos_entry_ts = 0
        pos_entry_px = 0.0
        pos_stop = math.nan
        pos_risk = 0.0
        pos_w = 1.0
        entered = False
        pending_entry: Optional[Tuple[int, float]] = None
        pending_exit: Optional[str] = None
        bars_against_vwap = 0

        for idx in range(i0, i1):
            op = float(o_a[idx]); hi = float(h_a[idx]); lo = float(l_a[idx]); cl = float(c_a[idx])
            vol = max(0.0, float(v_a[idx]))
            m_et = int(nym_a[idx])
            t_o = int(ts_o_a[idx]); t_c = int(ts_c_a[idx])

            # 1) Pending orders
            if pending_exit is not None and pos_side != 0:
                pnl = (op - pos_entry_px) * pos_side
                trades.append((d_i, d_i, pos_entry_ts, t_o, pos_side, pos_entry_px, op, pos_risk, pnl, pos_w, pending_exit))
                pos_side = 0
                pending_exit = None
            elif pending_entry is not None and pos_side == 0:
                sd, wt = pending_entry
                pending_entry = None
                pos_side = sd
                pos_w = wt
                pos_entry_ts = t_o
                pos_entry_px = op
                pos_risk = max(_round_tick(sl_atr_mult * atr20), TICK)
                pos_stop = _round_tick(op - sd * pos_risk)
                entered = True
                bars_against_vwap = 0

            # 2) Intrabar catastrophe stop
            if pos_side != 0:
                if (pos_side > 0 and lo <= pos_stop) or (pos_side < 0 and hi >= pos_stop):
                    px = min(op, pos_stop) if pos_side > 0 else max(op, pos_stop)
                    pnl = (px - pos_entry_px) * pos_side
                    trades.append((d_i, d_i, pos_entry_ts, t_c, pos_side, pos_entry_px, px, pos_risk, pnl, pos_w, "STOP"))
                    pos_side = 0
                    continue

            # 3) Update RTH VWAP
            if vol > 0:
                cum_pv += ((hi + lo + cl) / 3.0) * vol
                cum_vol += vol
            vwap_now = (cum_pv / cum_vol) if cum_vol > 0 else cl

            # 4) Opening momentum bar accumulation
            if (not entered) and pos_side == 0 and (bar_start_et <= m_et < bar_end_et):
                if math.isnan(ob_o):
                    ob_o = op; ob_h = hi; ob_l = lo; ob_c = cl; ob_cnt = 1
                else:
                    if hi > ob_h: ob_h = hi
                    if lo < ob_l: ob_l = lo
                    ob_c = cl
                    ob_cnt += 1
                if m_et == bar_end_et - 1 and ob_cnt == bar_len_min:
                    ret = ob_c - ob_o
                    rng = ob_h - ob_l
                    body_pct = (abs(ret) / rng) if rng > 0 else 0.0
                    if abs(ret) >= min_impulse_atr * atr20 and body_pct >= min_body_pct:
                        sd = 1 if ret > 0 else -1
                        if fade_mode:
                            sd = -sd
                        ok = True
                        if require_vwap_side and ((sd > 0 and ob_c <= vwap_now) or (sd < 0 and ob_c >= vwap_now)):
                            ok = False
                        nv = R.ctx_r2["noche_seg"].get(d_i, np.nan)
                        if require_noche_align and not (np.isfinite(nv) and sd * nv > 0.0):
                            ok = False
                        wt = 1.0
                        if ok and ctx_mode != "NONE":
                            sc = ctx_score_r2(R, d_i, sd, use_seg_atr=True)
                            if ctx_mode == "K2":
                                ok = sc >= 2
                            elif ctx_mode == "K3":
                                ok = sc >= 3
                            elif ctx_mode == "AB_ONLY":
                                ok = (R.ctx_r2["a"].get(d_i, False) and R.ctx_r2["b"].get(d_i, False))
                            elif ctx_mode == "K2_ALIGN_NOCHE":
                                ok = (sc >= 2) and (np.isfinite(nv) and sd * nv > 0.1)
                            elif ctx_mode == "NOT_K3":
                                ok = sc <= 2
                            elif ctx_mode == "K1":
                                ok = sc >= 1
                            elif ctx_mode == "A_OR_B":
                                ok = (R.ctx_r2["a"].get(d_i, False) or R.ctx_r2["b"].get(d_i, False))
                            elif ctx_mode == "B_ONLY":
                                ok = bool(R.ctx_r2["b"].get(d_i, False))
                            elif ctx_mode == "A_ONLY":
                                ok = bool(R.ctx_r2["a"].get(d_i, False))
                            if ok and sc == 3:
                                wt = size_k3
                        if ok:
                            pending_entry = (sd, wt)
                continue

            # 5) Exits (2-bar RTH VWAP on vwap_tf_min close + decoupled EOD)
            if pos_side != 0:
                if vwap_exit_bars > 0 and ((m_et - bar_start_et) % vwap_tf_min == vwap_tf_min - 1):
                    if (pos_side > 0 and cl < vwap_now) or (pos_side < 0 and cl > vwap_now):
                        bars_against_vwap += 1
                    else:
                        bars_against_vwap = 0
                    if bars_against_vwap >= vwap_exit_bars and pending_exit is None:
                        pending_exit = "VWAP"
                if m_et >= eod_min_et - 1 and pending_exit is None:
                    pending_exit = "EOD"

        if pos_side != 0:
            idx_last = i1 - 1
            cl_last = float(c_a[idx_last])
            pnl = (cl_last - pos_entry_px) * pos_side
            trades.append((d_i, d_i, pos_entry_ts, int(ts_c_a[idx_last]), pos_side, pos_entry_px, cl_last, pos_risk, pnl, pos_w, "EOD"))

    if not trades:
        return _empty_trades()
    return pd.DataFrame(trades, columns=TRADE_COLS)


# =============================================================================
# 6. DAILY_R.json EXPORT (MANDATORY SCHEMA FOR STEP 3 STACK COMBINATION)
# =============================================================================

def build_daily_r_entry(
    df: pd.DataFrame,
    eval_60m: Dict[str, Any],
    desc_set: set[int],
    roll_ses: set[int],
) -> Dict[str, Any]:
    sub_all, _ = _filter_trades(df, desc_set, roll_ses, WIN_LONG[0], WIN_LONG[1])
    sub_60, _ = _filter_trades(df, desc_set, roll_ses, WIN_PRIM[0], WIN_PRIM[1])

    def _daily_dict(sub: pd.DataFrame, fric_pts: float) -> Dict[str, float]:
        if sub.empty:
            return {}
        w = sub["weight"].to_numpy(np.float64)
        r = w * (sub["pnl_pts"].to_numpy(np.float64) - fric_pts) / sub["risk_pts"].to_numpy(np.float64)
        s = pd.Series(r, index=sub["ses"].to_numpy(np.int64)).groupby(level=0).sum()
        return {str(int(k)): round(float(v), 6) for k, v in s.items() if abs(float(v)) > 1e-9}

    meta_60 = []
    if not sub_60.empty:
        w = sub_60["weight"].to_numpy(np.float64)
        r_m = w * (sub_60["pnl_pts"].to_numpy(np.float64) - FRIC_MNQ_BASE) / sub_60["risk_pts"].to_numpy(np.float64)
        for d, ti, to, px, rm in zip(
            sub_60["ses"].to_numpy(np.int64),
            sub_60["t_in_ns"].to_numpy(np.int64),
            sub_60["t_out_ns"].to_numpy(np.int64),
            sub_60["p_in"].to_numpy(np.float64),
            r_m,
        ):
            meta_60.append({
                "d": str(int(d)),
                "ent_ns": int(ti),
                "ext_ns": int(to),
                "px": round(float(px), 2),
                "r_mnq": round(float(rm), 6),
            })

    sy = eval_60m["sync"]
    return {
        "n_ops_60m": int(eval_60m["mnq_1x"]["n_ops"]),
        "e_sync_60s": round(float(sy["pct_entry_60s"]) / 100.0, 4),
        "x_sync_60s": round(float(sy["pct_exit_60s"]) / 100.0, 4),
        "exact_px": round(float(sy["pct_exact_entry_px"]) / 100.0, 4),
        "jaccard": round(float(sy["jaccard_open_min"]), 4),
        "jaccard_day": round(float(sy["jaccard_day"]), 4),
        "daily_pnl_corr": round(float(sy["daily_pnl_corr"]), 4),
        "daily_r_mnq": _daily_dict(sub_all, FRIC_MNQ_BASE),
        "daily_r_mnq_adv": _daily_dict(sub_all, FRIC_MNQ_ADV),
        "daily_r_nq": _daily_dict(sub_all, FRIC_NQ_BASE),
        "trades_meta_60m": meta_60,
    }


# =============================================================================
# 7. MARKDOWN REPORT GENERATOR
# =============================================================================

def _fmt_row(r: Dict[str, Any]) -> str:
    m1 = r["mnq_1x"]; ma = r["mnq_adv"]; n1 = r["nq_1x"]; sy = r["sync"]
    l1 = r["lat_1m_mnq_1x"]
    ret = f"{r['retention_mnq_pct']:.1f}%" if r["retention_mnq_pct"] is not None else "n/a"
    lat_s = f"{l1['sum_r']:+.1f}" if l1 is not None else "n/a"
    return (
        f"| `{r['name']}` | {m1['n_ops']} | {m1['ops_mes']:.1f} | {m1['net_r_op']:+.4f} | "
        f"{m1['sum_r']:+.1f} | {m1['r_mes']:+.2f} | {m1['t_mensual']:+.2f} | {m1['pct_meses_pos']:.0f}% | "
        f"{m1['sharpe']:+.2f} | {m1['max_dd_r']:.1f} | {ma['net_r_op']:+.4f} | {n1['net_r_op']:+.4f} | "
        f"{lat_s} | {ret} | {sy['pct_entry_60s']:.1f}% | {sy['pct_exit_60s']:.1f}% | "
        f"{sy['pct_exact_entry_px']:.1f}% | {sy['jaccard_open_min']:.3f} | {sy['jaccard_day']:.3f} | {sy['daily_pnl_corr']:+.3f} |"
    )


_HDR = (
    "| Variante | N | /m | R/op MNQ | Sum R | R/m | t_m | %m+ | Sh | DD R | R/op adv | R/op NQ | "
    "+1m R | Ret% | e±60s | x±60s | PxEx | J_min | J_day | Corr |\n"
    "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"
)


def write_markdown(payload: Dict[str, Any]) -> None:
    L: List[str] = []
    L.append("# Round 2 Anti-Copy-Trading Engineering: `Z_V2`, `V_V2`, y `S_V2` (`DESC`, `< 2026-10-01`)")
    L.append("")
    L.append("Estado: RESULTADO EXPLORATORIO (estrictamente DESC en partición HOLDOUT-A5, < 2026-10-01).")
    L.append(f"Fecha: 2026-12-25. Rama: `research/ruptura-previa-anticopy-20261225`. Datos: `data/m1nt8/NQ_M1_nonadj_utc.parquet` "
             f"({payload['data_info']['n_bars']:,} barras M1 `DESC`, `{payload['data_info']['first_ses']}`–`{payload['data_info']['last_ses']}`), "
             f"`cboe_volatility_daily.parquet` (`< 2026-10-01`).")
    L.append(f"Empalmes excluidos (`K68`, `roll_nt8.detectar_rolls`): {payload['data_info']['n_roll_sessions']} sesiones CME. "
             f"Reloj M1 (`RELOJ_M1_NT8_INICIO_2026-12-25.md`): timestamp = **inicio** del minuto; cierre de barra `t` conocido en `t + 1 min` (`K48`).")
    L.append(f"Costos canónicos (`edgelab.costos`): `MNQ base = {FRIC_MNQ_BASE:.4f}`, `MNQ adv = {FRIC_MNQ_ADV:.4f}`, "
             f"`NQ base = {FRIC_NQ_BASE:.4f}`, `NQ adv = {FRIC_NQ_ADV:.4f}` pts RT. Límite paga fricción taker completa.")
    L.append("")
    L.append("## 0. Gobernanza de huecos DESC (`RANGO_MEDIO_CRUZA_HUECOS_DESC`), `CONTEXTO_RUPTURA` y exclusión de `A20`")
    L.append("")
    gi = payload["data_info"]["atr_gap_info"]
    L.append(f"- **Regla de huecos DESC (ATR20 segmentado):** entre `2008` y `2026-07` hay **{gi['n_gaps_total_2008_2026']}** huecos `> 5` días calendario "
             f"(**{gi['n_gaps_2018_2026']}** tramos en `2018–2026 DESC`, `{gi['sessions_2018_2026']}` días hábiles). "
             f"Todas las variantes **R2** (`Z_V2`, `V_V2`, `S_V2`) usan `ATR20_seg` reiniciando en cada hueco `> 5d` (`min_periods=5`), "
             f"excluyendo `{gi['sessions_excluded_warmup_min5']}` sesiones de warmup en `2018–2026 DESC` (quedan `{gi['sessions_valid_atr20_min5']}` sesiones válidas). "
             f"Los `ORIG` replican Round 1 para paridad 1:1. Los percentiles de `250d` (`CONTEXTO_RUPTURA`) y bandas de `126d/252d` en `V` no caben en tramos de ~23 días y cruzan tramos como documenta el incidente.")
    L.append("- **`CONTEXTO_RUPTURA` canónico (`edgelab/sdk/senales.py:contexto_ruptura`):** bit `(a)` calculado estrictamente sobre la ventana **RTH de ayer (`09:30–16:00 NY`, buckets `q in [62, 88)`)**, "
             "NO overnight; bit `(b)` variación diaria de VIX `t-1` bajo percentil 60 (`250d`); bit `(n)` movimiento nocturno `side × noche > 0.1 × ATR20_seg`.")
    L.append("- **Exclusión explícita de `A20` (`Absorb 20m`):** `A20` queda **fuera** del core stack. En Round 1 (`2010–2026 DESC`, 116m) obtuvo **`-0.1496 R/op` (`-340.3 R`)** "
             "y además falló en `NQ REP` (`docs/research/fundedsync_post_il_20261122`). El core stack son exclusivamente `Z`, `V` y `S` (`SOMEOD`).")
    L.append("")

    # Section 1: Executive Summary (60m and 46m)
    L.append("## 1. Resumen ejecutivo — Original vs Mejor Pick R2")
    L.append("")
    L.append("### 1.1 Ventana común `2018–2026 DESC` (`2018-01-02..2026-07-31`, 60 meses DESC)")
    L.append("")
    L.append(_HDR)
    for mod in ("Z", "V", "V25", "S"):
        L.append(_fmt_row(payload["modules"][mod]["orig_60m"]))
        L.append(_fmt_row(payload["modules"][mod]["pick_60m"]))
    L.append("")
    for mod in ("Z", "V", "V25", "S"):
        bi = payload["modules"][mod]["best_info"]
        pk = bi["pick"]
        sy = pk["sync"]
        L.append(f"- **`{mod}` → `{pk['name']}`** (`{bi['tier']}`): ret `{pk['retention_mnq_pct']}%`, "
                 f"e±60s `{sy['pct_entry_60s']}%`, x±60s `{sy['pct_exit_60s']}%`, PxEx `{sy['pct_exact_entry_px']}%`, "
                 f"J_min `{sy['jaccard_open_min']:.3f}`, J_day `{sy['jaccard_day']:.3f}`, Corr `{sy['daily_pnl_corr']:+.3f}`, "
                 f"+1m `{pk['lat_1m_mnq_1x']['sum_r']:+.1f} R`.")
    L.append("")

    L.append("### 1.2 Ventana reciente `2020–2026 DESC` (`2020-01-02..2026-07-31`, 46 meses DESC — alinea 1:1 con Group A)")
    L.append("")
    L.append(_HDR)
    for mod in ("Z", "V", "V25", "S"):
        L.append(_fmt_row(payload["modules"][mod]["orig_46m"]))
        L.append(_fmt_row(payload["modules"][mod]["pick_46m"]))
    L.append("")

    L.append("### 1.3 Chequeo historia larga `2010–2026 DESC` (`2010-01-02..2026-07-31`, 116 meses DESC)")
    L.append("")
    L.append(_HDR)
    for mod in ("Z", "V", "V25", "S"):
        L.append(_fmt_row(payload["modules"][mod]["orig_116m"]))
        L.append(_fmt_row(payload["modules"][mod]["pick_116m"]))
    L.append("")

    # Detailed grids
    sec_titles = {
        "Z": "2. Módulo `Z_V2` (vs `Z_ORIG`) — Grilla estructurada `2018–2026 DESC` (60m)",
        "V": "3. Módulo `V_V2` vs `V_ORIG` — Grilla estructurada `2018–2026 DESC` (60m)",
        "V25": "3.b Módulo `V_V2` vs `V25_ORIG` — Grilla estructurada `2018–2026 DESC` (60m)",
        "S": "4. Módulo `S_V2` (`SOMEOD` vs `S_ORIG`) — Grilla estructurada `2018–2026 DESC` (60m)",
    }
    for mod in ("Z", "V", "V25", "S"):
        L.append(f"## {sec_titles[mod]}")
        L.append("")
        L.append(_HDR)
        for row in payload["modules"][mod]["grid_60m"]:
            L.append(_fmt_row(row))
        L.append("")

    # Gap diagnostic for winning picks
    L.append("## 5. Auditoría de impacto de `ATR20_seg` (sin cruzar huecos) y latencia `+1m`")
    L.append("")
    L.append("| Módulo | Pick | `Sum R` (`ATR20_seg` sin huecos) | `Sum R` (`+1m` latencia) | `Sum R` (`MNQ adv`) | `Sum R` (`NQ 1x`) | `avg |Δt_in|` | `avg |Δt_out|` |")
    L.append("|---|---|---:|---:|---:|---:|---:|---:|")
    for mod in ("Z", "V", "V25", "S"):
        pk = payload["modules"][mod]["pick_60m"]
        sy = pk["sync"]
        L.append(
            f"| `{mod}` | `{pk['name']}` | {pk['mnq_1x']['sum_r']:+.1f} | {pk['lat_1m_mnq_1x']['sum_r']:+.1f} | "
            f"{pk['mnq_adv']['sum_r']:+.1f} | {pk['nq_1x']['sum_r']:+.1f} | "
            f"{sy['avg_abs_dt_in_min']} min | {sy['avg_abs_dt_out_min']} min |"
        )
    L.append("")

    # Mandatory K55/K56/v7 diagnostics
    dg = payload["diagnostics"]
    L.append("## 6. Diagnóstico de grilla, episodios y frecuencia (K55/K56/v7)")
    L.append("")
    L.append(f"Diagnóstico de grilla: {dg['diagnostico_grilla']}")
    L.append("")
    L.append(f"Episodios: {dg['episodios']}")
    L.append("")
    L.append(f"Frecuencia: {dg['frecuencia']}")
    L.append("")

    # Honest caveats
    L.append("## 7. Hallazgos honestos y trade-offs residuales")
    L.append("")
    for note in payload["notes"]:
        L.append(f"- {note}")
    L.append("")

    # NT8 C# architectural blueprint (zero vendor source code)
    L.append("## 8. Especificación arquitectónica C# NT8 (sin código de terceros)")
    L.append("")
    L.append("Implementación propia limpia (no editar `EdgeLabTRZ.cs` ni copiar código de terceros):")
    L.append("")
    L.append("1. **Capa común (`R2ContextEngine`)**:")
    L.append("   - Calcular `ATR20` diario sobre sesiones CME completas excluyendo empalmes (`roll_dates`) y reiniciando el acumulador si el hueco calendario supera `5` días hábiles.")
    L.append("   - Construir `CONTEXTO_RUPTURA` una sola vez al cierre de `09:30 ET`: bit `(a)` toques de velas `15m` RTH de ayer (`09:30–16:00 ET`) a `EMA20(15m)` sobre percentil `250d > 0.50`; bit `(b)` cambio diario VIX `t-1` sobre percentil `250d < 0.60`; bit `(n)` `side * (open0930 - base1800) / ATR20 > 0.10`. Devolver `score in {0..3}`.")
    L.append("2. **`Z_V2` (Mean-Reversion a equilibrio alternativo)**:")
    L.append("   - Mantener calificadores diarios desacoplados (`IBS`, `|RTH_ret|`, `2-day stretch`, `eff+range`), totalmente separados del filtro de toques a EMA20.")
    L.append("   - Reemplazar objetivo dinámico `EMA20(15m)` por equilibrio alternativo configurable (`VWAP 2 días anclado` o `EMA/WMA/KAMA` en buckets coprimos `11m/13m/17m/19m`). Actualizar `Target` al cierre de cada bucket / cada `7m`.")
    L.append("   - Entrada diferida fija (`09:33–09:38 ET`) o primera vela de reversión `5m/7m`, salida EOD `15:47 ET`, stop catástrofe `0.25–0.35 * ATR20`. Si se usa ensamble de 2 patas, asignar `0.5R` o `1R` independiente por pata con tags distintos.")
    L.append("3. **`V_V2` (Noise-Band Breakout bidireccional + contexto)**:")
    L.append("   - Agregador interno sobre `BIP 1m` con paso coprimo (`3m` o `7m`) y fase (`+1m`/`+2m`). Banda de ruido configurable (`ATR` `126d`, cuantil de rango porcentual, o `ATR20` segmentado).")
    L.append("   - Habilitar **cortos con contexto** (`score >= 2` específico por lado) y dimensionamiento `1.5x` cuando `score == 3/3`. Salida por `2` velas bajo/sobre RTH VWAP o `15:46 ET`, stop `0.30 * ATR20`.")
    L.append("4. **`S_V2` (Opening Momentum Selectivo)**:")
    L.append("   - Barra única de apertura coprima (`7m` o `11m`) anclada en `09:30/09:32/09:33 ET`. Sin `EMA12` ni trailing `EMA120`.")
    L.append("   - Filtrar por impulso mínimo (`|close - open| >= c * ATR20`) y `CONTEXTO_RUPTURA` para operar sólo días con ventaja real (`J_day < 0.55`). Salida `15:43/15:47 ET` o confirmación `2`-velas contra RTH VWAP; stop `0.45 * ATR20`.")
    L.append("")

    (OUT_DIR / "RESULTADO.md").write_text("\n".join(L), encoding="utf-8")


# =============================================================================
# 8. MAIN ORCHESTRATION
# =============================================================================

def main() -> None:
    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"[1/6] Loading NQ M1 strictly DESC ({DESDE_DATA}..{HASTA_DATA})...", flush=True)
    desc_set = r1.sesiones_desc_a5(DESDE_DATA, HASTA_DATA)
    D = r1.load_nq_desc(NQ_PARQUET, desc_set)
    rolls_df = detectar_rolls(D, "NQ")
    roll_ses = set(r1.sesion_cme(pd.DatetimeIndex(rolls_df.index)).tolist()) if len(rolls_df) else set()
    print(f"      Loaded {len(D):,} bars | {len(roll_ses)} CME roll sessions | building gap-aware R2 tables...", flush=True)
    R = build_r2_data(D, roll_ses)
    M = R.M
    del D
    gc.collect()
    print(f"      R2 data ready in {time.time() - t0:.1f}s | gap info: {R.atr_gap_info}", flush=True)

    # -------------------------------------------------------------------------
    # ORIG PARITY BASELINES (exact Round 1 engines)
    # -------------------------------------------------------------------------
    print("[2/6] Running ORIG parity baselines (Z_ORIG, V_ORIG, V25_ORIG, S_ORIG)...", flush=True)
    z_orig = _convert_r1_df(r1.run_z_variant(M, bucket_minutes=15, ema_period=20, min_eff_pct=45.0, dm=0, delay_min=0, limit_offset_atr=0.0, eod_shift_min=0, require_exact_full_session=True))
    v_orig = _convert_r1_df(r1.run_v_variant(M, tf_min=5, noise_mult=0.40, daily_atr_len=252, dm=0, flatten_min_et=950, sl_pts=100.0, tp_pts=70.0, use_ctx=False))
    v25_orig = _convert_r1_df(r1.run_v_variant(M, tf_min=5, noise_mult=0.25, daily_atr_len=252, dm=0, flatten_min_et=950, sl_pts=0.0, tp_pts=0.0, cat_atr_mult=0.30, use_ctx=False))
    s_orig = _convert_r1_df(r1.run_someod_variant(M, tf_min=5, phase_min=0, use_trail=True, eod_min_ny=955))

    for lbl, df_o in [("Z_ORIG", z_orig), ("V_ORIG", v_orig), ("V25_ORIG", v25_orig), ("S_ORIG", s_orig)]:
        e60 = eval_variant("ORIG", df_o, df_o, desc_set, roll_ses, WIN_PRIM)
        e46 = eval_variant("ORIG", df_o, df_o, desc_set, roll_ses, WIN_REC)
        sub60, _ = _filter_trades(df_o, desc_set, roll_ses, WIN_PRIM[0], WIN_PRIM[1])
        rat = [float(rk) / R.atr20_seg_map[int(s)] for s, rk in zip(sub60["ses"], sub60["risk_pts"]) if int(s) in R.atr20_seg_map]
        med_rat = float(np.median(rat)) if rat else 0.0
        print(f"      {lbl:9s} | 60m: N={e60['mnq_1x']['n_ops']:4d} SumR={e60['mnq_1x']['sum_r']:+6.1f} (med risk/ATR20={med_rat:.3f}) | 46m: N={e46['mnq_1x']['n_ops']:4d} SumR={e46['mnq_1x']['sum_r']:+6.1f}", flush=True)

    # -------------------------------------------------------------------------
    # MODULE Z_V2
    # -------------------------------------------------------------------------
    print("[3/6] Running Z_V2 structured grid + ensembles...", flush=True)
    z_raw_specs: List[Tuple[str, Dict[str, Any]]] = [
        # Single-leg: IBS + range qualifiers with alternative equilibrium targets
        ("ZV2_IBS78_VWAP2D_0935", dict(qualifier="IBS_RNG", ibs_hi=0.78, ibs_rng_atr=0.85, target_mode="VWAP2D", entry_mode="TIME_0935", entry_min_et=575, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_IBS78_VWAP2D_0937", dict(qualifier="IBS_RNG", ibs_hi=0.78, ibs_rng_atr=0.85, target_mode="VWAP2D", entry_mode="TIME_0937", entry_min_et=577, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_IBS78_VWAP2D_REV5", dict(qualifier="IBS_RNG", ibs_hi=0.78, ibs_rng_atr=0.85, target_mode="VWAP2D", entry_mode="REV5", eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_IBS78_VWAP2D_REV7", dict(qualifier="IBS_RNG", ibs_hi=0.78, ibs_rng_atr=0.85, target_mode="VWAP2D", entry_mode="REV7", eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_IBS78_PVWAP_0935", dict(qualifier="IBS_RNG", ibs_hi=0.78, ibs_rng_atr=0.85, target_mode="PREV_VWAP", entry_mode="TIME_0935", entry_min_et=575, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_IBS78_VWAP3D_0935", dict(qualifier="IBS_RNG", ibs_hi=0.78, ibs_rng_atr=0.85, target_mode="VWAP3D", entry_mode="TIME_0935", entry_min_et=575, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_IBS78_EMA13x21_0935", dict(qualifier="IBS_RNG", ibs_hi=0.78, ibs_rng_atr=0.85, target_mode="EMA", bucket_minutes=13, ma_period=21, entry_mode="TIME_0935", entry_min_et=575, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_IBS78_WMA11x20_0936", dict(qualifier="IBS_RNG", ibs_hi=0.78, ibs_rng_atr=0.85, target_mode="WMA", bucket_minutes=11, ma_period=20, entry_mode="TIME_0936", entry_min_et=576, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_IBS78_KAMA17x12_0937", dict(qualifier="IBS_RNG", ibs_hi=0.78, ibs_rng_atr=0.85, target_mode="KAMA", bucket_minutes=17, ma_period=12, entry_mode="TIME_0937", entry_min_et=577, eod_min_et=947, stop_atr_mult=0.30)),
        # RET qualifier (|RTH_ret| >= 0.65*ATR20)
        ("ZV2_RET65_VWAP2D_0935", dict(qualifier="RET", ret_atr=0.65, target_mode="VWAP2D", entry_mode="TIME_0935", entry_min_et=575, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_RET65_VWAP2D_REV5", dict(qualifier="RET", ret_atr=0.65, target_mode="VWAP2D", entry_mode="REV5", eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_RET65_PVWAP_0936", dict(qualifier="RET", ret_atr=0.65, target_mode="PREV_VWAP", entry_mode="TIME_0936", entry_min_et=576, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_RET65_PMID_0936", dict(qualifier="RET", ret_atr=0.65, target_mode="PREV_MID", entry_mode="TIME_0936", entry_min_et=576, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_RET65_EMA19x18_0934", dict(qualifier="RET", ret_atr=0.65, target_mode="EMA", bucket_minutes=19, ma_period=18, entry_mode="TIME_0934", entry_min_et=574, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_RET65_WMA13x24_0938", dict(qualifier="RET", ret_atr=0.65, target_mode="WMA", bucket_minutes=13, ma_period=24, entry_mode="TIME_0938", entry_min_et=578, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_RET65_KAMA13x10_0935", dict(qualifier="RET", ret_atr=0.65, target_mode="KAMA", bucket_minutes=13, ma_period=10, entry_mode="TIME_0935", entry_min_et=575, eod_min_et=947, stop_atr_mult=0.30)),
        # 2-day stretch qualifier (>= 1.1*ATR20)
        ("ZV2_STR2D_VWAP2D_0935", dict(qualifier="STR2D", str2d_atr=1.10, target_mode="VWAP2D", entry_mode="TIME_0935", entry_min_et=575, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_STR2D_VWAP2D_REV5", dict(qualifier="STR2D", str2d_atr=1.10, target_mode="VWAP2D", entry_mode="REV5", eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_STR2D_VWAP3D_0936", dict(qualifier="STR2D", str2d_atr=1.10, target_mode="VWAP3D", entry_mode="TIME_0936", entry_min_et=576, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_STR2D_PVWAP_0935", dict(qualifier="STR2D", str2d_atr=1.10, target_mode="PREV_VWAP", entry_mode="TIME_0935", entry_min_et=575, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_STR2D_EMA13x20_0937", dict(qualifier="STR2D", str2d_atr=1.10, target_mode="EMA", bucket_minutes=13, ma_period=20, entry_mode="TIME_0937", entry_min_et=577, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_STR2D_WMA17x22_0935", dict(qualifier="STR2D", str2d_atr=1.10, target_mode="WMA", bucket_minutes=17, ma_period=22, entry_mode="TIME_0935", entry_min_et=575, eod_min_et=947, stop_atr_mult=0.30)),
        # EFF>=35% + rng>=1.0*ATR20
        ("ZV2_EFF35_VWAP2D_0935", dict(qualifier="EFF_RNG", eff_min=35.0, eff_rng_atr=1.00, target_mode="VWAP2D", entry_mode="TIME_0935", entry_min_et=575, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_EFF35_PVWAP_0936", dict(qualifier="EFF_RNG", eff_min=35.0, eff_rng_atr=1.00, target_mode="PREV_VWAP", entry_mode="TIME_0936", entry_min_et=576, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_EFF35_EMA11x22_0934", dict(qualifier="EFF_RNG", eff_min=35.0, eff_rng_atr=1.00, target_mode="EMA", bucket_minutes=11, ma_period=22, entry_mode="TIME_0934", entry_min_et=574, eod_min_et=947, stop_atr_mult=0.30)),
        # Strict non-Z_ORIG subsets & multi-qualifier combos
        ("ZV2_IBS_NOEFF_VWAP2D_0935", dict(qualifier="IBS_STRICT_NO_EFF", ibs_hi=0.78, ibs_rng_atr=0.80, target_mode="VWAP2D", entry_mode="TIME_0935", entry_min_et=575, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_STR2_NONZ_VWAP2D_0936", dict(qualifier="STR2D_ONLY_NONZ", str2d_atr=1.05, target_mode="VWAP2D", entry_mode="TIME_0936", entry_min_et=576, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_STR2_NONZ_VWAP3D_0935", dict(qualifier="STR2D_ONLY_NONZ", str2d_atr=1.05, target_mode="VWAP3D", entry_mode="TIME_0935", entry_min_et=575, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_COMBO_VWAP2D_0935", dict(qualifier="COMBO_ALL", ibs_hi=0.78, ibs_rng_atr=0.85, ret_atr=0.65, str2d_atr=1.10, eff_min=35.0, eff_rng_atr=1.00, target_mode="VWAP2D", entry_mode="TIME_0935", entry_min_et=575, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_COMBO_VWAP2D_REV5", dict(qualifier="COMBO_ALL", ibs_hi=0.78, ibs_rng_atr=0.85, ret_atr=0.65, str2d_atr=1.10, eff_min=35.0, eff_rng_atr=1.00, target_mode="VWAP2D", entry_mode="REV5", eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_COMBO_PVWAP_0936", dict(qualifier="COMBO_ALL", ibs_hi=0.78, ibs_rng_atr=0.85, ret_atr=0.65, str2d_atr=1.10, eff_min=35.0, eff_rng_atr=1.00, target_mode="PREV_VWAP", entry_mode="TIME_0936", entry_min_et=576, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_COMBO_VWAP3D_0936", dict(qualifier="COMBO_ALL", ibs_hi=0.78, ibs_rng_atr=0.85, ret_atr=0.65, str2d_atr=1.10, eff_min=35.0, eff_rng_atr=1.00, target_mode="VWAP3D", entry_mode="TIME_0936", entry_min_et=576, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_COMBO_EMA13x21_0937", dict(qualifier="COMBO_ALL", ibs_hi=0.78, ibs_rng_atr=0.85, ret_atr=0.65, str2d_atr=1.10, eff_min=35.0, eff_rng_atr=1.00, target_mode="EMA", bucket_minutes=13, ma_period=21, entry_mode="TIME_0937", entry_min_et=577, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_COMBO_KAMA13x12_0936", dict(qualifier="COMBO_ALL", ibs_hi=0.78, ibs_rng_atr=0.85, ret_atr=0.65, str2d_atr=1.10, eff_min=35.0, eff_rng_atr=1.00, target_mode="KAMA", bucket_minutes=13, ma_period=12, entry_mode="TIME_0936", entry_min_et=576, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_IBSorSTR2_VWAP2D_0935", dict(qualifier="IBS_OR_STR2", ibs_hi=0.78, ibs_rng_atr=0.85, str2d_atr=1.10, target_mode="VWAP2D", entry_mode="TIME_0935", entry_min_et=575, eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_IBSorRET_VWAP2D_0935", dict(qualifier="IBS_OR_RET", ibs_hi=0.78, ibs_rng_atr=0.85, ret_atr=0.65, target_mode="VWAP2D", entry_mode="TIME_0935", entry_min_et=575, eod_min_et=947, stop_atr_mult=0.30)),
        # Pass 2 refinement: REV5 + VWAP2D across stop_atr_mult {0.25, 0.30, 0.35}
        ("ZV2_RET65_VWAP2D_REV5_s25", dict(qualifier="RET", ret_atr=0.65, target_mode="VWAP2D", entry_mode="REV5", eod_min_et=947, stop_atr_mult=0.25)),
        ("ZV2_RET65_VWAP2D_REV5_s35", dict(qualifier="RET", ret_atr=0.65, target_mode="VWAP2D", entry_mode="REV5", eod_min_et=947, stop_atr_mult=0.35)),
        ("ZV2_STR2D_VWAP2D_REV5_s25", dict(qualifier="STR2D", str2d_atr=1.10, target_mode="VWAP2D", entry_mode="REV5", eod_min_et=947, stop_atr_mult=0.25)),
        ("ZV2_STR2D_VWAP2D_REV5_s35", dict(qualifier="STR2D", str2d_atr=1.10, target_mode="VWAP2D", entry_mode="REV5", eod_min_et=947, stop_atr_mult=0.35)),
        ("ZV2_EFF35_VWAP2D_REV5_s30", dict(qualifier="EFF_RNG", eff_min=35.0, eff_rng_atr=1.00, target_mode="VWAP2D", entry_mode="REV5", eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_EFF35_VWAP2D_REV5_s25", dict(qualifier="EFF_RNG", eff_min=35.0, eff_rng_atr=1.00, target_mode="VWAP2D", entry_mode="REV5", eod_min_et=947, stop_atr_mult=0.25)),
        ("ZV2_COMBO_VWAP2D_REV5_s25", dict(qualifier="COMBO_ALL", ibs_hi=0.78, ibs_rng_atr=0.85, ret_atr=0.65, str2d_atr=1.10, eff_min=35.0, eff_rng_atr=1.00, target_mode="VWAP2D", entry_mode="REV5", eod_min_et=947, stop_atr_mult=0.25)),
        ("ZV2_COMBO_VWAP2D_REV5_s35", dict(qualifier="COMBO_ALL", ibs_hi=0.78, ibs_rng_atr=0.85, ret_atr=0.65, str2d_atr=1.10, eff_min=35.0, eff_rng_atr=1.00, target_mode="VWAP2D", entry_mode="REV5", eod_min_et=947, stop_atr_mult=0.35)),
        ("ZV2_IBSorRET_VWAP2D_REV5_s30", dict(qualifier="IBS_OR_RET", ibs_hi=0.78, ibs_rng_atr=0.85, ret_atr=0.65, target_mode="VWAP2D", entry_mode="REV5", eod_min_et=947, stop_atr_mult=0.30)),
        ("ZV2_IBS_NOEFF_VWAP2D_REV5_s30", dict(qualifier="IBS_STRICT_NO_EFF", ibs_hi=0.78, ibs_rng_atr=0.80, target_mode="VWAP2D", entry_mode="REV5", eod_min_et=947, stop_atr_mult=0.30)),
    ]
    z_dfs: Dict[str, pd.DataFrame] = {"ORIG": z_orig}
    z_params: Dict[str, Dict[str, Any]] = {"ORIG": {"desc": "Round 1 Z_ORIG (15m EMA20, eff>=45%, touch-free, 0.25*ATR20)"}}
    for name, kw in z_raw_specs:
        z_dfs[name] = run_z_v2(R, **kw)
        z_params[name] = dict(kw)

    # 2-leg ensembles (0.5R+0.5R and 1R+1R)
    ens_specs = [
        ("ZV2_ENS_IBS_VWAP2D+STR2_VWAP3D_05", [("ZV2_IBS78_VWAP2D_0935", 0.5), ("ZV2_STR2D_VWAP3D_0936", 0.5)]),
        ("ZV2_ENS_IBS_NOEFF+STR2_NONZ_05", [("ZV2_IBS_NOEFF_VWAP2D_0935", 0.5), ("ZV2_STR2_NONZ_VWAP3D_0935", 0.5)]),
        ("ZV2_ENS_IBS_NOEFF+STR2_NONZ_10", [("ZV2_IBS_NOEFF_VWAP2D_0935", 1.0), ("ZV2_STR2_NONZ_VWAP3D_0935", 1.0)]),
        ("ZV2_ENS_IBS_PVWAP+RET_VWAP2D_05", [("ZV2_IBS78_PVWAP_0935", 0.5), ("ZV2_RET65_VWAP2D_0935", 0.5)]),
        ("ZV2_ENS_IBS_VWAP2D+RET_PVWAP_05", [("ZV2_IBS78_VWAP2D_REV5", 0.5), ("ZV2_RET65_PVWAP_0936", 0.5)]),
        ("ZV2_ENS_IBS_VWAP2D+STR2_VWAP2D_10", [("ZV2_IBS78_VWAP2D_0935", 1.0), ("ZV2_STR2D_VWAP2D_0935", 1.0)]),
        ("ZV2_ENS_IBS_VWAP2D+EMA13_05", [("ZV2_IBS78_VWAP2D_0935", 0.5), ("ZV2_STR2D_EMA13x20_0937", 0.5)]),
        ("ZV2_ENS_STR2_VWAP3D+IBS_PVWAP_05", [("ZV2_STR2D_VWAP3D_0936", 0.5), ("ZV2_IBS78_PVWAP_0935", 0.5)]),
        # Pass 2 REV5 ensembles
        ("ZV2_ENS_RET_REV5+STR2_REV5_10", [("ZV2_RET65_VWAP2D_REV5", 1.0), ("ZV2_STR2D_VWAP2D_REV5", 1.0)]),
        ("ZV2_ENS_IBS_REV5+STR2_REV5_10", [("ZV2_IBS78_VWAP2D_REV5", 1.0), ("ZV2_STR2D_VWAP2D_REV5", 1.0)]),
        ("ZV2_ENS_COMBO_REV5+STR2_REV5_10", [("ZV2_COMBO_VWAP2D_REV5", 1.0), ("ZV2_STR2D_VWAP2D_REV5", 1.0)]),
        ("ZV2_ENS_RET_REV5+STR2_PVWAP_10", [("ZV2_RET65_VWAP2D_REV5", 1.0), ("ZV2_STR2D_PVWAP_0935", 1.0)]),
        ("ZV2_ENS_RET_REV5+EFF35_REV5_10", [("ZV2_RET65_VWAP2D_REV5", 1.0), ("ZV2_EFF35_VWAP2D_REV5_s30", 1.0)]),
        ("ZV2_ENS_RET_REV5_s25+STR2_REV5_s25", [("ZV2_RET65_VWAP2D_REV5_s25", 1.0), ("ZV2_STR2D_VWAP2D_REV5_s25", 1.0)]),
        ("ZV2_ENS_RET_REV5+STR2_EMA13_10", [("ZV2_RET65_VWAP2D_REV5", 1.0), ("ZV2_STR2D_EMA13x20_0937", 1.0)]),
        ("ZV2_ENS_COMBO_REV5+STR2_REV5_05", [("ZV2_COMBO_VWAP2D_REV5", 0.5), ("ZV2_STR2D_VWAP2D_REV5", 0.5)]),
    ]
    for ename, leg_defs in ens_specs:
        z_dfs[ename] = combine_legs([(z_dfs[ln], lw) for ln, lw in leg_defs])
        z_params[ename] = {"ensemble": leg_defs}

    z_grid = [eval_variant(n, z_dfs[n], z_orig, desc_set, roll_ses, WIN_PRIM, R=R, extra=z_params[n]) for n in z_dfs]
    z_best = pick_r2_winner(z_grid, "ORIG", min_ret=100.0, max_corr=0.55, max_jday=0.60, min_ops=80)
    print("      Z top 8 (by R2 score):", flush=True)
    for row in sorted([r for r in z_grid if r["name"] != "ORIG"], key=lambda r: (meets_r2_targets(r)[1], r["mnq_1x"]["sum_r"]), reverse=True)[:8]:
        sy = row["sync"]
        print(f"        {row['name']:36s} N={row['mnq_1x']['n_ops']:3d} SumR={row['mnq_1x']['sum_r']:+6.1f} ret={str(row['retention_mnq_pct']):>6s}% e={sy['pct_entry_60s']:4.1f}% x={sy['pct_exit_60s']:4.1f}% px={sy['pct_exact_entry_px']:4.1f}% Jm={sy['jaccard_open_min']:.3f} Jd={sy['jaccard_day']:.3f} c={sy['daily_pnl_corr']:+.3f} +1m={row['lat_1m_mnq_1x']['sum_r']:+5.1f}", flush=True)

    # -------------------------------------------------------------------------
    # MODULE V_V2
    # -------------------------------------------------------------------------
    print("[4/6] Running V_V2 structured grid...", flush=True)
    v_specs: List[Tuple[str, Dict[str, Any]]] = [
        ("VV2_M7p2_ATR35_lb126_bi_k3s15_1546", dict(tf_min=7, phase_min=2, band_mode="ATR", noise_mult=0.35, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M7p2_ATR30_lb126_bi_k3s15_1546", dict(tf_min=7, phase_min=2, band_mode="ATR", noise_mult=0.30, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M7p2_ATR25_lb126_bi_k3s15_1546", dict(tf_min=7, phase_min=2, band_mode="ATR", noise_mult=0.25, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M7p2_ATR25_lb126_bi_k3s10_1546", dict(tf_min=7, phase_min=2, band_mode="ATR", noise_mult=0.25, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.0, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M7p2_ATR30_lb126_bi_k3s10_1546", dict(tf_min=7, phase_min=2, band_mode="ATR", noise_mult=0.30, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.0, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M3p2_ATR35_lb126_bi_k3s15_1546", dict(tf_min=3, phase_min=2, band_mode="ATR", noise_mult=0.35, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M3p2_ATR30_lb126_bi_k3s15_1546", dict(tf_min=3, phase_min=2, band_mode="ATR", noise_mult=0.30, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M3p2_ATR25_lb126_bi_k3s15_1546", dict(tf_min=3, phase_min=2, band_mode="ATR", noise_mult=0.25, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M3p2_ATR25_lb126_bi_k3s10_1546", dict(tf_min=3, phase_min=2, band_mode="ATR", noise_mult=0.25, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.0, flatten_min_et=946, earliest_min_et=588)),
        # Quantile & STD bands (breaks exact px & entry timing vs V_ORIG)
        ("VV2_M7p2_Q60m40_lb126_bi_k3s15_1546", dict(tf_min=7, phase_min=2, band_mode="QUANTILE", band_q=0.60, band_q_mult=0.40, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M7p2_Q65m35_lb126_bi_k3s15_1546", dict(tf_min=7, phase_min=2, band_mode="QUANTILE", band_q=0.65, band_q_mult=0.35, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M3p2_Q60m35_lb126_bi_k3s15_1546", dict(tf_min=3, phase_min=2, band_mode="QUANTILE", band_q=0.60, band_q_mult=0.35, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M3p2_Q65m30_lb126_bi_k3s15_1546", dict(tf_min=3, phase_min=2, band_mode="QUANTILE", band_q=0.65, band_q_mult=0.30, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M7p2_STD25_lb126_bi_k3s15_1546", dict(tf_min=7, phase_min=2, band_mode="STD", noise_mult=0.25, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        # Fully chunk-safe ATR20_seg band! (zero cross-gap lookback for band itself)
        ("VV2_M7p2_ATRSEG30_bi_k3s15_1546", dict(tf_min=7, phase_min=2, band_mode="ATR_SEG", noise_mult=0.30, daily_len=20, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M7p2_ATRSEG35_bi_k3s15_1546", dict(tf_min=7, phase_min=2, band_mode="ATR_SEG", noise_mult=0.35, daily_len=20, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M7p2_ATRSEG25_bi_k3s15_1546", dict(tf_min=7, phase_min=2, band_mode="ATR_SEG", noise_mult=0.25, daily_len=20, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M3p2_ATRSEG30_bi_k3s15_1546", dict(tf_min=3, phase_min=2, band_mode="ATR_SEG", noise_mult=0.30, daily_len=20, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M3p2_ATRSEG35_bi_k3s15_1546", dict(tf_min=3, phase_min=2, band_mode="ATR_SEG", noise_mult=0.35, daily_len=20, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M7p2_ATRSEG30_bi_k3s10_1546", dict(tf_min=7, phase_min=2, band_mode="ATR_SEG", noise_mult=0.30, daily_len=20, allow_short=True, use_ctx=True, size_k3=1.0, flatten_min_et=946, earliest_min_et=588)),
        # Alternative exit (no VWAP exit, pure TIME 15:46) & 1 trade/day
        ("VV2_M7p2_ATRSEG30_bi_k3s15_1t_noVW", dict(tf_min=7, phase_min=2, band_mode="ATR_SEG", noise_mult=0.30, daily_len=20, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588, max_trades_day=1, vwap_exit_bars=0)),
        ("VV2_M7p2_ATR30_lb126_bi_k3s15_1t_noVW", dict(tf_min=7, phase_min=2, band_mode="ATR", noise_mult=0.30, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588, max_trades_day=1, vwap_exit_bars=0)),
        ("VV2_M3p2_ATR25_lb126_bi_k3s15_1t", dict(tf_min=3, phase_min=2, band_mode="ATR", noise_mult=0.25, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588, max_trades_day=1)),
        ("VV2_M7p2_ATR30_lb126_bi_k3only_1546", dict(tf_min=7, phase_min=2, band_mode="ATR", noise_mult=0.30, daily_len=126, allow_short=True, use_ctx=True, only_ctx_k3=True, size_k3=1.0, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M7p2_ATRSEG25_bi_k3only_1546", dict(tf_min=7, phase_min=2, band_mode="ATR_SEG", noise_mult=0.25, daily_len=20, allow_short=True, use_ctx=True, only_ctx_k3=True, size_k3=1.0, flatten_min_et=946, earliest_min_et=588)),
        # Long-only with canonical ctx & M7p2 / ATR_SEG for clean ablation
        ("VV2_M7p2_ATRSEG30_LO_k3s15_1546", dict(tf_min=7, phase_min=2, band_mode="ATR_SEG", noise_mult=0.30, daily_len=20, allow_short=False, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M7p2_ATR30_lb126_LO_k3s15_1546", dict(tf_min=7, phase_min=2, band_mode="ATR", noise_mult=0.30, daily_len=126, allow_short=False, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        # Shifted earliest entry (10:00 ET = 600) + M7p3
        ("VV2_M7p3_ATRSEG30_bi_k3s15_1000", dict(tf_min=7, phase_min=3, band_mode="ATR_SEG", noise_mult=0.30, daily_len=20, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=600)),
        ("VV2_M7p3_ATR25_lb126_bi_k3s15_1000", dict(tf_min=7, phase_min=3, band_mode="ATR", noise_mult=0.25, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=600)),
        # Pass 2 refinement: M3p2/M3p1 QUANTILE / STD / ATR_SEG + shifted earliest to push exactPx < 2% vs BOTH V & V25
        ("VV2_M3p2_Q60m35_lb126_bi_k3s15_0955", dict(tf_min=3, phase_min=2, band_mode="QUANTILE", band_q=0.60, band_q_mult=0.35, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=595)),
        ("VV2_M3p2_Q60m35_lb126_bi_k3s15_1000", dict(tf_min=3, phase_min=2, band_mode="QUANTILE", band_q=0.60, band_q_mult=0.35, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=600)),
        ("VV2_M3p2_Q65m30_lb126_bi_k3s15_0955", dict(tf_min=3, phase_min=2, band_mode="QUANTILE", band_q=0.65, band_q_mult=0.30, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=595)),
        ("VV2_M3p2_Q65m30_lb126_bi_k3s15_1000", dict(tf_min=3, phase_min=2, band_mode="QUANTILE", band_q=0.65, band_q_mult=0.30, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=600)),
        ("VV2_M3p2_STD25_lb126_bi_k3s15_1546", dict(tf_min=3, phase_min=2, band_mode="STD", noise_mult=0.25, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M3p2_STD20_lb126_bi_k3s15_1546", dict(tf_min=3, phase_min=2, band_mode="STD", noise_mult=0.20, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M3p2_STD25_lb126_bi_k3s15_0955", dict(tf_min=3, phase_min=2, band_mode="STD", noise_mult=0.25, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=595)),
        ("VV2_M3p2_ATRSEG25_bi_k3s15_1546", dict(tf_min=3, phase_min=2, band_mode="ATR_SEG", noise_mult=0.25, daily_len=20, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M3p2_ATRSEG25_bi_k3s15_0955", dict(tf_min=3, phase_min=2, band_mode="ATR_SEG", noise_mult=0.25, daily_len=20, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=595)),
        ("VV2_M3p2_Q55m40_lb126_bi_k3s15_1546", dict(tf_min=3, phase_min=2, band_mode="QUANTILE", band_q=0.55, band_q_mult=0.40, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M3p1_Q60m35_lb126_bi_k3s15_1546", dict(tf_min=3, phase_min=1, band_mode="QUANTILE", band_q=0.60, band_q_mult=0.35, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M3p1_ATR25_lb126_bi_k3s15_1546", dict(tf_min=3, phase_min=1, band_mode="ATR", noise_mult=0.25, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M3p1_STD25_lb126_bi_k3s15_1546", dict(tf_min=3, phase_min=1, band_mode="STD", noise_mult=0.25, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M3p1_ATRSEG25_bi_k3s15_1546", dict(tf_min=3, phase_min=1, band_mode="ATR_SEG", noise_mult=0.25, daily_len=20, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588)),
        ("VV2_M3p2_Q65m30_lb126_bi_k3s15_1t", dict(tf_min=3, phase_min=2, band_mode="QUANTILE", band_q=0.65, band_q_mult=0.30, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588, max_trades_day=1)),
        ("VV2_M3p2_STD20_lb126_bi_k3s15_1t", dict(tf_min=3, phase_min=2, band_mode="STD", noise_mult=0.20, daily_len=126, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588, max_trades_day=1)),
        ("VV2_M3p2_ATRSEG25_bi_k3s15_1t", dict(tf_min=3, phase_min=2, band_mode="ATR_SEG", noise_mult=0.25, daily_len=20, allow_short=True, use_ctx=True, size_k3=1.5, flatten_min_et=946, earliest_min_et=588, max_trades_day=1)),
        ("VV2_M3p2_ATRSEG25_bi_k3s10_1546", dict(tf_min=3, phase_min=2, band_mode="ATR_SEG", noise_mult=0.25, daily_len=20, allow_short=True, use_ctx=True, size_k3=1.0, flatten_min_et=946, earliest_min_et=588)),
    ]
    v_dfs: Dict[str, pd.DataFrame] = {}
    v_params: Dict[str, Dict[str, Any]] = {}
    for name, kw in v_specs:
        v_dfs[name] = run_v_v2(R, **kw)
        v_params[name] = dict(kw)

    v_grid = [eval_variant("ORIG", v_orig, v_orig, desc_set, roll_ses, WIN_PRIM, R=R, extra={"desc": "V_ORIG factory (5m, nm=0.40, SL=100/TP=70)"})]
    v25_grid = [eval_variant("ORIG", v25_orig, v25_orig, desc_set, roll_ses, WIN_PRIM, R=R, extra={"desc": "V25_ORIG (5m, nm=0.25, noCap 0.30*ATR20)"})]
    for name, kw in v_specs:
        v_grid.append(eval_variant(name, v_dfs[name], v_orig, desc_set, roll_ses, WIN_PRIM, R=R, extra=kw))
        v25_grid.append(eval_variant(name, v_dfs[name], v25_orig, desc_set, roll_ses, WIN_PRIM, R=R, extra=kw))

    v_best = pick_r2_winner(v_grid, "ORIG", min_ret=120.0, max_corr=0.50, max_jday=0.50, min_ops=100)
    v25_best = pick_r2_winner(v25_grid, "ORIG", min_ret=120.0, max_corr=0.50, max_jday=0.50, min_ops=100)
    print("      V (vs V_ORIG) top 5:", flush=True)
    for row in sorted([r for r in v_grid if r["name"] != "ORIG"], key=lambda r: (meets_r2_targets(r, 120.0, 8.0, 8.0, 2.0, 0.50, 0.50, 0.50)[1], r["mnq_1x"]["sum_r"]), reverse=True)[:5]:
        sy = row["sync"]
        print(f"        {row['name']:38s} N={row['mnq_1x']['n_ops']:3d} SumR={row['mnq_1x']['sum_r']:+6.1f} ret={str(row['retention_mnq_pct']):>6s}% e={sy['pct_entry_60s']:4.1f}% x={sy['pct_exit_60s']:4.1f}% px={sy['pct_exact_entry_px']:4.1f}% Jm={sy['jaccard_open_min']:.3f} Jd={sy['jaccard_day']:.3f} c={sy['daily_pnl_corr']:+.3f} +1m={row['lat_1m_mnq_1x']['sum_r']:+5.1f}", flush=True)
    print("      V25 (vs V25_ORIG) top 5:", flush=True)
    for row in sorted([r for r in v25_grid if r["name"] != "ORIG"], key=lambda r: (meets_r2_targets(r, 120.0, 8.0, 8.0, 2.0, 0.50, 0.50, 0.50)[1], r["mnq_1x"]["sum_r"]), reverse=True)[:5]:
        sy = row["sync"]
        print(f"        {row['name']:38s} N={row['mnq_1x']['n_ops']:3d} SumR={row['mnq_1x']['sum_r']:+6.1f} ret={str(row['retention_mnq_pct']):>6s}% e={sy['pct_entry_60s']:4.1f}% x={sy['pct_exit_60s']:4.1f}% px={sy['pct_exact_entry_px']:4.1f}% Jm={sy['jaccard_open_min']:.3f} Jd={sy['jaccard_day']:.3f} c={sy['daily_pnl_corr']:+.3f} +1m={row['lat_1m_mnq_1x']['sum_r']:+5.1f}", flush=True)

    # -------------------------------------------------------------------------
    # MODULE S_V2 (SOMEOD)
    # -------------------------------------------------------------------------
    print("[5/6] Running S_V2 (SOMEOD) structured grid...", flush=True)
    s_specs: List[Tuple[str, Dict[str, Any]]] = [
        # 7m & 11m opening bar, no EMA120 trailing, EOD 15:43/15:47, impulse & context filters
        ("SV2_7m_0930_imp08_K2_1547", dict(bar_start_et=570, bar_len_min=7, min_impulse_atr=0.08, ctx_mode="K2", eod_min_et=947)),
        ("SV2_7m_0932_imp08_K2_1547", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.08, ctx_mode="K2", eod_min_et=947)),
        ("SV2_7m_0932_imp12_K2_1543", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.12, ctx_mode="K2", eod_min_et=943)),
        ("SV2_7m_0932_imp08_K2_k3s15_1547", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.08, ctx_mode="K2", size_k3=1.5, eod_min_et=947)),
        ("SV2_7m_0932_imp08_NONE_1547", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.08, ctx_mode="NONE", eod_min_et=947)),
        ("SV2_7m_0932_imp12_NONE_1547", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.12, ctx_mode="NONE", eod_min_et=947)),
        ("SV2_7m_0932_imp15_NONE_1547", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.15, ctx_mode="NONE", eod_min_et=947)),
        ("SV2_7m_0932_imp18_NONE_1547", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.18, ctx_mode="NONE", eod_min_et=947)),
        # 11m opening bar
        ("SV2_11m_0930_imp08_K2_1547", dict(bar_start_et=570, bar_len_min=11, min_impulse_atr=0.08, ctx_mode="K2", eod_min_et=947)),
        ("SV2_11m_0932_imp08_K2_1547", dict(bar_start_et=572, bar_len_min=11, min_impulse_atr=0.08, ctx_mode="K2", eod_min_et=947)),
        ("SV2_11m_0932_imp08_K2_k3s15_1547", dict(bar_start_et=572, bar_len_min=11, min_impulse_atr=0.08, ctx_mode="K2", size_k3=1.5, eod_min_et=947)),
        ("SV2_11m_0932_imp12_K2_1543", dict(bar_start_et=572, bar_len_min=11, min_impulse_atr=0.12, ctx_mode="K2", eod_min_et=943)),
        ("SV2_11m_0932_imp12_NONE_1547", dict(bar_start_et=572, bar_len_min=11, min_impulse_atr=0.12, ctx_mode="NONE", eod_min_et=947)),
        ("SV2_11m_0932_imp15_NONE_1547", dict(bar_start_et=572, bar_len_min=11, min_impulse_atr=0.15, ctx_mode="NONE", eod_min_et=947)),
        ("SV2_11m_0932_imp18_NONE_1547", dict(bar_start_et=572, bar_len_min=11, min_impulse_atr=0.18, ctx_mode="NONE", eod_min_et=947)),
        # 2-bar RTH VWAP exit variants (breaks minute Jaccard & corr!)
        ("SV2_7m_0932_imp08_K2_VW2_1547", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.08, ctx_mode="K2", eod_min_et=947, vwap_exit_bars=2, vwap_tf_min=7)),
        ("SV2_7m_0932_imp08_NONE_VW2_1547", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.08, ctx_mode="NONE", eod_min_et=947, vwap_exit_bars=2, vwap_tf_min=7)),
        ("SV2_7m_0932_imp12_NONE_VW2_1547", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.12, ctx_mode="NONE", eod_min_et=947, vwap_exit_bars=2, vwap_tf_min=7)),
        ("SV2_11m_0932_imp08_K2_VW2_1547", dict(bar_start_et=572, bar_len_min=11, min_impulse_atr=0.08, ctx_mode="K2", eod_min_et=947, vwap_exit_bars=2, vwap_tf_min=11)),
        ("SV2_11m_0932_imp12_NONE_VW2_1547", dict(bar_start_et=572, bar_len_min=11, min_impulse_atr=0.12, ctx_mode="NONE", eod_min_et=947, vwap_exit_bars=2, vwap_tf_min=11)),
        ("SV2_7m_0932_imp00_K2_VW2_1547", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.00, ctx_mode="K2", eod_min_et=947, vwap_exit_bars=2, vwap_tf_min=7)),
        ("SV2_7m_0932_imp00_K2_1547", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.00, ctx_mode="K2", eod_min_et=947)),
        ("SV2_7m_0932_imp00_K2_k3s15_1547", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.00, ctx_mode="K2", size_k3=1.5, eod_min_et=947)),
        ("SV2_7m_0932_imp00_K2_VW2_k3s15", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.00, ctx_mode="K2", size_k3=1.5, eod_min_et=947, vwap_exit_bars=2, vwap_tf_min=7)),
        ("SV2_11m_0932_imp00_K2_1547", dict(bar_start_et=572, bar_len_min=11, min_impulse_atr=0.00, ctx_mode="K2", eod_min_et=947)),
        ("SV2_11m_0932_imp00_K2_k3s15_1547", dict(bar_start_et=572, bar_len_min=11, min_impulse_atr=0.00, ctx_mode="K2", size_k3=1.5, eod_min_et=947)),
        ("SV2_11m_0932_imp00_K2_VW2_1547", dict(bar_start_et=572, bar_len_min=11, min_impulse_atr=0.00, ctx_mode="K2", eod_min_et=947, vwap_exit_bars=2, vwap_tf_min=11)),
        # Smaller risk stop & night alignment & body conviction
        ("SV2_7m_0932_imp08_K2_sl35_1547", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.08, ctx_mode="K2", sl_atr_mult=0.35, eod_min_et=947)),
        ("SV2_11m_0932_imp08_K2_sl35_1547", dict(bar_start_et=572, bar_len_min=11, min_impulse_atr=0.08, ctx_mode="K2", sl_atr_mult=0.35, eod_min_et=947)),
        ("SV2_7m_0932_imp08_B_1547", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.08, ctx_mode="B_ONLY", eod_min_et=947)),
        ("SV2_7m_0932_imp08_AB_1547", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.08, ctx_mode="AB_ONLY", eod_min_et=947)),
        ("SV2_7m_0932_imp08_A_1547", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.08, ctx_mode="A_ONLY", eod_min_et=947)),
        ("SV2_11m_0932_imp08_B_1547", dict(bar_start_et=572, bar_len_min=11, min_impulse_atr=0.08, ctx_mode="B_ONLY", eod_min_et=947)),
        ("SV2_7m_0932_imp08_K2AN_1547", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.08, ctx_mode="K2_ALIGN_NOCHE", eod_min_et=947)),
        ("SV2_11m_0932_imp08_K2AN_1547", dict(bar_start_et=572, bar_len_min=11, min_impulse_atr=0.08, ctx_mode="K2_ALIGN_NOCHE", eod_min_et=947)),
        ("SV2_7m_0932_imp08_NONE_b60_1547", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.08, ctx_mode="NONE", min_body_pct=0.60, eod_min_et=947)),
        ("SV2_7m_0932_imp08_NONE_vw_1547", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.08, ctx_mode="NONE", require_vwap_side=True, eod_min_et=947)),
        # Pass 2 refinement: fair R normalization (sl_atr_mult=0.25..0.35 matching S_ORIG!)
        ("SV2_11m_0932_imp15_NONE_sl30_1547", dict(bar_start_et=572, bar_len_min=11, min_impulse_atr=0.15, ctx_mode="NONE", sl_atr_mult=0.30, eod_min_et=947)),
        ("SV2_11m_0932_imp15_NONE_sl25_1547", dict(bar_start_et=572, bar_len_min=11, min_impulse_atr=0.15, ctx_mode="NONE", sl_atr_mult=0.25, eod_min_et=947)),
        ("SV2_11m_0932_imp15_NONE_sl35_1547", dict(bar_start_et=572, bar_len_min=11, min_impulse_atr=0.15, ctx_mode="NONE", sl_atr_mult=0.35, eod_min_et=947)),
        ("SV2_11m_0932_imp12_NONE_sl30_1547", dict(bar_start_et=572, bar_len_min=11, min_impulse_atr=0.12, ctx_mode="NONE", sl_atr_mult=0.30, eod_min_et=947)),
        ("SV2_11m_0932_imp00_K2_sl30_1547", dict(bar_start_et=572, bar_len_min=11, min_impulse_atr=0.00, ctx_mode="K2", sl_atr_mult=0.30, eod_min_et=947)),
        ("SV2_11m_0932_imp00_K2_k3s15_sl30", dict(bar_start_et=572, bar_len_min=11, min_impulse_atr=0.00, ctx_mode="K2", size_k3=1.5, sl_atr_mult=0.30, eod_min_et=947)),
        ("SV2_7m_0932_imp08_K2_VW2_sl30", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.08, ctx_mode="K2", sl_atr_mult=0.30, eod_min_et=947, vwap_exit_bars=2, vwap_tf_min=7)),
        ("SV2_7m_0932_imp08_K2_VW2_k3s15", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.08, ctx_mode="K2", size_k3=1.5, sl_atr_mult=0.45, eod_min_et=947, vwap_exit_bars=2, vwap_tf_min=7)),
        ("SV2_7m_0932_imp00_K2_VW2_sl30", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.00, ctx_mode="K2", sl_atr_mult=0.30, eod_min_et=947, vwap_exit_bars=2, vwap_tf_min=7)),
        ("SV2_7m_0932_imp00_K2_VW2_s15_sl30", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.00, ctx_mode="K2", size_k3=1.5, sl_atr_mult=0.30, eod_min_et=947, vwap_exit_bars=2, vwap_tf_min=7)),
        ("SV2_7m_0932_imp08_K2_VW2_s15_sl30", dict(bar_start_et=572, bar_len_min=7, min_impulse_atr=0.08, ctx_mode="K2", size_k3=1.5, sl_atr_mult=0.30, eod_min_et=947, vwap_exit_bars=2, vwap_tf_min=7)),
        ("SV2_11m_0932_imp15_NONE_VW2_sl30", dict(bar_start_et=572, bar_len_min=11, min_impulse_atr=0.15, ctx_mode="NONE", sl_atr_mult=0.30, eod_min_et=947, vwap_exit_bars=2, vwap_tf_min=11)),
        ("SV2_11m_0933_imp15_NONE_sl35_1543", dict(bar_start_et=573, bar_len_min=11, min_impulse_atr=0.15, ctx_mode="NONE", sl_atr_mult=0.35, eod_min_et=943)),
    ]
    s_dfs: Dict[str, pd.DataFrame] = {"ORIG": s_orig}
    s_params: Dict[str, Dict[str, Any]] = {"ORIG": {"desc": "S_ORIG (M5 p=0, EMA12, EMA120 trail, EOD 15:55)"}}
    for name, kw in s_specs:
        s_dfs[name] = run_s_v2(R, **kw)
        s_params[name] = dict(kw)

    # Clean 2-leg S_V2 ensembles (complementary opening-momentum legs: 7m K2 VW2 + 11m imp15 1547)
    s_ens_specs = [
        ("SV2_ENS_7mK2VW2+11mImp15_10", [("SV2_7m_0932_imp08_K2_VW2_1547", 1.0), ("SV2_11m_0932_imp15_NONE_1547", 1.0)]),
        ("SV2_ENS_7mK2VW2+11mImp15_075", [("SV2_7m_0932_imp08_K2_VW2_1547", 0.75), ("SV2_11m_0932_imp15_NONE_1547", 0.75)]),
        ("SV2_ENS_7mK2VW2s30+11mI15s30_10", [("SV2_7m_0932_imp08_K2_VW2_sl30", 1.0), ("SV2_11m_0932_imp15_NONE_sl30_1547", 1.0)]),
        ("SV2_ENS_7mK2VW2+11mK2_10", [("SV2_7m_0932_imp08_K2_VW2_1547", 1.0), ("SV2_11m_0932_imp00_K2_1547", 1.0)]),
        ("SV2_ENS_7mK2s35+11mImp15_10", [("SV2_7m_0932_imp08_K2_sl35_1547", 1.0), ("SV2_11m_0932_imp15_NONE_1547", 1.0)]),
        ("SV2_ENS_7mI0K2VW2+11mI15_10", [("SV2_7m_0932_imp00_K2_VW2_1547", 1.0), ("SV2_11m_0932_imp15_NONE_1547", 1.0)]),
    ]
    for ename, leg_defs in s_ens_specs:
        s_dfs[ename] = combine_legs([(s_dfs[ln], lw) for ln, lw in leg_defs])
        s_params[ename] = {"ensemble": leg_defs}

    s_grid = [eval_variant(n, s_dfs[n], s_orig, desc_set, roll_ses, WIN_PRIM, R=R, extra=s_params[n]) for n in s_dfs]
    s_best = pick_r2_winner(s_grid, "ORIG", min_ret=120.0, max_corr=0.50, max_jday=0.55, min_ops=150)
    print("      S top 8 (by R2 score):", flush=True)
    for row in sorted([r for r in s_grid if r["name"] != "ORIG"], key=lambda r: (meets_r2_targets(r, 120.0, 10.0, 10.0, 2.0, 0.50, 0.55, 0.55)[1], r["mnq_1x"]["sum_r"]), reverse=True)[:8]:
        sy = row["sync"]
        print(f"        {row['name']:36s} N={row['mnq_1x']['n_ops']:3d} SumR={row['mnq_1x']['sum_r']:+6.1f} ret={str(row['retention_mnq_pct']):>6s}% e={sy['pct_entry_60s']:4.1f}% x={sy['pct_exit_60s']:4.1f}% px={sy['pct_exact_entry_px']:4.1f}% Jm={sy['jaccard_open_min']:.3f} Jd={sy['jaccard_day']:.3f} c={sy['daily_pnl_corr']:+.3f} +1m={row['lat_1m_mnq_1x']['sum_r']:+5.1f}", flush=True)

    # -------------------------------------------------------------------------
    # SAVE RESULTADO.json, RESULTADO.md, DAILY_R.json
    # -------------------------------------------------------------------------
    print("[6/6] Saving RESULTADO.json, RESULTADO.md, and DAILY_R.json...", flush=True)
    def _pack(dfs_map: Dict[str, pd.DataFrame], orig_df: pd.DataFrame, grid_60: List[Dict[str, Any]], best_info: Dict[str, Any]) -> Dict[str, Any]:
        pn = best_info["pick"]["name"]
        return {
            "orig_60m": next(r for r in grid_60 if r["name"] == "ORIG"),
            "pick_60m": best_info["pick"],
            "best_info": best_info,
            "orig_46m": eval_variant("ORIG", orig_df, orig_df, desc_set, roll_ses, WIN_REC, R=R),
            "pick_46m": eval_variant(pn, dfs_map[pn], orig_df, desc_set, roll_ses, WIN_REC, R=R),
            "orig_116m": eval_variant("ORIG", orig_df, orig_df, desc_set, roll_ses, WIN_LONG, R=R),
            "pick_116m": eval_variant(pn, dfs_map[pn], orig_df, desc_set, roll_ses, WIN_LONG, R=R),
            "grid_60m": grid_60,
        }

    v_dfs_with_orig = dict(v_dfs); v_dfs_with_orig["ORIG"] = v_orig
    v25_dfs_with_orig = dict(v_dfs); v25_dfs_with_orig["ORIG"] = v25_orig

    modules_out = {
        "Z": _pack(z_dfs, z_orig, z_grid, z_best),
        "V": _pack(v_dfs_with_orig, v_orig, v_grid, v_best),
        "V25": _pack(v25_dfs_with_orig, v25_orig, v25_grid, v25_best),
        "S": _pack(s_dfs, s_orig, s_grid, s_best),
    }

    for m in ("Z", "V", "V25", "S"):
        p46 = modules_out[m]["pick_46m"]; o46 = modules_out[m]["orig_46m"]
        p116 = modules_out[m]["pick_116m"]; o116 = modules_out[m]["orig_116m"]
        print(f"      PICK {m:3s} = {modules_out[m]['pick_60m']['name']} ({modules_out[m]['best_info']['tier']})", flush=True)
        print(f"        46m:  SumR={p46['mnq_1x']['sum_r']:+6.1f} (vs {o46['mnq_1x']['sum_r']:+5.1f}, ret={p46['retention_mnq_pct']}%) | +1m={p46['lat_1m_mnq_1x']['sum_r']:+5.1f}", flush=True)
        print(f"        116m: SumR={p116['mnq_1x']['sum_r']:+6.1f} (vs {o116['mnq_1x']['sum_r']:+5.1f}, ret={p116['retention_mnq_pct']}%) | +1m={p116['lat_1m_mnq_1x']['sum_r']:+5.1f}", flush=True)

    # Diagnostics (K55/K56/v7)
    n_tot = sum(len(modules_out[m]["grid_60m"]) - 1 for m in modules_out)
    pos_counts = {
        m: f"{sum(1 for r in modules_out[m]['grid_60m'] if r['name'] != 'ORIG' and r['mnq_1x']['sum_r'] > 0)}/{len(modules_out[m]['grid_60m']) - 1}"
        for m in modules_out
    }
    sin_mejor_str = "; ".join(
        f"{m} pick sin mejor mes {modules_out[m]['pick_60m']['mnq_1x']['sin_mejor_mes_r_mes']:+.3f} R/mes"
        for m in ("Z", "V", "V25", "S")
    )
    freq_str = "; ".join(
        f"{m} orig {modules_out[m]['orig_60m']['mnq_1x']['ops_mes']:.1f} -> pick {modules_out[m]['pick_60m']['mnq_1x']['ops_mes']:.1f} ops/mes"
        for m in ("Z", "V", "V25", "S")
    )

    notes = [
        "**Exclusión de `A20`:** excluido del core stack por `-0.1496 R/op` (`-340.3 R`) en `2010–2026 DESC` (Round 1) y falla en `NQ REP` (`fundedsync_post_il_20261122`).",
        "**Regla de huecos DESC (`RANGO_MEDIO_CRUZA_HUECOS_DESC`):** todas las variantes R2 usan `ATR20_seg` (reinicio en huecos `> 5d`), excluyendo los primeros 5 días de cada tramo (warmup). Los `126d/250d` de `V`/contexto no caben dentro de tramos de ~23 días y cruzan tramos por diseño documentado.",
        "**Latencia `+1m`:** estresada en todas las variantes desplazando fills de mercado (entrada y salida TIME/EOD/VWAP) al open de la barra `t + 1 min` dentro de la misma sesión.",
        "**Advertencia de múltiples pruebas:** estudio estrictamente exploratorio en `DESC` (`< 2026-10-01`). Ninguna variante seleccionada está promovida a `REP`/`HOLDOUT` sin pre-registro y forward previo.",
    ]

    payload = {
        "generated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "runtime_sec": round(time.time() - t0, 1),
        "governance": {
            "strict_desc_only": True,
            "max_date_loaded": HASTA_DATA,
            "clock_convention": "data/m1nt8 timestamps mark bar START; close of bar t known at t+1 min (K48)",
            "cost_source": "edgelab.costos",
            "costs_pts": {"MNQ_base": FRIC_MNQ_BASE, "MNQ_adv": FRIC_MNQ_ADV, "NQ_base": FRIC_NQ_BASE, "NQ_adv": FRIC_NQ_ADV},
            "a20_excluded": True,
        },
        "data_info": {
            "n_bars": int(len(M.o)),
            "first_ses": int(M.ses[0]),
            "last_ses": int(M.ses[-1]),
            "n_roll_sessions": len(roll_ses),
            "atr_gap_info": R.atr_gap_info,
        },
        "modules": modules_out,
        "diagnostics": {
            "diagnostico_grilla": (
                f"Grilla estructurada R2 anti-copy ({n_tot} evaluaciones sobre Z_V2, V_V2 vs V/V25, y S_V2; diseño por hipótesis, sin búsqueda ciega); "
                f"fracción positiva MNQ 1x en 2018-2026 DESC: {pos_counts}. Estudio exploratorio en DESC; sin BH ni promoción automática a REP/HOLDOUT."
            ),
            "episodios": f"Media mensual excluyendo el mejor mes (2018-2026 DESC, 60 meses, MNQ 1x): {sin_mejor_str}.",
            "frecuencia": freq_str,
        },
        "notes": notes,
    }

    (OUT_DIR / "RESULTADO.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False, default=float), encoding="utf-8")
    write_markdown(payload)

    # Mandatory DAILY_R.json schema for Step 3 stack combination
    z_pk_n = z_best["pick"]["name"]
    v_pk_n = v_best["pick"]["name"]
    s_pk_n = s_best["pick"]["name"]
    daily_r = {
        "group": "ZVS",
        "modules": {
            "Z_ORIG": build_daily_r_entry(z_orig, modules_out["Z"]["orig_60m"], desc_set, roll_ses),
            "Z_V2": build_daily_r_entry(z_dfs[z_pk_n], modules_out["Z"]["pick_60m"], desc_set, roll_ses),
            "V_ORIG": build_daily_r_entry(v_orig, modules_out["V"]["orig_60m"], desc_set, roll_ses),
            "V25_ORIG": build_daily_r_entry(v25_orig, modules_out["V25"]["orig_60m"], desc_set, roll_ses),
            "V_V2": build_daily_r_entry(v_dfs[v_pk_n], modules_out["V"]["pick_60m"], desc_set, roll_ses),
            "S_ORIG": build_daily_r_entry(s_orig, modules_out["S"]["orig_60m"], desc_set, roll_ses),
            "S_V2": build_daily_r_entry(s_dfs[s_pk_n], modules_out["S"]["pick_60m"], desc_set, roll_ses),
        },
    }
    (OUT_DIR / "DAILY_R.json").write_text(json.dumps(daily_r, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    dr_size = (OUT_DIR / "DAILY_R.json").stat().st_size / 1e6
    print(f"DONE in {time.time() - t0:.1f}s | DAILY_R.json = {dr_size:.2f} MB | Z={z_pk_n} V={v_pk_n} S={s_pk_n}", flush=True)


if __name__ == "__main__":
    main()
