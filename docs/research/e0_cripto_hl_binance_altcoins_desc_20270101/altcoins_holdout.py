#!/usr/bin/env python3
"""Lectura UNICA congelada HOLDOUT A5 + POST_20260930 en 58 altcoins (Hyperliquid vs Binance).

- HOLDOUT_A5: 2025-[9,10,12], 2026-[1,4,9] (6 meses)
- POST_20260930: 2026-[10,11,12] hasta 2027-01-01T20:00Z (3 meses)
- Cache separado: scratch/hl_binance_alt_ho_cache/ (DESC y REP inalterados).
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

OUT_JSON = Path(__file__).resolve().parent / "RESULTADO_HOLDOUT.json"
HO_CACHE_DIR = Path(
    r"C:\Users\nicoc\.gemini\antigravity\brain\417d395c-1bd7-4157-b782-277352881af1\scratch\hl_binance_alt_ho_cache"
)
HO_CACHE_DIR.mkdir(parents=True, exist_ok=True)

HO_YM = [(2025, 9), (2025, 10), (2025, 12), (2026, 1), (2026, 4), (2026, 9)]
POST_YM = [(2026, 10), (2026, 11), (2026, 12)]
ALL_TARGET_YM = HO_YM + POST_YM
NOW_UTC_MS = int(dt.datetime(2027, 1, 2, 0, 0, 0, tzinfo=dt.timezone.utc).timestamp() * 1000)

HEADERS_GET = {"User-Agent": "Mozilla/5.0 edgelab-research", "Accept": "application/json"}
HEADERS_POST = {"User-Agent": "Mozilla/5.0 edgelab-research", "Content-Type": "application/json"}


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


def fetch_ho_panel(coin: str) -> pd.DataFrame | None:
    hl_fp = HO_CACHE_DIR / f"hl_{coin}.json"
    bn_fp = HO_CACHE_DIR / f"bn_{coin}USDT.json"
    hlc_fp = HO_CACHE_DIR / f"hl_c8h_{coin}.json"
    bnm_fp = HO_CACHE_DIR / f"bn_m8h_{coin}USDT.json"

    if hl_fp.exists() and bn_fp.exists() and hlc_fp.exists() and bnm_fp.exists():
        hl_rows = json.loads(hl_fp.read_text(encoding="utf-8"))
        bn_rows = json.loads(bn_fp.read_text(encoding="utf-8"))
        hlc_rows = json.loads(hlc_fp.read_text(encoding="utf-8"))
        bnm_rows = json.loads(bnm_fp.read_text(encoding="utf-8"))
    else:
        hl_rows, bn_rows, hlc_rows, bnm_rows = [], [], [], []
        sym = f"{coin}USDT"
        # Fetch HL funding by month (strictly only HO_YM + POST_YM)
        for y, m in ALL_TARGET_YM:
            last_day = calendar.monthrange(y, m)[1]
            m_start = int(dt.datetime(y, m, 1, 0, 0, 0, tzinfo=dt.timezone.utc).timestamp() * 1000)
            m_end = min(NOW_UTC_MS, int(dt.datetime(y, m, last_day, 23, 59, 59, tzinfo=dt.timezone.utc).timestamp() * 1000))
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
                time.sleep(0.08)
        # Fetch HL 8h candles in 1 call (2025-09..2027-01 < 1500 bars!)
        s_all = int(dt.datetime(2025, 9, 1, 0, 0, 0, tzinfo=dt.timezone.utc).timestamp() * 1000)
        c_rows = req_json(
            "https://api.hyperliquid.xyz/info",
            {"type": "candleSnapshot", "req": {"coin": coin, "interval": "8h", "startTime": s_all, "endTime": NOW_UTC_MS}},
        )
        if isinstance(c_rows, list):
            hlc_rows = c_rows
        # Fetch BN funding (2025-09..2027-01 in <= 2 calls)
        cur = s_all
        while cur < NOW_UTC_MS:
            chunk = req_json(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}&startTime={cur}&endTime={NOW_UTC_MS}&limit=1000")
            if not isinstance(chunk, list) or not chunk:
                break
            bn_rows.extend(chunk)
            last_t = int(chunk[-1]["fundingTime"])
            if last_t <= cur or len(chunk) < 990:
                break
            cur = last_t + 1
        # Fetch BN mark 8h (1 call < 1500 bars)
        bm_rows = req_json(f"https://fapi.binance.com/fapi/v1/markPriceKlines?symbol={sym}&interval=8h&startTime={s_all}&endTime={NOW_UTC_MS}&limit=1500")
        if isinstance(bm_rows, list):
            bnm_rows = bm_rows

        hl_fp.write_text(json.dumps(hl_rows), encoding="utf-8")
        bn_fp.write_text(json.dumps(bn_rows), encoding="utf-8")
        hlc_fp.write_text(json.dumps(hlc_rows), encoding="utf-8")
        bnm_fp.write_text(json.dumps(bnm_rows), encoding="utf-8")

    if len(hl_rows) < 50 or len(bn_rows) < 15 or len(hlc_rows) < 15 or len(bnm_rows) < 15:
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
    if len(m) < 20:
        return None
    m["ymd"] = (m.index.year * 10000 + m.index.month * 100 + m.index.day).astype(np.int32)
    m["ym"] = (m.index.year * 100 + m.index.month).astype(np.int32)
    m["yr"] = m.index.year.astype(np.int32)
    allowed = set(ALL_TARGET_YM)
    m = m[[(int(y), int(mo)) in allowed for y, mo in zip(m.index.year, m.index.month)]]
    m["diff_hl_bn"] = (m["hl_8h"] - m["bn_8h"]) * 10_000.0
    m["diff_hl_bn_24h"] = m["diff_hl_bn"].rolling(3, min_periods=3).mean()
    return m


def collect_trades(
    panel_map: dict[str, pd.DataFrame],
    allowed_ym: set[tuple[int, int]] | None,
    sig_col: str,
    thr: float,
    h_slots: int,
    dynamic_exit_bp: float | None,
) -> list[dict[str, Any]]:
    trades: list[dict[str, Any]] = []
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
            y_i, mo_i = int(yms[i] // 100), int(yms[i] % 100)
            if allowed_ym is not None and (y_i, mo_i) not in allowed_ym:
                i += 1
                continue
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
                "ym": int(yms[i]),
                "yr": int(yrs[i]),
                "hold_h": exit_k * 8,
                "fund": fund,
                "px": px,
                "m7": gross - 7.0,
                "m12": gross - 12.0,
                "t24": gross - 24.0,
            })
            i += exit_k
    return trades


def summarize(trades: list[dict[str, Any]], label: str, n_months: int) -> dict[str, Any]:
    if not trades:
        return {"label": label, "n_ops": 0}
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
    }


def monthly_rows(trades: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not trades:
        return []
    df = pd.DataFrame(trades)
    out = []
    for ym, g in df.groupby("ym"):
        out.append({
            "ym": int(ym),
            "n_ops": int(len(g)),
            "wr12": round(float((g["m12"] > 0).mean() * 100.0), 1),
            "fund": round(float(g["fund"].mean()), 2),
            "px": round(float(g["px"].mean()), 2),
            "m12": round(float(g["m12"].mean()), 2),
            "t24": round(float(g["t24"].mean()), 2),
        })
    return out


def main() -> None:
    t0 = time.time()
    print("=== ALTCOINS HOLDOUT A5 + POST_20260930 (58 ALTCOINS, 9 MESES) ===", flush=True)

    # STEP A: DESC parity check
    desc_map = {}
    for c in base.ALTCOINS:
        m = base.load_panel(c)
        if m is not None:
            desc_map[c] = m
    p_carry = summarize(collect_trades(desc_map, None, "diff_hl_bn_24h", 3.0, 21, None), "ALL_THR3_7D_DESC", 11)
    p_spike = summarize(collect_trades(desc_map, None, "diff_hl_bn", 12.0, 21, 2.0), "S1_THR12_DECAY2_C7D_DESC", 11)
    ok = (p_carry["n_ops"] == 387 and p_carry["m12_bps"] == 19.88 and p_spike["n_ops"] == 128 and p_spike["m12_bps"] == 26.42)
    print(f"  [PARITY] CARRY={p_carry['n_ops']}/{p_carry['m12_bps']} | SPIKE={p_spike['n_ops']}/{p_spike['m12_bps']}", flush=True)
    if not ok:
        print("ABORT: parity mismatch! HOLDOUT NOT READ.", flush=True)
        raise SystemExit(2)
    print("  [PARITY PASS] exact match (diff=0.000)", flush=True)

    # STEP B: Fetch ONLY HO_YM + POST_YM for the 58 valid coins
    valid_coins = list(desc_map.keys())
    ho_map: dict[str, pd.DataFrame] = {}
    for idx, c in enumerate(valid_coins, 1):
        try:
            m = fetch_ho_panel(c)
            if m is not None:
                ho_map[c] = m
        except Exception as e:
            print(f"  [SKIP HO {c}] {e}", flush=True)
        if idx % 10 == 0 or idx == len(valid_coins):
            print(f"  HO fetch progress: {idx}/{len(valid_coins)}, {len(ho_map)} valid ({time.time()-t0:.1f}s)", flush=True)

    ho_set = set(HO_YM)
    post_set = set(POST_YM)
    res: dict[str, Any] = {}
    for tag, sig_col, thr, dyn in [
        ("ALL_THR3_7D", "diff_hl_bn_24h", 3.0, None),
        ("S1_THR12_DECAY2_C7D", "diff_hl_bn", 12.0, 2.0),
    ]:
        t_ho = collect_trades(ho_map, ho_set, sig_col, thr, 21, dyn)
        t_po = collect_trades(ho_map, post_set, sig_col, thr, 21, dyn)
        t_co = t_ho + t_po
        s_ho = summarize(t_ho, f"{tag}_HOLDOUT_A5", len(HO_YM))
        s_po = summarize(t_po, f"{tag}_POST_0930", len(POST_YM))
        s_co = summarize(t_co, f"{tag}_COMBINED_HO", len(ALL_TARGET_YM))

        y25 = [t["m12"] for t in t_ho if t["yr"] == 2025]
        y26 = [t["m12"] for t in t_ho if t["yr"] == 2026]
        crit = {
            "m12_gt_0": bool((s_co.get("m12_bps") or 0) > 0),
            "t_day_m12_ge_165": bool((s_co.get("t_day_m12") or 0) >= 1.65),
            "ex3_day_m12_gt_0": bool(s_co.get("ex3_day_m12") is None or s_co["ex3_day_m12"] > 0),
            "sub_tramos_pos": bool(
                (len(y25) < 5 or float(np.mean(y25)) > 0)
                and (len(y26) < 5 or float(np.mean(y26)) > 0)
                and (s_po["n_ops"] < 5 or (s_po.get("m12_bps") or 0) > 0)
            ),
        }
        res[tag] = {
            "holdout_a5": s_ho,
            "post_20260930": s_po,
            "combined_ho": s_co,
            "y25_ho_m12": round(float(np.mean(y25)), 2) if y25 else None,
            "n_y25_ho": len(y25),
            "y26_ho_m12": round(float(np.mean(y26)), 2) if y26 else None,
            "n_y26_ho": len(y26),
            "post_monthly": monthly_rows(t_po),
            "criterios": crit,
            "confirma_holdout": bool(all(crit.values())),
        }

    print("\n=== RESULTS (58 ALTCOINS, HOLDOUT_A5 / POST_20260930 / COMBINED) ===", flush=True)
    for tag, d in res.items():
        for k in ("holdout_a5", "post_20260930", "combined_ho"):
            r = d[k]
            print(
                f"  {r['label']:28s} | ops={r['n_ops']:3d} ({r.get('ops_per_month',0):4.1f}/m) c={r.get('n_coins',0):2d} h={r.get('avg_hold_h',0):5.1f}h "
                f"WR12={r.get('wr_m12_pct',0):5.1f}% | fund={r.get('fund_bps')} px={r.get('px_bps')}(p5={r.get('px_p5_bps')}) | "
                f"M12={r.get('m12_bps')}(t={r.get('t_day_m12')}, ex3={r.get('ex3_day_m12')}) T24={r.get('t24_bps')}",
                flush=True,
            )
        print(f"    25_HO={d['y25_ho_m12']}(n={d['n_y25_ho']}) | 26_HO={d['y26_ho_m12']}(n={d['n_y26_ho']}) | CONFIRMA_HOLDOUT={d['confirma_holdout']}", flush=True)
        for mr in d["post_monthly"]:
            print(f"    POST {mr['ym']} | ops={mr['n_ops']:3d} WR12={mr['wr12']:5.1f}% fund={mr['fund']:+6.2f} px={mr['px']:+6.2f} M12={mr['m12']:+6.2f} T24={mr['t24']:+6.2f}", flush=True)

    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "ho_ym": HO_YM,
        "post_ym": POST_YM,
        "n_coins_valid": len(ho_map),
        "elapsed_s": round(time.time() - t0, 2),
        "parity_exact": True,
        "results": res,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nWROTE {OUT_JSON} ({OUT_JSON.stat().st_size:,} B) in {payload['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
