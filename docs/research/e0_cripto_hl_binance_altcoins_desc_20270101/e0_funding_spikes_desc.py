#!/usr/bin/env python3
"""E0 Modulo oportunista de PICOS de funding (HL vs Binance, 23 mayores).

SOLO DESC A5 (2024-01-01 .. 2026-09-30T22:00:00Z, entrada Y salida estrictas en DESC).
CERO REP, CERO HOLDOUT, CERO POST_20260930.
Mide:
1) Curva de decaimiento del spike (slot +1 .. +9) cuando |diff(t)| >= 5, 8, 12 bp/8h.
2) Estrategia oportunista de rafaga corta (H in {8h, 24h, 48h, 72h} y EXIT_DECAY < 2 bp).
3) Retorno real sobre capital con caja ociosa en T-bills (4,5% anual) vs margen 3x.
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

OUT_JSON = Path(__file__).resolve().parent / "E0_SPIKES_23MAJORS_DESC.json"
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
    hl_rows = json.loads((CACHE_DIR / f"hl_{coin}.json").read_text(encoding="utf-8"))
    hl_df = pd.DataFrame({
        "ts_ms": [int(r["time"]) for r in hl_rows],
        "hl_fr": [float(r["fundingRate"]) for r in hl_rows],
    }).drop_duplicates("ts_ms").sort_values("ts_ms")
    hl_df["slot8h"] = pd.to_datetime(hl_df["ts_ms"], unit="ms", utc=True).dt.ceil("8h")
    hl_g = hl_df.groupby("slot8h").agg(hl_8h=("hl_fr", "sum"), hl_n=("hl_fr", "size"))
    hl_g = hl_g[(hl_g["hl_n"] >= 7) & (hl_g.index <= pd.Timestamp(END_DT))]

    bn_rows = json.loads((CACHE_DIR / f"bn_{coin}USDT.json").read_text(encoding="utf-8"))
    bn_df = pd.DataFrame({
        "ts_ms": [int(r["fundingTime"]) for r in bn_rows],
        "bn_8h": [float(r["fundingRate"]) for r in bn_rows],
    }).drop_duplicates("ts_ms").sort_values("ts_ms")
    bn_df["slot8h"] = pd.to_datetime(bn_df["ts_ms"], unit="ms", utc=True).dt.round("8h")
    bn_g = bn_df.groupby("slot8h").agg(bn_8h=("bn_8h", "last"))
    bn_g = bn_g[bn_g.index <= pd.Timestamp(END_DT)]

    hlc_rows = json.loads((CACHE_DIR / f"hl_c8h_{coin}.json").read_text(encoding="utf-8"))
    hl_p = pd.DataFrame({
        "slot8h": pd.to_datetime([int(r["T"]) + 1 for r in hlc_rows], unit="ms", utc=True).round("8h"),
        "hl_px": [float(r["c"]) for r in hlc_rows],
    }).drop_duplicates("slot8h").sort_values("slot8h").set_index("slot8h")["hl_px"]

    bnm_rows = json.loads((CACHE_DIR / f"bn_m8h_{coin}USDT.json").read_text(encoding="utf-8"))
    bn_p = pd.DataFrame({
        "slot8h": pd.to_datetime([int(r[6]) + 1 for r in bnm_rows], unit="ms", utc=True).round("8h"),
        "bn_px": [float(r[4]) for r in bnm_rows],
    }).drop_duplicates("slot8h").sort_values("slot8h").set_index("slot8h")["bn_px"]

    m = hl_g.join(bn_g, how="inner").join(hl_p, how="inner").join(bn_p, how="inner").sort_index()
    m["ymd"] = (m.index.year * 10000 + m.index.month * 100 + m.index.day).astype(np.int32)
    m["bloque"] = m["ymd"].map(bloque_ymd)
    m["diff"] = (m["hl_8h"] - m["bn_8h"]) * 10_000.0
    m["diff_24h"] = m["diff"].rolling(3, min_periods=3).mean()
    assert int(m["ymd"].max()) < HOLDOUT_FIRST_YMD
    return m


def spike_decay(panel_map: dict[str, pd.DataFrame], thr: float) -> dict[str, Any]:
    buckets: dict[int, list[float]] = {k: [] for k in range(1, 10)}
    for c, m in panel_map.items():
        diff = m["diff"].to_numpy(float)
        blqs = m["bloque"].to_numpy()
        n = len(m)
        i = 1
        while i < n - 10:
            if blqs[i] != "DESC" or blqs[i + 9] != "DESC":
                i += 1
                continue
            if abs(diff[i]) >= thr:
                side = 1.0 if diff[i] > 0 else -1.0
                for k in range(1, 10):
                    if np.isfinite(diff[i + k]):
                        buckets[k].append(float(side * diff[i + k]))
                i += 9
            else:
                i += 1
    means = {f"+{k*8}h": round(float(np.mean(v)), 2) for k, v in buckets.items() if v}
    cum = {}
    s = 0.0
    for k in range(1, 10):
        val = float(np.mean(buckets[k])) if buckets[k] else 0.0
        s += val
        cum[f"0..{k*8}h"] = round(s, 2)
    return {"thr_bp": thr, "n_spikes": len(buckets[1]), "slot_mean_bp": means, "cum_fund_bp": cum}


def run_spike_rule(
    panel_map: dict[str, pd.DataFrame],
    sig_col: str,
    thr: float,
    h_slots: int,
    dynamic_exit_bp: float | None,
    label: str,
    total_desc_days: int,
) -> dict[str, Any]:
    trades = []
    for c, m in panel_map.items():
        diff = m["diff"].to_numpy(float)
        sig = m[sig_col].to_numpy(float)
        hl_px = m["hl_px"].to_numpy(float)
        bn_px = m["bn_px"].to_numpy(float)
        ymds = m["ymd"].to_numpy(np.int32)
        blqs = m["bloque"].to_numpy()
        n = len(m)
        i = 3
        while i < n - h_slots:
            if blqs[i] != "DESC" or blqs[i + h_slots] != "DESC":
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
            fut_diff = diff[i + 1:i + 1 + exit_k]
            if np.isnan(fut_diff).any():
                i += 1
                continue
            fund = float(side * fut_diff.sum())
            hl_ret = (hl_px[i + exit_k] / hl_px[i] - 1.0) * 10_000.0
            bn_ret = (bn_px[i + exit_k] / bn_px[i] - 1.0) * 10_000.0
            px = float(side * (-hl_ret + bn_ret))
            gross = fund + px
            trades.append({
                "coin": c,
                "ymd": int(ymds[i]),
                "yr": int(ymds[i]) // 10000,
                "hold_h": exit_k * 8,
                "fund": fund,
                "px": px,
                "m7": gross - 7.0,
                "t19": gross - 19.0,
            })
            i += exit_k

    if not trades:
        return {"label": label, "n_ops": 0}
    df = pd.DataFrame(trades)
    g = df.groupby("ymd")["m7"].mean()
    sd = float(g.std(ddof=1)) if len(g) > 1 else 0.0
    t_d = float(g.mean() / (sd / math.sqrt(len(g)))) if (len(g) >= 3 and sd > 0) else 0.0
    ex3 = float(np.sort(g.to_numpy())[:-3].mean()) if len(g) > 5 else None
    y24 = df[df["yr"] <= 2024]["m7"]
    y25 = df[df["yr"] >= 2025]["m7"]
    # Blended opportunistic portfolio estimate (max 5 concurrent slots, 20% capital/slot, 3x margin -> idle stays in 4.5% T-bills)
    # Per-trade bps on notional -> on 1/5 capital with 3x margin = bps * 0.20 / 3.0? Wait: margin = notional/3, so 100% notional = 3x equity; with 5 slots max, each slot uses 1/5 of total equity = 3/5 of equity in notional -> 0.60x notional!
    # More conservatively: allocate 100% equity across max N=5 concurrent slots at 2x leverage (so 1x notional per slot / 5 = 0.20x notional? No: 1 slot equity = E/5, notional per side = E/5 -> total notional 2x*(E/5) -> pnl = (bps/1e4) * (E/5)). With 3x cushion: pnl = (bps/1e4) * (E / (5*1.5)) -> just report exact annual % per 1 slot of notional & blended with 5-slot cap!
    sum_m7_bps = float(df["m7"].sum())
    ann_mult = 365.0 / total_desc_days
    # Total equity = 3x margin per leg pair across K=5 concurrent slots -> notional per trade = Equity / 15 -> actually 1 unit of equity holds 1/3 notional of 1 position if 100% committed to 1 pos.
    # For K=5 slots, notional per slot = Equity / (5 * 3) = Equity/15 (very conservative 3x cushion per side, idle earns 4.5%).
    inc_apr_5slot_3x = (sum_m7_bps / 100.0) * ann_mult / 15.0
    inc_apr_5slot_1x = (sum_m7_bps / 100.0) * ann_mult / 5.0
    avg_hold_h = float(df["hold_h"].mean())
    return {
        "label": label,
        "n_ops": int(len(df)),
        "ops_per_month": round(len(df) / (total_desc_days / 30.4375), 1),
        "n_days": int(len(g)),
        "avg_hold_h": round(avg_hold_h, 1),
        "wr_m7_pct": round(float((df["m7"] > 0).mean() * 100.0), 1),
        "fund_bps": round(float(df["fund"].mean()), 2),
        "px_bps": round(float(df["px"].mean()), 2),
        "px_p5_bps": round(float(np.percentile(df["px"], 5)), 2),
        "m7_bps": round(float(df["m7"].mean()), 2),
        "t_day_m7": round(t_d, 3),
        "ex3_day_m7": round(ex3, 2) if ex3 is not None else None,
        "t19_bps": round(float(df["t19"].mean()), 2),
        "inc_apr_5slot_3x_pct": round(inc_apr_5slot_3x, 2),
        "inc_apr_5slot_1x_pct": round(inc_apr_5slot_1x, 2),
        "y24_m7": round(float(y24.mean()), 2) if len(y24) else None,
        "n_y24": int(len(y24)),
        "y25_m7": round(float(y25.mean()), 2) if len(y25) else None,
        "n_y25": int(len(y25)),
    }


def main() -> None:
    t0 = time.time()
    panel_map = {c: load_panel(c) for c in COINS}
    all_desc_days = sorted({int(y) for m in panel_map.values() for y in m.loc[m["bloque"] == "DESC", "ymd"].unique()})
    total_desc_days = len(all_desc_days)
    print(f"=== E0 MODULO OPORTUNISTA DE PICOS DE FUNDING (23 MAYORES, SOLO DESC: {total_desc_days} dias) ===", flush=True)

    decays = [spike_decay(panel_map, t) for t in (5.0, 8.0, 12.0)]
    print("\n--- CURVA DE DECAIMIENTO DEL SPIKE (bp de funding en slots futuros +8h..+72h) ---", flush=True)
    for d in decays:
        print(f"  thr>={d['thr_bp']:4.1f}bp (n={d['n_spikes']:4d}) | slot: {d['slot_mean_bp']}", flush=True)
        print(f"                    | cum : {d['cum_fund_bp']}", flush=True)

    rules = [
        # Single-slot spike rules (fast burst)
        run_spike_rule(panel_map, "diff", 5.0, 3, None, "S1_THR5_24H", total_desc_days),
        run_spike_rule(panel_map, "diff", 5.0, 6, None, "S1_THR5_48H", total_desc_days),
        run_spike_rule(panel_map, "diff", 5.0, 9, None, "S1_THR5_72H", total_desc_days),
        run_spike_rule(panel_map, "diff", 8.0, 3, None, "S1_THR8_24H", total_desc_days),
        run_spike_rule(panel_map, "diff", 8.0, 6, None, "S1_THR8_48H", total_desc_days),
        run_spike_rule(panel_map, "diff", 8.0, 9, None, "S1_THR8_72H", total_desc_days),
        run_spike_rule(panel_map, "diff", 12.0, 3, None, "S1_THR12_24H", total_desc_days),
        run_spike_rule(panel_map, "diff", 12.0, 9, None, "S1_THR12_72H", total_desc_days),
        # Dynamic exit rules (exit when funding collapses < 2 bp)
        run_spike_rule(panel_map, "diff", 8.0, 21, 2.0, "S1_THR8_DECAY2_C7D", total_desc_days),
        run_spike_rule(panel_map, "diff", 12.0, 21, 2.0, "S1_THR12_DECAY2_C7D", total_desc_days),
        run_spike_rule(panel_map, "diff_24h", 5.0, 21, 2.0, "D24_THR5_DECAY2_C7D", total_desc_days),
        run_spike_rule(panel_map, "diff_24h", 8.0, 21, 2.0, "D24_THR8_DECAY2_C7D", total_desc_days),
    ]
    print("\n--- REGLAS OPORTUNISTAS (caja ociosa 4,5% T-bills; APR_inc = extra encima de T-bills) ---", flush=True)
    for r in rules:
        if r["n_ops"] == 0:
            continue
        print(
            f"  {r['label']:20s} | ops={r['n_ops']:4d} ({r['ops_per_month']:4.1f}/m) h={r['avg_hold_h']:4.1f}h WR={r['wr_m7_pct']:4.1f}% | "
            f"fund={r['fund_bps']:+6.2f} px={r['px_bps']:+5.2f}(p5={r['px_p5_bps']:+6.2f}) | "
            f"M7={r['m7_bps']:+6.2f}(t={r['t_day_m7']:+5.2f}, ex3={r['ex3_day_m7']}) T19={r['t19_bps']:+6.2f} | "
            f"extraAPR(1x/3x)={r['inc_apr_5slot_1x_pct']:+4.2f}%/{r['inc_apr_5slot_3x_pct']:+4.2f}% | "
            f"24/25={r['y24_m7']}(n={r['n_y24']})/{r['y25_m7']}(n={r['n_y25']})",
            flush=True,
        )

    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "particion": "SOLO DESC A5 (2024-01..2026-09-30T22:00:00Z); CERO REP/HOLDOUT",
        "total_desc_days": total_desc_days,
        "elapsed_s": round(time.time() - t0, 2),
        "decays": decays,
        "rules": rules,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nWROTE {OUT_JSON} ({OUT_JSON.stat().st_size:,} B) in {payload['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
