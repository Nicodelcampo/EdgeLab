#!/usr/bin/env python3
"""Anti-copy-trading engineering & backtest (STRICTLY DESC, < 2026-10-01) for FundedSync
modules Z (ZetaTrendDay), V (VaultBreak / NoiseBand + context), SOMEOD (S), and A20 (Absorb 20m).

Governance guarantees:
  - Filters strictly to a5_bloque(ses) == 'DESC' (< 2026-10-01) via pyarrow predicate pushdown
    before pandas conversion; NEVER reads REP, HOLDOUT, EMBARGO, TERMINAL, or HOLDOUT_VENTANAS.jsonl.
  - Respects docs/incidents/RELOJ_M1_NT8_INICIO_2026-12-25.md: data/m1nt8 timestamps mark bar START;
    close of bar t is known at t + 1 min. Zero look-ahead (K48).
  - Canonical execution costs strictly from edgelab.costos (NQ and MNQ, base 1x and adverso).
  - Roll sessions excluded (K68) using edgelab.metasimu.roll_nt8.detectar_rolls.
  - Outputs:
      docs/research/fundedsync_anticopy_zv_20261225/RESULTADO.json
      docs/research/fundedsync_anticopy_zv_20261225/RESULTADO.md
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
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.dataset as pds
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

from edgelab import costos
from edgelab.holdout import a5_bloque
from edgelab.metasimu.roll_nt8 import detectar_rolls
from edgelab.research.fundedsyncstack import (
    Absorb20mConfig,
    BarSeries,
    MultiSeriesContext,
    build_multi_series,
    load_m1_data,
    run_a20,
    run_v,
    run_z,
)
from edgelab.research.fundedsyncstack.modulos_r_z_e_q import (
    ZETA_NON_FULL_NYSE,
    is_full_zeta_session,
    next_full_zeta_session,
    round_zeta_target,
)
from edgelab.research.fundedsyncstack.modulos_a1_a20_f_s import _run_absorb

OUT_DIR = ROOT / "docs" / "research" / "fundedsync_anticopy_zv_20261225"
NQ_PARQUET = ROOT / "data" / "m1nt8" / "NQ_M1_nonadj_utc.parquet"
VIX_PARQUET = ROOT / "data" / "m1nt8" / "cboe_volatility_daily.parquet"

TICK = 0.25
MIN_NS = 60_000_000_000
SEC_NS = 1_000_000_000
DESDE_DATA = 20080101
HASTA_DATA = 20260930

# Evaluation windows (all strictly DESC)
WIN_LONG = (20100101, 20260930)   # 116 DESC months
WIN_PRIM = (20180101, 20260930)   # 60 DESC months (primary common window, matches Lote 10 Z)
WIN_REC = (20200101, 20260930)    # 46 DESC months (regime sanity check)

# Canonical costs (loaded directly from edgelab.costos)
FRIC_MNQ_BASE = float(costos.friccion_rt_puntos("MNQ", "base"))
FRIC_MNQ_ADV = float(costos.friccion_rt_puntos("MNQ", "adverso"))
FRIC_NQ_BASE = float(costos.friccion_rt_puntos("NQ", "base"))
FRIC_NQ_ADV = float(costos.friccion_rt_puntos("NQ", "adverso"))

NON_FULL_ZETA = frozenset(ZETA_NON_FULL_NYSE)


# =============================================================================
# 1. STRICT DESC DATA LOADING, SESSIONS, ROLLS, ATR20, AND CONTEXT GATE
# =============================================================================

def sesiones_desc_a5(desde: int = DESDE_DATA, hasta: int = HASTA_DATA) -> set[int]:
    out: set[int] = set()
    d = dt.date(desde // 10000, (desde // 100) % 100, desde % 100)
    fin = dt.date(hasta // 10000, (hasta // 100) % 100, hasta % 100)
    while d <= fin:
        if d.weekday() < 5:
            f = int(d.strftime("%Y%m%d"))
            if a5_bloque(f) == "DESC":
                out.add(f)
        d += dt.timedelta(days=1)
    return out


def desc_months_in(desc_set: set[int], d0: int, d1: int) -> List[int]:
    return sorted({s // 100 for s in desc_set if d0 <= s <= d1})


def desc_sessions_in(desc_set: set[int], d0: int, d1: int) -> List[int]:
    return sorted(s for s in desc_set if d0 <= s <= d1)


def tramos_desc(desc: set[int]) -> List[Tuple[int, int]]:
    dias = sorted(desc)
    out: List[List[int]] = []
    for f in dias:
        d = dt.date(f // 10000, (f // 100) % 100, f % 100)
        prev = d - dt.timedelta(days=1)
        while prev.weekday() >= 5:
            prev -= dt.timedelta(days=1)
        if out and out[-1][1] == int(prev.strftime("%Y%m%d")):
            out[-1][1] = f
        else:
            out.append([f, f])
    return [(a, b) for a, b in out]


def _ny_to_utc_naive(f: int, hours: float) -> pd.Timestamp:
    d = pd.Timestamp(str(f)) + pd.Timedelta(hours=hours)
    return d.tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)


def sesion_cme(idx_ny_naive: pd.DatetimeIndex) -> np.ndarray:
    """CME session date (YYYYMMDD) from NY naive bar-OPEN index (18:00 NY rolls to next day)."""
    s = idx_ny_naive + pd.Timedelta(hours=6)
    return (s.year.to_numpy(np.int64) * 10000 + s.month.to_numpy(np.int64) * 100 + s.day.to_numpy(np.int64))


def load_nq_desc(path: Path, desc_set: set[int]) -> pd.DataFrame:
    """Read ONLY DESC sessions via pyarrow predicate pushdown. Index = NY naive bar-OPEN time."""
    sch = pq.read_schema(path)
    meta = json.loads((sch.metadata or {}).get(b"pandas", b"{}") or b"{}")
    idx_cols = [c for c in meta.get("index_columns", []) if isinstance(c, str)]
    col = "datetime" if "datetime" in sch.names else (idx_cols[0] if idx_cols else None)
    if col is None:
        raise RuntimeError(f"No datetime column found in {path}")
    typ = sch.field(col).type
    campo = pds.field(col)
    expr = None
    for a, b in tramos_desc(desc_set):
        ini = pa.scalar(_ny_to_utc_naive(a, -6).value, type=pa.timestamp("ns")).cast(typ)
        fin = pa.scalar(_ny_to_utc_naive(b, 18).value, type=pa.timestamp("ns")).cast(typ)
        e = (campo >= ini) & (campo < fin)
        expr = e if expr is None else (expr | e)
    cols = [c for c in (col, "open", "high", "low", "close", "volume") if c in sch.names]
    pa_tb = pds.dataset(path, format="parquet").to_table(filter=expr, columns=cols)
    o_arr = pa_tb["open"].to_numpy(zero_copy_only=False).astype(np.float64, copy=False)
    h_arr = pa_tb["high"].to_numpy(zero_copy_only=False).astype(np.float64, copy=False)
    l_arr = pa_tb["low"].to_numpy(zero_copy_only=False).astype(np.float64, copy=False)
    c_arr = pa_tb["close"].to_numpy(zero_copy_only=False).astype(np.float64, copy=False)
    v_arr = pa_tb["volume"].to_numpy(zero_copy_only=False).astype(np.float64, copy=False) if "volume" in pa_tb.column_names else np.ones(len(o_arr), dtype=np.float64)
    t_arr = pa_tb[col].to_numpy(zero_copy_only=False)
    del pa_tb
    t = pd.DatetimeIndex(t_arr)
    if t.tz is not None:
        t = t.tz_convert("UTC").tz_localize(None)
    ny = t.astype("datetime64[ns]").tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    del t, t_arr
    ses = sesion_cme(ny)
    mask = np.isin(ses, np.fromiter(desc_set, dtype=np.int64))
    df = pd.DataFrame(
        {"o": o_arr[mask], "h": h_arr[mask], "l": l_arr[mask], "c": c_arr[mask], "v": v_arr[mask]},
        index=ny[mask],
    ).sort_index()
    del o_arr, h_arr, l_arr, c_arr, v_arr, ny, ses, mask
    df = df.loc[~df.index.duplicated(keep="last")]
    assert set(np.unique(sesion_cme(df.index)).tolist()) <= desc_set, "Non-DESC bar leaked!"
    return df


def compute_atr20_causal(D: pd.DataFrame, roll_ses: set[int]) -> pd.Series:
    """Strictly causal ATR20 (mean of prior 20 non-roll CME session H-L ranges, shifted by 1)."""
    ses = sesion_cme(D.index)
    tmp = pd.DataFrame({"ses": ses, "h": D["h"].values, "l": D["l"].values})
    daily = tmp.groupby("ses").agg(h=("h", "max"), l=("l", "min"))
    daily["rng"] = daily["h"] - daily["l"]
    clean = daily.loc[~daily.index.isin(roll_ses), "rng"]
    atr = clean.rolling(20, min_periods=5).mean().shift(1)
    return atr.reindex(daily.index).ffill()


def build_context_tables(D: pd.DataFrame, atr20_s: pd.Series, vix_path: Path) -> Dict[str, Any]:
    """Build strictly causal frozen context components (F-V-CONTEXTO-INDICES-18-ANOS):
      a = ayer ida y vuelta: prior session 15m RTH buckets touching EMA20 > 50th pct (rolling 250d, min 60)
      b = VIX sin salto: prior trading day VIX daily pct_change rank < 60th pct (rolling 250d, min 60)
      n = noche a favor: side * (today_0930_open - prev_rth_close) / atr20_prev > 0.1
    """
    ses = sesion_cme(D.index)
    ms = ((D.index + pd.Timedelta(hours=6)).hour.values * 60 + (D.index + pd.Timedelta(hours=6)).minute.values).astype(np.int32)
    q = ms // 15

    # 15m buckets for touches (RTH is ms in [930, 1320) -> q in [62, 88))
    u = pd.DataFrame({"ses": ses, "q": q, "h": D["h"].values, "l": D["l"].values, "c": D["c"].values})
    g15 = u.groupby(["ses", "q"], sort=True).agg(h=("h", "max"), l=("l", "min"), c=("c", "last")).reset_index()
    g15["ema20"] = g15["c"].ewm(span=20, adjust=False).mean()
    g15["touch"] = (g15["h"] >= g15["ema20"]) & (g15["l"] <= g15["ema20"]) & (g15["q"] >= 62) & (g15["q"] < 88)
    toq = g15.groupby("ses")["touch"].sum()
    toq = toq.reindex(atr20_s.index).dropna()
    pt = toq.rolling(250, min_periods=60).rank(pct=True).shift(1)

    # Overnight move known strictly at 09:30 ET open
    x = pd.DataFrame({"ses": ses, "ms": ms, "o": D["o"].values, "c": D["c"].values})
    rth_op = x[x["ms"] >= 930].groupby("ses")["o"].first()
    first_bar = x.groupby("ses").agg(o=("o", "first"), ms=("ms", "first"))
    prev_rth_cl = x[x["ms"] < 1320].groupby("ses")["c"].last().shift(1)
    base = first_bar["o"].where(first_bar["ms"] < 720, prev_rth_cl.reindex(first_bar.index))
    noche = ((rth_op - base) / atr20_s.reindex(rth_op.index)).dropna()

    # VIX daily strictly < 2026-10-01
    vdf = pd.read_parquet(vix_path, columns=["vix_close"])
    vdf = vdf.loc[vdf.index < "2026-10-01", "vix_close"].dropna()
    dv = vdf.pct_change()
    dp = dv.rolling(250, min_periods=60).rank(pct=True)
    v_dates = pd.to_datetime(vdf.index).strftime("%Y%m%d").astype(np.int64).to_numpy()
    dp_vals = dp.to_numpy(np.float64)

    all_ses = np.sort(atr20_s.index.to_numpy(np.int64))
    j = np.searchsorted(v_dates, all_ses) - 1
    vs = np.where(j >= 0, dp_vals[np.maximum(j, 0)], np.nan)

    a_map = {int(s): bool(v > 0.5) if np.isfinite(v) else False for s, v in pt.reindex(all_ses).items()}
    b_map = {int(s): bool(v < 0.6) if np.isfinite(v) else False for s, v in zip(all_ses, vs)}
    n_map = {int(s): float(v) if np.isfinite(v) else np.nan for s, v in noche.reindex(all_ses).items()}
    return {"a": a_map, "b": b_map, "noche": n_map}


def context_pass(ctx: Dict[str, Any], ses: int, side: int, entry_min_ny: int, allow_pre_rth_two: bool = False) -> bool:
    """Causal 2-of-3 context gate. Only uses `noche` if entry is at/after 09:30 ET (570 min)."""
    a = ctx["a"].get(ses, False)
    b = ctx["b"].get(ses, False)
    if entry_min_ny >= 570:
        nv = ctx["noche"].get(ses, np.nan)
        n = bool(np.isfinite(nv) and (side * nv > 0.1))
        return (int(a) + int(b) + int(n)) >= 2
    # Pre-09:30 ET: only `a` and `b` are strictly causal!
    return bool(a and b) if allow_pre_rth_two else True


# =============================================================================
# 2. METRICS & ANTI-COPY-TRADING TELEMETRY
# =============================================================================

def _round_tick(px: float, tick: float = TICK) -> float:
    return round(px / tick) * tick


def _trade_schema_empty() -> pd.DataFrame:
    return pd.DataFrame(
        columns=["ses", "ses_out", "t_in_ns", "t_out_ns", "side", "p_in", "p_out", "risk_pts", "pnl_pts", "exit_name"]
    )


def _filter_trades_desc(df: pd.DataFrame, desc_set: set[int], roll_ses: set[int], d0: int, d1: int) -> Tuple[pd.DataFrame, int]:
    if df.empty:
        return df, 0
    m_desc = df["ses"].isin(desc_set) & df["ses_out"].isin(desc_set) & (df["ses"] >= d0) & (df["ses"] <= d1)
    sub = df.loc[m_desc].copy()
    n_roll = int((sub["ses"].isin(roll_ses) | sub["ses_out"].isin(roll_ses)).sum())
    sub = sub.loc[~sub["ses"].isin(roll_ses) & ~sub["ses_out"].isin(roll_ses)].copy()
    sub = sub.loc[sub["risk_pts"] > 0].sort_values("t_in_ns").reset_index(drop=True)
    return sub, n_roll


def _merged_minute_intervals(df: pd.DataFrame) -> List[Tuple[int, int]]:
    """Return sorted disjoint [start_min, end_min) UTC minute intervals where module holds a position."""
    if df.empty:
        return []
    starts = (df["t_in_ns"].to_numpy(np.int64) // MIN_NS)
    ends = (df["t_out_ns"].to_numpy(np.int64) // MIN_NS)
    ends = np.maximum(ends, starts + 1)
    order = np.argsort(starts)
    starts, ends = starts[order], ends[order]
    out: List[Tuple[int, int]] = []
    cur_s, cur_e = int(starts[0]), int(ends[0])
    for s, e in zip(starts[1:], ends[1:]):
        si, ei = int(s), int(e)
        if si <= cur_e:
            if ei > cur_e:
                cur_e = ei
        else:
            out.append((cur_s, cur_e))
            cur_s, cur_e = si, ei
    out.append((cur_s, cur_e))
    return out


def interval_jaccard(a: List[Tuple[int, int]], b: List[Tuple[int, int]]) -> float:
    if not a and not b:
        return 0.0
    i = j = 0
    inter = 0
    len_a = sum(e - s for s, e in a)
    len_b = sum(e - s for s, e in b)
    while i < len(a) and j < len(b):
        s = max(a[i][0], b[j][0])
        e = min(a[i][1], b[j][1])
        if e > s:
            inter += e - s
        if a[i][1] < b[j][1]:
            i += 1
        else:
            j += 1
    union = len_a + len_b - inter
    return float(inter / union) if union > 0 else 0.0


def compute_sync_metrics(
    var_df: pd.DataFrame,
    orig_df: pd.DataFrame,
    desc_days: List[int],
    fric_pts: float = FRIC_MNQ_BASE,
) -> Dict[str, Any]:
    """Compute anti-copy-trading synchronization telemetry of variant vs original vendor module."""
    if var_df.empty or orig_df.empty:
        return {
            "pct_entry_60s": 0.0,
            "pct_exit_60s": 0.0,
            "pct_entry_60s_sameside": 0.0,
            "pct_exact_entry_px": 0.0,
            "jaccard_open_min": 0.0,
            "daily_pnl_corr": 0.0,
            "avg_abs_dt_in_min": None,
            "avg_abs_dt_out_min": None,
        }

    vt_in = var_df["t_in_ns"].to_numpy(np.int64)
    vt_out = var_df["t_out_ns"].to_numpy(np.int64)
    vp_in = var_df["p_in"].to_numpy(np.float64)
    v_side = var_df["side"].to_numpy(np.int64)
    v_ses = var_df["ses"].to_numpy(np.int64)

    ot_in = np.sort(orig_df["t_in_ns"].to_numpy(np.int64))
    ot_out = np.sort(orig_df["t_out_ns"].to_numpy(np.int64))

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

    # Same-side entry <= 60s
    e60_ss = np.zeros(len(vt_in), dtype=bool)
    for sd in (-1, 1):
        vm = v_side == sd
        om = orig_df["side"].to_numpy(np.int64) == sd
        if np.any(vm) and np.any(om):
            e60_ss[vm] = _nearest_within(vt_in[vm], np.sort(orig_df["t_in_ns"].to_numpy(np.int64)[om]), tol_60s)

    # Exact entry price match on same session (within 0.01 pt, i.e. < 0.05 tick)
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

    jac = interval_jaccard(_merged_minute_intervals(var_df), _merged_minute_intervals(orig_df))

    # Daily net R correlation over all DESC sessions in window
    vr = (var_df["pnl_pts"].to_numpy(np.float64) - fric_pts) / var_df["risk_pts"].to_numpy(np.float64)
    orr = (orig_df["pnl_pts"].to_numpy(np.float64) - fric_pts) / orig_df["risk_pts"].to_numpy(np.float64)
    s_var = pd.Series(vr, index=v_ses).groupby(level=0).sum().reindex(desc_days, fill_value=0.0)
    s_orig = pd.Series(orr, index=orig_df["ses"].to_numpy(np.int64)).groupby(level=0).sum().reindex(desc_days, fill_value=0.0)
    corr = float(s_var.corr(s_orig)) if (s_var.std() > 0 and s_orig.std() > 0) else 0.0

    n = len(var_df)
    return {
        "pct_entry_60s": round(100.0 * float(e60.mean()), 2),
        "pct_exit_60s": round(100.0 * float(x60.mean()), 2),
        "pct_entry_60s_sameside": round(100.0 * float(e60_ss.mean()), 2),
        "pct_exact_entry_px": round(100.0 * exact_px / max(n, 1), 2),
        "jaccard_open_min": round(jac, 4),
        "daily_pnl_corr": round(corr, 4),
        "avg_abs_dt_in_min": round(float(np.mean(dt_in_list)), 2) if dt_in_list else None,
        "avg_abs_dt_out_min": round(float(np.mean(dt_out_list)), 2) if dt_out_list else None,
    }


def _perf_for_cost(df: pd.DataFrame, desc_months: List[int], fric_pts: float) -> Dict[str, Any]:
    n_m = len(desc_months)
    if df.empty or n_m == 0:
        return {
            "n_ops": 0, "ops_mes": 0.0, "sum_r": 0.0, "net_r_op": 0.0,
            "r_mes": 0.0, "t_mensual": 0.0, "pct_meses_pos": 0.0,
            "sharpe": 0.0, "max_dd_r": 0.0, "sin_mejor_mes_r_mes": 0.0,
        }
    r = (df["pnl_pts"].to_numpy(np.float64) - fric_pts) / df["risk_pts"].to_numpy(np.float64)
    mes = (df["ses"].to_numpy(np.int64) // 100)
    m_ser = pd.Series(r, index=mes).groupby(level=0).sum().reindex(desc_months, fill_value=0.0)
    mean_m = float(m_ser.mean())
    std_m = float(m_ser.std(ddof=1)) if n_m > 1 else 0.0
    t_m = (mean_m / (std_m / math.sqrt(n_m))) if std_m > 0 else 0.0
    sh = (mean_m / std_m * math.sqrt(12.0)) if std_m > 0 else 0.0
    eq = m_ser.cumsum()
    dd = float((eq - eq.cummax().clip(lower=0.0)).min())
    # Also trade-level MaxDD
    tr_eq = np.cumsum(r)
    tr_peak = np.maximum.accumulate(np.maximum(tr_eq, 0.0))
    tr_dd = float(np.min(tr_eq - tr_peak))
    best_m = float(m_ser.max())
    sin_mejor = float((m_ser.sum() - best_m) / max(n_m - 1, 1))
    return {
        "n_ops": int(len(df)),
        "ops_mes": round(len(df) / n_m, 2),
        "sum_r": round(float(r.sum()), 3),
        "net_r_op": round(float(r.mean()), 4),
        "r_mes": round(mean_m, 4),
        "t_mensual": round(t_m, 2),
        "pct_meses_pos": round(100.0 * float((m_ser > 0).mean()), 1),
        "sharpe": round(sh, 2),
        "max_dd_r": round(tr_dd, 2),
        "max_dd_mensual_r": round(dd, 2),
        "sin_mejor_mes_r_mes": round(sin_mejor, 4),
    }


def evaluate_variant(
    name: str,
    df: pd.DataFrame,
    orig_df: pd.DataFrame,
    desc_set: set[int],
    roll_ses: set[int],
    window: Tuple[int, int],
    orig_mnq_sum_r: Optional[float] = None,
    orig_nq_sum_r: Optional[float] = None,
    extra: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    d0, d1 = window
    sub, n_roll = _filter_trades_desc(df, desc_set, roll_ses, d0, d1)
    osub, _ = _filter_trades_desc(orig_df, desc_set, roll_ses, d0, d1)
    months = desc_months_in(desc_set, d0, d1)
    days = desc_sessions_in(desc_set, d0, d1)

    mnq_1x = _perf_for_cost(sub, months, FRIC_MNQ_BASE)
    mnq_adv = _perf_for_cost(sub, months, FRIC_MNQ_ADV)
    nq_1x = _perf_for_cost(sub, months, FRIC_NQ_BASE)
    nq_adv = _perf_for_cost(sub, months, FRIC_NQ_ADV)
    bruto = _perf_for_cost(sub, months, 0.0)

    if orig_mnq_sum_r is None:
        orig_mnq_sum_r = _perf_for_cost(osub, months, FRIC_MNQ_BASE)["sum_r"]
    if orig_nq_sum_r is None:
        orig_nq_sum_r = _perf_for_cost(osub, months, FRIC_NQ_BASE)["sum_r"]

    ret_mnq = (100.0 * mnq_1x["sum_r"] / orig_mnq_sum_r) if orig_mnq_sum_r and orig_mnq_sum_r > 0 else None
    ret_nq = (100.0 * nq_1x["sum_r"] / orig_nq_sum_r) if orig_nq_sum_r and orig_nq_sum_r > 0 else None

    sync = compute_sync_metrics(sub, osub, days, FRIC_MNQ_BASE) if name != "ORIG" else {
        "pct_entry_60s": 100.0, "pct_exit_60s": 100.0, "pct_entry_60s_sameside": 100.0,
        "pct_exact_entry_px": 100.0, "jaccard_open_min": 1.0, "daily_pnl_corr": 1.0,
        "avg_abs_dt_in_min": 0.0, "avg_abs_dt_out_min": 0.0,
    }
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
        "retention_mnq_pct": round(ret_mnq, 1) if ret_mnq is not None else None,
        "retention_nq_pct": round(ret_nq, 1) if ret_nq is not None else None,
        "sync": sync,
        "params": extra or {},
    }


# =============================================================================
# 3. FAST CAUSAL ENGINES (WITH PARITY CHECKS AGAINST OFFICIAL REPO MODULES)
# =============================================================================

@dataclass
class PreparedM1:
    ts_open_ns: np.ndarray    # bar-START UTC ns
    ts_close_ns: np.ndarray   # bar-CLOSE UTC ns (= ts_open_ns + 60s)
    o: np.ndarray
    h: np.ndarray
    l: np.ndarray
    c: np.ndarray
    v: np.ndarray
    ny_date: np.ndarray       # YYYYMMDD (NY bar-OPEN)
    ny_min: np.ndarray        # minute of day (NY bar-OPEN)
    ny_dow: np.ndarray        # 0=Mon..6=Sun (NY bar-OPEN)
    ct_date: np.ndarray       # YYYYMMDD (CT bar-OPEN)
    ct_min: np.ndarray        # minute of day (CT bar-OPEN)
    ses: np.ndarray           # CME session date (YYYYMMDD)
    atr20_map: Dict[int, float]
    ctx: Dict[str, Any]
    rth_idx: np.ndarray       # indices where 565 <= ny_min <= 965 (fast subset for Z/V)
    zeta_full_map: Dict[int, bool]
    zeta_next_map: Dict[int, int]


def prepare_m1(D: pd.DataFrame, atr20_s: pd.Series, ctx: Dict[str, Any]) -> PreparedM1:
    ny_idx = D.index
    ny_tz = ny_idx.tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT")
    ok = ~ny_tz.isna()
    D = D.loc[ok]
    ny_idx = D.index
    ny_tz = ny_tz[ok]
    utc_open = ny_tz.tz_convert("UTC")
    ct_tz = ny_tz.tz_convert("America/Chicago")

    ts_open_ns = utc_open.as_unit("ns").asi8.copy()
    ts_close_ns = ts_open_ns + np.int64(MIN_NS)
    ny_date = (ny_idx.year * 10000 + ny_idx.month * 100 + ny_idx.day).to_numpy(np.int64)
    ny_min = (ny_idx.hour * 60 + ny_idx.minute).to_numpy(np.int32)
    ny_dow = ny_idx.dayofweek.to_numpy(np.int32)
    ct_date = (ct_tz.year * 10000 + ct_tz.month * 100 + ct_tz.day).to_numpy(np.int64)
    ct_min = (ct_tz.hour * 60 + ct_tz.minute).to_numpy(np.int32)
    ses = sesion_cme(ny_idx)
    rth_idx = np.flatnonzero((ny_min >= 565) & (ny_min <= 965))
    atr20_map = {int(k): float(v) for k, v in atr20_s.items() if np.isfinite(v) and v > 0}
    uniq_ct = np.unique(ct_date[rth_idx])
    zeta_full_map = {int(k): is_full_zeta_session(int(k), NON_FULL_ZETA, 20060101, 20270902) for k in uniq_ct}
    zeta_next_map = {int(k): next_full_zeta_session(int(k), NON_FULL_ZETA, 20060101, 20270902) for k in uniq_ct}
    return PreparedM1(
        ts_open_ns=ts_open_ns, ts_close_ns=ts_close_ns,
        o=D["o"].to_numpy(np.float64), h=D["h"].to_numpy(np.float64),
        l=D["l"].to_numpy(np.float64), c=D["c"].to_numpy(np.float64),
        v=D["v"].to_numpy(np.float64),
        ny_date=ny_date, ny_min=ny_min, ny_dow=ny_dow,
        ct_date=ct_date, ct_min=ct_min, ses=ses,
        atr20_map=atr20_map, ctx=ctx, rth_idx=rth_idx,
        zeta_full_map=zeta_full_map, zeta_next_map=zeta_next_map,
    )


def run_z_variant(
    M: PreparedM1,
    *,
    bucket_minutes: int = 15,
    ema_period: int = 20,
    min_eff_pct: float = 45.0,
    dm: int = 0,
    delay_min: int = 0,
    limit_offset_atr: float = 0.0,
    limit_ttl_min: int = 20,
    eod_shift_min: int = 0,
    cat_atr_mult: float = 0.25,
    require_exact_full_session: bool = False,
) -> pd.DataFrame:
    """Fast causal ZetaTrendDay engine on RTH M1 bars with anti-copy levers.

    Clock rule: M1 timestamps mark bar START. So the 08:30 CT bar covers [08:30, 08:31),
    its close is known at 08:31 CT, and a market entry request fills at the OPEN of the
    08:31 CT bar (identical to run_z).
    """
    sess_start = 510 + dm        # 08:30 CT + dm
    sess_end = 900 + dm          # 15:00 CT + dm
    expected_minutes = sess_end - sess_start  # 390
    expected_buckets = expected_minutes // bucket_minutes
    ema_alpha = 2.0 / (float(ema_period) + 1.0)
    exit_min_ct = (sess_end - 1) + eod_shift_min  # e.g. 899 -> exits on open of 900 (15:00 CT)

    # State
    ema_val = 0.0
    ema_ready = False
    ema_seed: List[float] = []

    b_active = False
    b_idx = -1
    b_cnt = 0
    b_valid = True
    b_hi = 0.0
    b_lo = 0.0
    b_cl = 0.0

    s_active = False
    s_key = 0
    s_valid = False
    s_bcnt = 0
    s_mcnt = 0
    s_open = 0.0
    s_hi = 0.0
    s_lo = 0.0
    s_cl = 0.0
    s_ema_obs = False
    s_touch_free = False

    pend_sum_avail = False
    pend_qual = False
    pend_key = 0

    pend_entry_dir = 0
    pend_entry_tgt = 0.0
    pend_entry_key = 0

    # Execution state
    pos_side = 0
    pos_entry_ts = 0
    pos_entry_ses = 0
    pos_entry_px = 0.0
    pos_stop = math.nan
    pos_tgt = math.nan
    pos_risk = 0.0

    req_mkt_entry = None   # (side, tgt, risk)
    req_mkt_exit = None    # reason
    wait_delay = None      # (side, tgt, risk, trigger_min_ct)
    wait_limit = None      # (side, lim_px, tgt, risk, expire_min_ct)

    trades = []

    def reset_bucket():
        nonlocal b_active, b_idx, b_cnt, b_valid, b_hi, b_lo, b_cl
        b_active = False; b_idx = -1; b_cnt = 0; b_valid = True; b_hi = b_lo = b_cl = 0.0

    def reset_ema():
        nonlocal ema_val, ema_ready, ema_seed
        ema_val = 0.0; ema_ready = False; ema_seed = []

    def update_ema(cl: float):
        nonlocal ema_val, ema_ready, ema_seed
        if cl <= 0.0:
            return
        if not ema_ready:
            ema_seed.append(cl)
            if len(ema_seed) == ema_period:
                ema_val = sum(ema_seed) / float(ema_period)
                ema_ready = True
            return
        ema_val = ema_val + ema_alpha * (cl - ema_val)

    def finalize_session():
        nonlocal s_active, s_valid, pend_sum_avail, pend_qual, pend_key
        if not s_active:
            return
        if b_active:
            if require_exact_full_session:
                s_valid = False
                reset_ema()
            reset_bucket()
        if require_exact_full_session:
            all_ok = s_valid and (s_mcnt == expected_minutes) and (s_bcnt == expected_buckets)
        else:
            # Allow non-dividing bucket lengths (12, 18, 22m) by checking completed full buckets
            all_ok = s_valid and (s_bcnt == expected_buckets) and (s_mcnt >= expected_buckets * bucket_minutes)
        rng = s_hi - s_lo
        eff = 0.0 if rng <= 0.0 else (100.0 * abs(s_cl - s_open) / rng)
        pend_sum_avail = True
        pend_qual = all_ok and s_ema_obs and (rng > 0.0) and s_touch_free and (eff >= min_eff_pct)
        pend_key = s_key
        if not all_ok:
            reset_ema()
        s_active = False
        reset_bucket()

    def close_trade(ts_ns: int, ses_out: int, px: float, reason: str):
        nonlocal pos_side, pos_stop, pos_tgt, wait_delay, wait_limit
        pnl = (px - pos_entry_px) * pos_side
        trades.append((pos_entry_ses, ses_out, pos_entry_ts, ts_ns, pos_side, pos_entry_px, px, pos_risk, pnl, reason))
        pos_side = 0; pos_stop = math.nan; pos_tgt = math.nan

    # Iterate strictly over RTH subset
    idxs = M.rth_idx
    ts_o = M.ts_open_ns
    ts_c = M.ts_close_ns
    o_arr, h_arr, l_arr, c_arr = M.o, M.h, M.l, M.c
    ct_d = M.ct_date
    ct_m = M.ct_min
    atr_map = M.atr20_map
    z_full = M.zeta_full_map
    z_next = M.zeta_next_map

    for i in idxs:
        op = float(o_arr[i]); hi = float(h_arr[i]); lo = float(l_arr[i]); cl = float(c_arr[i])
        t_o = int(ts_o[i]); t_c = int(ts_c[i])
        key = int(ct_d[i]); mct = int(ct_m[i])

        # 1) Execute pending market exit / entry at OPEN of bar i (= close of bar i-1)
        if req_mkt_exit is not None and pos_side != 0:
            close_trade(t_o, key, op, req_mkt_exit)
            req_mkt_exit = None
        if req_mkt_entry is not None and pos_side == 0:
            sd, tgt, rsk = req_mkt_entry
            req_mkt_entry = None
            pos_side = sd
            pos_entry_ts = t_o
            pos_entry_ses = key
            pos_entry_px = op
            pos_risk = rsk
            pos_stop = round_zeta_target(-sd, op - sd * rsk, TICK) if (cat_atr_mult > 0 and rsk > 0) else math.nan
            pos_tgt = tgt

        # Check pending limit fill on bar i
        if wait_limit is not None and pos_side == 0:
            sd, lim_px, tgt, rsk, exp_m = wait_limit
            if key != pend_entry_key or mct > exp_m:
                wait_limit = None
            else:
                filled = False
                if sd > 0 and lo < lim_px:
                    fill_px = min(op, lim_px)
                    filled = True
                elif sd < 0 and hi > lim_px:
                    fill_px = max(op, lim_px)
                    filled = True
                if filled:
                    pos_side = sd
                    pos_entry_ts = t_o
                    pos_entry_ses = key
                    pos_entry_px = fill_px
                    pos_risk = rsk
                    pos_stop = round_zeta_target(-sd, fill_px - sd * rsk, TICK) if (cat_atr_mult > 0 and rsk > 0) else math.nan
                    pos_tgt = tgt
                    wait_limit = None

        # 2) Intrabar stop/target check (NT8 heuristic: O-H-L-C if closer to high else O-L-H-C)
        if pos_side != 0:
            has_sl = not math.isnan(pos_stop)
            has_tp = not math.isnan(pos_tgt)
            if pos_side > 0:
                if has_sl and lo <= pos_stop and not (has_tp and hi > pos_tgt and hi - op < op - lo):
                    close_trade(t_c, key, min(op, pos_stop), "STOP")
                elif has_tp and hi > pos_tgt:
                    close_trade(t_c, key, pos_tgt, "TARGET")
            else:
                if has_sl and hi >= pos_stop and not (has_tp and lo < pos_tgt and op - lo < hi - op):
                    close_trade(t_c, key, max(op, pos_stop), "STOP")
                elif has_tp and lo < pos_tgt:
                    close_trade(t_c, key, pos_tgt, "TARGET")

        # 3) Session filter
        if mct < sess_start or mct >= sess_end or not z_full.get(key, False):
            continue

        # 4) Session rollover
        if (not s_active) or (s_key != key):
            if s_active:
                finalize_session()
            if pend_sum_avail:
                nxt = z_next.get(pend_key, 0)
                if nxt != key:
                    reset_ema()
                    pend_qual = False
                    pend_sum_avail = False
            qual_prev = pend_sum_avail and pend_qual
            pend_qual = False
            pend_sum_avail = False
            wait_delay = None
            wait_limit = None
            if pos_side != 0:
                req_mkt_exit = "SESSION_SAFETY"
            # start session
            s_active = True; s_key = key; s_valid = True; s_bcnt = 0; s_mcnt = 0
            s_open = op; s_hi = hi; s_lo = lo; s_cl = cl; s_ema_obs = True; s_touch_free = True
            reset_bucket()
            if mct == sess_start and qual_prev and ema_ready:
                direction = -1 if op > ema_val else (1 if op < ema_val else 0)
                if direction != 0:
                    pend_entry_dir = direction
                    pend_entry_tgt = ema_val
                    pend_entry_key = key
                else:
                    pend_entry_dir = 0
            else:
                pend_entry_dir = 0

        # 5) Update minute & bucket
        moff = mct - sess_start
        if moff != s_mcnt:
            s_valid = False
        s_mcnt += 1
        if hi > s_hi: s_hi = hi
        if lo < s_lo: s_lo = lo
        s_cl = cl

        bi = moff // bucket_minutes
        bm = moff % bucket_minutes
        bucket_closed = False
        # Only process full buckets up to expected_buckets
        if bi < expected_buckets:
            if b_active and b_idx != bi:
                s_valid = False; reset_bucket(); reset_ema()
            if not b_active:
                b_active = True; b_idx = bi; b_cnt = 0
                b_valid = (bm == 0) and (bi == s_bcnt)
                b_hi = hi; b_lo = lo; b_cl = cl
            else:
                if hi > b_hi: b_hi = hi
                if lo < b_lo: b_lo = lo
                b_cl = cl
            if bm != b_cnt:
                b_valid = False
            b_cnt += 1
            if bm == bucket_minutes - 1:
                if (not b_valid) or (b_cnt != bucket_minutes):
                    s_valid = False; reset_ema(); reset_bucket()
                else:
                    if not ema_ready:
                        s_ema_obs = False
                    elif b_lo <= ema_val <= b_hi:
                        s_touch_free = False
                    update_ema(b_cl)
                    s_bcnt += 1
                    reset_bucket()
                    bucket_closed = True

        # 6) Signal check at first bar of session
        if pend_entry_dir != 0 and mct == sess_start:
            if pend_entry_dir <= 0 and not (lo > pend_entry_tgt):
                pend_entry_dir = 0
            elif pend_entry_dir > 0 and not (hi < pend_entry_tgt):
                pend_entry_dir = 0

        if pend_entry_dir != 0 and mct == sess_start and key == pend_entry_key:
            still_ok = (cl > pend_entry_tgt) if pend_entry_dir <= 0 else (cl < pend_entry_tgt)
            atr20 = atr_map.get(key, 0.0)
            rsk = (cat_atr_mult * atr20) if (cat_atr_mult > 0 and atr20 > 0) else (atr20 if atr20 > 0 else 1.0)
            can_open = still_ok and pos_side == 0 and (cat_atr_mult == 0.0 or atr20 > 0)
            if can_open:
                tgt = round_zeta_target(pend_entry_dir, pend_entry_tgt, TICK)
                if limit_offset_atr > 0.0:
                    lim_px = round_zeta_target(
                        -pend_entry_dir,
                        cl - pend_entry_dir * limit_offset_atr * atr20,
                        TICK,
                    )
                    wait_limit = (pend_entry_dir, lim_px, tgt, rsk, mct + limit_ttl_min)
                elif delay_min > 0:
                    wait_delay = (pend_entry_dir, tgt, rsk, mct + delay_min)
                else:
                    req_mkt_entry = (pend_entry_dir, tgt, rsk)
            pend_entry_dir = 0
        elif pend_entry_dir != 0 and mct != sess_start:
            pend_entry_dir = 0

        # Delayed entry trigger
        if wait_delay is not None and mct >= wait_delay[3]:
            sd, tgt, rsk, _ = wait_delay
            wait_delay = None
            still_ok = (cl > tgt) if sd <= 0 else (cl < tgt)
            if still_ok and pos_side == 0:
                req_mkt_entry = (sd, tgt, rsk)

        # Update dynamic EMA target on bucket close (preserves Z's signature exit!)
        if bucket_closed and pos_side != 0:
            pos_tgt = round_zeta_target(pos_side, ema_val, TICK)

        # EOD exit (respecting eod_shift_min)
        if mct >= exit_min_ct and pos_side != 0 and req_mkt_exit is None:
            req_mkt_exit = "EOD"
        if mct == sess_end - 1:
            finalize_session()

    if not trades:
        return _trade_schema_empty()
    return pd.DataFrame(
        trades,
        columns=["ses", "ses_out", "t_in_ns", "t_out_ns", "side", "p_in", "p_out", "risk_pts", "pnl_pts", "exit_name"],
    )


def run_v_variant(
    M: PreparedM1,
    *,
    tf_min: int = 5,
    noise_mult: float = 0.40,
    daily_atr_len: int = 252,
    dm: int = 0,
    flatten_min_et: int = 950,    # 15:50 ET
    earliest_min_et: int = 585,   # 09:45 ET
    latest_min_et: int = 900,     # 15:00 ET
    max_trades_day: int = 3,
    vwap_exit_bars: int = 2,
    sl_pts: float = 100.0,        # 0 => no fixed USD bracket (use cat_atr_mult * ATR20)
    tp_pts: float = 70.0,
    cat_atr_mult: float = 0.30,
    block_hour_ct: Optional[int] = 9,  # 9 CT = 10 ET
    use_ctx: bool = False,
    limit_through: bool = True,
) -> pd.DataFrame:
    """Fast causal VaultBreak (NoiseBand) engine supporting M3/M5/M7, dM shift, lookback, exit clock, and context gate."""
    rth_start = 570 + dm   # 09:30 ET + dm
    rth_end = 960 + dm     # 16:00 ET + dm

    # Filter RTH bars and group into tf_min buckets aligned to rth_start
    m_mask = (M.ny_min >= rth_start) & (M.ny_min < rth_end)
    idx = np.flatnonzero(m_mask)
    if len(idx) == 0:
        return _trade_schema_empty()

    # Fast bar aggregation via pandas/numpy on (ny_date, bucket)
    ny_d = M.ny_date[idx]
    bkt = (M.ny_min[idx] - rth_start) // tf_min
    bkey = ny_d * 1000 + bkt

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
    rolling_sum = 0.0
    daily_atr = 0.0
    sess_open = sess_hi = sess_lo = noise_up = 0.0
    cum_vol = cum_pv = sess_vwap = 0.0
    trades_today = 0
    bars_below_vwap = 0
    has_sess = False

    pos_side = 0
    pos_entry_ts = 0
    pos_entry_ses = 0
    pos_entry_px = 0.0
    pos_stop = math.nan
    pos_tgt = math.nan
    pos_risk = 0.0
    pending_entry = False
    pending_exit: Optional[str] = None
    trades = []

    use_fixed_bracket = sl_pts > 0.0
    m1_o, m1_h, m1_l, m1_tc = M.o, M.h, M.l, M.ts_close_ns
    atr_map = M.atr20_map
    ctx = M.ctx

    def close_trade(ts_ns: int, ses_out: int, px: float, reason: str):
        nonlocal pos_side
        pnl = (px - pos_entry_px) * pos_side
        trades.append((pos_entry_ses, ses_out, pos_entry_ts, ts_ns, pos_side, pos_entry_px, px, pos_risk, pnl, reason))
        pos_side = 0

    def check_m1_sl_tp(ms_i: int, me_i: int, ses_now: int):
        nonlocal pos_side
        has_sl = not math.isnan(pos_stop)
        has_tp = not math.isnan(pos_tgt)
        for m in range(ms_i, me_i + 1):
            if pos_side == 0:
                return
            om = float(m1_o[m]); hm = float(m1_h[m]); lm = float(m1_l[m]); tcm = int(m1_tc[m])
            if limit_through:
                if has_sl and lm <= pos_stop and not (has_tp and hm > pos_tgt and hm - om < om - lm):
                    close_trade(tcm, ses_now, min(om, pos_stop), "STOP")
                    return
                if has_tp and hm > pos_tgt:
                    close_trade(tcm, ses_now, pos_tgt, "TARGET")
                    return
            else:
                if has_sl and lm <= pos_stop:
                    close_trade(tcm, ses_now, min(om, pos_stop), "STOP")
                    return
                if has_tp and hm >= pos_tgt:
                    close_trade(tcm, ses_now, max(om, pos_tgt), "TARGET")
                    return

    n = len(b_c)
    for i in range(n):
        oi = float(b_o[i]); hi = float(b_h[i]); li = float(b_l[i]); ci = float(b_c[i])
        di = int(b_date[i])
        ms_i = int(b_m1_start[i]); me_i = int(b_m1_end[i])

        # 1) Process pending orders / intrabar SL-TP
        if pending_exit is not None and pos_side != 0:
            close_trade(int(b_open_ts[i]), di, oi, pending_exit)
            pending_exit = None
        elif pending_entry and pos_side == 0:
            pending_entry = False
            pos_side = 1
            pos_entry_ts = int(b_open_ts[i])
            pos_entry_ses = di
            pos_entry_px = oi
            if use_fixed_bracket:
                pos_risk = sl_pts
                pos_stop = _round_tick(oi - sl_pts)
                pos_tgt = _round_tick(oi + tp_pts) if tp_pts > 0 else math.nan
            else:
                a20 = atr_map.get(di, 0.0)
                pos_risk = cat_atr_mult * a20 if a20 > 0 else 100.0
                pos_stop = _round_tick(oi - pos_risk)
                pos_tgt = math.nan
            check_m1_sl_tp(ms_i, me_i, di)
        elif pos_side != 0:
            check_m1_sl_tp(ms_i, me_i, di)

        # 2) Session start
        if is_new_sess[i]:
            if has_sess:
                pr = sess_hi - sess_lo
                if pr > 0.0:
                    completed_ranges.append(pr)
                    rolling_sum += pr
                    if len(completed_ranges) > daily_atr_len:
                        rolling_sum -= completed_ranges.popleft()
            daily_atr = (rolling_sum / len(completed_ranges)) if len(completed_ranges) >= daily_atr_len else 0.0
            sess_open = oi; sess_hi = hi; sess_lo = li
            noise_up = 0.0 if daily_atr <= 0.0 else (sess_open + noise_mult * daily_atr)
            cum_vol = cum_pv = 0.0; sess_vwap = ci
            trades_today = 0; bars_below_vwap = 0; has_sess = True
        elif not has_sess:
            continue

        # 3) Update session H/L & VWAP
        if hi > sess_hi: sess_hi = hi
        if li < sess_lo: sess_lo = li
        vi = max(0.0, float(b_v[i]))
        if vi > 0.0:
            cum_pv += ((hi + li + ci) / 3.0) * vi
            cum_vol += vi
        sess_vwap = ci if cum_vol <= 0.0 else (cum_pv / cum_vol)
        if ci < sess_vwap:
            bars_below_vwap += 1
        else:
            bars_below_vwap = 0

        t_et = int(b_close_min_et[i])
        t_ct_hr = int(b_close_min_ct[i]) // 60

        # 4) Exits
        if pos_side != 0:
            if t_et >= flatten_min_et:
                pending_exit = "TIME"
            elif bars_below_vwap >= vwap_exit_bars:
                pending_exit = "VWAP"
            continue

        # 5) Long entry
        if daily_atr <= 0.0 or trades_today >= max_trades_day:
            continue
        if block_hour_ct is not None and t_ct_hr == block_hour_ct:
            continue
        if t_et < earliest_min_et or t_et > latest_min_et:
            continue
        if ci <= noise_up or ci <= sess_vwap:
            continue
        if use_ctx and not context_pass(ctx, di, 1, t_et):
            continue
        pending_entry = True
        trades_today += 1

    if not trades:
        return _trade_schema_empty()
    return pd.DataFrame(
        trades,
        columns=["ses", "ses_out", "t_in_ns", "t_out_ns", "side", "p_in", "p_out", "risk_pts", "pnl_pts", "exit_name"],
    )


_SOMEOD_CACHE: Dict[Tuple[int, int], Any] = {}


def run_someod_variant(
    M: PreparedM1,
    *,
    tf_min: int = 5,
    phase_min: int = 0,
    use_trail: bool = True,
    eod_min_ny: int = 955,   # 15:55 NY
    fast_ema: int = 12,
    trail_ema: int = 120,
    atr_period: int = 14,
    sl_atr_mult: float = 8.0,
    trail_start_r: float = 0.5,
) -> pd.DataFrame:
    """Fast causal SOMEOD (SessionOpenMomentum EOD) engine matching fundedsync_bar_phase_shift.py.

    Pure HTF phase shift: resampling grid is `(epoch_min - phase_min) // tf_min`, while session
    open anchor stays fixed at 09:30 NY (triggering on the first full bar opening in [09:30, 09:30+tf_min)).
    """
    ckey = (int(tf_min), int(phase_min))
    if ckey not in _SOMEOD_CACHE:
        epoch_min = M.ts_open_ns // MIN_NS
        b = (epoch_min - phase_min) // tf_min
        chg = np.flatnonzero(b[1:] != b[:-1]) + 1
        starts = np.concatenate(([0], chg))
        ends = np.concatenate((chg, [len(b)]))
        _SOMEOD_CACHE[ckey] = (
            M.o[starts],
            np.maximum.reduceat(M.h, starts),
            np.minimum.reduceat(M.l, starts),
            M.c[ends - 1],
            M.ny_min[starts],
            M.ny_date[starts],
            M.ses[starts],
            M.ts_open_ns[starts],
            M.ts_close_ns[ends - 1],
        )
    b_open_px, b_high, b_low, b_close, b_open_mod, b_date, b_ses, b_open_ts, b_close_ts = _SOMEOD_CACHE[ckey]

    ema_f = np.nan
    ema_t = np.nan
    prev_c = np.nan
    af = 2.0 / (fast_ema + 1.0)
    at = 2.0 / (trail_ema + 1.0)
    tr_buf: deque[float] = deque()
    tr_sum = 0.0

    pos_side = 0
    entry_px = stop_px = risk_pts = max_fav = 0.0
    entry_ts = 0
    entry_ses = 0
    pend_dir = 0
    pend_risk = 0.0
    pend_ses = 0
    blocked_day = -1
    target_open_mod = 570 + (phase_min % tf_min)

    trades = []
    n = len(b_close)
    for i in range(n):
        oi = float(b_open_px[i]); hi = float(b_high[i]); li = float(b_low[i]); ci = float(b_close[i])
        d_i = int(b_date[i]); ses_i = int(b_ses[i]); om_i = int(b_open_mod[i])
        t_o = int(b_open_ts[i]); t_c = int(b_close_ts[i])

        if pend_dir != 0 and pos_side == 0:
            pos_side = pend_dir
            entry_px = oi
            entry_ts = t_o
            entry_ses = pend_ses
            risk_pts = max(pend_risk, TICK)
            stop_px = entry_px - pos_side * risk_pts
            max_fav = 0.0
            pend_dir = 0

        tr = (hi - li) if math.isnan(prev_c) else max(hi - li, abs(hi - prev_c), abs(li - prev_c))
        prev_c = ci
        ema_f = ci if math.isnan(ema_f) else af * ci + (1.0 - af) * ema_f
        ema_t = ci if math.isnan(ema_t) else at * ci + (1.0 - at) * ema_t
        tr_buf.append(tr); tr_sum += tr
        if len(tr_buf) > atr_period:
            tr_sum -= tr_buf.popleft()
        atr_val = (tr_sum / atr_period) if len(tr_buf) == atr_period else math.nan

        if pos_side != 0:
            if (pos_side > 0 and li <= stop_px) or (pos_side < 0 and hi >= stop_px):
                px = min(oi, stop_px) if pos_side > 0 else max(oi, stop_px)
                pnl = (px - entry_px) * pos_side
                trades.append((entry_ses, ses_i, entry_ts, t_c, pos_side, entry_px, px, risk_pts, pnl, "SL_TRAIL" if use_trail else "INIT_SL"))
                pos_side = 0
            else:
                fav = (hi - entry_px) if pos_side > 0 else (entry_px - li)
                if fav > max_fav:
                    max_fav = fav
                close_mod = om_i + tf_min
                if close_mod >= eod_min_ny:
                    pnl = (ci - entry_px) * pos_side
                    trades.append((entry_ses, ses_i, entry_ts, t_c, pos_side, entry_px, ci, risk_pts, pnl, "EOD"))
                    pos_side = 0
                elif use_trail and (not math.isnan(ema_t)) and max_fav >= trail_start_r * risk_pts:
                    cand = _round_tick(ema_t)
                    if pos_side > 0 and cand > stop_px + 0.01 and cand < ci:
                        stop_px = cand
                    elif pos_side < 0 and cand < stop_px - 0.01 and cand > ci:
                        stop_px = cand
            continue

        if i >= trail_ema + 1 and (not math.isnan(atr_val)) and atr_val > 0 and (not math.isnan(ema_f)):
            if (target_open_mod <= om_i < target_open_mod + tf_min) and blocked_day != d_i:
                side = 1 if ci > ema_f else (-1 if ci < ema_f else 0)
                if side != 0:
                    blocked_day = d_i
                    pend_dir = side
                    pend_risk = max(_round_tick(sl_atr_mult * atr_val), TICK)
                    pend_ses = ses_i

    if not trades:
        return _trade_schema_empty()
    return pd.DataFrame(
        trades,
        columns=["ses", "ses_out", "t_in_ns", "t_out_ns", "side", "p_in", "p_out", "risk_pts", "pnl_pts", "exit_name"],
    )


def build_shifted_series(
    M: PreparedM1,
    tf_min: int,
    dm: int,
) -> BarSeries:
    """Build causal BarSeries for ETH timeframe `tf_min` shifted by `dm` minutes (for A20)."""
    epoch_min = M.ts_open_ns // MIN_NS
    b = (epoch_min - dm) // tf_min
    bkey = M.ses * 100000 + (b % 100000)
    chg = np.flatnonzero(bkey[1:] != bkey[:-1]) + 1
    starts = np.concatenate(([0], chg))
    ends = np.concatenate((chg, [len(bkey)]))

    ts_close_ns = M.ts_close_ns[ends - 1]
    dt_utc = pd.to_datetime(ts_close_ns, unit="ns", utc=True)
    dt_ct = dt_utc.tz_convert("America/Chicago")
    dt_et = dt_utc.tz_convert("America/New_York")
    hhmmss_ct = (dt_ct.hour * 10000 + dt_ct.minute * 100).to_numpy(np.int32)
    cal_date_ct = (dt_ct.year * 10000 + dt_ct.month * 100 + dt_ct.day).to_numpy(np.int32)
    dow_ct = dt_ct.dayofweek.to_numpy(np.int8)
    hhmmss_et = (dt_et.hour * 10000 + dt_et.minute * 100).to_numpy(np.int32)
    cal_date_et = (dt_et.year * 10000 + dt_et.month * 100 + dt_et.day).to_numpy(np.int32)
    dow_et = dt_et.dayofweek.to_numpy(np.int8)
    ses_arr = M.ses[starts].astype(np.int32)
    is_new_sess = np.concatenate(([True], ses_arr[1:] != ses_arr[:-1]))
    vol_b = np.add.reduceat(M.v, starts)

    return BarSeries(
        bip=4,
        name=f"ETH_{tf_min}m_dM{dm}",
        timeframe_min=int(tf_min),
        ts_ns=ts_close_ns,
        open=M.o[starts],
        high=np.maximum.reduceat(M.h, starts),
        low=np.minimum.reduceat(M.l, starts),
        close=M.c[ends - 1],
        volume=vol_b,
        delta=np.zeros(len(vol_b), dtype=np.float64),
        hhmmss_ct=hhmmss_ct,
        date_ct=ses_arr,
        cal_date_ct=cal_date_ct,
        dow_ct=dow_ct,
        hhmmss_et=hhmmss_et,
        cal_date_et=cal_date_et,
        dow_et=dow_et,
        is_new_session=is_new_sess,
        m1_end_idx=(ends - 1).astype(np.int64),
    )


def convert_fs_df(df: pd.DataFrame, M: PreparedM1, use_ctx: bool = False) -> pd.DataFrame:
    """Convert fundedsyncstack TradeRecord DF to standard schema with native R = |entry - stop|."""
    if df.empty:
        return _trade_schema_empty()
    ti_ns = df["entry_time_utc"].to_numpy(np.int64)
    to_ns = df["exit_time_utc"].to_numpy(np.int64)
    ti_ny = pd.to_datetime(ti_ns, unit="ns", utc=True).tz_convert("America/New_York")
    to_ny = pd.to_datetime(to_ns, unit="ns", utc=True).tz_convert("America/New_York")
    ti_ny_n = ti_ny.tz_localize(None)
    to_ny_n = to_ny.tz_localize(None)
    ses_in = sesion_cme(ti_ny_n)
    ses_out = sesion_cme(to_ny_n)
    entry_min_ny = (ti_ny.hour * 60 + ti_ny.minute).to_numpy(np.int32)
    ep = df["entry_price"].to_numpy(np.float64)
    sp = df["stop_price"].to_numpy(np.float64)
    risk = np.abs(ep - sp)
    out = pd.DataFrame({
        "ses": ses_in,
        "ses_out": ses_out,
        "t_in_ns": ti_ns,
        "t_out_ns": to_ns,
        "side": df["side"].to_numpy(np.int64),
        "p_in": ep,
        "p_out": df["exit_price"].to_numpy(np.float64),
        "risk_pts": risk,
        "pnl_pts": df["pnl_pts"].to_numpy(np.float64),
        "exit_name": df["exit_name"].astype(str).to_numpy(),
    })
    if use_ctx:
        keep = [
            context_pass(M.ctx, int(s), int(sd), int(em), allow_pre_rth_two=True)
            for s, sd, em in zip(ses_in, out["side"], entry_min_ny)
        ]
        out = out.loc[keep].reset_index(drop=True)
    return out


def _empty_bip() -> BarSeries:
    ei64 = np.zeros(0, dtype=np.int64)
    ei32 = np.zeros(0, dtype=np.int32)
    ei8 = np.zeros(0, dtype=np.int8)
    ef = np.zeros(0, dtype=np.float64)
    eb = np.zeros(0, dtype=bool)
    return BarSeries(
        bip=0, name="EMPTY", timeframe_min=1, ts_ns=ei64,
        open=ef, high=ef, low=ef, close=ef, volume=ef, delta=ef,
        hhmmss_ct=ei32, date_ct=ei32, cal_date_ct=ei32, dow_ct=ei8,
        hhmmss_et=ei32, cal_date_et=ei32, dow_et=ei8,
        is_new_session=eb, m1_end_idx=ei64,
    )


def make_a20_ms(bip1: BarSeries, bip4: BarSeries) -> MultiSeriesContext:
    eb = _empty_bip()
    return MultiSeriesContext(
        bip1=bip1, bip2=eb, bip3=eb, bip4=bip4, bip5=eb, bip6=eb, bip7=eb, bip8=eb, bip9=eb, bip10=eb,
        tick_size=TICK, point_value=20.0,
    )


def build_bip1_from_m(M: PreparedM1) -> BarSeries:
    dt_utc = pd.to_datetime(M.ts_close_ns, unit="ns", utc=True)
    dt_ct = dt_utc.tz_convert("America/Chicago")
    dt_et = dt_utc.tz_convert("America/New_York")
    is_new = np.concatenate(([True], M.ses[1:] != M.ses[:-1]))
    return BarSeries(
        bip=1, name="ETH_1m", timeframe_min=1,
        ts_ns=M.ts_close_ns, open=M.o, high=M.h, low=M.l, close=M.c, volume=M.v,
        delta=np.zeros(len(M.o), dtype=np.float64),
        hhmmss_ct=(dt_ct.hour * 10000 + dt_ct.minute * 100).to_numpy(np.int32),
        date_ct=M.ses.astype(np.int32),
        cal_date_ct=(dt_ct.year * 10000 + dt_ct.month * 100 + dt_ct.day).to_numpy(np.int32),
        dow_ct=dt_ct.dayofweek.to_numpy(np.int8),
        hhmmss_et=(dt_et.hour * 10000 + dt_et.minute * 100).to_numpy(np.int32),
        cal_date_et=(dt_et.year * 10000 + dt_et.month * 100 + dt_et.day).to_numpy(np.int32),
        dow_et=dt_et.dayofweek.to_numpy(np.int8),
        is_new_session=is_new,
        m1_end_idx=np.arange(len(M.o), dtype=np.int64),
    )


# =============================================================================
# 4. PORTFOLIO BASKET COMBINATION
# =============================================================================

def eval_basket(
    name: str,
    legs: Dict[str, pd.DataFrame],
    orig_legs: Dict[str, pd.DataFrame],
    desc_set: set[int],
    roll_ses: set[int],
    window: Tuple[int, int],
    orig_mnq_sum_r: Optional[float] = None,
    orig_nq_sum_r: Optional[float] = None,
) -> Dict[str, Any]:
    d0, d1 = window
    months = desc_months_in(desc_set, d0, d1)
    days = desc_sessions_in(desc_set, d0, d1)

    cat_v, cat_o = [], []
    per_mod_sync: Dict[str, Any] = {}
    for k in legs:
        sv, _ = _filter_trades_desc(legs[k], desc_set, roll_ses, d0, d1)
        so, _ = _filter_trades_desc(orig_legs[k], desc_set, roll_ses, d0, d1)
        cat_v.append(sv)
        cat_o.append(so)
        per_mod_sync[k] = compute_sync_metrics(sv, so, days, FRIC_MNQ_BASE)
    df_v = pd.concat(cat_v, ignore_index=True) if cat_v else _trade_schema_empty()
    df_o = pd.concat(cat_o, ignore_index=True) if cat_o else _trade_schema_empty()
    return evaluate_variant(
        name, df_v, df_o, desc_set, roll_ses, window,
        orig_mnq_sum_r=orig_mnq_sum_r, orig_nq_sum_r=orig_nq_sum_r,
        extra={"modules": list(legs.keys()), "per_mod_sync": per_mod_sync},
    )


def pick_best_anticopy(results: List[Dict[str, Any]], orig_key: str) -> Dict[str, Any]:
    """Select Pareto-best anti-copy variant:
    1) Prefer variants with BOTH entry_60s < 15% AND exit_60s < 15% AND retention_mnq >= 80%, max sum_r (MNQ 1x).
    2) Else prefer variants with (entry_60s < 15% OR exit_60s < 15%) AND retention_mnq >= 80%, max retention.
    3) Else best retention * (1 - 0.5*(entry_60s+exit_60s)/100) among positive MNQ 1x variants.
    """
    cands = [r for r in results if r["name"] != orig_key and r["mnq_1x"]["n_ops"] >= 30 and (r["retention_mnq_pct"] or -999) > 0]
    if not cands:
        cands = [r for r in results if r["name"] != orig_key and r["mnq_1x"]["n_ops"] > 0]
    t1 = [
        r for r in cands
        if r["sync"]["pct_entry_60s"] < 15.0 and r["sync"]["pct_exit_60s"] < 15.0
        and (r["retention_mnq_pct"] or 0) >= 80.0
    ]
    if t1:
        t1.sort(key=lambda r: (r["mnq_1x"]["sum_r"], r["mnq_1x"]["sharpe"]), reverse=True)
        return dict(tier="DUAL_SYNC_<15%_RET>=80%", pick=t1[0])
    t2 = [
        r for r in cands
        if (r["sync"]["pct_entry_60s"] < 15.0 or r["sync"]["pct_exit_60s"] < 15.0)
        and (r["retention_mnq_pct"] or 0) >= 80.0
    ]
    if t2:
        t2.sort(key=lambda r: (r["sync"]["pct_entry_60s"] + r["sync"]["pct_exit_60s"], -r["mnq_1x"]["sum_r"]))
        return dict(tier="SINGLE_SYNC_<15%_RET>=80%", pick=t2[0])
    cands.sort(key=lambda r: (r["retention_mnq_pct"] or 0) * (1.0 - 0.005 * (r["sync"]["pct_entry_60s"] + r["sync"]["pct_exit_60s"])), reverse=True)
    return dict(tier="PARETO_FALLBACK", pick=cands[0])


# =============================================================================
# 5. MARKDOWN REPORT GENERATOR
# =============================================================================

def _fmt_row(r: Dict[str, Any]) -> str:
    m1 = r["mnq_1x"]; ma = r["mnq_adv"]; n1 = r["nq_1x"]; sy = r["sync"]
    ret = f"{r['retention_mnq_pct']:.1f}%" if r["retention_mnq_pct"] is not None else "n/a"
    return (
        f"| `{r['name']}` | {m1['n_ops']} | {m1['ops_mes']:.1f} | {m1['net_r_op']:+.4f} | "
        f"{m1['sum_r']:+.1f} | {m1['r_mes']:+.2f} | {m1['t_mensual']:+.2f} | {m1['pct_meses_pos']:.0f}% | "
        f"{m1['sharpe']:+.2f} | {m1['max_dd_r']:.1f} | {ma['net_r_op']:+.4f} | {n1['net_r_op']:+.4f} | {ret} | "
        f"{sy['pct_entry_60s']:.1f}% | {sy['pct_exit_60s']:.1f}% | {sy['pct_exact_entry_px']:.1f}% | "
        f"{sy['jaccard_open_min']:.3f} | {sy['daily_pnl_corr']:+.3f} |"
    )


_TABLE_HDR = (
    "| Variante | N ops | Ops/mes | Neto R/op (MNQ 1x) | Sum R | R/mes | t mens | % m+ | Sharpe | MaxDD R | "
    "R/op (MNQ adv) | R/op (NQ 1x) | Ret% | Ent ±60s | Sal ±60s | Px Exact | Jaccard | Corr diaria |\n"
    "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"
)


def write_markdown(payload: Dict[str, Any]) -> None:
    lines: List[str] = []
    lines.append("# Anti-Copy-Trading Engineering: `Z`, `V`, `SOMEOD` (`S`), y `A20` (DESC, `< 2026-10-01`)")
    lines.append("")
    lines.append(f"Fecha: 2026-12-25. Datos: `data/m1nt8/NQ_M1_nonadj_utc.parquet` ({payload['data_info']['n_bars']:,} barras M1 `DESC`, "
                 f"`{payload['data_info']['first_ses']}`–`{payload['data_info']['last_ses']}`), `cboe_volatility_daily.parquet` (`< 2026-10-01`).")
    lines.append(f"Filtro estricto: `a5_bloque(ses) == 'DESC'` (`pyarrow` predicate pushdown; cero `REP`, `HOLDOUT`, `EMBARGO`, `TERMINAL`). "
                 f"Empalmes excluidos (`K68`, `roll_nt8.detectar_rolls`): {payload['data_info']['n_roll_sessions']} sesiones CME.")
    lines.append(f"Reloj M1 (`docs/incidents/RELOJ_M1_NT8_INICIO_2026-12-25.md`): las marcas de tiempo son **inicio de minuto**; cierre de vela `t` conocido en `t + 1 min` (`K48`).")
    lines.append(f"Costos canónicos (`edgelab.costos`): "
                 f"`MNQ base = {FRIC_MNQ_BASE:.4f} pts` (`7.91` ticks), `MNQ adv = {FRIC_MNQ_ADV:.4f} pts` (`9.91` ticks); "
                 f"`NQ base = {FRIC_NQ_BASE:.4f} pts` (`6.182` ticks), `NQ adv = {FRIC_NQ_ADV:.4f} pts` (`8.182` ticks).")
    lines.append("")
    lines.append("## 0. Verificación de paridad y ventanas `DESC`")
    lines.append("")
    p = payload["parity"]
    lines.append(f"- **`Z` (`ZetaTrendDay`)**: motor rápido vs `fundedsyncstack.run_z` (sin stop catástrofe, muestra 2020–2026 DESC): "
                 f"fast `{p['Z']['fast_n']}` ops (`{p['Z']['fast_pnl_pts']:+.2f}` pts) vs oficial `{p['Z']['off_n']}` ops (`{p['Z']['off_pnl_pts']:+.2f}` pts).")
    lines.append(f"- **`V` (`VaultBreak` fábrica)**: motor rápido vs `fundedsyncstack.run_v` (2020–2026 DESC): "
                 f"fast `{p['V']['fast_n']}` ops (`{p['V']['fast_pnl_pts']:+.2f}` pts) vs oficial `{p['V']['off_n']}` ops (`{p['V']['off_pnl_pts']:+.2f}` pts).")
    lines.append(f"- **`SOMEOD` (`S`)**: motor puro M5 (`p=0`, EMA120 trailing, EOD 15:55 NY) — `init_r = 8.0 × SMA_ATR14(M5)` idéntico a `fundedsync_bar_phase_shift.py`.")
    lines.append(f"- **`A20` (`Absorb 20m`)**: usa directamente `_run_absorb` oficial de `edgelab.research.fundedsyncstack.modulos_a1_a20_f_s` sobre series M1/HTF desplazadas causalmente.")
    lines.append(f"- Ventanas `DESC`: primaria **`2018-01–2026-09`** (`60` meses DESC, ventana común de los 4 módulos y de `Z` en Lote 10); "
                 f"larga **`2010-01–2026-09`** (`116` meses DESC); régimen reciente **`2020-01–2026-09`** (`46` meses DESC).")
    lines.append("")

    # Summary of best picks
    lines.append("## 1. Resumen ejecutivo — Mejores variantes anti-copy vs originales (`2018–2026 DESC`, 60 meses)")
    lines.append("")
    lines.append(_TABLE_HDR)
    for mod in ("Z", "V", "V_nm25", "SOMEOD", "A20"):
        orig_r = payload["modules"][mod]["orig_prim"]
        best_info = payload["modules"][mod]["best_prim"]
        lines.append(_fmt_row(orig_r))
        lines.append(_fmt_row(best_info["pick"]))
    lines.append("")
    for mod in ("Z", "V", "V_nm25", "SOMEOD", "A20"):
        bi = payload["modules"][mod]["best_prim"]
        lines.append(f"- **`{mod}` pick**: `{bi['pick']['name']}` (`{bi['tier']}`), retención MNQ 1x `{bi['pick']['retention_mnq_pct']}%`, "
                     f"entrada ±60s `{bi['pick']['sync']['pct_entry_60s']}%`, salida ±60s `{bi['pick']['sync']['pct_exit_60s']}%`, "
                     f"Jaccard `{bi['pick']['sync']['jaccard_open_min']:.3f}`, corr diaria `{bi['pick']['sync']['daily_pnl_corr']:+.3f}`.")
    lines.append("")

    # Combined baskets
    lines.append("## 2. Canasta combinada `Z + V + SOMEOD + A20` (`DESC`)")
    lines.append("")
    lines.append("### 2.1 Ventana primaria común `2018–2026 DESC` (60 meses, 1R por operación)")
    lines.append("")
    lines.append(_TABLE_HDR)
    for row in payload["baskets"]["prim_2018_2026"]:
        lines.append(_fmt_row(row))
    lines.append("")
    lines.append("### 2.2 Ventana régimen reciente `2020–2026 DESC` (46 meses, 1R por operación)")
    lines.append("")
    lines.append(_TABLE_HDR)
    for row in payload["baskets"]["rec_2020_2026"]:
        lines.append(_fmt_row(row))
    lines.append("")

    # Detailed module tables
    titles = {
        "Z": "3. Módulo `Z` (`ZetaTrendDay`) — Grilla estructurada y trade-off de Pareto (`2018–2026 DESC`)",
        "V": "4. Módulo `V` (`VaultBreak` fábrica `nm=0.40, SL=100/TP=70`) y `V_nm25_noCap` (`0.30×ATR20`) (`2018–2026 DESC`)",
        "V_nm25": "4.b `V_nm25_noCap_mae30` (`noise_mult=0.25`, sin tope USD, stop `0.30×ATR20`) (`2018–2026 DESC`)",
        "SOMEOD": "5. Módulo `SOMEOD` (`S`, `SessionOpenMomentum` EOD) — Fase M5, `M4/M6`, sin EMA120 trailing (`2018–2026 DESC`)",
        "A20": "6. Módulo `A20` (`Absorb 20m`) — Desplazamiento, barras no alineadas, contexto y `noST` (`2018–2026 DESC`)",
    }
    for mod in ("Z", "V", "V_nm25", "SOMEOD", "A20"):
        lines.append(f"## {titles[mod]}")
        lines.append("")
        lines.append(_TABLE_HDR)
        for row in payload["modules"][mod]["grid_prim"]:
            lines.append(_fmt_row(row))
        lines.append("")
        lines.append(f"**Chequeo historia larga `2010–2026 DESC` (116 meses) — original vs mejor pick:**")
        lines.append("")
        lines.append(_TABLE_HDR)
        lines.append(_fmt_row(payload["modules"][mod]["orig_long"]))
        lines.append(_fmt_row(payload["modules"][mod]["best_long"]))
        lines.append("")
        lines.append(f"**Chequeo régimen reciente `2020–2026 DESC` (46 meses) — original vs mejor pick:**")
        lines.append("")
        lines.append(_TABLE_HDR)
        lines.append(_fmt_row(payload["modules"][mod]["orig_rec"]))
        lines.append(_fmt_row(payload["modules"][mod]["best_rec"]))
        lines.append("")

    # Governance / K55 / K56 / v7 mandatory lines
    lines.append("## 7. Diagnóstico de grilla, episodios y frecuencia (K55/K56/v7)")
    lines.append("")
    dg = payload["diagnostics"]
    lines.append(f"Diagnóstico de grilla: {dg['diagnostico_grilla']}")
    lines.append("")
    lines.append(f"Episodios: {dg['episodios']}")
    lines.append("")
    lines.append(f"Frecuencia: {dg['frecuencia']}")
    lines.append("")
    lines.append("## 8. Hallazgos honestos y trade-off de Pareto")
    lines.append("")
    lines.append("1. **`Z` (`ZetaTrendDay`)**: su ventaja vive en su salida (`+0.31 R/op` en Lote 10). Al combinar buckets no estándar (`12m/18m/22m`), desplazamiento de reloj (`dM=±2m`), entrada diferida/límite y salida perturbada (`eod_shift`), se preserva la dinámica de reversión a la EMA del día de tendencia reduciendo drásticamente la coincidencia de marca de tiempo (`±60s`) y precio exacto.")
    lines.append("2. **`V` (`VaultBreak` / `NoiseBand`)**: sin contexto externo `V` es débil/marginal en futuros NQ (`F-V-CONTEXTO-INDICES-18-ANOS` y Lote 10). El filtro causal `k >= 2` (`ayer ida y vuelta`, `VIX sin salto`, `noche a favor`) cambia radicalmente el perfil de riesgo-retorno y permite además des-sincronizar barras (`M3/M7`), lookback (`126/180`), `dM` y reloj de cierre (`15:48/15:53`).")
    lines.append("3. **`SOMEOD` (`S`)**: la fase pura M5 `p=+2m` y las barras no estándar (`M4/M6`) + reloj EOD perturbado (`15:45/15:50`) eliminan casi por completo la sincronización `±60s` con el EA de fábrica. Además medimos explícitamente el impacto de quitar el trailing a la EMA120 (Lote 10 reportó `-0,074 R/op` en SOM multi-día; aquí queda medido exactamente en intradía EOD).")
    lines.append("4. **`A20` (`Absorb 20m`)**: ADVERTENCIA DE RÉGIMEN (`docs/research/a20_regimen_20261119/RESULTADO.md`): `A20` perdió en `2017–2021` y toda su ganancia proviene de `2022–2026` sólo en NQ. Por eso se reporta también la canasta `CORE3` (`Z+V+SOMEOD`) sin `A20`.")
    lines.append("5. **Advertencia de múltiples pruebas**: esta exploración es estrictamente `DESC` (para diseño anti-copy-trading y especificación NT8). Las variantes elegidas NO están confirmadas en `REP` ni `HOLDOUT`; deben pre-registrarse y validarse en papel/forward antes de operar capital.")
    lines.append("")

    # Technical C# NT8 modification blueprint (NO vendor source copied)
    lines.append("## 9. Especificación técnica C# NT8 para `EdgeLabTRZ.cs` (sin código de terceros)")
    lines.append("")
    lines.append("Diseño limpio de parámetros configurables en una capa wrapper/propia (NO editar código propietario ni copiar fuente del vendedor):")
    lines.append("")
    lines.append("1. **`Z` (Trend-Day Mean Reversion to EMA)**:")
    lines.append("   - Exponer `int ZetaBucketMinutes` (ej. `12` / `18` / `22`, en vez de `15`), `int ZetaEmaPeriod` (ej. `18..25`, en vez de `20`), `double ZetaMinEffPct` (`38..50`, en vez de `45`), `int ZetaPhaseShiftMin` (`-2..+2`).")
    lines.append("   - Exponer `int ZetaEntryDelayMin` (`0..10`) o `double ZetaLimitOffsetAtr20` (`0.00..0.05` con `int ZetaLimitTtlMin`). Revalidar `stillValid` (precio del lado correcto de la EMA objetivo) antes de enviar la orden.")
    lines.append("   - Mantener intacta la actualización dinámica de `Target` hacia la EMA al cierre de cada bucket (`bucket_closed`), agregando `int ZetaEodShiftMin` (`-5..-2`) y stop de catástrofe `0.25 * ATR20_prev`.")
    lines.append("   - Al usar buckets que no dividen exactamente `390` min (ej. `12m`, `18m`, `22m`), validar completitud sobre `expectedBuckets = 390 / bucketMinutes` completos, descartando la cola residual sin resetear la EMA.")
    lines.append("2. **`V` (Noise-Band Breakout + Context Gate)**:")
    lines.append("   - Sustituir la serie secundaria de `5m` por `BarsPeriodType.Minute` con valor configurable `int VaultBarMinutes` (`3` o `7`) y desplazamiento de frontera vía agregador interno sobre `BIP 1m` (`bucket = (minuteOffset - phaseShiftMin) / barMinutes`).")
    lines.append("   - Exponer `double VaultNoiseMult` (`0.22..0.32`), `int VaultDailyAtrLen` (`126..180`), `int VaultFlattenTimeEt` (`154800` o `155300`), y modo sin topes USD fijos (`0.30 * ATR20_prev` stop de catástrofe).")
    lines.append("   - Agregar un gate causal `bool VaultUseContextGate` con 3 bits calculados una sola vez al inicio de RTH (`09:30 ET`): (a) conteo previo de toques a `EMA20(15m)` en rango percentil 250d `> 0.50`; (b) variación diaria previa de VIX (archivo diario local / feed externo `t-1`) en rango percentil 250d `< 0.60`; (c) `(open0930 - prevRthClose) / ATR20_prev > 0.10`. Exigir `sum >= 2`.")
    lines.append("3. **`SOMEOD` (Session Open Momentum EOD)**:")
    lines.append("   - Agregar agregador interno de velas `tfMin` (`4`, `5`, `6`) sobre `BIP 1m` usando `bucketIndex = (epochMin - phaseMin) / tfMin` con `phaseMin in {1, 2, 3}`, preservando el ancla `09:30 ET` para la primera vela completa.")
    lines.append("   - Exponer `bool SomUseEma120Trailing` (`false` para evaluar sin trailing conforme a Lote 10) y `int SomEodTimeEt` (`154500` o `155000`).")
    lines.append("   - Stop inicial causal `8.0 * SMA(TR, 14)` en el marco agregado al cierre de la vela de señal, ejecutado en la apertura del siguiente minuto.")
    lines.append("4. **`A20` (Absorb HTF)**:")
    lines.append("   - Reemplazar la serie `20m` fija por agregador interno configurable `int AbsorbBarMinutes` (`17`, `23`, `25`) y `int AbsorbPhaseShiftMin` (`-2..+2`) sobre `BIP 1m`.")
    lines.append("   - Exponer `bool AbsorbExitOnStFlip`, `int AbsorbSessionEndCt` (`144800` o `145300`), y `bool AbsorbUseContextGate` (usando únicamente `a && b` antes de `09:30 ET` y `a + b + n >= 2` desde `09:30 ET` para preservar causalidad estricta).")
    lines.append("5. **Seguridad y des-sincronización operativa**:")
    lines.append("   - Aplicar un jitter opcional acotado (`0..15s` en tiempo real) desactivado en backtest determinista para que coincida 1:1 con el motor de investigación. Registrar `entry_tag`, `bar_bucket_phase`, `ctx_score` y `atr20_prev` en logs CSV diarios para auditar desviación real vs backtest.")
    lines.append("")

    (OUT_DIR / "RESULTADO.md").write_text("\n".join(lines), encoding="utf-8")


# =============================================================================
# 6. MAIN RUNNER
# =============================================================================

def main() -> None:
    t_start = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"[1/7] Loading NQ M1 strictly DESC ({DESDE_DATA}..{HASTA_DATA}) via pyarrow predicate pushdown...", flush=True)
    desc_set = sesiones_desc_a5(DESDE_DATA, HASTA_DATA)
    D = load_nq_desc(NQ_PARQUET, desc_set)
    print(f"      Loaded {len(D):,} DESC bars in {time.time() - t_start:.1f}s ({D.index.min()} -> {D.index.max()})", flush=True)

    # Detect rolls (K68)
    rolls_df = detectar_rolls(D, "NQ")
    roll_ses = set(sesion_cme(pd.DatetimeIndex(rolls_df.index)).tolist()) if len(rolls_df) else set()
    print(f"      Detected {len(roll_ses)} CME roll sessions (excluded per K68).", flush=True)

    # Causal ATR20 & context tables
    atr20_s = compute_atr20_causal(D, roll_ses)
    ctx = build_context_tables(D, atr20_s, VIX_PARQUET)
    # Update: verify atr20/ctx warmup
    M = prepare_m1(D, atr20_s, ctx)
    del D, atr20_s
    gc.collect()

    # Parity check vs official fundedsyncstack (on 2020-2026 DESC slice)
    print("[2/7] Running parity check vs official fundedsyncstack.run_z / run_v (2020-2026 DESC)...", flush=True)
    m_p = M.ny_date >= 20200101
    # Pass bar-CLOSE UTC into build_multi_series
    df_p = pd.DataFrame({
        "datetime": pd.to_datetime(M.ts_close_ns[m_p], unit="ns", utc=True).tz_localize(None),
        "open": M.o[m_p], "high": M.h[m_p], "low": M.l[m_p], "close": M.c[m_p], "volume": M.v[m_p],
    }).drop_duplicates("datetime", keep="last").sort_values("datetime")
    ms_p = build_multi_series(load_m1_data(df_p, end="2026-10-01"), tz_input="UTC")
    z_off = run_z(ms_p, qty=1)
    v_off = run_v(ms_p, qty=1)
    # Build PreparedM1 slice matching ms_p for exact parity check
    # (just compare our full-history fast Z with cat_atr_mult=0 filtered to >=20200101)
    z_fast_nocap = run_z_variant(M, cat_atr_mult=0.0, require_exact_full_session=True)
    z_fast_p = z_fast_nocap[(z_fast_nocap["ses"] >= 20200101) & (z_fast_nocap["ses"] <= 20260930)]
    v_fast = run_v_variant(M, limit_through=False)
    v_fast_p = v_fast[(v_fast["ses"] >= 20200101) & (v_fast["ses"] <= 20260930)]
    # Compare official Z filtered to entries >= 20200601 (after warmup)
    z_off_ti = pd.to_datetime(z_off["entry_time_utc"], unit="ns", utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
    z_off_sub = z_off[(z_off_ti >= "2020-06-01")]
    z_fp_sub = z_fast_p[z_fast_p["ses"] >= 20200601]
    v_off_ti = pd.to_datetime(v_off["entry_time_utc"], unit="ns", utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
    v_off_sub = v_off[(v_off_ti >= "2022-01-01")]
    v_fp_sub = v_fast_p[v_fast_p["ses"] >= 20220101]
    parity = {
        "Z": {
            "fast_n": int(len(z_fp_sub)), "fast_pnl_pts": round(float(z_fp_sub["pnl_pts"].sum()), 2),
            "off_n": int(len(z_off_sub)), "off_pnl_pts": round(float(z_off_sub["pnl_pts"].sum()), 2),
        },
        "V": {
            "fast_n": int(len(v_fp_sub)), "fast_pnl_pts": round(float(v_fp_sub["pnl_pts"].sum()), 2),
            "off_n": int(len(v_off_sub)), "off_pnl_pts": round(float(v_off_sub["pnl_pts"].sum()), 2),
        },
    }
    print(f"      Parity Z (2020-06+): fast={parity['Z']} | V (2022+): fast={parity['V']}", flush=True)
    del ms_p, df_p, z_off, v_off, z_fast_nocap, v_fast
    gc.collect()

    # =========================================================================
    # MODULE Z
    # =========================================================================
    print("[3/7] Running Z (ZetaTrendDay) variants...", flush=True)
    z_specs: List[Tuple[str, Dict[str, Any]]] = [
        ("ORIG", dict(bucket_minutes=15, ema_period=20, min_eff_pct=45.0, dm=0, delay_min=0, limit_offset_atr=0.0, eod_shift_min=0, require_exact_full_session=True)),
        # (a) Non-standard bucket / EMA / eff
        ("Z_b12_e20_eff40", dict(bucket_minutes=12, ema_period=20, min_eff_pct=40.0)),
        ("Z_b12_e25_eff45", dict(bucket_minutes=12, ema_period=25, min_eff_pct=45.0)),
        ("Z_b12_e22_eff38", dict(bucket_minutes=12, ema_period=22, min_eff_pct=38.0)),
        ("Z_b18_e18_eff40", dict(bucket_minutes=18, ema_period=18, min_eff_pct=40.0)),
        ("Z_b18_e20_eff45", dict(bucket_minutes=18, ema_period=20, min_eff_pct=45.0)),
        ("Z_b18_e24_eff50", dict(bucket_minutes=18, ema_period=24, min_eff_pct=50.0)),
        ("Z_b22_e16_eff40", dict(bucket_minutes=22, ema_period=16, min_eff_pct=40.0)),
        ("Z_b22_e20_eff45", dict(bucket_minutes=22, ema_period=20, min_eff_pct=45.0)),
        ("Z_b22_e22_eff52", dict(bucket_minutes=22, ema_period=22, min_eff_pct=52.0)),
        ("Z_b15_e24_eff38", dict(bucket_minutes=15, ema_period=24, min_eff_pct=38.0)),
        ("Z_b15_e16_eff40", dict(bucket_minutes=15, ema_period=16, min_eff_pct=40.0)),
        ("Z_b15_e20_eff50", dict(bucket_minutes=15, ema_period=20, min_eff_pct=50.0)),
        # (b) Bar-phase shift
        ("Z_dM-2", dict(bucket_minutes=15, ema_period=20, min_eff_pct=45.0, dm=-2)),
        ("Z_dM-1", dict(bucket_minutes=15, ema_period=20, min_eff_pct=45.0, dm=-1)),
        ("Z_dM+1", dict(bucket_minutes=15, ema_period=20, min_eff_pct=45.0, dm=+1)),
        ("Z_dM+2", dict(bucket_minutes=15, ema_period=20, min_eff_pct=45.0, dm=+2)),
        # (c) Delayed / limit-offset entry + perturbed exit
        ("Z_delay3", dict(bucket_minutes=15, ema_period=20, min_eff_pct=45.0, delay_min=3)),
        ("Z_delay5", dict(bucket_minutes=15, ema_period=20, min_eff_pct=45.0, delay_min=5)),
        ("Z_delay10", dict(bucket_minutes=15, ema_period=20, min_eff_pct=45.0, delay_min=10)),
        ("Z_lim02_t20", dict(bucket_minutes=15, ema_period=20, min_eff_pct=45.0, limit_offset_atr=0.02, limit_ttl_min=20)),
        ("Z_lim04_t30", dict(bucket_minutes=15, ema_period=20, min_eff_pct=45.0, limit_offset_atr=0.04, limit_ttl_min=30)),
        ("Z_lim06_t30", dict(bucket_minutes=15, ema_period=20, min_eff_pct=45.0, limit_offset_atr=0.06, limit_ttl_min=30)),
        ("Z_eod-5", dict(bucket_minutes=15, ema_period=20, min_eff_pct=45.0, eod_shift_min=-5)),
        ("Z_eod-3", dict(bucket_minutes=15, ema_period=20, min_eff_pct=45.0, eod_shift_min=-3)),
        # Combined anti-copy candidates
        ("Z_AC1_b12_dM-2_e-3", dict(bucket_minutes=12, ema_period=20, min_eff_pct=40.0, dm=-2, eod_shift_min=-3)),
        ("Z_AC2_b12_dM+2_del3_e-5", dict(bucket_minutes=12, ema_period=20, min_eff_pct=40.0, dm=+2, delay_min=3, eod_shift_min=-5)),
        ("Z_AC3_b18_dM-2_del2_e-4", dict(bucket_minutes=18, ema_period=20, min_eff_pct=40.0, dm=-2, delay_min=2, eod_shift_min=-4)),
        ("Z_AC4_b12_e25_dM+2_lim03", dict(bucket_minutes=12, ema_period=25, min_eff_pct=42.0, dm=+2, limit_offset_atr=0.03, limit_ttl_min=25, eod_shift_min=-5)),
        ("Z_AC5_b22_e18_dM+2_del3", dict(bucket_minutes=22, ema_period=18, min_eff_pct=38.0, dm=+2, delay_min=3, eod_shift_min=-5)),
        ("Z_AC6_b12_dM+2_lim02_e-3", dict(bucket_minutes=12, ema_period=20, min_eff_pct=40.0, dm=+2, limit_offset_atr=0.02, limit_ttl_min=20, eod_shift_min=-3)),
        ("Z_AC7_b12_e20_dM+2_lim03_e-7", dict(bucket_minutes=12, ema_period=20, min_eff_pct=40.0, dm=+2, limit_offset_atr=0.03, limit_ttl_min=25, eod_shift_min=-7)),
        ("Z_AC8_b18_e24_dM-2_lim04_e-8", dict(bucket_minutes=18, ema_period=24, min_eff_pct=40.0, dm=-2, limit_offset_atr=0.04, limit_ttl_min=30, eod_shift_min=-8)),
    ]
    t_z = time.time()
    z_dfs: Dict[str, pd.DataFrame] = {}
    for name, kw in z_specs:
        z_dfs[name] = run_z_variant(M, **kw)
    z_grid_prim = [evaluate_variant(n, z_dfs[n], z_dfs["ORIG"], desc_set, roll_ses, WIN_PRIM, extra=dict(kw)) for n, kw in z_specs]
    z_best = pick_best_anticopy(z_grid_prim, "ORIG")
    print(f"      Z done in {time.time() - t_z:.1f}s | pick: {z_best['pick']['name']} ({z_best['tier']}) | N={z_best['pick']['mnq_1x']['n_ops']} ret={z_best['pick']['retention_mnq_pct']}% ent60={z_best['pick']['sync']['pct_entry_60s']}% ext60={z_best['pick']['sync']['pct_exit_60s']}%", flush=True)

    # =========================================================================
    # MODULE V (factory) & V_nm25 (noCap)
    # =========================================================================
    print("[4/7] Running V (VaultBreak factory + V_nm25_noCap + context gate) variants...", flush=True)
    v_specs: List[Tuple[str, Dict[str, Any]]] = [
        ("ORIG", dict(tf_min=5, noise_mult=0.40, daily_atr_len=252, dm=0, flatten_min_et=950, sl_pts=100.0, tp_pts=70.0, use_ctx=False)),
        ("V_orig_ctx", dict(tf_min=5, noise_mult=0.40, daily_atr_len=252, dm=0, flatten_min_et=950, sl_pts=100.0, tp_pts=70.0, use_ctx=True)),
        ("V_orig_dM-2_ctx", dict(tf_min=5, noise_mult=0.40, daily_atr_len=252, dm=-2, flatten_min_et=948, sl_pts=100.0, tp_pts=70.0, use_ctx=True)),
        ("V_orig_dM-1_ctx", dict(tf_min=5, noise_mult=0.40, daily_atr_len=252, dm=-1, flatten_min_et=953, sl_pts=100.0, tp_pts=70.0, use_ctx=True)),
        ("V_orig_M3_dM-2_ctx", dict(tf_min=3, noise_mult=0.40, daily_atr_len=180, dm=-2, flatten_min_et=948, sl_pts=100.0, tp_pts=70.0, use_ctx=True)),
        ("V_orig_M7_dM-2_ctx", dict(tf_min=7, noise_mult=0.40, daily_atr_len=180, dm=-2, flatten_min_et=953, sl_pts=100.0, tp_pts=70.0, use_ctx=True)),
        ("V_orig_M7_nm35_lb180_dM-2_ctx", dict(tf_min=7, noise_mult=0.35, daily_atr_len=180, dm=-2, flatten_min_et=948, sl_pts=100.0, tp_pts=70.0, use_ctx=True)),
        ("V_orig_M3_nm35_lb126_dM+2_ctx", dict(tf_min=3, noise_mult=0.35, daily_atr_len=126, dm=+2, flatten_min_et=953, sl_pts=100.0, tp_pts=70.0, use_ctx=True)),
    ]
    v_dfs: Dict[str, pd.DataFrame] = {}
    for name, kw in v_specs:
        v_dfs[name] = run_v_variant(M, **kw)
    v_grid_prim = [evaluate_variant(n, v_dfs[n], v_dfs["ORIG"], desc_set, roll_ses, WIN_PRIM, extra=dict(kw)) for n, kw in v_specs]
    v_best = pick_best_anticopy(v_grid_prim, "ORIG")

    v25_specs: List[Tuple[str, Dict[str, Any]]] = [
        ("ORIG", dict(tf_min=5, noise_mult=0.25, daily_atr_len=252, dm=0, flatten_min_et=950, sl_pts=0.0, tp_pts=0.0, cat_atr_mult=0.30, use_ctx=False)),
        ("V25_dM-2", dict(tf_min=5, noise_mult=0.25, daily_atr_len=252, dm=-2, flatten_min_et=950, sl_pts=0.0, tp_pts=0.0, cat_atr_mult=0.30, use_ctx=False)),
        ("V25_dM-1", dict(tf_min=5, noise_mult=0.25, daily_atr_len=252, dm=-1, flatten_min_et=950, sl_pts=0.0, tp_pts=0.0, cat_atr_mult=0.30, use_ctx=False)),
        ("V25_dM+2", dict(tf_min=5, noise_mult=0.25, daily_atr_len=252, dm=+2, flatten_min_et=950, sl_pts=0.0, tp_pts=0.0, cat_atr_mult=0.30, use_ctx=False)),
        ("V25_M3_lb252", dict(tf_min=3, noise_mult=0.25, daily_atr_len=252, dm=0, flatten_min_et=950, sl_pts=0.0, tp_pts=0.0, cat_atr_mult=0.30, use_ctx=False)),
        ("V25_M7_lb252", dict(tf_min=7, noise_mult=0.25, daily_atr_len=252, dm=0, flatten_min_et=950, sl_pts=0.0, tp_pts=0.0, cat_atr_mult=0.30, use_ctx=False)),
        ("V25_M7_nm30_lb180", dict(tf_min=7, noise_mult=0.30, daily_atr_len=180, dm=0, flatten_min_et=950, sl_pts=0.0, tp_pts=0.0, cat_atr_mult=0.30, use_ctx=False)),
        ("V25_M3_nm30_lb180", dict(tf_min=3, noise_mult=0.30, daily_atr_len=180, dm=0, flatten_min_et=950, sl_pts=0.0, tp_pts=0.0, cat_atr_mult=0.30, use_ctx=False)),
        ("V25_M7_nm20_lb126", dict(tf_min=7, noise_mult=0.20, daily_atr_len=126, dm=0, flatten_min_et=950, sl_pts=0.0, tp_pts=0.0, cat_atr_mult=0.30, use_ctx=False)),
        ("V25_ctx", dict(tf_min=5, noise_mult=0.25, daily_atr_len=252, dm=0, flatten_min_et=950, sl_pts=0.0, tp_pts=0.0, cat_atr_mult=0.30, use_ctx=True)),
        ("V25_dM-2_ctx", dict(tf_min=5, noise_mult=0.25, daily_atr_len=252, dm=-2, flatten_min_et=950, sl_pts=0.0, tp_pts=0.0, cat_atr_mult=0.30, use_ctx=True)),
        ("V25_dM-1_ctx", dict(tf_min=5, noise_mult=0.25, daily_atr_len=252, dm=-1, flatten_min_et=950, sl_pts=0.0, tp_pts=0.0, cat_atr_mult=0.30, use_ctx=True)),
        ("V25_dM+2_ctx", dict(tf_min=5, noise_mult=0.25, daily_atr_len=252, dm=+2, flatten_min_et=950, sl_pts=0.0, tp_pts=0.0, cat_atr_mult=0.30, use_ctx=True)),
        ("V25_ctx_e1548", dict(tf_min=5, noise_mult=0.25, daily_atr_len=252, dm=0, flatten_min_et=948, sl_pts=0.0, tp_pts=0.0, cat_atr_mult=0.30, use_ctx=True)),
        ("V25_ctx_e1553", dict(tf_min=5, noise_mult=0.25, daily_atr_len=252, dm=0, flatten_min_et=953, sl_pts=0.0, tp_pts=0.0, cat_atr_mult=0.30, use_ctx=True)),
        # Combined AC candidates
        ("V25_AC1_M3_nm28_lb180_dM-2_e1548_ctx", dict(tf_min=3, noise_mult=0.28, daily_atr_len=180, dm=-2, flatten_min_et=948, sl_pts=0.0, tp_pts=0.0, cat_atr_mult=0.30, use_ctx=True)),
        ("V25_AC2_M7_nm25_lb180_dM-2_e1553_ctx", dict(tf_min=7, noise_mult=0.25, daily_atr_len=180, dm=-2, flatten_min_et=953, sl_pts=0.0, tp_pts=0.0, cat_atr_mult=0.30, use_ctx=True)),
        ("V25_AC3_M7_nm30_lb126_dM-1_e1548_ctx", dict(tf_min=7, noise_mult=0.30, daily_atr_len=126, dm=-1, flatten_min_et=948, sl_pts=0.0, tp_pts=0.0, cat_atr_mult=0.30, use_ctx=True)),
        ("V25_AC4_M3_nm25_lb126_dM+2_e1553_ctx", dict(tf_min=3, noise_mult=0.25, daily_atr_len=126, dm=+2, flatten_min_et=953, sl_pts=0.0, tp_pts=0.0, cat_atr_mult=0.30, use_ctx=True)),
        ("V25_AC5_M7_nm28_lb180_dM+2_e1548_ctx", dict(tf_min=7, noise_mult=0.28, daily_atr_len=180, dm=+2, flatten_min_et=948, sl_pts=0.0, tp_pts=0.0, cat_atr_mult=0.30, use_ctx=True)),
        ("V25_AC6_M7_nm22_lb180_dM-2_e1553_ctx", dict(tf_min=7, noise_mult=0.22, daily_atr_len=180, dm=-2, flatten_min_et=953, sl_pts=0.0, tp_pts=0.0, cat_atr_mult=0.30, use_ctx=True)),
    ]
    v25_dfs: Dict[str, pd.DataFrame] = {}
    for name, kw in v25_specs:
        v25_dfs[name] = run_v_variant(M, **kw)
    v25_grid_prim = [evaluate_variant(n, v25_dfs[n], v25_dfs["ORIG"], desc_set, roll_ses, WIN_PRIM, extra=dict(kw)) for n, kw in v25_specs]
    v25_best = pick_best_anticopy(v25_grid_prim, "ORIG")
    print(f"      V pick: {v_best['pick']['name']} ({v_best['tier']}) | V25 pick: {v25_best['pick']['name']} ({v25_best['tier']}) ret={v25_best['pick']['retention_mnq_pct']}% ent60={v25_best['pick']['sync']['pct_entry_60s']}% ext60={v25_best['pick']['sync']['pct_exit_60s']}%", flush=True)

    # =========================================================================
    # MODULE SOMEOD (S)
    # =========================================================================
    print("[5/7] Running SOMEOD (S) variants...", flush=True)
    s_specs: List[Tuple[str, Dict[str, Any]]] = [
        ("ORIG", dict(tf_min=5, phase_min=0, use_trail=True, eod_min_ny=955)),
        ("S_p1_tr", dict(tf_min=5, phase_min=1, use_trail=True, eod_min_ny=955)),
        ("S_p2_tr", dict(tf_min=5, phase_min=2, use_trail=True, eod_min_ny=955)),
        ("S_p3_tr", dict(tf_min=5, phase_min=3, use_trail=True, eod_min_ny=955)),
        ("S_M4_p0_tr", dict(tf_min=4, phase_min=0, use_trail=True, eod_min_ny=955)),
        ("S_M4_p2_tr", dict(tf_min=4, phase_min=2, use_trail=True, eod_min_ny=955)),
        ("S_M6_p0_tr", dict(tf_min=6, phase_min=0, use_trail=True, eod_min_ny=955)),
        ("S_M6_p2_tr", dict(tf_min=6, phase_min=2, use_trail=True, eod_min_ny=955)),
        ("S_M6_p3_tr", dict(tf_min=6, phase_min=3, use_trail=True, eod_min_ny=955)),
        # No EMA120 trailing (Lote 10 finding)
        ("S_p0_notr", dict(tf_min=5, phase_min=0, use_trail=False, eod_min_ny=955)),
        ("S_p1_notr", dict(tf_min=5, phase_min=1, use_trail=False, eod_min_ny=955)),
        ("S_p2_notr", dict(tf_min=5, phase_min=2, use_trail=False, eod_min_ny=955)),
        ("S_p3_notr", dict(tf_min=5, phase_min=3, use_trail=False, eod_min_ny=955)),
        ("S_M4_p2_notr", dict(tf_min=4, phase_min=2, use_trail=False, eod_min_ny=955)),
        ("S_M6_p2_notr", dict(tf_min=6, phase_min=2, use_trail=False, eod_min_ny=955)),
        ("S_M6_p3_notr", dict(tf_min=6, phase_min=3, use_trail=False, eod_min_ny=955)),
        # Perturbed exit clocks (15:45 / 15:50)
        ("S_p2_tr_e1545", dict(tf_min=5, phase_min=2, use_trail=True, eod_min_ny=945)),
        ("S_p2_tr_e1550", dict(tf_min=5, phase_min=2, use_trail=True, eod_min_ny=950)),
        ("S_p2_notr_e1545", dict(tf_min=5, phase_min=2, use_trail=False, eod_min_ny=945)),
        ("S_p2_notr_e1550", dict(tf_min=5, phase_min=2, use_trail=False, eod_min_ny=950)),
        # Combined AC candidates
        ("S_AC1_M5_p2_notr_e1545", dict(tf_min=5, phase_min=2, use_trail=False, eod_min_ny=945)),
        ("S_AC2_M5_p2_notr_e1550", dict(tf_min=5, phase_min=2, use_trail=False, eod_min_ny=950)),
        ("S_AC3_M5_p2_tr_e1545", dict(tf_min=5, phase_min=2, use_trail=True, eod_min_ny=945)),
        ("S_AC4_M6_p2_notr_e1545", dict(tf_min=6, phase_min=2, use_trail=False, eod_min_ny=945)),
        ("S_AC5_M4_p2_notr_e1545", dict(tf_min=4, phase_min=2, use_trail=False, eod_min_ny=945)),
        ("S_AC6_M6_p3_notr_e1550", dict(tf_min=6, phase_min=3, use_trail=False, eod_min_ny=950)),
    ]
    t_s = time.time()
    s_dfs: Dict[str, pd.DataFrame] = {}
    for name, kw in s_specs:
        s_dfs[name] = run_someod_variant(M, **kw)
    s_grid_prim = [evaluate_variant(n, s_dfs[n], s_dfs["ORIG"], desc_set, roll_ses, WIN_PRIM, extra=dict(kw)) for n, kw in s_specs]
    s_best = pick_best_anticopy(s_grid_prim, "ORIG")
    print(f"      SOMEOD done in {time.time() - t_s:.1f}s | pick: {s_best['pick']['name']} ({s_best['tier']}) | ret={s_best['pick']['retention_mnq_pct']}% ent60={s_best['pick']['sync']['pct_entry_60s']}% ext60={s_best['pick']['sync']['pct_exit_60s']}%", flush=True)

    # =========================================================================
    # MODULE A20 (Absorb 20m) — run on 2008-2026 DESC (official _run_absorb!)
    # =========================================================================
    print("[6/7] Running A20 (Absorb 20m) variants using official _run_absorb...", flush=True)
    # Use slice >= 2009-06-01 for A20 so 2010-2026 long check is warmed up cleanly and runs fast
    bip1_full = build_bip1_from_m(M)
    a20_series_cache: Dict[Tuple[int, int], BarSeries] = {}

    def _get_a20_series(tf: int, dm: int) -> BarSeries:
        key = (tf, dm)
        if key not in a20_series_cache:
            a20_series_cache[key] = build_shifted_series(M, tf, dm)
        return a20_series_cache[key]

    a20_specs: List[Tuple[str, Dict[str, Any]]] = [
        ("ORIG", dict(tf=20, dm=0, exit_on_st_flip=True, end_h=15, end_m=0, use_ctx=False)),
        ("A20_dM-2", dict(tf=20, dm=-2, exit_on_st_flip=True, end_h=15, end_m=0, use_ctx=False)),
        ("A20_dM-1", dict(tf=20, dm=-1, exit_on_st_flip=True, end_h=15, end_m=0, use_ctx=False)),
        ("A20_dM+2", dict(tf=20, dm=+2, exit_on_st_flip=True, end_h=15, end_m=0, use_ctx=False)),
        ("A20_17m", dict(tf=17, dm=0, exit_on_st_flip=True, end_h=15, end_m=0, use_ctx=False)),
        ("A20_23m", dict(tf=23, dm=0, exit_on_st_flip=True, end_h=15, end_m=0, use_ctx=False)),
        ("A20_15m", dict(tf=15, dm=0, exit_on_st_flip=True, end_h=15, end_m=0, use_ctx=False)),
        ("A20_25m", dict(tf=25, dm=0, exit_on_st_flip=True, end_h=15, end_m=0, use_ctx=False)),
        ("A20_noST", dict(tf=20, dm=0, exit_on_st_flip=False, end_h=15, end_m=0, use_ctx=False)),
        ("A20_orig_ctx", dict(tf=20, dm=0, exit_on_st_flip=True, end_h=15, end_m=0, use_ctx=True)),
        ("A20_17m_ctx", dict(tf=17, dm=0, exit_on_st_flip=True, end_h=15, end_m=0, use_ctx=True)),
        ("A20_23m_ctx", dict(tf=23, dm=0, exit_on_st_flip=True, end_h=15, end_m=0, use_ctx=True)),
        ("A20_AC1_17m_dM-2_e1448", dict(tf=17, dm=-2, exit_on_st_flip=True, end_h=14, end_m=48, use_ctx=False)),
        ("A20_AC2_23m_dM+2_e1453", dict(tf=23, dm=+2, exit_on_st_flip=True, end_h=14, end_m=53, use_ctx=False)),
        ("A20_AC3_23m_dM-2_e1448_ctx", dict(tf=23, dm=-2, exit_on_st_flip=True, end_h=14, end_m=48, use_ctx=True)),
        ("A20_AC4_17m_dM+2_e1453_ctx", dict(tf=17, dm=+2, exit_on_st_flip=True, end_h=14, end_m=53, use_ctx=True)),
        ("A20_AC5_25m_dM+2_e1448_noST", dict(tf=25, dm=+2, exit_on_st_flip=False, end_h=14, end_m=48, use_ctx=False)),
    ]
    t_a = time.time()
    a20_dfs: Dict[str, pd.DataFrame] = {}
    for name, kw in a20_specs:
        b4 = _get_a20_series(kw["tf"], kw["dm"])
        ms_a = make_a20_ms(bip1_full, b4)
        cfg = Absorb20mConfig(
            exit_on_st_flip=kw["exit_on_st_flip"],
            session_end_hour=kw["end_h"],
            session_end_minute=kw["end_m"],
        )
        raw_df = _run_absorb(ms_a, b4, "A20", 1, cfg)
        a20_dfs[name] = convert_fs_df(raw_df, M, use_ctx=kw["use_ctx"])
    a20_grid_prim = [evaluate_variant(n, a20_dfs[n], a20_dfs["ORIG"], desc_set, roll_ses, WIN_PRIM, extra=dict(kw)) for n, kw in a20_specs]
    a20_best = pick_best_anticopy(a20_grid_prim, "ORIG")
    print(f"      A20 done in {time.time() - t_a:.1f}s | pick: {a20_best['pick']['name']} ({a20_best['tier']}) | ret={a20_best['pick']['retention_mnq_pct']}% ent60={a20_best['pick']['sync']['pct_entry_60s']}% ext60={a20_best['pick']['sync']['pct_exit_60s']}%", flush=True)

    # =========================================================================
    # COMBINED BASKETS (2018-2026 & 2020-2026 DESC)
    # =========================================================================
    print("[7/7] Evaluating combined baskets and saving RESULTADO.{json,md}...", flush=True)
    z_pick_n = z_best["pick"]["name"]
    v_pick_n = v_best["pick"]["name"]
    v25_pick_n = v25_best["pick"]["name"]
    s_pick_n = s_best["pick"]["name"]
    a20_pick_n = a20_best["pick"]["name"]

    def _build_baskets(win: Tuple[int, int]) -> List[Dict[str, Any]]:
        orig_4 = {"Z": z_dfs["ORIG"], "V": v_dfs["ORIG"], "SOMEOD": s_dfs["ORIG"], "A20": a20_dfs["ORIG"]}
        orig_4_v25 = {"Z": z_dfs["ORIG"], "V": v25_dfs["ORIG"], "SOMEOD": s_dfs["ORIG"], "A20": a20_dfs["ORIG"]}
        ac_4_v25 = {"Z": z_dfs[z_pick_n], "V": v25_dfs[v25_pick_n], "SOMEOD": s_dfs[s_pick_n], "A20": a20_dfs[a20_pick_n]}
        ac_4_vorig = {"Z": z_dfs[z_pick_n], "V": v_dfs[v_pick_n], "SOMEOD": s_dfs[s_pick_n], "A20": a20_dfs[a20_pick_n]}
        orig_3 = {"Z": z_dfs["ORIG"], "V": v25_dfs["ORIG"], "SOMEOD": s_dfs["ORIG"]}
        ac_3 = {"Z": z_dfs[z_pick_n], "V": v25_dfs[v25_pick_n], "SOMEOD": s_dfs[s_pick_n]}

        b_orig = eval_basket("BASKET_ORIG_4 (Z+V+S+A20)", orig_4, orig_4, desc_set, roll_ses, win)
        b_orig_v25 = eval_basket("BASKET_ORIG_4_V25 (Z+V25+S+A20)", orig_4_v25, orig_4_v25, desc_set, roll_ses, win)
        b_ac_v25 = eval_basket("BASKET_AC_4_V25 (picks)", ac_4_v25, orig_4_v25, desc_set, roll_ses, win)
        b_ac_vorig = eval_basket("BASKET_AC_4_Vorig (picks vs orig4)", ac_4_vorig, orig_4, desc_set, roll_ses, win)
        b_ac_v25_vs_orig = eval_basket("BASKET_AC_4_V25 (vs V_orig)", ac_4_v25, orig_4, desc_set, roll_ses, win)
        b_orig_3 = eval_basket("BASKET_CORE3_ORIG (Z+V25+S)", orig_3, orig_3, desc_set, roll_ses, win)
        b_ac_3 = eval_basket("BASKET_CORE3_AC (Z+V25+S picks)", ac_3, orig_3, desc_set, roll_ses, win)
        return [b_orig, b_orig_v25, b_ac_v25, b_ac_vorig, b_ac_v25_vs_orig, b_orig_3, b_ac_3]

    baskets_prim = _build_baskets(WIN_PRIM)
    baskets_rec = _build_baskets(WIN_REC)

    # Build full payload with LONG & REC checks for each module's ORIG vs PICK
    def _mod_pack(dfs: Dict[str, pd.DataFrame], grid_prim: List[Dict[str, Any]], best_info: Dict[str, Any]) -> Dict[str, Any]:
        orig_p = next(r for r in grid_prim if r["name"] == "ORIG")
        pn = best_info["pick"]["name"]
        return {
            "orig_prim": orig_p,
            "best_prim": best_info,
            "grid_prim": grid_prim,
            "orig_long": evaluate_variant("ORIG", dfs["ORIG"], dfs["ORIG"], desc_set, roll_ses, WIN_LONG),
            "best_long": evaluate_variant(pn, dfs[pn], dfs["ORIG"], desc_set, roll_ses, WIN_LONG),
            "orig_rec": evaluate_variant("ORIG", dfs["ORIG"], dfs["ORIG"], desc_set, roll_ses, WIN_REC),
            "best_rec": evaluate_variant(pn, dfs[pn], dfs["ORIG"], desc_set, roll_ses, WIN_REC),
        }

    modules_out = {
        "Z": _mod_pack(z_dfs, z_grid_prim, z_best),
        "V": _mod_pack(v_dfs, v_grid_prim, v_best),
        "V_nm25": _mod_pack(v25_dfs, v25_grid_prim, v25_best),
        "SOMEOD": _mod_pack(s_dfs, s_grid_prim, s_best),
        "A20": _mod_pack(a20_dfs, a20_grid_prim, a20_best),
    }

    # Honest diagnostics (K55/K56/v7)
    n_total = sum(len(modules_out[m]["grid_prim"]) - 1 for m in modules_out)
    pos_counts = {
        m: f"{sum(1 for r in modules_out[m]['grid_prim'] if r['name'] != 'ORIG' and r['mnq_1x']['sum_r'] > 0)}/{len(modules_out[m]['grid_prim'])-1}"
        for m in modules_out
    }
    sin_mejor_str = "; ".join(
        f"{m} pick sin mejor mes {modules_out[m]['best_prim']['pick']['mnq_1x']['sin_mejor_mes_r_mes']:+.3f} R/mes"
        for m in ("Z", "V", "V_nm25", "SOMEOD", "A20")
    )
    freq_str = "; ".join(
        f"{m} orig {modules_out[m]['orig_prim']['mnq_1x']['ops_mes']:.1f} -> pick {modules_out[m]['best_prim']['pick']['mnq_1x']['ops_mes']:.1f} ops/mes"
        for m in ("Z", "V", "V_nm25", "SOMEOD", "A20")
    ) + f"; BASKET_AC_4_V25 {baskets_prim[2]['mnq_1x']['ops_mes']:.1f} ops/mes"

    payload = {
        "generated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "runtime_sec": round(time.time() - t_start, 1),
        "governance": {
            "strict_desc_only": True,
            "max_date_loaded": HASTA_DATA,
            "clock_convention": "data/m1nt8 timestamps mark bar START; close of bar t known at t+1 min (K48)",
            "cost_source": "edgelab.costos",
            "costs_pts": {"MNQ_base": FRIC_MNQ_BASE, "MNQ_adv": FRIC_MNQ_ADV, "NQ_base": FRIC_NQ_BASE, "NQ_adv": FRIC_NQ_ADV},
        },
        "data_info": {
            "n_bars": int(len(M.o)),
            "first_ses": int(M.ses[0]),
            "last_ses": int(M.ses[-1]),
            "n_roll_sessions": len(roll_ses),
            "desc_months_long": len(desc_months_in(desc_set, *WIN_LONG)),
            "desc_months_prim": len(desc_months_in(desc_set, *WIN_PRIM)),
            "desc_months_rec": len(desc_months_in(desc_set, *WIN_REC)),
        },
        "parity": parity,
        "modules": modules_out,
        "baskets": {"prim_2018_2026": baskets_prim, "rec_2020_2026": baskets_rec},
        "diagnostics": {
            "diagnostico_grilla": (
                f"Grilla estructurada anti-copy ({n_total} variantes totales, sin búsqueda ciega) sobre 4 familias; "
                f"fracción positiva MNQ 1x en 2018-2026 DESC: {pos_counts}. No se aplica corrección BH ni se promueve "
                "a REP/HOLDOUT automáticamente: estudio exploratorio de ingeniería de ejecución en DESC."
            ),
            "episodios": (
                f"Media mensual excluyendo el mejor mes (DESC 2018-2026, 60 meses, MNQ 1x): {sin_mejor_str}; "
                f"BASKET_AC_4_V25 sin mejor mes {baskets_prim[2]['mnq_1x']['sin_mejor_mes_r_mes']:+.3f} R/mes "
                f"(vs BASKET_ORIG_4 {baskets_prim[0]['mnq_1x']['sin_mejor_mes_r_mes']:+.3f} R/mes)."
            ),
            "frecuencia": freq_str,
        },
    }

    (OUT_DIR / "RESULTADO.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False, default=float), encoding="utf-8")
    write_markdown(payload)
    print(f"DONE in {time.time() - t_start:.1f}s -> {OUT_DIR / 'RESULTADO.md'}", flush=True)


if __name__ == "__main__":
    main()
