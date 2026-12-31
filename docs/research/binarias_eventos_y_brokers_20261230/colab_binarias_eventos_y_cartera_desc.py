#!/usr/bin/env python3
"""Colab CPU High-RAM — Institutional Events, CME 5-60m Order Flow, and Binary vs Linear Comparator.

STRICTLY DESC A5 (< 2026-10-01, cutoff 2026-09-30T22:00:00Z). Zero REP, zero HOLDOUT.

Blocks:
  A. Gotobi 00:55 UTC spillover across Yen crosses (USDJPY, EURJPY, GBPJPY, AUDJPY; M1).
  B. London 16:00 UK fix conditioned on End-of-Month (EOM/EOQ) & relative equity performance
     (EURUSD vs EUSIDXEUR, GBPUSD vs GBRIDXGBP, USDJPY vs JPNIDXJPY; vs USA500IDXUSD).
  C. Real CME Order Flow 60s (NQ, ES, GC, 6E, 6B, 6J; 2025-07..2026-09 DESC, 5-60m, lat=1m).
  D. Binary vs Linear comparator + deduplicated portfolio (1h-1D high-WR rules, DESC).
"""
from __future__ import annotations

import gc
import hashlib
import json
import subprocess
import time
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

OUT_JSON = Path("/content/colab_binarias_eventos_y_cartera_desc_20261230.json")
DATA_DIR = Path("/content/bin_ev_data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

HOLDOUT_UTC = pd.Timestamp("2026-09-30T22:00:00Z")
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

M1_SLUG = "nicolasbuttaro/edgelab-dukascopy-m1-20261222"
M1_FILES = {
    "USDJPY": "USDJPY_m1.parquet",
    "EURJPY": "EURJPY_m1_jforex.parquet",
    "GBPJPY": "GBPJPY_m1_jforex.parquet",
    "AUDJPY": "AUDJPY_m1_jforex.parquet",
    "EURUSD": "EURUSD_m1_jforex.parquet",
    "GBPUSD": "GBPUSD_m1_jforex.parquet",
    "USA500": "USA500IDXUSD_m1_jforex.parquet",
    "EUS50": "EUSIDXEUR_m1_jforex.parquet",
    "GBR100": "GBRIDXGBP_m1.parquet",
    "JPN225": "JPNIDXJPY_m1.parquet",
    "USTBOND": "USTBONDTRUSD_m1_jforex.parquet",
}
VOL_SLUG = "nicolasbuttaro/edgelab-cboe-vol-11-diario-20261228"
VOL_FILE = "cboe_11_volatility_daily_dev_ext2006.parquet"
FLOW_SLUG = "nicolasbuttaro/edgelab-flujo-60s-20261226"
FLOW_SYMS = ("NQ", "ES", "GC", "6E", "6B", "6J")


def a5_meses(anio: int) -> dict[int, str]:
    if anio not in _A5_CACHE:
        sem = int.from_bytes(
            hashlib.sha256(f"{A5_SEMILLA}:{int(anio)}".encode()).digest()[:8], "little"
        )
        perm = np.random.default_rng(sem).permutation(np.arange(1, 13))
        out, i = {}, 0
        for nombre, k in A5_REPARTO:
            for m in perm[i:i + k]:
                out[int(m)] = nombre
            i += k
        _A5_CACHE[anio] = out
    return _A5_CACHE[anio]


def is_desc_ymd(ymd: int) -> bool:
    if ymd >= 20261001 or ymd < 20060101:
        return False
    return a5_meses(ymd // 10000)[(ymd // 100) % 100] == "DESC"


def is_gotobi_tokyo(ts: pd.Timestamp) -> bool:
    if ts.weekday() >= 5:
        return False
    y, m, d = ts.year, ts.month, ts.day
    next_m = pd.Timestamp(y + (1 if m == 12 else 0), 1 if m == 12 else m + 1, 1)
    last_d = (next_m - pd.Timedelta(days=1)).day
    gd = set()
    for td in (5, 10, 15, 20, 25, last_d):
        dt = pd.Timestamp(y, m, td)
        if dt.weekday() == 5:
            dt -= pd.Timedelta(days=1)
        elif dt.weekday() == 6:
            dt -= pd.Timedelta(days=2)
        if dt.month == m:
            gd.add(dt.day)
    return d in gd


def download_file(slug: str, fname: str, subdir: str) -> Path:
    d = DATA_DIR / subdir
    d.mkdir(parents=True, exist_ok=True)
    target = d / fname
    if not target.exists():
        print(f"  DL {slug} :: {fname}", flush=True)
        subprocess.run(
            ["kaggle", "datasets", "download", "-d", slug, "-f", fname, "-p", str(d), "--force"],
            check=True,
        )
        zf = d / f"{fname}.zip"
        if zf.exists():
            with zipfile.ZipFile(zf, "r") as z:
                z.extractall(d)
            zf.unlink()
    assert target.exists(), f"Missing {target}"
    return target


def normalize_ts_series(df: pd.DataFrame) -> pd.DatetimeIndex:
    if isinstance(df.index, pd.DatetimeIndex):
        idx = df.index
        return idx.tz_localize("UTC") if idx.tz is None else idx.tz_convert("UTC")
    cand = ["bucket_utc_ns", "time_utc", "ts_utc", "datetime_utc", "datetime", "timestamp", "ts", "time", "date", "time_utc_ns", "ts_ns"]
    cols_lower = {c.lower(): c for c in df.columns}
    col = None
    for k in cand:
        if k in cols_lower:
            col = cols_lower[k]
            break
    if col is None:
        raise ValueError(f"No timestamp column found in {list(df.columns)}")
    s = df[col]
    if pd.api.types.is_datetime64_any_dtype(s):
        idx = pd.DatetimeIndex(s)
        return idx.tz_localize("UTC") if idx.tz is None else idx.tz_convert("UTC")
    if pd.api.types.is_numeric_dtype(s):
        mx = float(s.dropna().max()) if len(s.dropna()) else 0.0
        unit = "ns" if mx > 1e16 else ("us" if mx > 1e13 else ("ms" if mx > 1e10 else "s"))
        return pd.to_datetime(s, unit=unit, utc=True)
    return pd.to_datetime(s, utc=True)


def load_m1_close_ohlc(path: Path, tag: str) -> pd.DataFrame:
    df = pd.read_parquet(path)
    idx = normalize_ts_series(df)
    cols = {c.lower(): c for c in df.columns}
    print(f"  [M1 {tag}] rows={len(df)} cols={list(df.columns)[:12]}", flush=True)

    def _pick(*names):
        for n in names:
            if n in cols:
                return df[cols[n]].to_numpy(dtype=np.float64, copy=False)
        return None

    o = _pick("open", "o", "mid_open", "bid_open")
    h = _pick("high", "h", "mid_high", "bid_high")
    l = _pick("low", "l", "mid_low", "bid_low")
    c = _pick("close", "c", "mid_close", "bid_close")
    if c is None:
        # Handle bid/ask pair if present
        bo, ao = _pick("bid_open"), _pick("ask_open")
        bc, ac = _pick("bid_close"), _pick("ask_close")
        bh, ah = _pick("bid_high"), _pick("ask_high")
        bl, al = _pick("bid_low"), _pick("ask_low")
        if bc is not None and ac is not None:
            c = 0.5 * (bc + ac)
            o = 0.5 * (bo + ao) if (bo is not None and ao is not None) else c
            h = 0.5 * (bh + ah) if (bh is not None and ah is not None) else c
            l = 0.5 * (bl + al) if (bl is not None and al is not None) else c
        else:
            raise ValueError(f"No close column in {tag}: {list(df.columns)}")
    if o is None:
        o = c
    if h is None:
        h = np.maximum(o, c)
    if l is None:
        l = np.minimum(o, c)

    spr_bps = None
    bc, ac = _pick("bid_close"), _pick("ask_close")
    if bc is not None and ac is not None:
        spr_bps = np.where(c > 0, (ac - bc) / c * 1e4, np.nan)
    elif "spread_bps" in cols:
        spr_bps = df[cols["spread_bps"]].to_numpy(dtype=np.float64, copy=False)
    elif "spread" in cols:
        sp = df[cols["spread"]].to_numpy(dtype=np.float64, copy=False)
        spr_bps = np.where(c > 0, sp / c * 1e4, np.nan)

    out = pd.DataFrame({"open": o, "high": h, "low": l, "close": c}, index=idx)
    if spr_bps is not None:
        out["spr_bps"] = spr_bps
    out = out.loc[out.index < HOLDOUT_UTC]
    out = out[~out.index.duplicated(keep="last")].sort_index()
    print(f"    -> trimmed <2026-09-30T22Z: rows={len(out)} ({out.index.min()} .. {out.index.max()})", flush=True)
    return out


def summarize_trades(events: list[dict], split_year: int = 2017) -> dict | None:
    """K85-safe per-operation summary clustered by session date."""
    if len(events) < 15:
        return None
    df = pd.DataFrame(events)
    df["ymd"] = df["ymd"].astype(np.int32)
    df["ret_bps"] = df["ret_bps"].astype(np.float64)
    df["win"] = np.where(df["ret_bps"] > 0, 1, np.where(df["ret_bps"] < 0, -1, 0)).astype(np.int8)

    def _stats(sub: pd.DataFrame) -> dict | None:
        N = len(sub)
        if N == 0:
            return None
        w_s = (sub["win"] == 1).astype(np.float64)
        l_s = (sub["win"] == -1).astype(np.float64)
        t_s = (sub["win"] == 0).astype(np.float64)
        W, L, T = float(w_s.sum()), float(l_s.sum()), float(t_s.sum())
        dec = W + L
        wr = W / dec if dec > 0 else float("nan")
        tie = T / N

        # Cluster by session date (K85)
        grp = sub.assign(w=w_s, l=l_s, t=t_s, n=1.0).groupby("ymd", sort=False)
        gw = grp["w"].sum().to_numpy()
        gl = grp["l"].sum().to_numpy()
        gn = grp["n"].sum().to_numpy()
        gr = grp["ret_bps"].sum().to_numpy()

        mean_bps = float(gr.sum() / N)
        se_bps = float(np.sqrt(np.sum((gr - mean_bps * gn) ** 2)) / N)
        t_bps = mean_bps / se_bps if se_bps > 0 else float("nan")

        evs = {}
        ts = {}
        for p_int in (75, 80, 85, 90):
            p = p_int / 100.0
            x = p * gw - gl
            ev = float(x.sum() / N)
            se = float(np.sqrt(np.sum((x - ev * gn) ** 2)) / N)
            evs[f"ev_{p_int}"] = round(ev, 5)
            ts[f"t_{p_int}"] = round(ev / se, 3) if se > 0 else None

        pbe = (L / W) if W > 0 else float("nan")
        return {
            "n": int(N),
            "days": int(len(gn)),
            "mean_bps": round(mean_bps, 3),
            "t_bps": round(t_bps, 3),
            "wr_ex_tie": round(wr, 5),
            "tie_rate": round(tie, 5),
            "payout_be": round(pbe, 4),
            **evs,
            **ts,
        }

    all_s = _stats(df)
    if all_s is None:
        return None
    m_even = ((df["ymd"] // 100) % 100) % 2 == 0
    m_early = (df["ymd"] // 10000) < split_year
    ev_m = _stats(df[m_even])
    od_m = _stats(df[~m_even])
    ea_m = _stats(df[m_early])
    la_m = _stats(df[~m_early])
    all_s.update({
        "ev90_even_m": ev_m["ev_90"] if ev_m else None,
        "ev90_odd_m": od_m["ev_90"] if od_m else None,
        "ev90_early": ea_m["ev_90"] if ea_m else None,
        "ev90_late": la_m["ev_90"] if la_m else None,
        "bps_even_m": ev_m["mean_bps"] if ev_m else None,
        "bps_odd_m": od_m["mean_bps"] if od_m else None,
        "bps_early": ea_m["mean_bps"] if ea_m else None,
        "bps_late": la_m["mean_bps"] if la_m else None,
    })
    return all_s


def block_a_gotobi_crosses(m1: dict[str, pd.DataFrame]) -> list[dict]:
    print("\n[BLOCK A] Gotobi 00:55 UTC spillover across Yen crosses (M1 DESC)...", flush=True)
    out = []
    # Typical spot spread RT assumption (bps) only for linear net reference (not applied to binary WR)
    est_spr_bps = {"USDJPY": 0.48, "EURJPY": 0.90, "GBPJPY": 1.30, "AUDJPY": 1.00}
    for sym in ("USDJPY", "EURJPY", "GBPJPY", "AUDJPY"):
        df = m1[sym]
        c = df["close"]
        # Filter to exact minutes 00:40..07:05 UTC to build fast lookup
        sub = c[(c.index.hour <= 7)]
        dates = sub.index.normalize()
        hm = sub.index.hour * 60 + sub.index.minute
        px_map: dict[int, dict[int, float]] = defaultdict(dict)
        for d_ts, m_i, val in zip(dates, hm, sub.to_numpy()):
            if np.isfinite(val) and val > 0:
                px_map[d_ts.year * 10000 + d_ts.month * 100 + d_ts.day][int(m_i)] = float(val)

        buckets: dict[tuple[str, str], list[dict]] = defaultdict(list)
        for ymd, mdict in sorted(px_map.items()):
            if not is_desc_ymd(ymd):
                continue
            ts = pd.Timestamp(ymd // 10000, (ymd // 100) % 100, ymd % 100, tz="UTC")
            if ts.weekday() >= 5:
                continue
            tag = "GOTOBI" if is_gotobi_tokyo(ts) else "NON_GOTOBI"
            # Pre-fix LONG: enter 00:41 (lat=1m after 00:40) -> exit 00:55
            if 41 in mdict and 55 in mdict:
                r = (mdict[55] - mdict[41]) / mdict[41] * 1e4
                buckets[(tag, "PRE_0041_0055_LONG")].append({"ymd": ymd, "ret_bps": r})
            # Post-fix SHORT: enter 00:56 (lat=1m after 00:55) -> +5, +15, +30, +60, 07:00 UTC
            if 56 in mdict:
                p0 = mdict[56]
                for lbl, exit_m in (
                    ("POST_5m", 61),
                    ("POST_15m", 71),
                    ("POST_30m", 86),
                    ("POST_60m", 116),
                    ("POST_TO_0700", 420),
                ):
                    if exit_m in mdict:
                        r = -(mdict[exit_m] - p0) / p0 * 1e4
                        buckets[(tag, lbl)].append({"ymd": ymd, "ret_bps": r})

        for (tag, lbl), evs in sorted(buckets.items()):
            s = summarize_trades(evs, split_year=2018 if sym != "USDJPY" else 2021)
            if s is not None:
                s["net_est_bps"] = round(s["mean_bps"] - est_spr_bps[sym], 3)
                out.append({"simbolo": sym, "dia": tag, "ventana": lbl, "spr_est_bps": est_spr_bps[sym], **s})
    print(f"  [BLOCK A DONE] {len(out)} rows", flush=True)
    return out


def _daily_london_close_series(df: pd.DataFrame) -> pd.Series:
    """Return daily close at 16:00 Europe/London (or nearest prior bar within 15m)."""
    loc = df["close"].tz_convert("Europe/London")
    # Pick bar <= 16:00 each date (prefer 15:45..16:00)
    mask = (loc.index.hour == 15) & (loc.index.minute >= 45) | ((loc.index.hour == 16) & (loc.index.minute == 0))
    sub = loc[mask]
    return sub.groupby(sub.index.normalize()).last()


def block_b_london_eom(m1: dict[str, pd.DataFrame]) -> list[dict]:
    print("\n[BLOCK B] London 16:00 UK Fix — EOM/EOQ equity rebalancing (M1 DESC)...", flush=True)
    # Build daily index closes (US500 vs EU/UK/JP)
    idx_close = {}
    for k in ("USA500", "EUS50", "GBR100", "JPN225"):
        s = m1[k]["close"]
        # Regular day close in UTC date
        d = s.groupby(s.index.tz_convert("UTC").normalize()).last()
        idx_close[k] = d

    # Compute month-to-date equity return relative to prior month-end close (strictly causal)
    idx_df = pd.DataFrame(idx_close).sort_index().ffill()
    idx_df["ym"] = idx_df.index.year * 100 + idx_df.index.month
    # Prior month close (shift 1 month)
    m_end_close = idx_df.groupby("ym").last()
    prev_m_close = m_end_close.shift(1)
    mtd_ret = {}
    for k in ("USA500", "EUS50", "GBR100", "JPN225"):
        base = idx_df["ym"].map(prev_m_close[k])
        mtd_ret[k] = (idx_df[k] / base - 1.0)
    mtd_df = pd.DataFrame(mtd_ret, index=idx_df.index)

    # Identify last trading day of each month / quarter using USA500 calendar
    cal_days = pd.Series(idx_df.index, index=idx_df.index)
    eom_dates = set(cal_days.groupby(idx_df["ym"]).last().to_list())
    eoq_dates = {d for d in eom_dates if d.month in (3, 6, 9, 12)}

    specs = [
        ("EURUSD", "EUS50", +1),  # US outperforms EU -> foreign funds sell USD -> EURUSD LONG pre-fix
        ("GBPUSD", "GBR100", +1),
        ("USDJPY", "JPN225", -1),  # US outperforms JP -> foreign funds sell USD -> USDJPY SHORT pre-fix
    ]
    out = []
    for fx, eq_other, sign_us_up in specs:
        s_lon = m1[fx]["close"].tz_convert("Europe/London")
        sub = s_lon[(s_lon.index.hour >= 15) & (s_lon.index.hour <= 17)]
        px_map: dict[pd.Timestamp, dict[int, float]] = defaultdict(dict)
        for ts, val in zip(sub.index, sub.to_numpy()):
            if np.isfinite(val) and val > 0:
                px_map[ts.normalize()][ts.hour * 60 + ts.minute] = float(val)

        buckets: dict[tuple[str, str], list[dict]] = defaultdict(list)
        for d_norm, md in sorted(px_map.items()):
            d_utc = pd.Timestamp(d_norm.date(), tz="UTC")
            ymd = d_utc.year * 10000 + d_utc.month * 100 + d_utc.day
            if not is_desc_ymd(ymd) or d_utc.weekday() >= 5:
                continue
            if d_utc not in mtd_df.index:
                continue
            # Use prior trading day MTD diff? On EOM day at 15:30 UK, US equity MTD up to prior close is strictly causal
            pos = mtd_df.index.get_loc(d_utc)
            if pos < 1:
                continue
            diff = float(mtd_df["USA500"].iloc[pos - 1] - mtd_df[eq_other].iloc[pos - 1])
            if not np.isfinite(diff) or abs(diff) < 0.002:
                continue
            sd_pre = sign_us_up if diff > 0 else -sign_us_up
            sd_post = -sd_pre
            tag_eom = "EOM" if d_utc in eom_dates else "NON_EOM"
            tags = [tag_eom]
            if d_utc in eoq_dates:
                tags.append("EOQ")
            for tg in tags:
                # Pre-fix 15:31 -> 16:00 UK (931 -> 960)
                if 931 in md and 960 in md:
                    r = sd_pre * (md[960] - md[931]) / md[931] * 1e4
                    buckets[(tg, "PRE_1531_1600")].append({"ymd": ymd, "ret_bps": r})
                # Post-fix reversion 16:01 (lat=1m) -> 16:15, 16:30, 17:00 UK
                if 961 in md:
                    p0 = md[961]
                    for lbl, xm in (("POST_15m", 976), ("POST_30m", 991), ("POST_60m", 1021)):
                        if xm in md:
                            r = sd_post * (md[xm] - p0) / p0 * 1e4
                            buckets[(tg, lbl)].append({"ymd": ymd, "ret_bps": r})

        for (tg, lbl), evs in sorted(buckets.items()):
            s = summarize_trades(evs, split_year=2018)
            if s is not None:
                out.append({"par": fx, "vs_eq": eq_other, "dia": tg, "ventana": lbl, **s})
    print(f"  [BLOCK B DONE] {len(out)} rows", flush=True)
    return out


def block_c_cme_orderflow() -> list[dict]:
    print("\n[BLOCK C] Real CME Order Flow 60s (5-60m, lat=1m, DESC 2025-07..2026-09)...", flush=True)
    out = []
    for sym in FLOW_SYMS:
        fname = f"{sym}__60s.parquet"
        p = download_file(FLOW_SLUG, fname, "flujo60s")
        df = pd.read_parquet(p)
        print(f"  [FLOW {sym}] rows={len(df)} cols={list(df.columns)}", flush=True)
        idx = normalize_ts_series(df)
        cols = {c.lower(): c for c in df.columns}
        close_col = next((cols[k] for k in ("close", "c", "last", "px_close", "price") if k in cols), None)
        delta_col = next((cols[k] for k in ("signed_volume", "delta", "vol_delta", "signed_vol", "net_delta", "aggressor_delta") if k in cols), None)
        buy_col = next((cols[k] for k in ("buy_vol", "vol_buy", "ask_vol_trade", "buy_volume", "v_buy") if k in cols), None)
        sell_col = next((cols[k] for k in ("sell_vol", "vol_sell", "bid_vol_trade", "sell_volume", "v_sell") if k in cols), None)
        if close_col is None:
            print(f"    SKIP {sym}: no close col", flush=True)
            continue
        close = pd.Series(df[close_col].to_numpy(dtype=np.float64, copy=False), index=idx)
        if delta_col is not None:
            delta = pd.Series(df[delta_col].to_numpy(dtype=np.float64, copy=False), index=idx)
        elif buy_col is not None and sell_col is not None:
            delta = pd.Series(
                df[buy_col].to_numpy(dtype=np.float64, copy=False) - df[sell_col].to_numpy(dtype=np.float64, copy=False),
                index=idx,
            )
        else:
            print(f"    SKIP {sym}: no delta or buy/sell cols", flush=True)
            continue

        work = pd.DataFrame({"close": close, "delta": delta})
        work = work.loc[work.index < HOLDOUT_UTC]
        work = work[~work.index.duplicated(keep="last")].sort_index()
        ny = work.index.tz_convert("America/New_York")
        ymd_arr = ny.year * 10000 + ny.month * 100 + ny.day
        desc_mask = np.array([is_desc_ymd(int(y)) for y in ymd_arr], dtype=bool)
        rth_mask = ((ny.hour == 9) & (ny.minute >= 30)) | ((ny.hour >= 10) & (ny.hour < 15)) | ((ny.hour == 15) & (ny.minute < 30))

        # Causal 5m sums & 120m rolling stats
        ret1 = work["close"].pct_change()
        ret5 = work["close"] / work["close"].shift(5) - 1.0
        d5 = work["delta"].rolling(5, min_periods=5).sum()
        d5_mu = d5.rolling(120, min_periods=60).mean().shift(1)
        d5_sd = d5.rolling(120, min_periods=60).std(ddof=1).shift(1)
        z_d5 = (d5 - d5_mu) / d5_sd.replace(0, np.nan)
        vol1 = ret1.rolling(120, min_periods=60).std(ddof=1).shift(1)
        vol5 = vol1 * np.sqrt(5.0)

        close_arr = work["close"].to_numpy()
        zd_arr = z_d5.to_numpy()
        r5_arr = ret5.to_numpy()
        v5_arr = vol5.to_numpy()
        n_rows = len(work)

        # Clean rules
        # 1) OF_ABSORPTION: |z_delta_5m| > 2.0, price fails to follow delta (opposite or < 0.25*vol5) -> fade delta
        abs_cond = desc_mask & rth_mask & np.isfinite(zd_arr) & np.isfinite(r5_arr) & np.isfinite(v5_arr) & (v5_arr > 0) & (np.abs(zd_arr) > 2.0) & ((np.sign(r5_arr) * np.sign(zd_arr) <= 0) | (np.abs(r5_arr) < 0.25 * v5_arr))
        abs_side = (-np.sign(np.nan_to_num(zd_arr, nan=0.0))).astype(np.int8)

        # 2) OF_EXHAUSTION: |z_delta_5m| > 2.5 and |ret_5m| > 1.5*vol5 same direction -> fade or follow
        exh_cond = desc_mask & rth_mask & np.isfinite(zd_arr) & np.isfinite(r5_arr) & np.isfinite(v5_arr) & (v5_arr > 0) & (np.abs(zd_arr) > 2.5) & (np.abs(r5_arr) > 1.5 * v5_arr) & (np.sign(r5_arr) == np.sign(zd_arr))
        exh_fade_side = (-np.sign(np.nan_to_num(zd_arr, nan=0.0))).astype(np.int8)
        exh_fol_side = np.sign(np.nan_to_num(zd_arr, nan=0.0)).astype(np.int8)

        for rule_name, cond, side_vec in (
            ("OF_ABSORPTION_FADE", abs_cond, abs_side),
            ("OF_EXHAUSTION_FADE", exh_cond, exh_fade_side),
            ("OF_EXHAUSTION_FOLLOW", exh_cond, exh_fol_side),
        ):
            raw_idx = np.flatnonzero(cond & (side_vec != 0))
            for h in (5, 15, 30, 60):
                evs = []
                last = -10**9
                for i in raw_idx.tolist():
                    if i - last < h:
                        continue
                    e_i = i + 1  # lat = 1 min
                    x_i = e_i + h
                    if x_i >= n_rows:
                        continue
                    if ymd_arr[e_i] != ymd_arr[x_i]:
                        continue
                    p0, p1 = close_arr[e_i], close_arr[x_i]
                    if not (np.isfinite(p0) and np.isfinite(p1) and p0 > 0):
                        continue
                    r = side_vec[i] * (p1 - p0) / p0 * 1e4
                    evs.append({"ymd": int(ymd_arr[e_i]), "ret_bps": float(r)})
                    last = i
                s = summarize_trades(evs, split_year=2026)
                if s is not None:
                    out.append({"activo": sym, "regla": rule_name, "plazo_min": h, "lat_min": 1, **s})
    print(f"  [BLOCK C DONE] {len(out)} rows", flush=True)
    return out


def load_vol_daily(path: Path) -> pd.DataFrame:
    df = pd.read_parquet(path)
    print(f"  [VOL11] rows={len(df)} cols={list(df.columns)[:15]}", flush=True)
    # Handle wide vs long
    cols_low = {c.lower(): c for c in df.columns}
    if "symbol" in cols_low and "close" in cols_low:
        dcol = cols_low.get("date") or cols_low.get("time") or list(df.columns)[0]
        df["_d"] = pd.to_datetime(df[dcol]).dt.normalize()
        piv = df.pivot_table(index="_d", columns=cols_low["symbol"], values=cols_low["close"], aggfunc="last")
        piv.index = piv.index.tz_localize("UTC") if piv.index.tz is None else piv.index.tz_convert("UTC")
        return piv.loc[piv.index < HOLDOUT_UTC].sort_index()
    dcol = cols_low.get("date") or cols_low.get("trade_date") or cols_low.get("timestamp")
    if dcol:
        idx = pd.to_datetime(df[dcol]).dt.normalize()
        df = df.set_index(idx)
    elif isinstance(df.index, pd.DatetimeIndex):
        df.index = df.index.normalize()
    df.index = df.index.tz_localize("UTC") if df.index.tz is None else df.index.tz_convert("UTC")
    # Keep numeric columns
    num_df = df.select_dtypes(include=[np.number]).copy()
    return num_df.loc[num_df.index < HOLDOUT_UTC].sort_index()


def _kelly_metrics(rets: np.ndarray, wins: np.ndarray, payouts: tuple[float, ...] = (0.75, 0.80, 0.85, 0.90), frac: float = 0.25) -> dict:
    """Compute binary ¼-Kelly growth/trade & MaxDD vs linear unlevered metrics."""
    out = {}
    N = len(wins)
    if N == 0:
        return out
    w_m = wins == 1
    l_m = wins == -1
    W, L = float(w_m.sum()), float(l_m.sum())
    dec = W + L
    p_win = W / dec if dec > 0 else 0.5
    for pay in payouts:
        k_tag = int(round(pay * 100))
        q = 1.0 - p_win
        f_full = (pay * p_win - q) / pay if pay > 0 else 0.0
        f = max(0.0, min(0.25, frac * f_full))
        if f == 0.0:
            out[f"bin_{k_tag}"] = {"f_qkelly": 0.0, "ev_per_bet": round(float(pay * p_win - q), 5), "g_bps_per_op": 0.0, "max_dd_pct": 0.0}
            continue
        seq = np.where(w_m, f * pay, np.where(l_m, -f, 0.0))
        eq = np.cumprod(1.0 + seq)
        peak = np.maximum.accumulate(np.r_[1.0, eq])[1:]
        dd = (eq / peak - 1.0).min()
        g_per_op = float(np.mean(np.log1p(seq)) * 1e4) if (seq > -1.0).all() else float("nan")
        out[f"bin_{k_tag}"] = {
            "f_qkelly": round(f, 4),
            "ev_per_bet": round(float((pay * W - L) / N), 5),
            "g_bps_per_op": round(g_per_op, 2),
            "max_dd_pct": round(float(dd * 100.0), 2),
            "final_mult": round(float(eq[-1]), 3),
        }
    return out


def block_d_binary_vs_linear(m1: dict[str, pd.DataFrame], vol: pd.DataFrame) -> dict:
    print("\n[BLOCK D] Binary vs Linear comparator + deduplicated 1h-1D portfolio (DESC)...", flush=True)
    # Build USA500 RTH daily OHLC in NY time
    sp_ny = m1["USA500"]["close"].tz_convert("America/New_York")
    rth_mask = ((sp_ny.index.hour == 9) & (sp_ny.index.minute >= 30)) | ((sp_ny.index.hour >= 10) & (sp_ny.index.hour < 16))
    rth = sp_ny[rth_mask]
    d_norm = rth.index.normalize().tz_localize(None)
    sp_d = pd.DataFrame({
        "open": rth.groupby(d_norm).first(),
        "high": rth.groupby(d_norm).max(),
        "low": rth.groupby(d_norm).min(),
        "close": rth.groupby(d_norm).last(),
    })
    sp_d.index = pd.DatetimeIndex(sp_d.index, tz="UTC")
    sp_d = sp_d.loc[sp_d.index < HOLDOUT_UTC].sort_index()
    sp_d["ret_cc"] = sp_d["close"].pct_change()
    sp_d["ret_oc"] = sp_d["close"] / sp_d["open"] - 1.0
    sp_d["overnight_next"] = sp_d["open"].shift(-1) / sp_d["close"] - 1.0
    sp_d["cc_next"] = sp_d["close"].shift(-1) / sp_d["close"] - 1.0
    rng = (sp_d["high"] - sp_d["low"]).replace(0, np.nan)
    sp_d["ibs"] = (sp_d["close"] - sp_d["low"]) / rng

    # Map VIX & SKEW (causal same-day close)
    vix_col = "vix_close" if "vix_close" in vol.columns else next((c for c in vol.columns if c.upper().startswith("VIX") and "CLOSE" in c.upper() and "9D" not in c.upper() and "3M" not in c.upper() and "6M" not in c.upper() and "1Y" not in c.upper()), None)
    skew_col = "skew_close" if "skew_close" in vol.columns else next((c for c in vol.columns if "SKEW" in c.upper() and "CLOSE" in c.upper()), None)
    print(f"  [VOL COLS] vix_col={vix_col} skew_col={skew_col} avail={list(vol.columns)}", flush=True)
    if vix_col:
        sp_d["vix"] = vol[vix_col].reindex(sp_d.index).ffill()
    if skew_col:
        sp_d["skew"] = vol[skew_col].reindex(sp_d.index).ffill()

    # USTBOND daily
    tb_c = m1["USTBOND"]["close"].tz_convert("America/New_York")
    tb_d = tb_c.groupby(tb_c.index.normalize().tz_localize(None)).last()
    tb_d.index = pd.DatetimeIndex(tb_d.index, tz="UTC")
    tb_d = tb_d.loc[tb_d.index < HOLDOUT_UTC].sort_index()
    tb_ret_next = tb_d.shift(-1) / tb_d - 1.0
    tb_ym = tb_d.index.year * 100 + tb_d.index.month
    tb_rank_end = tb_d.groupby(tb_ym).cumcount(ascending=False)  # 0=last, 1=2nd last, 2=3rd last

    # USDJPY YEN_PAGO daily (00:56 -> 07:00 UTC)
    jp_c = m1["USDJPY"]["close"]
    jp_sub = jp_c[jp_c.index.hour <= 7]
    jp_map: dict[int, dict[int, float]] = defaultdict(dict)
    for d_ts, h_i, m_i, val in zip(jp_sub.index.normalize(), jp_sub.index.hour, jp_sub.index.minute, jp_sub.to_numpy()):
        if np.isfinite(val) and val > 0:
            jp_map[d_ts.year * 10000 + d_ts.month * 100 + d_ts.day][int(h_i * 60 + m_i)] = float(val)

    # Strictly filter DESC for signal dates AND next dates
    def _valid_pair(ts_sig: pd.Timestamp, ts_exit: pd.Timestamp | None = None) -> bool:
        y1 = ts_sig.year * 10000 + ts_sig.month * 100 + ts_sig.day
        if not is_desc_ymd(y1):
            return False
        if ts_exit is not None:
            y2 = ts_exit.year * 10000 + ts_exit.month * 100 + ts_exit.day
            if y2 >= 20261001 or not is_desc_ymd(y2):
                return False
        return True

    rules_data: dict[str, list[dict]] = defaultdict(list)

    # Equity & VIX/SKEW daily rules (use shift(-1) date checked against DESC)
    dates = sp_d.index
    for i in range(len(dates) - 1):
        d0, d1 = dates[i], dates[i + 1]
        if not _valid_pair(d0, d1):
            continue
        ymd = d0.year * 10000 + d0.month * 100 + d0.day
        on = float(sp_d["overnight_next"].iloc[i])
        cc_n = float(sp_d["cc_next"].iloc[i])
        r_cc = float(sp_d["ret_cc"].iloc[i])
        ibs = float(sp_d["ibs"].iloc[i])
        vix = float(sp_d["vix"].iloc[i]) if "vix" in sp_d.columns and np.isfinite(sp_d["vix"].iloc[i]) else np.nan
        skew = float(sp_d["skew"].iloc[i]) if "skew" in sp_d.columns and np.isfinite(sp_d["skew"].iloc[i]) else np.nan
        if np.isfinite(on) and np.isfinite(r_cc) and r_cc > 0.005:
            rules_data["NOCHE_ARRIBA"].append({"ymd": ymd, "ret_bps": on * 1e4})
            if np.isfinite(vix) and vix >= 20.0:
                rules_data["NOCHE_ARRIBA_MIEDO"].append({"ymd": ymd, "ret_bps": on * 1e4})
        if np.isfinite(ibs) and np.isfinite(cc_n) and ibs < 0.20:
            rules_data["IBS_US2_PROXY"].append({"ymd": ymd, "ret_bps": cc_n * 1e4})
        if np.isfinite(r_cc) and np.isfinite(cc_n) and np.isfinite(vix) and r_cc < -0.015 and vix >= 25.0:
            rules_data["PANICO_PROXY"].append({"ymd": ymd, "ret_bps": cc_n * 1e4})
        if np.isfinite(skew) and np.isfinite(cc_n) and skew >= 135.0:
            rules_data["SKEW_HIGH_PROXY"].append({"ymd": ymd, "ret_bps": cc_n * 1e4})

    # TESOROS_FIN_MES (last 3 trading days of month)
    tb_dates = tb_d.index
    for i in range(len(tb_dates) - 1):
        d0, d1 = tb_dates[i], tb_dates[i + 1]
        if not _valid_pair(d0, d1):
            continue
        if int(tb_rank_end.iloc[i]) <= 2:
            r = float(tb_ret_next.iloc[i])
            if np.isfinite(r):
                rules_data["TESOROS_FIN_MES"].append({"ymd": d0.year * 10000 + d0.month * 100 + d0.day, "ret_bps": r * 1e4})

    # YEN_PAGO (00:56 -> 07:00 UTC)
    for ymd, md in sorted(jp_map.items()):
        if not is_desc_ymd(ymd):
            continue
        ts = pd.Timestamp(ymd // 10000, (ymd // 100) % 100, ymd % 100, tz="UTC")
        if is_gotobi_tokyo(ts) and 56 in md and 420 in md:
            r = -(md[420] - md[56]) / md[56] * 1e4
            rules_data["YEN_PAGO"].append({"ymd": ymd, "ret_bps": r})

    results = []
    signal_mat = {}
    for rname, evs in sorted(rules_data.items()):
        if len(evs) < 20:
            continue
        df = pd.DataFrame(evs).sort_values("ymd")
        rets = df["ret_bps"].to_numpy(dtype=np.float64)
        wins = np.where(rets > 0, 1, np.where(rets < 0, -1, 0)).astype(np.int8)
        s = summarize_trades(evs, split_year=2018)
        skew_val = float(pd.Series(rets).skew())
        p05, p95 = np.percentile(rets, [5, 95])
        sd = float(rets.std(ddof=1))
        sharpe_op = float(rets.mean() / sd) if sd > 0 else 0.0
        km = _kelly_metrics(rets, wins)
        results.append({
            "regla": rname,
            "skewness": round(skew_val, 3),
            "p05_bps": round(float(p05), 1),
            "p95_bps": round(float(p95), 1),
            "sharpe_per_op": round(sharpe_op, 4),
            "ops_per_year_desc": round(len(evs) / max(1.0, (df["ymd"].max() // 10000 - df["ymd"].min() // 10000 + 1)), 1),
            **s,
            "binary_qkelly": km,
        })
        signal_mat[rname] = pd.Series(1, index=df["ymd"].to_numpy())

    # Deduplicated day union & correlation matrix across binary signals
    corr_out = {}
    dedup_days = 0
    if signal_mat:
        mat = pd.DataFrame(signal_mat).fillna(0.0)
        dedup_days = int(len(mat))
        corr = mat.corr().round(3)
        corr_out = {c: {r: float(corr.loc[r, c]) for r in corr.index} for c in corr.columns}

    print(f"  [BLOCK D DONE] {len(results)} rules | dedup_days={dedup_days}", flush=True)
    return {"rules": results, "deduplicated_signal_days": dedup_days, "signal_correlation": corr_out}


def main() -> None:
    t0 = time.time()
    print("[STEP 1] Downloading M1 + CBOE vol11 datasets...", flush=True)
    m1_paths = {k: download_file(M1_SLUG, fn, "m1") for k, fn in M1_FILES.items()}
    vol_path = download_file(VOL_SLUG, VOL_FILE, "vol11")

    m1 = {k: load_m1_close_ohlc(p, k) for k, p in m1_paths.items()}
    vol = load_vol_daily(vol_path)

    res_a = block_a_gotobi_crosses(m1)
    res_b = block_b_london_eom(m1)
    res_d = block_d_binary_vs_linear(m1, vol)
    del m1, vol
    gc.collect()

    res_c = block_c_cme_orderflow()

    payload = {
        "generado_utc": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ"),
        "corte_estricto": "SOLO DESC A5 (< 2026-10-01); cero REP y cero HOLDOUT",
        "elapsed_s": round(time.time() - t0, 1),
        "block_a_gotobi_crosses": res_a,
        "block_b_london_eom": res_b,
        "block_c_cme_orderflow": res_c,
        "block_d_binary_vs_linear": res_d,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\n[SAVED] {OUT_JSON} ({OUT_JSON.stat().st_size} B) in {time.time() - t0:.1f}s", flush=True)

    print("\n--- BLOCK A HIGHLIGHTS (GOTOBI POST_30m / POST_60m / POST_TO_0700) ---")
    for r in res_a:
        if r["dia"] == "GOTOBI" and r["ventana"] in ("POST_15m", "POST_30m", "POST_60m", "POST_TO_0700"):
            print(f"  {r['simbolo']:6s} {r['ventana']:12s} | n={r['n']:4d} bps={r['mean_bps']:+6.2f} net~={r['net_est_bps']:+6.2f} (t={r['t_bps']:+5.2f}) | WR={r['wr_ex_tie']*100:5.2f}% EV90={r['ev_90']*100:+6.2f}% (t={r['t_90']:+5.2f}) EV85={r['ev_85']*100:+6.2f}% ea/la={r['ev90_early'] if r['ev90_early'] is not None else 0:+5.2f}/{r['ev90_late'] if r['ev90_late'] is not None else 0:+5.2f}")

    print("\n--- BLOCK B HIGHLIGHTS (EOM / EOQ vs NON_EOM) ---")
    for r in res_b:
        if r["dia"] in ("EOM", "EOQ") and r["ventana"] in ("PRE_1531_1600", "POST_15m", "POST_30m", "POST_60m"):
            print(f"  {r['par']:6s} {r['dia']:3s} {r['ventana']:13s} | n={r['n']:3d} bps={r['mean_bps']:+6.2f} (t={r['t_bps']:+5.2f}) | WR={r['wr_ex_tie']*100:5.2f}% EV90={r['ev_90']*100:+6.2f}% (t={r['t_90']:+5.2f})")

    print("\n--- BLOCK C HIGHLIGHTS (TOP 10 BY t_90) ---")
    for r in sorted(res_c, key=lambda x: x["t_90"] if x["t_90"] is not None else -99, reverse=True)[:10]:
        print(f"  {r['activo']:2s} {r['regla']:20s} h={r['plazo_min']:2d}m | n={r['n']:4d} bps={r['mean_bps']:+6.2f} (t={r['t_bps']:+5.2f}) | WR={r['wr_ex_tie']*100:5.2f}% EV90={r['ev_90']*100:+6.2f}% (t={r['t_90']:+5.2f}) EV85={r['ev_85']*100:+6.2f}%")

    print("\n--- BLOCK D (BINARY vs LINEAR) ---")
    for r in res_d["rules"]:
        b90 = r["binary_qkelly"]["bin_90"]
        b85 = r["binary_qkelly"]["bin_85"]
        print(f"  {r['regla']:20s} | n={r['n']:4d} WR={r['wr_ex_tie']*100:5.2f}% pBE={r['payout_be']*100:5.1f}% skew={r['skewness']:+5.2f} sh/op={r['sharpe_per_op']:+.3f} | EV90={r['ev_90']*100:+6.2f}% (g={b90['g_bps_per_op']:+5.1f}bp DD={b90['max_dd_pct']:+5.1f}%) | EV85={r['ev_85']*100:+6.2f}% (DD={b85['max_dd_pct']:+5.1f}%)")


if __name__ == "__main__":
    main()
