#!/usr/bin/env python3
"""Forensic analyzer for RESULTADOS_KAGGLE.json and RESULTADOS_NKD_LOCAL.json."""
import json
from pathlib import Path
import numpy as np

BASE = Path(__file__).resolve().parent
d = json.loads((BASE / "kaggle_out" / "RESULTADOS_KAGGLE.json").read_text(encoding="utf-8"))
res = d["all_results"]

print(f"=== META: N_total={d['n_trials_total']}, N_valid={d['n_trials_valid']}, elapsed={d['elapsed_sec']}s, shortlist={d['shortlist_count']} ===")
print("\n=== 1. FAMILY SUMMARY ===")
for fam, s in d["family_summary"].items():
    print(f"{fam:22s} n={s['n']:3d} q10={s['n_q10']:3d} q10_22={s['n_q10_22']:2d} medSh={s['med_sh']:+.2f} med22={s['med_sh22']:+.2f} | best={s['best_id']} (Sh={s['best_sh']:+.2f}, 22Sh={s['best_sh22']:+.2f}, wm={s['best_wm']:+.2f})")

def show(title, items, limit=25):
    print(f"\n=== {title} ({len(items)}) ===")
    for x in items[:limit]:
        pm = x.get("por_mercado", {})
        pm_s = " ".join(f"{k}:{v:+.2f}" for k, v in pm.items())
        print(
            f"{x['id']:44s} ops={x['ops']:4d} d/m={x['dias_mes']:4.2f} sh/s={x['disparos_ses']:4.2f} "
            f"netB={x['neto_base_op']:+.3f} netH={x['neto_hor_op']:+.3f} RmH={x['R_mes_hor']:+.3f} "
            f"ShH={x['sharpe_hor']:+.2f} no3={x['sharpe_no3_hor']:+.2f} "
            f"22Rm={x['R_mes_2022_hor']:+.3f} 22Sh={x['sharpe_2022_hor']:+.2f} "
            f"wm={x['worst_month_R']:+.2f} wd={x['worst_day_R']:+.2f} mdd={x['mdd_R']:4.2f} "
            f"q={x['q_bh_hor']:.3f} pl={x['p_placebo_hor']:.3f} [{pm_s}]"
        )

# 2. H1 Window Anatomy (IBS10)
show("H1 WINDOW ANATOMY (IBS10)", [x for x in res if x["family"] == "H1_WINDOW_BASE" and x["meta"].get("th") == 0.10], 35)

# 3. H6 GIRO dose-response (V5 M60 T3 IBS10 across atr=0.20..0.50)
show("H6 GIRO DOSE-RESPONSE (IBS10, V5 M60 T3)", [x for x in res if x["family"] == "H6_TRIGGER_GIRO" and x["meta"].get("th") == 0.10 and x["meta"].get("velas") == 5 and x["meta"].get("mem") == 60 and x["meta"].get("tope") == 3], 20)

# 4. H6 REENT (blind re-entry control)
show("H6 BLIND RE-ENTRY CONTROL (inmediata)", sorted([x for x in res if x["family"] == "H6_TRIGGER_REENT"], key=lambda x: x["sharpe_hor"], reverse=True), 20)

# 5. H6 VWAP plateau
show("H6 VWAP RECLAMO PLATEAU", sorted([x for x in res if x["family"] == "H6_TRIGGER_VWAP"], key=lambda x: x["sharpe_hor"], reverse=True), 20)

# 6. H6 FALLA & BARRIDA & HYBRID top
show("H6 FALLA DE RANGO TOP", sorted([x for x in res if x["family"] == "H6_TRIGGER_FALLA"], key=lambda x: x["sharpe_hor"], reverse=True), 12)
show("H6 BARRIDA TOP", sorted([x for x in res if x["family"] == "H6_TRIGGER_BARRIDA"], key=lambda x: x["sharpe_hor"], reverse=True), 12)
show("H6 HYBRID PROP RESCUE TOP", sorted([x for x in res if x["family"] == "H6_HYBRID"], key=lambda x: x["sharpe_hor"], reverse=True), 12)

# 7. H2 Breadth top
show("H2 CROSS-INDEX BREADTH TOP", sorted([x for x in res if x["family"] == "H2_BREADTH"], key=lambda x: x["sharpe_hor"], reverse=True), 15)

# 8. H3 Multi-day top
show("H3 MULTI-DAY CONTINUATION TOP", sorted([x for x in res if x["family"] == "H3_MULTIDAY"], key=lambda x: x["sharpe_hor"], reverse=True), 15)

# 9. H4 Weighting top
show("H4 INSTRUMENT WEIGHTING (IBS10)", [x for x in res if x["family"] == "H4_WEIGHTING" and x["meta"].get("th") == 0.10], 25)

# 10. H5 Vol regime top
show("H5 VOLATILITY REGIME & IV UNIT TOP", sorted([x for x in res if x["family"] == "H5_VOL_REGIME"], key=lambda x: x["sharpe_hor"], reverse=True), 18)

# 11. H7 Overnight RTH top
show("H7 OVERNIGHT RTH TOP", sorted([x for x in res if x["family"] == "H7_OVERNIGHT_RTH"], key=lambda x: x["sharpe_hor"], reverse=True), 12)

# 12. H8 Exits top
show("H8 EXITS (TARGETS, BE, TRAILING) TOP", sorted([x for x in res if x["family"] == "H8_EXITS"], key=lambda x: x["sharpe_hor"], reverse=True), 15)

# 13. H9 Calendar top
show("H9 CALENDAR & SUNDAY SHIFT", sorted([x for x in res if x["family"] == "H9_CALENDAR"], key=lambda x: x["sharpe_hor"], reverse=True), 18)
