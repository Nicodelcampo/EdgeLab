#!/usr/bin/env python3
"""Forensic Phase-3 analysis of RESULTADOS_KAGGLE.json (strictly DESC)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(r"E:\EdgeLab-wt-s2i-neon-kaggle-20261221\docs\research\s2i_neon_fed_opciones")
D = json.loads((DIR / "RESULTADOS_KAGGLE.json").read_text(encoding="utf-8"))

print(
    f"META: familia={D['familia']} bloque={D['bloque']} N_total={D['n_trials_total']} "
    f"N_valid={D['n_trials_valid']} runtime={D['runtime_sec']}s best_pub={D['best_public_proxy_3I_1555']}"
)

T = [r for r in D["trials"] if "sharpe_real" in r]
df = pd.DataFrame(T)
print("Counts by block:", df["block"].value_counts().to_dict())
print(
    f"FDR hits (over ALL {len(df)} valid trials): "
    f"q_real<=0.05: {(df['q_fdr_real']<=0.05).sum()}, "
    f"q_real<=0.10: {(df['q_fdr_real']<=0.10).sum()}, "
    f"q_real<=0.15: {(df['q_fdr_real']<=0.15).sum()}, "
    f"q_plac<=0.10: {(df['q_fdr_placebo']<=0.10).sum()}"
)


def show(sub: pd.DataFrame, title: str, n: int = 20, sort_col: str = "sharpe_real"):
    print(f"\n=== {title} (n={len(sub)}) ===")
    s = sub.sort_values(sort_col, ascending=False).head(n)
    for _, r in s.iterrows():
        e22 = r["eras"].get("2022_26")
        e08 = r["eras"].get("2008_13")
        e14 = r["eras"].get("2014_17")
        e18 = r["eras"].get("2018_21")
        s22 = f"{r['sharpe_2022']:+.2f}" if pd.notna(r["sharpe_2022"]) else "  NA"
        sibs = f"{r['sh_sin_ibs']:+.2f}" if pd.notna(r["sh_sin_ibs"]) else "  NA"
        n_sibs = f"{r['neto_sin_ibs']:+.3f}" if pd.notna(r["neto_sin_ibs"]) else "   NA"
        print(
            f"  {r['id']:46s} d/m={r['dias_mes']:4.2f} netB={r['neto_base']:+.4f} netR={r['neto_real']:+.4f} "
            f"R/m={r['R_mes_real']:+.3f} ShR={r['sharpe_real']:+.2f} no3={r['no3_sharpe']:+.2f} "
            f"22+={s22} p={r['p_boot_real']:.3f} q={r['q_fdr_real']:.3f} ppl={r['p_placebo']:.3f} "
            f"sIBS={sibs}({n_sibs}) MAE={r['worst_mae_R']:.2f} Wd={r['worst_day_R']:+.2f} Wm={r['worst_month_R']:+.2f} m+={r['mercados_pos']}"
        )


show(df[df["block"] == "B1_BASE"], "BLOCK 1: BASELINES", 15)
show(df[df["block"] == "B2_FED"], "BLOCK 2: FED CALENDAR TOP 25", 25)
show(df[df["block"] == "B3_OPT"], "BLOCK 3: SPY/QQQ OPTIONS & CONFLUENCES TOP 25", 25)
show(df[df["block"] == "B4_PUBLIC"], "BLOCK 4: PUBLIC CBOE PROXIES TOP 25", 25)
show(df[df["block"] == "B5_TIMING"], "BLOCK 5: TIMING & SPLIT-EXEC TOP 25", 25)
show(df[df["block"] == "B6_EXEC"], "BLOCK 6: STOPS, REENT & DISPARADORES TOP 25", 25)

# Specific diagnostic comparisons
print("\n=== DIAGNOSTIC 1: PUBLIC CBOE PROXIES AT P75 / P80 / P85 (3I 18:30-15:55 S15) ===")
sub_pub = df[(df["block"] == "B4_PUBLIC") & (df["id"].str.contains("_3I_1830_1555_S15"))]
show(sub_pub, "PUBLIC CBOE PLATEAUS (3I 1830-1555 S15)", 40, "id")

print("\n=== DIAGNOSTIC 2: SPY/QQQ OPTIONS MECHANISM DECOMPOSITION (3I 18:30-15:55 S15) ===")
sub_opt = df[(df["block"] == "B3_OPT") & (df["id"].str.contains("_3I_1830_1555_S15"))]
show(sub_opt, "SPY/QQQ OPTIONS PLATEAUS & CONFLUENCES (3I 1830-1555 S15)", 40)

print("\n=== DIAGNOSTIC 3: FED TIMING & CROSS-ASSET ===")
sub_fed_xa = df[(df["block"] == "B2_FED") & (df["id"].str.contains("RATES|GC|FED_NUEVAS|FED_UNIFICADA|FOMC_MIN_4I|FED_TEST_4I"))]
show(sub_fed_xa, "FED TIMING & CROSS-ASSET", 35)

print("\n=== DIAGNOSTIC 4: TIMING & SPLIT-EXEC COMPARISON FOR SPY_SKEW25_P80 & PRIMA_VXN_PUB_P80 ===")
for sname in ("SPY_SKEW25_P80", "PRIMA_QQQ_P80", "PRIMA_VXN_PUB_P80", "CBOE_SKEW_X_VIX_P80"):
    show(df[(df["block"] == "B5_TIMING") & (df["sig"] == sname)], f"B5 TIMING: {sname}", 20)

print("\n=== DIAGNOSTIC 5: REENT vs DISPARADORES vs S15 FOR SPY_SKEW25_P80 & PRIMA_VXN_PUB_P80 ===")
for sname in ("SPY_SKEW25_P80", "PRIMA_QQQ_P80", "PRIMA_VXN_PUB_P80", "PRE_FOMC", "FOMC_MIN", "FED_TEST"):
    show(df[(df["block"] == "B6_EXEC") & (df["sig"] == sname)], f"B6 EXEC: {sname}", 20)

print("\n=== BLOCK 7 & 8: CONSOLIDATED BASKETS & LUCIDFLEX 50K / 150K ===")
for bname, b in D["baskets"].items():
    l50 = b["lucid_best_50k_mu05"]
    l150 = b["lucid_best_150k_mu05"]
    print(
        f"\nBASKET: {bname} (virgin_rep={b['virgin_rep']}, public_feed={b['public_feed']})\n"
        f"  dias={b['dias']} ({b['dias_mes']:.2f} d/m) net/d={b['neto_dia_R']:+.4f}R R/m={b['R_mes']:+.3f} "
        f"Sh={b['sharpe']:+.2f} IC90={b['ic90']} no3={b['no3_sharpe']:+.2f} p={b['p_boot']:.4f} 22+Sh={b['sharpe_2022']} "
        f"eras={b['eras']}\n"
        f"  Risk: worst_day={b['worst_day_R']:+.2f}R worst_intra_MAE={b['worst_intraday_MAE_R']:.2f}R "
        f"p99_MAE={b['p99_intraday_MAE_R']:.2f}R worst_mo={b['worst_month_R']:+.2f}R mdd={b['mdd_R']:.2f}R\n"
        f"  Lucid50K (mu0.5): R=${l50['r_usd']:.0f} dll={l50['dll']} P(pass)={l50['p_pass']:.3f} P(pay12m)={l50['p_payout_12m']:.3f} "
        f"P(pay|pass)={l50['p_payout_given_pass']:.3f} P(blowE)={l50['p_blow_eval']:.3f} EV_vault=${l50['ev_vault_usd']:+.0f} "
        f"(zero=${b['lucid_best_50k_zero_ev']:+.0f}, alpha=${b['lucid_50k_alpha_ev']:+.0f}) med_pass={l50['med_days_pass']}d med_1pay={l50['med_days_1st_pay']}d\n"
        f"  Lucid150K(mu0.5): R=${l150['r_usd']:.0f} dll={l150['dll']} P(pass)={l150['p_pass']:.3f} P(pay12m)={l150['p_payout_12m']:.3f} "
        f"P(pay|pass)={l150['p_payout_given_pass']:.3f} EV_vault=${l150['ev_vault_usd']:+.0f} "
        f"(zero=${b['lucid_best_150k_zero_ev']:+.0f}, alpha=${b['lucid_150k_alpha_ev']:+.0f}) med_pass={l150['med_days_pass']}d med_1pay={l150['med_days_1st_pay']}d"
    )
    # Also print full 1.0x vs 0.5x vs 0.0x for the best R on 50K
    k_base = f"50K|R{int(l50['r_usd'])}|{'DLL' if l50['dll'] else 'noDLL'}"
    l50_10 = b["lucid_table"][f"{k_base}|mu1.0"]
    l50_00 = b["lucid_table"][f"{k_base}|mu0.0"]
    print(
        f"  Lucid50K regimes @ R=${l50['r_usd']:.0f}: "
        f"1.0x EV=${l50_10['ev_vault_usd']:+.0f} (P_pay12={l50_10['p_payout_12m']:.3f}) | "
        f"0.5x EV=${l50['ev_vault_usd']:+.0f} (P_pay12={l50['p_payout_12m']:.3f}) | "
        f"0.0x EV=${l50_00['ev_vault_usd']:+.0f} (P_pay12={l50_00['p_payout_12m']:.3f})"
    )

print("\n=== CORRELATION MATRIX (MONTHLY, REAL SPREAD) ===")
if D["correlation_monthly"]:
    cm = pd.DataFrame(D["correlation_monthly"])
    # Shorten names for display
    short = {c: c.replace("B1_", "").replace("B2_", "").replace("B3_", "").replace("B4_", "").replace("_3I_1830_1555_S15", "").replace("_3I_1830_1355_S15", "").replace("_3I_0930_1355_S15", "") for c in cm.columns}
    cm = cm.rename(index=short, columns=short)
    print(cm.to_string())
