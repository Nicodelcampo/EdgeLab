#!/usr/bin/env python3
"""Colab CPU — Deep DESC A5 audit of our 2 live FX PISTA_VIVA leads:
  Bloque A: A1_DN_EURJPY_GBPJPY (K33 asymmetric swap + Wed triple swap, side/leg decomp,
            execution-hour sensitivity, parameter plateau, yen-cross generalization).
  Bloque B: WMR_1600UK EOM tick/s1 anatomy (15:30-16:45 UK minute curve, spread, T-1 EOM,
            entry-offset grid & GBPUSD+EURUSD family basket).

STRICTLY DESC A5 (< 2026-09-30T22:00:00Z). Zero REP, zero HOLDOUT.
"""
from __future__ import annotations

import gc
import hashlib
import json
import subprocess
import time
import zipfile
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

OUT_JSON = Path("/content/colab_fx_pistas_vivas_desc_20261231.json")
DATA_DIR = Path("/content/fx_pv_data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

HOLDOUT_UTC = pd.Timestamp("2026-09-30T22:00:00Z")
LDN_TZ = ZoneInfo("Europe/London")
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

M1_SLUG = "nicolasbuttaro/edgelab-dukascopy-m1-20261222"
M1_FILES = {
    "EURJPY": "EURJPY_m1_jforex.parquet",
    "GBPJPY": "GBPJPY_m1_jforex.parquet",
    "AUDJPY": "AUDJPY_m1_jforex.parquet",
    "USDJPY": "USDJPY_m1.parquet",
    "EURGBP": "EURGBP_m1_jforex.parquet",
    "EURUSD": "EURUSD_m1_jforex.parquet",
    "GBPUSD": "GBPUSD_m1_jforex.parquet",
}
S1_SLUG = "nicolasbuttaro/edgelab-forex-s1-20261230"
TICKS_2326 = {
    "EURUSD": ("nicolasbuttaro/edgelab-dukascopy-6e-eurusd", "EURUSD_ticks.parquet"),
    "GBPUSD": ("nicolasbuttaro/edgelab-dukascopy-6b-gbpusd", "GBPUSD_ticks.parquet"),
    "XAUUSD": ("nicolasbuttaro/edgelab-dukascopy-xauusd-ticks-m1", "XAUUSD_ticks.parquet"),
    "USDJPY": ("nicolasbuttaro/edgelab-dukascopy-6j-usdjpy", "USDJPY_ticks.parquet"),
}
USDJPY_1822_SLUG = "nicolasbuttaro/edgelab-dukascopy-usdjpy-2016-2022"
USDJPY_1822_FILES = [f"USDJPY_ticks_{y}.parquet" for y in range(2018, 2023)]

# K33 estimated RT bps & asymmetric daily swap (bps/day, negative=pay, positive=receive)
RT_BPS = {
    "EURJPY": 2.4, "GBPJPY": 2.4, "AUDJPY": 2.4,
    "USDJPY": 1.2, "EURGBP": 2.0, "EURUSD": 1.2, "GBPUSD": 1.6,
}
K33_SWAP = {
    "EURJPY": (0.25, -1.25),   # (long_bps_day, short_bps_day)
    "GBPJPY": (0.40, -1.45),
    "AUDJPY": (0.30, -1.20),
    "USDJPY": (0.45, -1.35),
    "EURGBP": (-0.70, -0.10),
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


def is_desc_dt(dt: pd.Timestamp) -> bool:
    if dt >= pd.Timestamp("2026-10-01") or dt < pd.Timestamp("2016-01-01"):
        return False
    return a5_meses(dt.year)[dt.month] == "DESC"


def is_desc_ymd(ymd: int) -> bool:
    y, m = ymd // 10000, (ymd // 100) % 100
    if ymd >= 20261001 or y < 2018:
        return False
    return a5_meses(y)[m] == "DESC"


def dl_file(slug: str, fname: str, out_dir: Path) -> Path:
    target = out_dir / fname
    if target.exists():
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
        matches = list(out_dir.rglob(fname))
        if matches:
            return matches[0]
        raise FileNotFoundError(f"Missing {target}")
    return target


def download_s1_once() -> Path:
    s1_root = DATA_DIR / "s1_all"
    if s1_root.exists() and any(s1_root.rglob("s1_*.parquet")):
        return s1_root
    s1_root.mkdir(parents=True, exist_ok=True)
    print(f"  DL {S1_SLUG} (zip)", flush=True)
    subprocess.run(
        ["kaggle", "datasets", "download", "-d", S1_SLUG, "-p", str(s1_root), "--unzip", "--force"],
        check=True,
    )
    return s1_root


def load_m1_snapshots(sym: str) -> dict[str, pd.DataFrame]:
    """Return daily OHLC snapshot series at 00:00 UTC, 08:00 UTC, 13:00 UTC, and 16:00 UK."""
    fp = dl_file(M1_SLUG, M1_FILES[sym], DATA_DIR)
    df = pd.read_parquet(fp)
    cols = {c.lower(): c for c in df.columns}
    tcol = next((cols[k] for k in ("time_utc_ns", "ts_utc_ns", "time_utc", "datetime", "timestamp", "time") if k in cols), None)
    idx = pd.DatetimeIndex(pd.to_datetime(df[tcol], unit="ns" if (tcol and "ns" in tcol) else None, utc=True)) if tcol else pd.DatetimeIndex(df.index)
    idx = idx.tz_localize("UTC") if idx.tz is None else idx.tz_convert("UTC")

    def _mid(b: str, a: str, fb: str) -> np.ndarray:
        if b in cols and a in cols:
            return 0.5 * (df[cols[b]].to_numpy(np.float64) + df[cols[a]].to_numpy(np.float64))
        return df[cols[fb]].to_numpy(np.float64)

    w = pd.DataFrame({"open": _mid("bid_open", "ask_open", "open"), "close": _mid("bid_close", "ask_close", "close")}, index=idx)
    del df
    w = w.loc[w.index < HOLDOUT_UTC]
    w = w[~w.index.duplicated(keep="last")].sort_index()
    w = w[(w["open"] > 0) & (w["close"] > 0) & np.isfinite(w["open"]) & np.isfinite(w["close"])]

    d_norm = w.index.normalize().tz_localize(None)
    daily = w.groupby(d_norm).agg(open=("open", "first"), close=("close", "last"), bars=("close", "count")).sort_index()
    daily = daily[(daily.index.dayofweek < 5) & (daily["bars"] >= 30) & (daily.index < pd.Timestamp("2026-10-01"))]

    snaps: dict[str, pd.DataFrame] = {"00UTC": daily[["open", "close"]].copy()}
    for tag, hr in (("08UTC", 8), ("13UTC", 13)):
        m = (w.index.dayofweek < 5) & (w.index.hour == hr) & (w.index.minute <= 5)
        if m.any():
            sub = w.loc[m].groupby(w.index[m].normalize().tz_localize(None))["open"].first().sort_index()
            snaps[tag] = pd.DataFrame({"open": sub, "close": sub}).reindex(daily.index).dropna()
    ldn = w.index.tz_convert(LDN_TZ)
    m_uk = (ldn.dayofweek < 5) & (((ldn.hour == 15) & (ldn.minute >= 55)) | ((ldn.hour == 16) & (ldn.minute == 0)))
    if m_uk.any():
        sub = w.loc[m_uk].groupby(ldn[m_uk].normalize().tz_localize(None))["close"].last().sort_index()
        snaps["16UK"] = pd.DataFrame({"open": sub, "close": sub}).reindex(daily.index).dropna()

    del w
    fp.unlink(missing_ok=True)
    gc.collect()
    return snaps


def rolling_ols_z(y: pd.Series, x: pd.Series, L: int) -> tuple[pd.Series, pd.Series]:
    df = pd.concat([y.rename("y"), x.rename("x")], axis=1).dropna()
    if len(df) < L + 20:
        empty = pd.Series(dtype=np.float64, index=y.index)
        return empty, empty
    yy = df["y"].to_numpy(np.float64)
    xx = df["x"].to_numpy(np.float64)
    n = len(df)
    z_out = np.full(n, np.nan, dtype=np.float64)
    b_out = np.full(n, np.nan, dtype=np.float64)
    for t in range(L - 1, n):
        ys = yy[t - L + 1:t + 1]
        xs = xx[t - L + 1:t + 1]
        vx = xs.var()
        if vx <= 1e-12:
            continue
        beta = float(np.cov(xs, ys, ddof=0)[0, 1] / vx)
        alpha = float(ys.mean() - beta * xs.mean())
        resid = ys - (alpha + beta * xs)
        sd = float(resid.std(ddof=1))
        if sd > 1e-12:
            z_out[t] = resid[-1] / sd
            b_out[t] = beta
    return pd.Series(z_out, index=df.index).reindex(y.index), pd.Series(b_out, index=df.index).reindex(y.index)


def swap_days_triple_wed(d_in: pd.Timestamp, d_out: pd.Timestamp) -> float:
    """Count FX rollover units between d_in and d_out (Wed->Thu counts as 3x for weekend carry)."""
    if d_out <= d_in:
        return 0.0
    cur = d_in
    units = 0.0
    while cur < d_out:
        dow = cur.dayofweek
        if dow == 2:      # Wednesday rollover = 3 days
            units += 3.0
        elif dow < 5:     # Mon/Tue/Thu/Fri = 1 day (Fri->Mon counted here or Wed already covered)
            units += 1.0
        cur += pd.Timedelta(days=1)
    # Normalize to exact calendar days when crossing full week? Actually Mon(1)+Tue(1)+Wed(3)+Thu(1)+Fri(1)=7!
    return units


def summarize_nb(rows: list[dict], meta: dict) -> dict | None:
    if len(rows) < 15:
        return None
    df = pd.DataFrame(rows)
    nb = df["net_bps"].to_numpy(np.float64)
    gb = df["gross_bps"].to_numpy(np.float64)
    sw = df["swap_cost_bps"].to_numpy(np.float64)
    n = len(nb)
    mu = float(nb.mean())
    sd = float(nb.std(ddof=1)) if n > 1 else 0.0
    t_net = mu / (sd / np.sqrt(n)) if sd > 0 else 0.0
    ex5 = float(np.sort(nb)[:-5].mean()) if n > 5 else mu
    wr = float((nb > 0).mean())
    ps = float(nb[nb > 0].sum())
    ns = float(-nb[nb < 0].sum())
    pf = (ps / ns) if ns > 0 else 99.0
    yrs = pd.to_datetime(df["entry_date"]).dt.year.to_numpy()
    m_ea = yrs <= 2021
    m_ev = (yrs % 2) == 0

    def sm(arr: np.ndarray, m: np.ndarray) -> float | None:
        return round(float(arr[m].mean()), 2) if m.any() else None

    return {
        **meta,
        "n": int(n),
        "wr_pct": round(wr * 100.0, 2),
        "pf": round(pf, 3),
        "gross_bps": round(float(gb.mean()), 2),
        "swap_cost_bps": round(float(sw.mean()), 2),
        "net_bps": round(mu, 2),
        "t_net": round(t_net, 3),
        "ex5_bps": round(ex5, 2),
        "ea_net": sm(nb, m_ea),
        "la_net": sm(nb, ~m_ea),
        "ev_net": sm(nb, m_ev),
        "od_net": sm(nb, ~m_ev),
        "avg_hold_b": round(float(df["hold_b"].mean()), 2),
        "avg_swap_units": round(float(df["swap_units"].mean()), 2),
    }


def eval_pair_trades(
    s1: str, s2: str,
    df_sig1: pd.DataFrame, df_sig2: pd.DataFrame,
    df_ex1: pd.DataFrame, df_ex2: pd.DataFrame,
    L: int, H: int, z_entry: float = 2.0, z_exit: float = 0.5,
    swap_mode: str = "FLAT_05",
) -> tuple[list[dict], dict]:
    idx = df_sig1.index.intersection(df_sig2.index).intersection(df_ex1.index).intersection(df_ex2.index)
    d1s, d2s = df_sig1.loc[idx], df_sig2.loc[idx]
    d1e, d2e = df_ex1.loc[idx], df_ex2.loc[idx]
    z, bt = rolling_ols_z(np.log(d1s["close"]), np.log(d2s["close"]), L)
    z_a = z.to_numpy(np.float64)
    b_a = bt.to_numpy(np.float64)
    op1 = d1e["open"].to_numpy(np.float64)
    op2 = d2e["open"].to_numpy(np.float64)
    c1_rt, c2_rt = RT_BPS[s1], RT_BPS[s2]
    sw1_l, sw1_s = K33_SWAP[s1]
    sw2_l, sw2_s = K33_SWAP[s2]

    rows = []
    i = 0
    n_tot = len(idx)
    while i < n_tot - 2:
        dt_in = idx[i + 1]
        if not np.isfinite(z_a[i]) or abs(z_a[i]) < z_entry or not is_desc_dt(dt_in):
            i += 1
            continue
        b_in = float(b_a[i])
        if not np.isfinite(b_in) or abs(b_in) > 3.0 or abs(b_in) < 0.1:
            i += 1
            continue
        side = -1 if z_a[i] > 0 else 1  # side on leg1; side2 = -side * sign(beta)
        j_end = min(i + H, n_tot - 2)
        j = i + 1
        while j < j_end:
            if np.isfinite(z_a[j]) and abs(z_a[j]) <= z_exit:
                break
            j += 1
        ex_idx = j + 1
        dt_out = idx[ex_idx]
        if not (np.isfinite(op1[i + 1]) and np.isfinite(op1[ex_idx]) and np.isfinite(op2[i + 1]) and np.isfinite(op2[ex_idx])):
            i = ex_idx
            continue
        b_hold = max(1, ex_idx - (i + 1))
        sw_units = swap_days_triple_wed(dt_in, dt_out)
        w_norm = 1.0 + abs(b_in)
        r1 = (op1[ex_idx] / op1[i + 1] - 1.0) * 1e4
        r2 = (op2[ex_idx] / op2[i + 1] - 1.0) * 1e4
        leg1_pnl = side * r1 / w_norm
        leg2_pnl = -side * b_in * r2 / w_norm
        gross = leg1_pnl + leg2_pnl
        rt_cost = (c1_rt + abs(b_in) * c2_rt) / w_norm

        if swap_mode == "SWAP_0":
            swap_cost = 0.0
        elif swap_mode == "FLAT_05":
            swap_cost = b_hold * 0.5
        elif swap_mode == "STRESS_FLAT_15":
            swap_cost = sw_units * 1.5
        else:
            mult = {"K33_1X": 1.0, "K33_15X": 1.5, "K33_2X": 2.0}[swap_mode]
            # Net swap received/day (positive=receive, negative=pay)
            s1_side = side
            s2_side = -side * (1 if b_in >= 0 else -1)
            rsw1 = sw1_l if s1_side > 0 else sw1_s
            rsw2 = sw2_l if s2_side > 0 else sw2_s
            net_swap_recv = ((rsw1 + abs(b_in) * rsw2) / w_norm) * sw_units * mult
            swap_cost = -net_swap_recv

        rows.append({
            "entry_date": dt_in.strftime("%Y-%m-%d"),
            "exit_date": dt_out.strftime("%Y-%m-%d"),
            "year": int(dt_in.year),
            "side": int(side),
            "beta": round(b_in, 4),
            "hold_b": int(b_hold),
            "swap_units": float(sw_units),
            "leg1_bps": round(leg1_pnl, 3),
            "leg2_bps": round(leg2_pnl, 3),
            "gross_bps": round(gross, 3),
            "rt_cost_bps": round(rt_cost, 3),
            "swap_cost_bps": round(swap_cost, 3),
            "net_bps": round(gross - rt_cost - swap_cost, 3),
        })
        i = ex_idx
    return rows, {"beta_mean": round(float(np.mean([r["beta"] for r in rows])), 3) if rows else None}


def run_bloque_a() -> dict:
    print("=== BLOQUE A: A1_DN_EURJPY_GBPJPY deep audit ===", flush=True)
    snaps: dict[str, dict[str, pd.DataFrame]] = {}
    for sym in M1_FILES:
        snaps[sym] = load_m1_snapshots(sym)
        print(f"  loaded {sym}: {len(snaps[sym]['00UTC'])} d | snaps={list(snaps[sym].keys())}", flush=True)

    res: dict = {"swap_sensitivity": [], "side_and_leg": {}, "exec_hours": [], "plateau": [], "yen_neighbors": [], "yearly": [], "corrs": {}}

    # 1) Swap sensitivity (base L=20, H=10, z=2.0, 00UTC)
    ej0, gj0 = snaps["EURJPY"]["00UTC"], snaps["GBPJPY"]["00UTC"]
    base_rows_k33 = []
    for smode in ("SWAP_0", "FLAT_05", "K33_1X", "K33_15X", "K33_2X", "STRESS_FLAT_15"):
        rows, info = eval_pair_trades("EURJPY", "GBPJPY", ej0, gj0, ej0, gj0, 20, 10, 2.0, 0.5, smode)
        s = summarize_nb(rows, {"swap_mode": smode, **info})
        if s:
            res["swap_sensitivity"].append(s)
        if smode == "K33_1X":
            base_rows_k33 = rows

    # 2) Side & leg decomposition + yearly breakdown (K33_1X)
    if base_rows_k33:
        df_b = pd.DataFrame(base_rows_k33)
        for sd_lbl, sd_val in (("LONG_EJ_SHORT_GJ", 1), ("SHORT_EJ_LONG_GJ", -1)):
            sub = [r for r in base_rows_k33 if r["side"] == sd_val]
            res["side_and_leg"][sd_lbl] = summarize_nb(sub, {"side": sd_lbl})
        res["side_and_leg"]["leg_contrib_bps"] = {
            "leg1_EURJPY_mean": round(float(df_b["leg1_bps"].mean()), 2),
            "leg2_GBPJPY_mean": round(float(df_b["leg2_bps"].mean()), 2),
            "rt_cost_mean": round(float(df_b["rt_cost_bps"].mean()), 2),
            "swap_cost_K33_mean": round(float(df_b["swap_cost_bps"].mean()), 2),
            "net_K33_mean": round(float(df_b["net_bps"].mean()), 2),
        }
        for yr, g in df_b.groupby("year"):
            res["yearly"].append({
                "year": int(yr), "n": int(len(g)),
                "wr_pct": round(float((g["net_bps"] > 0).mean() * 100.0), 1),
                "net_k33_bps": round(float(g["net_bps"].mean()), 2),
                "gross_bps": round(float(g["gross_bps"].mean()), 2),
                "swap_k33_bps": round(float(g["swap_cost_bps"].mean()), 2),
            })
        # Correlation of trade PnL vs underlying asset moves during hold window
        for mkt in ("EURGBP", "USDJPY", "EURUSD", "GBPUSD"):
            closes = snaps[mkt]["00UTC"]["close"]
            mk_rets, tr_rets = [], []
            for r in base_rows_k33:
                d_in, d_out = pd.Timestamp(r["entry_date"]), pd.Timestamp(r["exit_date"])
                if d_in in closes.index and d_out in closes.index:
                    mk_rets.append(float(closes.loc[d_out] / closes.loc[d_in] - 1.0) * 1e4)
                    tr_rets.append(float(r["side"] * r["gross_bps"]))  # raw un-signed? Also store signed
            if len(mk_rets) >= 20:
                # Corr with actual trade net PnL vs signed market return
                tr_net = [float(r["net_bps"]) for r in base_rows_k33 if pd.Timestamp(r["entry_date"]) in closes.index and pd.Timestamp(r["exit_date"]) in closes.index]
                res["corrs"][mkt] = {
                    "n": len(mk_rets),
                    "corr_pnl_vs_mkt": round(float(np.corrcoef(tr_net, mk_rets)[0, 1]), 3),
                }

    # 3) Execution hour sensitivity (signal at 00UTC close t, execute at next day snapshot)
    for tag in ("00UTC", "08UTC", "13UTC", "16UK"):
        if tag in snaps["EURJPY"] and tag in snaps["GBPJPY"]:
            rows, info = eval_pair_trades("EURJPY", "GBPJPY", ej0, gj0, snaps["EURJPY"][tag], snaps["GBPJPY"][tag], 20, 10, 2.0, 0.5, "K33_1X")
            s = summarize_nb(rows, {"exec_hora": tag, **info})
            if s:
                res["exec_hours"].append(s)

    # 4) Plateau grid (K33_1X)
    for L in (15, 20, 30, 40, 60):
        for H in (5, 10, 15):
            for ze in (1.75, 2.0, 2.25):
                rows, info = eval_pair_trades("EURJPY", "GBPJPY", ej0, gj0, ej0, gj0, L, H, ze, 0.5, "K33_1X")
                s = summarize_nb(rows, {"L": L, "H": H, "z_entry": ze, **info})
                if s:
                    res["plateau"].append(s)

    # 5) Cross-yen neighbors (control, K33_1X)
    for s1, s2 in (("EURJPY", "AUDJPY"), ("GBPJPY", "AUDJPY"), ("EURJPY", "USDJPY")):
        d1, d2 = snaps[s1]["00UTC"], snaps[s2]["00UTC"]
        for L, H in ((20, 5), (20, 10), (60, 10)):
            rows, info = eval_pair_trades(s1, s2, d1, d2, d1, d2, L, H, 2.0, 0.5, "K33_1X")
            s = summarize_nb(rows, {"pair": f"{s1}_{s2}", "L": L, "H": H, **info})
            if s:
                res["yen_neighbors"].append(s)

    del snaps
    gc.collect()
    return res


def ingest_df_utc(df: pd.DataFrame, day_map: dict[int, list]) -> None:
    cols = {c.lower(): c for c in df.columns}
    tcol = cols["time_utc_ns"]
    ts = df[tcol].to_numpy(np.int64)
    bid = df[cols["bid"]].to_numpy(np.float64)
    ask = df[cols["ask"]].to_numpy(np.float64)
    m = (ts < int(HOLDOUT_UTC.value)) & (bid > 0) & (ask >= bid) & np.isfinite(bid) & np.isfinite(ask)
    if not m.any():
        return
    ts, bid, ask = ts[m], bid[m], ask[m]
    sec_all = ts // 1_000_000_000
    day_idx = sec_all // 86400
    sod = (sec_all % 86400).astype(np.int32)
    u_days = np.unique(day_idx)
    for d_i in u_days:
        dt_d = pd.Timestamp(int(d_i) * 86400, unit="s", tz="UTC")
        if dt_d.dayofweek >= 5:
            continue
        ymd = int(dt_d.year * 10000 + dt_d.month * 100 + dt_d.day)
        if not is_desc_ymd(ymd):
            continue
        md = day_idx == d_i
        sd = sod[md]
        # Keep only 13:30..17:30 UTC (covers 15:30..16:45 London in BOTH winter GMT & summer BST)
        mw = (sd >= 13 * 3600 + 1800) & (sd <= 17 * 3600 + 1800)
        if not mw.any():
            continue
        sd_w, bd_w, ak_w = sd[mw], bid[md][mw], ask[md][mw]
        keep = np.r_[sd_w[:-1] != sd_w[1:], True]
        day_map.setdefault(ymd, []).append((sd_w[keep], bd_w[keep], ak_w[keep]))


def load_sym_wmr_days(sym: str, s1_root: Path) -> dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]]:
    day_map: dict[int, list] = {}
    if sym == "USDJPY":
        d_sub = DATA_DIR / "uj1822"
        d_sub.mkdir(parents=True, exist_ok=True)
        for fn in USDJPY_1822_FILES:
            p = dl_file(USDJPY_1822_SLUG, fn, d_sub)
            ingest_df_utc(pd.read_parquet(p, columns=["time_utc_ns", "bid", "ask"]), day_map)
            p.unlink(missing_ok=True)
            gc.collect()
    else:
        files = sorted(f for f in s1_root.rglob("s1_*.parquet") if sym in f.parent.name.upper())
        for p in files:
            ingest_df_utc(pd.read_parquet(p, columns=["time_utc_ns", "bid", "ask"]), day_map)
        gc.collect()

    slug, fn = TICKS_2326[sym]
    d_sub2 = DATA_DIR / f"t2326_{sym}"
    d_sub2.mkdir(parents=True, exist_ok=True)
    p2 = dl_file(slug, fn, d_sub2)
    import pyarrow.parquet as pq
    pf = pq.ParquetFile(p2)
    for rg in range(pf.num_row_groups):
        tb = pf.read_row_group(rg, columns=["time_utc_ns", "bid", "ask"])
        ingest_df_utc(tb.to_pandas(), day_map)
    del pf
    p2.unlink(missing_ok=True)
    gc.collect()

    out = {}
    for ymd, chunks in day_map.items():
        if len(chunks) == 1:
            s, b, a = chunks[0]
        else:
            s = np.concatenate([c[0] for c in chunks])
            b = np.concatenate([c[1] for c in chunks])
            a = np.concatenate([c[2] for c in chunks])
        order = np.argsort(s, kind="stable")
        s, b, a = s[order], b[order], a[order]
        keep = np.r_[s[:-1] != s[1:], True]
        out[ymd] = (s[keep], b[keep], a[keep])
    return out


def quote_at(d: tuple[np.ndarray, np.ndarray, np.ndarray], target_sec: int, max_stale: int = 120) -> tuple[float, float] | None:
    s, b, a = d
    idx = int(np.searchsorted(s, target_sec, side="right")) - 1
    if idx < 0 or target_sec - int(s[idx]) > max_stale:
        return None
    return float(b[idx]), float(a[idx])


def ldn_sec_to_utc_sod(ymd: int, hh: int, mm: int, ss: int = 0) -> int:
    y, m, d = ymd // 10000, (ymd // 100) % 100, ymd % 100
    t_ldn = pd.Timestamp(year=y, month=m, day=d, hour=hh, minute=mm, second=ss, tz=LDN_TZ)
    t_utc = t_ldn.tz_convert("UTC")
    return int(t_utc.hour * 3600 + t_utc.minute * 60 + t_utc.second)


def eom_rank_bday(ymd: int) -> int:
    """Return 0 for last business day of month (EOM), 1 for penultimate (T-1 EOM), >=2 otherwise."""
    y, m, d = ymd // 10000, (ymd // 100) % 100, ymd % 100
    dt_cur = pd.Timestamp(y, m, d)
    last_dom = dt_cur + pd.offsets.MonthEnd(0)
    bdays = pd.bdate_range(dt_cur.replace(day=1), last_dom)
    if dt_cur == bdays[-1]:
        return 0
    if len(bdays) >= 2 and dt_cur == bdays[-2]:
        return 1
    return 2


def ev_stats(wins: list[int], lin_bps: list[float], spr_in: list[float], spr_out: list[float], ymds: list[int], meta: dict) -> dict | None:
    n = len(wins)
    if n < 20:
        return None
    w = np.array(wins, dtype=np.float64)
    ev80 = np.where(w == 1, 0.80, np.where(w == -1, -1.0, 0.0)) * 100.0
    ev90 = np.where(w == 1, 0.90, np.where(w == -1, -1.0, 0.0)) * 100.0
    mu80 = float(ev80.mean())
    sd80 = float(ev80.std(ddof=1)) if n > 1 else 0.0
    t80 = mu80 / (sd80 / np.sqrt(n)) if sd80 > 0 else 0.0
    wr = float((w == 1).mean())
    yrs = np.array([y // 10000 for y in ymds])
    m_ea = yrs <= 2022
    m_ev = (yrs % 2) == 0

    def sm(arr: np.ndarray, m: np.ndarray) -> float | None:
        return round(float(arr[m].mean()), 2) if m.any() else None

    return {
        **meta,
        "n": int(n),
        "wr_pct": round(wr * 100.0, 2),
        "ev80_pct": round(mu80, 2),
        "t_ev80": round(t80, 3),
        "ev90_pct": round(float(ev90.mean()), 2),
        "lin_net_bps": round(float(np.mean(lin_bps)), 2),
        "spr_in_bps": round(float(np.mean(spr_in)), 2),
        "spr_out_bps": round(float(np.mean(spr_out)), 2),
        "ea_ev80": sm(ev80, m_ea),
        "la_ev80": sm(ev80, ~m_ea),
        "ev_ev80": sm(ev80, m_ev),
        "od_ev80": sm(ev80, ~m_ev),
    }


def run_bloque_b() -> dict:
    print("=== BLOQUE B: WMR_1600UK EOM tick anatomy ===", flush=True)
    s1_root = download_s1_once()
    out: dict = {"minute_curves": {}, "offset_grid": [], "family_gbp_eur": []}
    eom_trades_by_sym: dict[str, dict[int, tuple[int, float]]] = {}

    for sym in ("GBPUSD", "EURUSD", "USDJPY", "XAUUSD"):
        days = load_sym_wmr_days(sym, s1_root)
        print(f"  [{sym}] loaded {len(days)} DESC days ({min(days)}..{max(days)})", flush=True)

        # 1) Minute curve 15:30..16:45 UK relative to 16:00 UK mid
        grp_ret: dict[str, list[np.ndarray]] = {"EOM": [], "T1_EOM": [], "NON_EOM": []}
        grp_spr: dict[str, list[np.ndarray]] = {"EOM": [], "T1_EOM": [], "NON_EOM": []}
        mins = list(range(-30, 46))  # relative to 16:00 UK
        for ymd, d in days.items():
            rk = eom_rank_bday(ymd)
            grp = "EOM" if rk == 0 else ("T1_EOM" if rk == 1 else "NON_EOM")
            t0 = ldn_sec_to_utc_sod(ymd, 16, 0, 0)
            q0 = quote_at(d, t0)
            if not q0:
                continue
            m0 = 0.5 * (q0[0] + q0[1])
            rv, sv = [], []
            ok = True
            for dm in mins:
                q = quote_at(d, t0 + dm * 60)
                if not q:
                    ok = False
                    break
                mid = 0.5 * (q[0] + q[1])
                rv.append((mid / m0 - 1.0) * 1e4)
                sv.append((q[1] - q[0]) / mid * 1e4)
            if ok:
                grp_ret[grp].append(np.array(rv))
                grp_spr[grp].append(np.array(sv))
        out["minute_curves"][sym] = {}
        for grp in ("EOM", "T1_EOM", "NON_EOM"):
            if grp_ret[grp]:
                out["minute_curves"][sym][grp] = {
                    "n": len(grp_ret[grp]),
                    "rel_min": mins,
                    "mean_cum_bps": [round(float(x), 3) for x in np.mean(grp_ret[grp], axis=0)],
                    "mean_spr_bps": [round(float(x), 3) for x in np.mean(grp_spr[grp], axis=0)],
                }

        # 2) Entry offset grid: SHORT_FIX and FADE_PREFIX_15M
        for grp_lbl, target_rks in (("EOM", {0}), ("T1_EOM", {1}), ("NON_EOM", {2})):
            for hh_mm in ((15, 55), (15, 58), (15, 59), (16, 0), (16, 1), (16, 2)):
                for h_s in (300, 600, 900, 1800, 2700):
                    if grp_lbl == "T1_EOM" and h_s not in (900, 1800):
                        continue
                    for rule in ("SHORT_FIX", "FADE_PREFIX_15M"):
                        wins, lins, s_in, s_out, ylist = [], [], [], [], []
                        for ymd, d in days.items():
                            if eom_rank_bday(ymd) not in target_rks:
                                continue
                            t_in = ldn_sec_to_utc_sod(ymd, hh_mm[0], hh_mm[1], 0)
                            q_in = quote_at(d, t_in)
                            q_out = quote_at(d, t_in + h_s)
                            if not q_in or not q_out:
                                continue
                            side = -1
                            if rule == "FADE_PREFIX_15M":
                                q_pre = quote_at(d, t_in - 900)
                                if not q_pre:
                                    continue
                                m_pre = 0.5 * (q_pre[0] + q_pre[1])
                                m_in = 0.5 * (q_in[0] + q_in[1])
                                if m_in == m_pre:
                                    continue
                                side = -1 if m_in > m_pre else 1
                            m_in = 0.5 * (q_in[0] + q_in[1])
                            m_out = 0.5 * (q_out[0] + q_out[1])
                            # Binary uses mid change
                            diff = side * (m_out - m_in)
                            wins.append(1 if diff > 0 else (-1 if diff < 0 else 0))
                            # Spot net of real bid/ask
                            if side == 1:
                                lins.append((q_out[0] / q_in[1] - 1.0) * 1e4)
                            else:
                                lins.append((1.0 - q_out[1] / q_in[0]) * 1e4)
                            s_in.append((q_in[1] - q_in[0]) / m_in * 1e4)
                            s_out.append((q_out[1] - q_out[0]) / m_out * 1e4)
                            ylist.append(ymd)
                        st = ev_stats(
                            wins, lins, s_in, s_out, ylist,
                            {"sym": sym, "grp": grp_lbl, "rule": rule, "entry_uk": f"{hh_mm[0]:02d}:{hh_mm[1]:02d}", "h_s": h_s},
                        )
                        if st:
                            out["offset_grid"].append(st)
                            if sym in ("GBPUSD", "EURUSD") and rule == "SHORT_FIX" and hh_mm == (16, 1) and h_s == 1800 and grp_lbl == "EOM":
                                eom_trades_by_sym[sym] = {ylist[k]: (wins[k], lins[k]) for k in range(len(ylist))}
        del days
        gc.collect()

    # Family basket GBPUSD + EURUSD EOM (16:01 UK, h=1800s)
    if "GBPUSD" in eom_trades_by_sym and "EURUSD" in eom_trades_by_sym:
        common = sorted(set(eom_trades_by_sym["GBPUSD"]) & set(eom_trades_by_sym["EURUSD"]))
        w_pool, l_pool, y_pool = [], [], []
        for ymd in common:
            for sym in ("GBPUSD", "EURUSD"):
                w, l = eom_trades_by_sym[sym][ymd]
                w_pool.append(w)
                l_pool.append(l)
                y_pool.append(ymd)
        st = ev_stats(w_pool, l_pool, [0.0]*len(w_pool), [0.0]*len(w_pool), y_pool, {"basket": "GBPUSD+EURUSD_EOM_SHORT_1601_1800s"})
        if st:
            out["family_gbp_eur"].append(st)
    return out


def main() -> None:
    t0 = time.time()
    ba = run_bloque_a()
    bb = run_bloque_b()
    payload = {
        "generado_utc": pd.Timestamp.utcnow().isoformat(),
        "corte_estricto": "SOLO DESC A5 (< 2026-09-30T22:00:00Z); cero REP y cero HOLDOUT",
        "elapsed_s": round(time.time() - t0, 1),
        "bloque_a": ba,
        "bloque_b": bb,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\n[SAVED] {OUT_JSON} ({OUT_JSON.stat().st_size} B) in {payload['elapsed_s']}s", flush=True)
    print("\n=== BLOQUE A: SWAP SENSITIVITY (L20 H10 00UTC) ===")
    for r in ba["swap_sensitivity"]:
        print(f"  {r['swap_mode']:15s} n={r['n']} WR={r['wr_pct']}% gross={r['gross_bps']:+.2f} swap={r['swap_cost_bps']:+.2f} net={r['net_bps']:+.2f} t={r['t_net']:+.2f} ex5={r['ex5_bps']:+.2f} ea/la={r['ea_net']}/{r['la_net']}")
    print("\n=== BLOQUE A: EXEC HOURS (K33_1X) ===")
    for r in ba["exec_hours"]:
        print(f"  {r['exec_hora']:6s} n={r['n']} WR={r['wr_pct']}% net={r['net_bps']:+.2f} t={r['t_net']:+.2f} ex5={r['ex5_bps']:+.2f} ea/la={r['ea_net']}/{r['la_net']}")
    print("\n=== BLOQUE A: SIDE DECOMP (K33_1X) ===")
    for k, v in ba["side_and_leg"].items():
        print(" ", k, v)
    print("\n=== BLOQUE B: TOP EOM OFFSETS (GBPUSD / EURUSD) ===")
    eom_top = sorted([r for r in bb["offset_grid"] if r["grp"] == "EOM" and r["sym"] in ("GBPUSD", "EURUSD")], key=lambda x: -x["t_ev80"])[:10]
    for r in eom_top:
        print(f"  {r['sym']} {r['rule']:15s} {r['entry_uk']} h={r['h_s']:4d} | n={r['n']} WR={r['wr_pct']}% EV80={r['ev80_pct']:+.1f}% (t={r['t_ev80']:+.2f}) EV90={r['ev90_pct']:+.1f}% lin={r['lin_net_bps']:+.2f}bp spr={r['spr_in_bps']:.2f}/{r['spr_out_bps']:.2f} ea/la={r['ea_ev80']}/{r['la_ev80']}")


if __name__ == "__main__":
    main()
