#!/usr/bin/env python3
"""Round 2 Anti-Copy-Trading Engineering for FundedSync modules T, R, W, N.

Redesigned around each module's proven profit-bearing mechanism
(docs/research/mecanismos_trz_20261212/RESULTADO.md,
 docs/research/fundedsync_post_il_20261122/RESULTADO.md,
 tools/ruptura_previa_indagar.py canonical CONTEXTO_RUPTURA with RTH slice(62, 88)).

Strict governance:
- Strictly DESC ONLY (a5_bloque(ses) == 'DESC', < 2026-10-01).
  NEVER reads REP, HOLDOUT, EMBARGO, TERMINAL, or docs/research/HOLDOUT_VENTANAS.jsonl.
- Clock rule (docs/incidents/RELOJ_M1_NT8_INICIO_2026-12-25.md):
  data/m1nt8 bar timestamps mark bar START; close of bar t is known at t + 60s.
- Gap rule (docs/incidents/RANGO_MEDIO_CRUZA_HUECOS_DESC_2026-12-25.md):
  daily ATR20 / sesion20 / Donchian for all R2 signals computed strictly over
  contiguous DESC segments (M.contigua reset when gap > 5 calendar days).
- Roll exclusion (K68): excludes CME roll sessions (M.empalme) and next session
  plus FTM roll/degraded calendars for R2 modules.
- Canonical costs from edgelab.costos (NQ, MNQ, ES, MES; base & adverso).
  Limit fills (none needed in R2 core) would pay full taker friction.
- Does NOT modify any existing repo file or copy vendor source code.

Outputs ONLY:
- docs/research/fundedsync_anticopy_r2_trwn_20261225/RESULTADO.md
- docs/research/fundedsync_anticopy_r2_trwn_20261225/RESULTADO.json
- docs/research/fundedsync_anticopy_r2_trwn_20261225/DAILY_R.json
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab import costos
from edgelab.holdout import a5_bloque
from edgelab.research import diagnostico_grilla as DG
from edgelab.research.fundedsyncstack import AtrPhaseConfig, FtmConfig, NDayConfig, VwapCrossConfig
from edgelab.research.fundedsyncstack.modulos_w_n_t import (
    FTM_CONTRACT_ROLL_EXCLUSION_DATE_KEYS,
    FTM_DEGRADED_DATA_EXCLUSION_DATE_KEYS,
)
from edgelab.sdk import senales as Q

# Reuse exact verified Round 1 helpers (read-only import)
import importlib.util

_R1_PATH = ROOT / "tools" / "fundedsync_anticopy_tr.py"
_spec = importlib.util.spec_from_file_location("fundedsync_anticopy_tr", str(_R1_PATH))
_r1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_r1)

_NS_PER_MIN = 60 * 1_000_000_000
_NS_PER_SEC = 1_000_000_000

OUT_DIR = ROOT / "docs" / "research" / "fundedsync_anticopy_r2_trwn_20261225"
DATA_DIR = ROOT / "data" / "m1nt8"

# Windows strictly DESC (< 2026-10-01)
WIN_46 = (20200102, 20260731)  # Primary: 46m DESC (exact Round 1 Group A match)
WIN_60 = (20180102, 20260731)  # Extended common: 60m DESC (1:1 Group B match)
WIN_116 = (20100104, 20260731)  # Long sanity check: 2010-2026 DESC (116m)

EVAL_START_LONG = 20100101
EVAL_END_EXCL = 20261001

EXTRA_EXCLUSIONS = frozenset(FTM_CONTRACT_ROLL_EXCLUSION_DATE_KEYS) | frozenset(FTM_DEGRADED_DATA_EXCLUSION_DATE_KEYS)


# ---------------------------------------------------------------------------
# Timestamp helpers: exact bar_close_utc_ns from session YYYYMMDD & ET minute
# ---------------------------------------------------------------------------

def _et_bar_close_ns(trade_date_arr: np.ndarray, close_min_et: np.ndarray) -> np.ndarray:
    """Convert (YYYYMMDD ET date, close minute of day ET) -> exact UTC epoch ns."""
    y = trade_date_arr // 10000
    m = (trade_date_arr // 100) % 100
    d = trade_date_arr % 100
    # Convert civil date -> Unix days (Howard Hinnant inverse)
    yy = y - (m <= 2).astype(np.int64)
    era = np.floor_divide(yy, 400)
    yoe = yy - era * 400
    mp = m + np.where(m > 2, -3, 9)
    doy = np.floor_divide(153 * mp + 2, 5) + d - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    days = era * 146097 + doe - 719468
    local_sec = days * 86400 + close_min_et.astype(np.int64) * 60
    # Approximate UTC with EST (+5h), then verify against DST transitions in UTC
    approx_utc_ns = (local_sec + 5 * 3600) * _NS_PER_SEC
    idx_est = np.searchsorted(_r1._ET_TRANS, approx_utc_ns, side="right")
    off_est = np.where((idx_est & 1) == 1, -4 * 3600, -5 * 3600).astype(np.int64)
    # Exact UTC sec: try both -4h and -5h; EDT applies if utc_sec is inside DST
    cand_edt_ns = (local_sec + 4 * 3600) * _NS_PER_SEC
    idx_edt = np.searchsorted(_r1._ET_TRANS, cand_edt_ns, side="right")
    is_edt = (idx_edt & 1) == 1
    utc_sec = np.where(is_edt, local_sec + 4 * 3600, local_sec + 5 * 3600)
    return utc_sec.astype(np.int64) * _NS_PER_SEC


def _assert_et_ns_exact() -> None:
    samples = [
        (20200309, 571),  # day after spring DST
        (20200102, 571),  # EST
        (20200715, 960),  # EDT
        (20201102, 947),  # day after fall DST
        (20240614, 586),
        (20260731, 943),
    ]
    td = np.array([s[0] for s in samples], dtype=np.int64)
    cm = np.array([s[1] for s in samples], dtype=np.int64)
    got = _et_bar_close_ns(td, cm)
    for k, (d, m) in enumerate(samples):
        dt_et = dt.datetime(d // 10000, (d // 100) % 100, d % 100, m // 60, m % 60, tzinfo=_r1._TZ_ET)
        exp = int(dt_et.timestamp()) * _NS_PER_SEC
        assert int(got[k]) == exp, f"Mismatch {d} {m}: {got[k]} vs {exp}"


# ---------------------------------------------------------------------------
# Gap-safe, strictly DESC causal context & features (canonical RTH slice(62,88))
# ---------------------------------------------------------------------------

def _build_desc_features(M: Q.Mercado, noche_thr: float = 0.1, memoria: int = 250) -> Dict[str, np.ndarray]:
    """Build canonical CONTEXTO_RUPTURA + causal daily features strictly on DESC M.

    Uses RTH window slice(62, 88) = 09:30-16:00 NY for yesterday's EMA20 touches,
    matching tools/ruptura_previa_indagar.py verbatim.
    Rolling ranges (sesion20, atr20) use media_previa (gap-safe across DESC gaps).
    """
    n = len(M.ses)
    t = Q.COLUMNAS_MIN // 15
    C15 = pd.DataFrame(M.C).ffill(axis=1).to_numpy()[:, 14::15]
    ema15 = pd.DataFrame(C15.T).ewm(span=20, adjust=False).mean().to_numpy().T
    w = slice(62, 88)  # 09:30 - 16:00 NY (canonical RTH!)
    H15 = np.where(np.isfinite(M.H), M.H, -np.inf).reshape(n, t, 15).max(2)
    L15 = np.where(np.isfinite(M.L), M.L, np.inf).reshape(n, t, 15).min(2)
    touches_today = ((H15[:, w] >= ema15[:, w]) & (L15[:, w] <= ema15[:, w])).sum(1).astype(float)
    # Gap-safe previous session touches (NaN right after a DESC gap)
    ayer_touches = np.where(M.contigua, np.r_[np.nan, touches_today[:-1]], np.nan)
    pct_fn = lambda x: pd.Series(x).rolling(memoria, min_periods=60).rank(pct=True).to_numpy()
    ayer_pct = pct_fn(ayer_touches)

    cboe = Q._cboe()
    vix_chg = Q._de_la_vispera(M, cboe["vix_close"].dropna().pct_change(), dias=5)
    vix_pct = pct_fn(vix_chg)

    u_ses20 = Q.ancho_sesion(M)  # gap-safe media_previa(range, M.contigua, 20, 10)
    # Gap-safe unadjusted daily range/TR & ATR20 with min_periods=10 (matches RANGO_MEDIO incident doc: loses first 10 ses/tramo)
    from edgelab.sdk.datos import media_previa as _media_previa
    with np.errstate(all="ignore"):
        ses_h_raw = np.nanmax(M.H, axis=1)
        ses_l_raw = np.nanmin(M.L, axis=1)
    # Use last finite close per session (unadjusted) for true range
    cf_ses = pd.DataFrame(M.C).ffill(axis=1).to_numpy()[:, -1]
    tr_raw = ses_h_raw - ses_l_raw
    for i in range(1, n):
        if M.contigua[i] and (not M.empalme[i]) and np.isfinite(cf_ses[i - 1]) and np.isfinite(ses_h_raw[i]) and np.isfinite(ses_l_raw[i]):
            tr_raw[i] = max(ses_h_raw[i] - ses_l_raw[i], abs(ses_h_raw[i] - cf_ses[i - 1]), abs(ses_l_raw[i] - cf_ses[i - 1]))
    atr20 = _media_previa(np.where(tr_raw > 0, tr_raw, np.nan), M.contigua, 20, 10)

    # Overnight return (18:00 ET prev -> 09:30 ET)
    r_noche = (M.ultimo(570) - M.primera(M.O, Q.M0, 60)) / u_ses20

    ayer_ok = np.isfinite(ayer_pct) & (ayer_pct > 0.5)
    vix_ok = np.isfinite(vix_pct) & (vix_pct < 0.6)
    noche_L = np.isfinite(r_noche) & (r_noche > noche_thr)
    noche_S = np.isfinite(r_noche) & (r_noche < -noche_thr)
    valid_ctx = np.isfinite(ayer_pct) & np.isfinite(vix_pct) & np.isfinite(r_noche) & np.isfinite(u_ses20) & (u_ses20 > 0)

    score_L = ayer_ok.astype(np.int8) + vix_ok.astype(np.int8) + noche_L.astype(np.int8)
    score_S = ayer_ok.astype(np.int8) + vix_ok.astype(np.int8) + noche_S.astype(np.int8)

    # Gap-safe daily RTH close (15:59 close -> 16:00 ET) for trend & ridge features
    i_rth_open = M.col(570)
    i_rth_close = M.col(959)
    rth_open = M.O[:, i_rth_open]
    # Use last finite close in [945, 959] without empty-slice warnings
    rth_close_tail = pd.DataFrame(M.C[:, M.col(930):M.col(960)]).ffill(axis=1).to_numpy()[:, -1]
    rth_close = np.where(np.isfinite(M.C[:, i_rth_close]), M.C[:, i_rth_close], rth_close_tail)

    # Gap-safe lagged returns (only finite when contiguous k sessions back)
    seg_id = np.cumsum(~np.asarray(M.contigua, bool))
    prev_c = np.full(n, np.nan)
    prev_o = np.full(n, np.nan)
    ret_5d = np.full(n, np.nan)
    ret_20d = np.full(n, np.nan)
    prev_rth_ret = np.full(n, np.nan)
    for i in range(1, n):
        if seg_id[i] == seg_id[i - 1]:
            prev_c[i] = rth_close[i - 1]
            prev_o[i] = rth_open[i - 1]
            if prev_o[i] > 0 and np.isfinite(prev_c[i]):
                prev_rth_ret[i] = (prev_c[i] - prev_o[i]) / prev_o[i] * 1e4
        if i >= 6 and seg_id[i - 1] == seg_id[i - 6]:
            if rth_close[i - 6] > 0 and np.isfinite(rth_close[i - 1]):
                ret_5d[i] = (rth_close[i - 1] - rth_close[i - 6]) / rth_close[i - 6] * 1e4
        if i >= 21 and seg_id[i - 1] == seg_id[i - 21]:
            if rth_close[i - 21] > 0 and np.isfinite(rth_close[i - 1]):
                ret_20d[i] = (rth_close[i - 1] - rth_close[i - 21]) / rth_close[i - 21] * 1e4

    gap_bps = np.where((prev_c > 0) & np.isfinite(rth_open), (rth_open - prev_c) / prev_c * 1e4, np.nan)

    # Gap-safe, roll-safe UNADJUSTED Donchian highs (3d, 5d, 7d, 10d) matching raw M.C price scale!
    emp = np.asarray(M.empalme, bool)
    donchian: Dict[int, np.ndarray] = {}
    for nd in (3, 5, 7, 10):
        arr = np.full(n, np.nan)
        for i in range(nd, n):
            if seg_id[i] == seg_id[i - nd] and not np.any(emp[i - nd + 1:i + 1]):
                w_h = ses_h_raw[i - nd:i]
                if np.all(np.isfinite(w_h)):
                    arr[i] = float(np.max(w_h))
        donchian[nd] = arr

    # Roll & degraded session exclusion mask (K68: roll session + next session)
    emp_next = np.r_[False, emp[:-1]]
    excl_extra = np.isin(M.ses, list(EXTRA_EXCLUSIONS))
    clean_ses = M.contigua & (~emp) & (~emp_next) & (~excl_extra)

    return {
        "u_ses20": u_ses20,
        "atr20": atr20,
        "r_noche": r_noche,
        "ayer_pct": ayer_pct,
        "vix_pct": vix_pct,
        "ayer_ok": ayer_ok,
        "vix_ok": vix_ok,
        "noche_L": noche_L,
        "noche_S": noche_S,
        "score_L": score_L,
        "score_S": score_S,
        "valid_ctx": valid_ctx,
        "seg_id": seg_id,
        "gap_bps": gap_bps,
        "prev_rth_ret": prev_rth_ret,
        "ret_5d": ret_5d,
        "ret_20d": ret_20d,
        "donchian": donchian,
        "ses_l": ses_l_raw,
        "ses_h": ses_h_raw,
        "clean_ses": clean_ses,
        "rth_open": rth_open,
        "rth_close": rth_close,
    }


def _trades_df(rows: List[Dict[str, Any]]) -> pd.DataFrame:
    cols = [
        "module", "trade_date", "side", "weight", "entry_time_utc", "exit_time_utc",
        "entry_price", "exit_price", "risk_pts", "pnl_pts", "exit_name", "instrument",
    ]
    if not rows:
        return pd.DataFrame(columns=cols)
    return pd.DataFrame(rows)[cols].sort_values(["entry_time_utc", "exit_time_utc"], kind="mergesort").reset_index(drop=True)


# ---------------------------------------------------------------------------
# Parameterized full-history (2010-2026 DESC) baseline runners (R1 parity)
# ---------------------------------------------------------------------------

def _run_n_signals_all(md: Dict[str, Any], start_td: int = EVAL_START_LONG, cfg: Optional[NDayConfig] = None) -> List[Dict[str, Any]]:
    cfg = NDayConfig() if cfg is None else cfg
    d_td, d_h, d_l = md["d_td"], md["d_high"], md["d_low"]
    d_hi_map: Dict[int, Tuple[float, float]] = {}
    for i in range(cfg.num_days, len(d_td)):
        d_hi_map[int(d_td[i])] = (float(np.max(d_h[i - cfg.num_days:i])), float(d_h[i - 1] - d_l[i - 1]))
    o_min_et, c_min_et = md["open_min_et"], md["close_min_et"]
    hi_a, lo_a, cl_a, vo_a = md["high"], md["low"], md["close"], md["volume"]
    events: List[Dict[str, Any]] = []
    lb_steps = cfg.vwap_slope_lookback_minutes
    acc_req = cfg.acceptance_confirmation_bars
    fail_req = cfg.failure_confirmation_bars

    for td, (s, e) in md["ses_bounds"].items():
        if td < start_td or td >= EVAL_END_EXCL or a5_bloque(td) != "DESC" or td not in d_hi_map:
            continue
        day_hi, prior_rng = d_hi_map[td]
        rth = np.flatnonzero((o_min_et[s:e + 1] >= 570) & (c_min_et[s:e + 1] <= 960)) + s
        if len(rth) < 20:
            continue
        typ = (hi_a[rth] + lo_a[rth] + cl_a[rth]) / 3.0
        vol = np.maximum(0.0, vo_a[rth])
        cv = np.cumsum(vol)
        vwap = np.where(cv > 0.0, np.cumsum(typ * vol) / np.where(cv > 0.0, cv, 1.0), cl_a[rth])
        acc = fail = 0
        open_sig: Optional[Dict[str, Any]] = None
        for p in range(len(rth)):
            bi = int(rth[p]); cm = int(c_min_et[bi]); cl = float(cl_a[bi])
            if cm >= 960:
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
            if cm >= 945 or p < lb_steps:
                continue
            vw_now, vw_prev = float(vwap[p]), float(vwap[p - lb_steps])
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


def _run_w_signals_all(md: Dict[str, Any], start_td: int = EVAL_START_LONG, cfg: Optional[VwapCrossConfig] = None) -> List[Dict[str, Any]]:
    cfg = VwapCrossConfig() if cfg is None else cfg
    o_min_et, c_min_et = md["open_min_et"], md["close_min_et"]
    hi_a, lo_a, cl_a, vo_a = md["high"], md["low"], md["close"], md["volume"]
    events: List[Dict[str, Any]] = []
    slope_lb = max(1, cfg.vwap_slope_lookback_bars) if cfg.use_vwap_slope_filter else 0
    for td, (s, e) in md["ses_bounds"].items():
        if td < start_td or td >= EVAL_END_EXCL or a5_bloque(td) != "DESC":
            continue
        rth = np.flatnonzero((o_min_et[s:e + 1] >= 570) & (c_min_et[s:e + 1] <= 960)) + s
        if len(rth) < 10:
            continue
        typ = (hi_a[rth] + lo_a[rth] + cl_a[rth]) / 3.0
        vol = np.maximum(0.0, vo_a[rth])
        cv = np.cumsum(vol)
        vwap = np.where(cv > 0.0, np.cumsum(typ * vol) / np.where(cv > 0.0, cv, 1.0), cl_a[rth])
        sig_state = 0
        last_exit_k = -999
        open_sig: Optional[Dict[str, Any]] = None
        for p in range(len(rth)):
            bi = int(rth[p]); cm = int(c_min_et[bi]); cl = float(cl_a[bi]); vw = float(vwap[p])
            if cm >= 960:
                if open_sig is not None:
                    open_sig["forced_exit_idx"] = None
                    events.append(open_sig); open_sig = None
                break
            above, below = cl > vw, cl < vw
            if sig_state == 0:
                if above and cm < 900:
                    sig_state = 1
                    slope_ok = (not cfg.use_vwap_slope_filter) or (p >= slope_lb and vw >= float(vwap[p - slope_lb]))
                    if slope_ok:
                        open_sig = {"sig_idx": bi, "side": 1, "trade_date": td}
                elif below:
                    sig_state = 2
            elif sig_state == 1 and below:
                sig_state = 2
                if open_sig is not None and cfg.exit_on_vwap_cross:
                    open_sig["forced_exit_idx"] = bi + 1
                    events.append(open_sig); open_sig = None; last_exit_k = p
            elif sig_state == 2 and above:
                sig_state = 1
                cd_ok = (not cfg.use_cooldown_filter) or ((p - last_exit_k) >= cfg.cooldown_bars)
                slope_ok = (not cfg.use_vwap_slope_filter) or (p >= slope_lb and vw >= float(vwap[p - slope_lb]))
                if cfg.allow_reentries and open_sig is None and cm < 900 and cd_ok and slope_ok:
                    open_sig = {"sig_idx": bi, "side": 1, "trade_date": td}
        if open_sig is not None:
            open_sig["forced_exit_idx"] = None
            events.append(open_sig)
    return events


def _replay_r_all(raw: List[Dict[str, Any]], md: Dict[str, Any], start_td: int = EVAL_START_LONG) -> pd.DataFrame:
    rows: List[Dict[str, Any]] = []
    for s in raw:
        td = int(s["trade_date"])
        if td < start_td or td >= EVAL_END_EXCL or a5_bloque(td) != "DESC" or td not in md["ses_bounds"]:
            continue
        atr_d = md["prior_atr20"].get(td, float("nan"))
        if not (math.isfinite(atr_d) and atr_d > 0.0):
            continue
        _, ses_end = md["ses_bounds"][td]
        rp = 0.50 * atr_d
        res = _r1._simulate_single_leg(
            md=md, sig_idx=int(s["sig_idx"]), ses_end=ses_end, side=int(s["side"]), trade_date=td,
            hard_exit_min_et=960, forced_exit_idx=s.get("forced_exit_idx"),
            risk_pts_override=rp, module_name="R", instrument="NQ",
        )
        if res is not None:
            rows.append(res)
    return _trades_df(rows)


# ---------------------------------------------------------------------------
# Generic strictly causal R2 bar-grid helper on DESC M matrix
# ---------------------------------------------------------------------------

def _rth_vwap_1m(O: np.ndarray, H: np.ndarray, L: np.ndarray, C: np.ndarray, V: np.ndarray, col0: int, col1: int) -> np.ndarray:
    """Compute strictly causal RTH VWAP from col0 to col1 (inclusive) per session."""
    hs = H[:, col0:col1 + 1]
    ls = L[:, col0:col1 + 1]
    cs = C[:, col0:col1 + 1]
    vs = np.where(np.isfinite(V[:, col0:col1 + 1]) & (V[:, col0:col1 + 1] > 0), V[:, col0:col1 + 1], 0.0)
    typ = np.where(np.isfinite(hs) & np.isfinite(ls) & np.isfinite(cs), (hs + ls + cs) / 3.0, 0.0)
    num = np.cumsum(typ * vs, axis=1)
    den = np.cumsum(vs, axis=1)
    cf = pd.DataFrame(cs).ffill(axis=1).to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        vw = np.where(den > 0.0, num / np.where(den > 0.0, den, 1.0), cf)
    return vw


def _sim_r2_session_trade(
    O_row: np.ndarray,
    H_row: np.ndarray,
    L_row: np.ndarray,
    C_row: np.ndarray,
    vwap_row: Optional[np.ndarray],
    vwap_col0: int,
    *,
    entry_col: int,
    exit_hard_col: int,
    side: int,
    risk_pts: float,
    stop_dist_pts: Optional[float],
    target_dist_pts: Optional[float] = None,
    vwap_exit_bars: int = 0,
    vwap_exit_step: int = 5,
    vwap_exit_start_col: int = 0,
    chandelier_atr_mult: float = 0.0,
    atr_unit: float = 0.0,
    vwap_cross_exit_any: bool = False,
) -> Optional[Tuple[int, int, float, float, str]]:
    """Simulate a single strictly causal intraday trade on a session row.

    Clock rule: column c marks the START of minute m = M0 + c.
    Entry fills at O_row[entry_col]. Close of bar c is known at c+1,
    so any bar-close exit signal at bar c fills at next finite O_row[c' > c].
    Returns (entry_col, exit_col, entry_px, exit_px, exit_name).
    """
    ec = entry_col
    while ec < exit_hard_col and not math.isfinite(O_row[ec]):
        ec += 1
    if ec >= exit_hard_col or ec > entry_col + 10:
        return None
    ep = float(O_row[ec])
    if not (math.isfinite(ep) and ep > 0.0 and math.isfinite(risk_pts) and risk_pts > 0.0):
        return None

    has_stop = (stop_dist_pts is not None) and math.isfinite(stop_dist_pts) and (stop_dist_pts > 0.0)
    stop_px = (ep - side * float(stop_dist_pts)) if has_stop else math.nan
    has_tgt = (target_dist_pts is not None) and math.isfinite(target_dist_pts) and (target_dist_pts > 0.0)
    tgt_px = (ep + side * float(target_dist_pts)) if has_tgt else math.nan

    peak = ep
    vw_consec = 0
    pending_exit: Optional[str] = None
    last_valid_c = ep
    last_valid_col = ec

    for m in range(ec, exit_hard_col + 1):
        om = float(O_row[m])
        hm = float(H_row[m])
        lm = float(L_row[m])
        cm = float(C_row[m])
        ok = math.isfinite(om) and math.isfinite(hm) and math.isfinite(lm) and math.isfinite(cm)
        if not ok:
            continue
        last_valid_c = cm
        last_valid_col = m

        if pending_exit is not None:
            return ec, m, ep, om, pending_exit

        if m >= exit_hard_col:
            return ec, m, ep, om, "EOD_CLOCK"

        # Intrabar stop / target check (conservative: stop checked before target)
        if has_stop:
            if (side == 1 and lm <= stop_px) or (side == -1 and hm >= stop_px):
                px = min(stop_px, om) if (m > ec and side == 1) else (max(stop_px, om) if (m > ec and side == -1) else stop_px)
                return ec, m, ep, px, "STOP"
        if has_tgt:
            if (side == 1 and hm >= tgt_px) or (side == -1 and lm <= tgt_px):
                px = max(tgt_px, om) if (m > ec and side == 1) else (min(tgt_px, om) if (m > ec and side == -1) else tgt_px)
                return ec, m, ep, px, "TARGET"

        # Bar-close exit checks (effective at next bar open)
        if chandelier_atr_mult > 0.0 and atr_unit > 0.0:
            fav = hm if side == 1 else lm
            if side * (fav - peak) > 0.0:
                peak = fav
            new_s = peak - side * chandelier_atr_mult * atr_unit
            if (not has_stop) or (side * (new_s - stop_px) > 0.0):
                stop_px = new_s
                has_stop = True

        if vwap_exit_bars > 0 and vwap_row is not None and m >= vwap_exit_start_col:
            # Evaluate on discrete bar closes aligned to vwap_exit_step
            if vwap_exit_step <= 1 or ((m - vwap_col0 + 1) % vwap_exit_step == 0):
                vi = m - vwap_col0
                if 0 <= vi < len(vwap_row):
                    vw = float(vwap_row[vi])
                    if math.isfinite(vw):
                        if side * (cm - vw) < 0.0:
                            vw_consec += 1
                            if vw_consec >= vwap_exit_bars:
                                pending_exit = f"VWAP_{vwap_exit_bars}x{vwap_exit_step}m"
                        else:
                            vw_consec = 0
        elif vwap_cross_exit_any and vwap_row is not None and m >= vwap_exit_start_col:
            vi = m - vwap_col0
            if 0 <= vi < len(vwap_row):
                vw = float(vwap_row[vi])
                if math.isfinite(vw) and side * (cm - vw) < 0.0:
                    pending_exit = "VWAP_CROSS"

    return ec, last_valid_col, ep, last_valid_c, "EOD_FALLBACK"


# ---------------------------------------------------------------------------
# 1. T_V2 family: Pre-open H1, Decoupled ORB, Causal Expanding Ridge, Duo
# ---------------------------------------------------------------------------

def run_t_v2_range_bo(
    M: Q.Mercado,
    feat: Dict[str, np.ndarray],
    *,
    module_name: str = "T",
    range_start_min: int = 540,   # 09:00 ET
    range_end_min: int = 555,     # 09:15 ET (exclusive -> last bar 09:14)
    entry_start_min: int = 575,   # first decision close >= entry_start_min
    entry_end_min: int = 840,     # 14:00 ET cutoff for new entries
    bar_min: int = 5,
    stop_mult: float = 0.20,
    cost_floor_r: float = 0.06,
    vwap_exit_bars: int = 2,
    chandelier_atr_mult: float = 0.0,
    exit_min_et: int = 947,       # 15:47 ET
    use_ctx_filter: bool = True,  # canonical CONTEXTO_RUPTURA k>=2
    size_3of3: float = 1.0,       # conviction multiplier when score==3
    size_2of3: float = 1.0,       # base multiplier when score==2 (or k<2 if unfiltered)
    size_other: float = 0.0,      # multiplier when k<2 (used if use_ctx_filter=False)
    delay_bars: int = 0,          # +1m latency stress
    max_entries: int = 1,
    inst: str = "NQ",
    side_override: Optional[np.ndarray] = None,
    min_td: int = EVAL_START_LONG,
) -> pd.DataFrame:
    """Strictly causal breakout strategy on DESC M with RTH VWAP 2-close / Chandelier / clock exit."""
    n = len(M.ses)
    c_r0, c_r1 = M.col(range_start_min), M.col(range_end_min) - 1
    c_rth0 = M.col(570)
    c_hard = M.col(exit_min_et)
    c_scan1 = M.col(entry_end_min)
    vw_all = _rth_vwap_1m(M.O, M.H, M.L, M.C, M.V, c_rth0, c_hard)
    c_base_pts = float(costos.friccion_rt_puntos(inst, "base"))
    min_risk_pts = (c_base_pts / cost_floor_r) if cost_floor_r > 0 else 0.0

    rows: List[Dict[str, Any]] = []
    td_list: List[int] = []
    cm_ent_list: List[int] = []
    cm_ext_list: List[int] = []

    for i in range(n):
        td = int(M.ses[i])
        if td < min_td or td >= EVAL_END_EXCL or not feat["clean_ses"][i]:
            continue
        u = float(feat["u_ses20"][i])
        if not (math.isfinite(u) and u > 0.0):
            continue
        if use_ctx_filter and not feat["valid_ctx"][i]:
            continue

        # Build opening/pre-open range strictly from [c_r0, c_r1]
        rh_seg = M.H[i, c_r0:c_r1 + 1]
        rl_seg = M.L[i, c_r0:c_r1 + 1]
        n_ok = int(np.sum(np.isfinite(rh_seg) & np.isfinite(rl_seg)))
        min_req = max(3, int(0.6 * (c_r1 - c_r0 + 1)))
        if n_ok < min_req:
            continue
        r_hi = float(np.nanmax(rh_seg))
        r_lo = float(np.nanmin(rl_seg))
        if not (math.isfinite(r_hi) and math.isfinite(r_lo) and r_hi > r_lo):
            continue

        # Risk unit with cost floor
        risk_pts = max(stop_mult * u, min_risk_pts)
        # First bar whose CLOSE is >= entry_start_min (bar starting at entry_start_min - 1)
        # Evaluate discrete bar closes aligned to bar_min from 09:30 ET (or range_end_min)
        grid_anchor = max(c_rth0, c_r1 + 1)
        k_done = 0
        c_cursor = grid_anchor + bar_min - 1
        while c_cursor < c_scan1 and k_done < max_entries:
            # Close of bar c_cursor is known at minute M0 + c_cursor + 1
            sig_close_min = Q.M0 + c_cursor + 1
            if sig_close_min < entry_start_min:
                c_cursor += bar_min
                continue
            cl = float(M.C[i, c_cursor])
            if not math.isfinite(cl):
                c_cursor += bar_min
                continue
            side = 0
            if cl > r_hi:
                side = 1
            elif cl < r_lo:
                side = -1
            if side == 0:
                c_cursor += bar_min
                continue

            if side_override is not None:
                ov = int(side_override[i])
                if ov == 0:
                    break
                side = ov

            # Causal CONTEXTO_RUPTURA score
            sc = int(feat["score_L"][i]) if side == 1 else int(feat["score_S"][i])
            if use_ctx_filter:
                if sc < 2:
                    c_cursor += bar_min
                    continue
                wt = size_3of3 if sc >= 3 else size_2of3
            else:
                if not feat["valid_ctx"][i]:
                    wt = size_other
                elif sc >= 3:
                    wt = size_3of3
                elif sc == 2:
                    wt = size_2of3
                else:
                    wt = size_other
            if wt <= 0.0:
                c_cursor += bar_min
                continue

            ent_col = c_cursor + 1 + delay_bars
            res = _sim_r2_session_trade(
                M.O[i], M.H[i], M.L[i], M.C[i],
                vw_all[i], c_rth0,
                entry_col=ent_col, exit_hard_col=c_hard,
                side=side, risk_pts=risk_pts, stop_dist_pts=risk_pts,
                vwap_exit_bars=vwap_exit_bars, vwap_exit_step=bar_min,
                vwap_exit_start_col=ent_col + 1,
                chandelier_atr_mult=chandelier_atr_mult, atr_unit=u,
            )
            if res is None:
                break
            ec, xc, ep, xp, xname = res
            # Bar close convention matching R1 (_simulate_single_leg uses close_ns = open_ns + 60s)
            rows.append({
                "module": module_name, "trade_date": td, "side": side, "weight": float(wt),
                "entry_time_utc": 0, "exit_time_utc": 0,
                "entry_price": float(ep), "exit_price": float(xp),
                "risk_pts": float(risk_pts), "pnl_pts": float(side) * (xp - ep),
                "exit_name": xname, "instrument": inst,
            })
            td_list.append(td)
            cm_ent_list.append(Q.M0 + ec + 1)
            cm_ext_list.append(Q.M0 + xc + 1)
            k_done += 1
            c_cursor = xc + bar_min

    if not rows:
        return _trades_df([])
    df = pd.DataFrame(rows)
    df["entry_time_utc"] = _et_bar_close_ns(np.asarray(td_list, np.int64), np.asarray(cm_ent_list, np.int64))
    df["exit_time_utc"] = _et_bar_close_ns(np.asarray(td_list, np.int64), np.asarray(cm_ext_list, np.int64))
    return df.sort_values(["entry_time_utc", "exit_time_utc"], kind="mergesort").reset_index(drop=True)


def _compute_causal_ridge_directions(
    M: Q.Mercado,
    feat: Dict[str, np.ndarray],
    orb_start_min: int = 570,
    orb_end_min: int = 582,
    alpha: float = 25.0,
    min_train: int = 120,
    exit_min_et: int = 947,
) -> np.ndarray:
    """Strictly causal expanding ridge model predicting signed ORB return sign.

    6 clean daily+opening features:
      [gap_bps, prev_rth_ret, ret_5d, ret_20d, vwap_dist_bps, ayer_pct - 0.5]
    Trained ONLY on strictly past DESC sessions (refit quarterly).
    Returns array of int8 in {-1, 0, +1} (0 = insufficient history or NaN).
    """
    n = len(M.ses)
    c0, c1 = M.col(orb_start_min), M.col(orb_end_min) - 1
    c_rth0, c_hard = M.col(570), M.col(exit_min_et)
    vw = _rth_vwap_1m(M.O, M.H, M.L, M.C, M.V, c_rth0, c1)

    X = np.full((n, 6), np.nan, dtype=np.float64)
    y = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not feat["clean_ses"][i]:
            continue
        cl = M.C[i, c1]
        op = M.O[i, c1 + 1] if c1 + 1 < c_hard else np.nan
        ex = M.O[i, c_hard]
        vw_c = vw[i, c1 - c_rth0] if (c1 >= c_rth0) else np.nan
        if not (math.isfinite(cl) and math.isfinite(op) and math.isfinite(ex) and math.isfinite(vw_c) and vw_c > 0):
            continue
        u = float(feat["u_ses20"][i])
        if not (math.isfinite(u) and u > 0):
            continue
        row = [
            feat["gap_bps"][i],
            feat["prev_rth_ret"][i],
            feat["ret_5d"][i],
            feat["ret_20d"][i],
            (cl - vw_c) / vw_c * 1e4,
            (feat["ayer_pct"][i] - 0.5) if math.isfinite(feat["ayer_pct"][i]) else np.nan,
        ]
        if all(math.isfinite(v) for v in row):
            X[i] = row
            # Target: normalized residual RTH return after ORB (clipped to [-3, 3] for robustness)
            y[i] = float(np.clip((ex - op) / u, -3.0, 3.0))

    preds = np.zeros(n, dtype=np.int8)
    last_q = -1
    w_vec: Optional[np.ndarray] = None
    mu: Optional[np.ndarray] = None
    sd: Optional[np.ndarray] = None
    for i in range(n):
        td = int(M.ses[i])
        qk = (td // 10000) * 4 + (((td // 100) % 100) - 1) // 3
        if qk != last_q:
            last_q = qk
            ok = np.isfinite(y[:i]) & np.all(np.isfinite(X[:i]), axis=1)
            if int(ok.sum()) >= min_train:
                Xt = X[:i][ok]
                yt = y[:i][ok]
                mu = Xt.mean(axis=0)
                sd = np.where(Xt.std(axis=0) > 1e-8, Xt.std(axis=0), 1.0)
                Xs = np.hstack([(Xt - mu) / sd, np.ones((len(Xt), 1))])
                reg = np.eye(Xs.shape[1]) * alpha
                reg[-1, -1] = 0.0  # do not penalize intercept
                w_vec = np.linalg.solve(Xs.T @ Xs + reg, Xs.T @ yt)
            else:
                w_vec = None
        if w_vec is not None and mu is not None and sd is not None and np.all(np.isfinite(X[i])):
            xs = np.r_[(X[i] - mu) / sd, 1.0]
            p = float(xs @ w_vec)
            preds[i] = 1 if p >= 0.0 else -1
    return preds


def combine_dfs(dfs_weights: List[Tuple[pd.DataFrame, float]], module_name: str) -> pd.DataFrame:
    parts = []
    for df, wt in dfs_weights:
        if df.empty or wt <= 0:
            continue
        d = df.copy()
        d["weight"] = d["weight"].to_numpy(np.float64) * float(wt)
        d["module"] = module_name
        parts.append(d)
    if not parts:
        return _trades_df([])
    return pd.concat(parts, ignore_index=True).sort_values(["entry_time_utc", "exit_time_utc"], kind="mergesort").reset_index(drop=True)


# ---------------------------------------------------------------------------
# 2. R_V2 family: Coprime bars, Z-score / Keltner oscillators, morning shift
# ---------------------------------------------------------------------------

_R_BAR_CACHE: Dict[Tuple[int, int, int], Tuple[List[Tuple[List[float], List[float], List[float], List[int]]], np.ndarray]] = {}


def _precompute_r_bars(M: Q.Mercado, bar_min: int, phase_min: int, vw_all: np.ndarray) -> List[Tuple[List[float], List[float], List[float], List[int]]]:
    """Vectorized per-session OHLC bucket aggregator cached by (id(M), bar_min, phase_min)."""
    ck = (id(M), int(bar_min), int(phase_min))
    if ck in _R_BAR_CACHE:
        return _R_BAR_CACHE[ck][0]
    n = len(M.ses)
    b_cols = np.arange(Q.COLUMNAS_MIN)
    buckets = np.floor_divide(b_cols - phase_min, bar_min)
    ch = np.r_[True, buckets[1:] != buckets[:-1]]
    b_starts = np.flatnonzero(ch)
    b_ends = np.r_[b_starts[1:] - 1, Q.COLUMNAS_MIN - 1]
    n_b = len(b_starts)

    # Vectorized high/low per bucket across all sessions at once!
    H_mat = np.where(np.isfinite(M.H), M.H, -np.inf)
    L_mat = np.where(np.isfinite(M.L), M.L, np.inf)
    bh_all = np.maximum.reduceat(H_mat, b_starts, axis=1)
    bl_all = np.minimum.reduceat(L_mat, b_starts, axis=1)

    # Last finite close index inside each bucket
    fin = np.isfinite(M.C) & np.isfinite(M.O) & np.isfinite(M.H) & np.isfinite(M.L)
    col_idx = np.arange(Q.COLUMNAS_MIN, dtype=np.int32)[None, :]
    last_col_all = np.maximum.reduceat(np.where(fin, col_idx, -1), b_starts, axis=1)

    out: List[Tuple[List[float], List[float], List[float], List[int]]] = []
    for i in range(n):
        lc = last_col_all[i]
        ok = np.flatnonzero(lc >= 0)
        if len(ok) == 0:
            out.append(([], [], [], []))
            continue
        ci_arr = lc[ok]
        out.append((
            bh_all[i, ok].tolist(),
            bl_all[i, ok].tolist(),
            M.C[i, ci_arr].tolist(),
            ci_arr.tolist(),
        ))
    _R_BAR_CACHE[ck] = (out, vw_all)
    return out


_VW_CACHE: Dict[int, np.ndarray] = {}


def _get_rth_vwap_cached(M: Q.Mercado) -> np.ndarray:
    k = id(M)
    if k not in _VW_CACHE:
        _VW_CACHE[k] = _rth_vwap_1m(M.O, M.H, M.L, M.C, M.V, M.col(570), M.col(959))
    return _VW_CACHE[k]


def run_r_v2(
    M: Q.Mercado,
    feat: Dict[str, np.ndarray],
    *,
    bar_min: int = 7,
    phase_min: int = 0,
    osc_type: str = "zscore",     # "zscore" or "keltner"
    ma_period: int = 21,
    vol_period: int = 20,
    kelt_mult: float = 1.0,
    osc_smooth: int = 3,
    upper_thr: float = 1.0,
    lower_thr: float = -1.0,
    vwap_atr_mult: float = 2.5,
    entry_start_min: int = 575,   # 09:35 ET
    entry_end_min: int = 690,     # 11:30 ET
    exit_min_et: int = 947,       # 15:47 ET
    exit_vwap_bars: int = 0,      # optional 2-bar RTH VWAP exit
    stop_atr_mult: float = 0.0,   # 0 => no stop (risk unit = 0.50*ATR20)
    size_ctx_hi: float = 1.0,     # multiplier when CONTEXTO_RUPTURA k>=2 in trade dir
    size_ctx_lo: float = 1.0,     # multiplier otherwise
    delay_bars: int = 0,
    inst: str = "NQ",
    min_td: int = EVAL_START_LONG,
) -> pd.DataFrame:
    """Strictly causal, fast R_V2 on DESC M (resets cleanly on DESC gaps and rolls)."""
    from collections import deque
    n = len(M.ses)
    ema_a = 2.0 / (ma_period + 1.0)
    osc_a = 2.0 / (osc_smooth + 1.0) if osc_smooth > 1 else 1.0
    c_rth0 = M.col(570)
    c_rth1 = M.col(959)
    c_hard = M.col(exit_min_et)

    vw_all = _get_rth_vwap_cached(M)
    ses_bars = _precompute_r_bars(M, bar_min, phase_min, vw_all)

    tr_buf: deque[float] = deque(maxlen=vol_period)
    cl_buf: deque[float] = deque(maxlen=vol_period)
    tr_sum = 0.0
    cl_sum = 0.0
    cl_sumsq = 0.0
    ema = 0.0; ema_r = False
    p_cl = 0.0; p_cl_r = False
    osc = 0.0; osc_r = False
    last_seg = -1

    ses_arr = M.ses
    seg_arr = feat["seg_id"]
    emp_arr = M.empalme
    clean_arr = feat["clean_ses"]
    atr_arr = feat["atr20"]
    vctx_arr = feat["valid_ctx"]
    scL_arr = feat["score_L"]
    scS_arr = feat["score_S"]
    m0 = Q.M0
    is_z = (osc_type == "zscore")
    vp = float(vol_period)
    vp_m1 = float(vol_period - 1)

    rows: List[Dict[str, Any]] = []
    td_list: List[int] = []
    cm_ent_list: List[int] = []
    cm_ext_list: List[int] = []

    for i in range(n):
        td = int(ses_arr[i])
        seg = int(seg_arr[i])
        if seg != last_seg or emp_arr[i]:
            tr_buf.clear(); cl_buf.clear()
            tr_sum = cl_sum = cl_sumsq = 0.0
            ema = p_cl = osc = 0.0
            ema_r = p_cl_r = osc_r = False
            last_seg = seg
        if emp_arr[i]:
            continue

        his, los, cls, cidxs = ses_bars[i]
        if not cidxs:
            continue

        atr_d = float(atr_arr[i])
        can_trade = (td >= min_td and td < EVAL_END_EXCL and bool(clean_arr[i]) and math.isfinite(atr_d) and atr_d > 0.0)
        shadow = 0
        pos_open: Optional[Dict[str, Any]] = None
        vw_row = vw_all[i]
        O_r, H_r, L_r, C_r = M.O[i], M.H[i], M.L[i], M.C[i]

        for kb in range(len(cidxs)):
            hi = his[kb]; lo = los[kb]; cl = cls[kb]; c_idx = cidxs[kb]
            cm_et = m0 + c_idx + 1

            p_osc, p_osc_r = osc, osc_r
            ema = cl if not ema_r else (ema_a * cl + (1.0 - ema_a) * ema)
            ema_r = True
            tr = (hi - lo) if not p_cl_r else max(hi - lo, abs(hi - p_cl), abs(lo - p_cl))
            p_cl = cl; p_cl_r = True

            if len(tr_buf) == vol_period:
                tr_sum -= tr_buf[0]
            tr_buf.append(tr)
            tr_sum += tr

            if len(cl_buf) == vol_period:
                old_c = cl_buf[0]
                cl_sum -= old_c
                cl_sumsq -= old_c * old_c
            cl_buf.append(cl)
            cl_sum += cl
            cl_sumsq += cl * cl

            ready = (len(tr_buf) == vol_period)
            if ready:
                if is_z:
                    mu_c = cl_sum / vp
                    var_c = (cl_sumsq - vp * mu_c * mu_c) / vp_m1
                    sd_c = math.sqrt(var_c) if var_c > 1e-16 else 0.0
                    rosc = ((cl - mu_c) / sd_c) if sd_c > 1e-8 else 0.0
                else:
                    sma_tr = tr_sum / vp
                    rosc = ((cl - ema) / (kelt_mult * sma_tr)) if sma_tr > 1e-8 else 0.0
                osc = rosc if not osc_r else (osc_a * rosc + (1.0 - osc_a) * osc)
                osc_r = True

            if not can_trade or not p_osc_r or not ready:
                continue

            if pos_open is not None and cm_et >= exit_min_et:
                pos_open["forced_exit_col"] = c_idx + 1
                _finalize_r_pos(pos_open, O_r, H_r, L_r, C_r, vw_row, c_rth0, c_hard, exit_vwap_bars, bar_min, rows, td_list, cm_ent_list, cm_ext_list, inst)
                pos_open = None; shadow = 0
                continue

            bull = (p_osc <= upper_thr) and (osc > upper_thr)
            bear = (p_osc >= lower_thr) and (osc < lower_thr)
            if not bull and not bear:
                continue
            nside = 1 if bull else -1
            if shadow == nside:
                continue

            in_win = (entry_start_min <= cm_et < entry_end_min)
            vwap_ok = False
            if c_rth0 <= c_idx <= c_rth1:
                vw = float(vw_row[c_idx - c_rth0])
                sma_tr = tr_sum / vp
                if math.isfinite(vw) and sma_tr > 0.0:
                    vwap_ok = abs(cl - vw) < vwap_atr_mult * sma_tr

            if shadow == 0:
                if not in_win:
                    continue
                shadow = nside
                if vwap_ok and pos_open is None:
                    sc = int(scL_arr[i]) if nside == 1 else int(scS_arr[i])
                    wt = size_ctx_hi if (vctx_arr[i] and sc >= 2) else size_ctx_lo
                    sp = (stop_atr_mult * atr_d) if stop_atr_mult > 0 else 0.0
                    rp = sp if sp > 0 else 0.50 * atr_d
                    pos_open = {
                        "td": td, "side": nside, "wt": wt,
                        "ent_col": c_idx + 1 + delay_bars,
                        "risk_pts": rp, "stop_pts": sp if sp > 0 else None,
                        "forced_exit_col": c_hard,
                    }
            else:
                if not in_win:
                    shadow = 0
                    if pos_open is not None:
                        pos_open["forced_exit_col"] = c_idx + 1
                        _finalize_r_pos(pos_open, O_r, H_r, L_r, C_r, vw_row, c_rth0, c_hard, exit_vwap_bars, bar_min, rows, td_list, cm_ent_list, cm_ext_list, inst)
                        pos_open = None
                    continue
                shadow = nside
                if pos_open is not None:
                    pos_open["forced_exit_col"] = c_idx + 1
                    _finalize_r_pos(pos_open, O_r, H_r, L_r, C_r, vw_row, c_rth0, c_hard, exit_vwap_bars, bar_min, rows, td_list, cm_ent_list, cm_ext_list, inst)
                    pos_open = None
                if vwap_ok:
                    sc = int(scL_arr[i]) if nside == 1 else int(scS_arr[i])
                    wt = size_ctx_hi if (vctx_arr[i] and sc >= 2) else size_ctx_lo
                    sp = (stop_atr_mult * atr_d) if stop_atr_mult > 0 else 0.0
                    rp = sp if sp > 0 else 0.50 * atr_d
                    pos_open = {
                        "td": td, "side": nside, "wt": wt,
                        "ent_col": c_idx + 1 + delay_bars,
                        "risk_pts": rp, "stop_pts": sp if sp > 0 else None,
                        "forced_exit_col": c_hard,
                    }

        if pos_open is not None:
            _finalize_r_pos(pos_open, O_r, H_r, L_r, C_r, vw_row, c_rth0, c_hard, exit_vwap_bars, bar_min, rows, td_list, cm_ent_list, cm_ext_list, inst)

    if not rows:
        return _trades_df([])
    df = pd.DataFrame(rows)
    df["entry_time_utc"] = _et_bar_close_ns(np.asarray(td_list, np.int64), np.asarray(cm_ent_list, np.int64))
    df["exit_time_utc"] = _et_bar_close_ns(np.asarray(td_list, np.int64), np.asarray(cm_ext_list, np.int64))
    return df.sort_values(["entry_time_utc", "exit_time_utc"], kind="mergesort").reset_index(drop=True)


def _finalize_r_pos(
    pos: Dict[str, Any],
    O_r: np.ndarray, H_r: np.ndarray, L_r: np.ndarray, C_r: np.ndarray,
    vw_r: np.ndarray, c_rth0: int, c_hard: int,
    exit_vwap_bars: int, bar_min: int,
    rows: List[Dict[str, Any]], td_list: List[int], cm_ent: List[int], cm_ext: List[int],
    inst: str,
) -> None:
    hard = min(int(pos["forced_exit_col"]), c_hard)
    res = _sim_r2_session_trade(
        O_r, H_r, L_r, C_r, vw_r, c_rth0,
        entry_col=int(pos["ent_col"]), exit_hard_col=hard,
        side=int(pos["side"]), risk_pts=float(pos["risk_pts"]),
        stop_dist_pts=pos["stop_pts"],
        vwap_exit_bars=exit_vwap_bars, vwap_exit_step=bar_min,
        vwap_exit_start_col=int(pos["ent_col"]) + 1,
    )
    if res is None:
        return
    ec, xc, ep, xp, xname = res
    rows.append({
        "module": "R", "trade_date": int(pos["td"]), "side": int(pos["side"]), "weight": float(pos["wt"]),
        "entry_time_utc": 0, "exit_time_utc": 0,
        "entry_price": float(ep), "exit_price": float(xp),
        "risk_pts": float(pos["risk_pts"]), "pnl_pts": float(pos["side"]) * (xp - ep),
        "exit_name": xname, "instrument": inst,
    })
    td_list.append(int(pos["td"]))
    cm_ent.append(Q.M0 + ec + 1)
    cm_ext.append(Q.M0 + xc + 1)


# ---------------------------------------------------------------------------
# 3. W_V2 family: Single-entry VWAP acceptance, EOD exit, 0.25-0.30*ATR20 stop
# ---------------------------------------------------------------------------

def run_w_v2(
    M: Q.Mercado,
    feat: Dict[str, np.ndarray],
    *,
    bar_min: int = 7,
    phase_min: int = 0,
    entry_start_min: int = 577,   # 09:37 ET
    entry_end_min: int = 690,     # 11:30 ET
    stop_atr_mult: float = 0.25,
    exit_min_et: int = 947,       # 15:47 ET
    accept_bars: int = 1,         # consecutive closes > VWAP
    require_vwap_slope: bool = False,
    use_ctx_gate: bool = False,   # canonical CONTEXTO_RUPTURA k>=2 long
    size_ctx_hi: float = 1.0,
    size_ctx_lo: float = 1.0,
    delay_bars: int = 0,
    inst: str = "NQ",
    min_td: int = EVAL_START_LONG,
) -> pd.DataFrame:
    """Rebuilt W_eod_maeATR25: single entry per session, NO reentries, NO VWAP-cross exit."""
    n = len(M.ses)
    c_rth0 = M.col(570)
    c_hard = M.col(exit_min_et)
    c_scan1 = M.col(entry_end_min)
    vw_all = _get_rth_vwap_cached(M)

    rows: List[Dict[str, Any]] = []
    td_list: List[int] = []
    cm_ent_list: List[int] = []
    cm_ext_list: List[int] = []

    for i in range(n):
        td = int(M.ses[i])
        if td < min_td or td >= EVAL_END_EXCL or not feat["clean_ses"][i]:
            continue
        atr_d = float(feat["atr20"][i])
        if not (math.isfinite(atr_d) and atr_d > 0.0):
            continue
        if use_ctx_gate and (not feat["valid_ctx"][i] or int(feat["score_L"][i]) < 2):
            continue

        # Iterate discrete bar closes aligned to bar_min + phase_min from 09:30 ET
        acc = 0
        c_cur = c_rth0 + bar_min - 1 + (phase_min % bar_min)
        prev_vw = math.nan
        entered = False
        while c_cur < c_scan1 and not entered:
            cm_et = Q.M0 + c_cur + 1
            cl = float(M.C[i, c_cur])
            vw = float(vw_all[i, c_cur - c_rth0])
            if math.isfinite(cl) and math.isfinite(vw):
                slope_ok = (not require_vwap_slope) or (math.isfinite(prev_vw) and vw > prev_vw)
                if cm_et >= entry_start_min and cl > vw and slope_ok:
                    acc += 1
                    if acc >= accept_bars:
                        wt = size_ctx_hi if (feat["valid_ctx"][i] and int(feat["score_L"][i]) >= 2) else size_ctx_lo
                        stop_pts = stop_atr_mult * atr_d
                        res = _sim_r2_session_trade(
                            M.O[i], M.H[i], M.L[i], M.C[i],
                            vw_all[i], c_rth0,
                            entry_col=c_cur + 1 + delay_bars,
                            exit_hard_col=c_hard,
                            side=1, risk_pts=stop_pts, stop_dist_pts=stop_pts,
                        )
                        if res is not None:
                            ec, xc, ep, xp, xname = res
                            rows.append({
                                "module": "W", "trade_date": td, "side": 1, "weight": float(wt),
                                "entry_time_utc": 0, "exit_time_utc": 0,
                                "entry_price": float(ep), "exit_price": float(xp),
                                "risk_pts": float(stop_pts), "pnl_pts": float(xp - ep),
                                "exit_name": xname, "instrument": inst,
                            })
                            td_list.append(td)
                            cm_ent_list.append(Q.M0 + ec + 1)
                            cm_ext_list.append(Q.M0 + xc + 1)
                        entered = True
                else:
                    acc = 0
                prev_vw = vw
            c_cur += bar_min

    if not rows:
        return _trades_df([])
    df = pd.DataFrame(rows)
    df["entry_time_utc"] = _et_bar_close_ns(np.asarray(td_list, np.int64), np.asarray(cm_ent_list, np.int64))
    df["exit_time_utc"] = _et_bar_close_ns(np.asarray(td_list, np.int64), np.asarray(cm_ext_list, np.int64))
    return df.sort_values(["entry_time_utc", "exit_time_utc"], kind="mergesort").reset_index(drop=True)


# ---------------------------------------------------------------------------
# 4. N_V2 family: 3d/7d/10d Donchian, 7m/11m confirm, Chandelier/VWAP/EOD exit
# ---------------------------------------------------------------------------

def run_n_v2(
    M: Q.Mercado,
    feat: Dict[str, np.ndarray],
    *,
    donchian_days: int = 7,
    bar_min: int = 7,
    vwap_slope_lb_bars: int = 2,
    stop_atr_mult: float = 0.50,
    exit_mode: str = "eod",       # "eod", "vwap2", "chand035", "chand050"
    exit_min_et: int = 943,       # 15:43 ET
    use_ctx_gate: bool = False,
    size_ctx_hi: float = 1.0,
    size_ctx_lo: float = 1.0,
    delay_bars: int = 0,
    inst: str = "NQ",
    min_td: int = EVAL_START_LONG,
) -> pd.DataFrame:
    """Redesigned N_V2: gap-safe Donchian high breakout on 7m/11m closes, no 1m FAILED/VOLLOSS."""
    n = len(M.ses)
    c_rth0 = M.col(570)
    c_hard = M.col(exit_min_et)
    c_scan1 = M.col(900)  # no new entries after 15:00 ET
    vw_all = _rth_vwap_1m(M.O, M.H, M.L, M.C, M.V, c_rth0, c_hard)
    d_hi = feat["donchian"][donchian_days]

    rows: List[Dict[str, Any]] = []
    td_list: List[int] = []
    cm_ent_list: List[int] = []
    cm_ext_list: List[int] = []

    for i in range(n):
        td = int(M.ses[i])
        if td < min_td or td >= EVAL_END_EXCL or not feat["clean_ses"][i]:
            continue
        atr_d = float(feat["atr20"][i])
        hi_lvl = float(d_hi[i])
        if not (math.isfinite(atr_d) and atr_d > 0.0 and math.isfinite(hi_lvl)):
            continue
        if use_ctx_gate and (not feat["valid_ctx"][i] or int(feat["score_L"][i]) < 2):
            continue

        vw_hist: List[float] = []
        c_cur = c_rth0 + bar_min - 1
        while c_cur < c_scan1:
            cl = float(M.C[i, c_cur])
            vw = float(vw_all[i, c_cur - c_rth0])
            if math.isfinite(cl) and math.isfinite(vw):
                vw_hist.append(vw)
                if len(vw_hist) > vwap_slope_lb_bars and cl > vw and vw > vw_hist[-1 - vwap_slope_lb_bars] and cl > hi_lvl:
                    wt = size_ctx_hi if (feat["valid_ctx"][i] and int(feat["score_L"][i]) >= 2) else size_ctx_lo
                    risk_pts = 0.50 * atr_d
                    stop_pts = stop_atr_mult * atr_d if stop_atr_mult > 0 else None
                    vw_xb = 2 if exit_mode == "vwap2" else 0
                    ch_m = 0.35 if exit_mode == "chand035" else (0.50 if exit_mode == "chand050" else 0.0)
                    res = _sim_r2_session_trade(
                        M.O[i], M.H[i], M.L[i], M.C[i],
                        vw_all[i], c_rth0,
                        entry_col=c_cur + 1 + delay_bars,
                        exit_hard_col=c_hard,
                        side=1, risk_pts=risk_pts, stop_dist_pts=stop_pts,
                        vwap_exit_bars=vw_xb, vwap_exit_step=bar_min,
                        vwap_exit_start_col=c_cur + 1 + delay_bars + 1,
                        chandelier_atr_mult=ch_m, atr_unit=atr_d,
                    )
                    if res is not None:
                        ec, xc, ep, xp, xname = res
                        rows.append({
                            "module": "N", "trade_date": td, "side": 1, "weight": float(wt),
                            "entry_time_utc": 0, "exit_time_utc": 0,
                            "entry_price": float(ep), "exit_price": float(xp),
                            "risk_pts": float(risk_pts), "pnl_pts": float(xp - ep),
                            "exit_name": xname, "instrument": inst,
                        })
                        td_list.append(td)
                        cm_ent_list.append(Q.M0 + ec + 1)
                        cm_ext_list.append(Q.M0 + xc + 1)
                    break
            c_cur += bar_min

    if not rows:
        return _trades_df([])
    df = pd.DataFrame(rows)
    df["entry_time_utc"] = _et_bar_close_ns(np.asarray(td_list, np.int64), np.asarray(cm_ent_list, np.int64))
    df["exit_time_utc"] = _et_bar_close_ns(np.asarray(td_list, np.int64), np.asarray(cm_ext_list, np.int64))
    return df.sort_values(["entry_time_utc", "exit_time_utc"], kind="mergesort").reset_index(drop=True)


# ---------------------------------------------------------------------------
# Metrics, Day Jaccard, Daily R serialization
# ---------------------------------------------------------------------------

def _window_dates(all_desc: List[int], win: Tuple[int, int]) -> Tuple[List[int], List[str]]:
    ds = [d for d in all_desc if win[0] <= d <= win[1]]
    ms = sorted({f"{d // 10000:04d}-{(d // 100) % 100:02d}" for d in ds})
    return ds, ms


def _filter_win(df: pd.DataFrame, desc_set: set[int]) -> pd.DataFrame:
    if df.empty:
        return df.copy()
    return df.loc[df["trade_date"].isin(desc_set)].reset_index(drop=True)


def _day_jaccard(df_v: pd.DataFrame, df_o: pd.DataFrame) -> float:
    sv = set(df_v["trade_date"].astype(int).tolist()) if not df_v.empty else set()
    so = set(df_o["trade_date"].astype(int).tolist()) if not df_o.empty else set()
    if not sv and not so:
        return 0.0
    return round(len(sv & so) / len(sv | so), 3)


def _eval_win(name: str, family: str, df_v: pd.DataFrame, df_o: pd.DataFrame, ds: List[int], ms: List[str], orig_sum_nq: float) -> Dict[str, Any]:
    s_set = set(ds)
    dv = _filter_win(df_v, s_set)
    do = _filter_win(df_o, s_set)
    perf = _r1._perf_stats(dv, ds, ms, orig_sum_r=orig_sum_nq)
    tel = _r1._anticopy_telemetry(dv, do, ds)
    avg_w = float(dv["weight"].mean()) if not dv.empty else 0.0
    return {
        "name": name,
        "family": family,
        "avg_weight": round(avg_w, 3),
        **perf,
        **tel,
        "day_jaccard": _day_jaccard(dv, do),
    }


def _daily_r_dict(df: pd.DataFrame, all_desc: List[int], escenario: str, use_micro: bool) -> Dict[str, float]:
    s = _r1._daily_r_series(df, all_desc, escenario, use_micro)
    # Include only non-zero entries to keep DAILY_R.json compact (< 5 MB)
    return {str(int(k)): round(float(v), 6) for k, v in s.items() if abs(float(v)) > 1e-9}


def _trades_meta(df: pd.DataFrame, ds_set: set[int], use_micro: bool = True) -> List[Dict[str, Any]]:
    sub = _filter_win(df, ds_set)
    if sub.empty:
        return []
    rm = _r1._trade_net_r(sub, "base", use_micro)
    out = []
    for k, r in enumerate(sub.itertuples(index=False)):
        out.append({
            "d": str(int(r.trade_date)),
            "s": int(r.side),
            "w": round(float(r.weight), 4),
            "ent_ns": int(r.entry_time_utc),
            "ext_ns": int(r.exit_time_utc),
            "px": round(float(r.entry_price), 4),
            "r_mnq": round(float(rm[k]), 6),
        })
    return out


def _pick_r2(rows: List[Dict[str, Any]], orig_name: str, mod: str) -> Tuple[Dict[str, Any], str]:
    """Select best R2 candidate balancing >=100% retention and strict anti-copy gates."""
    cands = [r for r in rows if r["name"] != orig_name and r["n_legs"] >= 30 and r["sum_r_micro_adv"] > 0]
    if not cands:
        return max([r for r in rows if r["name"] != orig_name], key=lambda r: r["sum_r_1x"]), "fallback"

    # Prefer candidates passing ALL strict targets:
    # ret >= 100%, e < 10%, x < 10%, exactPx < 2%, corr < 0.60, day_jaccard < 0.65
    def _hits_all(r: Dict[str, Any]) -> bool:
        return (
            r["retencion_pct"] >= 100.0
            and r["pct_entry_pm60s"] < 10.0
            and r["pct_exit_pm60s"] < 10.0
            and r["pct_exact_entry_px"] < 2.0
            and abs(r["corr_daily_pnl"]) < 0.60
            and r["day_jaccard"] < 0.65
        )

    strict = [r for r in cands if _hits_all(r)]
    if strict:
        # Pick best risk-adjusted Sharpe & t_mensual (avoids leverage gaming!)
        return max(strict, key=lambda r: (r["t_mensual_1x"], r["sharpe_1x"], r["sum_r_1x"])), "ALL_GATES_HIT"

    # Next tier: low sync both sides (<10%), exactPx < 2%, corr < 0.60, high retention
    tier2 = [
        r for r in cands
        if r["pct_entry_pm60s"] < 10.0 and r["pct_exit_pm60s"] < 10.0
        and r["pct_exact_entry_px"] < 2.0 and abs(r["corr_daily_pnl"]) < 0.60
    ]
    if tier2:
        # Strongly reward retention >= 100% and t_mensual
        return max(tier2, key=lambda r: (r["retencion_pct"] >= 100.0, r["t_mensual_1x"], r["sum_r_1x"])), "SYNC_CORR_HIT"

    tier3 = [
        r for r in cands
        if r["pct_entry_pm60s"] < 10.0 and r["pct_exit_pm60s"] < 10.0 and r["retencion_pct"] >= 100.0
    ]
    if tier3:
        return max(tier3, key=lambda r: (r["t_mensual_1x"], -abs(r["corr_daily_pnl"]), -r["day_jaccard"])), "RET_SYNC_HIT"

    # Pareto fallback
    return max(cands, key=lambda r: r["t_mensual_1x"] - 0.05 * (r["pct_entry_pm60s"] + r["pct_exit_pm60s"]) - 2.0 * max(0.0, abs(r["corr_daily_pnl"]) - 0.60)), "PARETO"


def _fmt_row(r: Dict[str, Any]) -> str:
    return (
        f"| `{r['name']}` | {r['n_legs']} | {r['avg_weight']:.2f} | {r['ops_mes']:.1f} | "
        f"{r['sum_r_1x']:+.2f} | {r['r_mes_1x']:+.3f} | {r['t_mensual_1x']:.2f} | {r['sharpe_1x']:.2f} | "
        f"{r['maxdd_r_1x']:.2f} | {r['retencion_pct']:.1f}% | {r['sum_r_micro_1x']:+.2f} | {r['sum_r_micro_adv']:+.2f} | "
        f"{r['pct_entry_pm60s']:.1f}% | {r['pct_exit_pm60s']:.1f}% | {r['pct_exact_entry_px']:.1f}% | "
        f"{r['day_jaccard']:.3f} | {r['corr_daily_pnl']:+.3f} |"
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    _r1._assert_dst_exact()
    _assert_et_ns_exact()
    print("=== Round 2 Anti-Copy-Trading Engineering: T, R, W, N (DESC ONLY) ===", flush=True)

    # [1/6] Load strictly DESC matrices via edgelab.sdk (for all R2 signals)
    print("[1/6] Loading NQ & ES DESC matrices via edgelab.sdk.senales...", flush=True)
    M_nq = Q.cargar("NQ", ("DESC",))
    M_es = Q.cargar("ES", ("DESC",))
    feat_nq = _build_desc_features(M_nq)
    feat_es = _build_desc_features(M_es)

    all_desc = sorted([int(d) for d in M_nq.ses if EVAL_START_LONG <= int(d) < EVAL_END_EXCL])
    ds46, ms46 = _window_dates(all_desc, WIN_46)
    ds60, ms60 = _window_dates(all_desc, WIN_60)
    ds116, ms116 = _window_dates(all_desc, WIN_116)
    print(
        f"  NQ DESC: {len(ds46)} ses ({len(ms46)}m) | 60m: {len(ds60)} ses ({len(ms60)}m) | "
        f"116m: {len(ds116)} ses ({len(ms116)}m) | empalmes NQ={int(M_nq.empalme.sum())} ES={int(M_es.empalme.sum())} "
        f"(t={time.perf_counter()-t0:.1f}s)",
        flush=True,
    )

    # [2/6] Load raw M1 for exact Round 1 baseline parity (T/R/W/N originals)
    print("[2/6] Loading NQ M1 (2009-10..2026-09-30) for exact Round 1 baseline parity...", flush=True)
    md_nq = _r1.load_eth_m1(DATA_DIR / "NQ_M1_nonadj_utc.parquet", "2009-10-01", 0.25)

    t_orig_all, _ = _r1.run_t_fast(md_nq)
    t_orig = _r1._filter_desc(t_orig_all, set(all_desc))

    r_raw_all = _r1.extract_r_signals(md_nq, AtrPhaseConfig(), bar_min=10, phase_min=0, hard_exit_min_et=960, start_idx=0)
    r_orig = _replay_r_all(r_raw_all, md_nq, start_td=EVAL_START_LONG)

    n_ev_all = _run_n_signals_all(md_nq, start_td=EVAL_START_LONG)
    n_orig = _r1.replay_nw_signals(n_ev_all, md_nq, "N")

    w_ev_all = _run_w_signals_all(md_nq, start_td=EVAL_START_LONG)
    w_orig = _r1.replay_nw_signals(w_ev_all, md_nq, "W")

    def _orig_sum(df: pd.DataFrame, ds: List[int], ms: List[str]) -> float:
        return _r1._perf_stats(_filter_win(df, set(ds)), ds, ms)["sum_r_1x"]

    os46 = {k: _orig_sum(v, ds46, ms46) for k, v in [("T", t_orig), ("R", r_orig), ("W", w_orig), ("N", n_orig)]}
    os60 = {k: _orig_sum(v, ds60, ms60) for k, v in [("T", t_orig), ("R", r_orig), ("W", w_orig), ("N", n_orig)]}
    os116 = {k: _orig_sum(v, ds116, ms116) for k, v in [("T", t_orig), ("R", r_orig), ("W", w_orig), ("N", n_orig)]}
    print(f"  ORIG 46m DESC Sum R (NQ 1x): {os46}", flush=True)
    print(f"  ORIG 60m DESC Sum R (NQ 1x): {os60}", flush=True)
    print(f"  ORIG 116m DESC Sum R (NQ 1x): {os116}", flush=True)
    c46 = {k: len(_filter_win(v, set(ds46))) for k, v in [("T", t_orig), ("R", r_orig), ("W", w_orig), ("N", n_orig)]}
    print(f"  ORIG 46m counts: T={c46['T']}, R={c46['R']}, W={c46['W']}, N={c46['N']} (t={time.perf_counter()-t0:.1f}s)", flush=True)
    assert c46["T"] == 862 and c46["R"] == 130 and c46["W"] == 4692 and c46["N"] == 371, f"Parity mismatch vs R1: {c46}"

    # [3/6] Module T_V2
    print(f"[3/6] Running T_V2 suite... (t={time.perf_counter()-t0:.1f}s)", flush=True)
    t_dfs: Dict[str, pd.DataFrame] = {"T_ORIG": t_orig}
    t_rows46: List[Dict[str, Any]] = [_eval_win("T_ORIG", "baseline", t_orig, t_orig, ds46, ms46, os46["T"])]
    t_diag_ops = [_r1._ops_for_diag("T_ORIG", _filter_win(t_orig, set(ds46)))]

    def reg_t(name: str, fam: str, df: pd.DataFrame, *, delay_fn=None) -> None:
        t_dfs[name] = df
        t_rows46.append(_eval_win(name, fam, df, t_orig, ds46, ms46, os46["T"]))
        t_diag_ops.append(_r1._ops_for_diag(name, _filter_win(df, set(ds46))))

    # T_V2_PREOPEN_H1
    t_pre_specs = [
        ("T_V2_PRE_0900_s15_x15_1547", dict(range_start_min=540, range_end_min=555, entry_start_min=575, bar_min=5, stop_mult=0.15, size_3of3=1.5, exit_min_et=947)),
        ("T_V2_PRE_0900_s15_x20_1547", dict(range_start_min=540, range_end_min=555, entry_start_min=575, bar_min=5, stop_mult=0.15, size_3of3=2.0, exit_min_et=947)),
        ("T_V2_PRE_0900_s15_eq_1547", dict(range_start_min=540, range_end_min=555, entry_start_min=575, bar_min=5, stop_mult=0.15, size_3of3=1.0, exit_min_et=947)),
        ("T_V2_PRE_0900_s20_x15_1547", dict(range_start_min=540, range_end_min=555, entry_start_min=575, bar_min=5, stop_mult=0.20, size_3of3=1.5, exit_min_et=947)),
        ("T_V2_PRE_0900_s20_x20_1543", dict(range_start_min=540, range_end_min=555, entry_start_min=575, bar_min=5, stop_mult=0.20, size_3of3=2.0, exit_min_et=943)),
        ("T_V2_PRE_0830_s15_x15_1547", dict(range_start_min=510, range_end_min=555, entry_start_min=575, bar_min=5, stop_mult=0.15, size_3of3=1.5, exit_min_et=947)),
        ("T_V2_PRE_0830_s15_x20_1547", dict(range_start_min=510, range_end_min=555, entry_start_min=575, bar_min=5, stop_mult=0.15, size_3of3=2.0, exit_min_et=947)),
        ("T_V2_PRE_0830_s20_x15_1543", dict(range_start_min=510, range_end_min=555, entry_start_min=575, bar_min=5, stop_mult=0.20, size_3of3=1.5, exit_min_et=943)),
        ("T_V2_PRE_0830_s15_eod_x15", dict(range_start_min=510, range_end_min=555, entry_start_min=575, bar_min=5, stop_mult=0.15, vwap_exit_bars=0, size_3of3=1.5, exit_min_et=947)),
    ]
    for nm, kw in t_pre_specs:
        reg_t(nm, "preopen_h1", run_t_v2_range_bo(M_nq, feat_nq, **kw))

    # T_V2_DECOUPLED_ORB
    t_orb_specs = [
        ("T_V2_ORB10_5m_vwap_s15_x15", dict(range_start_min=570, range_end_min=580, entry_start_min=585, bar_min=5, stop_mult=0.15, vwap_exit_bars=2, size_3of3=1.5, exit_min_et=947)),
        ("T_V2_ORB20_5m_vwap_s15_x15", dict(range_start_min=570, range_end_min=590, entry_start_min=595, bar_min=5, stop_mult=0.15, vwap_exit_bars=2, size_3of3=1.5, exit_min_et=947)),
        ("T_V2_ORB20_5m_vwap_s20_x20", dict(range_start_min=570, range_end_min=590, entry_start_min=595, bar_min=5, stop_mult=0.20, vwap_exit_bars=2, size_3of3=2.0, exit_min_et=943)),
        ("T_V2_ORB20_7m_vwap_s15_x15", dict(range_start_min=570, range_end_min=590, entry_start_min=597, bar_min=7, stop_mult=0.15, vwap_exit_bars=2, size_3of3=1.5, exit_min_et=947)),
        ("T_V2_ORB20s_5m_vwap_s15_x15", dict(range_start_min=575, range_end_min=595, entry_start_min=600, bar_min=5, stop_mult=0.15, vwap_exit_bars=2, size_3of3=1.5, exit_min_et=947)),
        ("T_V2_ORB20s_5m_ch35_s15_x15", dict(range_start_min=575, range_end_min=595, entry_start_min=600, bar_min=5, stop_mult=0.15, vwap_exit_bars=0, chandelier_atr_mult=0.35, size_3of3=1.5, exit_min_et=947)),
        ("T_V2_ORB30_5m_vwap_s15_x15", dict(range_start_min=570, range_end_min=600, entry_start_min=605, bar_min=5, stop_mult=0.15, vwap_exit_bars=2, size_3of3=1.5, exit_min_et=947)),
        ("T_V2_ORB30_5m_eod_s15_x15", dict(range_start_min=570, range_end_min=600, entry_start_min=605, bar_min=5, stop_mult=0.15, vwap_exit_bars=0, size_3of3=1.5, exit_min_et=947)),
        ("T_V2_ORB30_7m_vwap_s15_x15", dict(range_start_min=570, range_end_min=600, entry_start_min=607, bar_min=7, stop_mult=0.15, vwap_exit_bars=2, size_3of3=1.5, exit_min_et=947)),
        ("T_V2_ORB30_5m_unfilt_x15", dict(range_start_min=570, range_end_min=600, entry_start_min=605, bar_min=5, stop_mult=0.20, vwap_exit_bars=2, use_ctx_filter=False, size_3of3=1.5, size_2of3=1.0, size_other=0.5, exit_min_et=947)),
        ("T_V2_ORB20_5m_unfilt_x15", dict(range_start_min=570, range_end_min=590, entry_start_min=595, bar_min=5, stop_mult=0.20, vwap_exit_bars=2, use_ctx_filter=False, size_3of3=1.5, size_2of3=1.0, size_other=0.5, exit_min_et=947)),
    ]
    for nm, kw in t_orb_specs:
        reg_t(nm, "decoupled_orb", run_t_v2_range_bo(M_nq, feat_nq, **kw))

    # T_V2_CAUSAL_SCORE (expanding ridge on 6 clean features)
    ridge_942 = _compute_causal_ridge_directions(M_nq, feat_nq, 570, 582, alpha=25.0, min_train=120, exit_min_et=947)
    ridge_950 = _compute_causal_ridge_directions(M_nq, feat_nq, 575, 590, alpha=25.0, min_train=120, exit_min_et=947)
    t_ridge_specs = [
        ("T_V2_RIDGE_942_vwap_s20", dict(range_start_min=570, range_end_min=582, entry_start_min=587, bar_min=5, stop_mult=0.20, vwap_exit_bars=2, use_ctx_filter=False, size_3of3=1.0, size_2of3=1.0, size_other=1.0, exit_min_et=947, side_override=ridge_942)),
        ("T_V2_RIDGE_942_eod_s20", dict(range_start_min=570, range_end_min=582, entry_start_min=587, bar_min=5, stop_mult=0.20, vwap_exit_bars=0, use_ctx_filter=False, size_3of3=1.0, size_2of3=1.0, size_other=1.0, exit_min_et=947, side_override=ridge_942)),
        ("T_V2_RIDGE_950_vwap_s20", dict(range_start_min=575, range_end_min=590, entry_start_min=595, bar_min=5, stop_mult=0.20, vwap_exit_bars=2, use_ctx_filter=False, size_3of3=1.0, size_2of3=1.0, size_other=1.0, exit_min_et=947, side_override=ridge_950)),
        ("T_V2_RIDGE_950_ctx_s20", dict(range_start_min=575, range_end_min=590, entry_start_min=595, bar_min=5, stop_mult=0.20, vwap_exit_bars=2, use_ctx_filter=True, size_3of3=1.5, size_2of3=1.0, exit_min_et=947, side_override=ridge_950)),
    ]
    for nm, kw in t_ridge_specs:
        reg_t(nm, "causal_ridge", run_t_v2_range_bo(M_nq, feat_nq, **kw))

    # T_V2_DUO: combine best pre-open + best decoupled ORB at risk-budget 0.5/0.5, 0.7/0.7, 1.0/1.0
    best_pre = max([r for r in t_rows46 if r["family"] == "preopen_h1"], key=lambda r: (r["t_mensual_1x"], r["sum_r_1x"]))["name"]
    best_orb = max([r for r in t_rows46 if r["family"] == "decoupled_orb"], key=lambda r: (r["t_mensual_1x"], r["sum_r_1x"]))["name"]
    best_pre_eq = "T_V2_PRE_0900_s15_eq_1547"
    best_orb_eq = "T_V2_ORB30_5m_vwap_s15_x15"
    reg_t("T_V2_DUO_pre_orb_05_05", "duo", combine_dfs([(t_dfs[best_pre], 0.5), (t_dfs[best_orb], 0.5)], "T"))
    reg_t("T_V2_DUO_pre_orb_07_07", "duo", combine_dfs([(t_dfs[best_pre], 0.7), (t_dfs[best_orb], 0.7)], "T"))
    reg_t("T_V2_DUO_pre_orb_10_10", "duo", combine_dfs([(t_dfs[best_pre], 1.0), (t_dfs[best_orb], 1.0)], "T"))
    # Clean DUO pairing T_V2_PRE_0900_s15_x15_1547 (px=0.2%) + T_V2_ORB20_7m_vwap_s15_x15 (MaxDD=-12.26 R, px=2.1%)
    reg_t("T_V2_DUO_p0900_o20_7m_05", "duo", combine_dfs([(t_dfs["T_V2_PRE_0900_s15_x15_1547"], 0.5), (t_dfs["T_V2_ORB20_7m_vwap_s15_x15"], 0.5)], "T"))
    reg_t("T_V2_DUO_p0900_o20_7m_06", "duo", combine_dfs([(t_dfs["T_V2_PRE_0900_s15_x15_1547"], 0.6), (t_dfs["T_V2_ORB20_7m_vwap_s15_x15"], 0.6)], "T"))
    reg_t("T_V2_DUO_p0900_o20_7m_07", "duo", combine_dfs([(t_dfs["T_V2_PRE_0900_s15_x15_1547"], 0.7), (t_dfs["T_V2_ORB20_7m_vwap_s15_x15"], 0.7)], "T"))
    reg_t("T_V2_DUO_eq_05_05", "duo", combine_dfs([(t_dfs[best_pre_eq], 0.5), (t_dfs[best_orb_eq], 0.5)], "T"))
    # Also test exact non-overlapping ORB20s + preopen 0900 (different windows!)
    reg_t("T_V2_DUO_p0900_o20s_05", "duo", combine_dfs([(t_dfs["T_V2_PRE_0900_s15_x20_1547"], 0.5), (t_dfs["T_V2_ORB20s_5m_vwap_s15_x15"], 0.5)], "T"))
    reg_t("T_V2_DUO_p0900_o20s_08", "duo", combine_dfs([(t_dfs["T_V2_PRE_0900_s15_x20_1547"], 0.8), (t_dfs["T_V2_ORB20s_5m_vwap_s15_x15"], 0.8)], "T"))
    # Unweighted 1.0x version of best_pre + best_orb for honesty
    best_pre_kw = dict(next(kw for nm, kw in t_pre_specs if nm == best_pre))
    best_pre_kw.update(size_3of3=1.0, size_2of3=1.0)
    best_orb_kw = dict(next(kw for nm, kw in t_orb_specs if nm == best_orb))
    best_orb_kw.update(size_3of3=1.0, size_2of3=1.0)
    t_pre_1x = run_t_v2_range_bo(M_nq, feat_nq, **best_pre_kw)
    t_orb_1x = run_t_v2_range_bo(M_nq, feat_nq, **best_orb_kw)
    reg_t("T_V2_DUO_1x_each_eq", "duo", combine_dfs([(t_pre_1x, 1.0), (t_orb_1x, 1.0)], "T"))
    reg_t("T_V2_DUO_1x_half_eq", "duo", combine_dfs([(t_pre_1x, 0.5), (t_orb_1x, 0.5)], "T"))
    # Pre-open + Ridge duo
    best_ridge = max([r for r in t_rows46 if r["family"] == "causal_ridge"], key=lambda r: (r["t_mensual_1x"], r["sum_r_1x"]))["name"]
    reg_t("T_V2_DUO_pre_ridge_05", "duo", combine_dfs([(t_dfs[best_pre], 0.5), (t_dfs[best_ridge], 0.5)], "T"))
    reg_t("T_V2_DUO_pre_ridge_10", "duo", combine_dfs([(t_dfs[best_pre], 1.0), (t_dfs[best_ridge], 1.0)], "T"))

    t_best, t_pick_reason = _pick_r2(t_rows46, "T_ORIG", "T")
    print(f"  T_V2 best ({t_pick_reason}): {t_best['name']} | ret={t_best['retencion_pct']}% | t={t_best['t_mensual_1x']} | e={t_best['pct_entry_pm60s']}% | x={t_best['pct_exit_pm60s']}% | corr={t_best['corr_daily_pnl']:+.3f} | jac={t_best['day_jaccard']:.3f}", flush=True)

    # [4/6] Module R_V2
    print(f"[4/6] Running R_V2 suite... (t={time.perf_counter()-t0:.1f}s)", flush=True)
    r_dfs: Dict[str, pd.DataFrame] = {"R_ORIG": r_orig}
    r_rows46: List[Dict[str, Any]] = [_eval_win("R_ORIG", "baseline", r_orig, r_orig, ds46, ms46, os46["R"])]
    r_diag_ops = [_r1._ops_for_diag("R_ORIG", _filter_win(r_orig, set(ds46)))]

    def reg_r(name: str, fam: str, df: pd.DataFrame) -> None:
        r_dfs[name] = df
        r_rows46.append(_eval_win(name, fam, df, r_orig, ds46, ms46, os46["R"]))
        r_diag_ops.append(_r1._ops_for_diag(name, _filter_win(df, set(ds46))))

    r_specs = [
        # Properly scaled Keltner (kelt_mult = 2.0..3.5 matching R_ORIG ±3.0*ATR14 selectivity!)
        ("R_V2_K7_km25_w1130_1547", dict(bar_min=7, osc_type="keltner", ma_period=21, vol_period=14, kelt_mult=2.5, upper_thr=1.0, lower_thr=-1.0, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=690, exit_min_et=947)),
        ("R_V2_K7_km30_w1130_1547", dict(bar_min=7, osc_type="keltner", ma_period=21, vol_period=14, kelt_mult=3.0, upper_thr=1.0, lower_thr=-1.0, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=690, exit_min_et=947)),
        ("R_V2_K7_km30_w1200_1543", dict(bar_min=7, osc_type="keltner", ma_period=21, vol_period=14, kelt_mult=3.0, upper_thr=1.0, lower_thr=-1.0, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=720, exit_min_et=943)),
        ("R_V2_K7_km30_ctx_1547", dict(bar_min=7, osc_type="keltner", ma_period=21, vol_period=14, kelt_mult=3.0, upper_thr=1.0, lower_thr=-1.0, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=690, exit_min_et=947, size_ctx_hi=1.50, size_ctx_lo=0.75)),
        ("R_V2_K11_km25_w1130_1547", dict(bar_min=11, osc_type="keltner", ma_period=21, vol_period=14, kelt_mult=2.5, upper_thr=1.0, lower_thr=-1.0, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=690, exit_min_et=947)),
        ("R_V2_K11_km30_w1130_1547", dict(bar_min=11, osc_type="keltner", ma_period=21, vol_period=14, kelt_mult=3.0, upper_thr=1.0, lower_thr=-1.0, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=690, exit_min_et=947)),
        ("R_V2_K11_km30_w1200_1543", dict(bar_min=11, osc_type="keltner", ma_period=21, vol_period=14, kelt_mult=3.0, upper_thr=1.0, lower_thr=-1.0, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=720, exit_min_et=943)),
        ("R_V2_K11_km30_ctx_1547", dict(bar_min=11, osc_type="keltner", ma_period=21, vol_period=14, kelt_mult=3.0, upper_thr=1.0, lower_thr=-1.0, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=690, exit_min_et=947, size_ctx_hi=1.50, size_ctx_lo=0.75)),
        ("R_V2_K11_km35_w1200_1547", dict(bar_min=11, osc_type="keltner", ma_period=21, vol_period=14, kelt_mult=3.5, upper_thr=1.0, lower_thr=-1.0, vwap_atr_mult=2.8, entry_start_min=575, entry_end_min=720, exit_min_et=947)),
        ("R_V2_K13_km25_w1200_1547", dict(bar_min=13, osc_type="keltner", ma_period=21, vol_period=14, kelt_mult=2.5, upper_thr=1.0, lower_thr=-1.0, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=720, exit_min_et=947)),
        ("R_V2_K13_km30_w1130_1547", dict(bar_min=13, osc_type="keltner", ma_period=21, vol_period=14, kelt_mult=3.0, upper_thr=1.0, lower_thr=-1.0, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=690, exit_min_et=947)),
        ("R_V2_K13_km30_w1200_1547", dict(bar_min=13, osc_type="keltner", ma_period=21, vol_period=14, kelt_mult=3.0, upper_thr=1.0, lower_thr=-1.0, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=720, exit_min_et=947)),
        ("R_V2_K13_km30_ctx_1547", dict(bar_min=13, osc_type="keltner", ma_period=21, vol_period=14, kelt_mult=3.0, upper_thr=1.0, lower_thr=-1.0, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=720, exit_min_et=947, size_ctx_hi=1.50, size_ctx_lo=0.75)),
        ("R_V2_K13_km30_ctx_1543", dict(bar_min=13, osc_type="keltner", ma_period=21, vol_period=14, kelt_mult=3.0, upper_thr=1.0, lower_thr=-1.0, vwap_atr_mult=2.8, entry_start_min=575, entry_end_min=720, exit_min_et=943, size_ctx_hi=1.35, size_ctx_lo=0.75)),
        # Properly scaled Z-score (thr = 1.6..2.5 std devs!)
        ("R_V2_Z7_t18_w1130_1547", dict(bar_min=7, osc_type="zscore", vol_period=20, upper_thr=1.8, lower_thr=-1.8, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=690, exit_min_et=947)),
        ("R_V2_Z7_t20_w1200_1547", dict(bar_min=7, osc_type="zscore", vol_period=20, upper_thr=2.0, lower_thr=-2.0, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=720, exit_min_et=947)),
        ("R_V2_Z7_t22_w1200_1547", dict(bar_min=7, osc_type="zscore", vol_period=20, upper_thr=2.2, lower_thr=-2.2, vwap_atr_mult=2.8, entry_start_min=575, entry_end_min=720, exit_min_et=947)),
        ("R_V2_Z11_t18_w1130_1547", dict(bar_min=11, osc_type="zscore", vol_period=20, upper_thr=1.8, lower_thr=-1.8, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=690, exit_min_et=947)),
        ("R_V2_Z11_t20_w1145_1543", dict(bar_min=11, osc_type="zscore", vol_period=20, upper_thr=2.0, lower_thr=-2.0, vwap_atr_mult=2.5, entry_start_min=580, entry_end_min=705, exit_min_et=943)),
        ("R_V2_Z11_t20_ctx_1547", dict(bar_min=11, osc_type="zscore", vol_period=20, upper_thr=2.0, lower_thr=-2.0, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=720, exit_min_et=947, size_ctx_hi=1.50, size_ctx_lo=0.75)),
        ("R_V2_Z13_t16_ctx_1547", dict(bar_min=13, osc_type="zscore", vol_period=20, upper_thr=1.6, lower_thr=-1.6, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=720, exit_min_et=947, size_ctx_hi=1.50, size_ctx_lo=0.75)),
        ("R_V2_Z13_t18_w1200_1547", dict(bar_min=13, osc_type="zscore", vol_period=20, upper_thr=1.8, lower_thr=-1.8, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=720, exit_min_et=947)),
        ("R_V2_Z13_t20_w1200_1547", dict(bar_min=13, osc_type="zscore", vol_period=20, upper_thr=2.0, lower_thr=-2.0, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=720, exit_min_et=947)),
        ("R_V2_Z13_t20_ctx_1547", dict(bar_min=13, osc_type="zscore", vol_period=20, upper_thr=2.0, lower_thr=-2.0, vwap_atr_mult=2.8, entry_start_min=575, entry_end_min=720, exit_min_et=947, size_ctx_hi=1.50, size_ctx_lo=0.75)),
        ("R_V2_Z13_t10_ctx_1547", dict(bar_min=13, osc_type="zscore", vol_period=20, upper_thr=1.0, lower_thr=-1.0, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=720, exit_min_et=947, size_ctx_hi=1.50, size_ctx_lo=0.75)),
        ("R_V2_K11_km25_st05_1547", dict(bar_min=11, osc_type="keltner", ma_period=21, vol_period=14, kelt_mult=2.5, upper_thr=1.0, lower_thr=-1.0, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=690, exit_min_et=947, stop_atr_mult=0.50)),
        ("R_V2_K11_km30_vwap2_1547", dict(bar_min=11, osc_type="keltner", ma_period=21, vol_period=14, kelt_mult=3.0, upper_thr=1.0, lower_thr=-1.0, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=690, exit_min_et=947, exit_vwap_bars=2)),
        ("R_V2_Z13_t18_st05_1547", dict(bar_min=13, osc_type="zscore", vol_period=20, upper_thr=1.8, lower_thr=-1.8, vwap_atr_mult=2.5, entry_start_min=575, entry_end_min=720, exit_min_et=947, stop_atr_mult=0.50)),
    ]
    for nm, kw in r_specs:
        fam = "zscore" if "_Z" in nm else "keltner"
        reg_r(nm, fam, run_r_v2(M_nq, feat_nq, **kw))

    # 2-clock coprime ensembles (0.5R + 0.5R)
    reg_r("R_V2_ENS_K7_K13_km30", "ensemble", combine_dfs([(r_dfs["R_V2_K7_km30_w1130_1547"], 0.5), (r_dfs["R_V2_K13_km30_w1200_1547"], 0.5)], "R"))
    reg_r("R_V2_ENS_K7_K13_ctx", "ensemble", combine_dfs([(r_dfs["R_V2_K7_km30_ctx_1547"], 0.5), (r_dfs["R_V2_K13_km30_ctx_1547"], 0.5)], "R"))
    reg_r("R_V2_ENS_K11_K13_km30", "ensemble", combine_dfs([(r_dfs["R_V2_K11_km30_w1130_1547"], 0.5), (r_dfs["R_V2_K13_km30_w1200_1547"], 0.5)], "R"))
    reg_r("R_V2_ENS_K11_K13_ctx", "ensemble", combine_dfs([(r_dfs["R_V2_K11_km30_ctx_1547"], 0.5), (r_dfs["R_V2_K13_km30_ctx_1547"], 0.5)], "R"))
    reg_r("R_V2_ENS_Z7_Z13_t20", "ensemble", combine_dfs([(r_dfs["R_V2_Z7_t20_w1200_1547"], 0.5), (r_dfs["R_V2_Z13_t20_w1200_1547"], 0.5)], "R"))
    reg_r("R_V2_ENS_Z11_K13_ctx", "ensemble", combine_dfs([(r_dfs["R_V2_Z11_t20_ctx_1547"], 0.5), (r_dfs["R_V2_K13_km30_ctx_1547"], 0.5)], "R"))
    reg_r("R_V2_ENS_K11_Z13_05", "ensemble", combine_dfs([(r_dfs["R_V2_K11_km30_w1130_1547"], 0.5), (r_dfs["R_V2_Z13_t20_w1200_1547"], 0.5)], "R"))
    reg_r("R_V2_ENS_Z11_Z13_05", "ensemble", combine_dfs([(r_dfs["R_V2_Z11_t20_w1145_1543"], 0.5), (r_dfs["R_V2_Z13_t18_w1200_1547"], 0.5)], "R"))

    r_best, r_pick_reason = _pick_r2(r_rows46, "R_ORIG", "R")
    print(f"  R_V2 best ({r_pick_reason}): {r_best['name']} | ret={r_best['retencion_pct']}% | t={r_best['t_mensual_1x']} | e={r_best['pct_entry_pm60s']}% | x={r_best['pct_exit_pm60s']}% | corr={r_best['corr_daily_pnl']:+.3f} | jac={r_best['day_jaccard']:.3f}", flush=True)

    # [5/6] Module W_V2 & ES sister
    print(f"[5/6] Running W_V2 & ES sister suite... (t={time.perf_counter()-t0:.1f}s)", flush=True)
    w_dfs: Dict[str, pd.DataFrame] = {"W_ORIG": w_orig}
    w_rows46: List[Dict[str, Any]] = [_eval_win("W_ORIG", "baseline", w_orig, w_orig, ds46, ms46, os46["W"])]
    w_diag_ops = [_r1._ops_for_diag("W_ORIG", _filter_win(w_orig, set(ds46)))]

    def reg_w(name: str, fam: str, df: pd.DataFrame) -> None:
        w_dfs[name] = df
        w_rows46.append(_eval_win(name, fam, df, w_orig, ds46, ms46, os46["W"]))
        w_diag_ops.append(_r1._ops_for_diag(name, _filter_win(df, set(ds46))))

    w_specs = [
        ("W_V2_b7_a1_s25_1547", dict(bar_min=7, entry_start_min=577, entry_end_min=690, stop_atr_mult=0.25, exit_min_et=947, accept_bars=1)),
        ("W_V2_b7_a2_s25_1547", dict(bar_min=7, entry_start_min=577, entry_end_min=690, stop_atr_mult=0.25, exit_min_et=947, accept_bars=2)),
        ("W_V2_b7p2_a2_s25_1547", dict(bar_min=7, phase_min=2, entry_start_min=579, entry_end_min=690, stop_atr_mult=0.25, exit_min_et=947, accept_bars=2)),
        ("W_V2_b7_a1_s30_1543", dict(bar_min=7, entry_start_min=577, entry_end_min=690, stop_atr_mult=0.30, exit_min_et=943, accept_bars=1)),
        ("W_V2_b7_slope_s25_1547", dict(bar_min=7, entry_start_min=577, entry_end_min=690, stop_atr_mult=0.25, exit_min_et=947, accept_bars=1, require_vwap_slope=True)),
        ("W_V2_b7_ctx_s25_1547", dict(bar_min=7, entry_start_min=577, entry_end_min=690, stop_atr_mult=0.25, exit_min_et=947, accept_bars=1, use_ctx_gate=True)),
        ("W_V2_b7_ctxsz_s25_1547", dict(bar_min=7, entry_start_min=577, entry_end_min=690, stop_atr_mult=0.25, exit_min_et=947, accept_bars=1, size_ctx_hi=1.5, size_ctx_lo=0.75)),
        ("W_V2_b11_a1_s25_1547", dict(bar_min=11, entry_start_min=581, entry_end_min=720, stop_atr_mult=0.25, exit_min_et=947, accept_bars=1)),
        ("W_V2_b11_a2_s25_1547", dict(bar_min=11, entry_start_min=581, entry_end_min=720, stop_atr_mult=0.25, exit_min_et=947, accept_bars=2)),
        ("W_V2_b11p2_a2_s25_1547", dict(bar_min=11, phase_min=2, entry_start_min=583, entry_end_min=720, stop_atr_mult=0.25, exit_min_et=947, accept_bars=2)),
        ("W_V2_b11p3_a2_s25_1543", dict(bar_min=11, phase_min=3, entry_start_min=584, entry_end_min=720, stop_atr_mult=0.25, exit_min_et=943, accept_bars=2)),
        ("W_V2_b13_a2_s25_1547", dict(bar_min=13, entry_start_min=583, entry_end_min=720, stop_atr_mult=0.25, exit_min_et=947, accept_bars=2)),
        ("W_V2_b11_a1_s30_1543", dict(bar_min=11, entry_start_min=581, entry_end_min=720, stop_atr_mult=0.30, exit_min_et=943, accept_bars=1)),
        ("W_V2_b11_slope_s25_1547", dict(bar_min=11, entry_start_min=581, entry_end_min=720, stop_atr_mult=0.25, exit_min_et=947, accept_bars=1, require_vwap_slope=True)),
        ("W_V2_b11_ctx_s25_1547", dict(bar_min=11, entry_start_min=581, entry_end_min=720, stop_atr_mult=0.25, exit_min_et=947, accept_bars=1, use_ctx_gate=True)),
        ("W_V2_b11_ctxsz_s30_1543", dict(bar_min=11, entry_start_min=581, entry_end_min=720, stop_atr_mult=0.30, exit_min_et=943, accept_bars=1, size_ctx_hi=1.5, size_ctx_lo=0.75)),
    ]
    for nm, kw in w_specs:
        reg_w(nm, "w_eod_rebuild", run_w_v2(M_nq, feat_nq, **kw))

    # ES sister (reported separately)
    w_es_best = run_w_v2(M_es, feat_es, bar_min=11, entry_start_min=581, entry_end_min=720, stop_atr_mult=0.25, exit_min_et=947, accept_bars=1, inst="ES")
    w_es_b7 = run_w_v2(M_es, feat_es, bar_min=7, entry_start_min=577, entry_end_min=690, stop_atr_mult=0.25, exit_min_et=947, accept_bars=1, inst="ES")
    w_es_rows46 = [
        _eval_win("W_V2_ES_b7_s25_1547", "es_sister", w_es_b7, w_orig, ds46, ms46, os46["W"]),
        _eval_win("W_V2_ES_b11_s25_1547", "es_sister", w_es_best, w_orig, ds46, ms46, os46["W"]),
    ]

    w_best, w_pick_reason = _pick_r2(w_rows46, "W_ORIG", "W")
    print(f"  W_V2 best ({w_pick_reason}): {w_best['name']} | ret={w_best['retencion_pct']}% | t={w_best['t_mensual_1x']} | e={w_best['pct_entry_pm60s']}% | x={w_best['pct_exit_pm60s']}% | corr={w_best['corr_daily_pnl']:+.3f} | jac={w_best['day_jaccard']:.3f}", flush=True)

    # [6/6] Module N_V2
    print(f"[6/6] Running N_V2 suite... (t={time.perf_counter()-t0:.1f}s)", flush=True)
    n_dfs: Dict[str, pd.DataFrame] = {"N_ORIG": n_orig}
    n_rows46: List[Dict[str, Any]] = [_eval_win("N_ORIG", "baseline", n_orig, n_orig, ds46, ms46, os46["N"])]
    n_diag_ops = [_r1._ops_for_diag("N_ORIG", _filter_win(n_orig, set(ds46)))]

    def reg_n(name: str, fam: str, df: pd.DataFrame) -> None:
        n_dfs[name] = df
        n_rows46.append(_eval_win(name, fam, df, n_orig, ds46, ms46, os46["N"]))
        n_diag_ops.append(_r1._ops_for_diag(name, _filter_win(df, set(ds46))))

    n_specs = [
        ("N_V2_d3_b7_eod_1543", dict(donchian_days=3, bar_min=7, exit_mode="eod", exit_min_et=943)),
        ("N_V2_d3_b7_vwap2_1543", dict(donchian_days=3, bar_min=7, exit_mode="vwap2", exit_min_et=943)),
        ("N_V2_d3_b7_ch35_1543", dict(donchian_days=3, bar_min=7, exit_mode="chand035", exit_min_et=943)),
        ("N_V2_d3_b11_eod_1547", dict(donchian_days=3, bar_min=11, exit_mode="eod", exit_min_et=947)),
        ("N_V2_d3_b11_ch50_1547", dict(donchian_days=3, bar_min=11, exit_mode="chand050", exit_min_et=947)),
        ("N_V2_d7_b7_eod_1543", dict(donchian_days=7, bar_min=7, exit_mode="eod", exit_min_et=943)),
        ("N_V2_d7_b7_vwap2_1543", dict(donchian_days=7, bar_min=7, exit_mode="vwap2", exit_min_et=943)),
        ("N_V2_d7_b7_ch35_1543", dict(donchian_days=7, bar_min=7, exit_mode="chand035", exit_min_et=943)),
        ("N_V2_d7_b11_eod_1547", dict(donchian_days=7, bar_min=11, exit_mode="eod", exit_min_et=947)),
        ("N_V2_d7_b11_vwap2_1547", dict(donchian_days=7, bar_min=11, exit_mode="vwap2", exit_min_et=947)),
        ("N_V2_d7_b11_ch50_1547", dict(donchian_days=7, bar_min=11, exit_mode="chand050", exit_min_et=947)),
        ("N_V2_d10_b7_eod_1543", dict(donchian_days=10, bar_min=7, exit_mode="eod", exit_min_et=943)),
        ("N_V2_d10_b7_ch35_1543", dict(donchian_days=10, bar_min=7, exit_mode="chand035", exit_min_et=943)),
        ("N_V2_d10_b11_eod_1547", dict(donchian_days=10, bar_min=11, exit_mode="eod", exit_min_et=947)),
        ("N_V2_d10_b11_vwap2_1547", dict(donchian_days=10, bar_min=11, exit_mode="vwap2", exit_min_et=947)),
        ("N_V2_d7_b7_ctxsz_eod", dict(donchian_days=7, bar_min=7, exit_mode="eod", exit_min_et=943, size_ctx_hi=1.5, size_ctx_lo=0.75)),
        ("N_V2_d10_b7_ctxsz_eod", dict(donchian_days=10, bar_min=7, exit_mode="eod", exit_min_et=943, size_ctx_hi=1.5, size_ctx_lo=0.75)),
        ("N_V2_d7_b11_ctx_eod", dict(donchian_days=7, bar_min=11, exit_mode="eod", exit_min_et=947, use_ctx_gate=True)),
        ("N_V2_d3_b7_ctxsz_eod", dict(donchian_days=3, bar_min=7, exit_mode="eod", exit_min_et=943, size_ctx_hi=1.5, size_ctx_lo=0.75)),
        ("N_V2_d3_b11_ctxsz_ch50", dict(donchian_days=3, bar_min=11, exit_mode="chand050", exit_min_et=947, size_ctx_hi=1.5, size_ctx_lo=0.75)),
    ]
    for nm, kw in n_specs:
        reg_n(nm, f"d{kw['donchian_days']}", run_n_v2(M_nq, feat_nq, **kw))

    n_best, n_pick_reason = _pick_r2(n_rows46, "N_ORIG", "N")
    print(f"  N_V2 best ({n_pick_reason}): {n_best['name']} | ret={n_best['retencion_pct']}% | t={n_best['t_mensual_1x']} | e={n_best['pct_entry_pm60s']}% | x={n_best['pct_exit_pm60s']}% | corr={n_best['corr_daily_pnl']:+.3f} | jac={n_best['day_jaccard']:.3f}", flush=True)

    # +1m latency stress on winning picks!
    print("Running +1m latency stress and 60m/116m evaluations on winners...", flush=True)

    def _run_t_by_name(nm: str, delay_bars: int = 0) -> pd.DataFrame:
        pre_map = dict(t_pre_specs)
        orb_map = dict(t_orb_specs)
        rdg_map = dict(t_ridge_specs)
        if nm in pre_map:
            return run_t_v2_range_bo(M_nq, feat_nq, delay_bars=delay_bars, **pre_map[nm])
        if nm in orb_map:
            return run_t_v2_range_bo(M_nq, feat_nq, delay_bars=delay_bars, **orb_map[nm])
        if nm in rdg_map:
            return run_t_v2_range_bo(M_nq, feat_nq, delay_bars=delay_bars, **rdg_map[nm])
        if nm == "T_V2_DUO_pre_orb_05_05":
            return combine_dfs([(_run_t_by_name(best_pre, delay_bars), 0.5), (_run_t_by_name(best_orb, delay_bars), 0.5)], "T")
        if nm == "T_V2_DUO_pre_orb_07_07":
            return combine_dfs([(_run_t_by_name(best_pre, delay_bars), 0.7), (_run_t_by_name(best_orb, delay_bars), 0.7)], "T")
        if nm == "T_V2_DUO_pre_orb_10_10":
            return combine_dfs([(_run_t_by_name(best_pre, delay_bars), 1.0), (_run_t_by_name(best_orb, delay_bars), 1.0)], "T")
        if nm == "T_V2_DUO_p0900_o20_7m_05":
            return combine_dfs([(_run_t_by_name("T_V2_PRE_0900_s15_x15_1547", delay_bars), 0.5), (_run_t_by_name("T_V2_ORB20_7m_vwap_s15_x15", delay_bars), 0.5)], "T")
        if nm == "T_V2_DUO_p0900_o20_7m_06":
            return combine_dfs([(_run_t_by_name("T_V2_PRE_0900_s15_x15_1547", delay_bars), 0.6), (_run_t_by_name("T_V2_ORB20_7m_vwap_s15_x15", delay_bars), 0.6)], "T")
        if nm == "T_V2_DUO_p0900_o20_7m_07":
            return combine_dfs([(_run_t_by_name("T_V2_PRE_0900_s15_x15_1547", delay_bars), 0.7), (_run_t_by_name("T_V2_ORB20_7m_vwap_s15_x15", delay_bars), 0.7)], "T")
        if nm == "T_V2_DUO_eq_05_05":
            return combine_dfs([(_run_t_by_name(best_pre_eq, delay_bars), 0.5), (_run_t_by_name(best_orb_eq, delay_bars), 0.5)], "T")
        if nm == "T_V2_DUO_p0900_o20s_05":
            return combine_dfs([(_run_t_by_name("T_V2_PRE_0900_s15_x20_1547", delay_bars), 0.5), (_run_t_by_name("T_V2_ORB20s_5m_vwap_s15_x15", delay_bars), 0.5)], "T")
        if nm == "T_V2_DUO_p0900_o20s_08":
            return combine_dfs([(_run_t_by_name("T_V2_PRE_0900_s15_x20_1547", delay_bars), 0.8), (_run_t_by_name("T_V2_ORB20s_5m_vwap_s15_x15", delay_bars), 0.8)], "T")
        if nm == "T_V2_DUO_1x_each_eq":
            return combine_dfs([(run_t_v2_range_bo(M_nq, feat_nq, delay_bars=delay_bars, **best_pre_kw), 1.0), (run_t_v2_range_bo(M_nq, feat_nq, delay_bars=delay_bars, **best_orb_kw), 1.0)], "T")
        if nm == "T_V2_DUO_1x_half_eq":
            return combine_dfs([(run_t_v2_range_bo(M_nq, feat_nq, delay_bars=delay_bars, **best_pre_kw), 0.5), (run_t_v2_range_bo(M_nq, feat_nq, delay_bars=delay_bars, **best_orb_kw), 0.5)], "T")
        if nm == "T_V2_DUO_pre_ridge_05":
            return combine_dfs([(_run_t_by_name(best_pre, delay_bars), 0.5), (_run_t_by_name(best_ridge, delay_bars), 0.5)], "T")
        if nm == "T_V2_DUO_pre_ridge_10":
            return combine_dfs([(_run_t_by_name(best_pre, delay_bars), 1.0), (_run_t_by_name(best_ridge, delay_bars), 1.0)], "T")
        return t_dfs[nm]

    def _run_r_by_name(nm: str, delay_bars: int = 0) -> pd.DataFrame:
        rm = dict(r_specs)
        if nm in rm:
            return run_r_v2(M_nq, feat_nq, delay_bars=delay_bars, **rm[nm])
        ens_map = {
            "R_V2_ENS_K7_K13_km30": ("R_V2_K7_km30_w1130_1547", "R_V2_K13_km30_w1200_1547"),
            "R_V2_ENS_K7_K13_ctx": ("R_V2_K7_km30_ctx_1547", "R_V2_K13_km30_ctx_1547"),
            "R_V2_ENS_K11_K13_km30": ("R_V2_K11_km30_w1130_1547", "R_V2_K13_km30_w1200_1547"),
            "R_V2_ENS_K11_K13_ctx": ("R_V2_K11_km30_ctx_1547", "R_V2_K13_km30_ctx_1547"),
            "R_V2_ENS_Z7_Z13_t20": ("R_V2_Z7_t20_w1200_1547", "R_V2_Z13_t20_w1200_1547"),
            "R_V2_ENS_Z11_K13_ctx": ("R_V2_Z11_t20_ctx_1547", "R_V2_K13_km30_ctx_1547"),
            "R_V2_ENS_K11_Z13_05": ("R_V2_K11_km30_w1130_1547", "R_V2_Z13_t20_w1200_1547"),
            "R_V2_ENS_Z11_Z13_05": ("R_V2_Z11_t20_w1145_1543", "R_V2_Z13_t18_w1200_1547"),
        }
        a, b = ens_map[nm]
        return combine_dfs([(run_r_v2(M_nq, feat_nq, delay_bars=delay_bars, **rm[a]), 0.5), (run_r_v2(M_nq, feat_nq, delay_bars=delay_bars, **rm[b]), 0.5)], "R")

    t_lat1 = _eval_win(f"{t_best['name']}_lat1m", "latency", _run_t_by_name(t_best["name"], 1), t_orig, ds46, ms46, os46["T"])
    r_lat1 = _eval_win(f"{r_best['name']}_lat1m", "latency", _run_r_by_name(r_best["name"], 1), r_orig, ds46, ms46, os46["R"])
    w_lat1 = _eval_win(f"{w_best['name']}_lat1m", "latency", run_w_v2(M_nq, feat_nq, delay_bars=1, **dict(w_specs)[w_best["name"]]), w_orig, ds46, ms46, os46["W"])
    n_lat1 = _eval_win(f"{n_best['name']}_lat1m", "latency", run_n_v2(M_nq, feat_nq, delay_bars=1, **dict(n_specs)[n_best["name"]]), n_orig, ds46, ms46, os46["N"])

    # 60m & 116m evaluations for ORIG vs WINNING PICK
    winners = {
        "T": ("T_ORIG", t_orig, t_best["name"], t_dfs[t_best["name"]], t_best, t_pick_reason, t_lat1),
        "R": ("R_ORIG", r_orig, r_best["name"], r_dfs[r_best["name"]], r_best, r_pick_reason, r_lat1),
        "W": ("W_ORIG", w_orig, w_best["name"], w_dfs[w_best["name"]], w_best, w_pick_reason, w_lat1),
        "N": ("N_ORIG", n_orig, n_best["name"], n_dfs[n_best["name"]], n_best, n_pick_reason, n_lat1),
    }
    multi_win: Dict[str, Any] = {}
    for mod, (onm, odf, vnm, vdf, v46, reason, lat1) in winners.items():
        multi_win[mod] = {
            "pick_name": vnm,
            "pick_reason": reason,
            "orig_46m": _eval_win(onm, "baseline", odf, odf, ds46, ms46, os46[mod]),
            "v2_46m": v46,
            "v2_46m_lat1m": lat1,
            "orig_60m": _eval_win(onm, "baseline", odf, odf, ds60, ms60, os60[mod]),
            "v2_60m": _eval_win(vnm, "v2", vdf, odf, ds60, ms60, os60[mod]),
            "orig_116m": _eval_win(onm, "baseline", odf, odf, ds116, ms116, os116[mod]),
            "v2_116m": _eval_win(vnm, "v2", vdf, odf, ds116, ms116, os116[mod]),
        }

    # Diagnostics K55 / K56 (on 46m DESC)
    diag = {}
    for mod, ops_list, (_, _, vnm, vdf, _, _, _) in [
        ("T", t_diag_ops, winners["T"]),
        ("R", r_diag_ops, winners["R"]),
        ("W", w_diag_ops, winners["W"]),
        ("N", n_diag_ops, winners["N"]),
    ]:
        dg_m = DG.diagnostico(pd.concat(ops_list, ignore_index=True))
        v_ops = _r1._ops_for_diag(vnm, _filter_win(vdf, set(ds46)))
        ep_m = DG.episodios(v_ops)
        fr_m = DG.frecuencia(v_ops, len(ms46))
        diag[mod] = {"grilla": dg_m, "episodios": ep_m, "frecuencia": fr_m}

    # Save DAILY_R.json matching exact required schema
    ds46_set = set(ds46)
    ds60_set = set(ds60)
    daily_payload: Dict[str, Any] = {"group": "TRWN", "modules": {}}
    for mod, (onm, odf, vnm, vdf, v46, _, _) in winners.items():
        daily_payload["modules"][onm] = {
            "n_ops_46m": int(len(_filter_win(odf, ds46_set))),
            "e_sync_60s": 100.0,
            "x_sync_60s": 100.0,
            "exact_px": 100.0,
            "jaccard": 1.0,
            "day_jaccard": 1.0,
            "corr_daily_pnl": 1.0,
            "daily_r_mnq": _daily_r_dict(odf, all_desc, "base", True),
            "daily_r_mnq_adv": _daily_r_dict(odf, all_desc, "adverso", True),
            "daily_r_nq": _daily_r_dict(odf, all_desc, "base", False),
            "trades_meta_46m": _trades_meta(odf, ds46_set, True),
            "trades_meta_60m": _trades_meta(odf, ds60_set, True),
        }
        daily_payload["modules"][f"{mod}_V2"] = {
            "variant_name": vnm,
            "n_ops_46m": int(len(_filter_win(vdf, ds46_set))),
            "e_sync_60s": v46["pct_entry_pm60s"],
            "x_sync_60s": v46["pct_exit_pm60s"],
            "exact_px": v46["pct_exact_entry_px"],
            "jaccard": v46["jaccard_open_min"],
            "day_jaccard": v46["day_jaccard"],
            "corr_daily_pnl": v46["corr_daily_pnl"],
            "daily_r_mnq": _daily_r_dict(vdf, all_desc, "base", True),
            "daily_r_mnq_adv": _daily_r_dict(vdf, all_desc, "adverso", True),
            "daily_r_nq": _daily_r_dict(vdf, all_desc, "base", False),
            "trades_meta_46m": _trades_meta(vdf, ds46_set, True),
            "trades_meta_60m": _trades_meta(vdf, ds60_set, True),
        }
    daily_path = OUT_DIR / "DAILY_R.json"
    daily_path.write_text(json.dumps(daily_payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    daily_mb = daily_path.stat().st_size / (1024 * 1024)
    print(f"  Wrote {daily_path.name} ({daily_mb:.2f} MB)", flush=True)

    # Save RESULTADO.json
    res_json = {
        "governance": {
            "partition": "HOLDOUT-A5 DESC only (< 2026-10-01)",
            "clock_rule": "docs/incidents/RELOJ_M1_NT8_INICIO_2026-12-25.md",
            "gap_rule": "docs/incidents/RANGO_MEDIO_CRUZA_HUECOS_DESC_2026-12-25.md",
            "roll_exclusion": "M.empalme + next session + FTM_ROLL/DEGRADED (K68)",
            "windows": {
                "46m": [WIN_46[0], WIN_46[1], len(ds46), len(ms46)],
                "60m": [WIN_60[0], WIN_60[1], len(ds60), len(ms60)],
                "116m": [WIN_116[0], WIN_116[1], len(ds116), len(ms116)],
            },
            "costs": {s: {"base_pts": round(costos.friccion_rt_puntos(s, "base"), 4), "adv_pts": round(costos.friccion_rt_puntos(s, "adverso"), 4)} for s in ("NQ", "MNQ", "ES", "MES")},
        },
        "winners_summary": multi_win,
        "T_all_46m": t_rows46,
        "R_all_46m": r_rows46,
        "W_all_46m": w_rows46,
        "W_es_sister_46m": w_es_rows46,
        "N_all_46m": n_rows46,
        "diagnostics": diag,
    }
    (OUT_DIR / "RESULTADO.json").write_text(json.dumps(res_json, indent=2, ensure_ascii=False, default=float), encoding="utf-8")

    # Write RESULTADO.md
    hdr = "| Variante | N legs | Avg Wt | Ops/m | Sum R `NQ 1x` | R/mes | `t` m | Sh | MaxDD | Ret % | `MNQ 1x` | `MNQ adv` | `e±60s` | `x±60s` | `exactPx` | DayJac | Corr |"
    sep = "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"

    md: List[str] = [
        "# Ingeniería Anti-Copy-Trading Ronda 2 — FundedSync `T`, `R`, `W`, `N` (2026-12-25)",
        "",
        "Estado: RESULTADO EXPLORATORIO (estrictamente DESC en partición HOLDOUT-A5, < 2026-10-01).",
        f"Script reproducible: [fundedsync_anticopy_r2_trwn.py](file:///{str(ROOT / 'tools/fundedsync_anticopy_r2_trwn.py').replace(chr(92), '/')})",
        f"Datos crudos JSON: [RESULTADO.json](file:///{str(OUT_DIR / 'RESULTADO.json').replace(chr(92), '/')}) | [DAILY_R.json](file:///{str(daily_path).replace(chr(92), '/')}) (`{daily_mb:.2f} MB`)",
        "",
        "## 1. Gobernanza, ventanas y costos canónicos",
        f"- **Partición estricta `DESC` (< `2026-10-01`):** jamás se leyeron `REP`, `HOLDOUT`, `EMBARGO`, `TERMINAL` ni `HOLDOUT_VENTANAS.jsonl`.",
        f"- **Ventana primaria (`46m DESC`):** `{WIN_46[0]}..{WIN_46[1]}` (`{len(ds46)}` sesiones, `{len(ms46)}` meses — exacta a Ronda 1 Grupo A).",
        f"- **Ventana extendida (`60m DESC`):** `{WIN_60[0]}..{WIN_60[1]}` (`{len(ds60)}` sesiones, `{len(ms60)}` meses — alineada 1:1 con Grupo B).",
        f"- **Sanity check largo (`116m DESC`):** `{WIN_116[0]}..{WIN_116[1]}` (`{len(ds116)}` sesiones, `{len(ms116)}` meses).",
        "- **Reloj (`RELOJ_M1_NT8_INICIO_2026-12-25.md`):** etiqueta = apertura del minuto; cierre conocido en `t + 60s` (`_assert_et_ns_exact()` verificado contra `ZoneInfo`).",
        "- **Regla de huecos (`RANGO_MEDIO_CRUZA_HUECOS_DESC_2026-12-25.md`):** `sesion20`, `atr20`, retornos rezagados y Donchian `3d/7d/10d` se calculan estrictamente sobre tramos contiguos `DESC` (`M.contigua`), reiniciando ante cualquier hueco > 5 días. Excluida sesión de empalme (`M.empalme`) y la siguiente (`K68`) + calendarios `FTM_ROLL`/`DEGRADED`.",
        "- **Contexto canónico (`CONTEXTO_RUPTURA`):** ventana **RTH `slice(62, 88)` (`09:30–16:00 NY`)** de ayer para toques EMA20 (nunca overnight), `VIX` víspera (`cboe_volatility_daily.parquet < 2026-10-01`), y retorno overnight `18:00->09:30 ET` / `sesion20`.",
        "- **Costos canónicos (`edgelab.costos`, puntos ida y vuelta base / adverso):** `NQ` `1.5455 / 2.0455`, `MNQ` `1.9775 / 2.4775`, `ES` `0.8877 / 1.3877`, `MES` `1.1550 / 1.6550`.",
        "",
        "## 2. Resumen Ejecutivo — Original vs Mejor Pick Ronda 2 (`46m` y `60m DESC`)",
        "",
        "Objetivos Ronda 2: `Ret >= 100%`, `e±60s < 10%`, `x±60s < 10%`, `exactPx < 2%`, `|Corr| < 0.60`, `DayJaccard < 0.65`, robusto bajo `MNQ 1x`, `MNQ adv`, `NQ 1x` y `+1m` latencia.",
        "",
        "### Ventana primaria `46m DESC` (`2020-01-02..2026-07-31`)",
        hdr, sep,
    ]
    for mod in ("T", "R", "W", "N"):
        mw = multi_win[mod]
        md.append(_fmt_row(mw["orig_46m"]))
        md.append(_fmt_row(mw["v2_46m"]))
        md.append(_fmt_row(mw["v2_46m_lat1m"]))

    md += [
        "",
        "### Ventana extendida `60m DESC` (`2018-01-02..2026-07-31`)",
        hdr, sep,
    ]
    for mod in ("T", "R", "W", "N"):
        mw = multi_win[mod]
        md.append(_fmt_row(mw["orig_60m"]))
        md.append(_fmt_row(mw["v2_60m"]))

    md += [
        "",
        "### Sanity check largo `116m DESC` (`2010-01-04..2026-07-31`)",
        hdr, sep,
    ]
    for mod in ("T", "R", "W", "N"):
        mw = multi_win[mod]
        md.append(_fmt_row(mw["orig_116m"]))
        md.append(_fmt_row(mw["v2_116m"]))

    md += [
        "",
        "### Evaluación de cumplimiento de metas (`46m DESC`)",
        "| Módulo | Pick R2 | Criterio | Ret≥100% | e<10% | x<10% | px<2% | Corr<0.60 | DayJac<0.65 | `MNQ adv > 0` | `+1m lat` R/m |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for mod in ("T", "R", "W", "N"):
        mw = multi_win[mod]
        v = mw["v2_46m"]
        l1 = mw["v2_46m_lat1m"]
        yn = lambda b: "SI" if b else "NO"
        md.append(
            f"| `{mod}` | `{v['name']}` | `{mw['pick_reason']}` | "
            f"{yn(v['retencion_pct']>=100)} ({v['retencion_pct']:.1f}%) | "
            f"{yn(v['pct_entry_pm60s']<10)} ({v['pct_entry_pm60s']:.1f}%) | "
            f"{yn(v['pct_exit_pm60s']<10)} ({v['pct_exit_pm60s']:.1f}%) | "
            f"{yn(v['pct_exact_entry_px']<2)} ({v['pct_exact_entry_px']:.1f}%) | "
            f"{yn(abs(v['corr_daily_pnl'])<0.60)} ({v['corr_daily_pnl']:+.3f}) | "
            f"{yn(v['day_jaccard']<0.65)} ({v['day_jaccard']:.3f}) | "
            f"{yn(v['sum_r_micro_adv']>0)} ({v['sum_r_micro_adv']:+.2f}) | "
            f"{l1['r_mes_1x']:+.3f} |"
        )

    # Full tables per module (sorted by Sum R desc for readability)
    for title, rows_m in [
        ("3.1 Módulo `T_V2` (`FtmOrb` rediseñado — `46m DESC`)", t_rows46),
        ("3.2 Módulo `R_V2` (`AtrPhase` rediseñado — `46m DESC`)", r_rows46),
        ("3.3 Módulo `W_V2` (reconstruido sobre `W_eod_maeATR25` — `46m DESC`)", w_rows46 + w_es_rows46),
        ("3.4 Módulo `N_V2` (`NDayLong` rediseñado — `46m DESC`)", n_rows46),
    ]:
        md += ["", f"## {title}", hdr, sep]
        orig_r = rows_m[0]
        md.append(_fmt_row(orig_r))
        for rr in sorted(rows_m[1:], key=lambda x: x["sum_r_1x"], reverse=True)[:18]:
            md.append(_fmt_row(rr))

    # Mandatory K55/K56 & v7 governance lines
    md += ["", "## 4. Líneas obligatorias de gobernanza (K55 / K56 / v7)"]
    for mod in ("T", "R", "W", "N"):
        d = diag[mod]
        md += [
            f"- **Módulo `{mod}` (`{multi_win[mod]['pick_name']}`):**",
            f"  - {d['grilla']['linea']}",
            f"  - {d['episodios']['linea']}",
            f"  - {d['frecuencia']['linea']}",
        ]

    # Clean NT8 C# architectural blueprint (zero vendor code)
    md += [
        "",
        "## 5. Especificación técnica C# para NinjaTrader 8 (blueprint — sin código del proveedor)",
        "",
        "Arquitectura propia para implementar los picks Ronda 2 en una estrategia NT8 separada (sin editar `EdgeLabTRZ.cs` ni copiar código del vendedor):",
        "",
        "1. **Servicio causal de contexto diario (`ContextoRupturaService`)**:",
        "   - Al cierre de cada sesión `RTH` (`16:00 ET`), contar cuántos cierres de velas `15m` en `09:30–16:00 ET` (`26` barras) cruzan la `EMA(20)` de cierres `15m`; mantener cola de `250` sesiones para percentil causal (`ayer_ok = pct > 0.50`).",
        "   - Leer `VIX` cierre víspera desde feed externo/archivo local y calcular percentil causal `250d` del cambio diario (`vix_ok = pct < 0.60`).",
        "   - A las `09:30 ET`, calcular `r_noche = (open_0930 - open_1800_prev) / sesion20` (`noche_L > 0.10`, `noche_S < -0.10`).",
        "   - Exponer `int ContextScore(int side)` (`0..3`) para filtrado `k >= 2` y dimensionamiento `3/3` (`1.5x–2.0x` configurable).",
        "2. **Módulo `T_V2` (`PreOpenRangeBreakout` / `DecoupledOrb` / `DuoEngine`)**:",
        "   - Dos sub-motores desacoplados con `BarsInProgress = 1` (`1m`):",
        "     - Sub-motor A: rango pre-apertura (`09:00–09:15` o `08:30–09:15 ET`), ruptura evaluada en cierres `5m` desde `09:35 ET`, salida por `2` cierres `5m` consecutivos bajo/sobre `VWAP_RTH` o reloj `15:43/15:47 ET`.",
        "     - Sub-motor B: rango `ORB20/30` (`09:30–09:50` / `09:35–09:55` / `09:30–10:00 ET`), stop `max(stop_mult * sesion20, cost_rt / 0.06)` (piso de costo explícito), sin KNN, sin salida `15:30` condicional, sin step-lock.",
        "   - Tag de órdenes independiente (`T2_A`, `T2_B`) y registro separado del `initialRiskPts` al fill real.",
        "3. **Módulo `R_V2` (agregador coprimo + oscilador alternativo + ensamble 2 relojes)**:",
        "   - Agregar barras `7m`/`11m`/`13m` en línea desde `1m` (`bucket = floor((sessionMin - phaseMin) / barMin)`). Reiniciar buffers ante gap de sesión o empalme de contrato (`empalme`).",
        "   - Calcular oscilador `Z-score` (`(C - SMA20) / StdDev20`) o `Keltner` (`(C - EMA21) / SMA_TR14`) suavizado `EMA(3)`. Exigir proximidad `|C - VWAP_RTH| < 2.5 * SMA_TR`.",
        "   - Ventana de entrada matinal desplazada (`09:35–11:30/12:00 ET`), salida fija `15:43/15:47 ET`, tamaño escalado causalmente (`1.35x–1.50x` si `ContextScore >= 2`, `0.75x` en caso contrario).",
        "4. **Módulo `W_V2` (entrada única VWAP-acceptance + EOD)**:",
        "   - Una sola entrada larga por sesión (sin reentradas, sin salida por cruce de VWAP), en cierres `7m`/`11m` (`09:37–11:30/12:00 ET`) por encima de `VWAP_RTH`.",
        "   - Stop catástrofe `0.25–0.30 * ATR20_daily` (sin cruzar huecos) y salida `15:43/15:47 ET`.",
        "5. **Módulo `N_V2` (Donchian `3d/7d/10d` + salida desacoplada)**:",
        "   - Reemplazar máximo `5d` por máximo contiguo `3d/7d/10d`, confirmación en cierre `7m`/`11m` con pendiente positiva de `VWAP_RTH`.",
        "   - Reemplazar salidas `1m FAILED/VOLLOSS` por `Chandelier ATR` / `2 cierres VWAP` / reloj `15:43/15:47 ET`.",
        "6. **Auditoría anti-copy en vivo**: loguear `signal_close_utc`, `fill_utc`, `fill_px`, `exit_utc`, `exit_px`, `weight`, `initial_risk_pts`, `context_score` y monitorear rolling `e±60s`, `x±60s`, `exactPx` y correlación diaria.",
        "",
        "## 6. Advertencias honestas y límites",
        "- **No sobreajustar:** los picks `R2` se eligieron sobre `DESC` (`46m`) con múltiples pruebas por familia (`N` efectiva reportada en `Diagnóstico de grilla`). **Todo resultado aquí es exploratorio en `DESC`**; requiere congelamiento y prueba `PAPER`/forward (o apertura formal de `REP` según protocolo) antes de desplegar capital real.",
        "- **Sizing por convicción (`1.5x–2.0x`):** cuando un pick usa `Avg Wt > 1.0`, la retención `Sum R` refleja tanto mejora de señal como mayor exposición en días `3/3`. Revisar `t_mensual`, `Sharpe`, `MaxDD` y la variante `1.0x` plana en las tablas §3.",
        "- **Régimen largo `2010–2026`:** `NQ` pre-2020 tenía ATR bajo y fricción relativa mucho mayor; el piso de costo `0.06 R` y stops proporcionales a `sesion20`/`ATR20` protegen el largo plazo, pero módulos como `W_V2` son primariamente de régimen moderno (`2020+`).",
        "- **Hermana `ES` de `W_V2`:** reportada en §3.3 por separado con costos canónicos `ES`/`MES`.",
        "- **Sin cambio de código del repo existente:** este estudio no tocó `EdgeLabTRZ.cs`, `edgelab/research/fundedsyncstack/*.py` ni ningún archivo previo.",
    ]

    (OUT_DIR / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"DONE in {time.perf_counter()-t0:.1f}s -> {OUT_DIR / 'RESULTADO.md'}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
