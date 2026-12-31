#!/usr/bin/env python3
"""Colab CPU High-RAM (51 GB) — 4-Symbol Spot FX & Gold 1s Execution + 5-Decimal Binary Benchmark.
STRICTLY A5 DESC (< 2026-10-01, cutoff 2026-09-30T22:00:00Z). Zero REP, zero HOLDOUT.

Covers Claude handoff Paso 2a, 2b, 2c + Nico's 8 micro-binary families:
  - EURUSD (2023-01 .. 2026-09) [edgelab-dukascopy-6e-eurusd]
  - GBPUSD (2023-01 .. 2026-09) [edgelab-dukascopy-6b-gbpusd]
  - USDJPY (2016-01 .. 2026-09) [edgelab-dukascopy-usdjpy-2016-2022 + edgelab-dukascopy-6j-usdjpy]
  - XAUUSD (2022-07 .. 2026-09) [edgelab-dukascopy-xauusd-ticks-m1]

Paso 2a: Empirical hourly spread (pips & bps) and ticks/min by NY hour (0..23) across all 4 symbols.
Paso 2b: Second-level execution & delay audit on YEN_PAGO (USDJPY 00:55 UTC -> 07:00 UTC, 10.75y)
         and Gold reopen fade (XAUUSD 18:05 NY -> 02:00 NY, 0.2% / 0.3% move).
Paso 2c: 8 micro-binary families (M1..M8) at 90% payout (BE=52.6316%), K85-safe per-op SE,
         non-overlapping cooldown, lat=0/1/2s, both tie rules, 0.25*spread penalty, internal splits.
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

OUT_JSON = Path("/content/colab_fx_binary_5dec_desc_20261230.json")
DATA_DIR = Path("/content/fx_ticks")
DATA_DIR.mkdir(parents=True, exist_ok=True)

PAYOUT = 0.90
PIDE = 1.0 / (1.0 + PAYOUT)  # 0.526315789...
HOLDOUT_UTC_NS = int(pd.Timestamp("2026-09-30T22:00:00Z").value)

A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

DATASETS = {
    "EURUSD": [("nicolasbuttaro/edgelab-dukascopy-6e-eurusd", "EURUSD_ticks.parquet")],
    "GBPUSD": [("nicolasbuttaro/edgelab-dukascopy-6b-gbpusd", "GBPUSD_ticks.parquet")],
    "USDJPY": [
        ("nicolasbuttaro/edgelab-dukascopy-usdjpy-2016-2022", f"USDJPY_ticks_{y}.parquet")
        for y in range(2016, 2023)
    ] + [("nicolasbuttaro/edgelab-dukascopy-6j-usdjpy", "USDJPY_ticks.parquet")],
    "XAUUSD": [("nicolasbuttaro/edgelab-dukascopy-xauusd-ticks-m1", "XAUUSD_ticks.parquet")],
}

ALL_SYMS = ("EURUSD", "GBPUSD", "USDJPY", "XAUUSD")
PIP_SIZE = {"EURUSD": 0.0001, "GBPUSD": 0.0001, "USDJPY": 0.01, "XAUUSD": 0.10}
ROUND_STEP = {"EURUSD": 0.0050, "GBPUSD": 0.0050, "USDJPY": 0.50, "XAUUSD": 10.0}
ROUND_TOL_PIPS = {"EURUSD": 2.0, "GBPUSD": 2.0, "USDJPY": 2.0, "XAUUSD": 5.0}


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
    if ymd >= 20261001 or ymd < 20160101:
        return False
    return a5_meses(ymd // 10000)[(ymd // 100) % 100] == "DESC"


def is_gotobi_tokyo(utc_date_ts: pd.Timestamp) -> bool:
    y, m, d = utc_date_ts.year, utc_date_ts.month, utc_date_ts.day
    if utc_date_ts.weekday() >= 5:
        return False
    next_m = pd.Timestamp(y + (1 if m == 12 else 0), 1 if m == 12 else m + 1, 1)
    last_d = (next_m - pd.Timedelta(days=1)).day
    gotobi_days = set()
    for td in (5, 10, 15, 20, 25, last_d):
        dt = pd.Timestamp(y, m, td)
        if dt.weekday() == 5:
            dt -= pd.Timedelta(days=1)
        elif dt.weekday() == 6:
            dt -= pd.Timedelta(days=2)
        if dt.month == m:
            gotobi_days.add(dt.day)
    return d in gotobi_days


def download_datasets() -> dict[str, list[Path]]:
    print("[STEP 1] Downloading 4 Dukascopy tick datasets from Kaggle...", flush=True)
    t0 = time.time()
    paths: dict[str, list[Path]] = {k: [] for k in DATASETS}
    for sym, items in DATASETS.items():
        for slug, fname in items:
            sub = DATA_DIR / slug.split("/")[-1]
            sub.mkdir(parents=True, exist_ok=True)
            target = sub / fname
            if not target.exists():
                print(f"  Downloading {slug} :: {fname} ...", flush=True)
                subprocess.run(
                    ["kaggle", "datasets", "download", "-d", slug, "-f", fname, "-p", str(sub), "--force"],
                    check=True,
                )
                zf = sub / f"{fname}.zip"
                if zf.exists():
                    with zipfile.ZipFile(zf, "r") as z:
                        z.extractall(sub)
                    zf.unlink()
            assert target.exists(), f"Missing {target}"
            paths[sym].append(target)
            print(f"    OK {sym}: {target.name} ({target.stat().st_size / 1e6:.1f} MB)", flush=True)
    print(f"[STEP 1 DONE] Elapsed {time.time() - t0:.1f}s", flush=True)
    return paths


def iter_desc_utc_days(parquet_paths: list[Path]):
    for p in parquet_paths:
        pf = pq.ParquetFile(p)
        rem_t = rem_b = rem_a = rem_bv = rem_av = None

        for g in range(pf.num_row_groups):
            st = pf.metadata.row_group(g).column(0).statistics
            if st is not None:
                if st.min >= HOLDOUT_UTC_NS:
                    continue
                d_lo = pd.Timestamp(st.min, unit="ns", tz="UTC")
                d_hi = pd.Timestamp(min(st.max, HOLDOUT_UTC_NS - 1), unit="ns", tz="UTC")
                any_desc = False
                cur = pd.Timestamp(d_lo.year, d_lo.month, 1)
                end = pd.Timestamp(d_hi.year, d_hi.month, 1)
                while cur <= end:
                    if is_desc_ymd(cur.year * 10000 + cur.month * 100 + 1):
                        any_desc = True
                        break
                    cur = cur + pd.DateOffset(months=1)
                if not any_desc:
                    continue

            tbl = pf.read_row_group(g, columns=["time_utc_ns", "bid", "ask", "bid_vol", "ask_vol"])
            t = tbl["time_utc_ns"].to_numpy(zero_copy_only=False)
            b = tbl["bid"].to_numpy(zero_copy_only=False).astype(np.float64, copy=False)
            a = tbl["ask"].to_numpy(zero_copy_only=False).astype(np.float64, copy=False)
            bv = tbl["bid_vol"].to_numpy(zero_copy_only=False).astype(np.float32, copy=False)
            av = tbl["ask_vol"].to_numpy(zero_copy_only=False).astype(np.float32, copy=False)

            ok = (t < HOLDOUT_UTC_NS) & (b > 0) & (a >= b)
            if not ok.all():
                t, b, a, bv, av = t[ok], b[ok], a[ok], bv[ok], av[ok]
            if len(t) == 0:
                continue

            if rem_t is not None and len(rem_t) > 0:
                t = np.concatenate([rem_t, t])
                b = np.concatenate([rem_b, b])
                a = np.concatenate([rem_a, a])
                bv = np.concatenate([rem_bv, bv])
                av = np.concatenate([rem_av, av])

            day_idx = t // 86_400_000_000_000
            last_day = day_idx[-1]
            cut = int(np.searchsorted(day_idx, last_day, side="left"))
            if cut > 0:
                yield from _build_days_from_slice(
                    t[:cut], b[:cut], a[:cut], bv[:cut], av[:cut], day_idx[:cut]
                )
            rem_t, rem_b, rem_a, rem_bv, rem_av = t[cut:], b[cut:], a[cut:], bv[cut:], av[cut:]

        if rem_t is not None and len(rem_t) > 0:
            day_idx = rem_t // 86_400_000_000_000
            yield from _build_days_from_slice(rem_t, rem_b, rem_a, rem_bv, rem_av, day_idx)


def _build_days_from_slice(t, b, a, bv, av, day_idx):
    uniq_days, starts = np.unique(day_idx, return_index=True)
    ends = np.r_[starts[1:], len(t)]
    for d_id, s0, s1 in zip(uniq_days, starts, ends):
        ts_day = pd.Timestamp(int(d_id) * 86400, unit="s", tz="UTC")
        if ts_day.weekday() >= 5:
            continue
        ymd = ts_day.year * 10000 + ts_day.month * 100 + ts_day.day
        if not is_desc_ymd(ymd):
            continue
        cme_end = (ts_day + pd.Timedelta(hours=23)).tz_convert("America/Chicago") + pd.Timedelta(hours=7)
        cme_end_ymd = cme_end.year * 10000 + cme_end.month * 100 + cme_end.day
        cutoff_sec = 21 * 3600 if (cme_end_ymd >= 20261001 or not is_desc_ymd(cme_end_ymd)) else 86400

        day_start_s = int(d_id) * 86400
        sec = (t[s0:s1] // 1_000_000_000 - day_start_s).astype(np.int32)
        valid = (sec >= 0) & (sec < cutoff_sec)
        if valid.sum() < 2000:
            continue
        sec = sec[valid]
        bb = b[s0:s1][valid]
        aa = a[s0:s1][valid]
        bvv = bv[s0:s1][valid]
        avv = av[s0:s1][valid]

        cnt = np.bincount(sec, minlength=86400).astype(np.float32)
        grid = np.arange(86400, dtype=np.int32)
        idx = np.searchsorted(sec, grid, side="right") - 1
        idx_safe = np.maximum(idx, 0)
        has_tick = (idx >= 0) & ((grid - sec[idx_safe]) <= 30) & (grid < cutoff_sec)

        mid_raw = 0.5 * (bb + aa)
        spr_raw = (aa - bb).astype(np.float32)
        tot_v = bvv + avv
        imb_raw = np.where(tot_v > 0, (bvv - avv) / np.where(tot_v > 0, tot_v, 1.0), 0.0).astype(np.float32)

        mid = np.where(has_tick, mid_raw[idx_safe], np.nan)
        spr = np.where(has_tick, spr_raw[idx_safe], np.nan).astype(np.float32)
        imb = np.where(has_tick, imb_raw[idx_safe], np.nan).astype(np.float32)

        ny_h24 = (
            pd.date_range(ts_day, periods=24, freq="h", tz="UTC")
            .tz_convert("America/New_York")
            .hour.to_numpy(np.int8)
        )
        ny_hour = np.repeat(ny_h24, 3600)
        yield ymd, ts_day, mid, spr, imb, cnt, ny_hour


def apply_cooldown(idx: np.ndarray, cooldown_s: int) -> np.ndarray:
    if len(idx) <= 1 or cooldown_s <= 1:
        return idx
    out = []
    last = -10**9
    for x in idx.tolist():
        if x - last >= cooldown_s:
            out.append(x)
            last = x
    return np.asarray(out, dtype=np.int32)


class Acc:
    """K85-safe per-operation accumulator with session-level (wins, losses, ties) counts."""
    __slots__ = ("days", "w", "l", "t", "w_pen", "l_pen", "t_pen")

    def __init__(self):
        self.days: list[int] = []
        self.w: list[int] = []
        self.l: list[int] = []
        self.t: list[int] = []
        self.w_pen: list[int] = []
        self.l_pen: list[int] = []
        self.t_pen: list[int] = []

    def add_day(self, ymd: int, w: int, l: int, t: int, wp: int, lp: int, tp: int):
        if w + l + t == 0:
            return
        self.days.append(ymd)
        self.w.append(w)
        self.l.append(l)
        self.t.append(t)
        self.w_pen.append(wp)
        self.l_pen.append(lp)
        self.t_pen.append(tp)

    def summarize(self, split_year: int = 2025) -> dict | None:
        if not self.days:
            return None
        days = np.asarray(self.days, dtype=np.int32)
        w = np.asarray(self.w, dtype=np.float64)
        l = np.asarray(self.l, dtype=np.float64)
        t = np.asarray(self.t, dtype=np.float64)
        wp = np.asarray(self.w_pen, dtype=np.float64)
        lp = np.asarray(self.l_pen, dtype=np.float64)
        tp = np.asarray(self.t_pen, dtype=np.float64)

        def _calc(ww, ll, tt):
            n_d = ww + ll + tt
            N = float(n_d.sum())
            if N == 0:
                return None
            W, L, T = float(ww.sum()), float(ll.sum()), float(tt.sum())
            dec = W + L
            wr = W / dec if dec > 0 else float("nan")
            tie = T / N
            x_ref = PAYOUT * ww - ll
            ev_ref = float(x_ref.sum() / N)
            se_ref = float(np.sqrt(np.sum((x_ref - ev_ref * n_d) ** 2)) / N)
            t_ref = ev_ref / se_ref if se_ref > 0 else float("nan")
            x_lt = PAYOUT * ww - (ll + tt)
            ev_lt = float(x_lt.sum() / N)
            se_lt = float(np.sqrt(np.sum((x_lt - ev_lt * n_d) ** 2)) / N)
            t_lt = ev_lt / se_lt if se_lt > 0 else float("nan")
            pbe_ref = (L / W) if W > 0 else float("nan")
            pbe_lt = ((L + T) / W) if W > 0 else float("nan")
            return dict(
                n=int(N), days=int(len(ww)),
                wr_ex_tie=round(wr, 5), tie_rate=round(tie, 5),
                ev_refund=round(ev_ref, 5), t_refund=round(t_ref, 3),
                ev_lose_tie=round(ev_lt, 5), t_lose_tie=round(t_lt, 3),
                payout_be_refund=round(pbe_ref, 4), payout_be_lose_tie=round(pbe_lt, 4),
            )

        all_m = _calc(w, l, t)
        if all_m is None or all_m["n"] < 20:
            return None
        pen_m = _calc(wp, lp, tp)
        m_even = ((days // 100) % 100) % 2 == 0
        m_odd = ~m_even
        m_early = (days // 10000) < split_year
        m_late = ~m_early

        even_m = _calc(w[m_even], l[m_even], t[m_even]) if m_even.any() else None
        odd_m = _calc(w[m_odd], l[m_odd], t[m_odd]) if m_odd.any() else None
        early_m = _calc(w[m_early], l[m_early], t[m_early]) if m_early.any() else None
        late_m = _calc(w[m_late], l[m_late], t[m_late]) if m_late.any() else None

        all_m["ev_pen025_refund"] = pen_m["ev_refund"] if pen_m else None
        all_m["t_pen025_refund"] = pen_m["t_refund"] if pen_m else None
        all_m["ev_even_m"] = even_m["ev_refund"] if even_m else None
        all_m["ev_odd_m"] = odd_m["ev_refund"] if odd_m else None
        all_m["ev_early"] = early_m["ev_refund"] if early_m else None
        all_m["ev_late"] = late_m["ev_refund"] if late_m else None
        all_m["wr_early"] = early_m["wr_ex_tie"] if early_m else None
        all_m["wr_late"] = late_m["wr_ex_tie"] if late_m else None
        all_m["t_early"] = early_m["t_refund"] if early_m else None
        all_m["t_late"] = late_m["t_refund"] if late_m else None
        return all_m


class BpsAcc:
    """Linear execution accumulator (gross & net-of-actual-spread bps, per event)."""
    __slots__ = ("days", "g_bps", "n_bps", "spr_bps", "win")

    def __init__(self):
        self.days: list[int] = []
        self.g_bps: list[float] = []
        self.n_bps: list[float] = []
        self.spr_bps: list[float] = []
        self.win: list[int] = []

    def add(self, ymd: int, side: int, me_e: float, sp_e: float, me_x: float, sp_x: float):
        if not (np.isfinite(me_e) and np.isfinite(sp_e) and np.isfinite(me_x) and np.isfinite(sp_x) and me_e > 0):
            return
        g = side * (me_x - me_e) / me_e * 1e4
        cost = 0.5 * (sp_e + sp_x) / me_e * 1e4
        self.days.append(ymd)
        self.g_bps.append(float(g))
        self.n_bps.append(float(g - cost))
        self.spr_bps.append(float(cost))
        self.win.append(1 if g > 0 else (-1 if g < 0 else 0))

    def summarize(self, split_year: int = 2023) -> dict | None:
        if len(self.days) < 10:
            return None
        days = np.asarray(self.days, dtype=np.int32)
        g = np.asarray(self.g_bps, dtype=np.float64)
        n = np.asarray(self.n_bps, dtype=np.float64)
        sp = np.asarray(self.spr_bps, dtype=np.float64)
        wn = np.asarray(self.win, dtype=np.int8)

        def _t(x):
            return round(float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))), 3) if len(x) >= 5 and x.std(ddof=1) > 0 else None

        m1 = (days // 10000) < split_year
        m2 = ~m1
        dec = wn != 0
        wr = float((wn[dec] > 0).mean()) if dec.any() else float("nan")
        return dict(
            n=int(len(g)),
            gross_bps=round(float(g.mean()), 3),
            t_gross= _t(g),
            spread_rt_bps=round(float(sp.mean()), 3),
            net_bps=round(float(n.mean()), 3),
            t_net=_t(n),
            wr_ex_tie=round(wr, 5),
            tie_rate=round(float((wn == 0).mean()), 5),
            net_early=round(float(n[m1].mean()), 3) if m1.any() else None,
            net_late=round(float(n[m2].mean()), 3) if m2.any() else None,
            wr_early=round(float((wn[m1][wn[m1] != 0] > 0).mean()), 4) if (wn[m1] != 0).any() else None,
            wr_late=round(float((wn[m2][wn[m2] != 0] > 0).mean()), 4) if (wn[m2] != 0).any() else None,
        )


def score_entries(mid: np.ndarray, spr: np.ndarray, idx: np.ndarray, sides: np.ndarray,
                  horizon: int, lat: int) -> tuple[int, int, int, int, int, int]:
    if len(idx) == 0:
        return 0, 0, 0, 0, 0, 0
    e = idx + lat
    x = e + horizon
    inb = (e >= 0) & (x < 86400)
    if not inb.any():
        return 0, 0, 0, 0, 0, 0
    e, x, sd = e[inb], x[inb], sides[inb]
    ok = np.isfinite(mid[e]) & np.isfinite(mid[x]) & np.isfinite(spr[e])
    if not ok.any():
        return 0, 0, 0, 0, 0, 0
    e, x, sd = e[ok], x[ok], sd[ok]
    diff = sd * (mid[x] - mid[e])
    w = int((diff > 0).sum())
    l = int((diff < 0).sum())
    t = int((diff == 0).sum())
    diff_p = diff - 0.25 * spr[e]
    wp = int((diff_p > 0).sum())
    lp = int((diff_p < 0).sum())
    tp = int((diff_p == 0).sum())
    return w, l, t, wp, lp, tp


def rolling_mean_past(arr: np.ndarray, win: int) -> np.ndarray:
    a = np.where(np.isfinite(arr), arr, 0.0).astype(np.float64)
    v = np.isfinite(arr).astype(np.float64)
    cs = np.concatenate([[0.0], np.cumsum(a)])
    cv = np.concatenate([[0.0], np.cumsum(v)])
    out = np.full(len(arr), np.nan, dtype=np.float64)
    s_sum = cs[win:len(arr)] - cs[0:len(arr) - win]
    s_cnt = cv[win:len(arr)] - cv[0:len(arr) - win]
    ok = s_cnt >= (win * 0.25)
    out[win:] = np.where(ok, s_sum / np.where(ok, s_cnt, 1.0), np.nan)
    return out


def eval_single_pair_day(
    sym: str, ymd: int, ts_day: pd.Timestamp,
    mid: np.ndarray, spr: np.ndarray, imb: np.ndarray, cnt: np.ndarray, ny_hour: np.ndarray,
    accs: dict[tuple, Acc],
    bps_accs: dict[tuple, BpsAcc],
    hourly_acc: dict[str, np.ndarray],
) -> None:
    # Paso 2a: Empirical hourly spread (pips & bps) + ticks/min by NY hour
    pip = PIP_SIZE[sym]
    for h_ny in range(24):
        m_h = ny_hour == h_ny
        if not m_h.any():
            continue
        sp_h = spr[m_h]
        me_h = mid[m_h]
        ok_sp = np.isfinite(sp_h) & np.isfinite(me_h) & (me_h > 0)
        if ok_sp.any():
            hourly_acc[sym][h_ny, 0] += float(sp_h[ok_sp].sum() / pip)
            hourly_acc[sym][h_ny, 1] += float(ok_sp.sum())
            hourly_acc[sym][h_ny, 4] += float((sp_h[ok_sp] / me_h[ok_sp] * 1e4).sum())
        hourly_acc[sym][h_ny, 2] += float(cnt[m_h].sum())
        hourly_acc[sym][h_ny, 3] += float(m_h.sum()) / 60.0

    liquid = ~np.isin(ny_hour, (16, 17, 18))
    lon_ny = (ny_hour >= 7) & (ny_hour < 12)

    spr_base = rolling_mean_past(spr, 3600)
    cnt5 = np.convolve(cnt, np.ones(5, dtype=np.float32), mode="full")[:86400]
    cnt5[:4] = np.nan
    cnt5_base = rolling_mean_past(cnt5, 3600)
    imb5 = rolling_mean_past(imb, 5)

    def record(key_prefix: tuple, cond_mask: np.ndarray, side_vec: np.ndarray,
               horizons: tuple[int, ...], lats: tuple[int, ...] = (0, 1, 2)):
        raw_idx = np.flatnonzero(cond_mask & (side_vec != 0))
        if len(raw_idx) == 0:
            return
        for h in horizons:
            idx = apply_cooldown(raw_idx, h)
            sd = side_vec[idx]
            for lat in lats:
                w, l, t, wp, lp, tp = score_entries(mid, spr, idx, sd, h, lat)
                accs[key_prefix + (h, lat)].add_day(ymd, w, l, t, wp, lp, tp)

    # M1: Control 5-decimal reversion (direct comparison vs CME futures 57-77% ties)
    ret_map = {}
    base_map = {}
    for w_s in (5, 30, 300):
        ret = np.full(86400, np.nan, dtype=np.float64)
        ret[w_s:] = mid[w_s:] - mid[:-w_s]
        ret_abs_base = rolling_mean_past(np.abs(ret), 3600)
        ret_map[w_s] = ret
        base_map[w_s] = ret_abs_base
        ext = liquid & np.isfinite(ret) & np.isfinite(ret_abs_base) & (ret_abs_base > 0) & (np.abs(ret) > 2.5 * ret_abs_base)
        sd_rev = (-np.sign(np.nan_to_num(ret, nan=0.0))).astype(np.int8)
        record(("M1_REV_5DEC", sym, f"w{w_s}s", "ALL_LIQ"), ext, sd_rev, (5, 10, 15, 30, 60, 300), (0, 1, 2))
        record(("M1_REV_5DEC", sym, f"w{w_s}s", "LON_NY"), ext & lon_ny, sd_rev, (5, 15, 30, 60), (0, 1))

    ret5, ret5_base = ret_map[5], base_map[5]
    ret30, ret30_base = ret_map[30], base_map[30]
    ret300, ret300_base = ret_map[300], base_map[300]

    # M2: Persistent L1 quote liquidity imbalance (bid_vol vs ask_vol, 5s)
    imb_ext = liquid & np.isfinite(imb5) & (np.abs(imb5) > 0.65)
    sd_imb_with = np.sign(np.nan_to_num(imb5, nan=0.0)).astype(np.int8)
    sd_imb_fade = (-sd_imb_with).astype(np.int8)
    record(("M2_QUOTE_IMB", sym, "WITH_065", "ALL_LIQ"), imb_ext, sd_imb_with, (5, 10, 15, 30, 60), (0, 1, 2))
    record(("M2_QUOTE_IMB", sym, "FADE_065", "ALL_LIQ"), imb_ext, sd_imb_fade, (5, 10, 15, 30, 60), (0, 1, 2))
    record(("M2_QUOTE_IMB", sym, "WITH_065", "LON_NY"), imb_ext & lon_ny, sd_imb_with, (5, 15, 30, 60), (0, 1))
    record(("M2_QUOTE_IMB", sym, "FADE_065", "LON_NY"), imb_ext & lon_ny, sd_imb_fade, (5, 15, 30, 60), (0, 1))

    # M3: Spread shock -> liquidity normalization fade
    shock = np.isfinite(spr) & np.isfinite(spr_base) & (spr_base > 0) & (spr > 2.5 * spr_base)
    shock_recent = np.convolve(shock.astype(np.int8), np.ones(15, dtype=np.int8), mode="full")[:86400] > 0
    shock_prev = np.r_[False, shock_recent[:-1]]
    ret15 = np.full(86400, np.nan, dtype=np.float64)
    ret15[15:] = mid[15:] - mid[:-15]
    ret15_base = rolling_mean_past(np.abs(ret15), 3600)
    norm_now = (
        liquid & shock_prev & (~shock)
        & np.isfinite(spr) & np.isfinite(spr_base) & (spr < 1.5 * spr_base)
        & np.isfinite(ret15) & np.isfinite(ret15_base) & (np.abs(ret15) > 2.0 * ret15_base)
    )
    sd_shk_fade = (-np.sign(np.nan_to_num(ret15, nan=0.0))).astype(np.int8)
    record(("M3_SPREAD_SHOCK", sym, "FADE", "ALL_LIQ"), norm_now, sd_shk_fade, (5, 15, 30, 60), (0, 1, 2))
    record(("M3_SPREAD_SHOCK", sym, "FADE", "LON_NY"), norm_now & lon_ny, sd_shk_fade, (5, 15, 30, 60), (0, 1))

    # M4: Tick-rate burst (> 4x normal) + directional jump
    burst = (
        liquid & np.isfinite(cnt5) & np.isfinite(cnt5_base) & (cnt5_base > 0)
        & (cnt5 > 4.0 * cnt5_base)
        & np.isfinite(ret5) & np.isfinite(ret5_base) & (np.abs(ret5) > 2.0 * ret5_base)
    )
    sd_b_rev = (-np.sign(np.nan_to_num(ret5, nan=0.0))).astype(np.int8)
    sd_b_fol = np.sign(np.nan_to_num(ret5, nan=0.0)).astype(np.int8)
    record(("M4_TICK_BURST", sym, "FADE", "ALL_LIQ"), burst, sd_b_rev, (5, 10, 15, 30, 60), (0, 1, 2))
    record(("M4_TICK_BURST", sym, "FOLLOW", "ALL_LIQ"), burst, sd_b_fol, (5, 10, 15, 30, 60), (0, 1, 2))
    record(("M4_TICK_BURST", sym, "FADE", "LON_NY"), burst & lon_ny, sd_b_rev, (5, 15, 30, 60), (0, 1))

    # M6: Round-figure rejection after extended 300s run
    step = ROUND_STEP[sym]
    tol_pips = ROUND_TOL_PIPS[sym]
    nearest = np.round(mid / step) * step
    dist_pips = np.abs(mid - nearest) / pip
    near_round = (
        liquid & np.isfinite(mid) & np.isfinite(ret300) & np.isfinite(ret300_base)
        & (dist_pips <= tol_pips)
        & (np.abs(ret300) > 3.0 * ret300_base)
        & (((ret300 > 0) & (mid <= nearest)) | ((ret300 < 0) & (mid >= nearest)))
    )
    sd_rnd = (-np.sign(np.nan_to_num(ret300, nan=0.0))).astype(np.int8)
    record(("M6_ROUND_NUM", sym, "REJECT_FIG", "ALL_LIQ"), near_round, sd_rnd, (15, 30, 60, 300), (0, 1, 2))
    record(("M6_ROUND_NUM", sym, "REJECT_FIG", "LON_NY"), near_round & lon_ny, sd_rnd, (15, 30, 60, 300), (0, 1))

    # M7 & Paso 2b: Institutional Fix Windows at EXACT second (DST-exact)
    if sym == "USDJPY":
        tag = "GOTOBI" if is_gotobi_tokyo(ts_day) else "NON_GOTOBI"
        sec_fix = 55 * 60  # 00:55:00 UTC = 09:55:00 JST
        sec_0700 = 7 * 3600  # ~02:00 NY
        for h in (5, 15, 30, 60, 300, 900, 3600):
            for lat in (0, 1, 5, 60):
                w, l, t, wp, lp, tp = score_entries(
                    mid, spr, np.array([sec_fix], np.int32), np.array([-1], np.int8), h, lat
                )
                accs[("M7_TOKYO_FIX", sym, f"SHORT_{tag}", "0055UTC", h, lat)].add_day(ymd, w, l, t, wp, lp, tp)
                if h in (60, 300, 900, 3600):
                    e_s, x_s = sec_fix + lat, sec_fix + lat + h
                    if x_s < 86400:
                        bps_accs[("YEN_PAGO_SEC", tag, f"h{h}s", lat)].add(
                            ymd, -1, mid[e_s], spr[e_s], mid[x_s], spr[x_s]
                        )
        # Full YEN_PAGO hold: 00:55 UTC -> 07:00 UTC (~02:00 NY)
        for lat in (0, 1, 5, 60):
            e_s = sec_fix + lat
            bps_accs[("YEN_PAGO_SEC", tag, "TO_0700UTC", lat)].add(
                ymd, -1, mid[e_s], spr[e_s], mid[sec_0700], spr[sec_0700]
            )
        for pre_m in (5, 10, 15):
            sec_e = sec_fix - pre_m * 60
            for lat in (0, 1):
                w, l, t, wp, lp, tp = score_entries(
                    mid, spr, np.array([sec_e], np.int32), np.array([1], np.int8), pre_m * 60, lat
                )
                accs[("M7_TOKYO_PREFIX", sym, f"LONG_{tag}", f"PRE{pre_m}M", pre_m * 60, lat)].add_day(ymd, w, l, t, wp, lp, tp)

    # Paso 2b: Gold reopen fade (XAUUSD 18:05 NY -> first 0.2% or 0.3% move within 115m)
    if sym == "XAUUSD":
        ny1805 = pd.Timestamp(f"{ts_day.strftime('%Y-%m-%d')} 18:05:00", tz="America/New_York").tz_convert("UTC")
        if ny1805.strftime("%Y-%m-%d") == ts_day.strftime("%Y-%m-%d"):
            sec_1805 = ny1805.hour * 3600 + ny1805.minute * 60
            if 0 <= sec_1805 < 78000 and np.isfinite(mid[sec_1805]) and mid[sec_1805] > 0:
                ref_px = mid[sec_1805]
                sec_end_win = min(sec_1805 + 115 * 60, 85500)
                seg = mid[sec_1805:sec_end_win]
                for thr in (0.002, 0.003):
                    hits = np.flatnonzero(np.isfinite(seg) & (np.abs(seg / ref_px - 1.0) >= thr))
                    if len(hits) == 0:
                        continue
                    e0 = sec_1805 + int(hits[0])
                    sd_g = -1 if seg[hits[0]] > ref_px else 1
                    for h in (60, 300, 900, 3600):
                        for lat in (0, 1, 5, 60):
                            e_s, x_s = e0 + lat, e0 + lat + h
                            if x_s < 86400:
                                bps_accs[("GOLD_REOPEN_SEC", f"thr{thr*100:.1f}pct", f"h{h}s", lat)].add(
                                    ymd, sd_g, mid[e_s], spr[e_s], mid[x_s], spr[x_s]
                                )

    lon_ts = pd.Timestamp(f"{ts_day.strftime('%Y-%m-%d')} 16:00:00", tz="Europe/London").tz_convert("UTC")
    sec_lon = lon_ts.hour * 3600 + lon_ts.minute * 60
    if 300 <= sec_lon < 85000 and np.isfinite(mid[sec_lon]) and np.isfinite(mid[sec_lon - 300]):
        pre_push = mid[sec_lon] - mid[sec_lon - 300]
        if pre_push != 0:
            sd_lon = np.array([-int(np.sign(pre_push))], dtype=np.int8)
            for h in (15, 30, 60, 300, 900):
                for lat in (0, 1, 5, 60):
                    w, l, t, wp, lp, tp = score_entries(mid, spr, np.array([sec_lon], np.int32), sd_lon, h, lat)
                    accs[("M7_LONDON_FIX", sym, "FADE_PRE5M", "1600UK", h, lat)].add_day(ymd, w, l, t, wp, lp, tp)

    ny10 = pd.Timestamp(f"{ts_day.strftime('%Y-%m-%d')} 10:00:00", tz="America/New_York").tz_convert("UTC")
    sec_ny10 = ny10.hour * 3600 + ny10.minute * 60
    if 300 <= sec_ny10 < 85000 and np.isfinite(mid[sec_ny10]) and np.isfinite(mid[sec_ny10 - 300]):
        pre_push = mid[sec_ny10] - mid[sec_ny10 - 300]
        if pre_push != 0:
            sd_ny10 = np.array([-int(np.sign(pre_push))], dtype=np.int8)
            for h in (15, 30, 60, 300, 900):
                for lat in (0, 1, 60):
                    w, l, t, wp, lp, tp = score_entries(mid, spr, np.array([sec_ny10], np.int32), sd_ny10, h, lat)
                    accs[("M7_NY10_OPTCUT", sym, "FADE_PRE5M", "1000NY", h, lat)].add_day(ymd, w, l, t, wp, lp, tp)

    if sym in ("EURUSD", "GBPUSD"):
        ecb = pd.Timestamp(f"{ts_day.strftime('%Y-%m-%d')} 14:15:00", tz="Europe/Berlin").tz_convert("UTC")
        sec_ecb = ecb.hour * 3600 + ecb.minute * 60
        if 300 <= sec_ecb < 85000 and np.isfinite(mid[sec_ecb]) and np.isfinite(mid[sec_ecb - 300]):
            pre_push = mid[sec_ecb] - mid[sec_ecb - 300]
            if pre_push != 0:
                sd_ecb = np.array([-int(np.sign(pre_push))], dtype=np.int8)
                for h in (15, 30, 60, 300, 900):
                    for lat in (0, 1, 60):
                        w, l, t, wp, lp, tp = score_entries(mid, spr, np.array([sec_ecb], np.int32), sd_ecb, h, lat)
                        accs[("M7_ECB_FIX", sym, "FADE_PRE5M", "1415CET", h, lat)].add_day(ymd, w, l, t, wp, lp, tp)

    ny830 = pd.Timestamp(f"{ts_day.strftime('%Y-%m-%d')} 08:30:05", tz="America/New_York").tz_convert("UTC")
    sec_830 = ny830.hour * 3600 + ny830.minute * 60 + 5
    if 3600 <= sec_830 < 85000 and np.isfinite(ret5[sec_830]) and np.isfinite(ret5_base[sec_830]) and ret5_base[sec_830] > 0:
        if abs(ret5[sec_830]) > 5.0 * ret5_base[sec_830]:
            sd_f = np.array([int(np.sign(ret5[sec_830]))], dtype=np.int8)
            sd_r = -sd_f
            for h in (5, 15, 30, 60, 300):
                for lat in (0, 1, 2):
                    w, l, t, wp, lp, tp = score_entries(mid, spr, np.array([sec_830], np.int32), sd_f, h, lat)
                    accs[("M7_MACRO_0830", sym, "FOLLOW_5S", "0830NY", h, lat)].add_day(ymd, w, l, t, wp, lp, tp)
                    w, l, t, wp, lp, tp = score_entries(mid, spr, np.array([sec_830], np.int32), sd_r, h, lat)
                    accs[("M7_MACRO_0830", sym, "FADE_5S", "0830NY", h, lat)].add_day(ymd, w, l, t, wp, lp, tp)

    # M8: Clean 3-Condition Micro Exhaustion Confluence
    base_conf = (
        np.isfinite(ret30) & np.isfinite(ret30_base) & (ret30_base > 0) & (np.abs(ret30) > 2.5 * ret30_base)
        & np.isfinite(cnt5) & np.isfinite(cnt5_base) & (cnt5_base > 0) & (cnt5 > 2.5 * cnt5_base)
        & np.isfinite(imb5) & (np.sign(imb5) == -np.sign(ret30)) & (np.abs(imb5) > 0.35)
    )
    sd_conf = (-np.sign(np.nan_to_num(ret30, nan=0.0))).astype(np.int8)
    record(("M8_CONFLUENCE", sym, "EXT30_BURST_IMB", "LON_NY"), base_conf & lon_ny, sd_conf, (10, 15, 30, 60), (0, 1, 2))
    record(("M8_CONFLUENCE", sym, "EXT30_BURST_IMB", "ALL_LIQ"), base_conf & liquid, sd_conf, (10, 15, 30, 60), (0, 1, 2))


def eval_cross_pair_lead_lag(
    eu_days: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]],
    gb_days: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]],
    jp_days: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]],
    accs: dict[tuple, Acc],
) -> None:
    print("[STEP 3] Evaluating M5 cross-pair lead-lag on synchronized 1s DESC days...", flush=True)
    for target_sym, target_map, rel_sign in (("GBPUSD", gb_days, 1), ("USDJPY", jp_days, -1)):
        common = sorted(set(eu_days) & set(target_map))
        print(f"  EU->{target_sym}: {len(common)} synchronized DESC days", flush=True)
        for ymd in common:
            mid_eu, _, ny_hour = eu_days[ymd]
            mid_tg, spr_tg, _ = target_map[ymd]
            liquid = ~np.isin(ny_hour, (16, 17, 18))
            lon_ny = (ny_hour >= 7) & (ny_hour < 12)
            for w_s in (3, 5, 10):
                r_eu = np.full(86400, np.nan)
                r_tg = np.full(86400, np.nan)
                r_eu[w_s:] = mid_eu[w_s:] - mid_eu[:-w_s]
                r_tg[w_s:] = mid_tg[w_s:] - mid_tg[:-w_s]
                b_eu = rolling_mean_past(np.abs(r_eu), 3600)
                b_tg = rolling_mean_past(np.abs(r_tg), 3600)
                cond = (
                    liquid
                    & np.isfinite(r_eu) & np.isfinite(b_eu) & (b_eu > 0) & (np.abs(r_eu) > 2.5 * b_eu)
                    & np.isfinite(r_tg) & np.isfinite(b_tg) & (b_tg > 0) & (np.abs(r_tg) < 0.5 * b_tg)
                )
                sd_catch = (rel_sign * np.sign(np.nan_to_num(r_eu, nan=0.0))).astype(np.int8)
                for reg_name, reg_mask in (("ALL_LIQ", cond), ("LON_NY", cond & lon_ny)):
                    raw_idx = np.flatnonzero(reg_mask & (sd_catch != 0))
                    if len(raw_idx) == 0:
                        continue
                    for h in (5, 10, 15, 30, 60):
                        idx = apply_cooldown(raw_idx, h)
                        sd = sd_catch[idx]
                        for lat in (0, 1, 2):
                            w, l, t, wp, lp, tp = score_entries(mid_tg, spr_tg, idx, sd, h, lat)
                            accs[("M5_LEAD_LAG", f"EU->{target_sym}", f"w{w_s}s", reg_name, h, lat)].add_day(
                                ymd, w, l, t, wp, lp, tp
                            )


def main() -> None:
    t_global = time.time()
    paths = download_datasets()
    accs: dict[tuple, Acc] = defaultdict(Acc)
    bps_accs: dict[tuple, BpsAcc] = defaultdict(BpsAcc)
    hourly_acc = {s: np.zeros((24, 5), dtype=np.float64) for s in ALL_SYMS}

    eu_2326: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
    gb_2326: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
    jp_2326: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}

    day_counts = {}
    for sym in ALL_SYMS:
        t0 = time.time()
        n_days = 0
        min_d, max_d = 99999999, 0
        for ymd, ts_day, mid, spr, imb, cnt, ny_hour in iter_desc_utc_days(paths[sym]):
            eval_single_pair_day(sym, ymd, ts_day, mid, spr, imb, cnt, ny_hour, accs, bps_accs, hourly_acc)
            n_days += 1
            min_d = min(min_d, ymd)
            max_d = max(max_d, ymd)
            if sym in ("EURUSD", "GBPUSD", "USDJPY") and ymd >= 20230101:
                if sym == "EURUSD":
                    eu_2326[ymd] = (mid, spr, ny_hour)
                elif sym == "GBPUSD":
                    gb_2326[ymd] = (mid, spr, ny_hour)
                else:
                    jp_2326[ymd] = (mid, spr, ny_hour)
            if n_days % 250 == 0:
                print(f"  [{sym}] processed {n_days} DESC days (up to {ymd}, {time.time() - t0:.1f}s)...", flush=True)
        day_counts[sym] = dict(desc_days=n_days, min_ymd=min_d, max_ymd=max_d, elapsed_s=round(time.time() - t0, 1))
        print(f"[DONE {sym}] {n_days} DESC days ({min_d}..{max_d}) in {time.time() - t0:.1f}s", flush=True)

    eval_cross_pair_lead_lag(eu_2326, gb_2326, jp_2326, accs)
    del eu_2326, gb_2326, jp_2326
    gc.collect()

    hourly_profile = {}
    for sym in ALL_SYMS:
        arr = hourly_acc[sym]
        hourly_profile[sym] = [
            {
                "ny_hour": h,
                "mean_spread_pips": round(float(arr[h, 0] / arr[h, 1]), 3) if arr[h, 1] > 0 else None,
                "mean_spread_bps": round(float(arr[h, 4] / arr[h, 1]), 3) if arr[h, 1] > 0 else None,
                "ticks_per_min": round(float(arr[h, 2] / arr[h, 3]), 1) if arr[h, 3] > 0 else None,
            }
            for h in range(24)
        ]

    paso2b_rows = []
    for key, bacc in sorted(bps_accs.items()):
        fam, tag, hor, lat = key
        split_yr = 2023 if fam == "YEN_PAGO_SEC" else 2025
        s = bacc.summarize(split_year=split_yr)
        if s is not None:
            paso2b_rows.append(dict(familia=fam, tag=tag, horizonte=hor, lat_s=lat, **s))

    rows = []
    for key, acc in sorted(accs.items()):
        fam, sym, variant, session, horizon, lat = key
        split_yr = 2023 if (sym == "USDJPY" and fam != "M5_LEAD_LAG") else 2025
        s = acc.summarize(split_year=split_yr)
        if s is None:
            continue
        rows.append(dict(
            familia=fam, mercado=sym, variante=variant, sesion=session,
            plazo_s=horizon, lat_s=lat, **s,
        ))

    lat1 = [r for r in rows if r["lat_s"] == 1]
    survivors_refund = [
        r for r in lat1
        if r["ev_refund"] > 0 and r["t_refund"] >= 2.5
        and (r["ev_even_m"] is not None and r["ev_even_m"] > 0)
        and (r["ev_odd_m"] is not None and r["ev_odd_m"] > 0)
        and (r["ev_early"] is not None and r["ev_early"] > 0)
        and (r["ev_late"] is not None and r["ev_late"] > 0)
    ]
    survivors_pen = [r for r in survivors_refund if r["ev_pen025_refund"] is not None and r["ev_pen025_refund"] > 0]
    survivors_lt = [r for r in survivors_refund if r["ev_lose_tie"] > 0 and r["t_lose_tie"] >= 2.5]

    payload = {
        "generado_utc": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ"),
        "corte_estricto": "SOLO DESC A5 (< 2026-10-01); cero REP y cero HOLDOUT",
        "payout": PAYOUT,
        "breakeven_wr": round(PIDE, 6),
        "elapsed_total_s": round(time.time() - t_global, 1),
        "day_counts": day_counts,
        "hourly_profile": hourly_profile,
        "paso2b_exec_sec": paso2b_rows,
        "n_cells_total": len(rows),
        "n_cells_lat1s": len(lat1),
        "n_survivors_lat1s_refund_stable": len(survivors_refund),
        "n_survivors_lat1s_pen025": len(survivors_pen),
        "n_survivors_lat1s_lose_tie": len(survivors_lt),
        "survivors_lat1s_refund_stable": sorted(survivors_refund, key=lambda x: x["t_refund"], reverse=True)[:40],
        "top25_lat1s_by_t_refund": sorted(lat1, key=lambda x: x["t_refund"], reverse=True)[:25],
        "all_cells": rows,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    print("\n================ SUMMARY (LATENCY = 1s, K85-SAFE PER-OP, DESC ONLY) ================", flush=True)
    print(
        f"Total cells: {len(rows)} | lat=1s: {len(lat1)} | Stable survivors (t>=2.5, all splits >0): {len(survivors_refund)} "
        f"| Survive 0.25*spr: {len(survivors_pen)} | Survive tie=loss: {len(survivors_lt)}",
        flush=True,
    )
    print("\n--- TOP 20 AT LAT=1s BY t_refund ---", flush=True)
    for r in sorted(lat1, key=lambda x: x["t_refund"], reverse=True)[:20]:
        print(
            f"{r['familia']:16s} {r['mercado']:10s} {r['variante']:16s} {r['sesion']:7s} h={r['plazo_s']:4d}s | "
            f"n={r['n']:6d} WR={r['wr_ex_tie']*100:5.2f}% tie={r['tie_rate']*100:4.1f}% | "
            f"EVref={r['ev_refund']*100:+6.2f}% (t={r['t_refund']:+5.2f}) EVlt={r['ev_lose_tie']*100:+6.2f}% "
            f"pen={r['ev_pen025_refund']*100 if r['ev_pen025_refund'] is not None else 0:+6.2f}% | "
            f"ev/od={r['ev_even_m']*100 if r['ev_even_m'] is not None else 0:+5.2f}/{r['ev_odd_m']*100 if r['ev_odd_m'] is not None else 0:+5.2f} "
            f"ea/la={r['ev_early']*100 if r['ev_early'] is not None else 0:+5.2f}/{r['ev_late']*100 if r['ev_late'] is not None else 0:+5.2f}",
            flush=True,
        )
    print(f"\nSaved -> {OUT_JSON} ({OUT_JSON.stat().st_size} B)", flush=True)


if __name__ == "__main__":
    main()
