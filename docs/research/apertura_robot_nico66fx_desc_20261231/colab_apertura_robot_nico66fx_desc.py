#!/usr/bin/env python3
"""Colab DESC Study: Réplica exacta y variantes de APERTURA_ROBOT_nico66fx.ex5.

Parámetros exactos leídos de la captura MT5 de Nico (2026-12-31):
  - Rango NY: 09:00 -> 09:30 (30 min pre-apertura)
  - Última hora para entrar: 12:00 NY
  - Cierra lo que siga abierto: 16:00 NY
  - Permitir compras / ventas: true / true
  - Operar en festivos y medias sesiones de EE. UU.: false
  - Stop fijo: 90.0 pts Nasdaq  |  Stop %: 0.33 %
  - Objetivo: 3.0 * Stop (RR = 3.0)

STRICTLY A5 DESC ONLY (< 2026-09-30T22:00:00Z).
ZERO REP, ZERO HOLDOUT, ZERO EMBARGO, ZERO HOLDOUT_SELLADO (>= 2026-10-01).
"""
from __future__ import annotations

import datetime as dt
import gc
import hashlib
import json
import math
import subprocess
import time
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

OUT_JSON = Path("/content/apertura_robot_nico66fx_desc.json")
DATA_DIR = Path("/content/aprob_data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# 1. EdgeLab HOLDOUT-A5 guards (exact copy)
# ---------------------------------------------------------------------------
HOLDOUT_PRIMERA_SESION_INT = 20261001
HOLDOUT_APERTURA_UTC_NS = 1_790_805_600_000_000_000
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

NY_TZ = ZoneInfo("America/New_York")
BERLIN_TZ = ZoneInfo("Europe/Berlin")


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
    d = dt.date(td // 10000, (td // 100) % 100, td % 100) + dt.timedelta(days=paso)
    while d.weekday() >= 5:
        d += dt.timedelta(days=paso)
    return int(d.strftime("%Y%m%d"))


def a5_bloque(td: int) -> str:
    td = int(td)
    if td >= HOLDOUT_PRIMERA_SESION_INT:
        return "TERMINAL"
    b = a5_meses(td // 10000)[(td // 100) % 100]
    if b != "HOLDOUT":
        prev_d = _dia_habil(td, -1)
        next_d = _dia_habil(td, 1)
        if prev_d < HOLDOUT_PRIMERA_SESION_INT and a5_meses(prev_d // 10000)[(prev_d // 100) % 100] == "HOLDOUT":
            return "EMBARGO"
        if next_d < HOLDOUT_PRIMERA_SESION_INT and a5_meses(next_d // 10000)[(next_d // 100) % 100] == "HOLDOUT":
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


# ---------------------------------------------------------------------------
# 2. NYSE Holidays & Half-days (2006..2026)
# ---------------------------------------------------------------------------
def _easter(year: int) -> dt.date:
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return dt.date(year, month, day)


def _observed(d: dt.date) -> dt.date:
    if d.weekday() == 5:
        return d - dt.timedelta(days=1)
    if d.weekday() == 6:
        return d + dt.timedelta(days=1)
    return d


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> dt.date:
    if n > 0:
        d = dt.date(year, month, 1)
        diff = (weekday - d.weekday()) % 7
        return d + dt.timedelta(days=diff + 7 * (n - 1))
    # last weekday of month
    if month == 12:
        d = dt.date(year, 12, 31)
    else:
        d = dt.date(year, month + 1, 1) - dt.timedelta(days=1)
    diff = (d.weekday() - weekday) % 7
    return d - dt.timedelta(days=diff)


def build_nyse_excl_dates(y0: int = 2005, y1: int = 2027) -> set[int]:
    excl: set[int] = set()
    # Special closures
    for s in ("2007-01-02", "2012-10-29", "2012-10-30", "2018-12-05", "2025-01-09"):
        d = dt.date.fromisoformat(s)
        excl.add(int(d.strftime("%Y%m%d")))
    for y in range(y0, y1 + 1):
        hols = [
            _observed(dt.date(y, 1, 1)),
            _nth_weekday(y, 1, 0, 3),        # MLK
            _nth_weekday(y, 2, 0, 3),        # Presidents
            _easter(y) - dt.timedelta(days=2),  # Good Friday
            _nth_weekday(y, 5, 0, -1),       # Memorial
            _observed(dt.date(y, 7, 4)),     # Independence
            _nth_weekday(y, 9, 0, 1),        # Labor
            _nth_weekday(y, 11, 3, 4),       # Thanksgiving
            _observed(dt.date(y, 12, 25)),   # Christmas
        ]
        if y >= 2022:
            hols.append(_observed(dt.date(y, 6, 19)))  # Juneteenth
        for d in hols:
            excl.add(int(d.strftime("%Y%m%d")))
        # Half-days (early close 13:00 ET)
        thx = _nth_weekday(y, 11, 3, 4)
        excl.add(int((thx + dt.timedelta(days=1)).strftime("%Y%m%d")))  # Black Friday
        j3 = dt.date(y, 7, 3)
        if j3.weekday() < 5 and dt.date(y, 7, 4).weekday() in (1, 2, 3, 4):
            excl.add(int(j3.strftime("%Y%m%d")))
        x24 = dt.date(y, 12, 24)
        if x24.weekday() in (0, 1, 2, 3):
            excl.add(int(x24.strftime("%Y%m%d")))
    return excl


NYSE_EXCL = build_nyse_excl_dates()


# ---------------------------------------------------------------------------
# 3. Canonical costs (config/costos/costos_canonicos.json)
# ---------------------------------------------------------------------------
FUT_COSTS = {
    "NQ":  {"tick": 0.25, "tv": 5.0,  "spr_t": 3.03,  "comm": 5.76, "micro": "MNQ"},
    "MNQ": {"tick": 0.25, "tv": 0.5,  "spr_t": 2.11,  "comm": 1.90},
    "ES":  {"tick": 0.25, "tv": 12.5, "spr_t": 1.09,  "comm": 5.76, "micro": "MES"},
    "MES": {"tick": 0.25, "tv": 1.25, "spr_t": 1.10,  "comm": 1.90},
    "YM":  {"tick": 1.0,  "tv": 5.0,  "spr_t": 1.90,  "comm": 5.76, "micro": "MYM"},
    "MYM": {"tick": 1.0,  "tv": 0.5,  "spr_t": 1.69,  "comm": 1.90},
    "RTY": {"tick": 0.1,  "tv": 5.0,  "spr_t": 1.50,  "comm": 4.68, "micro": "M2K"},
    "M2K": {"tick": 0.1,  "tv": 0.5,  "spr_t": 1.761, "comm": 1.00},
    "GC":  {"tick": 0.1,  "tv": 10.0, "spr_t": 3.43,  "comm": 6.20, "micro": "MGC"},
    "MGC": {"tick": 0.1,  "tv": 1.0,  "spr_t": 2.72,  "comm": 2.20},
}


def rt_cost_pts(sym: str, slip_ticks_per_leg: float = 1.0) -> float:
    c = FUT_COSTS[sym]
    pv = c["tv"] / c["tick"]
    return c["spr_t"] * c["tick"] + 2.0 * slip_ticks_per_leg * c["tick"] + c["comm"] / pv


# ---------------------------------------------------------------------------
# 4. Kaggle downloads & loaders
# ---------------------------------------------------------------------------
def dl_file(slug: str, fname: str, dest: Path = DATA_DIR) -> Path:
    dest.mkdir(parents=True, exist_ok=True)
    matches = list(dest.rglob(fname))
    if matches:
        return matches[0]
    print(f"  DL {slug} :: {fname}", flush=True)
    for attempt in range(3):
        r = subprocess.run(
            ["kaggle", "datasets", "download", "-d", slug, "-f", fname, "-p", str(dest), "--force"],
            capture_output=True, text=True,
        )
        if r.returncode == 0:
            break
        time.sleep(4 * (attempt + 1))
    else:
        raise RuntimeError(f"Download failed {slug}/{fname}: {r.stdout[-300:]} {r.stderr[-300:]}")
    zf = dest / f"{fname}.zip"
    if zf.exists():
        with zipfile.ZipFile(zf, "r") as z:
            z.extractall(dest)
        zf.unlink()
    matches = list(dest.rglob(fname))
    if not matches:
        raise FileNotFoundError(f"Missing {fname} under {dest}")
    return matches[0]


def prepare_futures_days(fp: Path, sym: str) -> tuple[dict[int, dict[str, Any]], dict[str, Any]]:
    """Loads NT8 nonadj M1 parquet, computes causal ATR20 on full pre-holdout (<2026-09-30T22Z),
    marks roll-jump days cleanly, and returns ONLY A5 DESC non-holiday/non-halfday sessions."""
    df = pd.read_parquet(fp)
    t_raw = pd.DatetimeIndex(df.index if "datetime" not in df.columns else df["datetime"]).as_unit("ns")
    ok = t_raw.asi8 < HOLDOUT_APERTURA_UTC_NS
    df, t_raw = df.loc[ok], t_raw[ok]
    t_raw = enderezar_reloj(t_raw)
    cols = {c.lower(): c for c in df.columns}
    o = df[cols["open"]].to_numpy(np.float64)
    h = df[cols["high"]].to_numpy(np.float64)
    l = df[cols["low"]].to_numpy(np.float64)
    c = df[cols["close"]].to_numpy(np.float64)
    uno = (~t_raw.duplicated()) & (o > 0) & (h > 0) & (l > 0) & (c > 0)
    t_raw, o, h, l, c = t_raw[uno], o[uno], h[uno], l[uno], c[uno]
    ny = t_raw.tz_localize("UTC").tz_convert(NY_TZ).tz_localize(None).as_unit("ns")
    order = np.argsort(ny.asi8, kind="mergesort")
    ny, o, h, l, c = ny[order], o[order], h[order], l[order], c[order]

    # Calendar day & minute of day in NY
    ymd = (ny.year * 10000 + ny.month * 100 + ny.day).to_numpy(np.int64)
    mins = (ny.hour * 60 + ny.minute).to_numpy(np.int32)
    dow = ny.dayofweek.to_numpy(np.int32)

    # Keep weekdays 06:00..16:59 NY for intraday + daily RTH stats
    keep = (dow < 5) & (mins >= 360) & (mins <= 1020)
    ymd, mins, o, h, l, c = ymd[keep], mins[keep], o[keep], h[keep], l[keep], c[keep]

    # Group boundaries by ymd
    cuts = np.flatnonzero(np.diff(ymd)) + 1
    starts = np.r_[0, cuts]
    ends = np.r_[cuts, len(ymd)]

    # First pass: daily RTH range (intraday 09:30..16:00) for causal ATR20 (roll-immune!)
    # Plus detect roll jump days via largest overnight open/prev_close jump inside roll months
    daily_ymd: list[int] = []
    daily_rng: list[float] = []
    daily_close: list[float] = []
    daily_open_rth: list[float] = []
    daily_last_min: list[int] = []
    bounds: dict[int, tuple[int, int]] = {}

    for s, e in zip(starts, ends):
        d = int(ymd[s])
        ms = mins[s:e]
        rth_m = (ms >= 570) & (ms <= 960)
        if rth_m.sum() >= 60:
            hs = h[s:e][rth_m]
            ls = l[s:e][rth_m]
            os_ = o[s:e][rth_m]
            cs = c[s:e][rth_m]
            daily_ymd.append(d)
            daily_rng.append(float(hs.max() - ls.min()))
            daily_open_rth.append(float(os_[0]))
            daily_close.append(float(cs[-1]))
            daily_last_min.append(int(ms[-1]))
        bounds[d] = (int(s), int(e))

    # Compute causal ATR20 (intraday RTH range mean, strictly prior 20 days, shift(1))
    atr20_map: dict[int, float] = {}
    roll_excl: set[int] = set()
    # Roll months: Mar/Jun/Sep/Dec for index futures; Feb/Apr/Jun/Aug/Dec for GC (actually detect jump > 3x median gap or top jump in roll month)
    if len(daily_ymd) > 25:
        rng_s = pd.Series(daily_rng)
        atr_s = rng_s.shift(1).rolling(20, min_periods=15).mean()
        for d, av in zip(daily_ymd, atr_s.to_numpy()):
            if np.isfinite(av) and av > 0:
                atr20_map[d] = float(av)
        # Flag contract roll days for equity indices (2nd week mar/jun/sep/dec) using jump vs rolling median |gap|
        if sym in ("NQ", "ES", "YM", "RTY"):
            by_qm: dict[tuple[int, int], list[tuple[float, int]]] = defaultdict(list)
            for i in range(1, len(daily_ymd)):
                d = daily_ymd[i]
                mo = (d // 100) % 100
                dy = d % 100
                if mo in (3, 6, 9, 12) and 8 <= dy <= 21:
                    gap = abs(daily_open_rth[i] / daily_close[i - 1] - 1.0)
                    by_qm[(d // 10000, mo)].append((gap, d))
            for qk, lst in by_qm.items():
                lst.sort(reverse=True)
                # Exclude top jump day only if > 0.25% (typical nonadj roll)
                if lst and lst[0][0] > 0.0025:
                    roll_excl.add(lst[0][1])

    # Build DESC-only day dictionary (strictly no REP, HOLDOUT, EMBARGO, TERMINAL, holidays, half-days)
    days: dict[int, dict[str, Any]] = {}
    skipped_hol = 0
    skipped_roll = 0
    for d in daily_ymd:
        if d >= HOLDOUT_PRIMERA_SESION_INT:
            continue
        if a5_bloque(d) != "DESC":
            continue
        if d in NYSE_EXCL:
            skipped_hol += 1
            continue
        if d in roll_excl:
            skipped_roll += 1
            continue
        s, e = bounds[d]
        ms = mins[s:e]
        if int(ms[-1]) < 945:  # last bar must reach at least 15:45 NY
            skipped_hol += 1
            continue
        days[d] = {
            "ymd": d,
            "m": ms,
            "bo": o[s:e], "bh": h[s:e], "bl": l[s:e], "bc": c[s:e],
            "ao": o[s:e], "ah": h[s:e], "al": l[s:e], "ac": c[s:e],
            "atr20": atr20_map.get(d, np.nan),
        }

    meta = {
        "sym": sym,
        "total_desc_days": len(days),
        "first_day": min(days) if days else None,
        "last_day": max(days) if days else None,
        "skipped_hol_or_short": skipped_hol,
        "skipped_roll_est": skipped_roll,
    }
    print(f"  [{sym}] DESC days={meta['total_desc_days']} ({meta['first_day']}..{meta['last_day']}), skip_hol={skipped_hol}, skip_roll={skipped_roll}", flush=True)
    return days, meta


def prepare_dukascopy_days(fp: Path, sym: str, tz_obj: ZoneInfo, min_last_min: int, apply_nyse_hol: bool = True) -> tuple[dict[int, dict[str, Any]], dict[str, Any]]:
    """Loads Dukascopy M1 bid/ask parquet (UTC timestamps) strictly < HOLDOUT_APERTURA_UTC_NS."""
    df = pd.read_parquet(fp)
    cols = {c.lower(): c for c in df.columns}
    tcol = cols.get("time_utc_ns") or cols.get("ts_utc_ns") or cols.get("time") or cols.get("timestamp")
    ts_raw = df[tcol]
    if pd.api.types.is_datetime64_any_dtype(ts_raw):
        dt_utc = pd.to_datetime(ts_raw, utc=True)
    else:
        arr = ts_raw.to_numpy(np.int64)
        unit = "ns" if arr[0] > 10**15 else ("ms" if arr[0] > 10**11 else "s")
        dt_utc = pd.to_datetime(arr, unit=unit, utc=True)
    dt_ns = dt_utc.as_unit("ns").asi8
    ok = dt_ns < HOLDOUT_APERTURA_UTC_NS
    dt_utc = dt_utc[ok]

    bo = df[cols["bid_open"]].to_numpy(np.float64)[ok]
    bh = df[cols["bid_high"]].to_numpy(np.float64)[ok]
    bl = df[cols["bid_low"]].to_numpy(np.float64)[ok]
    bc = df[cols["bid_close"]].to_numpy(np.float64)[ok]
    ao = df[cols["ask_open"]].to_numpy(np.float64)[ok]
    ah = df[cols["ask_high"]].to_numpy(np.float64)[ok]
    al = df[cols["ask_low"]].to_numpy(np.float64)[ok]
    ac = df[cols["ask_close"]].to_numpy(np.float64)[ok]

    valid = (bo > 0) & (bh > 0) & (bl > 0) & (bc > 0) & (ao >= bo) & (~dt_utc.duplicated())
    dt_utc = dt_utc[valid]
    bo, bh, bl, bc = bo[valid], bh[valid], bl[valid], bc[valid]
    ao, ah, al, ac = ao[valid], ah[valid], al[valid], ac[valid]

    loc = dt_utc.tz_convert(tz_obj)
    loc_ns = loc.tz_localize(None).as_unit("ns").asi8
    order = np.argsort(loc_ns, kind="mergesort")
    loc = loc[order]
    bo, bh, bl, bc = bo[order], bh[order], bl[order], bc[order]
    ao, ah, al, ac = ao[order], ah[order], al[order], ac[order]

    ymd = (loc.year * 10000 + loc.month * 100 + loc.day).to_numpy(np.int64)
    mins = (loc.hour * 60 + loc.minute).to_numpy(np.int32)
    dow = loc.dayofweek.to_numpy(np.int32)
    keep = (dow < 5) & (mins >= 360) & (mins <= 1140)
    ymd, mins = ymd[keep], mins[keep]
    bo, bh, bl, bc = bo[keep], bh[keep], bl[keep], bc[keep]
    ao, ah, al, ac = ao[keep], ah[keep], al[keep], ac[keep]

    cuts = np.flatnonzero(np.diff(ymd)) + 1
    starts = np.r_[0, cuts]
    ends = np.r_[cuts, len(ymd)]

    days: dict[int, dict[str, Any]] = {}
    skipped_hol = 0
    for s, e in zip(starts, ends):
        d = int(ymd[s])
        if d >= HOLDOUT_PRIMERA_SESION_INT:
            continue
        if a5_bloque(d) != "DESC":
            continue
        if apply_nyse_hol and d in NYSE_EXCL:
            skipped_hol += 1
            continue
        ms = mins[s:e]
        if len(ms) < 120 or int(ms[-1]) < min_last_min:
            skipped_hol += 1
            continue
        days[d] = {
            "ymd": d,
            "m": ms,
            "bo": bo[s:e], "bh": bh[s:e], "bl": bl[s:e], "bc": bc[s:e],
            "ao": ao[s:e], "ah": ah[s:e], "al": al[s:e], "ac": ac[s:e],
            "atr20": np.nan,
        }

    meta = {
        "sym": sym,
        "tz": str(tz_obj),
        "total_desc_days": len(days),
        "first_day": min(days) if days else None,
        "last_day": max(days) if days else None,
        "skipped_hol_or_short": skipped_hol,
    }
    print(f"  [{sym} @ {tz_obj}] DESC days={meta['total_desc_days']} ({meta['first_day']}..{meta['last_day']}), skip_hol={skipped_hol}", flush=True)
    return days, meta


# ---------------------------------------------------------------------------
# 5. Intraday breakout simulator (exact conservative M1 resolution)
# ---------------------------------------------------------------------------
def _compute_sl_dist(
    sl_mode: str,
    sl_val: float,
    entry_px: float,
    side: int,
    rng_hi: float,
    rng_lo: float,
    atr20: float,
) -> float:
    if sl_mode == "FIX":
        return float(sl_val)
    if sl_mode == "PCT":
        return float(entry_px * sl_val / 100.0)
    if sl_mode == "ATR20":
        if not np.isfinite(atr20) or atr20 <= 0:
            return float("nan")
        return float(atr20 * sl_val)
    if sl_mode == "RANGE_MID":
        mid = 0.5 * (rng_hi + rng_lo)
        return float((entry_px - mid) * side)
    if sl_mode == "RANGE_OPP":
        opp = rng_lo if side == 1 else rng_hi
        return float((entry_px - opp) * side)
    raise ValueError(f"Unknown sl_mode: {sl_mode}")


def _simulate_position(
    m: np.ndarray,
    bo: np.ndarray, bh: np.ndarray, bl: np.ndarray, bc: np.ndarray,
    ao: np.ndarray, ah: np.ndarray, al: np.ndarray, ac: np.ndarray,
    start_idx: int,
    side: int,
    entry_px: float,
    sl_px: float,
    tp_px: float | None,
    exit_min: int,
    is_stop_entry_bar: bool,
    allow_entry_tp: bool = False,
) -> tuple[float, int, str]:
    """Returns (gross_pts, exit_idx, reason).
    For futures bo==ao etc. For Dukascopy, LONG enters at ask, exits at bid; SHORT enters at bid, exits at ask."""
    n = len(m)
    last_valid_idx = start_idx
    for j in range(start_idx, n):
        mj = int(m[j])
        if mj >= exit_min:
            ex_px = float(bo[j]) if side == 1 else float(ao[j])
            return (ex_px - entry_px) * side, j, "EOD"
        last_valid_idx = j

        # On stop entry bar, gap already handled by caller; check SL strictly first
        if side == 1:
            if j > start_idx and bo[j] <= sl_px:
                return float(bo[j] - entry_px), j, "SL_GAP"
            hit_sl = bl[j] <= sl_px
            hit_tp = (tp_px is not None) and (bh[j] >= tp_px) and (j > start_idx or (not is_stop_entry_bar) or allow_entry_tp)
            if hit_sl:
                return float(sl_px - entry_px), j, "SL"
            if hit_tp:
                return float(tp_px - entry_px), j, "TP"
        else:
            if j > start_idx and ao[j] >= sl_px:
                return float(entry_px - ao[j]), j, "SL_GAP"
            hit_sl = ah[j] >= sl_px
            hit_tp = (tp_px is not None) and (al[j] <= tp_px) and (j > start_idx or (not is_stop_entry_bar) or allow_entry_tp)
            if hit_sl:
                return float(entry_px - sl_px), j, "SL"
            if hit_tp:
                return float(entry_px - tp_px), j, "TP"

    # Fallback: close at last bar before exit_min
    ex_px = float(bc[last_valid_idx]) if side == 1 else float(ac[last_valid_idx])
    return (ex_px - entry_px) * side, last_valid_idx, "EOD_LAST"


def run_rule(
    days: dict[int, dict[str, Any]],
    mech: str,               # STOP_TOUCH_1, STOP_TOUCH_2, CLOSE_M1, CLOSE_M5, CLOSE_M15
    sl_mode: str,            # FIX, PCT, ATR20, RANGE_MID, RANGE_OPP
    sl_val: float,
    rr: float | None,        # None = EOD exit only
    rng_start: int = 540,    # 09:00
    rng_end: int = 570,      # 09:30
    ent_end: int = 720,      # 12:00
    exit_min: int = 960,     # 16:00
    allow_long: bool = True,
    allow_short: bool = True,
    cost_pts_base: float = 0.0,
    cost_pts_ideal: float = 0.0,
    cost_pts_adv: float = 0.0,
    cost_pts_sev: float = 0.0,
    cost_pts_micro: float | None = None,
    year_min: int = 2006,
    year_max: int = 2026,
    is_bid_ask: bool = False,
    ba_tick: float = 0.25,
    allow_entry_tp: bool = False,
    min_sl_pts: float = 0.5,
) -> list[dict[str, Any]]:
    trades: list[dict[str, Any]] = []
    min_rng_bars = max(5, int(0.8 * (rng_end - rng_start)))
    tf = 1 if mech == "CLOSE_M1" else (5 if mech == "CLOSE_M5" else (15 if mech == "CLOSE_M15" else 0))

    for d in sorted(days):
        y = d // 10000
        if y < year_min or y > year_max:
            continue
        dd = days[d]
        m = dd["m"]
        bo, bh, bl, bc = dd["bo"], dd["bh"], dd["bl"], dd["bc"]
        ao, ah, al, ac = dd["ao"], dd["ah"], dd["al"], dd["ac"]
        atr20 = dd["atr20"]

        rm = (m >= rng_start) & (m < rng_end)
        if int(rm.sum()) < min_rng_bars:
            continue
        rng_hi = float(bh[rm].max())
        rng_lo = float(bl[rm].min())
        if not (rng_hi > rng_lo):
            continue

        # Entry indices strictly in [rng_end, ent_end)
        ent_idxs = np.flatnonzero((m >= rng_end) & (m < ent_end))
        if len(ent_idxs) < 2:
            continue

        if mech in ("STOP_TOUCH_1", "STOP_TOUCH_2"):
            max_trades = 1 if mech == "STOP_TOUCH_1" else 2
            taken = 0
            used_sides: set[int] = set()
            j = int(ent_idxs[0])
            end_j = int(ent_idxs[-1])
            while j <= end_j and taken < max_trades:
                # Check trigger on bar j
                trig_l = allow_long and (1 not in used_sides) and (ah[j] >= rng_hi)
                trig_s = allow_short and (-1 not in used_sides) and (bl[j] <= rng_lo)
                if not trig_l and not trig_s:
                    j += 1
                    continue
                if trig_l and trig_s:
                    # Conservative tie-break: take the side whose open is closer to level, else stop-out (-1 R) ambiguity?
                    # Take closer open to trigger; still conservative because SL is checked first on entry bar.
                    dl = abs(ao[j] - rng_hi)
                    ds = abs(bo[j] - rng_lo)
                    side = 1 if dl <= ds else -1
                else:
                    side = 1 if trig_l else -1

                entry_px = max(float(ao[j]), rng_hi) if side == 1 else min(float(bo[j]), rng_lo)
                sl_dist = _compute_sl_dist(sl_mode, sl_val, entry_px, side, rng_hi, rng_lo, atr20)
                if not np.isfinite(sl_dist) or sl_dist < min_sl_pts:
                    break
                sl_px = entry_px - side * sl_dist
                tp_px = (entry_px + side * rr * sl_dist) if rr is not None else None

                gross_pts, ex_idx, reason = _simulate_position(
                    m, bo, bh, bl, bc, ao, ah, al, ac,
                    j, side, entry_px, sl_px, tp_px, exit_min,
                    is_stop_entry_bar=True, allow_entry_tp=allow_entry_tp,
                )
                r_gross = gross_pts / sl_dist
                if is_bid_ask:
                    # Spread already baked into fill prices
                    r_base = r_gross
                    r_ideal = r_gross
                    r_adv = (gross_pts - 2.0 * ba_tick) / sl_dist   # +1 tick/leg
                    r_sev = (gross_pts - 4.0 * ba_tick) / sl_dist   # +2 ticks/leg
                    r_micro = None
                    fric_r = float((ao[j] - bo[j]) / sl_dist) if sl_dist > 0 else 0.0
                else:
                    r_base = (gross_pts - cost_pts_base) / sl_dist
                    r_ideal = (gross_pts - cost_pts_ideal) / sl_dist
                    r_adv = (gross_pts - cost_pts_adv) / sl_dist
                    r_sev = (gross_pts - cost_pts_sev) / sl_dist
                    r_micro = (gross_pts - cost_pts_micro) / sl_dist if cost_pts_micro is not None else None
                    fric_r = cost_pts_base / sl_dist

                trades.append({
                    "ymd": d, "y": y, "side": side, "reason": reason,
                    "entry_px": entry_px, "sl_dist": sl_dist,
                    "gross_pts": gross_pts, "r_gross": r_gross,
                    "r_net": r_base, "r_ideal": r_ideal, "r_adv": r_adv, "r_sev": r_sev,
                    "r_micro": r_micro, "fric_r": fric_r,
                    "bps_net": 10000.0 * (gross_pts - (0.0 if is_bid_ask else cost_pts_base)) / entry_px,
                })
                used_sides.add(side)
                taken += 1
                j = ex_idx + 1
        else:
            # CLOSE_M1, CLOSE_M5, CLOSE_M15
            # Check candle closing at minute m_sig where (m_sig - rng_end + 1) % tf == 0
            # Enter at open of next M1 bar strictly after signal bar
            for idx_pos in range(len(ent_idxs) - 1):
                j = int(ent_idxs[idx_pos])
                mj = int(m[j])
                if ((mj - rng_end + 1) % tf) != 0:
                    continue
                side = 0
                if allow_long and bc[j] > rng_hi:
                    side = 1
                elif allow_short and bc[j] < rng_lo:
                    side = -1
                if side == 0:
                    continue
                k_ent = int(ent_idxs[idx_pos + 1])
                entry_px = float(ao[k_ent]) if side == 1 else float(bo[k_ent])
                sl_dist = _compute_sl_dist(sl_mode, sl_val, entry_px, side, rng_hi, rng_lo, atr20)
                if not np.isfinite(sl_dist) or sl_dist < min_sl_pts:
                    break
                sl_px = entry_px - side * sl_dist
                tp_px = (entry_px + side * rr * sl_dist) if rr is not None else None

                gross_pts, ex_idx, reason = _simulate_position(
                    m, bo, bh, bl, bc, ao, ah, al, ac,
                    k_ent, side, entry_px, sl_px, tp_px, exit_min,
                    is_stop_entry_bar=False, allow_entry_tp=True,
                )
                r_gross = gross_pts / sl_dist
                if is_bid_ask:
                    r_base = r_gross
                    r_ideal = r_gross
                    r_adv = (gross_pts - 2.0 * ba_tick) / sl_dist
                    r_sev = (gross_pts - 4.0 * ba_tick) / sl_dist
                    r_micro = None
                    fric_r = float((ao[k_ent] - bo[k_ent]) / sl_dist) if sl_dist > 0 else 0.0
                else:
                    r_base = (gross_pts - cost_pts_base) / sl_dist
                    r_ideal = (gross_pts - cost_pts_ideal) / sl_dist
                    r_adv = (gross_pts - cost_pts_adv) / sl_dist
                    r_sev = (gross_pts - cost_pts_sev) / sl_dist
                    r_micro = (gross_pts - cost_pts_micro) / sl_dist if cost_pts_micro is not None else None
                    fric_r = cost_pts_base / sl_dist

                trades.append({
                    "ymd": d, "y": y, "side": side, "reason": reason,
                    "entry_px": entry_px, "sl_dist": sl_dist,
                    "gross_pts": gross_pts, "r_gross": r_gross,
                    "r_net": r_base, "r_ideal": r_ideal, "r_adv": r_adv, "r_sev": r_sev,
                    "r_micro": r_micro, "fric_r": fric_r,
                    "bps_net": 10000.0 * (gross_pts - (0.0 if is_bid_ask else cost_pts_base)) / entry_px,
                })
                break
    return trades


# ---------------------------------------------------------------------------
# 6. Stats & global max_null permutation test
# ---------------------------------------------------------------------------
def _tstat(x: np.ndarray) -> float:
    if len(x) < 5:
        return 0.0
    s = float(np.std(x, ddof=1))
    return float(np.mean(x) / (s / math.sqrt(len(x)))) if s > 0 else 0.0


def one_sided_p(t_val: float) -> float:
    return 0.5 * math.erfc(t_val / math.sqrt(2.0))


def summarize(trades: list[dict[str, Any]], year_span_label: str = "") -> tuple[dict[str, Any], dict[int, float]]:
    if not trades:
        return {"n": 0}, {}
    n = len(trades)
    r_gross = np.array([t["r_gross"] for t in trades], np.float64)
    r_net = np.array([t["r_net"] for t in trades], np.float64)
    r_ideal = np.array([t["r_ideal"] for t in trades], np.float64)
    r_adv = np.array([t["r_adv"] for t in trades], np.float64)
    r_sev = np.array([t["r_sev"] for t in trades], np.float64)
    fric_r = np.array([t["fric_r"] for t in trades], np.float64)
    bps_net = np.array([t["bps_net"] for t in trades], np.float64)
    sl_dists = np.array([t["sl_dist"] for t in trades], np.float64)

    by_day: dict[int, float] = defaultdict(float)
    by_day_gross: dict[int, float] = defaultdict(float)
    for t in trades:
        by_day[t["ymd"]] += t["r_net"]
        by_day_gross[t["ymd"]] += t["r_gross"]
    d_net = np.array(list(by_day.values()), np.float64)
    d_gr = np.array(list(by_day_gross.values()), np.float64)

    pos = r_net[r_net > 0].sum()
    neg = -r_net[r_net < 0].sum()
    pf = float(pos / neg) if neg > 0 else 0.0
    wins = int((r_net > 0).sum())

    # Sub-eras & year split
    yrs = np.array([t["y"] for t in trades])
    y_even = r_net[yrs % 2 == 0]
    y_odd = r_net[yrs % 2 == 1]
    y_2020 = r_net[yrs >= 2020]
    y_2023 = r_net[yrs >= 2023]
    y_pre20 = r_net[yrs < 2020]
    unique_yrs = sorted(set(int(y) for y in yrs))
    yr_pos = sum(1 for yy in unique_yrs if float(r_net[yrs == yy].mean()) > 0)

    # Without top 10 days
    d_sorted = np.sort(d_net)
    no_top10 = float(d_sorted[:-10].sum() / max(1, len(d_sorted) - 10)) if len(d_sorted) > 15 else 0.0

    # Reasons breakdown
    reasons: dict[str, int] = defaultdict(int)
    for t in trades:
        reasons[t["reason"]] += 1

    r_micro_mean = None
    if trades[0]["r_micro"] is not None:
        r_micro_mean = round(float(np.mean([t["r_micro"] for t in trades])), 4)

    # Ops/mes estimate (DESC has 7 months/yr except 2026 ~5)
    y0, y1 = min(unique_yrs), max(unique_yrs)
    est_m = max(1.0, sum(5.0 if yy == 2026 else 7.0 for yy in range(y0, y1 + 1)))

    t_cl = _tstat(d_net)
    t_cl_g = _tstat(d_gr)
    sd_op = float(np.std(r_net, ddof=1)) if n > 1 else 0.0
    # Annualized Sharpe on daily operados scaled by sqrt(252*7/12*avg_ops_per_day)? Use trades/yr:
    trades_per_yr = n / max(1.0, est_m / 12.0)
    sh_ann = float(np.mean(r_net) / sd_op * math.sqrt(trades_per_yr)) if sd_op > 0 else 0.0

    # Cumulative drawdown in R
    eq = np.cumsum(d_net)
    peak = np.maximum.accumulate(np.r_[0.0, eq])[1:]
    max_dd_r = float((eq - peak).min())

    out = {
        "n": n,
        "n_days": len(by_day),
        "ops_mes_est": round(n / est_m, 2),
        "wr_pct": round(100.0 * wins / n, 2),
        "sl_med_pts": round(float(np.median(sl_dists)), 2),
        "fric_r_med": round(float(np.median(fric_r)), 4),
        "r_gross": round(float(r_gross.mean()), 4),
        "r_net": round(float(r_net.mean()), 4),
        "r_ideal": round(float(r_ideal.mean()), 4),
        "r_adv": round(float(r_adv.mean()), 4),
        "r_sev": round(float(r_sev.mean()), 4),
        "r_micro": r_micro_mean,
        "bps_net": round(float(bps_net.mean()), 3),
        "sd_op": round(sd_op, 4),
        "pf": round(pf, 3),
        "sh_ann_est": round(sh_ann, 3),
        "max_dd_r": round(max_dd_r, 2),
        "t_cl_gross": round(t_cl_g, 3),
        "t_cl_net": round(t_cl, 3),
        "p_cl_net": round(one_sided_p(t_cl), 5),
        "r_even": round(float(y_even.mean()), 4) if len(y_even) else None,
        "r_odd": round(float(y_odd.mean()), 4) if len(y_odd) else None,
        "r_pre20": round(float(y_pre20.mean()), 4) if len(y_pre20) else None,
        "r_2020p": round(float(y_2020.mean()), 4) if len(y_2020) else None,
        "r_2023p": round(float(y_2023.mean()), 4) if len(y_2023) else None,
        "yr_pos": f"{yr_pos}/{len(unique_yrs)}",
        "no_top10_d_r": round(no_top10, 4),
        "reasons": dict(reasons),
    }
    return out, {int(k): round(float(v), 6) for k, v in sorted(by_day.items())}


def max_null_perm(day_maps: dict[str, dict[int, float]], n_perms: int = 10000, seed: int = 42) -> dict[str, Any]:
    keys = [k for k, v in day_maps.items() if len(v) >= 20]
    if not keys:
        return {"K": 0}
    all_days = sorted(set().union(*(day_maps[k].keys() for k in keys)))
    d_idx = {d: i for i, d in enumerate(all_days)}
    D = len(all_days)
    K = len(keys)
    M = np.zeros((D, K), dtype=np.float64)
    CNT = np.zeros((D, K), dtype=np.float64)
    for j, k in enumerate(keys):
        for d, v in day_maps[k].items():
            i = d_idx[d]
            M[i, j] = v
            CNT[i, j] = 1.0
    n_k = CNT.sum(axis=0)
    sum_sq = (M ** 2).sum(axis=0)
    # Vectorized sign-flip in batches
    rng = np.random.default_rng(seed)
    max_t = np.empty(n_perms, dtype=np.float64)
    batch = 500
    for b0 in range(0, n_perms, batch):
        bs = min(batch, n_perms - b0)
        S = rng.choice(np.array([-1.0, 1.0]), size=(bs, D))
        num = S @ M                                    # (bs, K)
        mean = num / n_k
        var = np.maximum((sum_sq - n_k * mean ** 2) / np.maximum(n_k - 1.0, 1.0), 1e-12)
        tvals = mean / np.sqrt(var / n_k)
        max_t[b0:b0 + bs] = tvals.max(axis=1)
    q95 = float(np.quantile(max_t, 0.95))
    q99 = float(np.quantile(max_t, 0.99))
    # Observed t_cl per key
    obs_t = {}
    for k in keys:
        arr = np.array(list(day_maps[k].values()), np.float64)
        obs_t[k] = _tstat(arr)
    surv_95 = sorted([k for k, tv in obs_t.items() if tv > q95], key=lambda k: -obs_t[k])
    surv_99 = sorted([k for k, tv in obs_t.items() if tv > q99], key=lambda k: -obs_t[k])
    return {
        "K": K,
        "D_union": D,
        "n_perms": n_perms,
        "q95": round(q95, 3),
        "q99": round(q99, 3),
        "n_surv_95": len(surv_95),
        "n_surv_99": len(surv_99),
        "surv_95": [{"cell": k, "t_cl": round(obs_t[k], 3), "p_max": round(float((max_t >= obs_t[k]).mean()), 5)} for k in surv_95],
    }


def main() -> None:
    t0 = time.time()
    print("=== APERTURA_ROBOT_nico66fx DESC A5 Study ===", flush=True)

    # Download datasets
    v2_slug = "nicolasbuttaro/edgelab-nt8-m1-v2-20261222"
    fut_slug = "nicolasbuttaro/edgelab-nt8-m1-futuros"
    nq_fp = dl_file(v2_slug, "NQ_M1_nonadj_utc.parquet")
    es_fp = dl_file(v2_slug, "ES_M1_nonadj_utc.parquet")
    ym_fp = dl_file(v2_slug, "YM_M1_nonadj_utc.parquet")
    rty_fp = dl_file(v2_slug, "RTY_M1_nonadj_utc.parquet")
    gc_fp = dl_file(fut_slug, "GC_M1_nonadj_utc.parquet")
    ust_fp = dl_file("nicolasbuttaro/edgelab-dukascopy-nq-usatech", "USATECHIDXUSD_m1.parquet")
    dax_fp = dl_file("nicolasbuttaro/edgelab-dukascopy-deuidxeur", "DEUIDXEUR_m1.parquet")

    meta: dict[str, Any] = {}
    results: dict[str, Any] = {}
    primary_day_maps: dict[str, dict[int, float]] = {}
    export_series: dict[str, dict[int, float]] = {}

    # Helper for futures
    def fut_kwargs(sym: str) -> dict[str, Any]:
        msym = FUT_COSTS[sym].get("micro")
        return {
            "cost_pts_base": rt_cost_pts(sym, 1.0),
            "cost_pts_ideal": rt_cost_pts(sym, 0.0),
            "cost_pts_adv": rt_cost_pts(sym, 2.0),
            "cost_pts_sev": rt_cost_pts(sym, 3.0),
            "cost_pts_micro": rt_cost_pts(msym, 1.0) if msym else None,
            "is_bid_ask": False,
            "min_sl_pts": FUT_COSTS[sym]["tick"] * 4.0,
        }

    # --- Load NQ ---
    nq_days, meta["NQ"] = prepare_futures_days(nq_fp, "NQ")
    nq_kw = fut_kwargs("NQ")

    # Block A: Exact replica on NQ (full 2006-2026 & 2020-2026)
    print("\n--- Block A: NQ exact replica & mechanisms ---", flush=True)
    mechs = ["STOP_TOUCH_1", "STOP_TOUCH_2", "CLOSE_M1", "CLOSE_M5", "CLOSE_M15"]
    for sl_name, sl_m, sl_v in [("FIX90", "FIX", 90.0), ("PCT033", "PCT", 0.33)]:
        for mech in mechs:
            # Full DESC 2006-2026
            tr = run_rule(nq_days, mech, sl_m, sl_v, 3.0, **nq_kw)
            k = f"A_NQ_FULL_{sl_name}_{mech}"
            st, dmap = summarize(tr)
            results[k] = st
            primary_day_maps[k] = dmap
            if sl_name in ("FIX90", "PCT033") and mech in ("STOP_TOUCH_1", "CLOSE_M5", "CLOSE_M15"):
                export_series[k] = dmap
            # 2020-2026 (where FIX90 is close to 0.33%-0.9%)
            tr20 = [x for x in tr if x["y"] >= 2020]
            results[f"A_NQ_2020P_{sl_name}_{mech}"], _ = summarize(tr20)
            print(f"  {k}: n={st['n']} wr={st['wr_pct']}% gr={st['r_gross']:+.4f} net={st['r_net']:+.4f} (t={st['t_cl_net']:+.2f}) 2020+={st['r_2020p']}", flush=True)

    # Diagnostic sensitivity: allow TP on STOP_TOUCH entry bar
    for sl_name, sl_m, sl_v in [("FIX90", "FIX", 90.0), ("PCT033", "PCT", 0.33)]:
        tr_diag = run_rule(nq_days, "STOP_TOUCH_1", sl_m, sl_v, 3.0, allow_entry_tp=True, **nq_kw)
        results[f"DIAG_NQ_FULL_{sl_name}_STOP1_ALLOW_ENTRY_TP"], _ = summarize(tr_diag)

    # Block B: Structural variants on NQ (STOP_TOUCH_1 & CLOSE_M5)
    print("\n--- Block B: NQ structural variants ---", flush=True)
    sl_grid = [
        ("SL_PCT_025", "PCT", 0.25),
        ("SL_PCT_050", "PCT", 0.50),
        ("SL_PCT_075", "PCT", 0.75),
        ("SL_ATR20_020", "ATR20", 0.20),
        ("SL_ATR20_030", "ATR20", 0.30),
        ("SL_RANGE_MID", "RANGE_MID", 1.0),
        ("SL_RANGE_OPP", "RANGE_OPP", 1.0),
    ]
    rr_grid = [
        ("RR_15", 1.5),
        ("RR_20", 2.0),
        ("RR_40", 4.0),
        ("RR_EOD", None),
    ]
    win_grid = [
        ("WIN_0915_0930", 555, 570, 720, 960),
        ("WIN_0830_0930", 510, 570, 720, 960),
        ("WIN_0930_0945_ORB", 570, 585, 720, 960),
    ]
    side_grid = [
        ("LONG_ONLY", True, False, 960),
        ("SHORT_ONLY", False, True, 960),
        ("EXIT_1200", True, True, 720),
    ]
    placebo_grid = [
        ("PLC_1100_1130_1400", 660, 690, 840, 960),
        ("PLC_1100_1130_1600", 660, 690, 960, 960),
        ("PLC_1300_1330_1600", 780, 810, 960, 960),
    ]

    for mech in ("STOP_TOUCH_1", "CLOSE_M5"):
        for name, sm, sv in sl_grid:
            tr = run_rule(nq_days, mech, sm, sv, 3.0, **nq_kw)
            k = f"B_NQ_{mech}_{name}"
            st, dmap = summarize(tr)
            results[k] = st
            primary_day_maps[k] = dmap
            if name in ("SL_RANGE_OPP", "SL_PCT_050"):
                export_series[k] = dmap
        for name, rrv in rr_grid:
            tr = run_rule(nq_days, mech, "PCT", 0.33, rrv, **nq_kw)
            k = f"B_NQ_{mech}_{name}"
            st, dmap = summarize(tr)
            results[k] = st
            primary_day_maps[k] = dmap
        for name, rs, re, ee, ex in win_grid:
            tr = run_rule(nq_days, mech, "PCT", 0.33, 3.0, rng_start=rs, rng_end=re, ent_end=ee, exit_min=ex, **nq_kw)
            k = f"B_NQ_{mech}_{name}"
            st, dmap = summarize(tr)
            results[k] = st
            primary_day_maps[k] = dmap
        for name, al, ash, ex in side_grid:
            tr = run_rule(nq_days, mech, "PCT", 0.33, 3.0, allow_long=al, allow_short=ash, exit_min=ex, **nq_kw)
            k = f"B_NQ_{mech}_{name}"
            st, dmap = summarize(tr)
            results[k] = st
            primary_day_maps[k] = dmap
        # Placebos (NOT in primary max_null K, reported separately)
        for name, rs, re, ee, ex in placebo_grid:
            tr = run_rule(nq_days, mech, "PCT", 0.33, 3.0, rng_start=rs, rng_end=re, ent_end=ee, exit_min=ex, **nq_kw)
            k = f"PLC_NQ_{mech}_{name}"
            st, _ = summarize(tr)
            results[k] = st

    del nq_days
    gc.collect()

    # --- Block A continued: USATECHIDXUSD (real Dukascopy bid/ask, 2023-2026-09) ---
    print("\n--- Block A: USATECHIDXUSD (bid/ask real) ---", flush=True)
    ust_days, meta["USATECH"] = prepare_dukascopy_days(ust_fp, "USATECHIDXUSD", NY_TZ, min_last_min=945, apply_nyse_hol=True)
    for sl_name, sl_m, sl_v in [("FIX90", "FIX", 90.0), ("PCT033", "PCT", 0.33)]:
        for mech in mechs:
            tr = run_rule(ust_days, mech, sl_m, sl_v, 3.0, is_bid_ask=True, ba_tick=0.25, min_sl_pts=1.0)
            k = f"A_USATECH_{sl_name}_{mech}"
            st, dmap = summarize(tr)
            results[k] = st
            primary_day_maps[k] = dmap
            print(f"  {k}: n={st['n']} wr={st['wr_pct']}% net={st['r_net']:+.4f} (t={st['t_cl_net']:+.2f})", flush=True)
    del ust_days
    gc.collect()

    # --- Block C: Cross-market transferability ---
    print("\n--- Block C: Cross-market ---", flush=True)
    for sym, fp in [("ES", es_fp), ("YM", ym_fp), ("RTY", rty_fp), ("GC", gc_fp)]:
        d_map, meta[sym] = prepare_futures_days(fp, sym)
        fkw = fut_kwargs(sym)
        for mech in ("STOP_TOUCH_1", "CLOSE_M5"):
            tr = run_rule(d_map, mech, "PCT", 0.33, 3.0, **fkw)
            k = f"C_{sym}_PCT033_{mech}"
            st, dmap = summarize(tr)
            results[k] = st
            primary_day_maps[k] = dmap
            print(f"  {k}: n={st['n']} wr={st['wr_pct']}% net={st['r_net']:+.4f} (t={st['t_cl_net']:+.2f})", flush=True)
        del d_map
        gc.collect()

    # DEUIDXEUR: both NY 09:00-09:30 and Berlin 08:30-09:00 (pre-XETRA)
    dax_ny, meta["DAX_NY"] = prepare_dukascopy_days(dax_fp, "DEUIDXEUR", NY_TZ, min_last_min=945, apply_nyse_hol=True)
    for mech in ("STOP_TOUCH_1", "CLOSE_M5"):
        tr = run_rule(dax_ny, mech, "PCT", 0.33, 3.0, is_bid_ask=True, ba_tick=0.50, min_sl_pts=1.0)
        k = f"C_DAX_NY_PCT033_{mech}"
        st, dmap = summarize(tr)
        results[k] = st
        primary_day_maps[k] = dmap
        print(f"  {k}: n={st['n']} wr={st['wr_pct']}% net={st['r_net']:+.4f} (t={st['t_cl_net']:+.2f})", flush=True)
    del dax_ny
    gc.collect()

    dax_ber, meta["DAX_BER"] = prepare_dukascopy_days(dax_fp, "DEUIDXEUR", BERLIN_TZ, min_last_min=900, apply_nyse_hol=False)
    for mech in ("STOP_TOUCH_1", "CLOSE_M5"):
        # Pre-XETRA 08:30-09:00 Berlin, entry until 11:30, close 15:30 Berlin (exact 30m/2.5h/4h geometry)
        tr = run_rule(dax_ber, mech, "PCT", 0.33, 3.0, rng_start=510, rng_end=540, ent_end=690, exit_min=930,
                      is_bid_ask=True, ba_tick=0.50, min_sl_pts=1.0)
        k = f"C_DAX_BER_PCT033_{mech}"
        st, dmap = summarize(tr)
        results[k] = st
        primary_day_maps[k] = dmap
        print(f"  {k}: n={st['n']} wr={st['wr_pct']}% net={st['r_net']:+.4f} (t={st['t_cl_net']:+.2f})", flush=True)
    del dax_ber
    gc.collect()

    # Global max_null across all primary cells
    print("\n--- Global max_null (10,000 day-clustered sign-flip perms) ---", flush=True)
    mn = max_null_perm(primary_day_maps, n_perms=10000, seed=20261231)
    print(f"  K={mn['K']} D={mn['D_union']} q95={mn['q95']} q99={mn['q99']} surv_95={mn['n_surv_95']} surv_99={mn['n_surv_99']}", flush=True)

    # Also export top surviving NQ cells if any
    for item in mn.get("surv_95", [])[:5]:
        ck = item["cell"]
        if ck not in export_series and ck in primary_day_maps and "NQ" in ck:
            export_series[ck] = primary_day_maps[ck]

    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "particion": "SOLO DESC A5 (< 2026-09-30T22:00:00Z); CERO REP, CERO HOLDOUT, CERO EMBARGO, CERO HOLDOUT_SELLADO",
        "preregistro": "docs/research/apertura_robot_nico66fx_desc_20261231/IDEAS.md",
        "elapsed_s": round(time.time() - t0, 1),
        "meta_datos": meta,
        "costos_rt_pts_base": {s: round(rt_cost_pts(s, 1.0), 4) for s in FUT_COSTS},
        "max_null": mn,
        "resultados": results,
        "series_diarias_desc_r_net": export_series,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nDONE in {payload['elapsed_s']}s -> {OUT_JSON} ({OUT_JSON.stat().st_size:,} bytes)", flush=True)


if __name__ == "__main__":
    main()
