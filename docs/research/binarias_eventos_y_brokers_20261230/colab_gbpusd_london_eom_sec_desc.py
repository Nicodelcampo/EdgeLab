#!/usr/bin/env python3
"""Colab CPU — GBPUSD London 16:00 UK EOM Fix at 1-second tick precision (2018-01..2026-09 DESC).

Combines newly uploaded private edgelab-forex-s1-20261230 (GBPUSD/s1_201801..202212.parquet)
with existing edgelab-dukascopy-6b-gbpusd (GBPUSD_ticks.parquet 2023-01..2026-09).
Strictly DESC A5 (< 2026-10-01). Zero REP, zero HOLDOUT.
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

OUT_JSON = Path("/content/colab_gbpusd_eom_sec_desc_20261230.json")
DATA_DIR = Path("/content/gbp_eom_data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

HOLDOUT_UTC = pd.Timestamp("2026-09-30T22:00:00Z")
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

S1_SLUG = "nicolasbuttaro/edgelab-forex-s1-20261230"
GBP_2326_SLUG = "nicolasbuttaro/edgelab-dukascopy-6b-gbpusd"
GBP_2326_FILE = "GBPUSD_ticks.parquet"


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
    if ymd >= 20261001 or ymd < 20180101:
        return False
    return a5_meses(ymd // 10000)[(ymd // 100) % 100] == "DESC"


def download_s1_gbp() -> list[Path]:
    d = DATA_DIR / "s1"
    d.mkdir(parents=True, exist_ok=True)
    print(f"  DL {S1_SLUG} (all zip)", flush=True)
    subprocess.run(["kaggle", "datasets", "download", "-d", S1_SLUG, "-p", str(d), "--unzip", "--force"], check=True)
    files = sorted(d.rglob("s1_*.parquet"))
    print(f"  Found {len(files)} s1 parquets", flush=True)
    return files


def download_2326() -> Path:
    d = DATA_DIR / "t2326"
    d.mkdir(parents=True, exist_ok=True)
    target = d / GBP_2326_FILE
    if not target.exists():
        print(f"  DL {GBP_2326_SLUG} :: {GBP_2326_FILE}", flush=True)
        subprocess.run(["kaggle", "datasets", "download", "-d", GBP_2326_SLUG, "-f", GBP_2326_FILE, "-p", str(d), "--force"], check=True)
        zf = d / f"{GBP_2326_FILE}.zip"
        if zf.exists():
            with zipfile.ZipFile(zf, "r") as z:
                z.extractall(d)
            zf.unlink()
    return target


def extract_london_fix_window(df: pd.DataFrame, is_ticks: bool) -> dict[str, dict]:
    """Extract 15:40..16:35 Europe/London per-second bid/ask mid for DESC days."""
    if df.empty:
        return {}
    t_ns = df["time_utc_ns"].to_numpy(np.int64)
    keep = t_ns < HOLDOUT_UTC.value
    df = df.loc[keep]
    if df.empty:
        return {}
    ts = pd.DatetimeIndex(pd.to_datetime(df["time_utc_ns"].to_numpy(np.int64), unit="ns", utc=True))
    ldn = ts.tz_convert("Europe/London")
    # Window 15:40..16:35 London time
    sec_day = ldn.hour * 3600 + ldn.minute * 60 + ldn.second
    m = (sec_day >= 15 * 3600 + 40 * 60) & (sec_day <= 16 * 3600 + 35 * 60) & (ldn.dayofweek < 5)
    if not m.any():
        return {}
    sub = pd.DataFrame({
        "day": ldn[m].strftime("%Y-%m-%d").to_numpy(),
        "ymd": (ldn[m].year * 10000 + ldn[m].month * 100 + ldn[m].day).to_numpy(np.int32),
        "sec": sec_day[m].to_numpy(np.int32),
        "bid": df["bid"].to_numpy(np.float64)[m],
        "ask": df["ask"].to_numpy(np.float64)[m],
    })
    sub = sub[(sub["bid"] > 0) & (sub["ask"] >= sub["bid"])]
    out: dict[str, dict] = {}
    for day_str, grp in sub.groupby("day"):
        ymd = int(grp["ymd"].iloc[0])
        if not is_desc_ymd(ymd):
            continue
        # Last quote per second
        g_sec = grp.groupby("sec", sort=True).last()
        s_idx = g_sec.index.to_numpy(np.int32)
        b_arr = g_sec["bid"].to_numpy(np.float64)
        a_arr = g_sec["ask"].to_numpy(np.float64)
        out[day_str] = {"ymd": ymd, "sec": s_idx, "bid": b_arr, "ask": a_arr}
    return out


def quote_at(d: dict, target_sec: int, max_stale: int = 30) -> tuple[float, float] | None:
    s = d["sec"]
    pos = int(np.searchsorted(s, target_sec, side="right")) - 1
    if pos < 0 or target_sec - int(s[pos]) > max_stale:
        return None
    return float(d["bid"][pos]), float(d["ask"][pos])


def mark_eom_days(days_list: list[str]) -> set[str]:
    """Identify last business day of each calendar month (from actual weekday calendar)."""
    eom = set()
    for ds in days_list:
        dt = pd.Timestamp(ds)
        nxt = dt + pd.Timedelta(days=1)
        while nxt.dayofweek >= 5:
            nxt += pd.Timedelta(days=1)
        if nxt.month != dt.month:
            eom.add(ds)
    return eom


def summarize(rows: list[dict]) -> dict | None:
    if len(rows) < 10:
        return None
    df = pd.DataFrame(rows)
    n = len(df)
    nb = df["lin_net_bps"].to_numpy(np.float64)
    ev90 = df["ev90_pct"].to_numpy(np.float64)
    ev74 = df["ev74_pct"].to_numpy(np.float64)
    wr = float((df["dir_win"] == 1).mean())
    tie = float((df["dir_win"] == 0).mean())
    mu_lin = float(nb.mean())
    sd_lin = float(nb.std(ddof=1)) if n > 1 else 0.0
    t_lin = mu_lin / (sd_lin / np.sqrt(n)) if sd_lin > 0 else 0.0
    mu_ev90 = float(ev90.mean())
    sd_ev90 = float(ev90.std(ddof=1)) if n > 1 else 0.0
    t_ev90 = mu_ev90 / (sd_ev90 / np.sqrt(n)) if sd_ev90 > 0 else 0.0
    m_ea = (df["ymd"].to_numpy() // 10000) < 2023
    return {
        "n": int(n),
        "wr_pct": round(wr * 100, 2),
        "tie_pct": round(tie * 100, 2),
        "spread_bps": round(float(df["sp_bps"].mean()), 2),
        "lin_gross_bps": round(float(df["lin_gross_bps"].mean()), 2),
        "lin_net_bps": round(mu_lin, 2),
        "t_lin": round(t_lin, 3),
        "ev90_pct": round(mu_ev90, 2),
        "t_ev90": round(t_ev90, 3),
        "ev74_pct": round(float(ev74.mean()), 2),
        "ea_ev90": round(float(ev90[m_ea].mean()), 2) if m_ea.any() else None,
        "la_ev90": round(float(ev90[~m_ea].mean()), 2) if (~m_ea).any() else None,
        "ea_lin": round(float(nb[m_ea].mean()), 2) if m_ea.any() else None,
        "la_lin": round(float(nb[~m_ea].mean()), 2) if (~m_ea).any() else None,
    }


def main() -> None:
    t0 = time.time()
    windows: dict[str, dict] = {}

    # 1) 2018-2022 s1 parquets (newly uploaded!)
    for pf in download_s1_gbp():
        df = pd.read_parquet(pf, columns=["time_utc_ns", "bid", "ask"])
        w = extract_london_fix_window(df, is_ticks=False)
        windows.update(w)
        del df; gc.collect()
    print(f"[S1 2018-2022] DESC windows={len(windows)}", flush=True)

    # 2) 2023-2026-09 ticks parquet (stream by row group to keep RAM low)
    import pyarrow.parquet as pq
    pf_t = pq.ParquetFile(download_2326())
    for g in range(pf_t.num_row_groups):
        tb = pf_t.read_row_group(g, columns=["time_utc_ns", "bid", "ask"]).to_pandas()
        w = extract_london_fix_window(tb, is_ticks=True)
        windows.update(w)
        del tb
    gc.collect()
    print(f"[ALL 2018-2026-09] DESC windows={len(windows)}", flush=True)

    # Note: trade direction = fade the 15:45->16:00 UK pre-fix move (matching Block B: POST_15m reversal!)
    # Check both FADE_PREFIX (contra 15:45->16:00) and SHORT_FIX (unconditional short) across lat=1s,5s,60s & h=60s,300s,900s,1800s
    eom_set = mark_eom_days(sorted(windows.keys()))
    n_eom = len(eom_set)
    print(f"[EOM] DESC EOM days={n_eom} vs NON_EOM={len(windows) - n_eom}", flush=True)

    results = []
    sec_1545 = 15 * 3600 + 45 * 60
    sec_1600 = 16 * 3600

    for grp_name, is_eom_flag in (("EOM", True), ("NON_EOM", False)):
        for lat in (1, 5, 60):
            for h in (60, 300, 900, 1800):
                rows_fade = []
                rows_short = []
                for ds, d in windows.items():
                    if (ds in eom_set) != is_eom_flag:
                        continue
                    q_pre = quote_at(d, sec_1545)
                    q_fix = quote_at(d, sec_1600)
                    q_in = quote_at(d, sec_1600 + lat)
                    q_out = quote_at(d, sec_1600 + lat + h)
                    if not (q_pre and q_fix and q_in and q_out):
                        continue
                    mid_pre = 0.5 * (q_pre[0] + q_pre[1])
                    mid_fix = 0.5 * (q_fix[0] + q_fix[1])
                    if mid_fix == mid_pre:
                        continue
                    side_fade = -1 if mid_fix > mid_pre else 1
                    mid_in = 0.5 * (q_in[0] + q_in[1])
                    mid_out = 0.5 * (q_out[0] + q_out[1])
                    sp_bps = ((q_in[1] - q_in[0]) / mid_in) * 1e4

                    for side, bucket in ((side_fade, rows_fade), (-1, rows_short)):
                        gross_bps = side * (mid_out / mid_in - 1.0) * 1e4
                        # Real bid/ask fill
                        if side == 1:
                            net_bps = (q_out[0] / q_in[1] - 1.0) * 1e4
                        else:
                            net_bps = (q_in[0] / q_out[1] - 1.0) * 1e4
                        diff = side * (mid_out - mid_in)
                        win = 1 if diff > 0 else (0 if diff == 0 else -1)
                        # Binary EV with tie refund: win=+payout, tie=0, lose=-100%
                        ev90 = 90.0 if win == 1 else (0.0 if win == 0 else -100.0)
                        ev74 = 74.0 if win == 1 else (0.0 if win == 0 else -100.0)
                        bucket.append({
                            "ymd": d["ymd"], "sp_bps": sp_bps,
                            "lin_gross_bps": gross_bps, "lin_net_bps": net_bps,
                            "dir_win": win, "ev90_pct": ev90, "ev74_pct": ev74,
                        })
                for rule, bucket in (("FADE_PREFIX_15M", rows_fade), ("SHORT_FIX_1600", rows_short)):
                    s = summarize(bucket)
                    if s:
                        results.append({"grupo": grp_name, "regla": rule, "lat_s": lat, "h_s": h, **s})

    payload = {
        "generado_utc": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ"),
        "corte_estricto": "SOLO DESC A5 (< 2026-10-01); cero REP y cero HOLDOUT",
        "elapsed_s": round(time.time() - t0, 1),
        "n_windows_desc": len(windows),
        "n_eom_desc": n_eom,
        "rows": results,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\n[SAVED] {OUT_JSON} ({OUT_JSON.stat().st_size} B) in {time.time()-t0:.1f}s", flush=True)
    for r in sorted([x for x in results if x["grupo"] == "EOM"], key=lambda x: x["t_ev90"], reverse=True)[:12]:
        print(f"  {r['grupo']:7s} {r['regla']:15s} lat={r['lat_s']:2d}s h={r['h_s']:4d}s | n={r['n']:2d} WR={r['wr_pct']:5.1f}% tie={r['tie_pct']:4.1f}% sp={r['spread_bps']:.2f}bp lin={r['lin_net_bps']:+5.2f}bp(t={r['t_lin']:+5.2f}) EV90={r['ev90_pct']:+6.1f}%(t={r['t_ev90']:+5.2f}) EV74={r['ev74_pct']:+6.1f}% | ea/la={r['ea_ev90']}/{r['la_ev90']}")


if __name__ == "__main__":
    main()
