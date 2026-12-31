#!/usr/bin/env python3
"""Colab CPU — Binary options sweep: Bloque 1 (institutional fixes & cuts) + Bloque 3 (session sweeps).

Strictly DESC A5 (2018-01-01..2026-09-30, time_utc_ns < 2026-09-30T22:00:00Z).
ZERO REP, ZERO HOLDOUT. One symbol in RAM at a time.
"""
from __future__ import annotations

import gc
import hashlib
import json
import subprocess
import time
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

OUT_JSON = Path("/content/colab_binarias_solape_y_fixes_desc_20261231.json")
DATA_DIR = Path("/content/bin_solape_data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

HOLDOUT_UTC_NS = int(pd.Timestamp("2026-09-30T22:00:00Z").value)
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

S1_SLUG = "nicolasbuttaro/edgelab-forex-s1-20261230"
TICKS_2326 = {
    "EURUSD": ("nicolasbuttaro/edgelab-dukascopy-6e-eurusd", "EURUSD_ticks.parquet"),
    "GBPUSD": ("nicolasbuttaro/edgelab-dukascopy-6b-gbpusd", "GBPUSD_ticks.parquet"),
    "XAUUSD": ("nicolasbuttaro/edgelab-dukascopy-xauusd-ticks-m1", "XAUUSD_ticks.parquet"),
    "USDJPY": ("nicolasbuttaro/edgelab-dukascopy-6j-usdjpy", "USDJPY_ticks.parquet"),
}
USDJPY_1822_SLUG = "nicolasbuttaro/edgelab-dukascopy-usdjpy-2016-2022"
USDJPY_1822_FILES = [f"USDJPY_ticks_{y}.parquet" for y in range(2018, 2023)]

LATS = (5, 60)
H_FIX = (300, 900, 1800)
H_SWEEP = (300, 900, 1800, 3600)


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
    if ymd < 20180101 or ymd > 20260930:
        return False
    return a5_meses(ymd // 10000)[(ymd // 100) % 100] == "DESC"


def download_s1_once() -> Path:
    d = DATA_DIR / "s1"
    if not (d / ".done").exists():
        d.mkdir(parents=True, exist_ok=True)
        print(f"  DL {S1_SLUG} (zip)", flush=True)
        subprocess.run(
            ["kaggle", "datasets", "download", "-d", S1_SLUG, "-p", str(d), "--unzip", "--force"],
            check=True,
        )
        # Defensively unzip any nested zip archives
        for zf in list(d.rglob("*.zip")):
            print(f"  UNZIP nested {zf}", flush=True)
            with zipfile.ZipFile(zf, "r") as z:
                z.extractall(zf.parent)
            zf.unlink()
        (d / ".done").write_text("ok", encoding="utf-8")
    return d


def find_symbol_s1_files(s1_root: Path, sym: str) -> list[Path]:
    # Strictly match symbol directory to avoid mixing symbols!
    sym_files = [
        p for p in sorted(s1_root.rglob("s1_*.parquet"))
        if sym in [part.upper() for part in p.relative_to(s1_root).parts]
    ]
    if not sym_files:
        # Fallback: filename starts with sym
        sym_files = [
            p for p in sorted(s1_root.rglob("*.parquet"))
            if p.name.upper().startswith(sym) and "s1" in p.name.lower()
        ]
    return sym_files


def download_single_file(slug: str, fname: str, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / fname
    if target.exists() and target.stat().st_size > 0:
        return target
    print(f"  DL {slug} :: {fname}", flush=True)
    subprocess.run(
        ["kaggle", "datasets", "download", "-d", slug, "-f", fname, "-p", str(out_dir), "--force"],
        check=True,
    )
    zf = out_dir / f"{fname}.zip"
    if zf.exists():
        with zipfile.ZipFile(zf, "r") as z:
            z.extractall(out_dir)
        zf.unlink()
    if not target.exists():
        hits = list(out_dir.rglob(fname))
        if hits:
            return hits[0]
        raise FileNotFoundError(f"Expected {fname} under {out_dir}")
    return target


def ingest_df_utc(df: pd.DataFrame, day_map: dict[int, list[tuple[np.ndarray, np.ndarray, np.ndarray]]]) -> None:
    """Append sparse UTC 1-second (sec, bid, ask) slices for 00:00..18:00 UTC on DESC weekdays."""
    if df.empty:
        return
    cols = df.columns
    if "time_utc_ns" not in cols:
        raise ValueError(f"Missing time_utc_ns in columns {list(cols)}")
    t_ns = df["time_utc_ns"].to_numpy(np.int64)
    keep = t_ns < HOLDOUT_UTC_NS
    if not keep.any():
        return
    t_ns = t_ns[keep]
    bid = df["bid"].to_numpy(np.float64)[keep]
    ask = df["ask"].to_numpy(np.float64)[keep]
    good = np.isfinite(bid) & np.isfinite(ask) & (bid > 0) & (ask >= bid)
    if not good.all():
        t_ns, bid, ask = t_ns[good], bid[good], ask[good]
    if t_ns.size == 0:
        return
    t_s = t_ns // 1_000_000_000
    sec = (t_s % 86400).astype(np.int32)
    # Needed UTC window covers 00:00..17:45 UTC (Asia/London/NY sweeps + LBMA/ECB/NYCut/WMR fixes across winter & summer DST)
    win = sec <= (17 * 3600 + 45 * 60)
    if not win.any():
        return
    t_s, sec, bid, ask = t_s[win], sec[win], bid[win], ask[win]
    day_id = t_s // 86400
    # Compute unique day_ids and filter weekdays + A5 DESC
    uniq_days = np.unique(day_id)
    epoch = np.datetime64("1970-01-01", "D")
    for did in uniq_days:
        dt = pd.Timestamp(epoch + np.timedelta64(int(did), "D"))
        if dt.dayofweek >= 5:
            continue
        ymd = dt.year * 10000 + dt.month * 100 + dt.day
        if not is_desc_ymd(ymd):
            continue
        m = day_id == did
        sc = sec[m]
        bb = bid[m]
        aa = ask[m]
        # Collapse to last quote per second
        if sc.size > 1:
            # Ensure monotonic by second (stable sort if unsorted)
            if np.any(sc[1:] < sc[:-1]):
                order = np.argsort(sc, kind="mergesort")
                sc, bb, aa = sc[order], bb[order], aa[order]
            # Keep last index for each unique sec
            keep_last = np.empty(sc.size, dtype=bool)
            keep_last[:-1] = sc[:-1] != sc[1:]
            keep_last[-1] = True
            sc, bb, aa = sc[keep_last], bb[keep_last], aa[keep_last]
        day_map.setdefault(ymd, []).append((sc, bb, aa))


def finalize_day_map(raw_map: dict[int, list[tuple[np.ndarray, np.ndarray, np.ndarray]]]) -> dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]]:
    out: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
    for ymd, chunks in raw_map.items():
        if len(chunks) == 1:
            sc, bb, aa = chunks[0]
        else:
            sc = np.concatenate([c[0] for c in chunks])
            bb = np.concatenate([c[1] for c in chunks])
            aa = np.concatenate([c[2] for c in chunks])
            order = np.argsort(sc, kind="mergesort")
            sc, bb, aa = sc[order], bb[order], aa[order]
            keep_last = np.empty(sc.size, dtype=bool)
            keep_last[:-1] = sc[:-1] != sc[1:]
            keep_last[-1] = True
            sc, bb, aa = sc[keep_last], bb[keep_last], aa[keep_last]
        out[ymd] = (sc, bb, aa)
    return out


def load_symbol_days(sym: str, s1_root: Path) -> tuple[dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]], dict]:
    raw_map: dict[int, list[tuple[np.ndarray, np.ndarray, np.ndarray]]] = {}
    meta = {"sym": sym, "s1_files": 0, "tick_files": 0, "overlap_replaced_days": 0}
    tmp_dir = DATA_DIR / "tmp_ticks" / sym
    tmp_dir.mkdir(parents=True, exist_ok=True)

    # 1) Early period: s1 (EUR/GBP/XAU) or annual ticks (USDJPY)
    if sym in ("EURUSD", "GBPUSD", "XAUUSD"):
        s1_files = find_symbol_s1_files(s1_root, sym)
        meta["s1_files"] = len(s1_files)
        print(f"[{sym}] Reading {len(s1_files)} s1 parquets", flush=True)
        if len(s1_files) == 0:
            raise FileNotFoundError(f"No s1 parquets found for {sym} under {s1_root}")
        for pf in s1_files:
            df = pd.read_parquet(pf, columns=["time_utc_ns", "bid", "ask"])
            ingest_df_utc(df, raw_map)
            del df
        gc.collect()
    elif sym == "USDJPY":
        for fn in USDJPY_1822_FILES:
            fp = download_single_file(USDJPY_1822_SLUG, fn, tmp_dir)
            pf_t = pq.ParquetFile(fp)
            for g in range(pf_t.num_row_groups):
                tb = pf_t.read_row_group(g, columns=["time_utc_ns", "bid", "ask"]).to_pandas()
                ingest_df_utc(tb, raw_map)
                del tb
            meta["tick_files"] += 1
            fp.unlink(missing_ok=True)
            gc.collect()

    s1_days = set(raw_map.keys())

    # 2) Recent period: 2022/2023..2026-09 ticks (avoid double-counting overlap days like XAUUSD 2022-07)
    slug, fname = TICKS_2326[sym]
    fp_rec = download_single_file(slug, fname, tmp_dir)
    rec_map: dict[int, list[tuple[np.ndarray, np.ndarray, np.ndarray]]] = {}
    pf_r = pq.ParquetFile(fp_rec)
    for g in range(pf_r.num_row_groups):
        tb = pf_r.read_row_group(g, columns=["time_utc_ns", "bid", "ask"]).to_pandas()
        ingest_df_utc(tb, rec_map)
        del tb
    meta["tick_files"] += 1
    fp_rec.unlink(missing_ok=True)
    gc.collect()

    overlap = s1_days.intersection(rec_map.keys())
    meta["overlap_replaced_days"] = len(overlap)
    # Prefer recent tick dataset on overlap days (no double counting!)
    for ymd, chunks in rec_map.items():
        raw_map[ymd] = chunks
    del rec_map
    gc.collect()

    days = finalize_day_map(raw_map)
    del raw_map
    gc.collect()
    # Hard A5 assertion
    for ymd in days:
        assert is_desc_ymd(ymd), f"NON-DESC date leaked: {ymd}"
    meta["n_desc_days"] = len(days)
    meta["min_ymd"] = min(days) if days else None
    meta["max_ymd"] = max(days) if days else None
    print(f"[{sym}] READY days={len(days)} ({meta['min_ymd']}..{meta['max_ymd']}) overlap_replaced={meta['overlap_replaced_days']}", flush=True)
    return days, meta


def quote_at(d: tuple[np.ndarray, np.ndarray, np.ndarray], target_sec: int, max_stale: int = 30) -> tuple[float, float] | None:
    s, b, a = d
    pos = int(np.searchsorted(s, target_sec, side="right")) - 1
    if pos < 0 or target_sec - int(s[pos]) > max_stale:
        return None
    return float(b[pos]), float(a[pos])


def mark_eom_ymds(ymds: list[int]) -> set[int]:
    eom = set()
    for ymd in ymds:
        dt = pd.Timestamp(year=ymd // 10000, month=(ymd // 100) % 100, day=ymd % 100)
        nxt = dt + pd.Timedelta(days=1)
        while nxt.dayofweek >= 5:
            nxt += pd.Timedelta(days=1)
        if nxt.month != dt.month:
            eom.add(ymd)
    return eom


def local_utc_sec(ymd: int, tzname: str, hh: int, mm: int) -> int:
    ts = pd.Timestamp(year=ymd // 10000, month=(ymd // 100) % 100, day=ymd % 100,
                      hour=hh, minute=mm, tz=tzname).tz_convert("UTC")
    return int(ts.hour * 3600 + ts.minute * 60 + ts.second)


def record_trade(bucket: list[dict], ymd: int, side: int, q_in: tuple[float, float], q_out: tuple[float, float]) -> None:
    mid_in = 0.5 * (q_in[0] + q_in[1])
    mid_out = 0.5 * (q_out[0] + q_out[1])
    sp_bps = ((q_in[1] - q_in[0]) / mid_in) * 1e4
    gross_bps = side * (mid_out / mid_in - 1.0) * 1e4
    if side == 1:
        net_bps = (q_out[0] / q_in[1] - 1.0) * 1e4
    else:
        net_bps = (q_in[0] / q_out[1] - 1.0) * 1e4
    diff = side * (mid_out - mid_in)
    win = 1 if diff > 0 else (0 if diff == 0 else -1)
    bucket.append({
        "ymd": ymd,
        "sp_bps": sp_bps,
        "lin_gross_bps": gross_bps,
        "lin_net_bps": net_bps,
        "win": win,
    })


def summarize(rows: list[dict], meta_fields: dict) -> dict | None:
    if len(rows) < 20:
        return None
    df = pd.DataFrame(rows)
    n = len(df)
    w = df["win"].to_numpy(np.int8)
    wr = float((w == 1).mean())
    tie = float((w == 0).mean())
    loss = float((w == -1).mean())
    pbe_ref = (100.0 * loss / wr) if wr > 0 else None

    nb = df["lin_net_bps"].to_numpy(np.float64)
    gb = df["lin_gross_bps"].to_numpy(np.float64)
    mu_lin = float(nb.mean())
    sd_lin = float(nb.std(ddof=1)) if n > 1 else 0.0
    t_lin = mu_lin / (sd_lin / np.sqrt(n)) if sd_lin > 0 else 0.0
    if sd_lin > 0:
        z = (nb - mu_lin) / sd_lin
        skew_lin = float((z ** 3).mean())
    else:
        skew_lin = 0.0

    def ev_arr(payout: float, tie_loss: bool = False) -> np.ndarray:
        return np.where(w == 1, payout, -100.0 if tie_loss else np.where(w == 0, 0.0, -100.0))

    def mu_t(arr: np.ndarray) -> tuple[float, float]:
        mu = float(arr.mean())
        sd = float(arr.std(ddof=1)) if arr.size > 1 else 0.0
        t = mu / (sd / np.sqrt(arr.size)) if sd > 0 else 0.0
        return mu, t

    ev75, t75 = mu_t(ev_arr(75.0))
    arr80 = ev_arr(80.0)
    ev80, t80 = mu_t(arr80)
    ev90, t90 = mu_t(ev_arr(90.0))
    ev80_tl, _ = mu_t(ev_arr(80.0, tie_loss=True))

    yrs = df["ymd"].to_numpy(np.int32) // 10000
    m_ea = yrs <= 2022
    m_ev = (yrs % 2) == 0

    def split_mean(arr: np.ndarray, mask: np.ndarray) -> float | None:
        return round(float(arr[mask].mean()), 2) if mask.any() else None

    return {
        **meta_fields,
        "n": int(n),
        "wr_pct": round(wr * 100.0, 2),
        "tie_pct": round(tie * 100.0, 2),
        "pBE_refund_pct": round(pbe_ref, 2) if pbe_ref is not None else None,
        "spread_bps": round(float(df["sp_bps"].mean()), 2),
        "lin_gross_bps": round(float(gb.mean()), 2),
        "lin_net_bps": round(mu_lin, 2),
        "t_lin": round(t_lin, 3),
        "skew_lin": round(skew_lin, 2),
        "ev75_pct": round(ev75, 2),
        "t_ev75": round(t75, 3),
        "ev80_pct": round(ev80, 2),
        "t_ev80": round(t80, 3),
        "ev90_pct": round(ev90, 2),
        "t_ev90": round(t90, 3),
        "ev80_tieloss_pct": round(ev80_tl, 2),
        "ea_ev80": split_mean(arr80, m_ea),
        "la_ev80": split_mean(arr80, ~m_ea),
        "ev_yr_ev80": split_mean(arr80, m_ev),
        "od_yr_ev80": split_mean(arr80, ~m_ev),
        "ea_lin": split_mean(nb, m_ea),
        "la_lin": split_mean(nb, ~m_ea),
    }


def run_bloque1(sym: str, days: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]], eom_set: set[int]) -> list[dict]:
    events = []
    if sym in ("EURUSD", "GBPUSD", "XAUUSD", "USDJPY"):
        events.append(("WMR_1600UK", "Europe/London", 16, 0, 900, ("EOM", "NON_EOM"), ("FADE_PREFIX_15M", "SHORT_FIX_1600", "LONG_FIX_1600")))
    if sym in ("EURUSD", "GBPUSD"):
        events.append(("ECB_1415CET", "Europe/Berlin", 14, 15, 900, ("ALL_DAYS", "EOM"), ("FADE_PREFIX_15M", "SHORT_ECB", "LONG_ECB")))
    if sym in ("EURUSD", "GBPUSD", "USDJPY"):
        events.append(("NYCUT_1000NY", "America/New_York", 10, 0, 1800, ("ALL_DAYS", "EOM"), ("FADE_PREFIX_30M", "CONT_PREFIX_30M", "SHORT_NYCUT")))
    if sym == "XAUUSD":
        events.append(("LBMA_1030UK", "Europe/London", 10, 30, 900, ("ALL_DAYS", "EOM"), ("FADE_PREFIX_15M", "SHORT_FIX", "LONG_FIX")))
        events.append(("LBMA_1500UK", "Europe/London", 15, 0, 900, ("ALL_DAYS", "EOM"), ("FADE_PREFIX_15M", "SHORT_FIX", "LONG_FIX")))

    out = []
    # Precompute UTC sec for each (event, ymd)
    for ev_name, tzname, hh, mm, pre_s, groups, rules in events:
        ev_sec_map = {ymd: local_utc_sec(ymd, tzname, hh, mm) for ymd in days}
        for grp in groups:
            for lat in LATS:
                for h in H_FIX:
                    buckets = {r: [] for r in rules}
                    for ymd, d in days.items():
                        if grp == "EOM" and ymd not in eom_set:
                            continue
                        if grp == "NON_EOM" and ymd in eom_set:
                            continue
                        t_fix = ev_sec_map[ymd]
                        q_pre = quote_at(d, t_fix - pre_s)
                        q_fix = quote_at(d, t_fix)
                        q_in = quote_at(d, t_fix + lat)
                        q_out = quote_at(d, t_fix + lat + h)
                        if not (q_pre and q_fix and q_in and q_out):
                            continue
                        mid_pre = 0.5 * (q_pre[0] + q_pre[1])
                        mid_fix = 0.5 * (q_fix[0] + q_fix[1])
                        if mid_fix == mid_pre:
                            continue
                        side_fade = -1 if mid_fix > mid_pre else 1
                        side_cont = -side_fade
                        for r in rules:
                            if r.startswith("FADE_PREFIX"):
                                side = side_fade
                            elif r.startswith("CONT_PREFIX"):
                                side = side_cont
                            elif r.startswith("SHORT"):
                                side = -1
                            else:
                                side = 1
                            record_trade(buckets[r], ymd, side, q_in, q_out)
                    for r, b in buckets.items():
                        s = summarize(b, {
                            "bloque": "B1_FIXES",
                            "simbolo": sym,
                            "evento": ev_name,
                            "grupo": grp,
                            "regla": r,
                            "lat_s": lat,
                            "h_s": h,
                        })
                        if s:
                            out.append(s)
    return out


def build_m5_bars(d: tuple[np.ndarray, np.ndarray, np.ndarray], start_s: int, end_s: int) -> list[tuple[int, float, float, float]]:
    """Causal 5-minute bars (bar_end_s, hi, lo, close) using 1s mid inside [start_s, end_s)."""
    s, b, a = d
    mid = 0.5 * (b + a)
    bars = []
    i0 = int(np.searchsorted(s, start_s, side="left"))
    i1 = int(np.searchsorted(s, end_s, side="left"))
    if i1 <= i0:
        return bars
    sc = s[i0:i1]
    mc = mid[i0:i1]
    for bs in range(start_s, end_s, 300):
        be = bs + 300
        j0 = int(np.searchsorted(sc, bs, side="left"))
        j1 = int(np.searchsorted(sc, be, side="left"))
        if j1 > j0:
            seg = mc[j0:j1]
            bars.append((be, float(seg.max()), float(seg.min()), float(seg[-1])))
    return bars


def run_bloque3(sym: str, days: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]]) -> list[dict]:
    rng = np.random.default_rng(20261231 + sum(ord(c) for c in sym))
    specs = [
        ("ASIA_SWEEP_LDN", 0, 7 * 3600, 7 * 3600, 9 * 3600 + 1800),
        ("LDN_SWEEP_NY", 7 * 3600, 13 * 3600, 13 * 3600, 15 * 3600 + 1800),
    ]
    out = []
    for ev_name, rng_s0, rng_s1, win_s0, win_s1 in specs:
        # Step 1: detect first causal sweep-and-reclaim bar per day
        triggers: dict[int, tuple[int, int]] = {}  # ymd -> (bar_end_s, fade_side)
        non_sweep_days: list[int] = []
        s_all_mid_cache: dict[int, tuple[float, float]] = {}
        for ymd, d in days.items():
            s, b, a = d
            i0 = int(np.searchsorted(s, rng_s0, side="left"))
            i1 = int(np.searchsorted(s, rng_s1, side="left"))
            if i1 - i0 < 600:  # require at least 10 minutes of active quotes in range session
                continue
            mid_r = 0.5 * (b[i0:i1] + a[i0:i1])
            rng_hi = float(mid_r.max())
            rng_lo = float(mid_r.min())
            if not (rng_hi > rng_lo):
                continue
            s_all_mid_cache[ymd] = (rng_hi, rng_lo)
            bars = build_m5_bars(d, win_s0, win_s1)
            found = None
            for be, hi, lo, cl in bars:
                hit_hi = (hi > rng_hi) and (cl < rng_hi)
                hit_lo = (lo < rng_lo) and (cl > rng_lo)
                if hit_hi and not hit_lo:
                    found = (be, -1)
                    break
                elif hit_lo and not hit_hi:
                    found = (be, 1)
                    break
                # skip ambiguous bar sweeping both sides at once
            if found is not None:
                triggers[ymd] = found
            else:
                non_sweep_days.append(ymd)

        if len(triggers) < 20:
            continue
        med_entry_s = int(np.median([v[0] for v in triggers.values()]))
        # Round median entry second to nearest 300s boundary for clean time matching
        med_entry_s = int(round(med_entry_s / 300.0) * 300)
        placebo_sides = {ymd: int(rng.choice([-1, 1])) for ymd in non_sweep_days}

        for lat in LATS:
            for h in H_SWEEP:
                buckets = {
                    "SWEEP_HI_FADE": [],
                    "SWEEP_LO_FADE": [],
                    "SWEEP_BOTH_FADE": [],
                    "SWEEP_CONT": [],
                    "NO_SWEEP_PLACEBO": [],
                }
                for ymd, (be, fade_side) in triggers.items():
                    d = days[ymd]
                    q_in = quote_at(d, be + lat)
                    q_out = quote_at(d, be + lat + h)
                    if not (q_in and q_out):
                        continue
                    if fade_side == -1:
                        record_trade(buckets["SWEEP_HI_FADE"], ymd, -1, q_in, q_out)
                    else:
                        record_trade(buckets["SWEEP_LO_FADE"], ymd, 1, q_in, q_out)
                    record_trade(buckets["SWEEP_BOTH_FADE"], ymd, fade_side, q_in, q_out)
                    record_trade(buckets["SWEEP_CONT"], ymd, -fade_side, q_in, q_out)

                for ymd in non_sweep_days:
                    d = days[ymd]
                    q_in = quote_at(d, med_entry_s + lat)
                    q_out = quote_at(d, med_entry_s + lat + h)
                    if not (q_in and q_out):
                        continue
                    record_trade(buckets["NO_SWEEP_PLACEBO"], ymd, placebo_sides[ymd], q_in, q_out)

                for r, b in buckets.items():
                    s = summarize(b, {
                        "bloque": "B3_SWEEPS",
                        "simbolo": sym,
                        "evento": ev_name,
                        "grupo": "ALL_DAYS",
                        "regla": r,
                        "lat_s": lat,
                        "h_s": h,
                        "med_entry_utc_s": med_entry_s,
                    })
                    if s:
                        out.append(s)
    return out


def main() -> None:
    t0 = time.time()
    s1_root = download_s1_once()
    all_rows: list[dict] = []
    metas: list[dict] = []

    for sym in ("EURUSD", "GBPUSD", "XAUUSD", "USDJPY"):
        days, meta = load_symbol_days(sym, s1_root)
        metas.append(meta)
        eom_set = mark_eom_ymds(sorted(days.keys()))
        meta["n_eom_desc"] = len(eom_set)
        r1 = run_bloque1(sym, days, eom_set)
        r3 = run_bloque3(sym, days)
        all_rows.extend(r1)
        all_rows.extend(r3)
        print(f"[{sym}] B1 rows={len(r1)} | B3 rows={len(r3)} | elapsed={time.time()-t0:.1f}s", flush=True)
        del days
        gc.collect()

    # Evaluate pre-registered bar on non-control rules
    ctrl_rules = {"SWEEP_CONT", "NO_SWEEP_PLACEBO"}
    survivors = [
        r for r in all_rows
        if r["grupo"] != "NON_EOM"
        and r["regla"] not in ctrl_rules
        and r["n"] >= 40
        and r["ev80_pct"] > 5.0
        and r["ev75_pct"] > 0.0
        and r["t_ev80"] >= 2.2
        and (r["ea_ev80"] is None or r["ea_ev80"] > 0)
        and (r["la_ev80"] is None or r["la_ev80"] > 0)
        and (r["ev_yr_ev80"] is not None and r["ev_yr_ev80"] > 0)
        and (r["od_yr_ev80"] is not None and r["od_yr_ev80"] > 0)
    ]
    # Also note top 25 overall by t_ev80 (excluding controls)
    top_nonctrl = sorted(
        [r for r in all_rows if r["grupo"] != "NON_EOM" and r["regla"] not in ctrl_rules],
        key=lambda x: x["t_ev80"],
        reverse=True,
    )[:25]

    payload = {
        "generado_utc": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ"),
        "corte_estricto": "SOLO DESC A5 (2018-01-01..2026-09-30, < 2026-09-30T22:00:00Z); cero REP y cero HOLDOUT",
        "elapsed_s": round(time.time() - t0, 1),
        "symbols_meta": metas,
        "n_rows_total": len(all_rows),
        "n_survivors_bar": len(survivors),
        "survivors": sorted(survivors, key=lambda x: x["t_ev80"], reverse=True),
        "rows": all_rows,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\n[SAVED] {OUT_JSON} ({OUT_JSON.stat().st_size} B) in {time.time()-t0:.1f}s | total_rows={len(all_rows)} | survivors={len(survivors)}", flush=True)
    print("\n=== SURVIVORS (pre-registered bar) ===")
    for r in payload["survivors"]:
        print(f"  {r['bloque']:9s} {r['simbolo']:6s} {r['evento']:14s} {r['grupo']:8s} {r['regla']:15s} lat={r['lat_s']:2d} h={r['h_s']:4d} | n={r['n']:4d} WR={r['wr_pct']:5.1f}% tie={r['tie_pct']:4.1f}% pBE={r['pBE_refund_pct']} EV75={r['ev75_pct']:+6.2f}% EV80={r['ev80_pct']:+6.2f}%(t={r['t_ev80']:+5.2f}) EV90={r['ev90_pct']:+6.2f}% | lin={r['lin_net_bps']:+5.2f}bp sk={r['skew_lin']:+5.2f} | ea/la={r['ea_ev80']}/{r['la_ev80']} ev/od={r['ev_yr_ev80']}/{r['od_yr_ev80']}")
    print("\n=== TOP 15 NON-CONTROL BY t_ev80 ===")
    for r in top_nonctrl[:15]:
        print(f"  {r['bloque']:9s} {r['simbolo']:6s} {r['evento']:14s} {r['grupo']:8s} {r['regla']:15s} lat={r['lat_s']:2d} h={r['h_s']:4d} | n={r['n']:4d} WR={r['wr_pct']:5.1f}% tie={r['tie_pct']:4.1f}% pBE={r['pBE_refund_pct']} EV75={r['ev75_pct']:+6.2f}% EV80={r['ev80_pct']:+6.2f}%(t={r['t_ev80']:+5.2f}) EV90={r['ev90_pct']:+6.2f}% | lin={r['lin_net_bps']:+5.2f}bp sk={r['skew_lin']:+5.2f} | ea/la={r['ea_ev80']}/{r['la_ev80']} ev/od={r['ev_yr_ev80']}/{r['od_yr_ev80']}")


if __name__ == "__main__":
    main()
