#!/usr/bin/env python3
"""Deep statistical, placebo, plateau, and prop audit over Kaggle + Local DESC results."""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np

BASE = Path(r"E:\EdgeLab-wt-s2i-neon-kaggle-20261221\docs\research\s2i_neon_temporada")
kj = json.loads((BASE / "RESULTADOS_KAGGLE.json").read_text(encoding="utf-8"))
lj = json.loads((BASE / "RESULTADOS_LOCAL_INTL.json").read_text(encoding="utf-8"))

k_ok = [r for r in kj["all_results"] if r.get("status") == "OK"]
l_ok = [r for r in lj["all_results"] if r.get("status") == "OK"]


def bh(ps):
    p = np.clip(np.asarray(ps, float), 0.0, 1.0)
    o = np.argsort(p, kind="mergesort")
    po = p[o]
    rk = np.arange(1, len(p) + 1, dtype=float)
    qo = np.minimum.accumulate(np.clip(len(p) * po / rk, 0.0, 1.0)[::-1])[::-1]
    q = np.empty_like(qo)
    q[o] = qo
    return q


# Deduplicate exact duplicate alias (exWedThu == MonTueFri)
k_dedup = [r for r in k_ok if not r["id"].endswith("_exWedThu") and "exWedThu" not in r["id"]]
l_dedup = [r for r in l_ok if "exWedThu" not in r["id"]]

print(f"KAGGLE: total={kj['total_trials']}, valid={len(k_ok)}, dedup={len(k_dedup)}, elapsed={kj['elapsed_sec']}s")
print(f"LOCAL : total={lj['total_trials']}, valid={len(l_ok)}, dedup={len(l_dedup)}, elapsed={lj['elapsed_sec']}s")

# Recompute BH on dedup Kaggle and on combined (Kaggle + Local non-DEU)
q_kd = bh([r["p_boot"] for r in k_dedup])
q_kd_pc = bh([r["p_placebo_circ"] for r in k_dedup])
for r, qb, qp in zip(k_dedup, q_kd, q_kd_pc):
    r["q_dedup_boot"] = round(float(qb), 4)
    r["q_dedup_pc"] = round(float(qp), 4)

print(f"Min q_dedup_boot (Kaggle {len(k_dedup)}): {min(q_kd):.4f} | Min q_dedup_pc: {min(q_kd_pc):.4f}")

print("\n=== 1. KAGGLE SUMMARY BY FAMILY ===")
for fm in sorted({r["family"] for r in k_dedup}):
    sub = [r for r in k_dedup if r["family"] == fm]
    pos = sum(1 for r in sub if r["net_R"] > 0)
    adv = sum(1 for r in sub if r["net_adv_R"] > 0)
    sh07 = sum(1 for r in sub if r["sharpe"] >= 0.70)
    best = max(sub, key=lambda x: x["sharpe"])
    print(
        f"  {fm:13s}: n={len(sub):3d} | net>0:{pos:3d} adv>0:{adv:3d} Sh>=0.7:{sh07:2d} | "
        f"best={best['id']} (Sh={best['sharpe']:+.2f} no3={best['sharpe_no3']:+.2f} net={best['net_R']:+.4f} "
        f"non={best['non_season_R']} pl3={best['pl3w_R']} p={best['p_boot']:.3f} pPC={best['p_placebo_circ']:.3f} p3w={best['p_placebo_3w']:.3f})"
    )

print("\n=== 2. ALL KAGGLE DEDUP STRICT SURVIVORS (FULL METRICS) ===")
surv_k = [
    r for r in sorted(k_dedup, key=lambda x: x["sharpe"], reverse=True)
    if r["net_R"] > 0 and r["net_adv_R"] > 0 and r["sharpe"] >= 0.60 and r["sharpe_no3"] >= 0.35
    and (r["net_2022_2026"] is not None and r["net_2022_2026"] > 0)
    and (r["p_placebo_circ"] < 0.05 or r["p_placebo_3w"] < 0.05)
]
for r in surv_k:
    print(
        f"  {r['id']:42s} | ops={r['ops']:3d}({r['ops_mes']:4.1f}/m) | gr={r['gross_R']:+.4f} co={r['cost_R']:.4f} "
        f"net={r['net_R']:+.4f} adv={r['net_adv_R']:+.4f} Rm={r['R_mes']:+.3f} | Sh={r['sharpe']:+.2f} no3={r['sharpe_no3']:+.2f} "
        f"| 22+={r['net_2022_2026']:+.4f}(Sh={r['sharpe_2022_2026']}) | non={r['non_season_R']} pl3={r['pl3w_R']} "
        f"| p={r['p_boot']:.3f} pPC={r['p_placebo_circ']:.3f} p3w={r['p_placebo_3w']:.3f} qB={r['q_dedup_boot']:.3f} "
        f"| wD={r['worst_day_R']:+.2f} wM={r['worst_month_R']:+.2f} MDD={r['mdd_R']:.2f} yr={r['pos_years']}"
    )

print("\n=== 3. PLATEAU CHECK A: DEUIDXEUR WINDOWS x DOW (F1 + F2) ===")
for r in k_dedup:
    if r["market"] == "DEUIDXEUR" and r["family"] in ("F1_WINDOW", "F2_DOW"):
        w = r["meta"]["win"]
        if w in ("0800_2155", "0900_2155", "1430_2155", "1530_2155", "1730_2155", "0900_1725"):
            if r["meta"]["dow"] in ("ALL", "MonTue", "Tue", "TueFri", "MonTueFri", "Fri", "exWed"):
                print(
                    f"  {r['id']:36s} | ops={r['ops']:3d} | net={r['net_R']:+.4f} adv={r['net_adv_R']:+.4f} "
                    f"| Sh={r['sharpe']:+.2f} no3={r['sharpe_no3']:+.2f} | 22+={str(r['net_2022_2026']):>7s} "
                    f"| non={str(r['non_season_R']):>7s} pl3={str(r['pl3w_R']):>7s} | p={r['p_boot']:.3f} pPC={r['p_placebo_circ']:.3f} p3w={r['p_placebo_3w']:.3f}"
                )

print("\n=== 4. PLATEAU CHECK B: US FUTURES (RTY, ES, NQ, YM, EMD, US5) FULL & GLOBEX x DOW ===")
for r in k_dedup:
    if r["market"] in ("RTY", "ES", "NQ", "YM", "EMD", "US5") and r["family"] in ("F1_WINDOW", "F2_DOW"):
        if r["meta"]["win"] in ("FULL_1805_1635", "GLOBEX_1805_0925", "RTH_0930_1555") and r["meta"]["stop"] == 1.5:
            if r["meta"].get("dow", "ALL") in ("ALL", "MonTue", "MonTueFri", "exWed"):
                print(
                    f"  {r['id']:36s} | ops={r['ops']:4d} | net={r['net_R']:+.4f} adv={r['net_adv_R']:+.4f} "
                    f"| Sh={r['sharpe']:+.2f} no3={r['sharpe_no3']:+.2f} | 22+={str(r['net_2022_2026']):>7s} "
                    f"| non={str(r['non_season_R']):>7s} pl3={str(r['pl3w_R']):>7s} | p={r['p_boot']:.3f} pPC={r['p_placebo_circ']:.3f} p3w={r['p_placebo_3w']:.3f}"
                )

print("\n=== 5. PLATEAU CHECK C: LOCAL INTL4 + BASKETS + NKD ===")
for r in l_dedup:
    if (
        r["id"].startswith("BASKET_") and r["meta"]["dow"] in ("ALL", "MonTue", "TueFri", "MonTueFri", "exWed") and r["meta"]["state"] == "NONE"
    ) or (
        r["market"] in ("FRAIDXEUR", "JPNIDXJPY", "AUSIDXAUD") and r["meta"]["dow"] in ("ALL", "MonTue", "TueFri", "MonTueFri") and r["meta"]["state"] == "NONE"
    ):
        print(
            f"  {r['id']:44s} | ops={r['ops']:3d}({r['ops_mes']:4.1f}/m) | net={r['net_R']:+.4f} adv={r['net_adv_R']:+.4f} "
            f"| Sh={r['sharpe']:+.2f} no3={r['sharpe_no3']:+.2f} | 22+={str(r['net_2022_2026']):>7s} "
            f"| pl3={str(r['pl3w_R']):>7s} | p={r['p_boot']:.3f} pPC={r['p_placebo_circ']:.3f} p3w={r['p_placebo_3w']:.3f} mk={r.get('markets_pos','-')}"
        )

print("\n=== 6. LOCAL NKD (ALL 20 VARIANTS) ===")
for r in l_dedup:
    if r["market"] == "NKD":
        print(
            f"  {r['id']:36s} | ops={r['ops']:4d} | gr={r['gross_R']:+.4f} co={r['cost_R']:.4f} net={r['net_R']:+.4f} "
            f"| Sh={r['sharpe']:+.2f} no3={r['sharpe_no3']:+.2f} | 22+={str(r['net_2022_2026']):>7s} | pPC={r['p_placebo_circ']:.3f}"
        )

print("\n=== 7. TOP F4 STATE FILTERS & F5 TRIGGERS & F6 INTRACONF IN KAGGLE ===")
for fm in ("F4_STATE", "F5_TRIGGER", "F6_INTRACONF", "F3_SUBSEASON"):
    sub = sorted([r for r in k_dedup if r["family"] == fm], key=lambda x: x["sharpe"], reverse=True)[:8]
    print(f"  -- {fm} top 8 --")
    for r in sub:
        print(
            f"    {r['id']:44s} | ops={r['ops']:4d} | net={r['net_R']:+.4f} adv={r['net_adv_R']:+.4f} "
            f"| Sh={r['sharpe']:+.2f} no3={r['sharpe_no3']:+.2f} | 22+={str(r['net_2022_2026']):>7s} "
            f"| non={str(r['non_season_R']):>7s} pl3={str(r['pl3w_R']):>7s} | p={r['p_boot']:.3f} pPC={r['p_placebo_circ']:.3f} p3w={r['p_placebo_3w']:.3f} MDD={r['mdd_R']:.2f}"
        )
