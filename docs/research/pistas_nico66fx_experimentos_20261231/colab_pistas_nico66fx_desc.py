#!/usr/bin/env python3
"""Colab CPU/T4 — Track 2 of nico66fx experiments: DAX XETRA auction + HELIOS 5-market H1 Long/Short + DUAL XAU/DAX.

STRICTLY A5 DESC ONLY (< 2026-09-30T22:00:00Z); ZERO REP, ZERO HOLDOUT, ZERO >= 2026-10-01.
Real Dukascopy bid/ask M1 execution (entry LONG at ask, exit at bid; SHORT at bid, exit at ask).
DEUIDXEUR strictly verified as UTC -> Europe/Berlin (F-DATO-M1DK-RELOJ-DAX-UTC).
"""
from __future__ import annotations

import gc
import hashlib
import json
import math
import shutil
import subprocess
import time
from collections import defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

OUT_JSON = Path("/content/pistas_nico66fx_t2_desc.json")
DATA_DIR = Path("/content/n66fx_data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

HOLDOUT_UTC_NS = int(pd.Timestamp("2026-09-30T22:00:00Z").value)
BERLIN_TZ = ZoneInfo("Europe/Berlin")
LDN_TZ = ZoneInfo("Europe/London")
NY_TZ = ZoneInfo("America/New_York")

A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}


def a5_meses(anio: int) -> dict[int, str]:
    if anio not in _A5_CACHE:
        sem = int.from_bytes(hashlib.sha256(f"{A5_SEMILLA}:{int(anio)}".encode()).digest()[:8], "little")
        perm = np.random.default_rng(sem).permutation(np.arange(1, 13))
        out, i = {}, 0
        for nombre, k in A5_REPARTO:
            for m in perm[i:i + k]:
                out[int(m)] = nombre
            i += k
        _A5_CACHE[anio] = out
    return _A5_CACHE[anio]


def is_desc_ymd(ymd: int) -> bool:
    y, m = ymd // 10000, (ymd // 100) % 100
    if ymd >= 20261001 or y < 2016:
        return False
    return a5_meses(y)[m] == "DESC"


def one_sided_p(t_val: float) -> float:
    return 0.5 * math.erfc(t_val / math.sqrt(2.0))


def dl_file(slug: str, fname: str, dest: Path) -> Path:
    dest.mkdir(parents=True, exist_ok=True)
    target = dest / fname
    if target.exists():
        return target
    print(f"  DL {slug} :: {fname}", flush=True)
    for attempt in range(3):
        r = subprocess.run(
            ["kaggle", "datasets", "download", "-d", slug, "-f", fname, "-p", str(dest), "--force"],
            capture_output=True, text=True,
        )
        if r.returncode == 0:
            break
        time.sleep(5 * (attempt + 1))
    else:
        raise RuntimeError(f"Download failed {slug}/{fname}: {r.stdout[-300:]} {r.stderr[-300:]}")
    zf = dest / f"{fname}.zip"
    if zf.exists():
        import zipfile
        with zipfile.ZipFile(zf, "r") as z:
            z.extractall(dest)
        zf.unlink()
    matches = list(dest.rglob(fname))
    if not matches:
        raise FileNotFoundError(f"Missing {fname} under {dest}")
    return matches[0]


def list_kaggle_files(slug: str) -> list[str]:
    r = subprocess.run(["kaggle", "datasets", "files", slug, "--csv"], capture_output=True, text=True)
    if r.returncode != 0:
        return []
    lines = [ln.strip() for ln in r.stdout.splitlines() if ln.strip()]
    out = []
    for ln in lines[1:]:
        out.append(ln.split(",")[0])
    return out


def download_helios_m1() -> dict[str, Path]:
    paths: dict[str, Path] = {}
    # DAX from edgelab-dukascopy-deuidxeur
    paths["DEUIDXEUR"] = dl_file("nicolasbuttaro/edgelab-dukascopy-deuidxeur", "DEUIDXEUR_m1.parquet", DATA_DIR)

    # Check exact filenames inside edgelab-dukascopy-m1-20261222
    m1_slug = "nicolasbuttaro/edgelab-dukascopy-m1-20261222"
    flist = list_kaggle_files(m1_slug)
    print(f"  {m1_slug} files count: {len(flist)}", flush=True)
    targets = {
        "XAUUSD": ("xauusd", "gold"),
        "BRENT": ("brent", "wti", "oil"),
        "EURUSD": ("eurusd",),
        "GBPJPY": ("gbpjpy",),
    }
    for sym, keys in targets.items():
        match = None
        for f in flist:
            fl = f.lower()
            if fl.endswith(".parquet") and any(k in fl for k in keys):
                match = f
                break
        if match:
            paths[sym] = dl_file(m1_slug, match, DATA_DIR)
        else:
            print(f"  [WARN] No match for {sym} in {m1_slug}; trying fallback", flush=True)
    # Fallback for EURUSD if needed
    if "EURUSD" not in paths:
        paths["EURUSD"] = dl_file("nicolasbuttaro/edgelab-dukascopy-6e-eurusd", "EURUSD_m1.parquet", DATA_DIR)
    return paths


def load_m1_desc(fp: Path) -> pd.DataFrame:
    df = pd.read_parquet(fp)
    cols = {c.lower(): c for c in df.columns}
    tcol = cols.get("time_utc_ns") or cols.get("ts_utc_ns") or cols.get("time") or cols.get("timestamp")
    ts_raw = df[tcol]
    if pd.api.types.is_datetime64_any_dtype(ts_raw):
        dt = pd.to_datetime(ts_raw, utc=True)
    else:
        arr = ts_raw.to_numpy(np.int64)
        unit = "ns" if arr[0] > 10**15 else ("ms" if arr[0] > 10**11 else "s")
        dt = pd.to_datetime(arr, unit=unit, utc=True)

    m_cut = dt.view("int64") < HOLDOUT_UTC_NS
    out = pd.DataFrame({
        "dt": dt[m_cut],
        "bo": df[cols["bid_open"]].to_numpy(np.float64)[m_cut],
        "bh": df[cols["bid_high"]].to_numpy(np.float64)[m_cut],
        "bl": df[cols["bid_low"]].to_numpy(np.float64)[m_cut],
        "bc": df[cols["bid_close"]].to_numpy(np.float64)[m_cut],
        "ao": df[cols["ask_open"]].to_numpy(np.float64)[m_cut],
        "ah": df[cols["ask_high"]].to_numpy(np.float64)[m_cut],
        "al": df[cols["ask_low"]].to_numpy(np.float64)[m_cut],
        "ac": df[cols["ask_close"]].to_numpy(np.float64)[m_cut],
    })
    out = out[(out["bo"] > 0) & (out["ao"] >= out["bo"])].dropna().sort_values("dt").drop_duplicates("dt")
    ymd = (out["dt"].dt.year * 10000 + out["dt"].dt.month * 100 + out["dt"].dt.day).to_numpy(np.int64)
    out["ymd"] = ymd
    out["is_desc"] = [is_desc_ymd(int(x)) for x in ymd]
    # Keep DESC only for evaluation (also drop weekends)
    out = out[out["dt"].dt.dayofweek < 5].reset_index(drop=True)
    return out


def summarise_trades(trades: list[dict]) -> dict:
    if not trades:
        return {"n": 0}
    n = len(trades)
    bps = np.array([t["net_bps"] for t in trades], dtype=np.float64)
    gbps = np.array([t["gross_bps"] for t in trades], dtype=np.float64)
    r_arr = np.array([t["r_net"] for t in trades], dtype=np.float64)
    wins = int((bps > 0).sum())
    by_day_bps: dict[int, list[float]] = defaultdict(list)
    by_day_r: dict[int, list[float]] = defaultdict(list)
    for t in trades:
        by_day_bps[t["ymd"]].append(t["net_bps"])
        by_day_r[t["ymd"]].append(t["r_net"])
    d_bps = np.array([np.mean(v) for v in by_day_bps.values()])
    d_r = np.array([np.mean(v) for v in by_day_r.values()])

    def tstat(x: np.ndarray) -> float:
        if len(x) < 3:
            return 0.0
        s = float(np.std(x, ddof=1))
        return float(np.mean(x) / (s / math.sqrt(len(x)))) if s > 0 else 0.0

    y_min = min(t["ymd"] // 10000 for t in trades)
    y_max = max(t["ymd"] // 10000 for t in trades)
    est_m = max(1.0, (y_max - y_min + 1) * 7.0 - (2.0 if y_max == 2026 else 0.0))
    t_cl = tstat(d_bps)
    # Profit factor
    pos = bps[bps > 0].sum()
    neg = -bps[bps < 0].sum()
    pf = float(pos / neg) if neg > 0 else 0.0
    return {
        "n": n,
        "n_days": len(by_day_bps),
        "ops_mes_est": round(n / est_m, 2),
        "wr_pct": round(100.0 * wins / n, 2),
        "gross_bps": round(float(gbps.mean()), 3),
        "net_bps": round(float(bps.mean()), 3),
        "cost_bps": round(float((gbps - bps).mean()), 3),
        "r_net": round(float(r_arr.mean()), 4),
        "pf": round(pf, 3),
        "t_cl_bps": round(t_cl, 3),
        "p_cl_bps": round(one_sided_p(t_cl), 5),
        "t_cl_r": round(tstat(d_r), 3),
        "_day_bps": {int(d): float(np.mean(v)) for d, v in by_day_bps.items()},
        "_day_r": {int(d): float(np.mean(v)) for d, v in by_day_r.items()},
    }


def dax_xetra_tests(df_m1: pd.DataFrame) -> tuple[dict, dict, dict]:
    """T2A: DAX XETRA close (17:30 CET) and open absorption (09:00-09:29 CET) with clock sanity."""
    d_ber = df_m1["dt"].dt.tz_convert(BERLIN_TZ)
    mod = (d_ber.dt.hour * 60 + d_ber.dt.minute).to_numpy(np.int32)
    rng = ((df_m1["bh"] - df_m1["bl"]) / df_m1["bc"] * 1e4).to_numpy(np.float64)
    # Clock sanity: 09:00-09:15 CET mean M1 range vs 06:00-06:15 CET
    m09 = rng[(mod >= 9 * 60) & (mod < 9 * 60 + 15)].mean()
    m06 = rng[(mod >= 6 * 60) & (mod < 6 * 60 + 15)].mean()
    m15 = rng[(mod >= 15 * 60 + 30) & (mod < 15 * 60 + 45)].mean()
    clock_sanity = {"range_bps_0600_cet": round(float(m06), 3), "range_bps_0900_cet": round(float(m09), 3), "range_bps_1530_cet": round(float(m15), 3), "ratio_09_vs_06": round(float(m09 / max(m06, 1e-9)), 2)}
    print("  [DAX CLOCK SANITY]", clock_sanity, flush=True)

    # Index by (ymd, mod)
    df = df_m1.copy()
    df["mod"] = mod
    df["mid_c"] = 0.5 * (df["bc"] + df["ac"])
    # Build fast dict of day -> Series indexed by mod
    days = {}
    for ymd, grp in df.groupby("ymd"):
        # Deduplicate mod keeping last
        g = grp.drop_duplicates("mod", keep="last").set_index("mod")
        days[int(ymd)] = g

    ymds = sorted(days.keys())
    prim, ctrl = {}, {}

    def run_event(name: str, pre_m1: int, pre_m2: int, ent_m: int, exit_ms: list[int], is_control: bool = False):
        hist_abs = []
        tr_fade = {ex: [] for ex in exit_ms}
        tr_cont = {ex: [] for ex in exit_ms}
        tr_weak = {ex: [] for ex in exit_ms}
        for ymd in ymds:
            g = days[ymd]
            if pre_m1 not in g.index or pre_m2 not in g.index or ent_m not in g.index:
                continue
            r_pre = float(g.at[pre_m2, "mid_c"] / g.at[pre_m1, "mid_c"] - 1.0)
            ar = abs(r_pre)
            strong = False
            if len(hist_abs) >= 20:
                thr = float(np.quantile(hist_abs[-60:], 0.75))
                strong = ar > thr
            hist_abs.append(ar)
            if not is_desc_ymd(ymd) or len(hist_abs) < 21 or r_pre == 0:
                continue
            sgn = 1 if r_pre > 0 else -1
            for ex in exit_ms:
                if ex not in g.index:
                    continue
                for mode, direction, bucket in (
                    ("FADE", -sgn, tr_fade if strong else tr_weak),
                    ("CONT", sgn, tr_cont if strong else None),
                ):
                    if bucket is None:
                        continue
                    if direction == 1:
                        net_bps = float((g.at[ex, "bc"] / g.at[ent_m, "ao"] - 1.0) * 1e4)
                        gr_bps = float((g.at[ex, "mid_c"] / (0.5 * (g.at[ent_m, "bo"] + g.at[ent_m, "ao"])) - 1.0) * 1e4)
                    else:
                        net_bps = float((1.0 - g.at[ex, "ac"] / g.at[ent_m, "bo"]) * 1e4)
                        gr_bps = float((1.0 - g.at[ex, "mid_c"] / (0.5 * (g.at[ent_m, "bo"] + g.at[ent_m, "ao"]))) * 1e4)
                    bucket[ex].append({"ymd": ymd, "net_bps": net_bps, "gross_bps": gr_bps, "r_net": net_bps / 50.0})
        dst = ctrl if is_control else prim
        for ex in exit_ms:
            dst[f"{name}_FADE_TO_{ex // 60:02d}{ex % 60:02d}"] = summarise_trades(tr_fade[ex])
            dst[f"{name}_CONT_TO_{ex // 60:02d}{ex % 60:02d}"] = summarise_trades(tr_cont[ex])
            if not is_control:
                ctrl[f"{name}_WEAK_FADE_TO_{ex // 60:02d}{ex % 60:02d}"] = summarise_trades(tr_weak[ex])

    # XETRA close 17:30 CET
    run_event("T2A_DAX_XETRA_CLS", 16 * 60 + 45, 17 * 60 + 29, 17 * 60 + 30, [18 * 60 + 30, 20 * 60], False)
    run_event("T2A_DAX_PLC1500", 14 * 60 + 15, 14 * 60 + 59, 15 * 60, [16 * 60, 17 * 60 + 30], True)
    # XETRA open absorption 09:00-09:29 CET
    run_event("T2A_DAX_OPEN_ABS", 9 * 60, 9 * 60 + 29, 9 * 60 + 30, [11 * 60 + 30, 13 * 60 + 30], False)
    run_event("T2A_DAX_PLC1200", 11 * 60 + 30, 11 * 60 + 59, 12 * 60, [14 * 60, 16 * 60], True)
    return clock_sanity, prim, ctrl


def resample_h1(df_m1: pd.DataFrame) -> pd.DataFrame:
    d = df_m1.set_index("dt")
    h1 = d.resample("1h").agg({
        "bo": "first", "bh": "max", "bl": "min", "bc": "last",
        "ao": "first", "ah": "max", "al": "min", "ac": "last",
    }).dropna().reset_index()
    h1["mo"] = 0.5 * (h1["bo"] + h1["ao"])
    h1["mh"] = 0.5 * (h1["bh"] + h1["ah"])
    h1["ml"] = 0.5 * (h1["bl"] + h1["al"])
    h1["mc"] = 0.5 * (h1["bc"] + h1["ac"])
    h1["ema200"] = h1["mc"].ewm(span=200, adjust=False).mean()
    prev_mc = h1["mc"].shift(1)
    tr = np.maximum(h1["mh"] - h1["ml"], np.maximum((h1["mh"] - prev_mc).abs(), (h1["ml"] - prev_mc).abs()))
    h1["atr14"] = tr.rolling(14, min_periods=14).mean()
    rng = (h1["mh"] - h1["ml"]).replace(0.0, np.nan)
    h1["ibs"] = (h1["mc"] - h1["ml"]) / rng
    h1["ret"] = h1["mc"].pct_change()
    h1["abs_ret_p75"] = h1["ret"].abs().shift(1).rolling(60 * 12, min_periods=200).quantile(0.75)
    # 12h prior extremes (shift 1 strict)
    h1["hi12"] = h1["mh"].shift(1).rolling(12, min_periods=12).max()
    h1["lo12"] = h1["ml"].shift(1).rolling(12, min_periods=12).min()
    h1["ymd"] = (h1["dt"].dt.year * 10000 + h1["dt"].dt.month * 100 + h1["dt"].dt.day).to_numpy(np.int64)
    h1["is_desc"] = [is_desc_ymd(int(x)) for x in h1["ymd"]]
    return h1


def sim_h1_trade(h1: pd.DataFrame, i_ent: int, direction: int, sl_atr: float, tp_atr: float, max_bars: int, flat_ny_hour: int | None = None) -> dict | None:
    """Strict causal entry at open of bar i_ent using bid/ask; worst-case SL-first if both SL and TP hit in same bar."""
    n = len(h1)
    if i_ent >= n - 1:
        return None
    atr = float(h1.at[i_ent - 1, "atr14"])
    if not np.isfinite(atr) or atr <= 0:
        return None
    ymd = int(h1.at[i_ent, "ymd"])
    if not is_desc_ymd(ymd):
        return None
    bo = h1["bo"].to_numpy()
    ao = h1["ao"].to_numpy()
    bh = h1["bh"].to_numpy()
    bl = h1["bl"].to_numpy()
    bc = h1["bc"].to_numpy()
    ah = h1["ah"].to_numpy()
    al = h1["al"].to_numpy()
    ac = h1["ac"].to_numpy()
    mc = h1["mc"].to_numpy()
    mo = h1["mo"].to_numpy()

    if direction == 1:
        ent = float(ao[i_ent])
        ent_m = float(mo[i_ent])
        sl_p = ent - sl_atr * atr
        tp_p = ent + tp_atr * atr if tp_atr > 0 else float("inf")
        ex_p = float(bc[min(i_ent + max_bars - 1, n - 1)])
        ex_m = float(mc[min(i_ent + max_bars - 1, n - 1)])
        for j in range(i_ent, min(i_ent + max_bars, n)):
            if bl[j] <= sl_p:
                ex_p = min(sl_p, float(bo[j])) if j > i_ent else sl_p
                ex_m = ex_p
                break
            if bh[j] >= tp_p:
                ex_p = tp_p
                ex_m = tp_p
                break
            if flat_ny_hour is not None and j > i_ent:
                hr_ny = h1.at[j, "dt"].tz_convert(NY_TZ).hour
                if hr_ny >= flat_ny_hour:
                    ex_p = float(bc[j])
                    ex_m = float(mc[j])
                    break
        net_bps = (ex_p / ent - 1.0) * 1e4
        gr_bps = (ex_m / ent_m - 1.0) * 1e4
        r_net = (ex_p - ent) / (sl_atr * atr)
    else:
        ent = float(bo[i_ent])
        ent_m = float(mo[i_ent])
        sl_p = ent + sl_atr * atr
        tp_p = ent - tp_atr * atr if tp_atr > 0 else 0.0
        ex_p = float(ac[min(i_ent + max_bars - 1, n - 1)])
        ex_m = float(mc[min(i_ent + max_bars - 1, n - 1)])
        for j in range(i_ent, min(i_ent + max_bars, n)):
            if ah[j] >= sl_p:
                ex_p = max(sl_p, float(ao[j])) if j > i_ent else sl_p
                ex_m = ex_p
                break
            if al[j] <= tp_p:
                ex_p = tp_p
                ex_m = tp_p
                break
            if flat_ny_hour is not None and j > i_ent:
                hr_ny = h1.at[j, "dt"].tz_convert(NY_TZ).hour
                if hr_ny >= flat_ny_hour:
                    ex_p = float(ac[j])
                    ex_m = float(mc[j])
                    break
        net_bps = (1.0 - ex_p / ent) * 1e4
        gr_bps = (1.0 - ex_m / ent_m) * 1e4
        r_net = (ent - ex_p) / (sl_atr * atr)
    return {"ymd": ymd, "net_bps": float(net_bps), "gross_bps": float(gr_bps), "r_net": float(r_net)}


def helios_5mkt_tests(sym: str, h1: pd.DataFrame) -> dict[str, list[dict]]:
    """Returns trade lists for Long & Short separately across the 3 H1 families."""
    out: dict[str, list[dict]] = defaultdict(list)
    n = len(h1)
    mc = h1["mc"].to_numpy()
    ema = h1["ema200"].to_numpy()
    ibs = h1["ibs"].to_numpy()
    ret = h1["ret"].to_numpy()
    thr = h1["abs_ret_p75"].to_numpy()
    hi12 = h1["hi12"].to_numpy()
    lo12 = h1["lo12"].to_numpy()
    dts_ldn_h = h1["dt"].dt.tz_convert(LDN_TZ).dt.hour.to_numpy()
    dts_ny_h = h1["dt"].dt.tz_convert(NY_TZ).dt.hour.to_numpy()
    is_desc_arr = h1["is_desc"].to_numpy()

    last_pb_l = last_pb_s = last_re_l = last_re_s = -10
    for i in range(210, n - 1):
        if not is_desc_arr[i]:
            continue
        # Family 1: H1 Trend-Pullback (EMA200 + IBS <0.20 / >0.80), cooldown 4 bars
        if np.isfinite(ibs[i - 1]) and np.isfinite(ema[i - 1]):
            if mc[i - 1] > ema[i - 1] and ibs[i - 1] < 0.20 and (i - last_pb_l >= 4):
                tr = sim_h1_trade(h1, i, 1, 1.5, 2.0, 24)
                if tr:
                    out["PB_LONG"].append(tr)
                    last_pb_l = i
            elif mc[i - 1] < ema[i - 1] and ibs[i - 1] > 0.80 and (i - last_pb_s >= 4):
                tr = sim_h1_trade(h1, i, -1, 1.5, 2.0, 24)
                if tr:
                    out["PB_SHORT"].append(tr)
                    last_pb_s = i
        # Family 2: H1 Range-Expansion 12h (DUAL XAU / DAX intraday flat <= 16:00 NY)
        if np.isfinite(hi12[i - 1]) and (8 <= dts_ldn_h[i] <= 17):
            if mc[i - 1] > hi12[i - 1] and (i - last_re_l >= 6):
                tr = sim_h1_trade(h1, i, 1, 1.0, 2.0, 12, flat_ny_hour=16)
                if tr:
                    out["RE12_LONG"].append(tr)
                    last_re_l = i
            elif mc[i - 1] < lo12[i - 1] and (i - last_re_s >= 6):
                tr = sim_h1_trade(h1, i, -1, 1.0, 2.0, 12, flat_ny_hour=16)
                if tr:
                    out["RE12_SHORT"].append(tr)
                    last_re_s = i
        # Family 3: Session-Close H1 Mean-Reversion (16:00 UK or 16:00 NY, |ret| > rolling p75)
        if np.isfinite(thr[i - 1]) and abs(ret[i - 1]) > thr[i - 1]:
            if dts_ldn_h[i] == 16 or dts_ny_h[i] == 16:
                direction = -1 if ret[i - 1] > 0 else 1
                tr = sim_h1_trade(h1, i, direction, 1.5, 0.0, 4)
                if tr:
                    out["SC_FADE_LONG" if direction == 1 else "SC_FADE_SHORT"].append(tr)
    return out


def compute_max_null(primary_raw: dict[str, dict], n_perms: int = 10_000, seed: int = 20261231) -> dict:
    keys = [k for k, v in primary_raw.items() if v.get("n_days", 0) >= 20 and "_day_bps" in v]
    if not keys:
        return {"n_cells": 0}
    all_days = sorted({d for k in keys for d in primary_raw[k]["_day_bps"]})
    d_idx = {d: i for i, d in enumerate(all_days)}
    D, K = len(all_days), len(keys)
    M = np.zeros((D, K))
    present = np.zeros((D, K))
    obs_t = np.zeros(K)
    for j, k in enumerate(keys):
        for d, val in primary_raw[k]["_day_bps"].items():
            M[d_idx[d], j] = val
            present[d_idx[d], j] = 1.0
        obs_t[j] = float(primary_raw[k]["t_cl_bps"])
    cnt = present.sum(axis=0)
    sum_sq = (M ** 2).sum(axis=0)
    rng = np.random.default_rng(seed)
    max_z = np.empty(n_perms)
    for st in range(0, n_perms, 500):
        b = min(500, n_perms - st)
        S = rng.choice([-1.0, 1.0], size=(b, D)) @ M
        mean = S / cnt
        var = np.maximum((sum_sq - cnt * mean ** 2) / np.maximum(cnt - 1.0, 1.0), 1e-12)
        max_z[st:st + b] = (mean / np.sqrt(var / cnt)).max(axis=1)
    q95 = float(np.quantile(max_z, 0.95))
    q99 = float(np.quantile(max_z, 0.99))
    surv = [{"cell": keys[j], "t_cl_bps": round(obs_t[j], 3), "p_max_null": round(float((1 + np.sum(max_z >= obs_t[j])) / (n_perms + 1)), 5)} for j in range(K) if obs_t[j] > q95]
    return {"n_cells": K, "n_days_union": D, "n_perms": n_perms, "mean_max": round(float(max_z.mean()), 3), "q95_max_null": round(q95, 3), "q99_max_null": round(q99, 3), "survivors_gt_q95": sorted(surv, key=lambda x: -x["t_cl_bps"])}


def strip_private(d: dict) -> dict:
    return {k: v for k, v in d.items() if not k.startswith("_")}


def main() -> None:
    t0 = time.time()
    print("=== TRACK 2 NICO66FX: DAX XETRA + HELIOS 5-MARKET H1 L/S + DUAL XAU/DAX (DESC ONLY) ===", flush=True)
    paths = download_helios_m1()
    print("  Loaded paths:", {k: v.name for k, v in paths.items()}, flush=True)

    primary_raw: dict[str, dict] = {}
    controls_raw: dict[str, dict] = {}
    clock_sanity = {}
    basket_long: dict[str, list[dict]] = defaultdict(list)
    basket_short: dict[str, list[dict]] = defaultdict(list)
    rows_covered = {}

    for sym, fp in paths.items():
        print(f"\n  Processing {sym} ({fp.name})...", flush=True)
        df_m1 = load_m1_desc(fp)
        rows_covered[sym] = {"m1_rows_pre_oct": len(df_m1), "desc_days": int(df_m1.loc[df_m1["is_desc"], "ymd"].nunique())}
        if sym == "DEUIDXEUR":
            clock_sanity, p_dax, c_dax = dax_xetra_tests(df_m1)
            primary_raw.update(p_dax)
            controls_raw.update(c_dax)
        h1 = resample_h1(df_m1)
        del df_m1
        gc.collect()
        trs_map = helios_5mkt_tests(sym, h1)
        for k, trs in trs_map.items():
            primary_raw[f"T2B_{sym}_{k}"] = summarise_trades(trs)
            fam = k.rsplit("_", 1)[0]
            if k.endswith("_LONG"):
                basket_long[fam].extend(trs)
            else:
                basket_short[fam].extend(trs)
        del h1
        gc.collect()

    # Build combined 5L + 5S baskets & measure daily Long vs Short correlation
    ls_corr = {}
    all_l, all_s = [], []
    for fam in ("PB", "RE12", "SC_FADE"):
        tl, ts = basket_long[fam], basket_short[fam]
        all_l.extend(tl)
        all_s.extend(ts)
        primary_raw[f"T2B_HELIOS_5L_{fam}"] = summarise_trades(tl)
        primary_raw[f"T2B_HELIOS_5S_{fam}"] = summarise_trades(ts)
        primary_raw[f"T2B_HELIOS_5L5S_{fam}"] = summarise_trades(tl + ts)
        dl = pd.Series(primary_raw[f"T2B_HELIOS_5L_{fam}"].get("_day_r", {}))
        ds = pd.Series(primary_raw[f"T2B_HELIOS_5S_{fam}"].get("_day_r", {}))
        if len(dl) > 10 and len(ds) > 10:
            al = pd.concat([dl, ds], axis=1).fillna(0.0)
            ls_corr[fam] = round(float(al.iloc[:, 0].corr(al.iloc[:, 1])), 3)
    primary_raw["T2B_HELIOS_ALL_5L5S"] = summarise_trades(all_l + all_s)

    max_null = compute_max_null(primary_raw, n_perms=10_000)
    print("\nMAX_NULL:", json.dumps(max_null), flush=True)

    top15 = sorted([(k, strip_private(v)) for k, v in primary_raw.items() if v.get("n", 0) > 0], key=lambda kv: -kv[1]["t_cl_bps"])[:15]
    out = {
        "generado_utc": pd.Timestamp.now("UTC").isoformat(),
        "particion": "SOLO DESC A5 (< 2026-09-30T22:00:00Z); CERO REP, CERO HOLDOUT, CERO >= 2026-10-01",
        "elapsed_s": round(time.time() - t0, 1),
        "rows_covered": rows_covered,
        "dax_clock_sanity": clock_sanity,
        "long_vs_short_daily_corr": ls_corr,
        "max_null_10k_day_clustered": max_null,
        "top_15_primarios": [{"cell": k, **v} for k, v in top15],
        "primarios": {k: strip_private(v) for k, v in primary_raw.items()},
        "controles": {k: strip_private(v) for k, v in controls_raw.items()},
    }
    OUT_JSON.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[SAVED] {OUT_JSON} ({OUT_JSON.stat().st_size} B) in {out['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
