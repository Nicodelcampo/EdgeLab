#!/usr/bin/env python3
"""Deep forensic analysis of Kaggle S2I_NEON_CARRIL2 sweep results (strictly A5 DESC)."""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent
data = json.loads((DIR / "RESULTADOS_KAGGLE.json").read_text(encoding="utf-8"))
df = pd.read_csv(DIR / "RESULTADOS_KAGGLE.csv")
df_nb = df[df["sig"] != "BENCH_IBS10"].copy()

print("=== 1. SUMMARY ===")
print(json.dumps(data["summary"], indent=2))

print("\n=== 2. BENCHMARK IBS10 PARITY ===")
b = df[(df["sig"] == "BENCH_IBS10") & (df["univ"].isin(["4IDX_EQ", "ES_ONLY"]))].sort_values("sh_h", ascending=False)
cols_b = ["id", "dias_mes", "neto_b", "neto_h", "R_mes_h", "ATR_mes_h", "sh_b", "sh_h", "sh_no3", "sh_2022", "p_pl", "worst_m"]
print(b[cols_b].head(15).to_string(index=False))

print("\n=== 3. PLATEAU BY SIGNAL (SORTED BY MEDIAN NO_IBS10 SHARPE) ===")
rows_p = []
for k, v in data["plateau_by_sig"].items():
    rows_p.append({"sig": k, **v})
dp = pd.DataFrame(rows_p).sort_values("med_ni_sh", ascending=False)
print(dp.to_string(index=False))

print("\n=== 4. STRICT SURVIVORS (n={}) ===".format(len(data["survivors_strict"])))
cols_s = ["id", "block", "dias_mes", "neto_h", "R_mes_h", "sh_h", "sh_no3", "sh_2022", "ni_dias", "ni_neto", "ni_sh", "ni_sh_no3", "ni_22_sh", "corr_ibs", "dSh_ibs", "p_boot", "p_pl", "q_boot", "q_pl", "worst_d", "worst_m", "mkts_pos"]
if data["survivors_strict"]:
    s_ids = [r["id"] for r in data["survivors_strict"]]
    print(df[df["id"].isin(s_ids)].sort_values("ni_sh", ascending=False)[cols_s].to_string(index=False))

print("\n=== 5. MODERATE SURVIVORS (TOP 30 BY NI_SH, total={}) ===".format(len(data["survivors_moderate"])))
if data["survivors_moderate"]:
    m_ids = [r["id"] for r in data["survivors_moderate"]]
    print(df[df["id"].isin(m_ids)].sort_values("ni_sh", ascending=False)[cols_s].head(30).to_string(index=False))

print("\n=== 6. TOP 25 NON-BENCHMARK BY OVERALL HOURLY SHARPE ===")
print(df_nb.sort_values("sh_h", ascending=False)[cols_s].head(25).to_string(index=False))

print("\n=== 7. TOP 25 NON-BENCHMARK BY NO_IBS10 SHARPE (ni_dias >= 40) ===")
print(df_nb[df_nb["ni_dias"] >= 40].sort_values("ni_sh", ascending=False)[cols_s].head(25).to_string(index=False))

print("\n=== 8. H1: DAY-1 vs ALL vs SWING HOLD (W1830_1635__NOSTOP & ST10, 4IDX_EQ) ===")
h1_sigs = ["D7_D1", "D7_ALL", "D7_SWING_HOLD", "D7_D1_NOCRASH", "TT_STD", "TT_DEEP",
           "VBB_D1", "VBB_D1_2", "VBB_ALL", "C2_VZ_D1", "C2_VZ_ALL", "C2_VZ_DEEP",
           "ID08_D1", "ID08_D1_3", "ID08_D1_4", "UNION_D1", "UNION_D1_NC"]
h1 = df[(df["sig"].isin(h1_sigs)) & (df["eng"].isin(["W1830_1635__NOSTOP", "W1830_1635__ST10"])) & (df["univ"] == "4IDX_EQ")]
print(h1[["sig", "eng", "dias_mes", "bruto_op", "costo_h", "neto_h", "sh_h", "sh_no3", "sh_2018", "sh_2022", "pct_ov_ibs", "ni_neto", "ni_sh", "ni_22_sh", "p_pl"]].to_string(index=False))

print("\n=== 9. H2: CONFLUENCE & ORTHOGONAL VOL COMBOS (W1830_1635__NOSTOP & ST10, 4IDX_EQ & ES_ONLY) ===")
h2_sigs = ["CONF_GE2_ALL", "CONF_GE2_D1", "CONF_GE2_NOIBS", "CONF_REV_VOL", "VBB_OR_ID08", "VZ_OR_ID08", "VZ_ID08_TT", "UNION_D1"]
h2 = df[(df["sig"].isin(h2_sigs)) & (df["eng"].isin(["W1830_1635__NOSTOP", "W1830_1635__ST10", "W1830_1555__ST10"])) & (df["univ"].isin(["4IDX_EQ", "ES_WGT", "ES_ONLY"]))]
print(h2[["sig", "eng", "univ", "dias_mes", "neto_h", "sh_h", "sh_no3", "sh_2022", "pct_ov_ibs", "ni_dias", "ni_sh", "ni_22_sh", "dSh_ibs", "p_pl"]].to_string(index=False))

print("\n=== 10. H3: MICROSTRUCTURE WINDOWS (18:05 vs 18:30 vs 15:55 vs 09:30) & UNIVERSES ===")
h3_sigs = ["C2_VZ_ALL", "ID08_D1_3", "VZ_OR_ID08", "D7_D1", "TT_STD", "VBB_D1", "CONF_GE2_ALL"]
h3 = df[(df["sig"].isin(h3_sigs)) & (df["eng"].isin(["W1805_1635__ST10", "W1830_1635__ST10", "W1830_1555__ST10", "W0930_1555__ST10"])) & (df["univ"].isin(["4IDX_EQ", "ES_WGT", "ES_ONLY"]))]
print(h3[["sig", "eng", "univ", "costo_b", "costo_h", "neto_b", "neto_h", "sh_b", "sh_h", "sh_2022", "ni_sh", "ni_22_sh"]].to_string(index=False))

print("\n=== 11. H3b: 5M_EQ & GC_ONLY CHECK ===")
gc_df = df[df["univ"].isin(["5M_EQ", "GC_ONLY"])]
print(gc_df[["sig", "eng", "univ", "dias_mes", "bruto_op", "costo_h", "neto_h", "sh_h", "sh_2022", "ni_sh"]].to_string(index=False))

print("\n=== 12. H4: BLIND RE-ENTRY LEVER (REENT_0m / REENT_30m vs FIXED, 4IDX_EQ) ===")
re_sigs = ["BENCH_IBS10", "C2_VZ_ALL", "ID08_D1_3", "VZ_OR_ID08", "D7_D1", "TT_STD", "VBB_D1", "CONF_GE2_ALL"]
re_engs = ["W1830_1635__NOSTOP", "W1830_1635__ST10", "W1830_1635__RE0m_2S_ST10", "W1830_1635__RE0m_3S_ST10", "W1830_1635__RE30m_3S_ST10", "W1830_1635__ST075", "W1830_1635__RE0m_3S_ST075"]
re_df = df[(df["sig"].isin(re_sigs)) & (df["eng"].isin(re_engs)) & (df["univ"] == "4IDX_EQ")]
print(re_df[["sig", "eng", "avg_shots", "neto_h", "ATR_mes_h", "sh_h", "sh_no3", "sh_2022", "ni_sh", "ni_22_sh", "worst_d", "worst_m"]].to_string(index=False))

print("\n=== 13. H5a: CAUSAL INTRADAY TRIGGERS (TOP 20 BY NI_SH & SUMMARY BY TRIGGER) ===")
tr_df = df[df["block"].isin(["C_TRIG", "C_TRIG_ES"])].copy()
tr_df["trig"] = tr_df["eng"].str.extract(r"__T_(.+?)_[13]S")
print("By trigger median/max across Block C:")
print(tr_df.groupby("trig")[["fill_rate", "neto_h", "sh_h", "sh_no3", "sh_2022", "ni_sh", "ni_22_sh"]].agg(["median", "max"]).to_string())
print("\nTop 15 trigger combos by ni_sh:")
print(tr_df.sort_values("ni_sh", ascending=False)[["id", "dias_mes", "fill_rate", "neto_h", "sh_h", "sh_no3", "sh_2022", "ni_sh", "ni_22_sh", "p_pl", "q_pl"]].head(15).to_string(index=False))

print("\n=== 14. H5b: ROT ES/GC STANDALONE & REGIME GATE ===")
rot_df = df[df["block"].isin(["D_ROT", "D_ROT_GATE"])]
print(rot_df[["sig", "eng", "univ", "dias_mes", "neto_h", "sh_h", "sh_no3", "sh_2022", "ni_sh", "ni_22_sh", "p_pl"]].to_string(index=False))

print("\n=== 15. PER-MARKET, ADVERSE-COST (1.5x HOURLY) & PROP RISK BREAKDOWN ===")
by_id = {r["id"]: r for r in data["results"]}
targets = [
    "BENCH_IBS10__W1830_1635__NOSTOP__4IDX_EQ",
    "BENCH_IBS10__W1830_1635__RE0m_3S_ST10__4IDX_EQ",
    "ID08_D1_3__W1830_1555__NOSTOP__4IDX_EQ",
    "ID08_D1_3__W1830_1555__ST10__4IDX_EQ",
    "ID08_D1_3__W1830_1635__ST125__4IDX_EQ",
    "ID08_D1_3__W1830_1635__ST10__4IDX_EQ",
    "ID08_D1_3__W1830_1635__ST075__4IDX_EQ",
    "ID08_D1_3__W1830_1635__RE30m_2S_ST125__4IDX_EQ",
    "ID08_D1_3__W0930_1555__ST10__4IDX_EQ",
    "ID08_D1__W0930_1555__NOSTOP__4IDX_EQ",
    "C2_VZ_ALL__W1830_1635__ST075__4IDX_EQ",
    "C2_VZ_ALL__W1830_1635__ST10__4IDX_EQ",
    "C2_VZ_ALL__W1830_1635__ST10__ES_ONLY",
    "VZ_OR_ID08__W1830_1635__ST075__4IDX_EQ",
    "VZ_OR_ID08__W1830_1635__ST10__4IDX_EQ",
    "VZ_OR_ID08__W1830_1635__ST125__4IDX_EQ",
    "VZ_ID08_TT__W1830_1635__ST125__4IDX_EQ",
    "VZ_ID08_TT__W1830_1635__ST10__4IDX_EQ",
    "CONF_GE2_D1__W1830_1635__NOSTOP__4IDX_EQ",
    "CONF_GE2_D1__W1830_1635__NOSTOP__ES_ONLY",
    "CONF_GE2_D1__W1830_1555__ST10__ES_ONLY",
    "CONF_GE2_D1__W1830_1555__ST10__4IDX_EQ",
    "CONF_GE2_NOIBS__W1830_1555__ST10__ES_ONLY",
    "CONF_GE2_NOIBS__W1830_1555__ST10__4IDX_EQ",
    "VBB_ALL__W1830_1635__ST10__4IDX_EQ",
    "D7_D1__W1830_1635__ST10__4IDX_EQ",
    "TT_STD__W1830_1635__ST10__4IDX_EQ",
    "UNION_D1__W1830_1635__ST10__4IDX_EQ",
]
for tid in targets:
    r = by_id.get(tid)
    if not r:
        continue
    net_adv = r["bruto_op"] - 1.5 * r["costo_hourly_op"]
    print(
        f"{tid:48s} ops={r['ops']:4d} d/m={r['dias_mes']:4.2f} netH={r['neto_hourly_op']:+.4f} adv1.5={net_adv:+.4f} "
        f"ShH={r['sh_hourly']:+.2f} no3={r['sh_no3']:+.2f} 18+={r['s2018']['sh']:+.2f} 22+={r['s2022']['sh']:+.2f} "
        f"niSh={r['ni_sh']:+.2f} niNo3={r['ni_sh_no3']:+.2f} ni22={r['ni_2022_sh']:+.2f} "
        f"mdd={r['mdd_m_r']:.2f} yr={r['anios_pos']} mkt={r['por_mkt']}"
    )

print("\n=== 16. H3 AGGREGATE MICROSTRUCTURE EFFECT ACROSS 24 CORE SIGNALS (4IDX_EQ) ===")
c4 = df[(df["block"] == "A_CORE") & (df["sig"] != "BENCH_IBS10")]
print(c4.groupby("eng")[["costo_b", "costo_h", "neto_b", "neto_h", "sh_b", "sh_h", "ni_sh"]].mean().round(4).to_string())

print("\n=== 17. UNIVERSE EFFECT (W1830_1635__ST10 & W1830_1555__ST10) ACROSS 24 CORE SIGNALS ===")
cu = df[(df["sig"] != "BENCH_IBS10") & (df["eng"].isin(["W1830_1635__ST10", "W1830_1555__ST10"])) & (df["univ"].isin(["4IDX_EQ", "ES_WGT", "ES_ONLY"]))]
print(cu.groupby(["eng", "univ"])[["costo_b", "costo_h", "neto_h", "sh_h", "ni_sh", "sh_2022", "ni_22_sh"]].mean().round(4).to_string())

