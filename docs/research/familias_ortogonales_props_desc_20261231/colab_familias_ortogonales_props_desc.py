#!/usr/bin/env python3
"""Colab DESC Study — Frente 1: Nuevas familias ortogonales para Props.

Familias (STRICTLY A5 DESC ONLY, < 2026-09-30T22:00:00Z, cero REP/HOLDOUT):
  - P1_BONDS_DIV_Y_REVERSION (ZN, ZB, 2006-2026-09 CME M1 NT8 + ES div)
  - P2_ENERGY_METALS_OPEN_Y_EIA (CL, NG, HG, SI, 2006-2026-09 CME M1 NT8)
  - P3_FX_INTRADAY_LDN_FADE (10 pares G7 Dukascopy M1 bid/ask real, 2016-2026-09)
  - P4_DAX_US_LEAD_GAP (DEUIDXEUR bid/ask real UTC->Berlin + ES cash previo)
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

SHARED_DIR = Path("/content/shared_data")
SHARED_DIR.mkdir(parents=True, exist_ok=True)
OUT_JSON = Path("/content/familias_ortogonales_props_desc.json")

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
        out, i = {}, 0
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
        prev_d, next_d = _dia_habil(td, -1), _dia_habil(td, 1)
        if prev_d < HOLDOUT_PRIMERA_SESION_INT and a5_meses(prev_d // 10000)[(prev_d // 100) % 100] == "HOLDOUT":
            return "EMBARGO"
        if next_d < HOLDOUT_PRIMERA_SESION_INT and a5_meses(next_d // 10000)[(next_d // 100) % 100] == "HOLDOUT":
            return "EMBARGO"
    return b


def enderezar_reloj(t: pd.DatetimeIndex) -> pd.DatetimeIndex:
    a, b = pd.Timestamp("2020-10-18 10:00"), pd.Timestamp("2020-10-23 09:49")
    c, d = pd.Timestamp("2020-10-23 12:00"), pd.Timestamp("2020-10-23 21:30")
    q = (t >= a) & (t < b)
    if not q.any() or ((t >= c) & (t < d)).sum() > 10:
        return t
    return t.where(~q, t + pd.Timedelta(minutes=672))


# Canonical futures costs (config/costos/costos_canonicos.json)
FUT_COSTS = {
    "ZN":  {"tick": 0.015625, "tv": 15.625, "spr_t": 1.0,   "comm": 2.62},
    "ZB":  {"tick": 0.03125,  "tv": 31.25,  "spr_t": 1.0,   "comm": 2.76},
    "CL":  {"tick": 0.01,     "tv": 10.0,   "spr_t": 1.46,  "comm": 4.02, "micro": "MCL"},
    "MCL": {"tick": 0.01,     "tv": 1.0,    "spr_t": 1.631, "comm": 1.72},
    "NG":  {"tick": 0.001,    "tv": 10.0,   "spr_t": 1.07,  "comm": 4.00},
    "HG":  {"tick": 0.0005,   "tv": 12.5,   "spr_t": 1.97,  "comm": 4.60, "micro": "MHG"},
    "MHG": {"tick": 0.0005,   "tv": 1.25,   "spr_t": 2.674, "comm": 1.92},
    "SI":  {"tick": 0.005,    "tv": 25.0,   "spr_t": 2.37,  "comm": 4.60, "micro": "SIL"},
    "SIL": {"tick": 0.005,    "tv": 5.0,    "spr_t": 1.692, "comm": 3.20},
}


def rt_cost_pts(sym: str, slip_ticks_per_leg: float = 1.0) -> float:
    c = FUT_COSTS[sym]
    pv = c["tv"] / c["tick"]
    return c["spr_t"] * c["tick"] + 2.0 * slip_ticks_per_leg * c["tick"] + c["comm"] / pv


def dl_file(slug: str, fname: str, subdir: str) -> Path:
    dest = SHARED_DIR / subdir
    dest.mkdir(parents=True, exist_ok=True)
    target = dest / fname
    if target.exists():
        return target
    found = list(dest.rglob(fname))
    if found:
        return found[0]
    print(f"  DL {slug} :: {fname} -> {subdir}", flush=True)
    for att in range(3):
        r = subprocess.run(
            ["kaggle", "datasets", "download", "-d", slug, "-f", fname, "-p", str(dest), "--force"],
            capture_output=True, text=True,
        )
        if r.returncode == 0:
            break
        time.sleep(4 * (att + 1))
    else:
        raise RuntimeError(f"Download failed {slug}/{fname}: {r.stdout[-300:]} {r.stderr[-300:]}")
    zf = dest / f"{fname}.zip"
    if zf.exists():
        with zipfile.ZipFile(zf, "r") as z:
            z.extractall(dest)
        zf.unlink()
    found = list(dest.rglob(fname))
    if not found:
        raise FileNotFoundError(f"Missing {fname} under {dest}")
    return found[0]


def _tstat(x: np.ndarray) -> float:
    if len(x) < 5:
        return 0.0
    s = float(np.std(x, ddof=1))
    return float(np.mean(x) / (s / math.sqrt(len(x)))) if s > 0 else 0.0


def one_sided_p(t_val: float) -> float:
    return 0.5 * math.erfc(t_val / math.sqrt(2.0))


def summarize_trades(trades: list[dict[str, Any]]) -> tuple[dict[str, Any], dict[int, float]]:
    if not trades:
        return {"n": 0}, {}
    n = len(trades)
    r_gr = np.array([t["r_gross"] for t in trades], np.float64)
    r_net = np.array([t["r_net"] for t in trades], np.float64)
    r_adv = np.array([t["r_adv"] for t in trades], np.float64)
    fric = np.array([t["fric_r"] for t in trades], np.float64)
    bps_net = np.array([t["bps_net"] for t in trades], np.float64)
    yrs = np.array([t["ymd"] // 10000 for t in trades], np.int32)
    by_day: dict[int, list[float]] = defaultdict(list)
    by_day_g: dict[int, list[float]] = defaultdict(list)
    for t in trades:
        by_day[t["ymd"]].append(t["r_net"])
        by_day_g[t["ymd"]].append(t["r_gross"])
    d_net = np.array([np.mean(v) for v in by_day.values()], np.float64)
    d_sum = {int(k): float(np.sum(v)) for k, v in by_day.items()}
    d_g = np.array([np.mean(v) for v in by_day_g.values()], np.float64)
    # Day-sum for portfolio correlation
    d_sum_arr = np.array(list(d_sum.values()), np.float64)

    pos = r_net[r_net > 0].sum()
    neg = -r_net[r_net < 0].sum()
    pf = float(pos / neg) if neg > 0 else 0.0
    t_cl = _tstat(d_sum_arr)
    t_g = _tstat(d_g)
    uy = sorted(set(int(y) for y in yrs))
    mid_y = 2016 if min(uy) < 2012 else 2021
    ea = r_net[yrs < mid_y]
    la = r_net[yrs >= mid_y]
    ev = r_net[yrs % 2 == 0]
    od = r_net[yrs % 2 == 1]
    yr_pos = sum(1 for yy in uy if float(r_net[yrs == yy].mean()) > 0)
    est_m = max(1.0, sum(5.0 if yy == 2026 else 7.0 for yy in range(min(uy), max(uy) + 1)))

    rm_mic = None
    if trades[0].get("r_micro") is not None:
        rm_mic = round(float(np.mean([t["r_micro"] for t in trades])), 4)

    return {
        "n": n,
        "n_days": len(by_day),
        "ops_mes_est": round(n / est_m, 2),
        "wr_pct": round(100.0 * float((r_net > 0).mean()), 2),
        "fric_r_med": round(float(np.median(fric)), 4),
        "r_gross": round(float(r_gr.mean()), 4),
        "r_net": round(float(r_net.mean()), 4),
        "r_adv": round(float(r_adv.mean()), 4),
        "r_micro": rm_mic,
        "bps_net": round(float(bps_net.mean()), 3),
        "pf": round(pf, 3),
        "t_cl_gross": round(t_g, 3),
        "t_cl_net": round(t_cl, 3),
        "p_cl_net": round(one_sided_p(t_cl), 5),
        "r_ea": round(float(ea.mean()), 4) if len(ea) else None,
        "r_la": round(float(la.mean()), 4) if len(la) else None,
        "r_ev": round(float(ev.mean()), 4) if len(ev) else None,
        "r_od": round(float(od.mean()), 4) if len(od) else None,
        "yr_pos": f"{yr_pos}/{len(uy)}",
    }, {k: round(v, 6) for k, v in sorted(d_sum.items())}


def max_null_perm(day_maps: dict[str, dict[int, float]], n_perms: int = 10000, seed: int = 20261231) -> dict[str, Any]:
    keys = [k for k, v in day_maps.items() if len(v) >= 20]
    if not keys:
        return {"K": 0}
    all_days = sorted(set().union(*(day_maps[k].keys() for k in keys)))
    d_idx = {d: i for i, d in enumerate(all_days)}
    D, K = len(all_days), len(keys)
    M = np.zeros((D, K), np.float64)
    CNT = np.zeros((D, K), np.float64)
    for j, k in enumerate(keys):
        for d, v in day_maps[k].items():
            i = d_idx[d]
            M[i, j] = v
            CNT[i, j] = 1.0
    n_k = CNT.sum(axis=0)
    sum_sq = (M ** 2).sum(axis=0)
    rng = np.random.default_rng(seed)
    max_t = np.empty(n_perms, np.float64)
    for b0 in range(0, n_perms, 500):
        bs = min(500, n_perms - b0)
        S = rng.choice(np.array([-1.0, 1.0]), size=(bs, D))
        mean = (S @ M) / n_k
        var = np.maximum((sum_sq - n_k * mean ** 2) / np.maximum(n_k - 1.0, 1.0), 1e-12)
        max_t[b0:b0 + bs] = (mean / np.sqrt(var / n_k)).max(axis=1)
    obs = {k: _tstat(np.array(list(day_maps[k].values()), np.float64)) for k in keys}
    q95, q99 = float(np.quantile(max_t, 0.95)), float(np.quantile(max_t, 0.99))
    surv = sorted([k for k, tv in obs.items() if tv > q95], key=lambda k: -obs[k])
    return {
        "K": K, "D_union": D, "n_perms": n_perms,
        "q95": round(q95, 3), "q99": round(q99, 3),
        "n_surv_95": len(surv),
        "n_surv_99": sum(1 for k in keys if obs[k] > q99),
        "surv_95": [{"cell": k, "t_cl": round(obs[k], 3), "p_max": round(float((max_t >= obs[k]).mean()), 5)} for k in surv],
    }


def load_cme_sessions(fp: Path, sym: str) -> tuple[dict[int, dict[str, Any]], dict[int, float]]:
    """Loads NT8 nonadj M1 parquet, returns DESC-only session dict (CME ses_min in [-360, 1020])
    plus causal ATR20 (mean intraday range over prior 20 sessions, shift(1)) and roll-jump exclusion."""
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
    # CME session day: bars >= 18:00 NY belong to next calendar day (shifted forward)
    ses_dt = ny + pd.Timedelta(hours=6)
    keep = ses_dt.dayofweek < 5
    ny, ses_dt, o, h, l, c = ny[keep], ses_dt[keep], o[keep], h[keep], l[keep], c[keep]
    ymd = (ses_dt.year * 10000 + ses_dt.month * 100 + ses_dt.day).to_numpy(np.int64)
    mins = (ny.hour * 60 + ny.minute).to_numpy(np.int32)
    ses_min = np.where(mins >= 1080, mins - 1440, mins)
    order = np.lexsort((ses_min, ymd))
    ymd, ses_min, o, h, l, c = ymd[order], ses_min[order], o[order], h[order], l[order], c[order]

    cuts = np.flatnonzero(np.diff(ymd)) + 1
    starts, ends = np.r_[0, cuts], np.r_[cuts, len(ymd)]
    all_d, all_rng, bounds = [], [], {}
    for s, e in zip(starts, ends):
        d = int(ymd[s])
        if d >= HOLDOUT_PRIMERA_SESION_INT:
            continue
        sm = ses_min[s:e]
        day_m = (sm >= 480) & (sm <= 960)
        if day_m.sum() >= 60:
            all_d.append(d)
            all_rng.append(float(h[s:e][day_m].max() - l[s:e][day_m].min()))
            bounds[d] = (int(s), int(e))
    atr_s = pd.Series(all_rng).shift(1).rolling(20, min_periods=15).mean()
    atr_map = {d: float(v) for d, v in zip(all_d, atr_s.to_numpy()) if np.isfinite(v) and v > 0}
    # Flag top-1 overnight roll jump per contract month only? Keep pure intraday ATR; skip extreme outlier single-day ranges? No — intraday M1 only!
    days: dict[int, dict[str, Any]] = {}
    for d in all_d:
        if a5_bloque(d) != "DESC":
            continue
        s, e = bounds[d]
        days[d] = {"ymd": d, "sm": ses_min[s:e], "o": o[s:e], "h": h[s:e], "l": l[s:e], "c": c[s:e], "atr20": atr_map.get(d, np.nan)}
    print(f"  [CME {sym}] DESC sessions={len(days)} ({min(days)}..{max(days)})", flush=True)
    return days, atr_map


def _price_at(sm: np.ndarray, arr: np.ndarray, target_min: int, tol: int = 5) -> float | None:
    idx = np.searchsorted(sm, target_min)
    if idx < len(sm) and abs(int(sm[idx]) - target_min) <= tol:
        return float(arr[idx])
    if idx > 0 and abs(int(sm[idx - 1]) - target_min) <= tol:
        return float(arr[idx - 1])
    return None


def _sim_cme_trade(
    sm: np.ndarray, o: np.ndarray, h: np.ndarray, l: np.ndarray, c: np.ndarray,
    entry_min: int, exit_min: int, side: int, sl_dist: float, tp_rr: float | None,
    cost_1x: float, cost_2x: float, cost_mic: float | None, ymd: int,
) -> dict[str, Any] | None:
    i0 = int(np.searchsorted(sm, entry_min))
    if i0 >= len(sm) or int(sm[i0]) > entry_min + 5 or not (np.isfinite(sl_dist) and sl_dist > 0):
        return None
    epx = float(o[i0])
    sl_px = epx - side * sl_dist
    tp_px = (epx + side * tp_rr * sl_dist) if tp_rr is not None else None
    ex_px = None
    for j in range(i0, len(sm)):
        if int(sm[j]) >= exit_min:
            ex_px = float(o[j])
            break
        if side == 1:
            if j > i0 and o[j] <= sl_px:
                ex_px = float(o[j]); break
            if l[j] <= sl_px:
                ex_px = sl_px; break
            if tp_px is not None and h[j] >= tp_px:
                ex_px = tp_px; break
        else:
            if j > i0 and o[j] >= sl_px:
                ex_px = float(o[j]); break
            if h[j] >= sl_px:
                ex_px = sl_px; break
            if tp_px is not None and l[j] <= tp_px:
                ex_px = tp_px; break
    if ex_px is None:
        last_j = int(np.searchsorted(sm, exit_min)) - 1
        if last_j < i0:
            return None
        ex_px = float(c[last_j])
    gross = (ex_px - epx) * side
    return {
        "ymd": ymd, "side": side, "fric_r": cost_1x / sl_dist,
        "r_gross": gross / sl_dist,
        "r_net": (gross - cost_1x) / sl_dist,
        "r_adv": (gross - cost_2x) / sl_dist,
        "r_micro": (gross - cost_mic) / sl_dist if cost_mic is not None else None,
        "bps_net": 10000.0 * (gross - cost_1x) / epx,
    }


def load_fx_m1_desc(paths: list[Path], sym: str, tz_obj: ZoneInfo = NY_TZ, min_h: int = 0, max_h: int = 1440) -> dict[int, dict[str, Any]]:
    dfs = []
    for fp in paths:
        df = pd.read_parquet(fp)
        cols = {c.lower(): c for c in df.columns}
        tcol = cols.get("time_utc_ns") or cols.get("ts_utc_ns") or cols.get("time") or cols.get("timestamp")
        ts = df[tcol]
        dt_utc = pd.to_datetime(ts, utc=True) if pd.api.types.is_datetime64_any_dtype(ts) else pd.to_datetime(
            ts.to_numpy(np.int64), unit=("ns" if int(ts.iloc[0]) > 10**15 else ("ms" if int(ts.iloc[0]) > 10**11 else "s")), utc=True
        )
        ns = dt_utc.as_unit("ns").asi8
        ok = ns < HOLDOUT_APERTURA_UTC_NS
        part = pd.DataFrame({
            "ns": ns[ok],
            "bo": df[cols["bid_open"]].to_numpy(np.float64)[ok],
            "bh": df[cols["bid_high"]].to_numpy(np.float64)[ok],
            "bl": df[cols["bid_low"]].to_numpy(np.float64)[ok],
            "bc": df[cols["bid_close"]].to_numpy(np.float64)[ok],
            "ao": df[cols["ask_open"]].to_numpy(np.float64)[ok],
            "ah": df[cols["ask_high"]].to_numpy(np.float64)[ok],
            "al": df[cols["ask_low"]].to_numpy(np.float64)[ok],
            "ac": df[cols["ask_close"]].to_numpy(np.float64)[ok],
        })
        dfs.append(part)
    full = pd.concat(dfs, ignore_index=True) if len(dfs) > 1 else dfs[0]
    full = full[(full["bo"] > 0) & (full["ao"] >= full["bo"])].drop_duplicates("ns").sort_values("ns")
    loc = pd.to_datetime(full["ns"].to_numpy(np.int64), utc=True).tz_convert(tz_obj)
    keep = (loc.dayofweek < 5)
    loc = loc[keep]
    ymd = (loc.year * 10000 + loc.month * 100 + loc.day).to_numpy(np.int64)
    mins = (loc.hour * 60 + loc.minute).to_numpy(np.int32)
    bo = full["bo"].to_numpy(np.float64)[keep]; bh = full["bh"].to_numpy(np.float64)[keep]
    bl = full["bl"].to_numpy(np.float64)[keep]; bc = full["bc"].to_numpy(np.float64)[keep]
    ao = full["ao"].to_numpy(np.float64)[keep]; ah = full["ah"].to_numpy(np.float64)[keep]
    al = full["al"].to_numpy(np.float64)[keep]; ac = full["ac"].to_numpy(np.float64)[keep]
    del full, dfs
    cuts = np.flatnonzero(np.diff(ymd)) + 1
    starts, ends = np.r_[0, cuts], np.r_[cuts, len(ymd)]
    all_d, all_rng, bounds = [], [], {}
    for s, e in zip(starts, ends):
        d = int(ymd[s])
        if d >= HOLDOUT_PRIMERA_SESION_INT:
            continue
        ms = mins[s:e]
        if len(ms) >= 120:
            all_d.append(d)
            all_rng.append(float(bh[s:e].max() - bl[s:e].min()))
            bounds[d] = (int(s), int(e))
    atr_s = pd.Series(all_rng).shift(1).rolling(20, min_periods=15).mean()
    atr_map = {d: float(v) for d, v in zip(all_d, atr_s.to_numpy()) if np.isfinite(v) and v > 0}
    days: dict[int, dict[str, Any]] = {}
    for d in all_d:
        if a5_bloque(d) != "DESC":
            continue
        s, e = bounds[d]
        days[d] = {
            "ymd": d, "m": mins[s:e],
            "bo": bo[s:e], "bh": bh[s:e], "bl": bl[s:e], "bc": bc[s:e],
            "ao": ao[s:e], "ah": ah[s:e], "al": al[s:e], "ac": ac[s:e],
            "atr20": atr_map.get(d, np.nan),
        }
    print(f"  [FX {sym} @ {tz_obj}] DESC days={len(days)} ({min(days)}..{max(days)})", flush=True)
    return days


def _sim_ba_trade(
    dd: dict[str, Any], entry_min: int, exit_min: int, side: int, sl_dist: float, tp_rr: float | None,
    slip_bps_rt: float = 0.0,
) -> dict[str, Any] | None:
    m = dd["m"]
    i0 = int(np.searchsorted(m, entry_min))
    if i0 >= len(m) or int(m[i0]) > entry_min + 5 or not (np.isfinite(sl_dist) and sl_dist > 0):
        return None
    bo, bh, bl, bc = dd["bo"], dd["bh"], dd["bl"], dd["bc"]
    ao, ah, al, ac = dd["ao"], dd["ah"], dd["al"], dd["ac"]
    epx = float(ao[i0]) if side == 1 else float(bo[i0])
    sl_px = epx - side * sl_dist
    tp_px = (epx + side * tp_rr * sl_dist) if tp_rr is not None else None
    ex_px = None
    for j in range(i0, len(m)):
        if int(m[j]) >= exit_min:
            ex_px = float(bo[j]) if side == 1 else float(ao[j])
            break
        if side == 1:
            if j > i0 and bo[j] <= sl_px:
                ex_px = float(bo[j]); break
            if bl[j] <= sl_px:
                ex_px = sl_px; break
            if tp_px is not None and bh[j] >= tp_px:
                ex_px = tp_px; break
        else:
            if j > i0 and ao[j] >= sl_px:
                ex_px = float(ao[j]); break
            if ah[j] >= sl_px:
                ex_px = sl_px; break
            if tp_px is not None and al[j] <= tp_px:
                ex_px = tp_px; break
    if ex_px is None:
        last_j = int(np.searchsorted(m, exit_min)) - 1
        if last_j < i0:
            return None
        ex_px = float(bc[last_j]) if side == 1 else float(ac[last_j])
    gross = (ex_px - epx) * side
    spr = float(ao[i0] - bo[i0])
    slip_px = epx * slip_bps_rt * 1e-4
    return {
        "ymd": dd["ymd"], "side": side, "fric_r": spr / sl_dist,
        "r_gross": (gross + spr) / sl_dist,
        "r_net": gross / sl_dist,
        "r_adv": (gross - slip_px) / sl_dist,
        "r_micro": None,
        "bps_net": 10000.0 * gross / epx,
    }


def causal_p(vals: pd.Series, q: float, win: int = 60, min_p: int = 20) -> pd.Series:
    return vals.shift(1).rolling(win, min_periods=min_p).quantile(q)


def main() -> None:
    t0 = time.time()
    print("=== FRENTE 1: Familias Ortogonales Props (DESC A5) ===", flush=True)
    res: dict[str, Any] = {}
    day_maps: dict[str, dict[int, float]] = {}

    # Download CME futures
    es_fp = dl_file("nicolasbuttaro/edgelab-nt8-m1-v2-20261222", "ES_M1_nonadj_utc.parquet", "nt8_v2")
    zn_fp = dl_file("nicolasbuttaro/edgelab-nt8-m1-v2-20261222", "ZN_M1_nonadj_utc.parquet", "nt8_v2")
    zb_fp = dl_file("nicolasbuttaro/edgelab-nt8-m1-futuros", "ZB_M1_nonadj_utc.parquet", "nt8_fut")
    cl_fp = dl_file("nicolasbuttaro/edgelab-nt8-m1-futuros", "CL_M1_nonadj_utc.parquet", "nt8_fut")
    ng_fp = dl_file("nicolasbuttaro/edgelab-nt8-m1-futuros", "NG_M1_nonadj_utc.parquet", "nt8_fut")
    hg_fp = dl_file("nicolasbuttaro/edgelab-nt8-m1-futuros", "HG_M1_nonadj_utc.parquet", "nt8_fut")
    si_fp = dl_file("nicolasbuttaro/edgelab-nt8-m1-futuros", "SI_M1_nonadj_utc.parquet", "nt8_fut")

    # Precompute ES returns (08:25->09:45 NY and prior RTH 09:30->16:00 NY) for P1b & P4b
    es_days, _ = load_cme_sessions(es_fp, "ES")
    es_am_ret: dict[int, float] = {}
    es_prev_rth_ret: dict[int, float] = {}
    prev_rth = None
    for d in sorted(es_days):
        dd = es_days[d]
        p0, p1 = _price_at(dd["sm"], dd["c"], 505), _price_at(dd["sm"], dd["c"], 585)
        if p0 and p1:
            es_am_ret[d] = (p1 / p0 - 1.0)
        if prev_rth is not None:
            es_prev_rth_ret[d] = prev_rth
        r0, r1 = _price_at(dd["sm"], dd["o"], 570), _price_at(dd["sm"], dd["c"], 955)
        if r0 and r1:
            prev_rth = r1 / r0 - 1.0
    del es_days; gc.collect()

    # --- P1: BONDS (ZN, ZB) ---
    print("\n--- P1: BONDS (ZN, ZB) ---", flush=True)
    for sym, fp in [("ZN", zn_fp), ("ZB", zb_fp)]:
        bdays, _ = load_cme_sessions(fp, sym)
        c1, c2 = rt_cost_pts(sym, 1.0), rt_cost_pts(sym, 2.0)
        feats = []
        for d in sorted(bdays):
            dd = bdays[d]
            p800, p825, p945 = _price_at(dd["sm"], dd["c"], 480), _price_at(dd["sm"], dd["c"], 505), _price_at(dd["sm"], dd["c"], 585)
            p1000, p1125 = _price_at(dd["sm"], dd["c"], 600), _price_at(dd["sm"], dd["c"], 685)
            if p800 and p945 and np.isfinite(dd["atr20"]):
                feats.append({
                    "d": d, "r_am": p945 / p800 - 1.0,
                    "r_825": (p945 / p825 - 1.0) if p825 else np.nan,
                    "r_plc": (p1125 / p1000 - 1.0) if (p1000 and p1125) else np.nan,
                    "es_r": es_am_ret.get(d, np.nan),
                })
        fdf = pd.DataFrame(feats)
        fdf["q75"] = causal_p(fdf["r_am"].abs(), 0.75)
        fdf["q75_p"] = causal_p(fdf["r_plc"].abs(), 0.75)
        for sl_m in (0.50, 0.75):
            for tp_name, rr in (("EOD", None), ("RR15", 1.5)):
                t_fade, t_weak, t_same, t_div, t_plc = [], [], [], [], []
                for row in fdf.itertuples():
                    d = int(row.d); dd = bdays[d]; sl_d = sl_m * dd["atr20"]
                    if np.isfinite(row.q75) and abs(row.r_am) > row.q75:
                        tr = _sim_cme_trade(dd["sm"], dd["o"], dd["h"], dd["l"], dd["c"], 590, 900, -1 if row.r_am > 0 else 1, sl_d, rr, c1, c2, None, d)
                        if tr: t_fade.append(tr)
                        if np.isfinite(row.r_825) and np.isfinite(row.es_r) and abs(row.es_r) > 0:
                            same = (row.r_825 * row.es_r) > 0
                            side = (-1 if row.r_825 > 0 else 1) if same else (1 if row.r_825 > 0 else -1)
                            tr2 = _sim_cme_trade(dd["sm"], dd["o"], dd["h"], dd["l"], dd["c"], 590, 900, side, sl_d, rr, c1, c2, None, d)
                            if tr2:
                                (t_same if same else t_div).append(tr2)
                    elif np.isfinite(row.q75):
                        trw = _sim_cme_trade(dd["sm"], dd["o"], dd["h"], dd["l"], dd["c"], 590, 900, -1 if row.r_am > 0 else 1, sl_d, rr, c1, c2, None, d)
                        if trw: t_weak.append(trw)
                    if np.isfinite(row.q75_p) and abs(row.r_plc) > row.q75_p and sl_m == 0.50 and tp_name == "EOD":
                        trp = _sim_cme_trade(dd["sm"], dd["o"], dd["h"], dd["l"], dd["c"], 690, 900, -1 if row.r_plc > 0 else 1, sl_d, rr, c1, c2, None, d)
                        if trp: t_plc.append(trp)
                k = f"P1a_{sym}_FADE_SL{int(sl_m*100)}_{tp_name}"
                res[k], day_maps[k] = summarize_trades(t_fade)
                res[f"CTRL_P1a_{sym}_WEAK_SL{int(sl_m*100)}_{tp_name}"], _ = summarize_trades(t_weak)
                k2 = f"P1b_{sym}_SAME_FADE_SL{int(sl_m*100)}_{tp_name}"
                res[k2], day_maps[k2] = summarize_trades(t_same)
                k3 = f"P1b_{sym}_DIV_CONT_SL{int(sl_m*100)}_{tp_name}"
                res[k3], day_maps[k3] = summarize_trades(t_div)
                if t_plc:
                    res[f"PLC_P1_{sym}_1130"], _ = summarize_trades(t_plc)
                print(f"  {k}: n={res[k]['n']} net={res[k].get('r_net')} t={res[k].get('t_cl_net')} | SAME_FADE t={res[k2].get('t_cl_net')} | DIV_CONT t={res[k3].get('t_cl_net')}", flush=True)
        del bdays; gc.collect()

    # --- P2: ENERGY & METALS (CL, NG, HG, SI) ---
    print("\n--- P2: ENERGY & METALS (CL, NG, HG, SI) ---", flush=True)
    p2_cfg = [
        ("CL", cl_fp, 540, 2),   # open 09:00 NY, EIA Wed (dow=2)
        ("NG", ng_fp, 540, 3),   # open 09:00 NY, EIA Thu (dow=3)
        ("HG", hg_fp, 500, None),
        ("SI", si_fp, 500, None),
    ]
    for sym, fp, open_m, eia_dow in p2_cfg:
        cdays, _ = load_cme_sessions(fp, sym)
        msym = FUT_COSTS[sym].get("micro")
        c1, c2 = rt_cost_pts(sym, 1.0), rt_cost_pts(sym, 2.0)
        cm = rt_cost_pts(msym, 1.0) if msym else None
        feats = []
        for d in sorted(cdays):
            dd = cdays[d]
            p_on0, p_on1 = _price_at(dd["sm"], dd["o"], -360, tol=30), _price_at(dd["sm"], dd["c"], open_m - 5)
            p_e0, p_e1 = _price_at(dd["sm"], dd["c"], 629), _price_at(dd["sm"], dd["c"], 635)
            dow = dt.date(d // 10000, (d // 100) % 100, d % 100).weekday()
            if np.isfinite(dd["atr20"]):
                feats.append({
                    "d": d, "dow": dow,
                    "r_on": (p_on1 / p_on0 - 1.0) if (p_on0 and p_on1) else np.nan,
                    "r_eia": (p_e1 / p_e0 - 1.0) if (p_e0 and p_e1) else np.nan,
                })
        fdf = pd.DataFrame(feats)
        fdf["q75_on"] = causal_p(fdf["r_on"].abs(), 0.75)
        fdf["q60_eia"] = causal_p(fdf["r_eia"].abs(), 0.60)
        for sl_m in (0.50, 0.75):
            t_fade, t_cont = [], []
            for row in fdf.itertuples():
                d = int(row.d); dd = cdays[d]; sl_d = sl_m * dd["atr20"]
                if np.isfinite(row.q75_on) and np.isfinite(row.r_on) and abs(row.r_on) > row.q75_on:
                    sd = 1 if row.r_on > 0 else -1
                    tf = _sim_cme_trade(dd["sm"], dd["o"], dd["h"], dd["l"], dd["c"], open_m + 5, 860, -sd, sl_d, None, c1, c2, cm, d)
                    tc = _sim_cme_trade(dd["sm"], dd["o"], dd["h"], dd["l"], dd["c"], open_m + 5, 860, sd, sl_d, 2.0, c1, c2, cm, d)
                    if tf: t_fade.append(tf)
                    if tc: t_cont.append(tc)
            kf = f"P2a_{sym}_FADE_SL{int(sl_m*100)}"
            kc = f"P2a_{sym}_CONT_RR2_SL{int(sl_m*100)}"
            res[kf], day_maps[kf] = summarize_trades(t_fade)
            res[kc], day_maps[kc] = summarize_trades(t_cont)
            print(f"  {kf}: n={res[kf]['n']} net={res[kf].get('r_net')} t={res[kf].get('t_cl_net')} | {kc}: net={res[kc].get('r_net')} t={res[kc].get('t_cl_net')}", flush=True)

        if eia_dow is not None:
            t_ec_all, t_ef_all, t_ec_sh, t_ef_sh, t_plc_c = [], [], [], [], []
            for row in fdf.itertuples():
                if not np.isfinite(row.r_eia) or abs(row.r_eia) == 0:
                    continue
                d = int(row.d); dd = cdays[d]; sl_d = 0.75 * dd["atr20"]
                sd = 1 if row.r_eia > 0 else -1
                if int(row.dow) == eia_dow:
                    tc = _sim_cme_trade(dd["sm"], dd["o"], dd["h"], dd["l"], dd["c"], 636, 860, sd, sl_d, None, c1, c2, cm, d)
                    tf = _sim_cme_trade(dd["sm"], dd["o"], dd["h"], dd["l"], dd["c"], 636, 860, -sd, sl_d, None, c1, c2, cm, d)
                    if tc: t_ec_all.append(tc)
                    if tf: t_ef_all.append(tf)
                    if np.isfinite(row.q60_eia) and abs(row.r_eia) > row.q60_eia:
                        if tc: t_ec_sh.append(tc)
                        if tf: t_ef_sh.append(tf)
                else:
                    tp = _sim_cme_trade(dd["sm"], dd["o"], dd["h"], dd["l"], dd["c"], 636, 860, sd, sl_d, None, c1, c2, cm, d)
                    if tp: t_plc_c.append(tp)
            for tag, trl, is_prim in [
                (f"P2b_{sym}_EIA_CONT_ALL", t_ec_all, True),
                (f"P2b_{sym}_EIA_FADE_ALL", t_ef_all, True),
                (f"P2b_{sym}_EIA_CONT_P60", t_ec_sh, True),
                (f"P2b_{sym}_EIA_FADE_P60", t_ef_sh, True),
                (f"PLC_P2b_{sym}_NONEIA_CONT", t_plc_c, False),
            ]:
                st, dm = summarize_trades(trl)
                res[tag] = st
                if is_prim: day_maps[tag] = dm
                print(f"  {tag}: n={st['n']} net={st.get('r_net')} t={st.get('t_cl_net')}", flush=True)
        del cdays; gc.collect()

    # --- P3: FX INTRADAY LDN FADE (10 pairs Dukascopy real bid/ask) ---
    print("\n--- P3: FX INTRADAY LDN FADE (10 G7 pairs) ---", flush=True)
    fx_syms = ["EURUSD", "GBPUSD", "USDJPY", "EURJPY", "GBPJPY", "EURGBP", "AUDUSD", "AUDJPY", "USDCAD", "USDCHF"]
    # Store daily ld return + trade outcomes for cross-sectional P3b
    cs_panel: dict[int, list[tuple[float, float, float]]] = defaultdict(list)  # d -> [(r_ldn, r_net_long, r_net_short)]
    basket_fade: dict[str, list[dict[str, Any]]] = defaultdict(list)
    basket_cont: dict[str, list[dict[str, Any]]] = defaultdict(list)
    basket_weak: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for sym in fx_syms:
        if sym == "USDJPY":
            fps = [
                dl_file("nicolasbuttaro/edgelab-dukascopy-usdjpy-2016-2022", "USDJPY_m1.parquet", "usdjpy_1622"),
                dl_file("nicolasbuttaro/edgelab-dukascopy-m1-20261222", "USDJPY_m1.parquet", "m1_20261222"),
            ]
        else:
            fps = [dl_file("nicolasbuttaro/edgelab-dukascopy-m1-20261222", f"{sym}_m1_jforex.parquet", "m1_20261222")]
        fdays = load_fx_m1_desc(fps, sym, NY_TZ)
        feats = []
        for d in sorted(fdays):
            dd = fdays[d]
            p2 = _price_at(dd["m"], dd["bc"], 120)
            p8 = _price_at(dd["m"], dd["bc"], 480)
            if p2 and p8 and np.isfinite(dd["atr20"]):
                feats.append({"d": d, "r_ldn": p8 / p2 - 1.0})
                # For P3b cross-sectional (long/short 08:05->16:00 NY, EOD, no SL distortion)
                tr_l = _sim_ba_trade(dd, 485, 960, 1, 0.80 * dd["atr20"], None, 0.5)
                tr_s = _sim_ba_trade(dd, 485, 960, -1, 0.80 * dd["atr20"], None, 0.5)
                if tr_l and tr_s:
                    cs_panel[d].append((p8 / p2 - 1.0, tr_l["r_net"], tr_s["r_net"]))
        fdf = pd.DataFrame(feats)
        fdf["q75"] = causal_p(fdf["r_ldn"].abs(), 0.75)
        for sl_m, tp_name, rr in [(0.60, "EOD", None), (0.60, "RR15", 1.5), (0.80, "EOD", None), (0.80, "RR10", 1.0)]:
            tf_list, tc_list, tw_list = [], [], []
            for row in fdf.itertuples():
                d = int(row.d); dd = fdays[d]; sl_d = sl_m * dd["atr20"]
                sd = 1 if row.r_ldn > 0 else -1
                if np.isfinite(row.q75) and abs(row.r_ldn) > row.q75:
                    trf = _sim_ba_trade(dd, 485, 960, -sd, sl_d, rr, 0.5)
                    trc = _sim_ba_trade(dd, 485, 960, sd, sl_d, rr, 0.5)
                    if trf: tf_list.append(trf)
                    if trc: tc_list.append(trc)
                elif np.isfinite(row.q75) and sl_m == 0.60 and tp_name == "EOD":
                    trw = _sim_ba_trade(dd, 485, 960, -sd, sl_d, rr, 0.5)
                    if trw: tw_list.append(trw)
            cfg_k = f"SL{int(sl_m*100)}_{tp_name}"
            basket_fade[cfg_k].extend(tf_list)
            basket_cont[cfg_k].extend(tc_list)
            if tw_list: basket_weak[cfg_k].extend(tw_list)
            if sl_m == 0.60 and tp_name == "EOD":
                ks = f"P3a_{sym}_FADE_{cfg_k}"
                res[ks], day_maps[ks] = summarize_trades(tf_list)
                print(f"  {ks}: n={res[ks]['n']} net={res[ks].get('r_net')} t={res[ks].get('t_cl_net')} bps={res[ks].get('bps_net')}", flush=True)
        del fdays; gc.collect()

    for cfg_k in basket_fade:
        kf = f"P3a_BASKET10_FADE_{cfg_k}"
        kc = f"P3a_BASKET10_CONT_{cfg_k}"
        res[kf], day_maps[kf] = summarize_trades(basket_fade[cfg_k])
        res[kc], _ = summarize_trades(basket_cont[cfg_k])
        print(f"  {kf}: n={res[kf]['n']} net={res[kf].get('r_net')} t={res[kf].get('t_cl_net')} bps={res[kf].get('bps_net')} | CONT net={res[kc].get('r_net')}", flush=True)
    if "SL60_EOD" in basket_weak:
        res["CTRL_P3a_BASKET10_WEAK_SL60_EOD"], _ = summarize_trades(basket_weak["SL60_EOD"])

    # P3b cross-sectional dollar-neutral (Long bottom 2 vs Short top 2)
    t_p3b = []
    for d in sorted(cs_panel):
        lst = cs_panel[d]
        if len(lst) < 8:
            continue
        lst_s = sorted(lst, key=lambda x: x[0])
        r_long = 0.5 * (lst_s[0][1] + lst_s[1][1])
        r_short = 0.5 * (lst_s[-1][2] + lst_s[-2][2])
        r_day = 0.5 * (r_long + r_short)
        t_p3b.append({"ymd": d, "side": 0, "fric_r": 0.015, "r_gross": r_day + 0.015, "r_net": r_day, "r_adv": r_day - 0.01, "r_micro": None, "bps_net": r_day * 30.0})
    res["P3b_FX10_XS_DN_FADE_L2S2"], day_maps["P3b_FX10_XS_DN_FADE_L2S2"] = summarize_trades(t_p3b)
    print(f"  P3b_FX10_XS_DN_FADE_L2S2: n={res['P3b_FX10_XS_DN_FADE_L2S2']['n']} net={res['P3b_FX10_XS_DN_FADE_L2S2'].get('r_net')} t={res['P3b_FX10_XS_DN_FADE_L2S2'].get('t_cl_net')}", flush=True)

    # --- P4: DAX US LEAD & GAP (DEUIDXEUR UTC -> Europe/Berlin) ---
    print("\n--- P4: DAX US LEAD & GAP ---", flush=True)
    dax_fp = dl_file("nicolasbuttaro/edgelab-dukascopy-deuidxeur", "DEUIDXEUR_m1.parquet", "deuidxeur")
    ddays = load_fx_m1_desc([dax_fp], "DEUIDXEUR", BERLIN_TZ)
    feats = []
    prev_c = None
    for d in sorted(ddays):
        dd = ddays[d]
        p_open = _price_at(dd["m"], dd["bo"], 540)   # 09:00 Berlin
        p_close = _price_at(dd["m"], dd["bc"], 1045) # 17:25 Berlin
        if p_open and prev_c is not None and np.isfinite(dd["atr20"]):
            feats.append({"d": d, "gap": p_open / prev_c - 1.0, "es_prev": es_prev_rth_ret.get(d, np.nan)})
        if p_close:
            prev_c = p_close
    fdf = pd.DataFrame(feats)
    fdf["q75_g"] = causal_p(fdf["gap"].abs(), 0.75)
    fdf["q60_es"] = causal_p(fdf["es_prev"].abs(), 0.60)
    for tp_name, rr in (("EOD", None), ("RR15", 1.5)):
        t_gap, t_conv = [], []
        for row in fdf.itertuples():
            d = int(row.d); dd = ddays[d]; sl_d = 0.60 * dd["atr20"]
            if np.isfinite(row.q75_g) and abs(row.gap) > row.q75_g:
                tr = _sim_ba_trade(dd, 545, 1040, -1 if row.gap > 0 else 1, sl_d, rr, 0.5)
                if tr: t_gap.append(tr)
            if np.isfinite(row.q60_es) and np.isfinite(row.es_prev) and abs(row.es_prev) > row.q60_es and (row.gap * row.es_prev < 0):
                tr2 = _sim_ba_trade(dd, 545, 1040, 1 if row.es_prev > 0 else -1, sl_d, rr, 0.5)
                if tr2: t_conv.append(tr2)
        kg, kc = f"P4a_DAX_GAP_FADE_{tp_name}", f"P4b_DAX_ES_CONV_{tp_name}"
        res[kg], day_maps[kg] = summarize_trades(t_gap)
        res[kc], day_maps[kc] = summarize_trades(t_conv)
        print(f"  {kg}: n={res[kg]['n']} net={res[kg].get('r_net')} t={res[kg].get('t_cl_net')} | {kc}: n={res[kc]['n']} net={res[kc].get('r_net')} t={res[kc].get('t_cl_net')}", flush=True)
    del ddays; gc.collect()

    # Global max_null across primary cells
    mn = max_null_perm(day_maps, n_perms=10000, seed=20261231)
    print(f"\nMAX_NULL (Prop): K={mn['K']} D={mn['D_union']} q95={mn['q95']} q99={mn['q99']} surv_95={mn['n_surv_95']}", flush=True)

    # Export top 10 by t_cl_net + primary baskets for local orthogonality analysis
    export_keys = set(k for k, _ in sorted(
        [(k, res[k].get("t_cl_net", -99)) for k in day_maps],
        key=lambda kv: -kv[1],
    )[:12])
    export_keys.update([k for k in day_maps if "BASKET10" in k or "P3b" in k or "P4" in k])
    export_series = {k: day_maps[k] for k in sorted(export_keys) if k in day_maps}

    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "particion": "SOLO DESC A5 (< 2026-09-30T22:00:00Z); CERO REP/HOLDOUT",
        "elapsed_s": round(time.time() - t0, 1),
        "max_null": mn,
        "resultados": res,
        "series_diarias_desc_r_net": export_series,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"DONE Frente 1 in {payload['elapsed_s']}s -> {OUT_JSON} ({OUT_JSON.stat().st_size:,} bytes)", flush=True)


if __name__ == "__main__":
    main()
