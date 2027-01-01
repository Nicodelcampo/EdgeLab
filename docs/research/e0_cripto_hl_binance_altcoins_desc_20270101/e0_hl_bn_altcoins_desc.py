#!/usr/bin/env python3
"""E0 Frente 2C — Hyperliquid vs Binance funding arb en TOP 60 ALTCOINS no-mayores.

SOLO DESC A5 en el regimen moderno comprimido (2025-2026-09, 11 meses DESC:
2025: [2,3,4,6,7,8,11]; 2026: [2,3,5,7]).
CERO REP, CERO HOLDOUT, CERO POST_20260930.
Cache crudo fuera del repo: scratch/hl_binance_alt_cache/ (resumible).
"""
from __future__ import annotations

import calendar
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

OUT_JSON = Path(__file__).resolve().parent / "E0_ALTCOINS_RESULTADOS.json"
CACHE_DIR = Path(
    r"C:\Users\nicoc\.gemini\antigravity\brain\417d395c-1bd7-4157-b782-277352881af1\scratch\hl_binance_alt_cache"
)
CACHE_DIR.mkdir(parents=True, exist_ok=True)

A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

ALTCOINS = [
    # Tier 1 (rank 1..20 by HL dayNtlVlm, ~$1.7M - $250M/d)
    "ZEC", "HYPE", "PUMP", "VVV", "STRK", "ENA", "TAO", "FARTCOIN", "LIT", "XMR",
    "WLD", "POPCAT", "BANANA", "ONDO", "SUI", "PENGU", "ZRO", "USELESS", "MON", "CC",
    # Tier 2 (rank 21..40, ~$0.6M - $1.7M/d)
    "JUP", "XPL", "TURBO", "CRV", "ETHFI", "WLFI", "CHIP", "TRUMP", "AERO", "INJ",
    "ALGO", "ICP", "PONS", "HBAR", "PAXG", "MINA", "DASH", "GRAM", "HEMI", "ZEN",
    # Tier 3 (rank 41..60, ~$0.29M - $0.59M/d)
    "GRASS", "LDO", "MET", "ZK", "SPX", "FET", "FOGO", "SKY", "KAITO", "VIRTUAL",
    "XLM", "INIT", "ASTER", "PROVE", "STX", "RUNE", "BIGTIME", "SEI", "RENDER", "CAKE",
]

TIER_MAP = {}
for idx, c in enumerate(ALTCOINS):
    TIER_MAP[c] = "T1_1_20" if idx < 20 else ("T2_21_40" if idx < 40 else "T3_41_60")

DESC_YM = [
    (2025, 2), (2025, 3), (2025, 4), (2025, 6), (2025, 7), (2025, 8), (2025, 11),
    (2026, 2), (2026, 3), (2026, 5), (2026, 7),
]
START_ALL_MS = int(dt.datetime(2025, 2, 1, 0, 0, 0, tzinfo=dt.timezone.utc).timestamp() * 1000)
END_ALL_MS = int(dt.datetime(2026, 8, 1, 0, 0, 0, tzinfo=dt.timezone.utc).timestamp() * 1000)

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


def is_desc_ymd(ymd: int) -> bool:
    if ymd >= 20261001 or ymd < 20250101:
        return False
    return a5_meses(ymd // 10000)[(ymd // 100) % 100] == "DESC"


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
            if e.code == 400:
                return []
            time.sleep(3.0 * (att + 1) if e.code == 429 else 1.2 * (att + 1))
        except Exception as e:
            last_err = e
            time.sleep(1.2 * (att + 1))
    assert last_err is not None
    raise last_err


def fetch_hl_funding_desc(coin: str) -> list[dict[str, Any]]:
    fp = CACHE_DIR / f"hl_{coin}.json"
    if fp.exists():
        return json.loads(fp.read_text(encoding="utf-8"))
    rows: list[dict[str, Any]] = []
    for y, m in DESC_YM:
        last_day = calendar.monthrange(y, m)[1]
        m_start = int(dt.datetime(y, m, 1, 0, 0, 0, tzinfo=dt.timezone.utc).timestamp() * 1000)
        m_end = int(dt.datetime(y, m, last_day, 23, 59, 59, tzinfo=dt.timezone.utc).timestamp() * 1000)
        cur = m_start
        while cur < m_end:
            chunk = req_json(
                "https://api.hyperliquid.xyz/info",
                {"type": "fundingHistory", "coin": coin, "startTime": cur, "endTime": m_end},
            )
            if not isinstance(chunk, list) or not chunk:
                break
            rows.extend(chunk)
            last_t = int(chunk[-1]["time"])
            if last_t <= cur or len(chunk) < 490:
                break
            cur = last_t + 1
            time.sleep(0.14)
        time.sleep(0.08)
    fp.write_text(json.dumps(rows), encoding="utf-8")
    return rows


def fetch_hl_candles_8h(coin: str) -> list[dict[str, Any]]:
    fp = CACHE_DIR / f"hl_c8h_{coin}.json"
    if fp.exists():
        return json.loads(fp.read_text(encoding="utf-8"))
    rows = req_json(
        "https://api.hyperliquid.xyz/info",
        {"type": "candleSnapshot", "req": {"coin": coin, "interval": "8h", "startTime": START_ALL_MS, "endTime": END_ALL_MS}},
    )
    if not isinstance(rows, list):
        rows = []
    # Filter immediately to DESC months only
    kept = []
    for r in rows:
        t = dt.datetime.fromtimestamp((int(r["T"]) + 1) / 1000.0, dt.timezone.utc)
        ymd = t.year * 10000 + t.month * 100 + t.day
        if is_desc_ymd(ymd):
            kept.append(r)
    fp.write_text(json.dumps(kept), encoding="utf-8")
    time.sleep(0.12)
    return kept


def fetch_bn_funding_desc(coin: str) -> list[dict[str, Any]]:
    sym = f"{coin}USDT"
    fp = CACHE_DIR / f"bn_{sym}.json"
    if fp.exists():
        return json.loads(fp.read_text(encoding="utf-8"))
    rows: list[dict[str, Any]] = []
    cur = START_ALL_MS
    while cur < END_ALL_MS:
        url = f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}&startTime={cur}&endTime={END_ALL_MS}&limit=1000"
        chunk = req_json(url)
        if not isinstance(chunk, list) or not chunk:
            break
        rows.extend(chunk)
        last_t = int(chunk[-1]["fundingTime"])
        if last_t <= cur or len(chunk) < 990:
            break
        cur = last_t + 1
        time.sleep(0.06)
    kept = []
    for r in rows:
        t = dt.datetime.fromtimestamp(int(r["fundingTime"]) / 1000.0, dt.timezone.utc)
        ymd = t.year * 10000 + t.month * 100 + t.day
        if is_desc_ymd(ymd):
            kept.append(r)
    fp.write_text(json.dumps(kept), encoding="utf-8")
    return kept


def fetch_bn_mark_desc(coin: str) -> list[Any]:
    sym = f"{coin}USDT"
    fp = CACHE_DIR / f"bn_m8h_{sym}.json"
    if fp.exists():
        return json.loads(fp.read_text(encoding="utf-8"))
    rows: list[Any] = []
    cur = START_ALL_MS
    while cur < END_ALL_MS:
        url = f"https://fapi.binance.com/fapi/v1/markPriceKlines?symbol={sym}&interval=8h&startTime={cur}&endTime={END_ALL_MS}&limit=1500"
        chunk = req_json(url)
        if not isinstance(chunk, list) or not chunk:
            break
        rows.extend(chunk)
        last_t = int(chunk[-1][6])
        if last_t <= cur or len(chunk) < 1490:
            break
        cur = last_t + 1
        time.sleep(0.06)
    kept = []
    for r in rows:
        t = dt.datetime.fromtimestamp((int(r[6]) + 1) / 1000.0, dt.timezone.utc)
        ymd = t.year * 10000 + t.month * 100 + t.day
        if is_desc_ymd(ymd):
            kept.append(r)
    fp.write_text(json.dumps(kept), encoding="utf-8")
    return kept


def load_panel(coin: str) -> pd.DataFrame | None:
    try:
        hl_rows = fetch_hl_funding_desc(coin)
        bn_rows = fetch_bn_funding_desc(coin)
        hlc_rows = fetch_hl_candles_8h(coin)
        bnm_rows = fetch_bn_mark_desc(coin)
    except Exception as e:
        print(f"  [SKIP {coin}] fetch err: {e}", flush=True)
        return None
    if len(hl_rows) < 100 or len(bn_rows) < 30 or len(hlc_rows) < 30 or len(bnm_rows) < 30:
        print(f"  [SKIP {coin}] too few rows (hl={len(hl_rows)}, bn={len(bn_rows)})", flush=True)
        return None

    hl_df = pd.DataFrame({
        "ts_ms": [int(r["time"]) for r in hl_rows],
        "hl_fr": [float(r["fundingRate"]) for r in hl_rows],
        "hl_prem": [float(r["premium"]) for r in hl_rows],
    }).drop_duplicates("ts_ms").sort_values("ts_ms")
    hl_df["slot8h"] = pd.to_datetime(hl_df["ts_ms"], unit="ms", utc=True).dt.ceil("8h")
    hl_g = hl_df.groupby("slot8h").agg(hl_8h=("hl_fr", "sum"), hl_prem=("hl_prem", "mean"), hl_n=("hl_fr", "size"))
    hl_g = hl_g[hl_g["hl_n"] >= 7]

    bn_df = pd.DataFrame({
        "ts_ms": [int(r["fundingTime"]) for r in bn_rows],
        "bn_8h": [float(r["fundingRate"]) for r in bn_rows],
    }).drop_duplicates("ts_ms").sort_values("ts_ms")
    bn_df["slot8h"] = pd.to_datetime(bn_df["ts_ms"], unit="ms", utc=True).dt.round("8h")
    bn_g = bn_df.groupby("slot8h").agg(bn_8h=("bn_8h", "last"))

    hl_p = pd.DataFrame({
        "slot8h": pd.to_datetime([int(r["T"]) + 1 for r in hlc_rows], unit="ms", utc=True).round("8h"),
        "hl_px": [float(r["c"]) for r in hlc_rows],
    }).drop_duplicates("slot8h").sort_values("slot8h").set_index("slot8h")["hl_px"]

    bn_p = pd.DataFrame({
        "slot8h": pd.to_datetime([int(r[6]) + 1 for r in bnm_rows], unit="ms", utc=True).round("8h"),
        "bn_px": [float(r[4]) for r in bnm_rows],
    }).drop_duplicates("slot8h").sort_values("slot8h").set_index("slot8h")["bn_px"]

    m = hl_g.join(bn_g, how="inner").join(hl_p, how="inner").join(bn_p, how="inner").sort_index()
    if len(m) < 30:
        return None
    m["ymd"] = (m.index.year * 10000 + m.index.month * 100 + m.index.day).astype(np.int32)
    m["ym"] = (m.index.year * 100 + m.index.month).astype(np.int32)
    m["yr"] = m.index.year.astype(np.int32)
    # Keep strictly DESC rows only
    m = m[m["ymd"].map(is_desc_ymd)]
    m["diff_hl_bn"] = (m["hl_8h"] - m["bn_8h"]) * 10_000.0
    m["diff_hl_bn_24h"] = m["diff_hl_bn"].rolling(3, min_periods=3).mean()
    return m


def eval_cell(
    panel_map: dict[str, pd.DataFrame],
    coins_subset: list[str],
    thr: float,
    h_slots: int,
    h_lbl: str,
    label: str,
) -> dict[str, Any]:
    trades = []
    for c in coins_subset:
        m = panel_map.get(c)
        if m is None:
            continue
        diff = m["diff_hl_bn"].to_numpy(float)
        d24 = m["diff_hl_bn_24h"].to_numpy(float)
        hl_px = m["hl_px"].to_numpy(float)
        bn_px = m["bn_px"].to_numpy(float)
        ymds = m["ymd"].to_numpy(np.int32)
        yms = m["ym"].to_numpy(np.int32)
        yrs = m["yr"].to_numpy(np.int32)
        idx_arr = m.index.asi8
        n = len(m)
        i = 3
        while i < n - h_slots:
            # Ensure contiguous 8h slots within the same DESC month (no jumping over REP/HOLDOUT!)
            if yms[i] != yms[i + h_slots]:
                i += 1
                continue
            dt_hours = float((m.index[i + h_slots] - m.index[i]).total_seconds() / 3600.0)
            if abs(dt_hours - h_slots * 8.0) > 1.0:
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
            hl_ret = (hl_px[i + h_slots] / hl_px[i] - 1.0) * 10_000.0
            bn_ret = (bn_px[i + h_slots] / bn_px[i] - 1.0) * 10_000.0
            px_leg = float(side * (-hl_ret + bn_ret))
            gross = fund_bps + px_leg
            trades.append({
                "coin": c,
                "tier": TIER_MAP[c],
                "ymd": int(ymds[i]),
                "yr": int(yrs[i]),
                "fund_bps": fund_bps,
                "px_leg": px_leg,
                "gross": gross,
                "m7": gross - 7.0,
                "m12": gross - 12.0,
                "t24": gross - 24.0,
            })
            i += h_slots

    if not trades:
        return {"label": label, "n_ops": 0}
    df = pd.DataFrame(trades)
    def st(col: str) -> tuple[float, float, float | None]:
        g = df.groupby("ymd")[col].mean()
        sd = float(g.std(ddof=1)) if len(g) > 1 else 0.0
        t_d = float(g.mean() / (sd / math.sqrt(len(g)))) if (len(g) >= 3 and sd > 0) else 0.0
        ex3 = float(np.sort(g.to_numpy())[:-3].mean()) if len(g) > 5 else None
        return round(float(df[col].mean()), 2), round(t_d, 3), (round(ex3, 2) if ex3 is not None else None)

    m7_m, m7_t, m7_ex3 = st("m7")
    m12_m, m12_t, m12_ex3 = st("m12")
    t24_m, t24_t, _ = st("t24")
    ann_factor = (365.0 * 3.0) / h_slots
    roe2_m7 = m7_m / 100.0 * ann_factor / 2.0
    roe3_m7 = m7_m / 100.0 * ann_factor / 3.0
    roe2_m12 = m12_m / 100.0 * ann_factor / 2.0
    roe3_m12 = m12_m / 100.0 * ann_factor / 3.0
    y25 = df[df["yr"] == 2025]["m12"]
    y26 = df[df["yr"] == 2026]["m12"]
    return {
        "label": label,
        "thr_bp_8h": thr,
        "hold": h_lbl,
        "n_ops": int(len(df)),
        "ops_per_month": round(len(df) / len(DESC_YM), 1),
        "n_coins_hit": int(df["coin"].nunique()),
        "n_days": int(df["ymd"].nunique()),
        "wr_m12_pct": round(float((df["m12"] > 0).mean() * 100.0), 1),
        "fund_bps": round(float(df["fund_bps"].mean()), 2),
        "px_leg_mean_bps": round(float(df["px_leg"].mean()), 2),
        "px_leg_p5_bps": round(float(np.percentile(df["px_leg"], 5)), 2),
        "px_leg_min_bps": round(float(df["px_leg"].min()), 2),
        "net_m7_bps": m7_m,
        "t_day_m7": m7_t,
        "ex3_day_m7": m7_ex3,
        "net_m12_bps": m12_m,
        "t_day_m12": m12_t,
        "ex3_day_m12": m12_ex3,
        "net_t24_bps": t24_m,
        "t_day_t24": t24_t,
        "roe_2x_3x_m7_pct": [round(roe2_m7, 2), round(roe3_m7, 2)],
        "roe_2x_3x_m12_pct": [round(roe2_m12, 2), round(roe3_m12, 2)],
        "y25_m12": round(float(y25.mean()), 2) if len(y25) else None,
        "n_y25": int(len(y25)),
        "y26_m12": round(float(y26.mean()), 2) if len(y26) else None,
        "n_y26": int(len(y26)),
    }


def main() -> None:
    t0 = time.time()
    print(f"=== E0 FRENTE 2C — TOP {len(ALTCOINS)} ALTCOINS (11 MESES DESC 2025-2026-09, CERO REP/HOLDOUT) ===", flush=True)
    panel_map: dict[str, pd.DataFrame] = {}
    for idx, c in enumerate(ALTCOINS, 1):
        m = load_panel(c)
        if m is not None:
            panel_map[c] = m
        if idx % 10 == 0 or idx == len(ALTCOINS):
            print(f"  progress: {idx}/{len(ALTCOINS)} fetched, {len(panel_map)} valid ({time.time()-t0:.1f}s)", flush=True)

    valid_coins = list(panel_map.keys())
    all_diffs = np.concatenate([m["diff_hl_bn"].dropna().abs().to_numpy(float) for m in panel_map.values()])
    dist = {
        "n_coins_valid": len(valid_coins),
        "n_slots_8h_desc": int(len(all_diffs)),
        "med_abs_diff_bp": round(float(np.median(all_diffs)), 3),
        "p90_abs_diff_bp": round(float(np.percentile(all_diffs, 90)), 3),
        "p95_abs_diff_bp": round(float(np.percentile(all_diffs, 95)), 3),
        "pct_ge_3bp": round(float((all_diffs >= 3.0).mean() * 100.0), 2),
        "pct_ge_5bp": round(float((all_diffs >= 5.0).mean() * 100.0), 2),
        "pct_ge_8bp": round(float((all_diffs >= 8.0).mean() * 100.0), 2),
    }
    print(f"\nDISTRIBUTION ({dist['n_coins_valid']} coins, {dist['n_slots_8h_desc']} slots): {dist}", flush=True)

    # Evaluate grid (thr in {3, 5, 8} x hold in {72H, 7D}) across ALL valid coins
    grid = []
    for thr in (3.0, 5.0, 8.0):
        for h_slots, h_lbl in ((9, "72H"), (21, "7D")):
            grid.append(eval_cell(panel_map, valid_coins, thr, h_slots, h_lbl, f"ALL_THR{int(thr)}_{h_lbl}"))

    # By liquidity tier at thr=5bp & thr=3bp (72H & 7D)
    by_tier = []
    for tier_name in ("T1_1_20", "T2_21_40", "T3_41_60"):
        sub = [c for c in valid_coins if TIER_MAP[c] == tier_name]
        for thr in (3.0, 5.0):
            by_tier.append(eval_cell(panel_map, sub, thr, 9, "72H", f"{tier_name}_THR{int(thr)}_72H"))

    print("\n=== ALL VALID ALTCOINS GRID (M7=7bp maker, M12=12bp alt-maker, T24=24bp taker) ===", flush=True)
    for r in grid:
        if r["n_ops"] == 0:
            continue
        print(
            f"  {r['label']:16s} | ops={r['n_ops']:4d} ({r['ops_per_month']:4.1f}/m) coins={r['n_coins_hit']:2d} WR12={r['wr_m12_pct']:5.1f}% | "
            f"fund={r['fund_bps']:+6.2f} px={r['px_leg_mean_bps']:+5.2f}(p5={r['px_leg_p5_bps']:+6.2f}) | "
            f"M7={r['net_m7_bps']:+6.2f}(t={r['t_day_m7']:+5.2f}) | M12={r['net_m12_bps']:+6.2f}(t={r['t_day_m12']:+5.2f}, ex3={r['ex3_day_m12']}) | "
            f"T24={r['net_t24_bps']:+6.2f} | ROE12(2x/3x)={r['roe_2x_3x_m12_pct'][0]:+5.1f}%/{r['roe_2x_3x_m12_pct'][1]:+5.1f}% | "
            f"25/26={r['y25_m12']}/{r['y26_m12']}",
            flush=True,
        )

    print("\n=== BY LIQUIDITY TIER (72H) ===", flush=True)
    for r in by_tier:
        if r["n_ops"] == 0:
            continue
        print(
            f"  {r['label']:22s} | ops={r['n_ops']:4d} ({r['ops_per_month']:4.1f}/m) coins={r['n_coins_hit']:2d} WR12={r['wr_m12_pct']:5.1f}% | "
            f"fund={r['fund_bps']:+6.2f} px={r['px_leg_mean_bps']:+5.2f} | "
            f"M12={r['net_m12_bps']:+6.2f}(t={r['t_day_m12']:+5.2f}) | ROE12(2x/3x)={r['roe_2x_3x_m12_pct'][0]:+5.1f}%/{r['roe_2x_3x_m12_pct'][1]:+5.1f}%",
            flush=True,
        )

    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "particion": "SOLO DESC A5 2025-2026-09 (11 meses DESC); CERO REP / HOLDOUT / POST_20260930",
        "desc_ym": DESC_YM,
        "elapsed_s": round(time.time() - t0, 2),
        "distribution": dist,
        "valid_coins": valid_coins,
        "grid_all": grid,
        "by_tier": by_tier,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nWROTE {OUT_JSON} ({OUT_JSON.stat().st_size:,} B) in {payload['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
