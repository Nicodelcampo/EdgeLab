#!/usr/bin/env python3
"""Colab Study 1B (EXACT PARITY): Paridad DESC (<=5%, esperado 0.0%) + lectura UNICA congelada REP A5
de SCHERMAN S3_GLOBAL_EQ (8 indices) + S1_DIV_VOL (4 pares).

Alineado verbatim a colab_ronda_e_desc.py (VOL_FILE=cboe_11_volatility_daily_dev_ext2006.parquet,
FUT_SLUG=edgelab-nt8-m1-v2-20261222, M1_SLUG=edgelab-dukascopy-m1-20261222, load_daily, eval_s3, eval_s1,
backtest_vs_uncond).

AUTORIZADO POR NICO EL 2026-12-31. STRICTLY < 2026-09-30T22:00:00Z. CERO HOLDOUT / HOLDOUT_SELLADO.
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
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

OUT_JSON = Path("/content/scherman_rep.json")
DATA_DIR = Path("/content/scherman_rep_data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

HOLDOUT_UTC = pd.Timestamp("2026-09-30T22:00:00Z")
HOLDOUT_FIRST_YMD = 20261001
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

VOL_SLUG = "nicolasbuttaro/edgelab-cboe-vol-11-diario-20261228"
VOL_FILE = "cboe_11_volatility_daily_dev_ext2006.parquet"
FUT_SLUG = "nicolasbuttaro/edgelab-nt8-m1-v2-20261222"
M1_SLUG = "nicolasbuttaro/edgelab-dukascopy-m1-20261222"


def a5_meses(anio: int) -> dict[int, str]:
    anio = int(anio)
    if anio not in _A5_CACHE:
        sem = int.from_bytes(
            hashlib.sha256(f"{A5_SEMILLA}:{anio}".encode()).digest()[:8], "little"
        )
        perm = np.random.default_rng(sem).permutation(np.arange(1, 13))
        out, i = {}, 0
        for nombre, k in A5_REPARTO:
            for m in perm[i:i + k]:
                out[int(m)] = nombre
            i += k
        _A5_CACHE[anio] = out
    return _A5_CACHE[anio]


def is_partition_ymd(ymd: int, target_bloque: str) -> bool:
    if ymd >= HOLDOUT_FIRST_YMD or ymd < 20060101:
        return False
    return a5_meses(ymd // 10000)[(ymd // 100) % 100] == target_bloque


def download_file(slug: str, fname: str) -> Path:
    target = DATA_DIR / fname
    if not target.exists():
        print(f"  DL {slug} :: {fname}", flush=True)
        for att in range(3):
            r = subprocess.run(
                ["kaggle", "datasets", "download", "-d", slug, "-f", fname, "-p", str(DATA_DIR), "--force"],
                capture_output=True, text=True,
            )
            if r.returncode == 0:
                break
            if att == 2:
                raise RuntimeError(f"Failed {slug}/{fname}: {r.stderr[-300:]}")
            time.sleep(4 * (att + 1))
        zf = DATA_DIR / f"{fname}.zip"
        if zf.exists():
            with zipfile.ZipFile(zf, "r") as z:
                z.extractall(DATA_DIR)
            zf.unlink()
    assert target.exists(), f"Missing {target}"
    return target


def load_daily(slug: str, fname: str, mode: str) -> pd.DataFrame:
    """Exact copy of colab_ronda_e_desc.py load_daily (rth_us or utc)."""
    df = pd.read_parquet(download_file(slug, fname))
    cols = {c.lower(): c for c in df.columns}
    tcol = next((cols[k] for k in ("time_utc_ns", "ts_utc_ns", "time_utc", "datetime", "timestamp", "time") if k in cols), None)
    idx = pd.DatetimeIndex(pd.to_datetime(df[tcol], unit="ns" if (tcol and "ns" in tcol) else None, utc=True)) if tcol else pd.DatetimeIndex(df.index)
    idx = idx.tz_localize("UTC") if idx.tz is None else idx.tz_convert("UTC")

    def _mid(b_name: str, a_name: str, fallback: str):
        if b_name in cols and a_name in cols:
            return 0.5 * (df[cols[b_name]].to_numpy(np.float64) + df[cols[a_name]].to_numpy(np.float64))
        return df[cols[fallback]].to_numpy(np.float64)

    w = pd.DataFrame({
        "open": _mid("bid_open", "ask_open", "open"),
        "high": _mid("bid_high", "ask_high", "high"),
        "low": _mid("bid_low", "ask_low", "low"),
        "close": _mid("bid_close", "ask_close", "close"),
    }, index=idx)
    w = w.loc[w.index < HOLDOUT_UTC]
    w = w[~w.index.duplicated(keep="last")].sort_index()

    if mode == "rth_us":
        ny = w.index.tz_convert("America/New_York")
        m = ((ny.hour == 9) & (ny.minute >= 30)) | ((ny.hour >= 10) & (ny.hour < 16))
        w = w[m]
        d_norm = ny[m].normalize().tz_localize(None)
    else:
        d_norm = w.index.normalize().tz_localize(None)

    daily = w.groupby(d_norm).agg(
        open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"), bars=("close", "count")
    ).sort_index()
    daily = daily[(daily.index.dayofweek < 5) & (daily["bars"] >= 30) & (daily["close"] > 0)]
    daily = daily.loc[daily.index < pd.Timestamp("2026-10-01")]
    return daily


def _welch(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    diff = float(x.mean() - y.mean())
    vx = float(x.var(ddof=1)) / len(x) if len(x) > 1 else 0.0
    vy = float(y.var(ddof=1)) / len(y) if len(y) > 1 else 0.0
    se = float(np.sqrt(vx + vy))
    return diff, (diff / se if se > 0 else 0.0)


def backtest_vs_uncond(
    df: pd.DataFrame,
    entry_cond: np.ndarray,
    exit_fn,
    cost_bps: float,
    max_hold: int,
    label: str,
    target_bloque: str,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Exact copy of colab_ronda_e_desc.py backtest_vs_uncond, generalized to target_bloque."""
    dates = df.index
    ymd = (dates.year * 10000 + dates.month * 100 + dates.day).to_numpy(np.int32)
    op = df["open"].to_numpy(np.float64)
    cl = df["close"].to_numpy(np.float64)
    n = len(df)
    trades: list[dict[str, Any]] = []
    i = 205
    while i < n - 2:
        if not entry_cond[i] or not is_partition_ymd(int(ymd[i]), target_bloque):
            i += 1
            continue
        e_i = i + 1  # lat=1 next open
        if e_i >= n - 1 or not (np.isfinite(op[e_i]) and op[e_i] > 0):
            i += 1
            continue
        x_i = None
        for j in range(e_i + 1, min(n, e_i + max_hold + 1)):
            if exit_fn(j):
                x_i = j
                break
        if x_i is None:
            x_i = min(n - 1, e_i + max_hold)
        if int(ymd[x_i]) >= HOLDOUT_FIRST_YMD:
            break
        # Strict isolation check: never allow a HOLDOUT signal or >= 20261001 exit
        assert is_partition_ymd(int(ymd[i]), target_bloque)
        assert int(ymd[x_i]) < HOLDOUT_FIRST_YMD
        assert a5_meses(int(ymd[i]) // 10000)[(int(ymd[i]) // 100) % 100] != "HOLDOUT"

        gb = (cl[x_i] / op[e_i] - 1.0) * 1e4
        trades.append({
            "activo": label,
            "ymd_sig": int(ymd[i]),
            "ymd_in": int(ymd[e_i]),
            "ymd_out": int(ymd[x_i]),
            "hold": int(x_i - e_i),
            "gross_bps": float(gb),
            "net_bps": float(gb - cost_bps),
            "net2x_bps": float(gb - 2.0 * cost_bps),
            "cost_bps": float(cost_bps),
        })
        i = x_i + 1

    if not trades:
        return {
            "activo": label,
            "n": 0,
            "min_date": str(dates.min().date()) if n else None,
            "max_date": str(dates.max().date()) if n else None,
        }, trades

    tdf = pd.DataFrame(trades)
    nb = tdf["net_bps"].to_numpy(np.float64)
    n2 = tdf["net2x_bps"].to_numpy(np.float64)
    ey = tdf["ymd_in"].to_numpy(np.int32)
    avg_h = max(1, int(round(tdf["hold"].mean())))

    # Unconditional matched-horizon non-overlapping baseline on same asset & partition
    ctrl = []
    for k in range(205, n - avg_h - 2, avg_h):
        if is_partition_ymd(int(ymd[k]), target_bloque) and int(ymd[k + 1 + avg_h]) < HOLDOUT_FIRST_YMD and op[k + 1] > 0:
            ctrl.append((cl[k + 1 + avg_h] / op[k + 1] - 1.0) * 1e4 - cost_bps)
    ctrl_arr = np.array(ctrl, dtype=np.float64)
    excess, t_ex = _welch(nb, ctrl_arr) if len(ctrl_arr) >= 10 else (0.0, 0.0)

    mu = float(nb.mean())
    sd = float(nb.std(ddof=1)) if len(nb) > 1 else 0.0
    t_net = mu / (sd / np.sqrt(len(nb))) if (len(nb) >= 3 and sd > 0) else 0.0
    wins = nb[nb > 0].sum()
    losses = -nb[nb < 0].sum()
    pf = float(wins / losses) if losses > 0 else 99.0
    wr = float((nb > 0).mean())
    ex5 = float(np.sort(nb)[:-5].mean()) if len(nb) > 8 else None
    eq = np.cumprod(1.0 + nb / 1e4)
    peak = np.maximum.accumulate(np.r_[1.0, eq])[1:]
    dd = float((eq / peak - 1.0).min() * 100.0)
    m_ea = ey <= 20201231
    m_la = ey >= 20210101
    yrs = max(1.0, (int(ey.max()) // 10000 - int(ey.min()) // 10000 + 1))

    return {
        "activo": label,
        "min_date": str(dates.min().date()),
        "max_date": str(dates.max().date()),
        "cost_bps": cost_bps,
        "n": int(len(nb)),
        "ops_per_yr": round(len(nb) / yrs, 2),
        "avg_hold_d": round(float(tdf["hold"].mean()), 2),
        "wr": round(wr, 4),
        "pf": round(pf, 3),
        "net_bps": round(mu, 2),
        "net2x_bps": round(float(n2.mean()), 2),
        "t_net": round(t_net, 3),
        "ctrl_uncond_bps": round(float(ctrl_arr.mean()), 2) if len(ctrl_arr) else None,
        "n_ctrl": int(len(ctrl_arr)),
        "excess_bps": round(excess, 2),
        "t_excess": round(t_ex, 3),
        "ex5_bps": round(ex5, 2) if ex5 is not None else None,
        "max_dd_pct": round(dd, 2),
        "early_bps": round(float(nb[m_ea].mean()), 2) if m_ea.any() else None,
        "late_bps": round(float(nb[m_la].mean()), 2) if m_la.any() else None,
    }, trades


def eval_s3(df: pd.DataFrame, label: str, cost_bps: float, target_bloque: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    c = df["close"]
    sma5 = c.rolling(5).mean()
    sma200 = c.rolling(200).mean()
    down3 = (c < c.shift(1)) & (c.shift(1) < c.shift(2)) & (c.shift(2) < c.shift(3))
    cond = (down3 & (c < sma5) & (sma200 > sma200.shift(1))).fillna(False).to_numpy(bool)
    s5_arr = sma5.to_numpy(np.float64)
    c_arr = c.to_numpy(np.float64)
    return backtest_vs_uncond(df, cond, lambda j: np.isfinite(s5_arr[j]) and c_arr[j] > s5_arr[j], cost_bps, 60, label, target_bloque)


def eval_s1(df: pd.DataFrame, vol_s: pd.Series, label: str, cost_bps: float, target_bloque: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    c = df["close"]
    v = vol_s.reindex(df.index).ffill()
    sma30 = c.rolling(30).mean()
    sd30 = c.rolling(30).std(ddof=1)
    bb_lo = sma30 - 2.0 * sd30
    c_prev_min = c.rolling(5, min_periods=5).min().shift(1)
    v_prev_max = v.rolling(5, min_periods=5).max().shift(1)
    cond = ((c <= c_prev_min) & (v < v_prev_max) & (c > bb_lo) & (c < sma30)).fillna(False).to_numpy(bool)
    s30_arr = sma30.to_numpy(np.float64)
    bl_arr = bb_lo.to_numpy(np.float64)
    c_arr = c.to_numpy(np.float64)
    return backtest_vs_uncond(
        df, cond,
        lambda j: (np.isfinite(s30_arr[j]) and c_arr[j] > s30_arr[j]) or (np.isfinite(bl_arr[j]) and c_arr[j] < bl_arr[j]),
        cost_bps, 45, label, target_bloque,
    )


def summarize_basket(
    trades_by_asset: dict[str, list[dict[str, Any]]],
    df_map: dict[str, pd.DataFrame],
    cost_map: dict[str, float],
    target_bloque: str,
) -> dict[str, Any]:
    all_t: list[dict[str, Any]] = []
    all_ctrl: list[float] = []
    n_pos = 0
    for k, tr in trades_by_asset.items():
        if tr and float(np.mean([t["net_bps"] for t in tr])) > 0.0:
            n_pos += 1
        all_t.extend(tr)
        if tr and k in df_map:
            df = df_map[k]
            cost_bps = cost_map[k]
            dates = df.index
            ymd = (dates.year * 10000 + dates.month * 100 + dates.day).to_numpy(np.int32)
            op = df["open"].to_numpy(np.float64)
            cl = df["close"].to_numpy(np.float64)
            n = len(df)
            avg_h = max(1, int(round(float(np.mean([t["hold"] for t in tr])))))
            for idx in range(205, n - avg_h - 2, avg_h):
                if is_partition_ymd(int(ymd[idx]), target_bloque) and int(ymd[idx + 1 + avg_h]) < HOLDOUT_FIRST_YMD and op[idx + 1] > 0:
                    all_ctrl.append((cl[idx + 1 + avg_h] / op[idx + 1] - 1.0) * 1e4 - cost_bps)
    if not all_t:
        return {"n": 0, "n_assets_pos": f"0/{len(trades_by_asset)}"}

    net = np.array([t["net_bps"] for t in all_t], dtype=np.float64)
    net2 = np.array([t["net2x_bps"] for t in all_t], dtype=np.float64)
    ctrl = np.array(all_ctrl, dtype=np.float64) if all_ctrl else np.array([0.0], dtype=np.float64)
    ex_bps = float(net.mean() - ctrl.mean())
    # Cluster SE by entry date to avoid inflating N from cross-asset correlation
    tdf = pd.DataFrame({"ymd": [t["ymd_in"] for t in all_t], "net": net})
    g = tdf.groupby("ymd")["net"].mean()
    se_t = (float(g.std(ddof=1)) / math.sqrt(len(g))) if (len(g) >= 3 and float(g.std(ddof=1)) > 0) else 0.0
    se_c = (float(ctrl.std(ddof=1)) / math.sqrt(len(ctrl))) if len(ctrl) >= 5 else 0.0
    se = math.sqrt(se_t ** 2 + se_c ** 2)
    t_ex = ex_bps / se if se > 0 else 0.0
    t_net_day = (float(g.mean()) / se_t) if se_t > 0 else 0.0
    ymds = np.array([t["ymd_in"] for t in all_t], dtype=np.int32)
    ps, ns = float(net[net > 0].sum()), float(abs(net[net < 0].sum()))
    max_ymd_out = int(max(t["ymd_out"] for t in all_t))
    assert max_ymd_out < HOLDOUT_FIRST_YMD, f"Leak detected: ymd_out={max_ymd_out}"
    return {
        "n": int(len(net)),
        "n_days": int(len(g)),
        "n_ctrl": int(len(ctrl)),
        "n_assets_pos": f"{n_pos}/{len(trades_by_asset)}",
        "wr_pct": round(float((net > 0).mean() * 100.0), 2),
        "pf": round(ps / ns if ns > 0 else 99.0, 3),
        "net_bps": round(float(net.mean()), 2),
        "net2x_bps": round(float(net2.mean()), 2),
        "t_net_day": round(float(t_net_day), 3),
        "ctrl_uncond_bps": round(float(ctrl.mean()), 2),
        "excess_bps": round(ex_bps, 2),
        "t_excess": round(float(t_ex), 3),
        "ex5_bps": round(float(np.sort(net)[:-5].mean()), 2) if len(net) > 8 else None,
        "ea_le2020": round(float(net[ymds <= 20201231].mean()), 2) if (ymds <= 20201231).any() else None,
        "la_ge2021": round(float(net[ymds >= 20210101].mean()), 2) if (ymds >= 20210101).any() else None,
        "max_ymd_out": max_ymd_out,
        "holdout_touched": 0,
    }


def main() -> None:
    t0 = time.time()
    print("=== STUDY 1B (EXACT PARITY): SCHERMAN S3_GLOBAL_EQ + S1_DIV_VOL ===", flush=True)

    # Load CBOE 11 vol extended to 2006+
    vdf = pd.read_parquet(download_file(VOL_SLUG, VOL_FILE))
    vdf.index = pd.DatetimeIndex(pd.to_datetime(vdf.index)).normalize()
    if vdf.index.tz is not None:
        vdf.index = vdf.index.tz_localize(None)
    vdf = vdf.loc[vdf.index < pd.Timestamp("2026-10-01")].sort_index()
    vdf = vdf[~vdf.index.duplicated(keep="last")]
    print(f"  [VOL] {VOL_FILE}: rows={len(vdf)} {vdf.index.min().date()}..{vdf.index.max().date()}", flush=True)
    for col in ("vxd_close", "vxn_close", "gvz_close", "rvx_close"):
        nn = vdf[col].dropna()
        print(f"    {col}: nonnull={len(nn)} {nn.index.min().date()}..{nn.index.max().date()}", flush=True)

    # Load universe (only the 10 assets needed for frozen S3_GLOBAL_EQ + S1_DIV_VOL)
    asset_specs = [
        ("ES_FUT", FUT_SLUG, "ES_M1_nonadj_utc.parquet", "rth_us"),
        ("NQ_FUT", FUT_SLUG, "NQ_M1_nonadj_utc.parquet", "rth_us"),
        ("YM_FUT", FUT_SLUG, "YM_M1_nonadj_utc.parquet", "rth_us"),
        ("EMD_FUT", FUT_SLUG, "EMD_M1_nonadj_utc.parquet", "rth_us"),
        ("RTY_FUT", FUT_SLUG, "RTY_M1_nonadj_utc.parquet", "rth_us"),
        ("JPNIDXJPY", M1_SLUG, "JPNIDXJPY_m1.parquet", "utc"),
        ("FRAIDXEUR", M1_SLUG, "FRAIDXEUR_m1.parquet", "utc"),
        ("ESPIDXEUR", M1_SLUG, "ESPIDXEUR_m1_jforex.parquet", "utc"),
        ("AUSIDXAUD", M1_SLUG, "AUSIDXAUD_m1.parquet", "utc"),
        ("XAUUSD", M1_SLUG, "XAUUSD_m1_jforex.parquet", "utc"),
    ]
    d1_map: dict[str, pd.DataFrame] = {}
    for nm, slug, fname, mode in asset_specs:
        d1_map[nm] = load_daily(slug, fname, mode)
        print(f"  [D1] {nm:10s}: {len(d1_map[nm]):4d}d ({d1_map[nm].index.min().date()}..{d1_map[nm].index.max().date()})", flush=True)
        gc.collect()

    # --- STEP A: OBLIGATORY DESC PARITY GATE (<= 5% relative error on n; expected 0.0%) ---
    print("\n--- STEP A: DESC PARITY GATE ---", flush=True)
    targets = {
        "S3_ES_FUT": (123, 40.02, 31.35),
        "S3_JPNIDXJPY": (57, 67.88, 61.18),
        "S1_YM_FUT+VXD": (78, 110.82, 102.15),
        "S1_XAUUSD+GVZ": (71, 82.63, 62.74),
    }
    p_es, _ = eval_s3(d1_map["ES_FUT"], "ES_FUT", 2.0, "DESC")
    p_jpn, _ = eval_s3(d1_map["JPNIDXJPY"], "JPNIDXJPY", 4.0, "DESC")
    p_ym, _ = eval_s1(d1_map["YM_FUT"], vdf["vxd_close"], "YM_FUT+VXD", 2.0, "DESC")
    p_xau, _ = eval_s1(d1_map["XAUUSD"], vdf["gvz_close"], "XAUUSD+GVZ", 4.0, "DESC")

    got = {
        "S3_ES_FUT": p_es,
        "S3_JPNIDXJPY": p_jpn,
        "S1_YM_FUT+VXD": p_ym,
        "S1_XAUUSD+GVZ": p_xau,
    }
    parity_report: dict[str, Any] = {}
    max_rel_err = 0.0
    for k, (tn, tnet, tex) in targets.items():
        g = got[k]
        rel = abs(g["n"] - tn) / tn
        max_rel_err = max(max_rel_err, rel)
        parity_report[k] = {
            "target_n": tn, "got_n": g["n"], "rel_err": round(rel, 4),
            "target_net_bps": tnet, "got_net_bps": g.get("net_bps"),
            "target_ex_bps": tex, "got_ex_bps": g.get("excess_bps"),
        }
        print(f"  [PARITY] {k:15s}: n={g['n']} (tgt {tn}, err={rel:.4f}) | net={g.get('net_bps')} (tgt {tnet}) | EX={g.get('excess_bps')} (tgt {tex})", flush=True)

    if max_rel_err > 0.05:
        OUT_JSON.write_text(json.dumps({
            "abort": "PARITY_FAIL",
            "max_rel_err": round(max_rel_err, 4),
            "parity_report": parity_report,
        }, indent=2), encoding="utf-8")
        print(f"ABORT: max_rel_err={max_rel_err:.4f} > 0.05. REP NOT READ.", flush=True)
        raise SystemExit(2)

    print(f"  [PARITY PASS] max_rel_err={max_rel_err:.4f} <= 0.05", flush=True)

    # Compute full DESC reference baskets for exact DESC->REP comparison
    s3_specs = [
        ("ES_FUT", 2.0), ("NQ_FUT", 2.0), ("YM_FUT", 2.0), ("EMD_FUT", 2.5),
        ("JPNIDXJPY", 4.0), ("FRAIDXEUR", 4.0), ("ESPIDXEUR", 4.0), ("AUSIDXAUD", 4.0),
    ]
    s1_specs = [
        ("YM_FUT", "vxd_close", "VXD", 2.0),
        ("NQ_FUT", "vxn_close", "VXN", 2.0),
        ("XAUUSD", "gvz_close", "GVZ", 4.0),
        ("RTY_FUT", "rvx_close", "RVX", 2.5),
    ]

    print("\n--- DESC REFERENCE (2 BASKETS) ---", flush=True)
    s3_desc_t, s3_desc_a, s3_cost_map = {}, {}, {}
    for nm, cb in s3_specs:
        r, tr = eval_s3(d1_map[nm], nm, cb, "DESC")
        s3_desc_a[nm] = r
        s3_desc_t[nm] = tr
        s3_cost_map[nm] = cb
    s3_desc_basket = summarize_basket(s3_desc_t, d1_map, s3_cost_map, "DESC")
    print(f"  [DESC S3 BASKET]: {s3_desc_basket}", flush=True)

    s1_desc_t, s1_desc_a, s1_df_map, s1_cost_map = {}, {}, {}, {}
    for nm, vcol, vlab, cb in s1_specs:
        k = f"{nm}+{vlab}"
        r, tr = eval_s1(d1_map[nm], vdf[vcol], k, cb, "DESC")
        s1_desc_a[k] = r
        s1_desc_t[k] = tr
        s1_df_map[k] = d1_map[nm]
        s1_cost_map[k] = cb
    s1_desc_basket = summarize_basket(s1_desc_t, s1_df_map, s1_cost_map, "DESC")
    print(f"  [DESC S1 BASKET]: {s1_desc_basket}", flush=True)

    # --- STEP B: SINGLE FROZEN REP A5 READING (STRICTLY < 2026-09-30T22:00:00Z, ZERO HOLDOUT) ---
    print("\n--- STEP B: READING FROZEN REP A5 ---", flush=True)
    s3_rep_t, s3_rep_a = {}, {}
    for nm, cb in s3_specs:
        r, tr = eval_s3(d1_map[nm], nm, cb, "REP")
        s3_rep_a[nm] = r
        s3_rep_t[nm] = tr
        print(f"  [REP S3] {nm:10s}: n={r['n']:2d} net={r.get('net_bps')} ctrl={r.get('ctrl_uncond_bps')} EX={r.get('excess_bps')} t_ex={r.get('t_excess')} PF={r.get('pf')} WR={r.get('wr')}", flush=True)
    s3_rep_basket = summarize_basket(s3_rep_t, d1_map, s3_cost_map, "REP")
    n_s3_pos = int(s3_rep_basket["n_assets_pos"].split("/")[0])
    s3_rep_basket["criterios"] = {
        "excess_gt_0": bool(s3_rep_basket["excess_bps"] > 0),
        "net_gt_15": bool(s3_rep_basket["net_bps"] > 15.0),
        "assets_ge_5_of_8": bool(n_s3_pos >= 5),
        "t_ex_ge_165": bool(s3_rep_basket["t_excess"] >= 1.65),
    }
    s3_rep_basket["confirma_rep"] = bool(all(s3_rep_basket["criterios"].values()))
    print(f"  [REP S3 BASKET]: {s3_rep_basket}", flush=True)

    s1_rep_t, s1_rep_a = {}, {}
    for nm, vcol, vlab, cb in s1_specs:
        k = f"{nm}+{vlab}"
        r, tr = eval_s1(d1_map[nm], vdf[vcol], k, cb, "REP")
        s1_rep_a[k] = r
        s1_rep_t[k] = tr
        print(f"  [REP S1] {k:14s}: n={r['n']:2d} net={r.get('net_bps')} ctrl={r.get('ctrl_uncond_bps')} EX={r.get('excess_bps')} t_ex={r.get('t_excess')} PF={r.get('pf')} WR={r.get('wr')}", flush=True)
    s1_rep_basket = summarize_basket(s1_rep_t, s1_df_map, s1_cost_map, "REP")
    n_s1_pos = int(s1_rep_basket["n_assets_pos"].split("/")[0])
    s1_rep_basket["criterios"] = {
        "excess_gt_0": bool(s1_rep_basket["excess_bps"] > 0),
        "net_gt_25": bool(s1_rep_basket["net_bps"] > 25.0),
        "assets_ge_3_of_4": bool(n_s1_pos >= 3),
        "t_ex_ge_165": bool(s1_rep_basket["t_excess"] >= 1.65),
    }
    s1_rep_basket["confirma_rep"] = bool(all(s1_rep_basket["criterios"].values()))
    print(f"  [REP S1 BASKET]: {s1_rep_basket}", flush=True)

    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "particion": "PARIDAD DESC + LECTURA UNICA REP A5 (< 2026-09-30T22:00:00Z); CERO HOLDOUT / HOLDOUT_SELLADO",
        "elapsed_s": round(time.time() - t0, 1),
        "fuentes": {
            "vol": f"{VOL_SLUG}/{VOL_FILE}",
            "fut": FUT_SLUG,
            "m1": M1_SLUG,
        },
        "parity_gate": {
            "max_rel_err": round(max_rel_err, 4),
            "passed": True,
            "targets": parity_report,
        },
        "s3_global_eq": {
            "desc_assets": s3_desc_a,
            "desc_basket": s3_desc_basket,
            "rep_assets": s3_rep_a,
            "rep_basket": s3_rep_basket,
        },
        "s1_div_vol": {
            "desc_assets": s1_desc_a,
            "desc_basket": s1_desc_basket,
            "rep_assets": s1_rep_a,
            "rep_basket": s1_rep_basket,
        },
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nWROTE {OUT_JSON} ({OUT_JSON.stat().st_size:,} B) in {payload['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
