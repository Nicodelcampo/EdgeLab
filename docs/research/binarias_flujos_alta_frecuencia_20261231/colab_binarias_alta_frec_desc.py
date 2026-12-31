#!/usr/bin/env python3
"""Colab CPU/T4 — Priority 3: High-frequency institutional FX binaries (>= 4 ops/mo) on real ticks/s1.

STRICTLY A5 DESC ONLY (< 2026-09-30T22:00:00Z); ZERO REP, ZERO HOLDOUT, ZERO >= 2026-10-01.
Implements docs/research/binarias_flujos_alta_frecuencia_20261231/IDEAS.md:
  - M1_GOTOBI_CRUCES_TICKS: Tokio 00:55:00 UTC SHORT on USDJPY, EURJPY, GBPJPY (Gotobi vs NO-Gotobi).
  - M2_WMR_DAILY_PREFIX_REVERSAL_TICKS: WMR 16:00 UK FADE_PREFIX when |ret 15:45->15:59:55| > rolling_60d_p75 (causal shift(1))
    on EURUSD, GBPUSD, EURGBP, GBPJPY, USDJPY (vs <= p75 & placebo 14:00 UK).
  - M3_NY10_OPTION_CUT_TICKS: DTCC 10:00 NY FADE and CONT when |ret 09:30->09:59:55| > rolling_60d_p75 (causal shift(1))
    on EURUSD, GBPUSD, EURGBP, USDJPY, GBPJPY (vs placebo 11:00 NY).
  - Day-clustered max_null (10,000 sign-flip permutations) across primary cells.
"""
from __future__ import annotations

import gc
import hashlib
import json
import math
import shutil
import subprocess
import time
import zipfile
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

OUT_JSON = Path("/content/binarias_alta_frec_desc.json")
DATA_DIR = Path("/content/binhf_data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

HOLDOUT_UTC_NS = int(pd.Timestamp("2026-09-30T22:00:00Z").value)
LDN_TZ = ZoneInfo("Europe/London")
NY_TZ = ZoneInfo("America/New_York")
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

# Conservative FX prop cost tiers from config/costos/forex_props_costos.json (estimado: true)
PROP_COMM_5USD_BPS = 0.45
PROP_CONS_RT_BPS = {
    "EURUSD": 1.2,
    "GBPUSD": 1.6,
    "USDJPY": 1.2,
    "EURGBP": 1.6,
    "EURJPY": 2.4,
    "GBPJPY": 2.4,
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
    if ymd >= 20261001 or y < 2016:
        return False
    return a5_meses(y)[m] == "DESC"


def gotobi_dates(y_start: int = 2016, y_end: int = 2026) -> set[int]:
    out: set[int] = set()
    for y in range(y_start, y_end + 1):
        for m in range(1, 13):
            for d in (5, 10, 15, 20, 25, 30):
                try:
                    dt = date(y, m, d)
                except ValueError:
                    # Feb 30 -> last day of Feb
                    nxt = date(y + (m == 12), 1 if m == 12 else m + 1, 1)
                    dt = nxt - timedelta(days=1)
                while dt.weekday() >= 5:
                    dt -= timedelta(days=1)
                out.add(dt.year * 10000 + dt.month * 100 + dt.day)
    return out


GOTOBI_SET = gotobi_dates()


def tz_offset_sec(ymd: int, tz: ZoneInfo) -> int:
    """UTC offset in seconds for noon UTC on date ymd in given tz (exact for BST/GMT/EDT/EST)."""
    ts = pd.Timestamp(ymd // 10000, (ymd // 100) % 100, ymd % 100, 12, 0, tz="UTC").tz_convert(tz)
    return int(ts.utcoffset().total_seconds())


def one_sided_p(t_val: float) -> float:
    return 0.5 * math.erfc(t_val / math.sqrt(2.0))


def dl_dataset_unzip(slug: str, dest: Path) -> Path:
    dest.mkdir(parents=True, exist_ok=True)
    print(f"  DL {slug} -> {dest.name}", flush=True)
    for attempt in range(3):
        r = subprocess.run(
            ["kaggle", "datasets", "download", "-d", slug, "-p", str(dest), "--unzip", "--force"],
            capture_output=True, text=True,
        )
        if r.returncode == 0:
            return dest
        time.sleep(6 * (attempt + 1))
    raise RuntimeError(f"Failed download {slug}: {r.stdout[-300:]} {r.stderr[-300:]}")


def ingest_parquet_to_store(fp: Path, store_tok: dict[int, tuple], store_pm: dict[int, tuple], max_staleness_s: int = 120) -> int:
    """Reads a parquet (ticks or s1), filters strictly to DESC A5 & UTC windows, stores compact 1s last-quote arrays."""
    import pyarrow.parquet as pq
    pf = pq.ParquetFile(fp)
    names = {c.lower(): c for c in pf.schema_arrow.names}
    tcol = names.get("time_utc_ns") or names.get("ts_utc_ns") or names.get("time") or names.get("timestamp")
    bcol = names.get("bid")
    acol = names.get("ask")
    if not (tcol and bcol and acol):
        print(f"    [SKIP] {fp.name} cols={pf.schema_arrow.names}", flush=True)
        return 0
    kept_days = 0
    tmp_tok: dict[int, list] = defaultdict(list)
    tmp_pm: dict[int, list] = defaultdict(list)
    for rg in range(pf.num_row_groups):
        tbl = pf.read_row_group(rg, columns=[tcol, bcol, acol])
        ts_arr = tbl.column(tcol).to_numpy(zero_copy_only=False)
        if np.issubdtype(ts_arr.dtype, np.datetime64):
            ts = ts_arr.astype("datetime64[ns]").astype(np.int64)
        else:
            ts = ts_arr.astype(np.int64)
            # If stored in milliseconds or seconds, upscale to ns
            if len(ts) and ts[0] < 10_000_000_000:
                ts = ts * 1_000_000_000
            elif len(ts) and ts[0] < 10_000_000_000_000:
                ts = ts * 1_000_000
        bid = tbl.column(bcol).to_numpy(zero_copy_only=False).astype(np.float64)
        ask = tbl.column(acol).to_numpy(zero_copy_only=False).astype(np.float64)
        m = (ts < HOLDOUT_UTC_NS) & (bid > 0) & (ask >= bid) & np.isfinite(bid) & np.isfinite(ask)
        if not m.any():
            continue
        ts, bid, ask = ts[m], bid[m], ask[m]
        sec = ts // 1_000_000_000
        day_i = sec // 86400
        sod = (sec % 86400).astype(np.int32)
        # Window 1: Tokio 00:48..01:32 UTC; Window 2: 12:40..17:45 UTC (covers LDN 14:00 & 16:00 + NY 10:00 & 11:00)
        mw_tok = (sod >= 48 * 60) & (sod <= 92 * 60)
        mw_pm = (sod >= 12 * 3600 + 40 * 60) & (sod <= 17 * 3600 + 45 * 60)
        for mw, bucket_dict in ((mw_tok, tmp_tok), (mw_pm, tmp_pm)):
            if not mw.any():
                continue
            d_sub, s_sub, b_sub, a_sub = day_i[mw], sod[mw], bid[mw], ask[mw]
            for di in np.unique(d_sub):
                dt_d = pd.Timestamp(int(di) * 86400, unit="s", tz="UTC")
                if dt_d.dayofweek >= 5:
                    continue
                ymd = dt_d.year * 10000 + dt_d.month * 100 + dt_d.day
                if not is_desc_ymd(ymd):
                    continue
                md = d_sub == di
                bucket_dict[ymd].append((s_sub[md], b_sub[md], a_sub[md]))
    for src, dst in ((tmp_tok, store_tok), (tmp_pm, store_pm)):
        for ymd, chunks in src.items():
            s = np.concatenate([c[0] for c in chunks])
            b = np.concatenate([c[1] for c in chunks])
            a = np.concatenate([c[2] for c in chunks])
            # Keep last quote per second (stable sort by second, then take last index per unique second)
            order = np.argsort(s, kind="mergesort")
            s, b, a = s[order], b[order], a[order]
            # Keep last occurrence of each second
            last = np.empty(len(s), dtype=bool)
            last[:-1] = s[:-1] != s[1:]
            last[-1] = True
            s, b, a = s[last], b[last], a[last]
            if ymd in dst:
                ps, pb, pa = dst[ymd]
                s = np.concatenate([ps, s])
                b = np.concatenate([pb, b])
                a = np.concatenate([pa, a])
                o2 = np.argsort(s, kind="mergesort")
                s, b, a = s[o2], b[o2], a[o2]
                l2 = np.empty(len(s), dtype=bool)
                l2[:-1] = s[:-1] != s[1:]
                l2[-1] = True
                s, b, a = s[l2], b[l2], a[l2]
            dst[ymd] = (s.astype(np.int32), b.astype(np.float64), a.astype(np.float64))
            kept_days += 1
    return kept_days


def quote_at_or_before(day_tup: tuple[np.ndarray, np.ndarray, np.ndarray], target_sod: int, max_stale: int = 120):
    s, b, a = day_tup
    i = int(np.searchsorted(s, target_sod, side="right")) - 1
    if i < 0 or (target_sod - int(s[i])) > max_stale:
        return None
    return float(b[i]), float(a[i])


def pick_files_for_sym(root: Path, sym: str) -> list[Path]:
    all_p = sorted(root.rglob("*.parquet"))
    sym_l = sym.lower()
    sym_p = [p for p in all_p if sym_l in p.name.lower() or sym_l in str(p.parent).lower()]
    if not sym_p:
        return []
    # Prefer s1 files if they cover the dataset cleanly
    s1_p = [p for p in sym_p if "s1_" in p.name.lower() or p.name.lower().startswith("s1")]
    if s1_p:
        return s1_p
    return sym_p


def load_symbol_stores(sym: str) -> tuple[dict, dict]:
    """Loads compact DESC 1s stores (tok, pm) for a single symbol and frees disk immediately."""
    store_tok: dict[int, tuple] = {}
    store_pm: dict[int, tuple] = {}
    t0 = time.time()

    sources = {
        "EURUSD": [
            ("nicolasbuttaro/edgelab-forex-s1-20261230", "EURUSD"),
            ("nicolasbuttaro/edgelab-dukascopy-6e-eurusd", "EURUSD"),
        ],
        "GBPUSD": [
            ("nicolasbuttaro/edgelab-forex-s1-20261230", "GBPUSD"),
            ("nicolasbuttaro/edgelab-dukascopy-6b-gbpusd", "GBPUSD"),
        ],
        "USDJPY": [
            ("nicolasbuttaro/edgelab-dukascopy-usdjpy-2016-2022", "USDJPY"),
            ("nicolasbuttaro/edgelab-dukascopy-6j-usdjpy", "USDJPY"),
        ],
        "EURGBP": [
            ("nicolasbuttaro/edgelab-forex-eurgbp-ticks-2326-20261231", "EURGBP"),
        ],
        "EURJPY": [
            ("nicolasbuttaro/edgelab-forex-eurjpy-ticks-2326-20261231", "EURJPY"),
        ],
        "GBPJPY": [
            ("nicolasbuttaro/edgelab-forex-gbpjpy-ticks-2326-20261231", "GBPJPY"),
        ],
    }[sym]

    # Cache shared s1 zip if already extracted
    for slug, key in sources:
        is_shared_s1 = slug.endswith("edgelab-forex-s1-20261230")
        dest = DATA_DIR / ("shared_s1" if is_shared_s1 else slug.split("/")[-1])
        if not (dest.exists() and any(dest.rglob("*.parquet"))):
            dl_dataset_unzip(slug, dest)
        files = pick_files_for_sym(dest, key)
        print(f"  [{sym}] {slug}: {len(files)} parquet(s)", flush=True)
        for fp in files:
            ingest_parquet_to_store(fp, store_tok, store_pm)
        if not is_shared_s1:
            shutil.rmtree(dest, ignore_errors=True)
        gc.collect()
    print(f"  [{sym}] READY in {time.time()-t0:.1f}s: tok_days={len(store_tok)}, pm_days={len(store_pm)}", flush=True)
    return store_tok, store_pm


def trade_metrics(trades: list[dict], sym_cons: str | None = None) -> dict:
    if not trades:
        return {"n": 0}
    n = len(trades)
    wins = sum(1 for t in trades if t["win"] == 1)
    losses = sum(1 for t in trades if t["win"] == -1)
    ties = sum(1 for t in trades if t["win"] == 0)
    ev80 = np.array([80.0 if t["win"] == 1 else (-100.0 if t["win"] == -1 else 0.0) for t in trades])
    ev85 = np.array([85.0 if t["win"] == 1 else (-100.0 if t["win"] == -1 else 0.0) for t in trades])
    ev90 = np.array([90.0 if t["win"] == 1 else (-100.0 if t["win"] == -1 else 0.0) for t in trades])
    ev90_lt = np.array([90.0 if t["win"] == 1 else -100.0 for t in trades])
    raw = np.array([t["raw_bps"] for t in trades])
    c5 = raw - PROP_COMM_5USD_BPS
    cons = np.array([t["cons_bps"] for t in trades])
    spr_in = float(np.mean([t["spr_in_bps"] for t in trades]))
    spr_out = float(np.mean([t["spr_out_bps"] for t in trades]))

    def tstat(x: np.ndarray) -> float:
        if len(x) < 3:
            return 0.0
        s = float(np.std(x, ddof=1))
        return float(np.mean(x) / (s / math.sqrt(len(x)))) if s > 0 else 0.0

    # Day-clustered t-stat for ev90 & raw
    by_day_ev90: dict[int, list[float]] = defaultdict(list)
    by_day_ev80: dict[int, list[float]] = defaultdict(list)
    by_day_raw: dict[int, list[float]] = defaultdict(list)
    by_day_c5: dict[int, list[float]] = defaultdict(list)
    by_day_cons: dict[int, list[float]] = defaultdict(list)
    for t, e8, e9, rw, cc5, ccs in zip(trades, ev80, ev90, raw, c5, cons):
        d = t["ymd"]
        by_day_ev80[d].append(float(e8))
        by_day_ev90[d].append(float(e9))
        by_day_raw[d].append(float(rw))
        by_day_c5[d].append(float(cc5))
        by_day_cons[d].append(float(ccs))

    d_ev80 = np.array([np.mean(v) for v in by_day_ev80.values()])
    d_ev90 = np.array([np.mean(v) for v in by_day_ev90.values()])
    d_raw = np.array([np.mean(v) for v in by_day_raw.values()])
    d_c5 = np.array([np.mean(v) for v in by_day_c5.values()])
    d_cons = np.array([np.mean(v) for v in by_day_cons.values()])

    # Estimate calendar ops/month (DESC covers 7/12 months per year)
    ym_set = {t["ymd"] // 100 for t in trades}
    n_desc_months = max(1, len({(y // 100, y % 100) for y in ym_set}))
    # Better: compute span in years * 7
    y_min = min(t["ymd"] // 10000 for t in trades)
    y_max = max(t["ymd"] // 10000 for t in trades)
    est_desc_months = max(1.0, (y_max - y_min + 1) * 7.0 - (2.0 if y_max == 2026 else 0.0))
    n_days = len(by_day_ev90)
    t_e80 = tstat(ev80)
    t_e90 = tstat(ev90)
    t_cl90 = tstat(d_ev90)
    t_cl80 = tstat(d_ev80)
    return {
        "n": n,
        "n_days": n_days,
        "ops_mes_est": round(n / est_desc_months, 2),
        "dias_mes_est": round(n_days / est_desc_months, 2),
        "wins": wins,
        "losses": losses,
        "ties": ties,
        "wr_pct": round(100.0 * wins / n, 2),
        "tie_pct": round(100.0 * ties / n, 2),
        "ev80_refund": round(float(np.mean(ev80)), 2),
        "ev85_refund": round(float(np.mean(ev85)), 2),
        "ev90_refund": round(float(np.mean(ev90)), 2),
        "ev90_lose_tie": round(float(np.mean(ev90_lt)), 2),
        "t_ev80": round(t_e80, 3),
        "t_cl_ev80": round(t_cl80, 3),
        "t_ev90": round(t_e90, 3),
        "t_cl_ev90": round(t_cl90, 3),
        "p_cl_ev90": round(one_sided_p(t_cl90), 5),
        "raw_bps": round(float(np.mean(raw)), 3),
        "t_cl_raw": round(tstat(d_raw), 3),
        "prop_5usd_bps": round(float(np.mean(c5)), 3),
        "t_cl_5usd": round(tstat(d_c5), 3),
        "prop_cons_bps": round(float(np.mean(cons)), 3),
        "t_cl_cons": round(tstat(d_cons), 3),
        "spr_in_bps": round(spr_in, 3),
        "spr_out_bps": round(spr_out, 3),
        "_day_ev90": {int(d): float(np.mean(v)) for d, v in by_day_ev90.items()},
        "_day_raw": {int(d): float(np.mean(v)) for d, v in by_day_raw.items()},
    }


def eval_trade(sym: str, ymd: int, day_tup: tuple, t_in: int, h_s: int, direction: int) -> dict | None:
    """direction: +1 LONG, -1 SHORT."""
    qin = quote_at_or_before(day_tup, t_in)
    qout = quote_at_or_before(day_tup, t_in + h_s)
    if qin is None or qout is None:
        return None
    bin_in, ask_in = qin
    bin_out, ask_out = qout
    mid_in = 0.5 * (bin_in + ask_in)
    mid_out = 0.5 * (bin_out + ask_out)
    spr_in = (ask_in - bin_in) / mid_in * 1e4
    spr_out = (ask_out - bin_out) / mid_out * 1e4
    if mid_out > mid_in:
        sgn = 1
    elif mid_out < mid_in:
        sgn = -1
    else:
        sgn = 0
    win = 0 if sgn == 0 else (1 if sgn == direction else -1)
    if direction == 1:
        raw_bps = (bin_out / ask_in - 1.0) * 1e4
        mid_bps = (mid_out / mid_in - 1.0) * 1e4
    else:
        raw_bps = (1.0 - ask_out / bin_in) * 1e4
        mid_bps = (1.0 - mid_out / mid_in) * 1e4
    cons_bps = mid_bps - PROP_CONS_RT_BPS[sym]
    return {
        "ymd": ymd,
        "sym": sym,
        "win": win,
        "raw_bps": raw_bps,
        "cons_bps": cons_bps,
        "spr_in_bps": spr_in,
        "spr_out_bps": spr_out,
    }


def causal_prefix_flags(day_store: dict[int, tuple], tz: ZoneInfo, pre_start_s: int, pre_end_s: int, lookback: int = 60, q: float = 0.75):
    """Strictly causal rolling quantile on |mid(pre_end) / mid(pre_start) - 1| using shift(1) (only prior days)."""
    ymds = sorted(day_store.keys())
    hist_abs: list[float] = []
    out: dict[int, tuple[int, bool]] = {}
    for ymd in ymds:
        off = tz_offset_sec(ymd, tz)
        q1 = quote_at_or_before(day_store[ymd], pre_start_s - off)
        q2 = quote_at_or_before(day_store[ymd], pre_end_s - off)
        if q1 is None or q2 is None:
            continue
        m1 = 0.5 * (q1[0] + q1[1])
        m2 = 0.5 * (q2[0] + q2[1])
        ret = m2 / m1 - 1.0
        abs_ret = abs(ret)
        if len(hist_abs) >= 20:
            win = hist_abs[-lookback:]
            thr = float(np.quantile(win, q))
            strong = abs_ret > thr
            sgn = 1 if ret > 0 else (-1 if ret < 0 else 0)
            if sgn != 0:
                out[ymd] = (sgn, strong)
        hist_abs.append(abs_ret)
    return out


def compute_max_null(primary_cells: dict[str, dict], n_perms: int = 10_000, seed: int = 20261231) -> dict:
    """Day-clustered sign-flip max_null across primary cells (preserves cross-pair correlation on same date)."""
    keys = [k for k, v in primary_cells.items() if v.get("n_days", 0) >= 20 and "_day_ev90" in v]
    if not keys:
        return {"n_cells": 0}
    all_days = sorted({d for k in keys for d in primary_cells[k]["_day_ev90"]})
    d_idx = {d: i for i, d in enumerate(all_days)}
    D = len(all_days)
    K = len(keys)
    M = np.zeros((D, K), dtype=np.float64)
    present = np.zeros((D, K), dtype=np.float64)
    obs_t = np.zeros(K, dtype=np.float64)
    for j, k in enumerate(keys):
        dm = primary_cells[k]["_day_ev90"]
        for d, val in dm.items():
            M[d_idx[d], j] = val
            present[d_idx[d], j] = 1.0
        obs_t[j] = float(primary_cells[k]["t_cl_ev90"])
    cnt = present.sum(axis=0)
    sum_sq = (M ** 2).sum(axis=0)

    rng = np.random.default_rng(seed)
    max_z = np.empty(n_perms, dtype=np.float64)
    batch = 500
    for start in range(0, n_perms, batch):
        b = min(batch, n_perms - start)
        signs = rng.choice([-1.0, 1.0], size=(b, D))
        # (b, K) sums
        S = signs @ M
        mean = S / cnt
        var = np.maximum((sum_sq - cnt * mean ** 2) / np.maximum(cnt - 1.0, 1.0), 1e-12)
        tmat = mean / np.sqrt(var / cnt)
        max_z[start:start + b] = tmat.max(axis=1)

    q95 = float(np.quantile(max_z, 0.95))
    q99 = float(np.quantile(max_z, 0.99))
    survivors = []
    p_by_cell = {}
    for j, k in enumerate(keys):
        p_mx = float((1 + np.sum(max_z >= obs_t[j])) / (n_perms + 1))
        p_by_cell[k] = round(p_mx, 5)
        if obs_t[j] > q95:
            survivors.append({"cell": k, "t_cl_ev90": round(obs_t[j], 3), "p_max_null": round(p_mx, 5)})
    return {
        "n_cells": K,
        "n_days_union": D,
        "n_perms": n_perms,
        "mean_max": round(float(max_z.mean()), 3),
        "q95_max_null": round(q95, 3),
        "q99_max_null": round(q99, 3),
        "survivors_gt_q95": sorted(survivors, key=lambda x: -x["t_cl_ev90"]),
        "p_max_null_by_cell": p_by_cell,
    }


def strip_private(d: dict) -> dict:
    return {k: v for k, v in d.items() if not k.startswith("_")}


def main() -> None:
    t_start = time.time()
    print("=== PRIORITY 3: HIGH-FREQUENCY INSTITUTIONAL FX BINARIES (DESC ONLY) ===", flush=True)
    syms = ["USDJPY", "EURJPY", "GBPJPY", "EURUSD", "GBPUSD", "EURGBP"]
    stores_tok: dict[str, dict] = {}
    stores_pm: dict[str, dict] = {}
    for sym in syms:
        tok, pm = load_symbol_stores(sym)
        if sym in ("USDJPY", "EURJPY", "GBPJPY"):
            stores_tok[sym] = tok
        if sym in ("EURUSD", "GBPUSD", "EURGBP", "GBPJPY", "USDJPY"):
            stores_pm[sym] = pm
    # Free shared_s1 folder immediately
    shutil.rmtree(DATA_DIR / "shared_s1", ignore_errors=True)

    primary_raw: dict[str, dict] = {}
    controls_raw: dict[str, dict] = {}

    # ---------------------------------------------------------
    # M1_GOTOBI_CRUCES_TICKS: Tokio 00:55:00 UTC SHORT
    # ---------------------------------------------------------
    print("\n--- M1_GOTOBI_CRUCES_TICKS ---", flush=True)
    for lat in (1, 5, 60):
        for h_s in (300, 900, 1800):
            basket_g, basket_ng = [], []
            for sym in ("USDJPY", "EURJPY", "GBPJPY"):
                tr_g, tr_ng = [], []
                for ymd, dtup in stores_tok[sym].items():
                    tr = eval_trade(sym, ymd, dtup, 55 * 60 + lat, h_s, -1)
                    if tr is None:
                        continue
                    if ymd in GOTOBI_SET:
                        tr_g.append(tr)
                        basket_g.append(tr)
                    else:
                        tr_ng.append(tr)
                        basket_ng.append(tr)
                primary_raw[f"M1_GOTOBI_{sym}_L{lat}_H{h_s}"] = trade_metrics(tr_g)
                controls_raw[f"M1_NOGOTOBI_{sym}_L{lat}_H{h_s}"] = trade_metrics(tr_ng)
            primary_raw[f"M1_GOTOBI_BASKET_L{lat}_H{h_s}"] = trade_metrics(basket_g)
            controls_raw[f"M1_NOGOTOBI_BASKET_L{lat}_H{h_s}"] = trade_metrics(basket_ng)

    # ---------------------------------------------------------
    # M2_WMR_DAILY_PREFIX_REVERSAL_TICKS: WMR 16:00 UK FADE_PREFIX (|ret 15:45->15:59:55| > p75)
    # ---------------------------------------------------------
    print("--- M2_WMR_DAILY_PREFIX_REVERSAL_TICKS ---", flush=True)
    m2_syms = ("EURUSD", "GBPUSD", "EURGBP", "GBPJPY", "USDJPY")
    wmr_flags = {s: causal_prefix_flags(stores_pm[s], LDN_TZ, 15 * 3600 + 45 * 60, 15 * 3600 + 59 * 60 + 55) for s in m2_syms}
    plc14_flags = {s: causal_prefix_flags(stores_pm[s], LDN_TZ, 13 * 3600 + 45 * 60, 13 * 3600 + 59 * 60 + 55) for s in m2_syms}
    for lat in (5, 60):
        for h_s in (300, 900, 1800):
            bsk_s, bsk_w, bsk_p = [], [], []
            for sym in m2_syms:
                tr_s, tr_w, tr_p = [], [], []
                for ymd, (sgn, strong) in wmr_flags[sym].items():
                    off = tz_offset_sec(ymd, LDN_TZ)
                    tr = eval_trade(sym, ymd, stores_pm[sym][ymd], 16 * 3600 + lat - off, h_s, -sgn)
                    if tr is None:
                        continue
                    if strong:
                        tr_s.append(tr)
                        bsk_s.append(tr)
                    else:
                        tr_w.append(tr)
                        bsk_w.append(tr)
                for ymd, (sgn, strong) in plc14_flags[sym].items():
                    if not strong:
                        continue
                    off = tz_offset_sec(ymd, LDN_TZ)
                    tr = eval_trade(sym, ymd, stores_pm[sym][ymd], 14 * 3600 + lat - off, h_s, -sgn)
                    if tr is not None:
                        tr_p.append(tr)
                        bsk_p.append(tr)
                primary_raw[f"M2_WMR_FADE_{sym}_L{lat}_H{h_s}"] = trade_metrics(tr_s)
                controls_raw[f"M2_WMR_WEAK_{sym}_L{lat}_H{h_s}"] = trade_metrics(tr_w)
                controls_raw[f"M2_PLC14UK_{sym}_L{lat}_H{h_s}"] = trade_metrics(tr_p)
            primary_raw[f"M2_WMR_FADE_BASKET_L{lat}_H{h_s}"] = trade_metrics(bsk_s)
            controls_raw[f"M2_WMR_WEAK_BASKET_L{lat}_H{h_s}"] = trade_metrics(bsk_w)
            controls_raw[f"M2_PLC14UK_BASKET_L{lat}_H{h_s}"] = trade_metrics(bsk_p)

    # ---------------------------------------------------------
    # M3_NY10_OPTION_CUT_TICKS: DTCC 10:00 NY FADE & CONT (|ret 09:30->09:59:55| > p75)
    # ---------------------------------------------------------
    print("--- M3_NY10_OPTION_CUT_TICKS ---", flush=True)
    m3_syms = ("EURUSD", "GBPUSD", "EURGBP", "USDJPY", "GBPJPY")
    ny10_flags = {s: causal_prefix_flags(stores_pm[s], NY_TZ, 9 * 3600 + 30 * 60, 9 * 3600 + 59 * 60 + 55) for s in m3_syms}
    plc11_flags = {s: causal_prefix_flags(stores_pm[s], NY_TZ, 10 * 3600 + 30 * 60, 10 * 3600 + 59 * 60 + 55) for s in m3_syms}
    for lat in (5, 60):
        for h_s in (300, 900, 1800):
            for mode, mult in (("FADE", -1), ("CONT", 1)):
                bsk_m, bsk_p = [], []
                for sym in m3_syms:
                    tr_m, tr_p = [], []
                    for ymd, (sgn, strong) in ny10_flags[sym].items():
                        if not strong:
                            continue
                        off = tz_offset_sec(ymd, NY_TZ)
                        tr = eval_trade(sym, ymd, stores_pm[sym][ymd], 10 * 3600 + lat - off, h_s, mult * sgn)
                        if tr is not None:
                            tr_m.append(tr)
                            bsk_m.append(tr)
                    for ymd, (sgn, strong) in plc11_flags[sym].items():
                        if not strong:
                            continue
                        off = tz_offset_sec(ymd, NY_TZ)
                        tr = eval_trade(sym, ymd, stores_pm[sym][ymd], 11 * 3600 + lat - off, h_s, mult * sgn)
                        if tr is not None:
                            tr_p.append(tr)
                            bsk_p.append(tr)
                    primary_raw[f"M3_NY10_{mode}_{sym}_L{lat}_H{h_s}"] = trade_metrics(tr_m)
                    controls_raw[f"M3_PLC11NY_{mode}_{sym}_L{lat}_H{h_s}"] = trade_metrics(tr_p)
                primary_raw[f"M3_NY10_{mode}_BASKET_L{lat}_H{h_s}"] = trade_metrics(bsk_m)
                controls_raw[f"M3_PLC11NY_{mode}_BASKET_L{lat}_H{h_s}"] = trade_metrics(bsk_p)

    print("\n--- MAX_NULL 10,000 day-clustered sign-flip permutations ---", flush=True)
    max_null = compute_max_null(primary_raw, n_perms=10_000)
    print("  MAX_NULL:", json.dumps({k: v for k, v in max_null.items() if k != "p_max_null_by_cell"}), flush=True)

    # Top 15 positive primary cells by t_cl_ev90
    top_pos = sorted(
        [(k, strip_private(v)) for k, v in primary_raw.items() if v.get("n", 0) > 0],
        key=lambda kv: -kv[1]["t_cl_ev90"],
    )[:20]

    out = {
        "generado_utc": pd.Timestamp.utcnow().isoformat(),
        "particion": "SOLO DESC A5 (< 2026-09-30T22:00:00Z); CERO REP, CERO HOLDOUT, CERO >= 2026-10-01",
        "elapsed_s": round(time.time() - t_start, 1),
        "days_loaded": {
            "tok": {s: len(stores_tok[s]) for s in stores_tok},
            "pm": {s: len(stores_pm[s]) for s in stores_pm},
        },
        "max_null_10k_day_clustered": max_null,
        "top_20_primarios_por_t_cl_ev90": [{"cell": k, **v} for k, v in top_pos],
        "primarios": {k: strip_private(v) for k, v in primary_raw.items()},
        "controles": {k: strip_private(v) for k, v in controls_raw.items()},
    }
    OUT_JSON.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[SAVED] {OUT_JSON} ({OUT_JSON.stat().st_size} B) in {out['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
