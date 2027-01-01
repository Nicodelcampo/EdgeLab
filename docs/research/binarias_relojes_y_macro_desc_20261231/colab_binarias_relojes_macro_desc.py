#!/usr/bin/env python3
"""Colab DESC Study: 4 familias nuevas de Binarias (Macro 08:30/10:00 NY, ECB 14:15 CET, FOMC, LBMA Gold).

STRICTLY A5 DESC ONLY (< 2026-09-30T22:00:00Z). ZERO REP, ZERO HOLDOUT.
Usa timestamps exactos de /content/calendario_usd_tier1.csv.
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
OUT_JSON = Path("/content/binarias_relojes_macro_desc.json")
CAL_PATH = Path("/content/calendario_usd_tier1.csv")

HOLDOUT_PRIMERA_SESION_INT = 20261001
HOLDOUT_APERTURA_UTC_NS = 1_790_805_600_000_000_000
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

UK_TZ = ZoneInfo("Europe/London")
NY_TZ = ZoneInfo("America/New_York")
BERLIN_TZ = ZoneInfo("Europe/Berlin")

FX_10 = ["EURUSD", "GBPUSD", "USDJPY", "EURJPY", "GBPJPY", "EURGBP", "AUDUSD", "AUDJPY", "USDCAD", "USDCHF"]
ALL_SYMS = FX_10 + ["EURCHF", "XAUUSD"]
MAJORS_4 = {"EURUSD", "GBPUSD", "USDJPY", "USDCAD"}
JPY_4 = {"USDJPY", "EURJPY", "GBPJPY", "AUDJPY"}
EUR_4 = {"EURUSD", "EURGBP", "EURJPY", "EURCHF"}
EUR_6 = EUR_4 | {"GBPUSD", "USDJPY"}


def a5_meses(anio: int) -> dict[int, str]:
    anio = int(anio)
    if anio not in _A5_CACHE:
        sem = int.from_bytes(hashlib.sha256(f"{A5_SEMILLA}:{anio}".encode()).digest()[:8], "little")
        perm = np.random.default_rng(sem).permutation(np.arange(1, 13))
        out, i = {}, 0
        for nombre, k in A5_REPARTO:
            for m in perm[i:i + k]: out[int(m)] = nombre
            i += k
        _A5_CACHE[anio] = out
    return _A5_CACHE[anio]


def _dia_habil(td: int, paso: int) -> int:
    d = dt.date(td // 10000, (td // 100) % 100, td % 100) + dt.timedelta(days=paso)
    while d.weekday() >= 5: d += dt.timedelta(days=paso)
    return int(d.strftime("%Y%m%d"))


def a5_bloque(td: int) -> str:
    td = int(td)
    if td >= HOLDOUT_PRIMERA_SESION_INT: return "TERMINAL"
    b = a5_meses(td // 10000)[(td // 100) % 100]
    if b != "HOLDOUT":
        prev_d, next_d = _dia_habil(td, -1), _dia_habil(td, 1)
        if prev_d < HOLDOUT_PRIMERA_SESION_INT and a5_meses(prev_d // 10000)[(prev_d // 100) % 100] == "HOLDOUT": return "EMBARGO"
        if next_d < HOLDOUT_PRIMERA_SESION_INT and a5_meses(next_d // 10000)[(next_d // 100) % 100] == "HOLDOUT": return "EMBARGO"
    return b


def dl_file(slug: str, fname: str, subdir: str) -> Path:
    dest = SHARED_DIR / subdir
    dest.mkdir(parents=True, exist_ok=True)
    found = list(dest.rglob(fname))
    if found: return found[0]
    print(f"  DL {slug} :: {fname} -> {subdir}", flush=True)
    for att in range(3):
        r = subprocess.run(["kaggle", "datasets", "download", "-d", slug, "-f", fname, "-p", str(dest), "--force"],
                           capture_output=True, text=True)
        if r.returncode == 0: break
        time.sleep(4 * (att + 1))
    else:
        raise RuntimeError(f"Download failed {slug}/{fname}: {r.stdout[-300:]} {r.stderr[-300:]}")
    zf = dest / f"{fname}.zip"
    if zf.exists():
        with zipfile.ZipFile(zf, "r") as z: z.extractall(dest)
        zf.unlink()
    found = list(dest.rglob(fname))
    if not found: raise FileNotFoundError(f"Missing {fname} under {dest}")
    return found[0]


def load_calendar() -> dict[str, Any]:
    df = pd.read_csv(CAL_PATH)
    t_utc = pd.to_datetime(df["ts_utc"], utc=True)
    t_ny = t_utc.dt.tz_convert(NY_TZ)
    ymd = (t_ny.dt.year * 10000 + t_ny.dt.month * 100 + t_ny.dt.day).to_numpy(np.int64)
    hm = (t_ny.dt.hour * 100 + t_ny.dt.minute).to_numpy(np.int32)
    ev = df["evento"].astype(str).to_numpy()
    ns = t_utc.dt.as_unit("ns").astype("int64").to_numpy()

    d_0830 = set(int(d) for d, h, n in zip(ymd, hm, ns) if 825 <= h <= 835 and n < HOLDOUT_APERTURA_UTC_NS and d >= 20160101)
    d_1000 = set(int(d) for d, h, n in zip(ymd, hm, ns) if 955 <= h <= 1005 and n < HOLDOUT_APERTURA_UTC_NS and d >= 20160101)
    fomc_dec = [(int(d), int(n)) for d, e, n in zip(ymd, ev, ns) if e == "FOMC_DECISION" and n < HOLDOUT_APERTURA_UTC_NS and d >= 20160101 and a5_bloque(int(d)) == "DESC"]
    fomc_pc = [(int(d), int(n)) for d, e, n in zip(ymd, ev, ns) if e == "FOMC_PRESS_CONFERENCE" and n < HOLDOUT_APERTURA_UTC_NS and d >= 20160101 and a5_bloque(int(d)) == "DESC"]
    print(f"  [CAL] 08:30={len(d_0830)}, 10:00={len(d_1000)}, FOMC_DEC_DESC={len(fomc_dec)}, FOMC_PC_DESC={len(fomc_pc)}", flush=True)
    return {"d_0830": d_0830, "d_1000": d_1000, "fomc_dec": fomc_dec, "fomc_pc": fomc_pc}


def load_sym(sym: str) -> pd.DataFrame:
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
            "mc": 0.5 * (df[cols["bid_close"]].to_numpy(np.float64)[ok] + df[cols["ask_close"]].to_numpy(np.float64)[ok]),
            "spr": df[cols["ask_close"]].to_numpy(np.float64)[ok] - df[cols["bid_close"]].to_numpy(np.float64)[ok],
        })
        dfs.append(part)
    full = pd.concat(dfs, ignore_index=True) if len(dfs) > 1 else dfs[0]
    full = full[(full["mc"] > 0) & (full["spr"] >= 0)].drop_duplicates("ns").sort_values("ns").reset_index(drop=True)
    dt_idx = pd.to_datetime(full["ns"].to_numpy(np.int64), utc=True)
    keep = dt_idx.dayofweek < 5
    full = full.loc[keep].reset_index(drop=True)
    dt_idx = dt_idx[keep]
    for lbl, tz in [("ny", NY_TZ), ("uk", UK_TZ), ("ber", BERLIN_TZ)]:
        loc = dt_idx.tz_convert(tz)
        full[f"{lbl}_ymd"] = (loc.year * 10000 + loc.month * 100 + loc.day).to_numpy(np.int64)
        full[f"{lbl}_min"] = (loc.hour * 60 + loc.minute).to_numpy(np.int32)
    full["is_desc"] = np.array([a5_bloque(int(x)) == "DESC" for x in full["ny_ymd"].to_numpy()], dtype=bool)
    full = full.loc[full["is_desc"]].reset_index(drop=True)
    print(f"  [{sym}] DESC M1 rows={len(full):,}", flush=True)
    return full


def _tstat(x: np.ndarray) -> float:
    if len(x) < 5: return 0.0
    s = float(np.std(x, ddof=1))
    return float(np.mean(x) / (s / math.sqrt(len(x)))) if s > 0 else 0.0


def _trade_by_ns(ns: np.ndarray, mc: np.ndarray, spr: np.ndarray, ymd: np.ndarray, i_ent: int, h_min: int, side: int) -> dict[str, Any] | None:
    if i_ent < 0 or i_ent >= len(ns): return None
    t_ex = int(ns[i_ent]) + h_min * 60_000_000_000
    j = int(np.searchsorted(ns, t_ex))
    if j >= len(ns) or abs(int(ns[j]) - t_ex) > 60_000_000_000: return None
    p0, p1 = float(mc[i_ent]), float(mc[j])
    return {"ymd": int(ymd[i_ent]), "ret_bps": side * 10000.0 * (p1 / p0 - 1.0), "spr_bps": 10000.0 * float(spr[i_ent]) / p0}


def summarize_binary(trades: list[dict[str, Any]]) -> tuple[dict[str, Any], dict[int, float]]:
    if not trades: return {"n": 0}, {}
    rets = np.array([t["ret_bps"] for t in trades], np.float64)
    sprs = np.array([t["spr_bps"] for t in trades], np.float64)
    ymd = np.array([t["ymd"] for t in trades], np.int64)
    yrs = ymd // 10000
    wins, losses, ties = int((rets > 0).sum()), int((rets < 0).sum()), int((rets == 0).sum())
    ev75 = np.where(rets > 0, 75.0, np.where(rets < 0, -100.0, 0.0))
    ev80 = np.where(rets > 0, 80.0, np.where(rets < 0, -100.0, 0.0))
    ev85 = np.where(rets > 0, 85.0, np.where(rets < 0, -100.0, 0.0))
    ev90 = np.where(rets > 0, 90.0, np.where(rets < 0, -100.0, 0.0))
    r_pen = rets - 0.25
    ev80_pen = np.where(r_pen > 0, 80.0, np.where(r_pen < 0, -100.0, 0.0))
    by_day_80, by_day_90 = defaultdict(list), defaultdict(list)
    for d, e8, e9 in zip(ymd, ev80, ev90):
        by_day_80[int(d)].append(float(e8)); by_day_90[int(d)].append(float(e9))
    d80 = {k: float(np.mean(v)) for k, v in by_day_80.items()}
    d90 = np.array([np.mean(v) for v in by_day_90.values()], np.float64)
    t80 = _tstat(np.array(list(d80.values()), np.float64))
    ea, la = ev80[yrs <= 2021], ev80[yrs >= 2022]
    ev, od = ev80[yrs % 2 == 0], ev80[yrs % 2 == 1]
    uy = sorted(set(int(y) for y in yrs))
    est_m = max(1.0, sum(5.0 if yy == 2026 else 7.0 for yy in range(min(uy), max(uy) + 1)))
    return {
        "n": len(trades), "n_days": len(d80), "ops_mes_est": round(len(trades) / est_m, 2),
        "wins": wins, "losses": losses, "ties": ties,
        "wr_pct": round(100.0 * wins / len(trades), 2), "tie_pct": round(100.0 * ties / len(trades), 2),
        "p_be_ref_pct": round(100.0 * losses / wins, 2) if wins else 999.0,
        "p_be_lose_tie_pct": round(100.0 * (losses + ties) / wins, 2) if wins else 999.0,
        "ev75": round(float(ev75.mean()), 2), "ev80": round(float(ev80.mean()), 2),
        "ev85": round(float(ev85.mean()), 2), "ev90": round(float(ev90.mean()), 2),
        "ev80_pen025": round(float(ev80_pen.mean()), 2),
        "t_cl_ev80": round(t80, 3), "p_cl_ev80": round(0.5 * math.erfc(t80 / math.sqrt(2.0)), 5),
        "t_cl_ev90": round(_tstat(d90), 3),
        "ev80_ea": round(float(ea.mean()), 2) if len(ea) else None,
        "ev80_la": round(float(la.mean()), 2) if len(la) else None,
        "ev80_ev": round(float(ev.mean()), 2) if len(ev) else None,
        "ev80_od": round(float(od.mean()), 2) if len(od) else None,
        "raw_bps": round(float((rets - sprs).mean()), 3), "spr_bps": round(float(sprs.mean()), 3),
    }, {k: round(v, 4) for k, v in sorted(d80.items())}


def max_null_perm(day_maps: dict[str, dict[int, float]], n_perms: int = 10000, seed: int = 20261231) -> dict[str, Any]:
    keys = [k for k, v in day_maps.items() if len(v) >= 20]
    if not keys: return {"K": 0}
    all_days = sorted(set().union(*(day_maps[k].keys() for k in keys)))
    d_idx = {d: i for i, d in enumerate(all_days)}
    D, K = len(all_days), len(keys)
    M = np.zeros((D, K), np.float64); CNT = np.zeros((D, K), np.float64)
    for j, k in enumerate(keys):
        for d, v in day_maps[k].items():
            M[d_idx[d], j] = v; CNT[d_idx[d], j] = 1.0
    n_k, sum_sq = CNT.sum(axis=0), (M ** 2).sum(axis=0)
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
    return {"K": K, "D_union": D, "n_perms": n_perms, "q95": round(q95, 3), "q99": round(q99, 3),
            "n_surv_95": len(surv), "n_surv_99": sum(1 for k in keys if obs[k] > q99),
            "surv_95": [{"cell": k, "t_cl": round(obs[k], 3), "p_max": round(float((max_t >= obs[k]).mean()), 5)} for k in surv]}


def _run_prefix_fix(ns, mc, spr, ymd, mins, fix_m, pre_m, ent_m, tag, sym_tags, buckets, use_p75=True):
    cuts = np.flatnonzero(np.diff(ymd)) + 1
    starts, ends = np.r_[0, cuts], np.r_[cuts, len(ymd)]
    rows = []
    for s, e in zip(starts, ends):
        ms = mins[s:e]
        def _at(tm):
            ii = int(np.searchsorted(ms, tm))
            return (s + ii) if (ii < len(ms) and abs(int(ms[ii]) - tm) <= 1) else None
        i0, i1, ient = _at(pre_m), _at(fix_m), _at(ent_m)
        if i0 is not None and i1 is not None and ient is not None:
            rows.append({"d": int(ymd[s]), "r": mc[i1] / mc[i0] - 1.0, "i": ient})
    if not rows: return
    fdf = pd.DataFrame(rows)
    fdf["q75"] = fdf["r"].abs().shift(1).rolling(60, min_periods=20).quantile(0.75)
    for row in fdf.itertuples():
        if not np.isfinite(row.q75) or row.r == 0: continue
        sd = 1 if row.r > 0 else -1
        strong = abs(row.r) > row.q75
        if not use_p75 or strong:
            for h in (5, 15):
                tf = _trade_by_ns(ns, mc, spr, ymd, int(row.i), h, -sd)
                tc = _trade_by_ns(ns, mc, spr, ymd, int(row.i), h, sd)
                for st in sym_tags:
                    if tf: buckets[f"{tag}_FADE_H{h}_{st}"].append(tf)
                    if tc: buckets[f"{tag}_CONT_H{h}_{st}"].append(tc)
        elif "PLC_" not in tag:
            for h in (5, 15):
                tf = _trade_by_ns(ns, mc, spr, ymd, int(row.i), h, -sd)
                for st in sym_tags:
                    if tf: buckets[f"CTRL_{tag}_WEAK_FADE_H{h}_{st}"].append(tf)


def main() -> None:
    t0 = time.time()
    print("=== BINARIAS RELOJES Y MACRO (DESC A5) ===", flush=True)
    cal = load_calendar()
    buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for sym in ALL_SYMS:
        df = load_sym(sym)
        ns = df["ns"].to_numpy(np.int64)
        mc = df["mc"].to_numpy(np.float64)
        spr = df["spr"].to_numpy(np.float64)
        ny_ymd = df["ny_ymd"].to_numpy(np.int64); ny_min = df["ny_min"].to_numpy(np.int32)
        uk_ymd = df["uk_ymd"].to_numpy(np.int64); uk_min = df["uk_min"].to_numpy(np.int32)
        ber_ymd = df["ber_ymd"].to_numpy(np.int64); ber_min = df["ber_min"].to_numpy(np.int32)

        in_fx10 = sym in FX_10
        m1_tags = (["XAUUSD"] if sym == "XAUUSD" else (["ALL10"] + (["MAJ4"] if sym in MAJORS_4 else []) + (["JPY4"] if sym in JPY_4 else []))) if (in_fx10 or sym == "XAUUSD") else []

        # M1: US Macro 08:30 & 10:00 NY
        if m1_tags:
            cuts = np.flatnonzero(np.diff(ny_ymd)) + 1
            for ev_lbl, t0_m, ev_set in [("0830", 510, cal["d_0830"]), ("1000", 600, cal["d_1000"])]:
                rows = []
                for s, e in zip(np.r_[0, cuts], np.r_[cuts, len(ny_ymd)]):
                    ms = ny_min[s:e]
                    def _at(tm):
                        ii = int(np.searchsorted(ms, tm))
                        return (s + ii) if (ii < len(ms) and abs(int(ms[ii]) - tm) <= 1) else None
                    i0, i2, i5 = _at(t0_m - 1), _at(t0_m + 2), _at(t0_m + 5)
                    if i0 is not None and i2 is not None and i5 is not None:
                        d = int(ny_ymd[s])
                        rows.append({"d": d, "is_ev": d in ev_set, "r2": mc[i2] / mc[i0] - 1.0, "i2": i2, "r5": mc[i5] / mc[i0] - 1.0, "i5": i5})
                if rows:
                    fdf = pd.DataFrame(rows)
                    # Causal p75 separately on event days (and non-event days)
                    fdf["q75_2"] = fdf["r2"].abs().shift(1).rolling(60, min_periods=20).quantile(0.75)
                    fdf["q75_5"] = fdf["r5"].abs().shift(1).rolling(60, min_periods=20).quantile(0.75)
                    for row in fdf.itertuples():
                        for lag, rv, qv, ient in [("L2", row.r2, row.q75_2, int(row.i2)), ("L5", row.r5, row.q75_5, int(row.i5))]:
                            if not (np.isfinite(qv) and abs(rv) > qv): continue
                            sd = 1 if rv > 0 else -1
                            pref = f"M1_{ev_lbl}_{lag}" if row.is_ev else f"PLC_M1_NOEV_{ev_lbl}_{lag}"
                            for h in (5, 15):
                                tf = _trade_by_ns(ns, mc, spr, ny_ymd, ient, h, -sd)
                                tc = _trade_by_ns(ns, mc, spr, ny_ymd, ient, h, sd)
                                for st in m1_tags:
                                    if tf: buckets[f"{pref}_FADE_H{h}_{st}"].append(tf)
                                    if tc: buckets[f"{pref}_CONT_H{h}_{st}"].append(tc)

        # M2: ECB 14:15 CET (14:00->14:14 CET, enter 14:16 CET) vs placebo 12:15 CET
        if sym in EUR_6:
            st_m2 = (["EUR4"] if sym in EUR_4 else []) + ["EUR6"]
            _run_prefix_fix(ns, mc, spr, ber_ymd, ber_min, 854, 840, 856, "M2_ECB", st_m2, buckets)
            _run_prefix_fix(ns, mc, spr, ber_ymd, ber_min, 734, 720, 736, "PLC_M2_1215", st_m2, buckets)

        # M3: FOMC decision (+5m) & press conference (+5m)
        if in_fx10 or sym == "XAUUSD":
            f_tag = ["XAUUSD"] if sym == "XAUUSD" else ["ALL10"]
            for ev_lbl, ev_list in [("FOMC_DEC", cal["fomc_dec"]), ("FOMC_PC", cal["fomc_pc"])]:
                for _, t0_ns in ev_list:
                    i0 = int(np.searchsorted(ns, t0_ns - 60_000_000_000))
                    ient = int(np.searchsorted(ns, t0_ns + 5 * 60_000_000_000))
                    if i0 >= len(ns) or ient >= len(ns): continue
                    if abs(int(ns[i0]) - (t0_ns - 60_000_000_000)) > 120_000_000_000 or abs(int(ns[ient]) - (t0_ns + 5 * 60_000_000_000)) > 120_000_000_000:
                        continue
                    r = mc[ient] / mc[i0] - 1.0
                    if r == 0: continue
                    sd = 1 if r > 0 else -1
                    for h in (5, 15):
                        tf = _trade_by_ns(ns, mc, spr, ny_ymd, ient, h, -sd)
                        tc = _trade_by_ns(ns, mc, spr, ny_ymd, ient, h, sd)
                        for st in f_tag:
                            if tf: buckets[f"M3_{ev_lbl}_FADE_H{h}_{st}"].append(tf)
                            if tc: buckets[f"M3_{ev_lbl}_CONT_H{h}_{st}"].append(tc)

        # M4: LBMA Gold Fix 10:30 & 15:00 UK on XAUUSD (vs placebo 12:30 UK)
        if sym == "XAUUSD":
            _run_prefix_fix(ns, mc, spr, uk_ymd, uk_min, 629, 615, 631, "M4_LBMA_1030", ["XAUUSD"], buckets)
            _run_prefix_fix(ns, mc, spr, uk_ymd, uk_min, 899, 885, 901, "M4_LBMA_1500", ["XAUUSD"], buckets)
            _run_prefix_fix(ns, mc, spr, uk_ymd, uk_min, 749, 735, 751, "PLC_M4_1230", ["XAUUSD"], buckets)

        del df; gc.collect()

    res, day_maps = {}, {}
    for k in sorted(buckets):
        st, dm = summarize_binary(buckets[k])
        res[k] = st
        if not k.startswith("PLC_") and not k.startswith("CTRL_"):
            day_maps[k] = dm
    mn = max_null_perm(day_maps, n_perms=10000, seed=20261231)
    print(f"\nMAX_NULL (Binarias Relojes+Macro EV80): K={mn['K']} D={mn['D_union']} q95={mn['q95']} q99={mn['q99']} surv_95={mn['n_surv_95']}", flush=True)
    for k in sorted(day_maps, key=lambda x: -res[x].get("t_cl_ev80", -99))[:15]:
        r = res[k]
        print(f"  {k:<34} n={r['n']:>5} WR={r['wr_pct']:>5}% EV80={r['ev80']:+6.2f}% pen={r['ev80_pen025']:+6.2f}% EV90={r['ev90']:+6.2f}% t80={r['t_cl_ev80']:+5.2f} ea/la={r['ev80_ea']}/{r['ev80_la']}", flush=True)

    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "particion": "SOLO DESC A5 (< 2026-09-30T22:00:00Z); CERO REP/HOLDOUT",
        "elapsed_s": round(time.time() - t0, 1),
        "max_null": mn,
        "resultados": res,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"DONE Binarias Relojes+Macro in {payload['elapsed_s']}s -> {OUT_JSON} ({OUT_JSON.stat().st_size:,} bytes)", flush=True)


if __name__ == "__main__":
    main()
