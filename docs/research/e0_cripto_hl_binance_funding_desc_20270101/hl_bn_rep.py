#!/usr/bin/env python3
"""Lectura UNICA congelada REP A5 — Hyperliquid vs Binance delta-neutral funding arb (real basis).

Reusa exactamente el cache local (23 perps, 2024-01..2026-09-30T22:00:00Z).
Paso A: Compuerta de paridad DESC exacta (abort exit 2 si falla).
Paso B: Lectura UNICA REP A5 (entrada Y salida estrictas en REP A5, < 2026-10-01, CERO HOLDOUT).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

OUT_JSON = Path(__file__).resolve().parent / "RESULTADO_REP.json"
CACHE_DIR = Path(
    r"C:\Users\nicoc\.gemini\antigravity\brain\417d395c-1bd7-4157-b782-277352881af1\scratch\hl_binance_cache"
)

END_DT = dt.datetime(2026, 9, 30, 22, 0, 0, tzinfo=dt.timezone.utc)
HOLDOUT_FIRST_YMD = 20261001
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

COINS = [
    "BTC", "ETH", "SOL", "XRP", "DOGE", "BNB", "AVAX", "LINK", "ARB", "OP",
    "NEAR", "APT", "ATOM", "UNI", "AAVE", "LTC", "BCH", "DOT", "FIL", "TIA",
    "WIF", "ADA", "TRX",
]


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
    if ymd >= HOLDOUT_FIRST_YMD or ymd < 20240101:
        return "OUT"
    return a5_meses(ymd // 10000)[(ymd // 100) % 100]


def load_panel(coin: str) -> pd.DataFrame:
    # HL funding cached
    hl_rows = json.loads((CACHE_DIR / f"hl_{coin}.json").read_text(encoding="utf-8"))
    hl_df = pd.DataFrame({
        "ts_ms": [int(r["time"]) for r in hl_rows],
        "hl_fr": [float(r["fundingRate"]) for r in hl_rows],
        "hl_prem": [float(r["premium"]) for r in hl_rows],
    }).drop_duplicates("ts_ms").sort_values("ts_ms")
    hl_df["slot8h"] = pd.to_datetime(hl_df["ts_ms"], unit="ms", utc=True).dt.ceil("8h")
    hl_g = hl_df.groupby("slot8h").agg(hl_8h=("hl_fr", "sum"), hl_prem=("hl_prem", "mean"), hl_n=("hl_fr", "size"))
    hl_g = hl_g[(hl_g["hl_n"] >= 7) & (hl_g.index <= pd.Timestamp(END_DT))]

    # BN funding cached
    bn_rows = json.loads((CACHE_DIR / f"bn_{coin}USDT.json").read_text(encoding="utf-8"))
    bn_df = pd.DataFrame({
        "ts_ms": [int(r["fundingTime"]) for r in bn_rows],
        "bn_8h": [float(r["fundingRate"]) for r in bn_rows],
    }).drop_duplicates("ts_ms").sort_values("ts_ms")
    bn_df["slot8h"] = pd.to_datetime(bn_df["ts_ms"], unit="ms", utc=True).dt.round("8h")
    bn_g = bn_df.groupby("slot8h").agg(bn_8h=("bn_8h", "last"))
    bn_g = bn_g[bn_g.index <= pd.Timestamp(END_DT)]

    # HL 8h candles cached
    hlc_rows = json.loads((CACHE_DIR / f"hl_c8h_{coin}.json").read_text(encoding="utf-8"))
    hl_p = pd.DataFrame({
        "slot8h": pd.to_datetime([int(r["T"]) + 1 for r in hlc_rows], unit="ms", utc=True).round("8h"),
        "hl_px": [float(r["c"]) for r in hlc_rows],
    }).drop_duplicates("slot8h").sort_values("slot8h").set_index("slot8h")["hl_px"]

    # BN 8h markPriceKlines cached
    bnm_rows = json.loads((CACHE_DIR / f"bn_m8h_{coin}USDT.json").read_text(encoding="utf-8"))
    bn_p = pd.DataFrame({
        "slot8h": pd.to_datetime([int(r[6]) + 1 for r in bnm_rows], unit="ms", utc=True).round("8h"),
        "bn_px": [float(r[4]) for r in bnm_rows],
    }).drop_duplicates("slot8h").sort_values("slot8h").set_index("slot8h")["bn_px"]

    # Bybit 8h funding cached
    bb_fp = CACHE_DIR / f"bb_{coin}USDT.json"
    if bb_fp.exists():
        bb_rows = json.loads(bb_fp.read_text(encoding="utf-8"))
        if bb_rows:
            bb_df = pd.DataFrame({
                "ts_ms": [int(r["fundingRateTimestamp"]) for r in bb_rows],
                "bb_8h": [float(r["fundingRate"]) for r in bb_rows],
            }).drop_duplicates("ts_ms").sort_values("ts_ms")
            bb_df["slot8h"] = pd.to_datetime(bb_df["ts_ms"], unit="ms", utc=True).dt.round("8h")
            bb_s = bb_df.groupby("slot8h")["bb_8h"].last()
        else:
            bb_s = pd.Series(dtype=float)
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
    assert int(m["ymd"].max()) < HOLDOUT_FIRST_YMD
    return m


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


def eval_cell(
    panel_map: dict[str, pd.DataFrame],
    target_bloque: str,
    diff_col: str,
    d24_col: str,
    thr: float,
    h_slots: int,
    h_lbl: str,
    use_real_price_leg: bool,
    label: str,
) -> dict[str, Any]:
    trades = []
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
            # Hard isolation assertions: zero HOLDOUT / TERMINAL
            assert blqs[i] == target_bloque and blqs[i + h_slots] == target_bloque
            assert int(ymds[i + h_slots]) < HOLDOUT_FIRST_YMD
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
    roe_2x = m7_mean / 100.0 * ann_factor / 2.0
    roe_3x = m7_mean / 100.0 * ann_factor / 3.0
    pl_arr = np.array([t["price_leg_bps"] for t in trades], float) if trades else np.array([0.0])
    ea = [t["net_m7"] for t in trades if t["yr"] <= 2024]
    la = [t["net_m7"] for t in trades if t["yr"] >= 2025]
    ea_m = round(float(np.mean(ea)), 2) if ea else None
    la_m = round(float(np.mean(la)), 2) if la else None
    wr_m7 = round(float(np.mean([t["net_m7"] > 0 for t in trades]) * 100.0), 2) if trades else 0.0
    max_ymd_out = int(max(t["ymd_out"] for t in trades)) if trades else 0
    assert max_ymd_out < HOLDOUT_FIRST_YMD

    # Frozen confirmation criteria
    both_ok = True
    if len(ea) >= 5 and (ea_m is not None and ea_m <= 0):
        both_ok = False
    if len(la) >= 5 and (la_m is not None and la_m <= 0):
        both_ok = False
    criterios = {
        "m7_gt_0": bool((sm7.get("mean_bps") or 0) > 0),
        "t_day_m7_ge_165": bool((sm7.get("t_day") or 0) >= 1.65),
        "ex3_day_gt_0": bool((sm7.get("ex3_day_bps") or 0) > 0),
        "roe_3x_gt_4_5": bool(roe_3x > 4.5),
        "pos_2024_and_2526": bool(both_ok),
    }

    return {
        "label": label,
        "bloque": target_bloque,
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
        "ea_2024_m7": ea_m,
        "n_2526": len(la),
        "la_2526_m7": la_m,
        "max_ymd_out": max_ymd_out,
        "holdout_touched": 0,
        "criterios": criterios,
        "confirma_rep": bool(all(criterios.values())) if target_bloque == "REP" else None,
    }


def main() -> None:
    t0 = time.time()
    print("=== HL vs BINANCE FUNDING ARB — DESC PARITY GATE + SINGLE FROZEN REP A5 ===", flush=True)
    panel_map = {c: load_panel(c) for c in COINS}
    print(f"  loaded {len(panel_map)} coins from local cache", flush=True)

    # --- STEP A: OBLIGATORY DESC PARITY GATE ---
    p72 = eval_cell(panel_map, "DESC", "diff_hl_bn", "diff_hl_bn_24h", 3.0, 9, "72H", True, "HL_BN_THR3_H72H_DESC")
    p7d = eval_cell(panel_map, "DESC", "diff_hl_bn", "diff_hl_bn_24h", 3.0, 21, "7D", True, "HL_BN_THR3_H7D_DESC")
    parity_ok = (p72["n_ops"] == 528 and p72["net_m7_bps"] == 18.6 and p7d["n_ops"] == 326 and p7d["net_m7_bps"] == 36.9)
    print(f"  [PARITY 72H] n={p72['n_ops']} (tgt 528) M7={p72['net_m7_bps']} (tgt 18.6)", flush=True)
    print(f"  [PARITY  7D] n={p7d['n_ops']} (tgt 326) M7={p7d['net_m7_bps']} (tgt 36.9)", flush=True)
    if not parity_ok:
        print("ABORT: DESC parity mismatch! REP NOT READ.", flush=True)
        raise SystemExit(2)
    print("  [PARITY PASS] exact match (diff=0.000)", flush=True)

    # --- STEP B: SINGLE FROZEN REP A5 READING (ZERO HOLDOUT / HOLDOUT_SELLADO) ---
    r72 = eval_cell(panel_map, "REP", "diff_hl_bn", "diff_hl_bn_24h", 3.0, 9, "72H", True, "HL_BN_THR3_H72H_REP")
    r7d = eval_cell(panel_map, "REP", "diff_hl_bn", "diff_hl_bn_24h", 3.0, 21, "7D", True, "HL_BN_THR3_H7D_REP")
    # Secondary confirmation: HL vs Bybit funding-only in REP
    b72 = eval_cell(panel_map, "REP", "diff_hl_bb", "diff_hl_bb_24h", 3.0, 9, "72H", False, "HL_BB_THR3_H72H_REP")
    b7d = eval_cell(panel_map, "REP", "diff_hl_bb", "diff_hl_bb_24h", 3.0, 21, "7D", False, "HL_BB_THR3_H7D_REP")

    print("\n=== REP A5 RESULTS (STRICT ENTRY & EXIT IN REP, ZERO HOLDOUT) ===", flush=True)
    for r in (r72, r7d, b72, b7d):
        print(
            f"  {r['label']:22s} | ops={r['n_ops']:3d} d={r['n_days']:2d} WR={r['wr_m7_pct']:5.1f}% | "
            f"fund={r['fund_bps']:+6.2f} px={r['price_leg_mean_bps']:+5.2f}(p5={r['price_leg_p5_bps']:+6.2f}) | "
            f"M7={r['net_m7_bps']:+6.2f} (t={r['t_day_m7']:+5.2f}, ex3={r['ex3_day_m7']}) | "
            f"T19={r['net_t19_bps']:+6.2f} | ROE(2x/3x)={r['ann_roe_2x_m7_pct']:+4.1f}%/{r['ann_roe_3x_m7_pct']:+4.1f}% | "
            f"24/25={r['ea_2024_m7']}(n={r['n_2024']})/{r['la_2526_m7']}(n={r['n_2526']}) | CONFIRMA={r['confirma_rep']}",
            flush=True,
        )

    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "particion": "PARIDAD DESC + LECTURA UNICA REP A5 (< 2026-09-30T22:00:00Z); CERO HOLDOUT / HOLDOUT_SELLADO",
        "elapsed_s": round(time.time() - t0, 2),
        "parity_exact": True,
        "desc_ref": {"HL_BN_THR3_H72H": p72, "HL_BN_THR3_H7D": p7d},
        "rep_primary": {"HL_BN_THR3_H72H": r72, "HL_BN_THR3_H7D": r7d},
        "rep_secondary_bybit": {"HL_BB_THR3_H72H": b72, "HL_BB_THR3_H7D": b7d},
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nWROTE {OUT_JSON} ({OUT_JSON.stat().st_size:,} B) in {payload['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
