#!/usr/bin/env python3
"""Lectura UNICA congelada REP A5 en 58 altcoins (Hyperliquid vs Binance).

Meses REP A5 (2025-2026-09): 2025: [1, 5]; 2026: [6, 8] (4 meses totales).
CERO HOLDOUT, CERO HOLDOUT_SELLADO, CERO POST_20260930.
Cache REP separado: scratch/hl_binance_alt_rep_cache/.
Paso A: Compuerta de paridad DESC exacta (ALL_THR3_7D 387/+19.88, S1_THR12_DECAY2_C7D 128/+26.42).
"""
from __future__ import annotations

import calendar
import datetime as dt
import json
import math
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

import e0_hl_bn_altcoins_desc as base

OUT_JSON = Path(__file__).resolve().parent / "RESULTADO_REP.json"
REP_CACHE_DIR = Path(
    r"C:\Users\nicoc\.gemini\antigravity\brain\417d395c-1bd7-4157-b782-277352881af1\scratch\hl_binance_alt_rep_cache"
)
REP_CACHE_DIR.mkdir(parents=True, exist_ok=True)

REP_YM = [(2025, 1), (2025, 5), (2026, 6), (2026, 8)]
HEADERS_GET = {"User-Agent": "Mozilla/5.0 edgelab-research", "Accept": "application/json"}
HEADERS_POST = {"User-Agent": "Mozilla/5.0 edgelab-research", "Content-Type": "application/json"}


def is_rep_ym(y: int, m: int) -> bool:
    return (int(y), int(m)) in REP_YM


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


def fetch_rep_panel(coin: str) -> pd.DataFrame | None:
    hl_fp = REP_CACHE_DIR / f"hl_{coin}.json"
    bn_fp = REP_CACHE_DIR / f"bn_{coin}USDT.json"
    hlc_fp = REP_CACHE_DIR / f"hl_c8h_{coin}.json"
    bnm_fp = REP_CACHE_DIR / f"bn_m8h_{coin}USDT.json"

    if hl_fp.exists() and bn_fp.exists() and hlc_fp.exists() and bnm_fp.exists():
        hl_rows = json.loads(hl_fp.read_text(encoding="utf-8"))
        bn_rows = json.loads(bn_fp.read_text(encoding="utf-8"))
        hlc_rows = json.loads(hlc_fp.read_text(encoding="utf-8"))
        bnm_rows = json.loads(bnm_fp.read_text(encoding="utf-8"))
    else:
        hl_rows, bn_rows, hlc_rows, bnm_rows = [], [], [], []
        sym = f"{coin}USDT"
        for y, m in REP_YM:
            last_day = calendar.monthrange(y, m)[1]
            m_start = int(dt.datetime(y, m, 1, 0, 0, 0, tzinfo=dt.timezone.utc).timestamp() * 1000)
            m_end = int(dt.datetime(y, m, last_day, 23, 59, 59, tzinfo=dt.timezone.utc).timestamp() * 1000)
            # HL funding paginated
            cur = m_start
            while cur < m_end:
                chunk = req_json(
                    "https://api.hyperliquid.xyz/info",
                    {"type": "fundingHistory", "coin": coin, "startTime": cur, "endTime": m_end},
                )
                if not isinstance(chunk, list) or not chunk:
                    break
                hl_rows.extend(chunk)
                last_t = int(chunk[-1]["time"])
                if last_t <= cur or len(chunk) < 490:
                    break
                cur = last_t + 1
                time.sleep(0.12)
            # HL 8h candles for month
            c_rows = req_json(
                "https://api.hyperliquid.xyz/info",
                {"type": "candleSnapshot", "req": {"coin": coin, "interval": "8h", "startTime": m_start, "endTime": m_end}},
            )
            if isinstance(c_rows, list):
                hlc_rows.extend(c_rows)
            # BN funding for month
            b_rows = req_json(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}&startTime={m_start}&endTime={m_end}&limit=1000")
            if isinstance(b_rows, list):
                bn_rows.extend(b_rows)
            # BN mark 8h for month
            bm_rows = req_json(f"https://fapi.binance.com/fapi/v1/markPriceKlines?symbol={sym}&interval=8h&startTime={m_start}&endTime={m_end}&limit=500")
            if isinstance(bm_rows, list):
                bnm_rows.extend(bm_rows)
            time.sleep(0.06)
        hl_fp.write_text(json.dumps(hl_rows), encoding="utf-8")
        bn_fp.write_text(json.dumps(bn_rows), encoding="utf-8")
        hlc_fp.write_text(json.dumps(hlc_rows), encoding="utf-8")
        bnm_fp.write_text(json.dumps(bnm_rows), encoding="utf-8")

    if len(hl_rows) < 50 or len(bn_rows) < 10 or len(hlc_rows) < 10 or len(bnm_rows) < 10:
        return None

    hl_df = pd.DataFrame({
        "ts_ms": [int(r["time"]) for r in hl_rows],
        "hl_fr": [float(r["fundingRate"]) for r in hl_rows],
    }).drop_duplicates("ts_ms").sort_values("ts_ms")
    hl_df["slot8h"] = pd.to_datetime(hl_df["ts_ms"], unit="ms", utc=True).dt.ceil("8h")
    hl_g = hl_df.groupby("slot8h").agg(hl_8h=("hl_fr", "sum"), hl_n=("hl_fr", "size"))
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
    if len(m) < 15:
        return None
    m["ymd"] = (m.index.year * 10000 + m.index.month * 100 + m.index.day).astype(np.int32)
    m["ym"] = (m.index.year * 100 + m.index.month).astype(np.int32)
    m["yr"] = m.index.year.astype(np.int32)
    # Hard isolation: strictly REP months only!
    m = m[[is_rep_ym(int(y), int(mo)) for y, mo in zip(m.index.year, m.index.month)]]
    m["diff_hl_bn"] = (m["hl_8h"] - m["bn_8h"]) * 10_000.0
    m["diff_hl_bn_24h"] = m["diff_hl_bn"].rolling(3, min_periods=3).mean()
    return m


def eval_rule(
    panel_map: dict[str, pd.DataFrame],
    sig_col: str,
    thr: float,
    h_slots: int,
    dynamic_exit_bp: float | None,
    label: str,
    n_months: int,
) -> dict[str, Any]:
    trades = []
    for c, m in panel_map.items():
        diff = m["diff_hl_bn"].to_numpy(float)
        sig = m[sig_col].to_numpy(float)
        hl_px = m["hl_px"].to_numpy(float)
        bn_px = m["bn_px"].to_numpy(float)
        ymds = m["ymd"].to_numpy(np.int32)
        yms = m["ym"].to_numpy(np.int32)
        yrs = m["yr"].to_numpy(np.int32)
        n = len(m)
        i = 3
        while i < n - h_slots:
            if yms[i] != yms[i + h_slots]:
                i += 1
                continue
            dt_h = float((m.index[i + h_slots] - m.index[i]).total_seconds() / 3600.0)
            if abs(dt_h - h_slots * 8.0) > 1.0:
                i += 1
                continue
            if not np.isfinite(sig[i]) or abs(sig[i]) < thr:
                i += 1
                continue
            side = 1.0 if sig[i] > 0 else -1.0
            exit_k = h_slots
            if dynamic_exit_bp is not None:
                for k in range(1, h_slots + 1):
                    if side * diff[i + k] < dynamic_exit_bp:
                        exit_k = k
                        break
            fut = diff[i + 1:i + 1 + exit_k]
            if np.isnan(fut).any():
                i += 1
                continue
            fund = float(side * fut.sum())
            hl_ret = (hl_px[i + exit_k] / hl_px[i] - 1.0) * 10_000.0
            bn_ret = (bn_px[i + exit_k] / bn_px[i] - 1.0) * 10_000.0
            px = float(side * (-hl_ret + bn_ret))
            gross = fund + px
            trades.append({
                "coin": c,
                "ymd": int(ymds[i]),
                "yr": int(yrs[i]),
                "hold_h": exit_k * 8,
                "fund": fund,
                "px": px,
                "m7": gross - 7.0,
                "m12": gross - 12.0,
                "t24": gross - 24.0,
            })
            i += exit_k

    if not trades:
        return {"label": label, "n_ops": 0, "confirma_rep": False}
    df = pd.DataFrame(trades)
    def st(col: str) -> tuple[float, float, float | None]:
        g = df.groupby("ymd")[col].mean()
        sd = float(g.std(ddof=1)) if len(g) > 1 else 0.0
        t_d = float(g.mean() / (sd / math.sqrt(len(g)))) if (len(g) >= 3 and sd > 0) else 0.0
        ex3 = float(np.sort(g.to_numpy())[:-3].mean()) if len(g) > 5 else None
        return round(float(df[col].mean()), 2), round(t_d, 3), (round(ex3, 2) if ex3 is not None else None)

    m7_m, m7_t, _ = st("m7")
    m12_m, m12_t, m12_ex3 = st("m12")
    t24_m, _, _ = st("t24")
    y25 = df[df["yr"] == 2025]["m12"]
    y26 = df[df["yr"] == 2026]["m12"]
    y25_m = round(float(y25.mean()), 2) if len(y25) else None
    y26_m = round(float(y26.mean()), 2) if len(y26) else None
    crit = {
        "m12_gt_0": bool(m12_m > 0),
        "t_day_m12_ge_165": bool(m12_t >= 1.65),
        "ex3_day_m12_gt_0": bool(m12_ex3 is None or m12_ex3 > 0),
        "pos_2025_and_2026": bool(
            (len(y25) < 5 or (y25_m is not None and y25_m > 0))
            and (len(y26) < 5 or (y26_m is not None and y26_m > 0))
        ),
    }
    return {
        "label": label,
        "n_ops": int(len(df)),
        "ops_per_month": round(len(df) / n_months, 1),
        "n_coins": int(df["coin"].nunique()),
        "n_days": int(df["ymd"].nunique()),
        "avg_hold_h": round(float(df["hold_h"].mean()), 1),
        "wr_m12_pct": round(float((df["m12"] > 0).mean() * 100.0), 1),
        "fund_bps": round(float(df["fund"].mean()), 2),
        "px_bps": round(float(df["px"].mean()), 2),
        "px_p5_bps": round(float(np.percentile(df["px"], 5)), 2),
        "m7_bps": m7_m,
        "t_day_m7": m7_t,
        "m12_bps": m12_m,
        "t_day_m12": m12_t,
        "ex3_day_m12": m12_ex3,
        "t24_bps": t24_m,
        "y25_m12": y25_m,
        "n_y25": int(len(y25)),
        "y26_m12": y26_m,
        "n_y26": int(len(y26)),
        "criterios": crit,
        "confirma_rep": bool(all(crit.values())),
    }


def main() -> None:
    t0 = time.time()
    print("=== ALTCOINS REP A5 (4 MESES: 2025-[1,5], 2026-[6,8]; CERO HOLDOUT) ===", flush=True)

    # STEP A: DESC parity check on frozen altcoin cache
    desc_map = {}
    for c in base.ALTCOINS:
        m = base.load_panel(c)
        if m is not None:
            desc_map[c] = m
    p_carry = eval_rule(desc_map, "diff_hl_bn_24h", 3.0, 21, None, "ALL_THR3_7D_DESC", 11)
    p_spike = eval_rule(desc_map, "diff_hl_bn", 12.0, 21, 2.0, "S1_THR12_DECAY2_C7D_DESC", 11)
    ok_p = (
        p_carry["n_ops"] == 387 and p_carry["m12_bps"] == 19.88
        and p_spike["n_ops"] == 128 and p_spike["m12_bps"] == 26.42
    )
    print(f"  [PARITY CARRY] {p_carry['n_ops']}/{p_carry['m12_bps']} (tgt 387/19.88)", flush=True)
    print(f"  [PARITY SPIKE] {p_spike['n_ops']}/{p_spike['m12_bps']} (tgt 128/26.42)", flush=True)
    if not ok_p:
        print("ABORT: DESC parity mismatch! REP NOT READ.", flush=True)
        raise SystemExit(2)
    print("  [PARITY PASS] exact match (diff=0.000)", flush=True)

    # STEP B: Fetch ONLY the 4 REP months for the same 58 valid coins
    valid_coins = list(desc_map.keys())
    rep_map: dict[str, pd.DataFrame] = {}
    for idx, c in enumerate(valid_coins, 1):
        try:
            m = fetch_rep_panel(c)
            if m is not None:
                rep_map[c] = m
        except Exception as e:
            print(f"  [SKIP REP {c}] {e}", flush=True)
        if idx % 10 == 0 or idx == len(valid_coins):
            print(f"  REP fetch progress: {idx}/{len(valid_coins)}, {len(rep_map)} valid ({time.time()-t0:.1f}s)", flush=True)

    # STEP C: SINGLE FROZEN REP A5 EVALUATION (K=2)
    r_carry = eval_rule(rep_map, "diff_hl_bn_24h", 3.0, 21, None, "ALL_THR3_7D_REP", len(REP_YM))
    r_spike = eval_rule(rep_map, "diff_hl_bn", 12.0, 21, 2.0, "S1_THR12_DECAY2_C7D_REP", len(REP_YM))

    print("\n=== REP A5 RESULTS (58 ALTCOINS, 4 MESES REP, CERO HOLDOUT) ===", flush=True)
    for r in (r_carry, r_spike):
        print(
            f"  {r['label']:26s} | ops={r['n_ops']:3d} ({r.get('ops_per_month',0):4.1f}/m) c={r.get('n_coins',0):2d} h={r.get('avg_hold_h',0):5.1f}h "
            f"WR12={r.get('wr_m12_pct',0):5.1f}% | fund={r.get('fund_bps')} px={r.get('px_bps')}(p5={r.get('px_p5_bps')}) | "
            f"M7={r.get('m7_bps')}(t={r.get('t_day_m7')}) | M12={r.get('m12_bps')}(t={r.get('t_day_m12')}, ex3={r.get('ex3_day_m12')}) | "
            f"T24={r.get('t24_bps')} | 25/26={r.get('y25_m12')}(n={r.get('n_y25')})/{r.get('y26_m12')}(n={r.get('n_y26')}) | CONFIRMA={r['confirma_rep']}",
            flush=True,
        )

    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "particion": "SOLO REP A5 (2025-[1,5], 2026-[6,8]); CERO HOLDOUT / HOLDOUT_SELLADO / POST_20260930",
        "rep_ym": REP_YM,
        "n_coins_rep_valid": len(rep_map),
        "elapsed_s": round(time.time() - t0, 2),
        "parity_exact": True,
        "desc_ref": {"ALL_THR3_7D": p_carry, "S1_THR12_DECAY2_C7D": p_spike},
        "rep_primary": {"ALL_THR3_7D": r_carry, "S1_THR12_DECAY2_C7D": r_spike},
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nWROTE {OUT_JSON} ({OUT_JSON.stat().st_size:,} B) in {payload['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
