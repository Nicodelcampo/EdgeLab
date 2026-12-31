#!/usr/bin/env python3
"""Colab CPU — DESC A5 exploration of Softs & Commodities (M1 Dukascopy real bid/ask).

Strictly implements docs/research/materias_primas_softs_roll_y_apertura_20261231/IDEAS.md:
  - ONLY A5 DESC entries (2016-01-01 .. 2026-09-30, time_utc_ns < 2026-09-30T22:00:00Z).
  - Exits strictly < 2026-10-01 and NOT in HOLDOUT.
  - ZERO REP entries, ZERO HOLDOUT reads or metrics.
"""
from __future__ import annotations

import gc
import hashlib
import json
import math
import subprocess
import time
import zipfile
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

OUT_JSON = Path("/content/colab_softs_commodities_desc_20261231.json")
DATA_DIR = Path("/content/softs_desc_data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

HOLDOUT_UTC = pd.Timestamp("2026-09-30T22:00:00Z")
NY_TZ = ZoneInfo("America/New_York")
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

M1_SLUG = "nicolasbuttaro/edgelab-dukascopy-m1-20261222"
SYMBOLS: dict[str, tuple[str, str]] = {
    "COCOA": ("COCOACMDUSD_m1_jforex.parquet", "SOFTS_4"),
    "COFFEE": ("COFFEECMDUSX_m1_jforex.parquet", "SOFTS_4"),
    "COTTON": ("COTTONCMDUSX_m1_jforex.parquet", "SOFTS_4"),
    "SUGAR": ("SUGARCMDUSD_m1_jforex.parquet", "SOFTS_4"),
    "XPT": ("XPTCMDUSD_m1_jforex.parquet", "METALES_3"),
    "XPD": ("XPDCMDUSD_m1_jforex.parquet", "METALES_3"),
    "COPPER": ("COPPERCMDUSD_m1_jforex.parquet", "METALES_3"),
    "BRENT": ("BRENTCMDUSD_m1_jforex.parquet", "ENERGIA_1"),
}
GROUPS: dict[str, list[str]] = {
    "SOFTS_4": ["COCOA", "COFFEE", "COTTON", "SUGAR"],
    "METALES_3": ["XPT", "XPD", "COPPER"],
    "BRENT": ["BRENT"],
    "ALL_8": ["COCOA", "COFFEE", "COTTON", "SUGAR", "XPT", "XPD", "COPPER", "BRENT"],
}
SWAP_BPS_PER_CAL_DAY = 1.5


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


def a5_bucket(dt: pd.Timestamp) -> str:
    if dt >= pd.Timestamp("2026-10-01") or dt < pd.Timestamp("2016-01-01"):
        return "HOLDOUT"
    return a5_meses(int(dt.year))[int(dt.month)]


def is_valid_desc_trade(dt_in: pd.Timestamp, dt_out: pd.Timestamp) -> bool:
    if dt_in >= pd.Timestamp("2026-10-01") or dt_out >= pd.Timestamp("2026-10-01"):
        return False
    return a5_bucket(dt_in) == "DESC" and a5_bucket(dt_out) != "HOLDOUT"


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


def build_daily_ny(sym: str, fname: str) -> tuple[pd.DataFrame, dict]:
    fp = dl_file(M1_SLUG, fname, DATA_DIR)
    df = pd.read_parquet(fp)
    cols = {c.lower(): c for c in df.columns}
    tcol = next(
        (cols[k] for k in ("time_utc_ns", "ts_utc_ns", "time_utc", "datetime", "timestamp", "time") if k in cols),
        None,
    )
    if tcol is not None:
        raw_t = df[tcol]
        if pd.api.types.is_numeric_dtype(raw_t):
            idx = pd.DatetimeIndex(pd.to_datetime(raw_t, unit="ns", utc=True))
        else:
            idx = pd.DatetimeIndex(pd.to_datetime(raw_t, utc=True))
    else:
        idx = pd.DatetimeIndex(df.index)
        idx = idx.tz_localize("UTC") if idx.tz is None else idx.tz_convert("UTC")

    has_ba = all(k in cols for k in ("bid_open", "ask_open", "bid_high", "ask_high", "bid_low", "ask_low", "bid_close", "ask_close"))
    if has_ba:
        bo = df[cols["bid_open"]].to_numpy(np.float64)
        ao = df[cols["ask_open"]].to_numpy(np.float64)
        bh = df[cols["bid_high"]].to_numpy(np.float64)
        ah = df[cols["ask_high"]].to_numpy(np.float64)
        bl = df[cols["bid_low"]].to_numpy(np.float64)
        al = df[cols["ask_low"]].to_numpy(np.float64)
        bc = df[cols["bid_close"]].to_numpy(np.float64)
        ac = df[cols["ask_close"]].to_numpy(np.float64)
    else:
        bo = ao = df[cols["open"]].to_numpy(np.float64)
        bh = ah = df[cols["high"]].to_numpy(np.float64)
        bl = al = df[cols["low"]].to_numpy(np.float64)
        bc = ac = df[cols["close"]].to_numpy(np.float64)
    del df

    m_ok = (
        (idx < HOLDOUT_UTC)
        & np.isfinite(bo) & np.isfinite(ao) & np.isfinite(bc) & np.isfinite(ac)
        & np.isfinite(bh) & np.isfinite(ah) & np.isfinite(bl) & np.isfinite(al)
        & (bo > 0) & (bc > 0) & (bl > 0) & (bh > 0)
        & (ao >= bo) & (ac >= bc) & (ah >= bh) & (al >= bl)
    )
    idx = idx[m_ok]
    w = pd.DataFrame({
        "open_bid": bo[m_ok],
        "open_ask": ao[m_ok],
        "close_bid": bc[m_ok],
        "close_ask": ac[m_ok],
        "open_mid": 0.5 * (bo[m_ok] + ao[m_ok]),
        "high_mid": 0.5 * (bh[m_ok] + ah[m_ok]),
        "low_mid": 0.5 * (bl[m_ok] + al[m_ok]),
        "close_mid": 0.5 * (bc[m_ok] + ac[m_ok]),
    }, index=idx)
    w = w[~w.index.duplicated(keep="last")].sort_index()

    # Rollover at 17:00 America/New_York: shift +7h so 17:00 NY -> next trading day date
    ny_shifted = w.index.tz_convert(NY_TZ) + pd.Timedelta(hours=7)
    tday = ny_shifted.normalize().tz_localize(None)
    w["tday"] = tday
    w = w[w["tday"].dt.dayofweek < 5]

    daily = w.groupby("tday", sort=True).agg(
        open_bid=("open_bid", "first"),
        open_ask=("open_ask", "first"),
        close_bid=("close_bid", "last"),
        close_ask=("close_ask", "last"),
        open_mid=("open_mid", "first"),
        high_mid=("high_mid", "max"),
        low_mid=("low_mid", "min"),
        close_mid=("close_mid", "last"),
        bars=("close_mid", "count"),
    )
    daily = daily[(daily.index.dayofweek < 5) & (daily["bars"] >= 15) & (daily.index < pd.Timestamp("2026-10-01"))]
    daily["spread_open_bps"] = ((daily["open_ask"] - daily["open_bid"]) / daily["open_mid"]) * 1e4
    daily["spread_close_bps"] = ((daily["close_ask"] - daily["close_bid"]) / daily["close_mid"]) * 1e4

    # Real DESC-only spread diagnostics
    desc_mask = np.array([a5_bucket(d) == "DESC" for d in daily.index])
    sc_desc = daily.loc[desc_mask, "spread_close_bps"].to_numpy(np.float64)
    so_desc = daily.loc[desc_mask, "spread_open_bps"].to_numpy(np.float64)
    info = {
        "sym": sym,
        "group": SYMBOLS[sym][1],
        "has_real_bid_ask": bool(has_ba),
        "n_days_total": int(len(daily)),
        "n_days_desc": int(desc_mask.sum()),
        "date_min": daily.index.min().strftime("%Y-%m-%d") if len(daily) else None,
        "date_max_desc": daily.loc[desc_mask].index.max().strftime("%Y-%m-%d") if desc_mask.any() else None,
        "med_bars_day": int(daily.loc[desc_mask, "bars"].median()) if desc_mask.any() else 0,
        "spread_close_med_bps": round(float(np.median(sc_desc)), 2) if len(sc_desc) else None,
        "spread_close_p90_bps": round(float(np.percentile(sc_desc, 90)), 2) if len(sc_desc) else None,
        "spread_open_med_bps": round(float(np.median(so_desc)), 2) if len(so_desc) else None,
        "spread_open_p90_bps": round(float(np.percentile(so_desc, 90)), 2) if len(so_desc) else None,
    }

    del w
    fp.unlink(missing_ok=True)
    gc.collect()
    return daily, info


def build_bdom_map(dates: pd.DatetimeIndex) -> np.ndarray:
    """Map each timestamp to 1-indexed calendar business day of month."""
    cache: dict[tuple[int, int], dict[int, int]] = {}
    out = np.zeros(len(dates), dtype=np.int32)
    for k, dt in enumerate(dates):
        ym = (int(dt.year), int(dt.month))
        if ym not in cache:
            start = pd.Timestamp(ym[0], ym[1], 1)
            end = start + pd.offsets.MonthEnd(0)
            bd = pd.bdate_range(start, end)
            cache[ym] = {int(b.day): i + 1 for i, b in enumerate(bd)}
        out[k] = cache[ym].get(int(dt.day), 0)
    return out


def make_trade(
    sym: str, dt_in: pd.Timestamp, dt_out: pd.Timestamp, side: int,
    e_mid: float, e_spr: float, x_mid: float, x_spr: float,
) -> dict:
    hold_cal = max(0, int((dt_out - dt_in).days))
    gross = side * (x_mid / e_mid - 1.0) * 1e4
    spr_rt = 0.5 * e_spr + 0.5 * x_spr
    swap = SWAP_BPS_PER_CAL_DAY * hold_cal
    return {
        "sym": sym,
        "entry_date": dt_in.strftime("%Y-%m-%d"),
        "exit_date": dt_out.strftime("%Y-%m-%d"),
        "year": int(dt_in.year),
        "side": int(side),
        "hold_cal": hold_cal,
        "gross_bps": float(gross),
        "spr_rt_bps": float(spr_rt),
        "swap_bps": float(swap),
        "net_1x_noswap_bps": float(gross - spr_rt),
        "net_1x_bps": float(gross - spr_rt - swap),
        "net_2x_bps": float(gross - 2.0 * spr_rt - swap),
    }


def eval_m1_ibs(sym: str, daily: pd.DataFrame) -> dict[str, list[dict]]:
    res: dict[str, list[dict]] = {
        "IBS_EXTREME_BOTH_C2C_1D": [],
        "IBS_EXTREME_BOTH_C2C_2D": [],
        "IBS_EXTREME_LONG_C2C_1D": [],
        "IBS_EXTREME_SHORT_C2C_1D": [],
        "IBS_EXTREME_BOTH_O2C_1D": [],
        "IBS_MID_CTRL_1D": [],
    }
    idx = daily.index
    n = len(daily)
    om = daily["open_mid"].to_numpy(np.float64)
    hm = daily["high_mid"].to_numpy(np.float64)
    lm = daily["low_mid"].to_numpy(np.float64)
    cm = daily["close_mid"].to_numpy(np.float64)
    so = daily["spread_open_bps"].to_numpy(np.float64)
    sc = daily["spread_close_bps"].to_numpy(np.float64)

    rng = hm - lm
    prev_c = np.r_[np.nan, cm[:-1]]
    rng_pct = np.where((prev_c > 0) & (rng > 0), rng / prev_c, np.nan)
    atr20_prev = pd.Series(rng_pct).rolling(20, min_periods=15).mean().shift(1).to_numpy(np.float64)
    ibs = np.where(rng > 0, (cm - lm) / rng, np.nan)

    for t in range(n - 1):
        if not (np.isfinite(ibs[t]) and np.isfinite(rng_pct[t]) and np.isfinite(atr20_prev[t]) and atr20_prev[t] > 0):
            continue
        dt_t = idx[t]
        dt_1 = idx[t + 1]
        is_ext = rng_pct[t] >= 1.0 * atr20_prev[t]
        if is_ext and (ibs[t] <= 0.15 or ibs[t] >= 0.85):
            side = 1 if ibs[t] <= 0.15 else -1
            if is_valid_desc_trade(dt_t, dt_1):
                tr = make_trade(sym, dt_t, dt_1, side, cm[t], sc[t], cm[t + 1], sc[t + 1])
                res["IBS_EXTREME_BOTH_C2C_1D"].append(tr)
                if side == 1:
                    res["IBS_EXTREME_LONG_C2C_1D"].append(tr)
                else:
                    res["IBS_EXTREME_SHORT_C2C_1D"].append(tr)
            if is_valid_desc_trade(dt_1, dt_1):
                res["IBS_EXTREME_BOTH_O2C_1D"].append(
                    make_trade(sym, dt_1, dt_1, side, om[t + 1], so[t + 1], cm[t + 1], sc[t + 1])
                )
            if t + 2 < n:
                dt_2 = idx[t + 2]
                if is_valid_desc_trade(dt_t, dt_2):
                    res["IBS_EXTREME_BOTH_C2C_2D"].append(
                        make_trade(sym, dt_t, dt_2, side, cm[t], sc[t], cm[t + 2], sc[t + 2])
                    )
        elif 0.30 <= ibs[t] <= 0.70:
            # Neutral mean-reversion benchmark control (same directional logic around 0.5)
            if ibs[t] != 0.5 and is_valid_desc_trade(dt_t, dt_1):
                side_c = 1 if ibs[t] < 0.5 else -1
                res["IBS_MID_CTRL_1D"].append(
                    make_trade(sym, dt_t, dt_1, side_c, cm[t], sc[t], cm[t + 1], sc[t + 1])
                )
    return res


def eval_m2_roll(sym: str, daily: pd.DataFrame) -> dict[str, list[dict]]:
    res: dict[str, list[dict]] = {
        "ROLL_5D_HOLD_LONG": [],
        "PLACEBO_5D_HOLD_LONG": [],
        "ROLL_DAILY_LONG": [],
        "PLACEBO_DAILY_LONG": [],
        "ROLL_FADE_PREVDAY": [],
        "PLACEBO_FADE_PREVDAY": [],
    }
    idx = daily.index
    n = len(daily)
    cm = daily["close_mid"].to_numpy(np.float64)
    sc = daily["spread_close_bps"].to_numpy(np.float64)
    bdom = build_bdom_map(idx)

    # 1) Daily rules (ROLL: bdom 5..9, PLACEBO: bdom 15..19)
    for t in range(1, n):
        dt_prev, dt_cur = idx[t - 1], idx[t]
        b = int(bdom[t])
        if 5 <= b <= 9 and is_valid_desc_trade(dt_prev, dt_cur):
            res["ROLL_DAILY_LONG"].append(make_trade(sym, dt_prev, dt_cur, 1, cm[t - 1], sc[t - 1], cm[t], sc[t]))
        elif 15 <= b <= 19 and is_valid_desc_trade(dt_prev, dt_cur):
            res["PLACEBO_DAILY_LONG"].append(make_trade(sym, dt_prev, dt_cur, 1, cm[t - 1], sc[t - 1], cm[t], sc[t]))

        if t + 1 < n and cm[t - 1] > 0:
            r_prev = cm[t] / cm[t - 1] - 1.0
            if r_prev != 0.0:
                side_fade = -1 if r_prev > 0 else 1
                dt_next = idx[t + 1]
                if 5 <= b <= 9 and is_valid_desc_trade(dt_cur, dt_next):
                    res["ROLL_FADE_PREVDAY"].append(make_trade(sym, dt_cur, dt_next, side_fade, cm[t], sc[t], cm[t + 1], sc[t + 1]))
                elif 15 <= b <= 19 and is_valid_desc_trade(dt_cur, dt_next):
                    res["PLACEBO_FADE_PREVDAY"].append(make_trade(sym, dt_cur, dt_next, side_fade, cm[t], sc[t], cm[t + 1], sc[t + 1]))

    # 2) Monthly 5-day hold (pre-bdom5 -> bdom9, and placebo pre-bdom15 -> bdom19)
    ym_series = pd.Series(idx.year * 100 + idx.month, index=range(n))
    for _, pos in ym_series.groupby(ym_series).groups.items():
        idxs = list(pos)
        b_vals = bdom[idxs]
        for label, lo_b, hi_b in (("ROLL_5D_HOLD_LONG", 5, 9), ("PLACEBO_5D_HOLD_LONG", 15, 19)):
            before = [p for p, b in zip(idxs, b_vals) if 0 < b < lo_b]
            inside = [p for p, b in zip(idxs, b_vals) if lo_b <= b <= hi_b]
            if not before or not inside:
                continue
            i_in = before[-1]
            i_out = inside[-1]
            if i_out <= i_in:
                continue
            dt_in, dt_out = idx[i_in], idx[i_out]
            if is_valid_desc_trade(dt_in, dt_out):
                res[label].append(make_trade(sym, dt_in, dt_out, 1, cm[i_in], sc[i_in], cm[i_out], sc[i_out]))
    return res


def summarize_trades(trades: list[dict], meta: dict, group_syms: list[str], apply_gate: bool = True) -> dict | None:
    n = len(trades)
    if n == 0:
        return None
    gross = np.array([t["gross_bps"] for t in trades], dtype=np.float64)
    spr = np.array([t["spr_rt_bps"] for t in trades], dtype=np.float64)
    swap = np.array([t["swap_bps"] for t in trades], dtype=np.float64)
    n1_ns = np.array([t["net_1x_noswap_bps"] for t in trades], dtype=np.float64)
    n1 = np.array([t["net_1x_bps"] for t in trades], dtype=np.float64)
    n2 = np.array([t["net_2x_bps"] for t in trades], dtype=np.float64)
    yrs = np.array([t["year"] for t in trades], dtype=np.int32)

    mu1 = float(n1.mean())
    sd1 = float(n1.std(ddof=1)) if n > 1 else 0.0
    t1 = mu1 / (sd1 / math.sqrt(n)) if sd1 > 0 else 0.0

    mu2 = float(n2.mean())
    sd2 = float(n2.std(ddof=1)) if n > 1 else 0.0
    t2 = mu2 / (sd2 / math.sqrt(n)) if sd2 > 0 else 0.0

    wr = float((n1 > 0).mean() * 100.0)
    m_ea = yrs <= 2021
    m_ev = (yrs % 2) == 0

    def sm(arr: np.ndarray, m: np.ndarray) -> float | None:
        return round(float(arr[m].mean()), 2) if m.any() else None

    ea1 = sm(n1, m_ea)
    la1 = sm(n1, ~m_ea)
    ev1 = sm(n1, m_ev)
    od1 = sm(n1, ~m_ev)
    ex5 = float(np.sort(n1)[:-5].mean()) if n > 5 else mu1

    pos_syms = 0
    per_sym_mu: dict[str, float] = {}
    present_syms = 0
    for s in group_syms:
        vals = [t["net_1x_bps"] for t in trades if t["sym"] == s]
        if vals:
            present_syms += 1
            ms = float(np.mean(vals))
            per_sym_mu[s] = round(ms, 2)
            if ms > 0:
                pos_syms += 1
    sym_pos_frac = (pos_syms / present_syms) if present_syms > 0 else 0.0

    passes = bool(
        apply_gate
        and n >= 120
        and mu1 > 0.0
        and mu2 > 0.0
        and t1 >= 2.5
        and (ea1 is not None and ea1 > 0.0)
        and (la1 is not None and la1 > 0.0)
        and (ev1 is not None and ev1 > 0.0)
        and (od1 is not None and od1 > 0.0)
        and ex5 > 0.0
        and sym_pos_frac >= 0.60
    )

    return {
        **meta,
        "n": int(n),
        "wr_pct": round(wr, 2),
        "gross_bps": round(float(gross.mean()), 2),
        "spr_rt_bps": round(float(spr.mean()), 2),
        "swap_bps": round(float(swap.mean()), 2),
        "net_1x_noswap_bps": round(float(n1_ns.mean()), 2),
        "net_1x_bps": round(mu1, 2),
        "net_2x_bps": round(mu2, 2),
        "t_net": round(t1, 3),
        "t_net_2x": round(t2, 3),
        "ea_1x": ea1,
        "la_1x": la1,
        "ev_1x": ev1,
        "od_1x": od1,
        "ex5_1x": round(ex5, 2),
        "sym_pos_frac": round(sym_pos_frac, 3),
        "per_sym_net_1x": per_sym_mu,
        "passes_gate": passes,
    }


def main() -> None:
    t0 = time.time()
    print("=== DESC A5: SOFTS & COMMODITIES (REAL DUKASCOPY BID/ASK, ZERO REP/HOLDOUT) ===", flush=True)
    symbol_info: list[dict] = []
    m1_all: dict[str, dict[str, list[dict]]] = {}
    m2_all: dict[str, dict[str, list[dict]]] = {}

    for sym, (fname, grp) in SYMBOLS.items():
        daily, info = build_daily_ny(sym, fname)
        symbol_info.append(info)
        print(
            f"  [{sym:6s} | {grp:9s}] days={info['n_days_total']} desc={info['n_days_desc']} "
            f"ba={info['has_real_bid_ask']} spr_c={info['spread_close_med_bps']}bp (p90={info['spread_close_p90_bps']}bp) "
            f"med_bars={info['med_bars_day']}",
            flush=True,
        )
        m1_all[sym] = eval_m1_ibs(sym, daily)
        m2_all[sym] = eval_m2_roll(sym, daily)
        del daily
        gc.collect()

    m1_pooled: list[dict] = []
    m1_strategies = list(next(iter(m1_all.values())).keys())
    for st in m1_strategies:
        for gname in ("SOFTS_4", "METALES_3", "ALL_8"):
            gsyms = GROUPS[gname]
            tr = [t for s in gsyms for t in m1_all[s][st]]
            sm = summarize_trades(tr, {"mech": "M1_IBS", "strategy": st, "group": gname}, gsyms, apply_gate=(st != "IBS_MID_CTRL_1D"))
            if sm:
                m1_pooled.append(sm)

    m2_pooled: list[dict] = []
    m2_strategies = list(next(iter(m2_all.values())).keys())
    for st in m2_strategies:
        for gname in ("ALL_8", "SOFTS_4", "METALES_3", "BRENT"):
            gsyms = GROUPS[gname]
            tr = [t for s in gsyms for t in m2_all[s][st]]
            sm = summarize_trades(
                tr, {"mech": "M2_GSCI_ROLL", "strategy": st, "group": gname}, gsyms,
                apply_gate=("PLACEBO" not in st),
            )
            if sm:
                m2_pooled.append(sm)

    # Per-symbol diagnostics
    m1_by_sym: list[dict] = []
    for sym in SYMBOLS:
        for st in ("IBS_EXTREME_BOTH_C2C_1D", "IBS_EXTREME_BOTH_C2C_2D", "IBS_EXTREME_BOTH_O2C_1D"):
            sm = summarize_trades(m1_all[sym][st], {"mech": "M1_IBS", "strategy": st, "sym": sym}, [sym], apply_gate=False)
            if sm:
                m1_by_sym.append(sm)

    m2_by_sym: list[dict] = []
    for sym in SYMBOLS:
        for st in ("ROLL_5D_HOLD_LONG", "PLACEBO_5D_HOLD_LONG", "ROLL_DAILY_LONG", "ROLL_FADE_PREVDAY"):
            sm = summarize_trades(m2_all[sym][st], {"mech": "M2_GSCI_ROLL", "strategy": st, "sym": sym}, [sym], apply_gate=False)
            if sm:
                m2_by_sym.append(sm)

    survivors = [r for r in (m1_pooled + m2_pooled) if r["passes_gate"]]

    payload = {
        "generado_utc": pd.Timestamp.utcnow().isoformat(),
        "particion": "SOLO DESC A5 (2016-01-01..2026-09-30, < 2026-09-30T22:00:00Z); salidas != HOLDOUT; CERO REP, CERO HOLDOUT",
        "swap_assumption_bps_per_cal_day": SWAP_BPS_PER_CAL_DAY,
        "elapsed_s": round(time.time() - t0, 1),
        "symbol_info": symbol_info,
        "n_survivors": len(survivors),
        "survivors": survivors,
        "m1_pooled": m1_pooled,
        "m2_pooled": m2_pooled,
        "m1_by_sym": m1_by_sym,
        "m2_by_sym": m2_by_sym,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\n[SAVED] {OUT_JSON} ({OUT_JSON.stat().st_size} B) in {payload['elapsed_s']}s", flush=True)
    print(f"\n=== SURVIVORS PASSING ALL GATES: {len(survivors)} ===")
    print("\n=== M1_IBS POOLED ===")
    for r in m1_pooled:
        print(
            f"  {r['group']:9s} {r['strategy']:25s} n={r['n']:4d} WR={r['wr_pct']:5.1f}% "
            f"gr={r['gross_bps']:+6.2f} spr={r['spr_rt_bps']:5.2f} sw={r['swap_bps']:4.2f} "
            f"n1={r['net_1x_bps']:+6.2f} n2={r['net_2x_bps']:+6.2f} t1={r['t_net']:+5.2f} "
            f"ea/la={r['ea_1x']}/{r['la_1x']} pos={r['sym_pos_frac']:.2f} PASS={r['passes_gate']}"
        )
    print("\n=== M2_GSCI_ROLL POOLED ===")
    for r in m2_pooled:
        print(
            f"  {r['group']:9s} {r['strategy']:25s} n={r['n']:4d} WR={r['wr_pct']:5.1f}% "
            f"gr={r['gross_bps']:+6.2f} spr={r['spr_rt_bps']:5.2f} sw={r['swap_bps']:4.2f} "
            f"n1={r['net_1x_bps']:+6.2f} n2={r['net_2x_bps']:+6.2f} t1={r['t_net']:+5.2f} "
            f"ea/la={r['ea_1x']}/{r['la_1x']} pos={r['sym_pos_frac']:.2f} PASS={r['passes_gate']}"
        )


if __name__ == "__main__":
    main()
