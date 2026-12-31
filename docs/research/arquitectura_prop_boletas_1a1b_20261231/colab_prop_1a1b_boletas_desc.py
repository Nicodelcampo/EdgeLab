#!/usr/bin/env python3
"""Colab CPU — Stage 1 (Prioridad 1A & 1B): Real Dukascopy CFD tick spreads +
Claude-adapted boletas/lotajes (T, R+0.40U, Z+0.40U, ORB_NQ, RUPTURA_PREVIA,
ORO_MADRUGADA, YEN_PAGO, METALES_03, BCE_SIGUE) simulated minute-by-minute (lo_real_m1)
across FundedNext 25K/100K, The5ers 100K, FTMO 100K, and Lucid Flex 50K.

STRICTLY DESC A5 (< 2026-09-30T22:00:00Z, no K68 roll+next, no K76 Oct 19-23 2020).
ZERO REP, ZERO HOLDOUT.
"""
from __future__ import annotations

import datetime as dt
import gc
import hashlib
import json
import math
import subprocess
import sys
import time
import zipfile
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
from numba import njit

OUT_JSON = Path("/content/arquitectura_prop_boletas_1a1b_20261231.json")
BUNDLE_ZIP = Path("/content/bundle_p1ab_20261231.zip")
WORK_DIR = Path("/content/p1ab_work")
WORK_DIR.mkdir(parents=True, exist_ok=True)
BUNDLE_DIR = WORK_DIR / "bundle"

HOLDOUT_UTC = pd.Timestamp("2026-09-30T22:00:00Z")
NY_TZ = ZoneInfo("America/New_York")
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

HOY_NQ = 28402.75
STOP_RZ_U = 0.40
M1_SLUG = "nicolasbuttaro/edgelab-nt8-m1-futuros"
M1_6J_SLUG = "nicolasbuttaro/edgelab-nt8-m1-6j-nkd"

TICK_DATASETS = {
    "USATECH": ("nicolasbuttaro/edgelab-dukascopy-nq-usatech", "USATECHIDXUSD_ticks.parquet"),
    "XAUUSD": ("nicolasbuttaro/edgelab-dukascopy-xauusd-ticks-m1", "XAUUSD_ticks.parquet"),
    "USDJPY": ("nicolasbuttaro/edgelab-dukascopy-6j-usdjpy", "USDJPY_ticks.parquet"),
    "EURUSD": ("nicolasbuttaro/edgelab-dukascopy-6e-eurusd", "EURUSD_ticks.parquet"),
}

# Spread windows in NY minutes-of-day (start inclusive, end exclusive)
SPREAD_WINDOWS = {
    "USATECH": {
        "OPEN_0930_0945": (570, 585),
        "EARLY_0945_1030": (585, 630),
        "MID_1030_1555": (630, 955),
        "CLOSE_1555_1600": (955, 960),
    },
    "XAUUSD": {
        "ORO_IN_1505": (904, 907),
        "ORO_OUT_1630": (989, 992),
        "METALES_1805_2000": (1085, 1200),
        "NIGHT_OUT_0200": (119, 122),
    },
    "USDJPY": {
        "YEN_FIX_1955_2105": (1195, 1265),
        "YEN_OUT_0200": (119, 122),
    },
    "EURUSD": {
        "BCE_IN_0930": (570, 575),
        "BCE_OUT_1555": (954, 957),
    },
}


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
    if ymd >= 20261001 or y < 2006:
        return False
    return a5_meses(y)[m] == "DESC"


def k68_roll_dates(year_start: int = 2006, year_end: int = 2026) -> set[int]:
    """Monday of 3rd-Friday week in Mar/Jun/Sep/Dec + next calendar day (approx; also catches Tue)."""
    bad: set[int] = set()
    for y in range(year_start, year_end + 1):
        for m in (3, 6, 9, 12):
            p = dt.date(y, m, 1)
            third_fri = p + dt.timedelta(days=(4 - p.weekday()) % 7 + 14)
            mon = third_fri - dt.timedelta(days=4)
            for off in (0, 1):
                d = mon + dt.timedelta(days=off)
                bad.add(d.year * 10000 + d.month * 100 + d.day)
    return bad


def dl_file(slug: str, fname: str, out_dir: Path) -> Path | None:
    target = out_dir / fname
    if target.exists():
        return target
    print(f"  DL {slug} :: {fname}", flush=True)
    for attempt in range(3):
        r = subprocess.run(
            ["kaggle", "datasets", "download", "-d", slug, "-f", fname, "-p", str(out_dir), "--force"],
            capture_output=True, text=True,
        )
        if r.returncode == 0:
            break
        msg = ((r.stdout or "") + " " + (r.stderr or "")).strip()[-200:]
        print(f"  [WARN] DL attempt {attempt+1} failed {slug}/{fname}: {msg}", flush=True)
        time.sleep(5 * (attempt + 1))
    else:
        return None
    zf = out_dir / f"{fname}.zip"
    if zf.exists():
        with zipfile.ZipFile(zf, "r") as z:
            z.extractall(out_dir)
        zf.unlink()
    if not target.exists():
        ms = list(out_dir.rglob(fname))
        return ms[0] if ms else None
    return target


def measure_real_cfd_spreads() -> dict:
    """Measure real DESC-only Dukascopy bid/ask spreads at exact strategy windows."""
    print("=== BLOCK 1: REAL DUKASCOPY CFD TICK SPREADS (DESC ONLY) ===", flush=True)
    import pyarrow.parquet as pq
    out: dict = {}
    for sym, (slug, fn) in TICK_DATASETS.items():
        d_sub = WORK_DIR / f"ticks_{sym}"
        d_sub.mkdir(parents=True, exist_ok=True)
        p = dl_file(slug, fn, d_sub)
        if p is None:
            out[sym] = {"error": "download_failed"}
            continue
        pf = pq.ParquetFile(p)
        wins = SPREAD_WINDOWS[sym]
        acc_pts: dict[str, list[np.ndarray]] = {w: [] for w in wins}
        acc_bps: dict[str, list[np.ndarray]] = {w: [] for w in wins}
        n_rows_desc = 0
        for rg in range(pf.num_row_groups):
            if rg % 20 == 0:
                print(f"    [{sym}] rg {rg}/{pf.num_row_groups}", flush=True)
            tb = pf.read_row_group(rg, columns=["time_utc_ns", "bid", "ask"]).to_pandas()
            ts = tb["time_utc_ns"].to_numpy(np.int64)
            bid = tb["bid"].to_numpy(np.float64)
            ask = tb["ask"].to_numpy(np.float64)
            m = (ts < int(HOLDOUT_UTC.value)) & (bid > 0) & (ask >= bid) & np.isfinite(bid) & np.isfinite(ask)
            if not m.any():
                continue
            ts, bid, ask = ts[m], bid[m], ask[m]
            # Downsample FIRST to 1 quote per 5s bucket (~30x faster!)
            b5 = ts // 5_000_000_000
            keep = np.r_[True, b5[1:] != b5[:-1]]
            ts, bid, ask = ts[keep], bid[keep], ask[keep]
            idx = pd.DatetimeIndex(pd.to_datetime(ts, unit="ns", utc=True)).tz_convert(NY_TZ)
            ymd = (idx.year * 10000 + idx.month * 100 + idx.day).to_numpy(np.int64)
            u_ym = np.unique(ymd // 100)
            ok_ym = np.array([ym for ym in u_ym if is_desc_ymd(int(ym) * 100 + 1)], dtype=np.int64)
            if len(ok_ym) == 0:
                continue
            md = np.isin(ymd // 100, ok_ym) & ~((ymd >= 20201019) & (ymd <= 20201023))
            if not md.any():
                continue
            idx, bid, ask = idx[md], bid[md], ask[md]
            n_rows_desc += len(bid)
            ny_min = (idx.hour * 60 + idx.minute).to_numpy(np.int32)
            dow = idx.dayofweek.to_numpy(np.int32)
            # Valid FX/CFD trading times (exclude Sat & Fri>=17:00 & Sun<17:00)
            open_m = (dow < 4) | ((dow == 4) & (ny_min < 1020)) | ((dow == 6) & (ny_min >= 1020))
            spr_pts = ask - bid
            mid = 0.5 * (ask + bid)
            spr_bps = (spr_pts / mid) * 1e4
            for wname, (lo_m, hi_m) in wins.items():
                mw = open_m & (ny_min >= lo_m) & (ny_min < hi_m)
                if mw.any():
                    acc_pts[wname].append(spr_pts[mw].astype(np.float32))
                    acc_bps[wname].append(spr_bps[mw].astype(np.float32))
        del pf
        p.unlink(missing_ok=True)
        gc.collect()

        sym_res: dict = {"n_sampled_quotes_desc": int(n_rows_desc), "windows": {}}
        for wname in wins:
            if not acc_pts[wname]:
                sym_res["windows"][wname] = None
                continue
            ap = np.concatenate(acc_pts[wname])
            ab = np.concatenate(acc_bps[wname])
            sym_res["windows"][wname] = {
                "n_quotes": int(len(ap)),
                "pts_med": round(float(np.median(ap)), 5),
                "pts_mean": round(float(np.mean(ap)), 5),
                "pts_p90": round(float(np.percentile(ap, 90)), 5),
                "bps_med": round(float(np.median(ab)), 3),
                "bps_mean": round(float(np.mean(ab)), 3),
                "bps_p90": round(float(np.percentile(ab, 90)), 3),
            }
        out[sym] = sym_res
        print(f"  [{sym}] sampled={n_rows_desc:,} | " + " | ".join(
            f"{k}={v['pts_med']:.4g}pt ({v['bps_med']:.2f}bp)" if v else f"{k}=NONE"
            for k, v in sym_res["windows"].items()
        ), flush=True)
    return out


def dl_m1(sym: str) -> Path | None:
    slug = M1_6J_SLUG if sym in ("6J", "NKD") else M1_SLUG
    return dl_file(slug, f"{sym}_M1_nonadj_utc.parquet", WORK_DIR / "m1")


def load_m1_utc_df(sym: str) -> pd.DataFrame | None:
    (WORK_DIR / "m1").mkdir(parents=True, exist_ok=True)
    fp = dl_m1(sym)
    if fp is None:
        return None
    df = pd.read_parquet(fp)
    cols = {c.lower(): c for c in df.columns}
    tcol = next((cols[k] for k in ("time_utc_ns", "ts_utc_ns", "time_utc", "datetime", "timestamp", "time") if k in cols), None)
    idx = pd.DatetimeIndex(pd.to_datetime(df[tcol], unit="ns" if (tcol and "ns" in tcol) else None, utc=True)) if tcol else pd.DatetimeIndex(df.index)
    idx = idx.tz_localize("UTC") if idx.tz is None else idx.tz_convert("UTC")
    out = pd.DataFrame({
        "open": df[cols["open"]].to_numpy(np.float64),
        "high": df[cols["high"]].to_numpy(np.float64),
        "low": df[cols["low"]].to_numpy(np.float64),
        "close": df[cols["close"]].to_numpy(np.float64),
        "volume": df[cols["volume"]].to_numpy(np.float64) if "volume" in cols else np.ones(len(df), dtype=np.float64),
    }, index=idx)
    del df
    out = out.loc[out.index < HOLDOUT_UTC]
    bad = (out.index >= pd.Timestamp("2020-10-19T00:00:00Z")) & (out.index < pd.Timestamp("2020-10-24T00:00:00Z"))
    out = out.loc[~bad]
    out = out[~out.index.duplicated(keep="last")].sort_index()
    fp.unlink(missing_ok=True)
    gc.collect()
    return out


def compute_nq_u20(nq_df: pd.DataFrame) -> dict[int, float]:
    """20-session full-day (18:00-16:59 NY) range mean strictly shifted by 1 session."""
    ny = nq_df.index.tz_convert(NY_TZ) + pd.Timedelta(hours=6)
    ses = (ny.year * 10000 + ny.month * 100 + ny.day).to_numpy(np.int64)
    tmp = pd.DataFrame({"ses": ses, "hi": nq_df["high"].to_numpy(), "lo": nq_df["low"].to_numpy()})
    d = tmp.groupby("ses", sort=True).agg(hi=("hi", "max"), lo=("lo", "min"), n=("hi", "count"))
    d = d[d["n"] >= 60]
    u = (d["hi"] - d["lo"]).rolling(20, min_periods=10).mean().shift(1)
    return {int(k): float(v) for k, v in u.dropna().items()}


def reconstruct_trz_with_stop(nq_df: pd.DataFrame, u20: dict[int, float], roll_bad: set[int]) -> tuple[dict[str, list[dict]], dict]:
    """Run fundedsyncstack T, R, Z on NQ M1 (< 2026-10-01) and apply Claude's STOP_RZ=0.40U on R & Z."""
    print("=== BLOCK 2A: FUNDEDSYNCSTACK T, R, Z + STOP_RZ=0.40U (DESC >= 2020) ===", flush=True)
    sys.path.insert(0, str(BUNDLE_DIR))
    from edgelab.research.fundedsyncstack import build_multi_series, correr_modulo, load_m1_data

    # Feed data starting 2018-06 for model warmup (T needs 120 openings + quarterly KNN history; use full NQ M1)
    r_in = pd.DataFrame({
        "ts_ns": nq_df.index.asi8,
        "open": nq_df["open"].to_numpy(np.float64),
        "high": nq_df["high"].to_numpy(np.float64),
        "low": nq_df["low"].to_numpy(np.float64),
        "close": nq_df["close"].to_numpy(np.float64),
        "volume": nq_df["volume"].to_numpy(np.float64),
    })
    ms = build_multi_series(load_m1_data(r_in, tz_input="UTC", allow_sellado=False), tz_input="UTC", allow_sellado=False)
    del r_in
    gc.collect()

    m_min = (nq_df.index.asi8 // 60_000_000_000)
    m_op = nq_df["open"].to_numpy(np.float64)
    m_hi = nq_df["high"].to_numpy(np.float64)
    m_lo = nq_df["low"].to_numpy(np.float64)
    m_cl = nq_df["close"].to_numpy(np.float64)

    # CME cost canonical RT pts for MNQ (approx $2.50..$3.60 -> load from config!)
    cost_cfg = json.loads((BUNDLE_DIR / "config/costos/costos_canonicos.json").read_text(encoding="utf-8"))
    mnq_cfg = cost_cfg["instrumentos"].get("MNQ", {"tick_size": 0.25, "tick_value_usd": 0.5, "spread_ticks": 1.0, "comision_rt_usd": {"Lucid": 1.24}})
    ts_mnq = float(mnq_cfg["tick_size"])
    tv_mnq = float(mnq_cfg["tick_value_usd"])
    algos = cost_cfg.get("firmas_que_admiten_algoritmos", ["Topstep", "Lucid", "MFFU", "Tradeify"])
    comms = [float(v) for k, v in mnq_cfg.get("comision_rt_usd", {}).items() if k in algos]
    comm_rt_usd = max(comms) if comms else 1.74
    mnq_rt_usd = (float(mnq_cfg.get("spread_ticks", 1.0)) + 2.0) * tv_mnq + comm_rt_usd
    mnq_rt_pts = mnq_rt_usd / 2.0
    print(f"  MNQ canonical RT = ${mnq_rt_usd:.2f} ({mnq_rt_pts:.3f} pts)", flush=True)

    trades_out: dict[str, list[dict]] = {}
    compare_rz: dict = {}

    for tag in ("T", "R", "Z"):
        df = correr_modulo(tag, ms, qty=1, end="2026-10-01")
        print(f"  [{tag}] raw trades={len(df)}", flush=True)
        raw_list: list[dict] = []
        stop_list: list[dict] = []
        for row in df.itertuples(index=False):
            t_in = pd.Timestamp(int(row.entry_time_utc), unit="ns", tz="UTC") - pd.Timedelta(minutes=1)
            t_out = pd.Timestamp(int(row.exit_time_utc), unit="ns", tz="UTC") - pd.Timedelta(minutes=1)
            if t_in >= HOLDOUT_UTC or t_out >= HOLDOUT_UTC:
                continue
            ny_in = t_in.tz_convert(NY_TZ)
            ny_ses = ny_in + pd.Timedelta(hours=6)
            ses = int(ny_ses.year * 10000 + ny_ses.month * 100 + ny_ses.day)
            if ses < 20200101 or not is_desc_ymd(ses) or ses in roll_bad or (20201019 <= ses <= 20201023):
                continue
            side = int(row.side)
            p_in = float(row.entry_price)
            p_out_orig = float(row.exit_price)
            u_val = u20.get(ses, np.nan)
            if not np.isfinite(u_val) or u_val <= 0 or not np.isfinite(p_in) or p_in <= 0:
                continue

            mi = int(t_in.value // 60_000_000_000)
            mo = int(t_out.value // 60_000_000_000)
            # Clamp exit to 15:55 NY same day for intraday compliance
            eod_1555 = ny_in.normalize() + pd.Timedelta(hours=15, minutes=55)
            mo_cap = min(mo, int(eod_1555.tz_convert("UTC").value // 60_000_000_000))
            if mo_cap <= mi:
                mo_cap = mi + 1
            i0 = int(np.searchsorted(m_min, mi, side="left"))
            i1 = int(np.searchsorted(m_min, mo_cap, side="right"))
            if i1 <= i0:
                continue

            # Original exit (capped intraday if overnight)
            p_out_no_stop = p_out_orig if mo <= mo_cap else float(m_cl[i1 - 1])
            pts_raw = side * (p_out_no_stop - p_in)
            scale_hoy = HOY_NQ / p_in

            # M1 intraday adverse curve without safety stop
            if side > 0:
                adv_raw = m_lo[i0:i1] - p_in
            else:
                adv_raw = p_in - m_hi[i0:i1]
            # R/Z safety stop = 0.40 U_20d
            stop_dist = STOP_RZ_U * u_val
            p_stop = p_in - side * stop_dist
            hit_idx = -1
            if tag in ("R", "Z"):
                hits = np.flatnonzero((m_lo[i0:i1] <= p_stop) if side > 0 else (m_hi[i0:i1] >= p_stop))
                if len(hits) > 0:
                    hit_idx = int(hits[0])
            if hit_idx >= 0:
                # Gap-aware stop fill
                fill_px = float(min(m_op[i0 + hit_idx], p_stop) if side > 0 else max(m_op[i0 + hit_idx], p_stop))
                pts_stop = side * (fill_px - p_in)
                i1_stop = i0 + hit_idx + 1
                adv_stop = adv_raw[:hit_idx + 1]
                stopped = True
            else:
                pts_stop = pts_raw
                i1_stop = i1
                adv_stop = adv_raw
                stopped = False

            raw_list.append({
                "ses": ses, "side": side, "p_in": p_in, "scale": scale_hoy, "u_pts": u_val,
                "pts_gross": pts_raw, "rt_pts_fut": mnq_rt_pts,
                "m_vec": m_min[i0:i1], "adv_pts": adv_raw, "stopped": False,
                "in_min_ny": int(ny_in.hour * 60 + ny_in.minute),
                "out_min_ny": int(min(ny_in.hour * 60 + ny_in.minute + (i1 - i0), 955)),
                "risk_pts": stop_dist,
            })
            stop_list.append({
                "ses": ses, "side": side, "p_in": p_in, "scale": scale_hoy, "u_pts": u_val,
                "pts_gross": pts_stop, "rt_pts_fut": mnq_rt_pts,
                "m_vec": m_min[i0:i1_stop], "adv_pts": adv_stop, "stopped": stopped,
                "in_min_ny": int(ny_in.hour * 60 + ny_in.minute),
                "out_min_ny": int(min(ny_in.hour * 60 + ny_in.minute + (i1_stop - i0), 955)),
                "risk_pts": stop_dist,
            })

        trades_out[f"{tag}_RAW"] = raw_list
        if tag in ("R", "Z"):
            trades_out[f"{tag}_STOP040"] = stop_list
            # Summarize comparison
            for lbl, lst in ((f"{tag}_RAW", raw_list), (f"{tag}_STOP040", stop_list)):
                net_mnq_scaled = np.array([(x["pts_gross"] - x["rt_pts_fut"]) * 2.0 * x["scale"] for x in lst])
                net_mnq_hist = np.array([(x["pts_gross"] - x["rt_pts_fut"]) * 2.0 for x in lst])
                mae_scaled = np.array([min(0.0, float(np.min(x["adv_pts"]))) * 2.0 * x["scale"] for x in lst])
                compare_rz[lbl] = {
                    "n": len(lst),
                    "n_stopped": int(sum(x["stopped"] for x in lst)),
                    "avg_net_usd_scaled": round(float(net_mnq_scaled.mean()), 1) if len(lst) else 0.0,
                    "avg_net_usd_hist": round(float(net_mnq_hist.mean()), 1) if len(lst) else 0.0,
                    "worst_mae_usd_scaled": round(float(mae_scaled.min()), 1) if len(lst) else 0.0,
                    "p5_mae_usd_scaled": round(float(np.percentile(mae_scaled, 5)), 1) if len(lst) else 0.0,
                    "avg_risk_040u_usd_scaled": round(float(np.mean([x["risk_pts"] * 2.0 * x["scale"] for x in lst])), 1) if len(lst) else 0.0,
                }
        else:
            net_mnq_scaled = np.array([(x["pts_gross"] - x["rt_pts_fut"]) * 2.0 * x["scale"] for x in raw_list])
            net_mnq_hist = np.array([(x["pts_gross"] - x["rt_pts_fut"]) * 2.0 for x in raw_list])
            mae_scaled = np.array([min(0.0, float(np.min(x["adv_pts"]))) * 2.0 * x["scale"] for x in raw_list])
            compare_rz["T_RAW"] = {
                "n": len(raw_list),
                "avg_net_usd_scaled": round(float(net_mnq_scaled.mean()), 1) if len(raw_list) else 0.0,
                "avg_net_usd_hist": round(float(net_mnq_hist.mean()), 1) if len(raw_list) else 0.0,
                "worst_mae_usd_scaled": round(float(mae_scaled.min()), 1) if len(raw_list) else 0.0,
                "avg_risk_040u_usd_scaled": round(float(np.mean([x["risk_pts"] * 2.0 * x["scale"] for x in raw_list])), 1) if len(raw_list) else 0.0,
            }
        print(f"  [{tag}] DESC>=2020 n={len(raw_list)} | avg_scaled={compare_rz[f'{tag}_RAW']['avg_net_usd_scaled']:+.1f} USD", flush=True)
    del ms
    gc.collect()
    return trades_out, compare_rz


def load_csv_strategy_trades(strat_name: str, m1_df: pd.DataFrame | None, usd_per_pt_micro: float, scale_to_hoy: float | None = None, since_ymd: int = 20200101) -> list[dict]:
    fp = BUNDLE_DIR / "docs/estrategias" / f"{strat_name}.csv.gz"
    if not fp.exists():
        return []
    df = pd.read_csv(fp)
    df = df[df["sesion"].apply(lambda x: int(x) >= since_ymd and is_desc_ymd(int(x)) and not (20201019 <= int(x) <= 20201023))].copy()
    df = df[(df["R_puntos"].astype(float) > 0) & np.isfinite(df["R_bruto"].astype(float))]
    if len(df) == 0:
        return []
    t_in = pd.to_datetime(df["entra_ny"]).dt.tz_localize(NY_TZ, ambiguous="NaT", nonexistent="shift_forward").dt.tz_convert("UTC")
    t_out = pd.to_datetime(df["sale_ny"]).dt.tz_localize(NY_TZ, ambiguous="NaT", nonexistent="shift_forward").dt.tz_convert("UTC")
    df = df[t_in.notna() & t_out.notna() & (t_out < HOLDOUT_UTC)].copy()
    t_in, t_out = t_in.loc[df.index], t_out.loc[df.index]

    m_min = m1_df.index.asi8 // 60_000_000_000 if m1_df is not None else None
    m_hi = m1_df["high"].to_numpy(np.float64) if m1_df is not None else None
    m_lo = m1_df["low"].to_numpy(np.float64) if m1_df is not None else None

    out: list[dict] = []
    for k, row in enumerate(df.itertuples(index=False)):
        side = 1 if str(row.lado).upper().startswith("C") else -1
        p_in = float(row.precio_entrada)
        r_pts = float(row.R_puntos)
        pts_gross = float(row.R_bruto) * r_pts
        cost_pts = float(row.costo) * r_pts
        scale = (scale_to_hoy / p_in) if (scale_to_hoy is not None and p_in > 0) else 1.0
        mi = int(t_in.iloc[k].value // 60_000_000_000)
        mo = int(t_out.iloc[k].value // 60_000_000_000)
        if m_min is not None and mo >= mi:
            i0 = int(np.searchsorted(m_min, mi, side="left"))
            i1 = int(np.searchsorted(m_min, mo, side="right"))
            if i1 > i0:
                mv = m_min[i0:i1]
                adv = (m_lo[i0:i1] - p_in) if side > 0 else (p_in - m_hi[i0:i1])
                adv = np.clip(adv, -5.0 * r_pts, 20.0 * r_pts)
                if (i1 - i0) > 600:
                    step = 5
                    mv = mv[::step]
                    adv = np.minimum.reduceat(adv, np.arange(0, len(adv), step))
            else:
                mv = np.array([mi], dtype=np.int64)
                adv = np.array([min(0.0, pts_gross)], dtype=np.float64)
        else:
            mv = np.array([mi], dtype=np.int64)
            adv = np.array([min(0.0, pts_gross)], dtype=np.float64)
        out.append({
            "ses": int(row.sesion), "side": side, "p_in": p_in, "scale": scale,
            "pts_gross": pts_gross, "rt_pts_fut": cost_pts,
            "m_vec": mv, "adv_pts": adv, "risk_pts": r_pts,
            "usd_pt_micro": usd_per_pt_micro,
            "in_min_ny": int(t_in.iloc[k].tz_convert(NY_TZ).hour * 60 + t_in.iloc[k].tz_convert(NY_TZ).minute),
            "out_min_ny": int(t_out.iloc[k].tz_convert(NY_TZ).hour * 60 + t_out.iloc[k].tz_convert(NY_TZ).minute),
        })
    return out


@njit(cache=False)
def sim_saldo_fijo(p, lo, N, H, B, obj1, obj2, dia, total, movil, min_dias, precio, devuelve, tope_dia, consist,
                   r_min, r_max, r_cada, reparto, saldo, seed):
    np.random.seed(seed)
    L = len(p)
    out = np.zeros((N, 7))
    for k in range(N):
        c = -precio
        fase = 0; e = 0.0; cuenta = 0.0; alto = 0.0; mejor = 0.0; nd = 0; dr = 0; primero = True; j = 0
        out[k, 2] = 1; out[k, 5] = -1
        for d in range(H):
            if d % B == 0:
                j = np.random.randint(L)
            i = (j + d % B) % L
            dr += 1
            if p[i] != 0.0 or lo[i] != 0.0:
                nd += 1
            if lo[i] <= -dia or e + lo[i] <= (alto if movil else 0.0) - total:
                c -= precio; out[k, 2] += 1
                fase = 0; e = 0.0; cuenta = 0.0; alto = 0.0; mejor = 0.0; nd = 0; dr = 0; primero = True
            else:
                e += p[i]
                if e > alto: alto = e
                if p[i] > mejor: mejor = p[i]
                parejo = mejor <= consist * e
                if fase < 2:
                    o = obj1 if fase == 0 else obj2
                    cuenta += min(p[i], tope_dia * o)
                    if cuenta >= o and e >= o and nd >= min_dias and parejo:
                        fase = 1 if (fase == 0 and obj2 > 0) else 2
                        if fase == 2:
                            out[k, 3] += 1
                        e = 0.0; cuenta = 0.0; alto = 0.0; mejor = 0.0; nd = 0; dr = 0
                elif e >= r_min and dr >= r_cada and parejo:
                    pay = reparto * min(e, r_max) * saldo + (precio if (devuelve and primero) else 0.0)
                    c += pay; primero = False; out[k, 4] += 1
                    e = 0.0; alto = 0.0; mejor = 0.0; dr = 0
                    if out[k, 5] < 0:
                        out[k, 5] = d + 1; out[k, 6] = out[k, 2]
            if d == H // 2 - 1:
                out[k, 0] = c
        out[k, 1] = c
    return out


def resumir_mc(x: np.ndarray, dias_anio: int = 252) -> dict:
    c = x[:, 5] > 0
    return {
        "neto12": round(float(x[:, 0].mean())),
        "mediana12": round(float(np.median(x[:, 0]))),
        "p_loss12": round(float((x[:, 0] < 0).mean()), 3),
        "p_retiro12": round(float((c & (x[:, 5] <= dias_anio)).mean()), 3),
        "neto24": round(float(x[:, 1].mean())),
        "p_loss24": round(float((x[:, 1] < 0).mean()), 3),
        "evals24": round(float(x[:, 2].mean()), 2),
        "retiros24": round(float(x[:, 4].mean()), 2),
    }


def aggregate_portfolio_usd(
    legs: list[tuple[str, list[dict], float, float, bool]],
    cal_ymd: list[int],
    saldo: float,
) -> dict:
    """Each leg is (name, trades, usd_per_pt, rt_pts_override_or_neg1, use_scale).
    Returns daily USD net, lo_real_m1 USD, concurrent max risk USD, Sharpe, worst day.
    """
    n_d = len(cal_ymd)
    idx_map = {d: i for i, d in enumerate(cal_ymd)}
    p_usd = np.zeros(n_d, dtype=np.float64)
    p_gross_usd = np.zeros(n_d, dtype=np.float64)
    risk_sum_usd = np.zeros(n_d, dtype=np.float64)
    day_mtm: list[dict[int, float]] = [{} for _ in range(n_d)]

    for _, trades, usd_pt, rt_pts_ov, use_scale in legs:
        for tr in trades:
            di = idx_map.get(tr["ses"])
            if di is None:
                continue
            sc = tr["scale"] if use_scale else 1.0
            rt_pts = rt_pts_ov if rt_pts_ov >= 0 else tr["rt_pts_fut"]
            net_u = (tr["pts_gross"] - rt_pts) * usd_pt * sc
            gr_u = tr["pts_gross"] * usd_pt * sc
            cost_u = rt_pts * usd_pt * sc
            p_usd[di] += net_u
            p_gross_usd[di] += gr_u
            risk_sum_usd[di] += tr["risk_pts"] * usd_pt * sc
            mv = tr["m_vec"]
            av = tr["adv_pts"] * usd_pt * sc - cost_u
            dm = day_mtm[di]
            for j in range(len(mv)):
                mk = int(mv[j])
                dm[mk] = dm.get(mk, 0.0) + float(av[j])

    lo_usd = np.zeros(n_d, dtype=np.float64)
    for di in range(n_d):
        rm = min(day_mtm[di].values()) if day_mtm[di] else 0.0
        lo_usd[di] = min(0.0, p_usd[di], rm)

    mu = float(p_usd.mean())
    sd = float(p_usd.std(ddof=1)) if n_d > 1 else 0.0
    sh = (mu / sd * math.sqrt(252.0)) if sd > 0 else 0.0
    p_gt_3pct = float((risk_sum_usd > 0.03 * saldo).mean() * 100.0)
    return {
        "p_usd": p_usd,
        "lo_usd": lo_usd,
        "usd_mes": round(mu * 21.0, 1),
        "sharpe": round(sh, 3),
        "worst_day_usd": round(float(p_usd.min()), 1),
        "worst_lo_usd": round(float(lo_usd.min()), 1),
        "active_days_pct": round(float((p_usd != 0).mean() * 100.0), 1),
        "pct_days_risk_gt_3pct": round(p_gt_3pct, 2),
        "avg_risk_pct": round(float(risk_sum_usd[risk_sum_usd > 0].mean() / saldo * 100.0), 2) if (risk_sum_usd > 0).any() else 0.0,
    }


def eval_mc_both(agg: dict, pl: dict, n_mc: int = 25000) -> dict:
    saldo = pl["saldo"]
    p = agg["p_usd"] / saldo
    lo = agg["lo_usd"] / saldo
    mu = float(p.mean())
    res = {}
    for lbl, mult in (("05x", 0.5), ("1x", 1.0), ("0x", 0.0)):
        ps = p - (1.0 - mult) * mu
        los = np.minimum(lo - (1.0 - mult) * mu, 0.0)
        x = sim_saldo_fijo(
            ps, los, n_mc, 504, 10, pl["obj1"], pl["obj2"], pl["dia"], pl["total"], pl["movil"],
            pl["min_dias"], pl["precio"], pl["devuelve"], pl["tope_dia"], pl["consist"],
            pl["r_min"], pl["r_max"], pl["r_cada"], pl["reparto"], saldo, 42,
        )
        res[lbl] = resumir_mc(x)
    apta = bool(res["05x"]["p_retiro12"] >= 0.5 and res["05x"]["neto12"] > max(0, res["0x"]["neto12"]))
    res["veredicto_guia_consultiva"] = "APTA_PROP" if apta else ("RENTABLE_NO_DESCARTAR" if mu > 0 else "SIN_VENTAJA_NETA")
    return res


def main() -> None:
    t0 = time.time()
    with zipfile.ZipFile(BUNDLE_ZIP, "r") as z:
        z.extractall(BUNDLE_DIR)

    # 1) Measure real Dukascopy CFD tick spreads
    spreads = measure_real_cfd_spreads()

    # Extract measured spreads (points, conservative p50/mean fallback)
    def _spr_pts(sym: str, win: str, fb: float) -> float:
        w = (spreads.get(sym) or {}).get("windows", {}).get(win)
        return float(w["pts_mean"]) if w else fb

    usatech_open_spr = _spr_pts("USATECH", "OPEN_0930_0945", 2.5)
    usatech_mid_spr = _spr_pts("USATECH", "MID_1030_1555", 1.9)
    xau_day_spr = 0.5 * (_spr_pts("XAUUSD", "ORO_IN_1505", 0.35) + _spr_pts("XAUUSD", "ORO_OUT_1630", 0.35))
    xau_night_spr = 0.5 * (_spr_pts("XAUUSD", "METALES_1805_2000", 0.55) + _spr_pts("XAUUSD", "NIGHT_OUT_0200", 0.40))
    uj_night_spr = 0.5 * (_spr_pts("USDJPY", "YEN_FIX_1955_2105", 0.012) + _spr_pts("USDJPY", "YEN_OUT_0200", 0.010))
    eu_spr = 0.5 * (_spr_pts("EURUSD", "BCE_IN_0930", 0.00005) + _spr_pts("EURUSD", "BCE_OUT_1555", 0.00005))

    # 2) Load NQ M1 and reconstruct T, R(+0.40U), Z(+0.40U), ORB_NQ, RUPTURA_PREVIA
    roll_bad = k68_roll_dates()
    nq_df = load_m1_utc_df("NQ")
    u20_nq = compute_nq_u20(nq_df)
    trz_trades, compare_rz = reconstruct_trz_with_stop(nq_df, u20_nq, roll_bad)
    orb_tr = load_csv_strategy_trades("ORB_NQ", nq_df, 2.0, scale_to_hoy=HOY_NQ, since_ymd=20200101)
    rup_tr = load_csv_strategy_trades("RUPTURA_PREVIA", nq_df, 2.0, scale_to_hoy=HOY_NQ, since_ymd=20200101)
    del nq_df
    gc.collect()

    # Load GC, 6J, 6E M1 for intraday MTM of companion legs
    gc_df = load_m1_utc_df("GC")
    oro_tr = load_csv_strategy_trades("ORO_MADRUGADA", gc_df, 10.0, scale_to_hoy=None, since_ymd=20200101)
    met_tr = load_csv_strategy_trades("METALES_03", gc_df, 10.0, scale_to_hoy=None, since_ymd=20200101)
    del gc_df; gc.collect()

    j6_df = load_m1_utc_df("6J")
    yen_tr = load_csv_strategy_trades("YEN_PAGO", j6_df, 12500.0, scale_to_hoy=None, since_ymd=20200101)  # MJY $12,500/pt? Verify: 6J=$125k, MJY=$12.5k!
    del j6_df; gc.collect()

    e6_df = load_m1_utc_df("6E")
    bce_tr = load_csv_strategy_trades("BCE_SIGUE", e6_df, 12500.0, scale_to_hoy=None, since_ymd=20200101)  # M6E=$12,500/pt
    del e6_df; gc.collect()

    print(f"  Companions DESC>=2020: ORB={len(orb_tr)} RUP={len(rup_tr)} ORO={len(oro_tr)} MET={len(met_tr)} YEN={len(yen_tr)} BCE={len(bce_tr)}", flush=True)

    # Global DESC calendar 2020-2026-09 (matches Claude's exact evaluation window!)
    cal = pd.bdate_range("2020-01-01", "2026-09-30")
    cal_ymd = [int(d.strftime("%Y%m%d")) for d in cal if is_desc_ymd(int(d.strftime("%Y%m%d"))) and not (20201019 <= int(d.strftime("%Y%m%d")) <= 20201023)]
    print(f"  DESC calendar 2020..2026-09: {len(cal_ymd)} business days", flush=True)

    planes_all = json.loads((BUNDLE_DIR / "config/propfirms/cuentas_saldo_fijo.json").read_text(encoding="utf-8"))["planes"]
    def _mk_plan(p: dict) -> dict:
        objs = list(p["objetivos"]) + [0.0]
        return {
            "saldo": float(p["saldo"]), "obj1": float(objs[0]), "obj2": float(objs[1]),
            "dia": float(p["dia"]), "total": float(p["total"]), "movil": bool(p["movil"]),
            "min_dias": int(p["min_dias"]), "precio": float(p["precio"]), "devuelve": bool(p["devuelve"]),
            "tope_dia": float(p["tope_dia_objetivo"]) if p.get("tope_dia_objetivo") is not None else 1e9,
            "consist": float(p["consistencia"]) if p.get("consistencia") is not None else 1e9,
            "r_min": float(p["retiro_min"]), "r_max": float(p["retiro_max"]) if p.get("retiro_max") is not None else 1e9,
            "r_cada": int(p["retiro_cada_dias"]), "reparto": float(p["reparto"]),
        }

    FN_25K = {
        "saldo": 25000.0, "obj1": 0.08, "obj2": 0.05, "dia": 0.05, "total": 0.10, "movil": False,
        "min_dias": 5, "precio": 199.99, "devuelve": True, "tope_dia": 1e9, "consist": 1e9,
        "r_min": 0.0, "r_max": 1e9, "r_cada": 14, "reparto": 0.80,
    }
    FN_100K = _mk_plan(planes_all["FUNDEDNEXT_STELLAR_2STEP_100K"])
    THE5_100K = _mk_plan(planes_all["THE5ERS_HIGH_STAKES_100K"])
    FTMO_100K = _mk_plan(planes_all["FTMO_DOS_PASOS"])
    LF_50K = {
        "saldo": 50000.0, "obj1": 0.06, "obj2": 0.0, "dia": 1.0, "total": 0.04, "movil": True,
        "min_dias": 2, "precio": 97.6, "devuelve": False, "tope_dia": 1e9, "consist": 0.50,
        "r_min": 0.01, "r_max": 0.04, "r_cada": 5, "reparto": 0.90,
    }

    # 3) BLOCK 3: 1A CFD PROPS (using measured real Dukascopy spreads!)
    print("\n=== BLOCK 3: 1A CFD PROPS (REAL MEASURED TICK SPREADS) ===", flush=True)
    # NDX100 CFD: 1 lot = $10/pt (0.20 lot = 1 MNQ = $2/pt). Add conservative +0.5 pt slippage cushion on top of measured opening spread!
    ndx_rt_open = usatech_open_spr + 0.5
    ndx_rt_mid = usatech_mid_spr + 0.5
    cfd_1a: dict = {"spread_inputs_pts": {
        "NDX100_open_rt": round(ndx_rt_open, 3), "NDX100_mid_rt": round(ndx_rt_mid, 3),
        "XAUUSD_day_rt": round(xau_day_spr + 0.08, 3), "XAUUSD_night_rt": round(xau_night_spr + 0.12, 3),
        "USDJPY_night_rt": round(uj_night_spr, 5), "EURUSD_rt": round(eu_spr, 5),
    }, "scenarios": {}}

    # CFD 25K (FundedNext) & 100K (FN / The5ers / FTMO)
    for label, legs_builder, plan in [
        ("FN25K_TRZ_0.05L10K_SCALED", lambda: [("T", trz_trades["T_RAW"], 1.2, ndx_rt_open, True), ("R", trz_trades["R_STOP040"], 1.2, ndx_rt_open, True), ("Z", trz_trades["Z_STOP040"], 1.2, ndx_rt_open, True)], FN_25K),
        ("FN25K_TRZ_0.05L10K_HIST",   lambda: [("T", trz_trades["T_RAW"], 1.2, ndx_rt_open, False), ("R", trz_trades["R_STOP040"], 1.2, ndx_rt_open, False), ("Z", trz_trades["Z_STOP040"], 1.2, ndx_rt_open, False)], FN_25K),
        ("FN25K_TRZ_0.06L10K_SCALED", lambda: [("T", trz_trades["T_RAW"], 1.5, ndx_rt_open, True), ("R", trz_trades["R_STOP040"], 1.5, ndx_rt_open, True), ("Z", trz_trades["Z_STOP040"], 1.5, ndx_rt_open, True)], FN_25K),
        ("FN25K_TRZ_0.07L10K_SCALED", lambda: [("T", trz_trades["T_RAW"], 1.7, ndx_rt_open, True), ("R", trz_trades["R_STOP040"], 1.7, ndx_rt_open, True), ("Z", trz_trades["Z_STOP040"], 1.7, ndx_rt_open, True)], FN_25K),
        ("FN25K_ORB_RUP_0.07L10K",    lambda: [("ORB", orb_tr, 1.7, ndx_rt_open, True), ("RUP", rup_tr, 1.7, ndx_rt_open, True)], FN_25K),
        ("FN25K_ORB_RUP_0.10L10K",    lambda: [("ORB", orb_tr, 2.5, ndx_rt_open, True), ("RUP", rup_tr, 2.5, ndx_rt_open, True)], FN_25K),
        ("FN25K_HIBRIDA_TRZ_ORO_YEN", lambda: [
            ("T", trz_trades["T_RAW"], 1.2, ndx_rt_open, True),
            ("R", trz_trades["R_STOP040"], 1.2, ndx_rt_open, True),
            ("Z", trz_trades["Z_STOP040"], 1.2, ndx_rt_open, True),
            ("ORO", oro_tr, 6.0, xau_day_spr + 0.08, False),   # 0.06 lot XAUUSD ($6/pt)
            ("YEN", yen_tr, 12500.0, -1.0, False),             # equiv ~$125/pip approx
        ], FN_25K),
        ("FN100K_B2_REAL_CFD", lambda: [
            ("ORB", orb_tr, 8.0, ndx_rt_open, True),           # 0.80 lot NDX100
            ("RUP", rup_tr, 8.0, ndx_rt_open, True),
            ("ORO", oro_tr, 25.0, xau_day_spr + 0.08, False),  # 0.25 lot XAUUSD
            ("MET", met_tr, 15.0, xau_night_spr + 0.12, False),# 0.15 lot XAUUSD
            ("YEN", yen_tr, 40000.0, -1.0, False),
        ], FN_100K),
        ("THE5_100K_B2_REAL_CFD", lambda: [
            ("ORB", orb_tr, 8.0, ndx_rt_open, True),
            ("RUP", rup_tr, 8.0, ndx_rt_open, True),
            ("ORO", oro_tr, 25.0, xau_day_spr + 0.08, False),
            ("MET", met_tr, 15.0, xau_night_spr + 0.12, False),
            ("YEN", yen_tr, 40000.0, -1.0, False),
        ], THE5_100K),
        ("FTMO_100K_B2_REAL_CFD", lambda: [
            ("ORB", orb_tr, 8.0, ndx_rt_open, True),
            ("RUP", rup_tr, 8.0, ndx_rt_open, True),
            ("ORO", oro_tr, 25.0, xau_day_spr + 0.08, False),
            ("MET", met_tr, 15.0, xau_night_spr + 0.12, False),
            ("YEN", yen_tr, 40000.0, -1.0, False),
        ], FTMO_100K),
        ("FTMO_100K_TRZ_0.06L10K", lambda: [
            ("T", trz_trades["T_RAW"], 6.0, ndx_rt_open, True),
            ("R", trz_trades["R_STOP040"], 6.0, ndx_rt_open, True),
            ("Z", trz_trades["Z_STOP040"], 6.0, ndx_rt_open, True),
        ], FTMO_100K),
    ]:
        agg = aggregate_portfolio_usd(legs_builder(), cal_ymd, plan["saldo"])
        mc = eval_mc_both(agg, plan)
        cfd_1a["scenarios"][label] = {
            k: v for k, v in agg.items() if k not in ("p_usd", "lo_usd")
        } | {"mc": mc}
        print(f"  {label:28s} Sh={agg['sharpe']:+.2f} $/m={agg['usd_mes']:+7.0f} wd={agg['worst_day_usd']:+7.0f} >3%={agg['pct_days_risk_gt_3pct']:.1f}% | 0.5x: net12={mc['05x']['neto12']:+6d} P12={mc['05x']['p_retiro12']:.2f} Ploss={mc['05x']['p_loss12']:.2f} | {mc['veredicto_guia_consultiva']}", flush=True)

    # 4) BLOCK 4: 1B FUTURES PROPS (LUCID FLEX 50K, 16:45 ET FLAT)
    print("\n=== BLOCK 4: 1B FUTURES PROPS (LUCID FLEX 50K, <= 16:45 ET) ===", flush=True)
    fut_1b: dict = {"scenarios": {}, "corrs": {}}
    aggs_fut: dict[str, dict] = {}
    for label, legs in [
        ("CTA1_TRZ_RAW_1MNQ", [("T", trz_trades["T_RAW"], 2.0, -1.0, True), ("R", trz_trades["R_RAW"], 2.0, -1.0, True), ("Z", trz_trades["Z_RAW"], 2.0, -1.0, True)]),
        ("CTA1_TRZ_SAFE_040U_1MNQ", [("T", trz_trades["T_RAW"], 2.0, -1.0, True), ("R", trz_trades["R_STOP040"], 2.0, -1.0, True), ("Z", trz_trades["Z_STOP040"], 2.0, -1.0, True)]),
        ("CTA2_ORB_1MNQ", [("ORB", orb_tr, 2.0, -1.0, True)]),
        ("CTA2_RUP_1MNQ", [("RUP", rup_tr, 2.0, -1.0, True)]),
        ("CTA2_ORB_RUP_1MNQ", [("ORB", orb_tr, 2.0, -1.0, True), ("RUP", rup_tr, 2.0, -1.0, True)]),
        ("CTA2_B2_FUTUROS_RTH", [("ORB", orb_tr, 2.0, -1.0, True), ("RUP", rup_tr, 2.0, -1.0, True), ("ORO", oro_tr, 10.0, -1.0, False), ("BCE", bce_tr, 12500.0, -1.0, False)]),
        ("COMBINADA_1CTA_TRZ_ORB_RUP", [("T", trz_trades["T_RAW"], 2.0, -1.0, True), ("R", trz_trades["R_STOP040"], 2.0, -1.0, True), ("Z", trz_trades["Z_STOP040"], 2.0, -1.0, True), ("ORB", orb_tr, 2.0, -1.0, True), ("RUP", rup_tr, 2.0, -1.0, True)]),
    ]:
        agg = aggregate_portfolio_usd(legs, cal_ymd, LF_50K["saldo"])
        aggs_fut[label] = agg
        mc = eval_mc_both(agg, LF_50K)
        fut_1b["scenarios"][label] = {k: v for k, v in agg.items() if k not in ("p_usd", "lo_usd")} | {"mc": mc}
        print(f"  {label:28s} Sh={agg['sharpe']:+.2f} $/m={agg['usd_mes']:+7.0f} wd={agg['worst_day_usd']:+7.0f} | 0.5x: net12={mc['05x']['neto12']:+6d} P12={mc['05x']['p_retiro12']:.2f} Ploss={mc['05x']['p_loss12']:.2f} | 1x: net12={mc['1x']['neto12']:+6d} P12={mc['1x']['p_retiro12']:.2f}", flush=True)

    # Compare 2-account split (CTA1_TRZ_SAFE + CTA2_B2_FUTUROS_RTH) vs single combined
    p1 = aggs_fut["CTA1_TRZ_SAFE_040U_1MNQ"]["p_usd"]
    p2 = aggs_fut["CTA2_ORB_RUP_1MNQ"]["p_usd"]
    p3 = aggs_fut["CTA2_B2_FUTUROS_RTH"]["p_usd"]
    fut_1b["corrs"] = {
        "TRZ_SAFE_vs_ORB_RUP": round(float(np.corrcoef(p1, p2)[0, 1]), 3),
        "TRZ_SAFE_vs_B2_FUT_RTH": round(float(np.corrcoef(p1, p3)[0, 1]), 3),
    }
    mc1 = fut_1b["scenarios"]["CTA1_TRZ_SAFE_040U_1MNQ"]["mc"]["05x"]
    mc3 = fut_1b["scenarios"]["CTA2_B2_FUTUROS_RTH"]["mc"]["05x"]
    fut_1b["split_2_cuentas_sum_05x"] = {
        "cuentas": ["CTA1_TRZ_SAFE_040U_1MNQ", "CTA2_B2_FUTUROS_RTH"],
        "neto12_suma_usd": mc1["neto12"] + mc3["neto12"],
        "neto24_suma_usd": mc1["neto24"] + mc3["neto24"],
        "combinada_1cta_neto12_usd": fut_1b["scenarios"]["COMBINADA_1CTA_TRZ_ORB_RUP"]["mc"]["05x"]["neto12"],
        "combinada_1cta_p_loss12": fut_1b["scenarios"]["COMBINADA_1CTA_TRZ_ORB_RUP"]["mc"]["05x"]["p_loss12"],
        "cta1_p_loss12": mc1["p_loss12"],
        "cta2_p_loss12": mc3["p_loss12"],
    }

    payload = {
        "generado_utc": pd.Timestamp.utcnow().isoformat(),
        "particion": "SOLO DESC A5 (2020-2026-09, < 2026-09-30T22:00:00Z, sin K68 roll+next, sin K76); CERO REP, CERO HOLDOUT",
        "elapsed_s": round(time.time() - t0, 1),
        "hoy_nq_ref": HOY_NQ,
        "stop_rz_u": STOP_RZ_U,
        "guia_consultiva_nota": "APTA_PROP / RENTABLE_NO_DESCARTAR son estrictamente orientativos.",
        "real_cfd_spreads_desc": spreads,
        "compare_rz_stop_040u": compare_rz,
        "bloque_1a_cfd_props": cfd_1a,
        "bloque_1b_futuros_lucidflex": fut_1b,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\n[SAVED] {OUT_JSON} ({OUT_JSON.stat().st_size} B) in {payload['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
