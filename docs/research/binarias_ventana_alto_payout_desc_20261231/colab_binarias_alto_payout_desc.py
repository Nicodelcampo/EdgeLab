#!/usr/bin/env python3
"""Colab DESC Study — Frente 2: Binarias en ventana de alto payout (08:00-17:00 UK, sin WMR 15:45-16:15 UK).

STRICTLY A5 DESC ONLY (< 2026-09-30T22:00:00Z). ZERO REP, ZERO HOLDOUT.
Reutiliza /content/shared_data descargado por Frente 1 (o descarga si falta).
Familias (h = 5m, 15m, mid settlement + penalización -0.25 bp EV_80_pen025):
  - B1_LDN_OPEN_STOPRUN_FADE (08:00-08:45 UK, falsa ruptura del rango asiático 00:00-07:59 UK)
  - B2_US_MACRO_POST_SPIKE (08:30 NY y 10:00 NY en fechas exactas us_market_events_calendar_2006_2026.parquet)
  - B3_NYSE_OPEN_FX_SPILLOVER (09:30->09:45 NY, entrada 09:46 NY)
  - B4_OVERLAP_EXHAUSTION_FADE (09:00-15:30 UK, sin noticias ni WMR: B4a racha 5 velas >p90, B4b z>2.5)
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
OUT_JSON = Path("/content/binarias_alto_payout_desc.json")

HOLDOUT_PRIMERA_SESION_INT = 20261001
HOLDOUT_APERTURA_UTC_NS = 1_790_805_600_000_000_000
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

UK_TZ = ZoneInfo("Europe/London")
NY_TZ = ZoneInfo("America/New_York")

FX_10 = ["EURUSD", "GBPUSD", "USDJPY", "EURJPY", "GBPJPY", "EURGBP", "AUDUSD", "AUDJPY", "USDCAD", "USDCHF"]
MAJORS_4 = {"EURUSD", "GBPUSD", "USDJPY", "USDCAD"}
JPY_4 = {"USDJPY", "EURJPY", "GBPJPY", "AUDJPY"}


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


def load_us_events_map(fp: Path) -> tuple[set[int], set[int], dict[str, Any]]:
    """Dynamically inspects us_market_events_calendar_2006_2026.parquet and extracts
    DESC dates with 08:30 NY and 10:00 NY scheduled releases."""
    df = pd.read_parquet(fp)
    info: dict[str, Any] = {
        "rows": int(len(df)),
        "columns": list(df.columns),
        "sample": df.head(5).astype(str).to_dict(orient="records"),
    }
    print(f"  [EVENTS] rows={len(df)} cols={list(df.columns)}", flush=True)
    print(f"  [EVENTS] sample={info['sample'][:2]}", flush=True)

    d_0830: set[int] = set()
    d_1000: set[int] = set()
    cols = {c.lower(): c for c in df.columns}
    # Try timestamp columns first
    ts_col = None
    for cand in ("datetime_utc", "timestamp_utc", "ts_utc", "time_utc", "datetime", "timestamp", "event_time_utc"):
        if cand in cols:
            ts_col = cols[cand]; break
    if ts_col is not None:
        t = pd.to_datetime(df[ts_col], utc=True, errors="coerce")
        valid = t.notna()
        t_ny = t[valid].dt.tz_convert(NY_TZ)
        ymd = (t_ny.dt.year * 10000 + t_ny.dt.month * 100 + t_ny.dt.day).to_numpy(np.int64)
        hm = (t_ny.dt.hour * 100 + t_ny.dt.minute).to_numpy(np.int32)
        for d, h in zip(ymd, hm):
            if d >= HOLDOUT_PRIMERA_SESION_INT:
                continue
            if 825 <= h <= 835: d_0830.add(int(d))
            if 955 <= h <= 1005: d_1000.add(int(d))
    else:
        # Fallback: date column + time column (or event type heuristics)
        date_col = cols.get("date") or cols.get("session_date") or cols.get("day") or df.columns[0]
        time_col = cols.get("time_ny") or cols.get("time_et") or cols.get("time") or cols.get("hour_et")
        dt_ser = pd.to_datetime(df[date_col], errors="coerce")
        if time_col is not None:
            tstr = df[time_col].astype(str)
            for dd, ts in zip(dt_ser, tstr):
                if pd.isna(dd): continue
                y_i = int(dd.strftime("%Y%m%d"))
                if y_i >= HOLDOUT_PRIMERA_SESION_INT: continue
                if "08:30" in ts or "8:30" in ts: d_0830.add(y_i)
                if "10:00" in ts: d_1000.add(y_i)
        else:
            # Known US 08:30 releases (NFP, CPI, PPI, Retail, GDP, Claims) vs 10:00 (ISM, JOLTS, ConsConf)
            txt_cols = [c for c in df.columns if df[c].dtype == object or str(df[c].dtype) == "string"]
            for idx, dd in enumerate(dt_ser):
                if pd.isna(dd): continue
                y_i = int(dd.strftime("%Y%m%d"))
                if y_i >= HOLDOUT_PRIMERA_SESION_INT: continue
                txt = " ".join(str(df.iloc[idx][c]) for c in txt_cols).lower()
                if any(k in txt for k in ("nfp", "payroll", "cpi", "ppi", "retail", "gdp", "pce", "jobless", "claims", "durable")):
                    d_0830.add(y_i)
                if any(k in txt for k in ("ism", "jolts", "confidence", "michigan", "new home", "existing home", "factory")):
                    d_1000.add(y_i)

    info["matched_0830_pre_hd"] = len(d_0830)
    info["matched_1000_pre_hd"] = len(d_1000)
    print(f"  [EVENTS] matched 08:30 NY={len(d_0830)}, 10:00 NY={len(d_1000)}", flush=True)
    return d_0830, d_1000, info


def one_sided_p(t_val: float) -> float:
    return 0.5 * math.erfc(t_val / math.sqrt(2.0))


def _tstat(x: np.ndarray) -> float:
    if len(x) < 5:
        return 0.0
    s = float(np.std(x, ddof=1))
    return float(np.mean(x) / (s / math.sqrt(len(x)))) if s > 0 else 0.0


def summarize_binary(trades: list[dict[str, Any]]) -> tuple[dict[str, Any], dict[int, float]]:
    """trades items: {ymd, ret_bps (signed in trade direction, mid-to-mid), spr_bps}."""
    if not trades:
        return {"n": 0}, {}
    n = len(trades)
    rets = np.array([t["ret_bps"] for t in trades], np.float64)
    sprs = np.array([t["spr_bps"] for t in trades], np.float64)
    ymd = np.array([t["ymd"] for t in trades], np.int64)
    yrs = ymd // 10000

    wins = int((rets > 0).sum())
    losses = int((rets < 0).sum())
    ties = int((rets == 0).sum())
    ev75 = np.where(rets > 0, 75.0, np.where(rets < 0, -100.0, 0.0))
    ev80 = np.where(rets > 0, 80.0, np.where(rets < 0, -100.0, 0.0))
    ev85 = np.where(rets > 0, 85.0, np.where(rets < 0, -100.0, 0.0))
    ev90 = np.where(rets > 0, 90.0, np.where(rets < 0, -100.0, 0.0))
    # Conservative -0.25 bp strike penalty
    r_pen = rets - 0.25
    ev80_pen = np.where(r_pen > 0, 80.0, np.where(r_pen < 0, -100.0, 0.0))

    by_day_ev80: dict[int, list[float]] = defaultdict(list)
    by_day_ev90: dict[int, list[float]] = defaultdict(list)
    for d, e8, e9 in zip(ymd, ev80, ev90):
        by_day_ev80[int(d)].append(float(e8))
        by_day_ev90[int(d)].append(float(e9))
    d80 = {k: float(np.mean(v)) for k, v in by_day_ev80.items()}
    d90 = np.array([np.mean(v) for v in by_day_ev90.values()], np.float64)
    t80 = _tstat(np.array(list(d80.values()), np.float64))
    t90 = _tstat(d90)

    ea = ev80[yrs <= 2021]
    la = ev80[yrs >= 2022]
    ev = ev80[yrs % 2 == 0]
    od = ev80[yrs % 2 == 1]
    uy = sorted(set(int(y) for y in yrs))
    est_m = max(1.0, sum(5.0 if yy == 2026 else 7.0 for yy in range(min(uy), max(uy) + 1)))

    return {
        "n": n,
        "n_days": len(d80),
        "ops_mes_est": round(n / est_m, 2),
        "wins": wins, "losses": losses, "ties": ties,
        "wr_pct": round(100.0 * wins / n, 2),
        "tie_pct": round(100.0 * ties / n, 2),
        "p_be_ref_pct": round(100.0 * losses / wins, 2) if wins > 0 else 999.0,
        "p_be_lose_tie_pct": round(100.0 * (losses + ties) / wins, 2) if wins > 0 else 999.0,
        "ev75": round(float(ev75.mean()), 2),
        "ev80": round(float(ev80.mean()), 2),
        "ev85": round(float(ev85.mean()), 2),
        "ev90": round(float(ev90.mean()), 2),
        "ev80_pen025": round(float(ev80_pen.mean()), 2),
        "t_cl_ev80": round(t80, 3),
        "p_cl_ev80": round(one_sided_p(t80), 5),
        "t_cl_ev90": round(t90, 3),
        "ev80_ea": round(float(ea.mean()), 2) if len(ea) else None,
        "ev80_la": round(float(la.mean()), 2) if len(la) else None,
        "ev80_ev": round(float(ev.mean()), 2) if len(ev) else None,
        "ev80_od": round(float(od.mean()), 2) if len(od) else None,
        "raw_bps": round(float((rets - sprs).mean()), 3),
        "spr_bps": round(float(sprs.mean()), 3),
    }, {k: round(v, 4) for k, v in sorted(d80.items())}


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


def load_fx_pair(sym: str) -> pd.DataFrame:
    if sym == "USDJPY":
        fps = [
            dl_file("nicolasbuttaro/edgelab-dukascopy-usdjpy-2016-2022", "USDJPY_m1.parquet", "usdjpy_1622"),
            dl_file("nicolasbuttaro/edgelab-dukascopy-m1-20261222", "USDJPY_m1.parquet", "m1_20261222"),
        ]
    else:
        fps = [dl_file("nicolasbuttaro/edgelab-dukascopy-m1-20261222", f"{sym}_m1_jforex.parquet", "m1_20261222")]
    dfs = []
    for fp in fps:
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
            "mo": 0.5 * (df[cols["bid_open"]].to_numpy(np.float64)[ok] + df[cols["ask_open"]].to_numpy(np.float64)[ok]),
            "mh": 0.5 * (df[cols["bid_high"]].to_numpy(np.float64)[ok] + df[cols["ask_high"]].to_numpy(np.float64)[ok]),
            "ml": 0.5 * (df[cols["bid_low"]].to_numpy(np.float64)[ok] + df[cols["ask_low"]].to_numpy(np.float64)[ok]),
            "mc": 0.5 * (df[cols["bid_close"]].to_numpy(np.float64)[ok] + df[cols["ask_close"]].to_numpy(np.float64)[ok]),
            "spr": df[cols["ask_close"]].to_numpy(np.float64)[ok] - df[cols["bid_close"]].to_numpy(np.float64)[ok],
        })
        dfs.append(part)
    full = pd.concat(dfs, ignore_index=True) if len(dfs) > 1 else dfs[0]
    full = full[(full["mc"] > 0) & (full["spr"] >= 0)].drop_duplicates("ns").sort_values("ns").reset_index(drop=True)
    dt_idx = pd.to_datetime(full["ns"].to_numpy(np.int64), utc=True)
    keep = (dt_idx.dayofweek < 5)
    full = full.loc[keep].reset_index(drop=True)
    dt_idx = dt_idx[keep]
    uk = dt_idx.tz_convert(UK_TZ)
    ny = dt_idx.tz_convert(NY_TZ)
    full["uk_ymd"] = (uk.year * 10000 + uk.month * 100 + uk.day).to_numpy(np.int64)
    full["uk_min"] = (uk.hour * 60 + uk.minute).to_numpy(np.int32)
    full["ny_ymd"] = (ny.year * 10000 + ny.month * 100 + ny.day).to_numpy(np.int64)
    full["ny_min"] = (ny.hour * 60 + ny.minute).to_numpy(np.int32)
    # Strict DESC filter applied at trade emission (keep full pre-HD history ONLY for causal rolling stats? No: filter to DESC!)
    full["is_desc"] = np.array([a5_bloque(int(x)) == "DESC" for x in full["uk_ymd"].to_numpy()], dtype=bool)
    full = full.loc[full["is_desc"]].reset_index(drop=True)
    print(f"  [FX {sym}] DESC M1 rows={len(full):,}", flush=True)
    return full


def _pair_trade_by_idx(mc: np.ndarray, spr: np.ndarray, ymd: np.ndarray, idx_map_t: np.ndarray, i_ent: int, h_min: int, side: int) -> dict[str, Any] | None:
    """Finds bar at exact offset +h_min minutes (tolerance <= 1 min)."""
    if i_ent >= len(mc) or i_ent < 0:
        return None
    t_ent = int(idx_map_t[i_ent])
    t_ex = t_ent + h_min * 60_000_000_000
    j = int(np.searchsorted(idx_map_t, t_ex))
    if j >= len(mc) or abs(int(idx_map_t[j]) - t_ex) > 60_000_000_000:
        return None
    p0, p1 = float(mc[i_ent]), float(mc[j])
    ret_bps = side * 10000.0 * (p1 / p0 - 1.0)
    spr_bps = 10000.0 * float(spr[i_ent]) / p0
    return {"ymd": int(ymd[i_ent]), "ret_bps": ret_bps, "spr_bps": spr_bps}


def main() -> None:
    t0 = time.time()
    print("=== FRENTE 2: Binarias Ventana Alto Payout (08:00-17:00 UK, sin WMR) ===", flush=True)
    ev_fp = dl_file("nicolasbuttaro/edgelab-nt8-m1-futuros", "us_market_events_calendar_2006_2026.parquet", "nt8_fut")
    d_0830, d_1000, ev_info = load_us_events_map(ev_fp)

    # Accumulators for baskets & sub-baskets
    buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for sym in FX_10:
        df = load_fx_pair(sym)
        ns = df["ns"].to_numpy(np.int64)
        mo = df["mo"].to_numpy(np.float64)
        mh = df["mh"].to_numpy(np.float64)
        ml = df["ml"].to_numpy(np.float64)
        mc = df["mc"].to_numpy(np.float64)
        spr = df["spr"].to_numpy(np.float64)
        uk_ymd = df["uk_ymd"].to_numpy(np.int64)
        uk_min = df["uk_min"].to_numpy(np.int32)
        ny_ymd = df["ny_ymd"].to_numpy(np.int64)
        ny_min = df["ny_min"].to_numpy(np.int32)
        in_maj = sym in MAJORS_4
        in_jpy = sym in JPY_4

        # --- Group by UK day for B1 (LDN open stop-run) & B4 (overlap exhaustion) ---
        cuts = np.flatnonzero(np.diff(uk_ymd)) + 1
        starts, ends = np.r_[0, cuts], np.r_[cuts, len(uk_ymd)]

        # Precompute 5m & 15m rolling returns inside each day for B4 (strictly causal)
        # Collect daily event triggers for B2 and B3 with causal shift(1) rolling thresholds
        ny_cuts = np.flatnonzero(np.diff(ny_ymd)) + 1
        ny_s, ny_e = np.r_[0, ny_cuts], np.r_[ny_cuts, len(ny_ymd)]

        # B1: LDN open stop-run (08:00-08:45 UK) vs placebo (12:00-12:45 UK)
        for s, e in zip(starts, ends):
            ms = uk_min[s:e]
            asia_m = ms < 480
            if int(asia_m.sum()) < 240:
                continue
            hi_a = float(mh[s:e][asia_m].max())
            lo_a = float(ml[s:e][asia_m].min())
            if not (hi_a > lo_a):
                continue
            # Scan 08:00-08:45 UK (480..525)
            for tag, w0, w1 in [("B1_LDN", 480, 525), ("PLC_B1_12UK", 720, 765)]:
                wi = np.flatnonzero((ms >= w0) & (ms <= w1))
                for off in wi:
                    gi = s + int(off)
                    if mh[gi] > hi_a and mc[gi] < hi_a:
                        sd_fade = -1
                    elif ml[gi] < lo_a and mc[gi] > lo_a:
                        sd_fade = 1
                    else:
                        continue
                    for h in (5, 15):
                        tf = _pair_trade_by_idx(mc, spr, uk_ymd, ns, gi, h, sd_fade)
                        tc = _pair_trade_by_idx(mc, spr, uk_ymd, ns, gi, h, -sd_fade)
                        if tf:
                            buckets[f"{tag}_FADE_H{h}_ALL10"].append(tf)
                            if in_maj: buckets[f"{tag}_FADE_H{h}_MAJ4"].append(tf)
                            if in_jpy: buckets[f"{tag}_FADE_H{h}_JPY4"].append(tf)
                        if tc:
                            buckets[f"{tag}_CONT_H{h}_ALL10"].append(tc)
                    break

        # B2 (US Macro 08:30 & 10:00 NY) & B3 (NYSE 09:30->09:45 NY) + placebo 11:30 NY
        b2_rows, b3_rows = [], []
        for s, e in zip(ny_s, ny_e):
            d = int(ny_ymd[s])
            ms = ny_min[s:e]

            def _idx_at(t_m: int) -> int | None:
                ii = int(np.searchsorted(ms, t_m))
                if ii < len(ms) and abs(int(ms[ii]) - t_m) <= 1:
                    return s + ii
                return None

            # B2 08:30 NY (510) and 10:00 NY (600)
            for ev_lbl, t0_m, ev_set in [("0830", 510, d_0830), ("1000", 600, d_1000)]:
                i0, i2, i5 = _idx_at(t0_m - 1), _idx_at(t0_m + 2), _idx_at(t0_m + 5)
                if i0 is not None and i2 is not None and i5 is not None:
                    b2_rows.append({
                        "d": d, "ev": ev_lbl, "is_ev": d in ev_set,
                        "r2": mc[i2] / mc[i0] - 1.0, "i2": i2,
                        "r5": mc[i5] / mc[i0] - 1.0, "i5": i5,
                    })
            # B3 09:30->09:45 NY (570->585, enter 586) & placebo 11:30->11:45 (690->705, enter 706)
            j0, j1, jent = _idx_at(570), _idx_at(585), _idx_at(586)
            p0, p1, pent = _idx_at(690), _idx_at(705), _idx_at(706)
            if j0 is not None and j1 is not None and jent is not None:
                b3_rows.append({
                    "d": d, "r": mc[j1] / mc[j0] - 1.0, "i": jent,
                    "r_p": (mc[p1] / mc[p0] - 1.0) if (p0 and p1 and pent) else np.nan,
                    "ip": pent if (p0 and p1 and pent) else -1,
                })

        # Evaluate B2 with causal p75
        if b2_rows:
            b2df = pd.DataFrame(b2_rows)
            for ev_lbl in ("0830", "1000"):
                sub = b2df[b2df["ev"] == ev_lbl].copy().reset_index(drop=True)
                sub["q75_2"] = sub["r2"].abs().shift(1).rolling(60, min_periods=20).quantile(0.75)
                sub["q75_5"] = sub["r5"].abs().shift(1).rolling(60, min_periods=20).quantile(0.75)
                for row in sub.itertuples():
                    for lag, r_val, q_val, i_ent in [("L2", row.r2, row.q75_2, int(row.i2)), ("L5", row.r5, row.q75_5, int(row.i5))]:
                        if not (np.isfinite(q_val) and abs(r_val) > q_val):
                            continue
                        sd = 1 if r_val > 0 else -1
                        pref = f"B2_{ev_lbl}_{lag}" if row.is_ev else f"PLC_B2_NOEV_{ev_lbl}_{lag}"
                        for h in (5, 15):
                            tf = _pair_trade_by_idx(mc, spr, ny_ymd, ns, i_ent, h, -sd)
                            tc = _pair_trade_by_idx(mc, spr, ny_ymd, ns, i_ent, h, sd)
                            if tf: buckets[f"{pref}_FADE_H{h}_ALL10"].append(tf)
                            if tc: buckets[f"{pref}_CONT_H{h}_ALL10"].append(tc)

        # Evaluate B3 with causal p75
        if b3_rows:
            b3df = pd.DataFrame(b3_rows)
            b3df["q75"] = b3df["r"].abs().shift(1).rolling(60, min_periods=20).quantile(0.75)
            b3df["q75_p"] = b3df["r_p"].abs().shift(1).rolling(60, min_periods=20).quantile(0.75)
            for row in b3df.itertuples():
                if np.isfinite(row.q75):
                    sd = 1 if row.r > 0 else -1
                    strong = abs(row.r) > row.q75
                    for h in (5, 15):
                        tf = _pair_trade_by_idx(mc, spr, ny_ymd, ns, int(row.i), h, -sd)
                        tc = _pair_trade_by_idx(mc, spr, ny_ymd, ns, int(row.i), h, sd)
                        if strong:
                            if tf:
                                buckets[f"B3_NYSE_FADE_H{h}_ALL10"].append(tf)
                                if in_jpy: buckets[f"B3_NYSE_FADE_H{h}_JPY4"].append(tf)
                                if in_maj: buckets[f"B3_NYSE_FADE_H{h}_MAJ4"].append(tf)
                            if tc:
                                buckets[f"B3_NYSE_CONT_H{h}_ALL10"].append(tc)
                                if in_jpy: buckets[f"B3_NYSE_CONT_H{h}_JPY4"].append(tc)
                        else:
                            if tf: buckets[f"CTRL_B3_WEAK_FADE_H{h}_ALL10"].append(tf)
                if np.isfinite(row.q75_p) and np.isfinite(row.r_p) and abs(row.r_p) > row.q75_p and int(row.ip) >= 0:
                    sdp = 1 if row.r_p > 0 else -1
                    for h in (5, 15):
                        tfp = _pair_trade_by_idx(mc, spr, ny_ymd, ns, int(row.ip), h, -sdp)
                        if tfp: buckets[f"PLC_B3_1130NY_FADE_H{h}_ALL10"].append(tfp)

        # B4: Overlap Exhaustion Fade (09:00-15:30 UK, excl. 08:30/10:00 NY +-15m and WMR 15:45-16:15 UK)
        ret1 = np.zeros(len(mc), np.float64)
        ret1[1:] = mc[1:] / mc[:-1] - 1.0
        ret5 = pd.Series(mc).pct_change(5)
        ret15 = pd.Series(mc).pct_change(15)
        # Strictly causal rolling thresholds (~30 trading days of M1 ~ 30000 bars? Use 10000 M1 bars ~ 7 trading days shift(1))
        # Better: rolling over valid overlap bars with shift(1), window 20000 bars (~14d)
        in_ov = (uk_min >= 540) & (uk_min <= 930) & (~((ny_min >= 495) & (ny_min <= 525))) & (~((ny_min >= 585) & (ny_min <= 615)))
        q90_5 = ret5.abs().shift(1).rolling(20000, min_periods=5000).quantile(0.90).to_numpy()
        sd_15 = ret15.shift(1).rolling(20000, min_periods=5000).std().to_numpy()
        r5_arr = ret5.to_numpy()
        r15_arr = ret15.to_numpy()
        # Consecutive 5 same-sign bars
        sgn = np.sign(ret1)
        last_b4a = -10000
        last_b4b = -10000
        for i in np.flatnonzero(in_ov):
            if i < 5:
                continue
            # B4a: 5 consecutive same-sign M1 bars & |ret5| > q90_5
            if i - last_b4a >= 60 and np.isfinite(q90_5[i]) and abs(r5_arr[i]) > q90_5[i]:
                s0 = sgn[i]
                if s0 != 0 and (sgn[i-4:i+1] == s0).all():
                    last_b4a = int(i)
                    for h in (5, 15):
                        tf = _pair_trade_by_idx(mc, spr, uk_ymd, ns, int(i), h, int(-s0))
                        if tf:
                            buckets[f"B4a_STRK5_FADE_H{h}_ALL10"].append(tf)
                            if in_maj: buckets[f"B4a_STRK5_FADE_H{h}_MAJ4"].append(tf)
                            if in_jpy: buckets[f"B4a_STRK5_FADE_H{h}_JPY4"].append(tf)
            # B4b: |ret15| > 2.5 * std_15
            if i - last_b4b >= 60 and np.isfinite(sd_15[i]) and sd_15[i] > 0 and abs(r15_arr[i]) > 2.5 * sd_15[i]:
                last_b4b = int(i)
                s15 = 1 if r15_arr[i] > 0 else -1
                for h in (5, 15):
                    tf = _pair_trade_by_idx(mc, spr, uk_ymd, ns, int(i), h, -s15)
                    if tf:
                        buckets[f"B4b_Z25_FADE_H{h}_ALL10"].append(tf)
                        if in_maj: buckets[f"B4b_Z25_FADE_H{h}_MAJ4"].append(tf)
                        if in_jpy: buckets[f"B4b_Z25_FADE_H{h}_JPY4"].append(tf)

        del df; gc.collect()

    # Summarize all cells & run max_null on primary (non-PLC, non-CTRL) cells
    res: dict[str, Any] = {}
    day_maps: dict[str, dict[int, float]] = {}
    for k in sorted(buckets):
        st, dm = summarize_binary(buckets[k])
        res[k] = st
        if not k.startswith("PLC_") and not k.startswith("CTRL_"):
            day_maps[k] = dm
    mn = max_null_perm(day_maps, n_perms=10000, seed=20261231)
    print(f"\nMAX_NULL (Binary EV80): K={mn['K']} D={mn['D_union']} q95={mn['q95']} q99={mn['q99']} surv_95={mn['n_surv_95']}", flush=True)
    for item in mn.get("surv_95", [])[:15]:
        ck = item["cell"]; r = res[ck]
        print(f"  SURV {ck}: n={r['n']} WR={r['wr_pct']}% EV80={r['ev80']:+.2f}% pen025={r['ev80_pen025']:+.2f}% t={r['t_cl_ev80']:+.2f} ea/la={r['ev80_ea']}/{r['ev80_la']}", flush=True)
    if not mn.get("surv_95"):
        top = sorted(day_maps.keys(), key=lambda k: -res[k].get("t_cl_ev80", -99))[:10]
        for ck in top:
            r = res[ck]
            print(f"  TOP {ck}: n={r['n']} WR={r['wr_pct']}% EV80={r['ev80']:+.2f}% pen025={r['ev80_pen025']:+.2f}% t={r['t_cl_ev80']:+.2f}", flush=True)

    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "particion": "SOLO DESC A5 (< 2026-09-30T22:00:00Z); CERO REP/HOLDOUT",
        "elapsed_s": round(time.time() - t0, 1),
        "events_info": ev_info,
        "max_null": mn,
        "resultados": res,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"DONE Frente 2 in {payload['elapsed_s']}s -> {OUT_JSON} ({OUT_JSON.stat().st_size:,} bytes)", flush=True)


if __name__ == "__main__":
    main()
