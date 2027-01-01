#!/usr/bin/env python3
"""E0 Modulo oportunista de PICOS de funding en las 58 ALTCOINS cacheadas (SOLO DESC A5 2025-2026-09)."""
from __future__ import annotations

import datetime as dt
import json
import math
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

import e0_hl_bn_altcoins_desc as base

OUT_JSON = Path(__file__).resolve().parent / "E0_SPIKES_58ALTCOINS_DESC.json"


def spike_decay(panel_map: dict[str, pd.DataFrame], thr: float) -> dict[str, Any]:
    buckets: dict[int, list[float]] = {k: [] for k in range(1, 10)}
    for c, m in panel_map.items():
        diff = m["diff_hl_bn"].to_numpy(float)
        yms = m["ym"].to_numpy(np.int32)
        n = len(m)
        i = 1
        while i < n - 10:
            if yms[i] != yms[i + 9]:
                i += 1
                continue
            dt_h = float((m.index[i + 9] - m.index[i]).total_seconds() / 3600.0)
            if abs(dt_h - 72.0) > 1.0:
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
        s += float(np.mean(buckets[k])) if buckets[k] else 0.0
        cum[f"0..{k*8}h"] = round(s, 2)
    return {"thr_bp": thr, "n_spikes": len(buckets[1]), "slot_mean_bp": means, "cum_fund_bp": cum}


def run_rule(
    panel_map: dict[str, pd.DataFrame],
    sig_col: str,
    thr: float,
    h_slots: int,
    dynamic_exit_bp: float | None,
    label: str,
    total_days: int,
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
    ann_mult = 365.0 / total_days
    # 5-slot concurrent cap, conservative 3x cushion per side (notional/trade = E/15) vs 1x (E/5)
    extra_apr_m12_1x = (float(df["m12"].sum()) / 100.0) * ann_mult / 5.0
    extra_apr_m12_3x = (float(df["m12"].sum()) / 100.0) * ann_mult / 15.0
    extra_apr_m7_3x = (float(df["m7"].sum()) / 100.0) * ann_mult / 15.0
    y25 = df[df["yr"] == 2025]["m12"]
    y26 = df[df["yr"] == 2026]["m12"]
    return {
        "label": label,
        "n_ops": int(len(df)),
        "ops_per_month": round(len(df) / len(base.DESC_YM), 1),
        "n_coins": int(df["coin"].nunique()),
        "avg_hold_h": round(float(df["hold_h"].mean()), 1),
        "wr_m12_pct": round(float((df["m12"] > 0).mean() * 100.0), 1),
        "fund_bps": round(float(df["fund"].mean()), 2),
        "px_bps": round(float(df["px"].mean()), 2),
        "px_p5_bps": round(float(np.percentile(df["px"], 5)), 2),
        "px_min_bps": round(float(df["px"].min()), 2),
        "m7_bps": m7_m,
        "t_day_m7": m7_t,
        "ex3_day_m7": m7_ex3,
        "m12_bps": m12_m,
        "t_day_m12": m12_t,
        "ex3_day_m12": m12_ex3,
        "t24_bps": t24_m,
        "extra_apr_m7_3x_pct": round(extra_apr_m7_3x, 2),
        "extra_apr_m12_1x_pct": round(extra_apr_m12_1x, 2),
        "extra_apr_m12_3x_pct": round(extra_apr_m12_3x, 2),
        "y25_m12": round(float(y25.mean()), 2) if len(y25) else None,
        "n_y25": int(len(y25)),
        "y26_m12": round(float(y26.mean()), 2) if len(y26) else None,
        "n_y26": int(len(y26)),
    }


def main() -> None:
    t0 = time.time()
    panel_map = {}
    for c in base.ALTCOINS:
        m = base.load_panel(c)
        if m is not None:
            panel_map[c] = m
    total_days = len({int(y) for m in panel_map.values() for y in m["ymd"].unique()})
    print(f"=== E0 PICOS DE FUNDING EN {len(panel_map)} ALTCOINS (DESC 2025-2026-09: {total_days} dias) ===", flush=True)

    decays = [spike_decay(panel_map, t) for t in (5.0, 8.0, 12.0, 20.0)]
    print("\n--- CURVA DE DECAIMIENTO (bp de funding en slots +8h..+72h) ---", flush=True)
    for d in decays:
        print(f"  thr>={d['thr_bp']:4.1f}bp (n={d['n_spikes']:4d}) | slot: {d['slot_mean_bp']}", flush=True)
        print(f"                    | cum : {d['cum_fund_bp']}", flush=True)

    rules = [
        run_rule(panel_map, "diff_hl_bn", 5.0, 3, None, "S1_THR5_24H", total_days),
        run_rule(panel_map, "diff_hl_bn", 5.0, 9, None, "S1_THR5_72H", total_days),
        run_rule(panel_map, "diff_hl_bn", 8.0, 3, None, "S1_THR8_24H", total_days),
        run_rule(panel_map, "diff_hl_bn", 8.0, 6, None, "S1_THR8_48H", total_days),
        run_rule(panel_map, "diff_hl_bn", 8.0, 9, None, "S1_THR8_72H", total_days),
        run_rule(panel_map, "diff_hl_bn", 12.0, 3, None, "S1_THR12_24H", total_days),
        run_rule(panel_map, "diff_hl_bn", 12.0, 9, None, "S1_THR12_72H", total_days),
        run_rule(panel_map, "diff_hl_bn", 20.0, 3, None, "S1_THR20_24H", total_days),
        run_rule(panel_map, "diff_hl_bn", 20.0, 9, None, "S1_THR20_72H", total_days),
        run_rule(panel_map, "diff_hl_bn", 8.0, 21, 2.0, "S1_THR8_DECAY2_C7D", total_days),
        run_rule(panel_map, "diff_hl_bn", 12.0, 21, 2.0, "S1_THR12_DECAY2_C7D", total_days),
        run_rule(panel_map, "diff_hl_bn_24h", 5.0, 21, 2.0, "D24_THR5_DECAY2_C7D", total_days),
        run_rule(panel_map, "diff_hl_bn_24h", 8.0, 21, 2.0, "D24_THR8_DECAY2_C7D", total_days),
    ]
    print("\n--- REGLAS OPORTUNISTAS 58 ALTCOINS (M7=7bp, M12=12bp, T24=24bp; caja ociosa 4,5% T-bills) ---", flush=True)
    for r in rules:
        if r["n_ops"] == 0:
            continue
        print(
            f"  {r['label']:20s} | ops={r['n_ops']:4d} ({r['ops_per_month']:5.1f}/m) c={r['n_coins']:2d} h={r['avg_hold_h']:4.1f}h WR12={r['wr_m12_pct']:4.1f}% | "
            f"fund={r['fund_bps']:+6.2f} px={r['px_bps']:+5.2f}(p5={r['px_p5_bps']:+6.2f}) | "
            f"M7={r['m7_bps']:+6.2f}(t={r['t_day_m7']:+5.2f}) | M12={r['m12_bps']:+6.2f}(t={r['t_day_m12']:+5.2f}, ex3={r['ex3_day_m12']}) T24={r['t24_bps']:+6.2f} | "
            f"extraAPR_m12(1x/3x)={r['extra_apr_m12_1x_pct']:+5.2f}%/{r['extra_apr_m12_3x_pct']:+4.2f}% | "
            f"25/26={r['y25_m12']}/{r['y26_m12']}",
            flush=True,
        )

    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "total_desc_days": total_days,
        "elapsed_s": round(time.time() - t0, 2),
        "decays": decays,
        "rules": rules,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nWROTE {OUT_JSON} ({OUT_JSON.stat().st_size:,} B) in {payload['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
