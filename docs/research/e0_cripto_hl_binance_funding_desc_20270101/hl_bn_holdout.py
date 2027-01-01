#!/usr/bin/env python3
"""Lectura UNICA congelada HOLDOUT A5 + tramo POST_20260930 (>= 2026-09-30T22:00:00Z .. 2027-01-01).

Hyperliquid vs Binance delta-neutral funding arb (pata real mark_HL - mark_BN) + secundario HL vs Bybit.
- Cache congelado (< 2026-09-30T22:00:00Z): scratch/hl_binance_cache/ (INALTERADO).
- Cola reciente (>= 2026-09-30T00:00:00Z .. hoy): scratch/hl_binance_cache_post0930/ (separado).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

OUT_JSON = Path(__file__).resolve().parent / "RESULTADO_HOLDOUT.json"
CACHE_DIR = Path(
    r"C:\Users\nicoc\.gemini\antigravity\brain\417d395c-1bd7-4157-b782-277352881af1\scratch\hl_binance_cache"
)
TAIL_DIR = Path(
    r"C:\Users\nicoc\.gemini\antigravity\brain\417d395c-1bd7-4157-b782-277352881af1\scratch\hl_binance_cache_post0930"
)
TAIL_DIR.mkdir(parents=True, exist_ok=True)

END_FROZEN_DT = dt.datetime(2026, 9, 30, 22, 0, 0, tzinfo=dt.timezone.utc)
TAIL_START_DT = dt.datetime(2026, 9, 28, 0, 0, 0, tzinfo=dt.timezone.utc)  # overlap for rolling 24h
TAIL_END_DT = dt.datetime(2027, 1, 1, 20, 0, 0, tzinfo=dt.timezone.utc)
TAIL_START_MS = int(TAIL_START_DT.timestamp() * 1000)
TAIL_END_MS = int(TAIL_END_DT.timestamp() * 1000)

HOLDOUT_FIRST_YMD = 20261001
POST_START_TS = pd.Timestamp("2026-09-30T22:00:00Z")

A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

COINS = [
    "BTC", "ETH", "SOL", "XRP", "DOGE", "BNB", "AVAX", "LINK", "ARB", "OP",
    "NEAR", "APT", "ATOM", "UNI", "AAVE", "LTC", "BCH", "DOT", "FIL", "TIA",
    "WIF", "ADA", "TRX",
]
HEADERS_GET = {"User-Agent": "Mozilla/5.0 edgelab-research", "Accept": "application/json"}
HEADERS_POST = {"User-Agent": "Mozilla/5.0 edgelab-research", "Content-Type": "application/json"}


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


def bloque_ymd(ymd: int) -> str:
    if ymd >= HOLDOUT_FIRST_YMD:
        return "POST_0930"
    if ymd < 20240101:
        return "OUT"
    return a5_meses(ymd // 10000)[(ymd // 100) % 100]


def req_json(url: str, body: dict[str, Any] | None = None, retries: int = 4) -> Any:
    last_err: Exception | None = None
    for att in range(retries):
        try:
            if body is None:
                req = urllib.request.Request(url, headers=HEADERS_GET)
            else:
                req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers=HEADERS_POST)
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            last_err = e
            time.sleep(2.5 * (att + 1) if e.code == 429 else 1.2 * (att + 1))
        except Exception as e:
            last_err = e
            time.sleep(1.2 * (att + 1))
    assert last_err is not None
    raise last_err


def fetch_hl_funding_tail(coin: str) -> list[dict[str, Any]]:
    fp = TAIL_DIR / f"hl_{coin}.json"
    if fp.exists():
        return json.loads(fp.read_text(encoding="utf-8"))
    rows: list[dict[str, Any]] = []
    cur = TAIL_START_MS
    while cur < TAIL_END_MS:
        chunk = req_json(
            "https://api.hyperliquid.xyz/info",
            {"type": "fundingHistory", "coin": coin, "startTime": cur, "endTime": TAIL_END_MS},
        )
        if not isinstance(chunk, list) or not chunk:
            break
        rows.extend(chunk)
        last_t = int(chunk[-1]["time"])
        if last_t <= cur or len(chunk) < 490:
            break
        cur = last_t + 1
        time.sleep(0.18)
    fp.write_text(json.dumps(rows), encoding="utf-8")
    return rows


def fetch_hl_candles_tail(coin: str) -> list[dict[str, Any]]:
    fp = TAIL_DIR / f"hl_c8h_{coin}.json"
    if fp.exists():
        return json.loads(fp.read_text(encoding="utf-8"))
    rows = req_json(
        "https://api.hyperliquid.xyz/info",
        {"type": "candleSnapshot", "req": {"coin": coin, "interval": "8h", "startTime": TAIL_START_MS, "endTime": TAIL_END_MS}},
    )
    if not isinstance(rows, list):
        rows = []
    fp.write_text(json.dumps(rows), encoding="utf-8")
    time.sleep(0.15)
    return rows


def fetch_bn_funding_tail(coin: str) -> list[dict[str, Any]]:
    sym = f"{coin}USDT"
    fp = TAIL_DIR / f"bn_{sym}.json"
    if fp.exists():
        return json.loads(fp.read_text(encoding="utf-8"))
    url = f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}&startTime={TAIL_START_MS}&endTime={TAIL_END_MS}&limit=1000"
    rows = req_json(url)
    if not isinstance(rows, list):
        rows = []
    fp.write_text(json.dumps(rows), encoding="utf-8")
    time.sleep(0.08)
    return rows


def fetch_bn_mark_tail(coin: str) -> list[Any]:
    sym = f"{coin}USDT"
    fp = TAIL_DIR / f"bn_m8h_{sym}.json"
    if fp.exists():
        return json.loads(fp.read_text(encoding="utf-8"))
    url = f"https://fapi.binance.com/fapi/v1/markPriceKlines?symbol={sym}&interval=8h&startTime={TAIL_START_MS}&endTime={TAIL_END_MS}&limit=1500"
    rows = req_json(url)
    if not isinstance(rows, list):
        rows = []
    fp.write_text(json.dumps(rows), encoding="utf-8")
    time.sleep(0.08)
    return rows


def fetch_bb_funding_tail(coin: str) -> list[dict[str, Any]]:
    sym = f"{coin}USDT"
    fp = TAIL_DIR / f"bb_{sym}.json"
    if fp.exists():
        return json.loads(fp.read_text(encoding="utf-8"))
    rows: list[dict[str, Any]] = []
    end_cur = TAIL_END_MS
    while end_cur > TAIL_START_MS:
        url = (
            f"https://api.bybit.com/v5/market/funding/history?category=linear"
            f"&symbol={sym}&startTime={TAIL_START_MS}&endTime={end_cur}&limit=200"
        )
        res = req_json(url)
        lst = res.get("result", {}).get("list", []) if isinstance(res, dict) else []
        if not lst:
            break
        rows.extend(lst)
        oldest = min(int(r["fundingRateTimestamp"]) for r in lst)
        if oldest >= end_cur or len(lst) < 195:
            break
        end_cur = oldest - 1
        time.sleep(0.08)
    fp.write_text(json.dumps(rows), encoding="utf-8")
    return rows


def build_panel(coin: str, include_tail: bool) -> pd.DataFrame:
    hl_rows = json.loads((CACHE_DIR / f"hl_{coin}.json").read_text(encoding="utf-8"))
    bn_rows = json.loads((CACHE_DIR / f"bn_{coin}USDT.json").read_text(encoding="utf-8"))
    hlc_rows = json.loads((CACHE_DIR / f"hl_c8h_{coin}.json").read_text(encoding="utf-8"))
    bnm_rows = json.loads((CACHE_DIR / f"bn_m8h_{coin}USDT.json").read_text(encoding="utf-8"))
    bb_fp = CACHE_DIR / f"bb_{coin}USDT.json"
    bb_rows = json.loads(bb_fp.read_text(encoding="utf-8")) if bb_fp.exists() else []

    if include_tail:
        hl_rows = hl_rows + fetch_hl_funding_tail(coin)
        bn_rows = bn_rows + fetch_bn_funding_tail(coin)
        hlc_rows = hlc_rows + fetch_hl_candles_tail(coin)
        bnm_rows = bnm_rows + fetch_bn_mark_tail(coin)
        bb_rows = bb_rows + fetch_bb_funding_tail(coin)

    hl_df = pd.DataFrame({
        "ts_ms": [int(r["time"]) for r in hl_rows],
        "hl_fr": [float(r["fundingRate"]) for r in hl_rows],
        "hl_prem": [float(r["premium"]) for r in hl_rows],
    }).drop_duplicates("ts_ms").sort_values("ts_ms")
    hl_df["slot8h"] = pd.to_datetime(hl_df["ts_ms"], unit="ms", utc=True).dt.ceil("8h")
    hl_g = hl_df.groupby("slot8h").agg(hl_8h=("hl_fr", "sum"), hl_prem=("hl_prem", "mean"), hl_n=("hl_fr", "size"))
    hl_g = hl_g[hl_g["hl_n"] >= 7]
    if not include_tail:
        hl_g = hl_g[hl_g.index <= pd.Timestamp(END_FROZEN_DT)]

    bn_df = pd.DataFrame({
        "ts_ms": [int(r["fundingTime"]) for r in bn_rows],
        "bn_8h": [float(r["fundingRate"]) for r in bn_rows],
    }).drop_duplicates("ts_ms").sort_values("ts_ms")
    bn_df["slot8h"] = pd.to_datetime(bn_df["ts_ms"], unit="ms", utc=True).dt.round("8h")
    bn_g = bn_df.groupby("slot8h").agg(bn_8h=("bn_8h", "last"))
    if not include_tail:
        bn_g = bn_g[bn_g.index <= pd.Timestamp(END_FROZEN_DT)]

    hl_p = pd.DataFrame({
        "slot8h": pd.to_datetime([int(r["T"]) + 1 for r in hlc_rows], unit="ms", utc=True).round("8h"),
        "hl_px": [float(r["c"]) for r in hlc_rows],
    }).drop_duplicates("slot8h").sort_values("slot8h").set_index("slot8h")["hl_px"]

    bn_p = pd.DataFrame({
        "slot8h": pd.to_datetime([int(r[6]) + 1 for r in bnm_rows], unit="ms", utc=True).round("8h"),
        "bn_px": [float(r[4]) for r in bnm_rows],
    }).drop_duplicates("slot8h").sort_values("slot8h").set_index("slot8h")["bn_px"]

    if bb_rows:
        bb_df = pd.DataFrame({
            "ts_ms": [int(r["fundingRateTimestamp"]) for r in bb_rows],
            "bb_8h": [float(r["fundingRate"]) for r in bb_rows],
        }).drop_duplicates("ts_ms").sort_values("ts_ms")
        bb_df["slot8h"] = pd.to_datetime(bb_df["ts_ms"], unit="ms", utc=True).dt.round("8h")
        bb_s = bb_df.groupby("slot8h")["bb_8h"].last()
    else:
        bb_s = pd.Series(dtype=float)

    m = hl_g.join(bn_g, how="inner").join(hl_p, how="inner").join(bn_p, how="inner")
    m = m.join(bb_s, how="left") if len(bb_s) else m.assign(bb_8h=np.nan)
    m = m.sort_index()
    m["ymd"] = (m.index.year * 10000 + m.index.month * 100 + m.index.day).astype(np.int32)
    m["bloque"] = m["ymd"].map(bloque_ymd)
    m["diff_hl_bn"] = (m["hl_8h"] - m["bn_8h"]) * 10_000.0
    m["diff_hl_bn_24h"] = m["diff_hl_bn"].rolling(3, min_periods=3).mean()
    m["diff_hl_bb"] = (m["hl_8h"] - m["bb_8h"]) * 10_000.0
    m["diff_hl_bb_24h"] = m["diff_hl_bb"].rolling(3, min_periods=3).mean()
    return m


def cluster_day_stats(rows: list[dict[str, Any]], key: str) -> dict[str, Any]:
    if not rows:
        return {"n_ops": 0, "n_days": 0, "mean_bps": None, "t_day": None, "ex3_day_bps": None}
    df = pd.DataFrame(rows)
    g = df.groupby("ymd")[key].mean()
    n_d = len(g)
    sd = float(g.std(ddof=1)) if n_d > 1 else 0.0
    t_d = float(g.mean() / (sd / math.sqrt(n_d))) if (n_d >= 3 and sd > 0) else 0.0
    ex3 = float(np.sort(g.to_numpy())[:-3].mean()) if n_d > 5 else None
    return {
        "n_ops": int(len(df)),
        "n_days": int(n_d),
        "mean_bps": round(float(df[key].mean()), 2),
        "t_day": round(t_d, 3),
        "ex3_day_bps": round(ex3, 2) if ex3 is not None else None,
    }


def collect_trades(
    panel_map: dict[str, pd.DataFrame],
    target_bloque: str,
    diff_col: str,
    d24_col: str,
    thr: float,
    h_slots: int,
    use_real_price_leg: bool,
) -> list[dict[str, Any]]:
    trades: list[dict[str, Any]] = []
    for c, m in panel_map.items():
        diff = m[diff_col].to_numpy(float)
        d24 = m[d24_col].to_numpy(float)
        hl_px = m["hl_px"].to_numpy(float)
        bn_px = m["bn_px"].to_numpy(float)
        ymds = m["ymd"].to_numpy(np.int32)
        blqs = m["bloque"].to_numpy()
        n = len(m)
        i = 3
        while i < n - h_slots:
            if not (blqs[i] == target_bloque and blqs[i + h_slots] == target_bloque):
                i += 1
                continue
            if not np.isfinite(d24[i]) or abs(d24[i]) < thr:
                i += 1
                continue
            fut_diff = diff[i + 1:i + 1 + h_slots]
            if np.isnan(fut_diff).any():
                i += 1
                continue
            side = 1.0 if d24[i] > 0 else -1.0
            fund_bps = float(side * fut_diff.sum())
            if use_real_price_leg and hl_px[i] > 0 and bn_px[i] > 0:
                hl_ret = (hl_px[i + h_slots] / hl_px[i] - 1.0) * 10_000.0
                bn_ret = (bn_px[i + h_slots] / bn_px[i] - 1.0) * 10_000.0
                price_leg_bps = float(side * (-hl_ret + bn_ret))
            else:
                price_leg_bps = 0.0
            gross_tot = fund_bps + price_leg_bps
            trades.append({
                "coin": c,
                "ymd": int(ymds[i]),
                "ymd_out": int(ymds[i + h_slots]),
                "ym": int(ymds[i]) // 100,
                "yr": int(ymds[i]) // 10000,
                "fund_bps": fund_bps,
                "price_leg_bps": price_leg_bps,
                "gross_tot": gross_tot,
                "net_z2": gross_tot - 2.0,
                "net_m7": gross_tot - 7.0,
                "net_t19": gross_tot - 19.0,
            })
            i += h_slots
    return trades


def summarize_trades(trades: list[dict[str, Any]], h_slots: int, h_lbl: str, label: str, thr: float = 3.0) -> dict[str, Any]:
    sf = cluster_day_stats(trades, "fund_bps")
    sm7 = cluster_day_stats(trades, "net_m7")
    st19 = cluster_day_stats(trades, "net_t19")
    sz2 = cluster_day_stats(trades, "net_z2")
    ann_factor = (365.0 * 3.0) / h_slots
    m7_mean = sm7.get("mean_bps") or 0.0
    roe_2x = m7_mean / 100.0 * ann_factor / 2.0
    roe_3x = m7_mean / 100.0 * ann_factor / 3.0
    pl_arr = np.array([t["price_leg_bps"] for t in trades], float) if trades else np.array([0.0])
    ea = [t["net_m7"] for t in trades if t["yr"] <= 2024]
    la = [t["net_m7"] for t in trades if t["yr"] >= 2025 and t["ymd"] < HOLDOUT_FIRST_YMD]
    po = [t["net_m7"] for t in trades if t["ymd"] >= HOLDOUT_FIRST_YMD]
    wr_m7 = round(float(np.mean([t["net_m7"] > 0 for t in trades]) * 100.0), 2) if trades else 0.0
    return {
        "label": label,
        "thr_bp_8h": thr,
        "hold": h_lbl,
        "n_ops": sf["n_ops"],
        "n_days": sf["n_days"],
        "wr_m7_pct": wr_m7,
        "fund_bps": sf.get("mean_bps"),
        "price_leg_mean_bps": round(float(pl_arr.mean()), 2),
        "price_leg_sd_bps": round(float(pl_arr.std()), 2),
        "price_leg_p5_bps": round(float(np.percentile(pl_arr, 5)), 2),
        "price_leg_min_bps": round(float(pl_arr.min()), 2),
        "net_z2_bps": sz2.get("mean_bps"),
        "net_m7_bps": sm7.get("mean_bps"),
        "t_day_m7": sm7.get("t_day"),
        "ex3_day_m7": sm7.get("ex3_day_bps"),
        "net_t19_bps": st19.get("mean_bps"),
        "t_day_t19": st19.get("t_day"),
        "ann_roe_2x_m7_pct": round(roe_2x, 2),
        "ann_roe_3x_m7_pct": round(roe_3x, 2),
        "n_2024": len(ea),
        "ea_2024_m7": round(float(np.mean(ea)), 2) if ea else None,
        "n_2526": len(la),
        "la_2526_m7": round(float(np.mean(la)), 2) if la else None,
        "n_post0930": len(po),
        "post0930_m7": round(float(np.mean(po)), 2) if po else None,
        "min_ymd": int(min(t["ymd"] for t in trades)) if trades else None,
        "max_ymd_out": int(max(t["ymd_out"] for t in trades)) if trades else None,
    }


def monthly_breakdown(trades: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not trades:
        return []
    df = pd.DataFrame(trades)
    out = []
    for ym, g in df.groupby("ym"):
        out.append({
            "ym": int(ym),
            "n_ops": int(len(g)),
            "n_days": int(g["ymd"].nunique()),
            "wr_m7_pct": round(float((g["net_m7"] > 0).mean() * 100.0), 1),
            "fund_bps": round(float(g["fund_bps"].mean()), 2),
            "px_leg_bps": round(float(g["price_leg_bps"].mean()), 2),
            "net_m7_bps": round(float(g["net_m7"].mean()), 2),
            "net_t19_bps": round(float(g["net_t19"].mean()), 2),
        })
    return out


def coin_breakdown(trades: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not trades:
        return []
    df = pd.DataFrame(trades)
    out = []
    for c, g in df.groupby("coin"):
        out.append({
            "coin": str(c),
            "n_ops": int(len(g)),
            "fund_bps": round(float(g["fund_bps"].mean()), 2),
            "px_leg_bps": round(float(g["price_leg_bps"].mean()), 2),
            "net_m7_bps": round(float(g["net_m7"].mean()), 2),
        })
    return sorted(out, key=lambda x: -x["net_m7_bps"])


def fmt_row(r: dict[str, Any]) -> str:
    return (
        f"  {r['label']:26s} | ops={r['n_ops']:3d} d={r['n_days']:2d} WR={r['wr_m7_pct']:5.1f}% | "
        f"fund={str(r['fund_bps']):>6s} px={r['price_leg_mean_bps']:+5.2f}(p5={r['price_leg_p5_bps']:+6.2f}) | "
        f"M7={str(r['net_m7_bps']):>6s} (t={str(r['t_day_m7']):>6s}, ex3={str(r['ex3_day_m7']):>6s}) | "
        f"T19={str(r['net_t19_bps']):>6s} | ROE(2x/3x)={r['ann_roe_2x_m7_pct']:+5.1f}%/{r['ann_roe_3x_m7_pct']:+5.1f}%"
    )


def main() -> None:
    t0 = time.time()
    print("=== HL vs BINANCE FUNDING ARB — PARITY + SINGLE FROZEN HOLDOUT A5 + POST_20260930 ===", flush=True)

    # STEP A: Frozen cache ONLY parity check (DESC & REP)
    frozen_map = {c: build_panel(c, include_tail=False) for c in COINS}
    p72 = summarize_trades(collect_trades(frozen_map, "DESC", "diff_hl_bn", "diff_hl_bn_24h", 3.0, 9, True), 9, "72H", "HL_BN_THR3_H72H_DESC")
    p7d = summarize_trades(collect_trades(frozen_map, "DESC", "diff_hl_bn", "diff_hl_bn_24h", 3.0, 21, True), 21, "7D", "HL_BN_THR3_H7D_DESC")
    r72 = summarize_trades(collect_trades(frozen_map, "REP", "diff_hl_bn", "diff_hl_bn_24h", 3.0, 9, True), 9, "72H", "HL_BN_THR3_H72H_REP")
    r7d = summarize_trades(collect_trades(frozen_map, "REP", "diff_hl_bn", "diff_hl_bn_24h", 3.0, 21, True), 21, "7D", "HL_BN_THR3_H7D_REP")
    parity_ok = (
        p72["n_ops"] == 528 and p72["net_m7_bps"] == 18.6
        and p7d["n_ops"] == 326 and p7d["net_m7_bps"] == 36.9
        and r72["n_ops"] == 214 and r72["net_m7_bps"] == 26.61
        and r7d["n_ops"] == 125 and r7d["net_m7_bps"] == 51.33
    )
    print(f"  [PARITY DESC] 72H={p72['n_ops']}/{p72['net_m7_bps']} (528/18.6) | 7D={p7d['n_ops']}/{p7d['net_m7_bps']} (326/36.9)", flush=True)
    print(f"  [PARITY  REP] 72H={r72['n_ops']}/{r72['net_m7_bps']} (214/26.61) | 7D={r7d['n_ops']}/{r7d['net_m7_bps']} (125/51.33)", flush=True)
    if not parity_ok:
        print("ABORT: parity mismatch! HOLDOUT NOT READ.", flush=True)
        raise SystemExit(2)
    print("  [PARITY PASS] exact match (diff=0.000)", flush=True)

    # STEP B: Fetch incremental post-Sep-30 tail (separate cache dir)
    print(f"\nFetching post-Sep-30 tail ({TAIL_START_DT.date()} .. {TAIL_END_DT.date()}) for {len(COINS)} coins...", flush=True)
    full_map = {c: build_panel(c, include_tail=True) for c in COINS}
    max_ts_seen = max(m.index.max() for m in full_map.values())
    min_max_ts = min(m.index.max() for m in full_map.values())
    print(f"  tail loaded: max_slot={max_ts_seen.isoformat()}, min_max_slot={min_max_ts.isoformat()}", flush=True)

    # STEP C: HOLDOUT_A5 (frozen < 2026-10-01) & POST_20260930 (>= 2026-10-01)
    results: dict[str, Any] = {}
    for diff_col, d24_col, h_slots, h_lbl, use_px, tag in [
        ("diff_hl_bn", "diff_hl_bn_24h", 9, "72H", True, "HL_BN_THR3_H72H"),
        ("diff_hl_bn", "diff_hl_bn_24h", 21, "7D", True, "HL_BN_THR3_H7D"),
        ("diff_hl_bb", "diff_hl_bb_24h", 9, "72H", False, "HL_BB_THR3_H72H"),
        ("diff_hl_bb", "diff_hl_bb_24h", 21, "7D", False, "HL_BB_THR3_H7D"),
    ]:
        t_ho = collect_trades(frozen_map, "HOLDOUT", diff_col, d24_col, 3.0, h_slots, use_px)
        t_po = collect_trades(full_map, "POST_0930", diff_col, d24_col, 3.0, h_slots, use_px)
        s_ho = summarize_trades(t_ho, h_slots, h_lbl, f"{tag}_HOLDOUT_A5")
        s_po = summarize_trades(t_po, h_slots, h_lbl, f"{tag}_POST_0930")
        s_co = summarize_trades(t_ho + t_po, h_slots, h_lbl, f"{tag}_COMBINED_HO")

        # Frozen confirmation criteria (evaluated on HOLDOUT_A5 + POST_0930 positive if n>=5)
        crit = {
            "ho_m7_gt_0": bool((s_ho["net_m7_bps"] or 0) > 0),
            "ho_t_day_ge_165": bool((s_ho["t_day_m7"] or 0) >= 1.65),
            "ho_ex3_gt_0": bool((s_ho["ex3_day_m7"] or 0) > 0),
            "ho_roe_3x_gt_4_5": bool(s_ho["ann_roe_3x_m7_pct"] > 4.5),
            "sub_tramos_pos": bool(
                (s_ho["n_2024"] < 5 or (s_ho["ea_2024_m7"] or 0) > 0)
                and (s_ho["n_2526"] < 5 or (s_ho["la_2526_m7"] or 0) > 0)
                and (s_po["n_ops"] < 5 or (s_po["net_m7_bps"] or 0) > 0)
            ),
        }
        results[tag] = {
            "holdout_a5": s_ho,
            "post_20260930": s_po,
            "combined_ho": s_co,
            "post_monthly": monthly_breakdown(t_po),
            "post_by_coin": coin_breakdown(t_po),
            "criterios": crit,
            "confirma_holdout": bool(all(crit.values())),
        }

    print("\n=== HOLDOUT_A5 (< 2026-10-01) ===", flush=True)
    for tag, d in results.items():
        print(fmt_row(d["holdout_a5"]) + f" | 24/25={d['holdout_a5']['ea_2024_m7']}/{d['holdout_a5']['la_2526_m7']}", flush=True)

    print("\n=== POST_20260930 (2026-10-01 .. latest) [PRIORIZADO POR NICO] ===", flush=True)
    for tag, d in results.items():
        print(fmt_row(d["post_20260930"]) + f" | {d['post_20260930']['min_ymd']}..{d['post_20260930']['max_ymd_out']}", flush=True)

    print("\n=== COMBINED_HO (HOLDOUT_A5 U POST_20260930) ===", flush=True)
    for tag, d in results.items():
        print(fmt_row(d["combined_ho"]) + f" | CONFIRMA={d['confirma_holdout']}", flush=True)

    print("\n=== POST_20260930 MONTHLY (HL vs BN) ===", flush=True)
    for tag in ("HL_BN_THR3_H72H", "HL_BN_THR3_H7D"):
        print(f"  [{tag}]", flush=True)
        for mrow in results[tag]["post_monthly"]:
            print(
                f"    {mrow['ym']} | ops={mrow['n_ops']:3d} d={mrow['n_days']:2d} WR={mrow['wr_m7_pct']:5.1f}% | "
                f"fund={mrow['fund_bps']:+6.2f} px={mrow['px_leg_bps']:+6.2f} | M7={mrow['net_m7_bps']:+6.2f} T19={mrow['net_t19_bps']:+6.2f}",
                flush=True,
            )

    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "tail_max_slot_utc": max_ts_seen.isoformat(),
        "tail_min_max_slot_utc": min_max_ts.isoformat(),
        "elapsed_s": round(time.time() - t0, 2),
        "parity_exact": True,
        "desc_ref": {"HL_BN_THR3_H72H": p72, "HL_BN_THR3_H7D": p7d},
        "rep_ref": {"HL_BN_THR3_H72H": r72, "HL_BN_THR3_H7D": r7d},
        "results": results,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nWROTE {OUT_JSON} ({OUT_JSON.stat().st_size:,} B) in {payload['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
