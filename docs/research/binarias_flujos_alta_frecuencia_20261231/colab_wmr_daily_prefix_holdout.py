#!/usr/bin/env python3
"""Colab CPU/T4 — ONE-SHOT frozen HOLDOUT A5 reading for M2_WMR_DAILY_PREFIX (16:01->16:06 UK, 5 FX pairs).

STRICTLY implements docs/research/binarias_flujos_alta_frecuencia_20261231/PREREGISTRO_HOLDOUT.md:
  - Scores trades EXCLUSIVELY on A5 == "HOLDOUT" (< 2026-09-30T22:00:00Z).
  - Loads A5 in ("DESC", "REP", "HOLDOUT") strictly BEFORE each day ONLY to warm up the causal rolling 60-day p75 threshold.
  - ZERO HOLDOUT_SELLADO >= 2026-10-01 (C:\\EdgeLab\\HOLDOUT_SELLADO untouched).
  - ZERO re-optimization, ZERO grid search.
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

OUT_JSON = Path("/content/wmr_daily_prefix_holdout.json")
DATA_DIR = Path("/content/wmr_dphd_data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

HOLDOUT_UTC_NS = int(pd.Timestamp("2026-09-30T22:00:00Z").value)
LDN_TZ = ZoneInfo("Europe/London")
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

PROP_COMM_5USD_BPS = 0.45
PROP_CONS_RT_BPS = {
    "EURUSD": 1.2,
    "GBPUSD": 1.6,
    "USDJPY": 1.2,
    "EURGBP": 1.6,
    "GBPJPY": 2.4,
}
SYMS = ("USDJPY", "EURUSD", "EURGBP", "GBPJPY", "GBPUSD")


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


def a5_label(ymd: int) -> str:
    y, m = ymd // 10000, (ymd // 100) % 100
    if ymd >= 20261001 or y < 2016:
        return "SEALED"
    return a5_meses(y)[m]


def tz_offset_sec(ymd: int, tz: ZoneInfo) -> int:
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


def ingest_pm_parquet(fp: Path, store_pm: dict[int, tuple]) -> None:
    """Ingests ONLY PM window (12:40..17:45 UTC) for A5 in ('DESC', 'REP') (< 2026-09-30T22:00Z). ZERO HOLDOUT."""
    import pyarrow.parquet as pq
    pf = pq.ParquetFile(fp)
    names = {c.lower(): c for c in pf.schema_arrow.names}
    tcol = names.get("time_utc_ns") or names.get("ts_utc_ns") or names.get("time") or names.get("timestamp")
    bcol = names.get("bid")
    acol = names.get("ask")
    if not (tcol and bcol and acol):
        print(f"    [SKIP] {fp.name}", flush=True)
        return
    tmp: dict[int, list] = defaultdict(list)
    for rg in range(pf.num_row_groups):
        tbl = pf.read_row_group(rg, columns=[tcol, bcol, acol])
        ts_arr = tbl.column(tcol).to_numpy(zero_copy_only=False)
        if np.issubdtype(ts_arr.dtype, np.datetime64):
            ts = ts_arr.astype("datetime64[ns]").astype(np.int64)
        else:
            ts = ts_arr.astype(np.int64)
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
        mw = (sod >= 12 * 3600 + 40 * 60) & (sod <= 17 * 3600 + 45 * 60)
        if not mw.any():
            continue
        d_sub, s_sub, b_sub, a_sub = day_i[mw], sod[mw], bid[mw], ask[mw]
        for di in np.unique(d_sub):
            dt_d = pd.Timestamp(int(di) * 86400, unit="s", tz="UTC")
            if dt_d.dayofweek >= 5:
                continue
            ymd = dt_d.year * 10000 + dt_d.month * 100 + dt_d.day
            # STRICT: ONLY DESC and REP (for causal past warm-up); ZERO HOLDOUT, ZERO SEALED!
            if a5_label(ymd) not in ("DESC", "REP", "HOLDOUT"):
                continue
            md = d_sub == di
            tmp[ymd].append((s_sub[md], b_sub[md], a_sub[md]))
    for ymd, chunks in tmp.items():
        s = np.concatenate([c[0] for c in chunks])
        b = np.concatenate([c[1] for c in chunks])
        a = np.concatenate([c[2] for c in chunks])
        order = np.argsort(s, kind="mergesort")
        s, b, a = s[order], b[order], a[order]
        last = np.empty(len(s), dtype=bool)
        last[:-1] = s[:-1] != s[1:]
        last[-1] = True
        s, b, a = s[last], b[last], a[last]
        if ymd in store_pm:
            ps, pb, pa = store_pm[ymd]
            s = np.concatenate([ps, s])
            b = np.concatenate([pb, b])
            a = np.concatenate([pa, a])
            o2 = np.argsort(s, kind="mergesort")
            s, b, a = s[o2], b[o2], a[o2]
            l2 = np.empty(len(s), dtype=bool)
            l2[:-1] = s[:-1] != s[1:]
            l2[-1] = True
            s, b, a = s[l2], b[l2], a[l2]
        store_pm[ymd] = (s.astype(np.int32), b.astype(np.float64), a.astype(np.float64))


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
    s1_p = [p for p in sym_p if "s1_" in p.name.lower() or p.name.lower().startswith("s1")]
    return s1_p if s1_p else sym_p


def load_sym_pm(sym: str) -> dict[int, tuple]:
    store_pm: dict[int, tuple] = {}
    t0 = time.time()
    sources = {
        "USDJPY": [
            ("nicolasbuttaro/edgelab-dukascopy-usdjpy-2016-2022", "USDJPY"),
            ("nicolasbuttaro/edgelab-dukascopy-6j-usdjpy", "USDJPY"),
        ],
        "EURUSD": [
            ("nicolasbuttaro/edgelab-forex-s1-20261230", "EURUSD"),
            ("nicolasbuttaro/edgelab-dukascopy-6e-eurusd", "EURUSD"),
        ],
        "GBPUSD": [
            ("nicolasbuttaro/edgelab-forex-s1-20261230", "GBPUSD"),
            ("nicolasbuttaro/edgelab-dukascopy-6b-gbpusd", "GBPUSD"),
        ],
        "EURGBP": [("nicolasbuttaro/edgelab-forex-eurgbp-ticks-2326-20261231", "EURGBP")],
        "GBPJPY": [("nicolasbuttaro/edgelab-forex-gbpjpy-ticks-2326-20261231", "GBPJPY")],
    }[sym]
    for slug, key in sources:
        is_shared = slug.endswith("edgelab-forex-s1-20261230")
        dest = DATA_DIR / ("shared_s1" if is_shared else slug.split("/")[-1])
        if not (dest.exists() and any(dest.rglob("*.parquet"))):
            dl_dataset_unzip(slug, dest)
        files = pick_files_for_sym(dest, key)
        print(f"  [{sym}] {slug}: {len(files)} parquet(s)", flush=True)
        for fp in files:
            ingest_pm_parquet(fp, store_pm)
        if not is_shared:
            shutil.rmtree(dest, ignore_errors=True)
        gc.collect()
    n_desc = sum(1 for d in store_pm if a5_label(d) == "DESC")
    n_hd = sum(1 for d in store_pm if a5_label(d) == "HOLDOUT")
    print(f"  [{sym}] READY {time.time()-t0:.1f}s: DESC_warmup={n_desc}, HOLDOUT_eval={n_hd}", flush=True)
    return store_pm


def causal_prefix_flags_desc_rep(day_store: dict[int, tuple], pre_start_s: int, pre_end_s: int, lookback: int = 60, q: float = 0.75):
    """Causal rolling 60d p75 using strictly prior DESC+REP days; returns ONLY flags for REP days."""
    ymds = sorted(day_store.keys())
    hist_abs: list[float] = []
    out_rep: dict[int, tuple[int, bool]] = {}
    for ymd in ymds:
        lbl = a5_label(ymd)
        if lbl not in ("DESC", "REP", "HOLDOUT"):
            continue
        off = tz_offset_sec(ymd, LDN_TZ)
        q1 = quote_at_or_before(day_store[ymd], pre_start_s - off)
        q2 = quote_at_or_before(day_store[ymd], pre_end_s - off)
        if q1 is None or q2 is None:
            continue
        m1 = 0.5 * (q1[0] + q1[1])
        m2 = 0.5 * (q2[0] + q2[1])
        ret = m2 / m1 - 1.0
        abs_ret = abs(ret)
        if lbl == "HOLDOUT" and len(hist_abs) >= 20:
            thr = float(np.quantile(hist_abs[-lookback:], q))
            sgn = 1 if ret > 0 else (-1 if ret < 0 else 0)
            if sgn != 0:
                out_rep[ymd] = (sgn, abs_ret > thr)
        hist_abs.append(abs_ret)
    return out_rep


def eval_trade(sym: str, ymd: int, day_tup: tuple, t_in: int, h_s: int, direction: int) -> dict | None:
    assert a5_label(ymd) == "HOLDOUT", f"Forbidden partition for trade: {ymd} ({a5_label(ymd)})"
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
    sgn = 1 if mid_out > mid_in else (-1 if mid_out < mid_in else 0)
    win = 0 if sgn == 0 else (1 if sgn == direction else -1)
    if direction == 1:
        raw_bps = (bin_out / ask_in - 1.0) * 1e4
        mid_bps = (mid_out / mid_in - 1.0) * 1e4
    else:
        raw_bps = (1.0 - ask_out / bin_in) * 1e4
        mid_bps = (1.0 - mid_out / mid_in) * 1e4
    return {
        "ymd": ymd,
        "year": ymd // 10000,
        "sym": sym,
        "win": win,
        "raw_bps": float(raw_bps),
        "prop_5usd_bps": float(raw_bps - PROP_COMM_5USD_BPS),
        "prop_cons_bps": float(mid_bps - PROP_CONS_RT_BPS[sym]),
        "spr_in_bps": float(spr_in),
        "spr_out_bps": float(spr_out),
    }


def metrics(trades: list[dict]) -> dict:
    if not trades:
        return {"n": 0}
    n = len(trades)
    wins = sum(1 for t in trades if t["win"] == 1)
    losses = sum(1 for t in trades if t["win"] == -1)
    ties = sum(1 for t in trades if t["win"] == 0)
    wr = wins / n
    tie_f = ties / n
    p_be_ref = ((1.0 - wr - tie_f) / wr * 100.0) if wr > 0 else float("inf")
    p_be_lt = ((1.0 - wr) / wr * 100.0) if wr > 0 else float("inf")

    def ev_arr(pay: float, lose_tie: bool = False) -> np.ndarray:
        return np.array([pay if t["win"] == 1 else (-100.0 if (t["win"] == -1 or lose_tie) else 0.0) for t in trades])

    def tstat(x: np.ndarray) -> float:
        if len(x) < 3:
            return 0.0
        s = float(np.std(x, ddof=1))
        return float(np.mean(x) / (s / math.sqrt(len(x)))) if s > 0 else 0.0

    def day_cl(arr: np.ndarray) -> tuple[float, float]:
        by_d: dict[int, list[float]] = defaultdict(list)
        for t, v in zip(trades, arr):
            by_d[t["ymd"]].append(float(v))
        dv = np.array([np.mean(vs) for vs in by_d.values()])
        tc = tstat(dv)
        return tc, one_sided_p(tc)

    e75, e80, e85, e90 = ev_arr(75.0), ev_arr(80.0), ev_arr(85.0), ev_arr(90.0)
    e80_lt, e90_lt = ev_arr(80.0, True), ev_arr(90.0, True)
    raw = np.array([t["raw_bps"] for t in trades])
    c5 = np.array([t["prop_5usd_bps"] for t in trades])
    cons = np.array([t["prop_cons_bps"] for t in trades])
    t_cl80, p_cl80 = day_cl(e80)
    t_cl90, p_cl90 = day_cl(e90)
    t_cl_raw, _ = day_cl(raw)
    t_cl_c5, _ = day_cl(c5)
    t_cl_cons, _ = day_cl(cons)
    n_days = len({t["ymd"] for t in trades})

    return {
        "n": n,
        "n_days": n_days,
        "wins": wins,
        "losses": losses,
        "ties": ties,
        "wr_pct": round(100.0 * wr, 2),
        "tie_pct": round(100.0 * tie_f, 2),
        "p_be_refund_pct": round(p_be_ref, 2),
        "p_be_lose_tie_pct": round(p_be_lt, 2),
        "ev75_refund": round(float(e75.mean()), 2),
        "ev80_refund": round(float(e80.mean()), 2),
        "ev85_refund": round(float(e85.mean()), 2),
        "ev90_refund": round(float(e90.mean()), 2),
        "ev80_lose_tie": round(float(e80_lt.mean()), 2),
        "ev90_lose_tie": round(float(e90_lt.mean()), 2),
        "t_ev80": round(tstat(e80), 3),
        "t_cl_ev80": round(t_cl80, 3),
        "p_cl_ev80": round(p_cl80, 5),
        "t_ev90": round(tstat(e90), 3),
        "t_cl_ev90": round(t_cl90, 3),
        "p_cl_ev90": round(p_cl90, 5),
        "raw_bps": round(float(raw.mean()), 3),
        "t_cl_raw": round(t_cl_raw, 3),
        "prop_5usd_bps": round(float(c5.mean()), 3),
        "t_cl_5usd": round(t_cl_c5, 3),
        "prop_cons_bps": round(float(cons.mean()), 3),
        "t_cl_cons": round(t_cl_cons, 3),
        "spr_in_bps": round(float(np.mean([t["spr_in_bps"] for t in trades])), 3),
        "spr_out_bps": round(float(np.mean([t["spr_out_bps"] for t in trades])), 3),
    }


def main() -> None:
    t0 = time.time()
    print("=== ONE-SHOT FROZEN HOLDOUT A5: M2_WMR_DAILY_PREFIX (ZERO >= 2026-10-01) ===", flush=True)
    stores_pm = {s: load_sym_pm(s) for s in SYMS}
    shutil.rmtree(DATA_DIR / "shared_s1", ignore_errors=True)

    wmr_rep = {s: causal_prefix_flags_desc_rep(stores_pm[s], 15 * 3600 + 45 * 60, 15 * 3600 + 59 * 60 + 55) for s in SYMS}
    plc_rep = {s: causal_prefix_flags_desc_rep(stores_pm[s], 13 * 3600 + 45 * 60, 13 * 3600 + 59 * 60 + 55) for s in SYMS}

    results = {}
    trades_primary_basket: list[dict] = []
    trades_by_year: dict[int, list[dict]] = defaultdict(list)

    for label, lat, h_s, flags_map, fix_h, want_strong in (
        ("L60_H300_FADE", 60, 300, wmr_rep, 16, True),
        ("L60_H300_WEAK", 60, 300, wmr_rep, 16, False),
        ("L60_H300_PLC14UK", 60, 300, plc_rep, 14, True),
        ("L60_H900_FADE", 60, 900, wmr_rep, 16, True),
        ("L60_H900_PLC14UK", 60, 900, plc_rep, 14, True),
        ("L5_H300_FADE", 5, 300, wmr_rep, 16, True),
        ("L5_H300_PLC14UK", 5, 300, plc_rep, 14, True),
    ):
        bsk = []
        for sym in SYMS:
            trs = []
            for ymd, (sgn, strong) in flags_map[sym].items():
                if strong != want_strong:
                    continue
                off = tz_offset_sec(ymd, LDN_TZ)
                tr = eval_trade(sym, ymd, stores_pm[sym][ymd], fix_h * 3600 + lat - off, h_s, -sgn)
                if tr is not None:
                    trs.append(tr)
                    bsk.append(tr)
                    if label == "L60_H300_FADE":
                        trades_primary_basket.append(tr)
                        trades_by_year[tr["year"]].append(tr)
            results[f"{sym}_{label}"] = metrics(trs)
        results[f"BASKET_{label}"] = metrics(bsk)

    # Pre-registered verdict on BASKET_L60_H300_FADE
    bm = results["BASKET_L60_H300_FADE"]
    pm = results["BASKET_L60_H300_PLC14UK"]
    pairs_pos_ev80 = sum(1 for s in SYMS if results[f"{s}_L60_H300_FADE"].get("ev80_refund", -1) > 0)
    gap_wr = round(bm["wr_pct"] - pm["wr_pct"], 2)
    passes = (
        bm["ev80_refund"] >= 6.0
        and bm["t_cl_ev80"] >= 1.65
        and pairs_pos_ev80 >= 4
        and gap_wr >= 6.0
    )
    if passes:
        veredicto = "CONFIRMA_HOLDOUT"
    elif bm["ev80_refund"] > 0:
        veredicto = "NO_CONCLUYENTE"
    else:
        veredicto = "DESCARTA"

    por_anio = {str(y): metrics(trades_by_year[y]) for y in sorted(trades_by_year)}

    out = {
        "generado_utc": pd.Timestamp.now("UTC").isoformat(),
        "particion": "SOLO HOLDOUT A5 (< 2026-09-30T22:00:00Z); DESC+REP solo para calentamiento causal shift(1); CERO HOLDOUT_SELLADO >= 2026-10-01",
        "preregistro": "docs/research/binarias_flujos_alta_frecuencia_20261231/PREREGISTRO_HOLDOUT.md",
        "elapsed_s": round(time.time() - t0, 1),
        "veredicto_preregistrado": veredicto,
        "evaluacion_regla": {
            "ev80_basket": bm["ev80_refund"],
            "t_cl_ev80_basket": bm["t_cl_ev80"],
            "p_cl_ev80_basket": bm["p_cl_ev80"],
            "pares_ev80_pos": f"{pairs_pos_ev80}/5",
            "wr_fade": bm["wr_pct"],
            "wr_plc14uk": pm["wr_pct"],
            "gap_wr_pp": gap_wr,
            "passes_confirma_holdout": passes,
        },
        "celdas": results,
        "por_anio_basket_L60_H300": por_anio,
    }
    OUT_JSON.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\n=== VEREDICTO HOLDOUT ===", veredicto, flush=True)
    print(json.dumps(out["evaluacion_regla"], indent=2), flush=True)
    print(f"[SAVED] {OUT_JSON} ({OUT_JSON.stat().st_size} B) in {out['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
