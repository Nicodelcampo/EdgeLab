#!/usr/bin/env python3
"""E0 Frente 2B — Auditoria de ejecucion real para Hyperliquid vs Binance (+ Bybit funding).

SOLO DESC A5 (2024-01-01 .. 2026-09-30T22:00:00Z), truncando salidas estrictamente dentro de DESC.
Mide:
1) Pata real de precio/base: mark_HL vs mark_Binance (no solo proxy hl_prem).
2) ROE anualizado real sobre capital total desplegado (margen 2x y 3x con colchon).
3) Riesgo de cola del spread entre venues (p5 / min price_leg_bps).
4) Comparativa de funding real HL vs Bybit en las mismas 23 monedas cacheadas.

Cache crudo FUERA del repo (en scratch/hl_binance_cache). Cero REP, cero HOLDOUT, cero HOLDOUT_SELLADO.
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

OUT_JSON = Path(__file__).resolve().parent / "E0_2B_REAL_BASIS.json"
CACHE_DIR = Path(
    r"C:\Users\nicoc\.gemini\antigravity\brain\417d395c-1bd7-4157-b782-277352881af1\scratch\hl_binance_cache"
)
CACHE_DIR.mkdir(parents=True, exist_ok=True)

START_DT = dt.datetime(2024, 1, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
END_DT = dt.datetime(2026, 9, 30, 22, 0, 0, tzinfo=dt.timezone.utc)
START_MS = int(START_DT.timestamp() * 1000)
END_MS = int(END_DT.timestamp() * 1000)
HOLDOUT_FIRST_YMD = 20261001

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


def is_desc_ymd(ymd: int) -> bool:
    if ymd >= HOLDOUT_FIRST_YMD or ymd < 20240101:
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
            time.sleep(2.5 * (att + 1) if e.code == 429 else 1.2 * (att + 1))
        except Exception as e:
            last_err = e
            time.sleep(1.2 * (att + 1))
    assert last_err is not None
    raise last_err


def load_hl_funding_cached(coin: str) -> pd.DataFrame:
    fp = CACHE_DIR / f"hl_{coin}.json"
    rows = json.loads(fp.read_text(encoding="utf-8"))
    df = pd.DataFrame({
        "ts_ms": [int(r["time"]) for r in rows],
        "hl_fr": [float(r["fundingRate"]) for r in rows],
        "hl_prem": [float(r["premium"]) for r in rows],
    }).drop_duplicates("ts_ms").sort_values("ts_ms")
    df["slot8h"] = pd.to_datetime(df["ts_ms"], unit="ms", utc=True).dt.ceil("8h")
    g = df.groupby("slot8h").agg(hl_8h=("hl_fr", "sum"), hl_prem=("hl_prem", "mean"), hl_n=("hl_fr", "size"))
    return g[(g["hl_n"] >= 7) & (g.index <= pd.Timestamp(END_DT))]


def load_bn_funding_cached(coin: str) -> pd.DataFrame:
    fp = CACHE_DIR / f"bn_{coin}USDT.json"
    rows = json.loads(fp.read_text(encoding="utf-8"))
    df = pd.DataFrame({
        "ts_ms": [int(r["fundingTime"]) for r in rows],
        "bn_8h": [float(r["fundingRate"]) for r in rows],
    }).drop_duplicates("ts_ms").sort_values("ts_ms")
    df["slot8h"] = pd.to_datetime(df["ts_ms"], unit="ms", utc=True).dt.round("8h")
    g = df.groupby("slot8h").agg(bn_8h=("bn_8h", "last"))
    return g[g.index <= pd.Timestamp(END_DT)]


def fetch_hl_candles_8h(coin: str) -> pd.Series:
    fp = CACHE_DIR / f"hl_c8h_{coin}.json"
    if fp.exists():
        rows = json.loads(fp.read_text(encoding="utf-8"))
    else:
        rows = req_json(
            "https://api.hyperliquid.xyz/info",
            {"type": "candleSnapshot", "req": {"coin": coin, "interval": "8h", "startTime": START_MS, "endTime": END_MS}},
        )
        rows = [r for r in rows if int(r["T"]) < END_MS]
        fp.write_text(json.dumps(rows), encoding="utf-8")
        time.sleep(0.15)
    if not rows:
        return pd.Series(dtype=float)
    # Close of bar [t, T] lands at T+1ms = next 00/08/16 UTC slot
    df = pd.DataFrame({
        "slot8h": pd.to_datetime([int(r["T"]) + 1 for r in rows], unit="ms", utc=True).round("8h"),
        "hl_px": [float(r["c"]) for r in rows],
    }).drop_duplicates("slot8h").sort_values("slot8h")
    return df.set_index("slot8h")["hl_px"]


def fetch_bn_mark_8h(coin: str) -> pd.Series:
    sym = f"{coin}USDT"
    fp = CACHE_DIR / f"bn_m8h_{sym}.json"
    if fp.exists():
        rows = json.loads(fp.read_text(encoding="utf-8"))
    else:
        rows = []
        cur = START_MS
        while cur < END_MS:
            url = f"https://fapi.binance.com/fapi/v1/markPriceKlines?symbol={sym}&interval=8h&startTime={cur}&endTime={END_MS}&limit=1500"
            chunk = req_json(url)
            if not isinstance(chunk, list) or not chunk:
                break
            rows.extend(chunk)
            last_t = int(chunk[-1][6])
            if last_t <= cur or len(chunk) < 1490:
                break
            cur = last_t + 1
            time.sleep(0.1)
        rows = [r for r in rows if int(r[6]) < END_MS]
        fp.write_text(json.dumps(rows), encoding="utf-8")
    if not rows:
        return pd.Series(dtype=float)
    df = pd.DataFrame({
        "slot8h": pd.to_datetime([int(r[6]) + 1 for r in rows], unit="ms", utc=True).round("8h"),
        "bn_px": [float(r[4]) for r in rows],
    }).drop_duplicates("slot8h").sort_values("slot8h")
    return df.set_index("slot8h")["bn_px"]


def fetch_bybit_funding_8h(coin: str) -> pd.Series:
    sym = f"{coin}USDT"
    fp = CACHE_DIR / f"bb_{sym}.json"
    if fp.exists():
        rows = json.loads(fp.read_text(encoding="utf-8"))
    else:
        rows = []
        end_cur = END_MS
        for _ in range(18):
            url = f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol={sym}&endTime={end_cur}&limit=200"
            try:
                res = req_json(url)
                lst = res.get("result", {}).get("list", [])
            except Exception:
                break
            if not lst:
                break
            rows.extend(lst)
            oldest = min(int(x["fundingRateTimestamp"]) for x in lst)
            if oldest <= START_MS or len(lst) < 195:
                break
            end_cur = oldest - 1
            time.sleep(0.08)
        rows = [r for r in rows if START_MS <= int(r["fundingRateTimestamp"]) < END_MS]
        fp.write_text(json.dumps(rows), encoding="utf-8")
    if not rows:
        return pd.Series(dtype=float)
    df = pd.DataFrame({
        "ts_ms": [int(r["fundingRateTimestamp"]) for r in rows],
        "bb_8h": [float(r["fundingRate"]) for r in rows],
    }).drop_duplicates("ts_ms").sort_values("ts_ms")
    df["slot8h"] = pd.to_datetime(df["ts_ms"], unit="ms", utc=True).dt.round("8h")
    return df.groupby("slot8h")["bb_8h"].last()


def cluster_day_stats(rows: list[dict[str, Any]], key: str) -> dict[str, Any]:
    if not rows:
        return {"n_ops": 0, "n_days": 0}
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


def main() -> None:
    t0 = time.time()
    print("=== E0 FRENTE 2B: REAL MARK_HL - MARK_BN BASIS + ROE + BYBIT COMPARE (DESC A5) ===", flush=True)

    panel_map: dict[str, pd.DataFrame] = {}
    for c in COINS:
        hl_f = load_hl_funding_cached(c)
        bn_f = load_bn_funding_cached(c)
        hl_p = fetch_hl_candles_8h(c)
        bn_p = fetch_bn_mark_8h(c)
        bb_f = fetch_bybit_funding_8h(c)
        m = hl_f.join(bn_f, how="inner").join(hl_p, how="inner").join(bn_p, how="inner")
        if len(bb_f):
            m = m.join(bb_f, how="left")
        else:
            m["bb_8h"] = np.nan
        m = m.sort_index()
        m["ymd"] = (m.index.year * 10000 + m.index.month * 100 + m.index.day).astype(np.int32)
        m["is_desc"] = m["ymd"].map(is_desc_ymd).to_numpy(bool)
        m["diff_hl_bn"] = (m["hl_8h"] - m["bn_8h"]) * 10_000.0
        m["diff_hl_bn_24h"] = m["diff_hl_bn"].rolling(3, min_periods=3).mean()
        m["diff_hl_bb"] = (m["hl_8h"] - m["bb_8h"]) * 10_000.0
        m["diff_hl_bb_24h"] = m["diff_hl_bb"].rolling(3, min_periods=3).mean()
        assert int(m["ymd"].max()) < HOLDOUT_FIRST_YMD
        panel_map[c] = m
        bb_nn = int(m["bb_8h"].notna().sum())
        print(f"  [OK] {c:5s}: common={len(m):4d} desc={int(m['is_desc'].sum()):4d} bb_nn={bb_nn:4d}", flush=True)

    # Check live Binance top-of-book spread for sanity
    try:
        bt = req_json("https://fapi.binance.com/fapi/v1/ticker/bookTicker?symbol=BTCUSDT")
        bn_btc_spr_bps = (float(bt["askPrice"]) - float(bt["bidPrice"])) / float(bt["bidPrice"]) * 10_000.0
        print(f"  [LIVE CHECK] Binance BTCUSDT spread={bn_btc_spr_bps:.3f} bp", flush=True)
    except Exception:
        bn_btc_spr_bps = None

    def eval_venue_pair(pair_name: str, diff_col: str, d24_col: str, use_real_price_leg: bool) -> list[dict[str, Any]]:
        print(f"\n=== {pair_name} (STRICT DESC ENTRY & EXIT) ===", flush=True)
        out = []
        for thr in (2.0, 3.0, 5.0):
            for h_slots, h_lbl in ((9, "72H"), (21, "7D")):
                trades = []
                for c, m in panel_map.items():
                    diff = m[diff_col].to_numpy(float)
                    d24 = m[d24_col].to_numpy(float)
                    hl_px = m["hl_px"].to_numpy(float)
                    bn_px = m["bn_px"].to_numpy(float)
                    ymds = m["ymd"].to_numpy(np.int32)
                    is_d = m["is_desc"].to_numpy(bool)
                    n = len(m)
                    i = 3
                    while i < n - h_slots:
                        # STRICT: both entry AND exit inside DESC A5!
                        if not (is_d[i] and is_d[i + h_slots]):
                            i += 1
                            continue
                        if not np.isfinite(d24[i]) or abs(d24[i]) < thr:
                            i += 1
                            continue
                        fut_diff = diff[i + 1:i + 1 + h_slots]
                        if np.isnan(fut_diff).any():
                            i += 1
                            continue
                        side = 1.0 if d24[i] > 0 else -1.0  # +1: short HL, long BN/BB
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
                            "yr": int(ymds[i]) // 10000,
                            "fund_bps": fund_bps,
                            "price_leg_bps": price_leg_bps,
                            "gross_tot": gross_tot,
                            "net_z2": gross_tot - 2.0,
                            "net_m7": gross_tot - 7.0,
                            "net_t19": gross_tot - 19.0,
                        })
                        i += h_slots
                sf = cluster_day_stats(trades, "fund_bps")
                sm7 = cluster_day_stats(trades, "net_m7")
                st19 = cluster_day_stats(trades, "net_t19")
                sz2 = cluster_day_stats(trades, "net_z2")
                ann_factor = (365.0 * 3.0) / h_slots
                m7_mean = sm7.get("mean_bps", 0.0) or 0.0
                roe_2x = m7_mean / 100.0 * ann_factor / 2.0  # 2x margin (1x per venue)
                roe_3x = m7_mean / 100.0 * ann_factor / 3.0  # 3x margin (with buffer)
                pl_arr = np.array([t["price_leg_bps"] for t in trades], float) if trades else np.array([0.0])
                ea = [t["net_m7"] for t in trades if t["yr"] <= 2024]
                la = [t["net_m7"] for t in trades if t["yr"] >= 2025]
                row = {
                    "pair": pair_name, "thr": thr, "hold": h_lbl,
                    "n_ops": sf["n_ops"], "n_days": sf["n_days"],
                    "fund_bps": sf.get("mean_bps"),
                    "price_leg_mean_bps": round(float(pl_arr.mean()), 2),
                    "price_leg_sd_bps": round(float(pl_arr.std()), 2),
                    "price_leg_p5_bps": round(float(np.percentile(pl_arr, 5)), 2),
                    "price_leg_min_bps": round(float(pl_arr.min()), 2),
                    "net_z2_bps": sz2.get("mean_bps"),
                    "net_m7_bps": sm7.get("mean_bps"), "t_day_m7": sm7.get("t_day"), "ex3_m7": sm7.get("ex3_day_bps"),
                    "net_t19_bps": st19.get("mean_bps"), "t_day_t19": st19.get("t_day"),
                    "ann_roe_2x_m7_pct": round(roe_2x, 2),
                    "ann_roe_3x_m7_pct": round(roe_3x, 2),
                    "ea_2024_m7": round(float(np.mean(ea)), 2) if ea else None,
                    "la_2526_m7": round(float(np.mean(la)), 2) if la else None,
                }
                out.append(row)
                print(
                    f"  thr>={thr:.0f} H={h_lbl:3s} | ops={row['n_ops']:3d} d={row['n_days']:3d} | "
                    f"fund={row['fund_bps']:+6.2f} px_leg={row['price_leg_mean_bps']:+5.2f}(sd={row['price_leg_sd_bps']:5.2f}, p5={row['price_leg_p5_bps']:+6.2f}) | "
                    f"M7={row['net_m7_bps']:+6.2f} (t={row['t_day_m7']:+5.2f}, ex3={row['ex3_m7']}) | "
                    f"T19={row['net_t19_bps']:+6.2f} | ROE(2x/3x)={row['ann_roe_2x_m7_pct']:+4.1f}%/{row['ann_roe_3x_m7_pct']:+4.1f}% | "
                    f"24/25={row['ea_2024_m7']}/{row['la_2526_m7']}",
                    flush=True,
                )
        return out

    hl_bn_real = eval_venue_pair("HL_vs_BINANCE_REAL_BASIS", "diff_hl_bn", "diff_hl_bn_24h", use_real_price_leg=True)
    hl_bb_fund = eval_venue_pair("HL_vs_BYBIT_FUNDING_ONLY", "diff_hl_bb", "diff_hl_bb_24h", use_real_price_leg=False)

    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "particion": "SOLO DESC A5 (entrada Y salida estrictas dentro de DESC, 2024-01..2026-09-30T22Z); CERO REP/HOLDOUT",
        "elapsed_s": round(time.time() - t0, 1),
        "n_coins": len(panel_map),
        "live_bn_btcusdt_spread_bps": round(bn_btc_spr_bps, 4) if bn_btc_spr_bps is not None else None,
        "hl_vs_binance_real_basis": hl_bn_real,
        "hl_vs_bybit_funding_only": hl_bb_fund,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nWROTE {OUT_JSON} ({OUT_JSON.stat().st_size:,} B) in {payload['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
