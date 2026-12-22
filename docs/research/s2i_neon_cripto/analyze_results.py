#!/usr/bin/env python3
"""Forensic analyzer for S2I_NEON_CRIPTO Kaggle + Local 8H/1M results (A5 DESC ONLY)."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

DIR = Path(r"E:\EdgeLab-wt-s2i-neon-kaggle-20261221\docs\research\s2i_neon_cripto")
d = json.loads((DIR / "RESULTADOS_KAGGLE.json").read_text(encoding="utf-8"))
df = pd.read_csv(DIR / "kaggle_out" / "SWEEP_ALL.csv")
loc = json.loads((DIR / "LOCAL_8H_1M_COMPANION.json").read_text(encoding="utf-8"))

print(f"Elapsed: {d['elapsed_sec']}s | N_trials={d['n_trials']} | N_eff={d['n_eff_trials']}")
print(f"DESC days: PIT={d['n_desc_days_pit']} | BYB={d['n_desc_days_byb']}")
print(f"BYB Hyro10 APTA={d['n_byb_hyro10_apta']} | BYB Hyro20 APTA={d['n_byb_hyro20_apta']}")

print("\n=== 1. FAMILY SUMMARY ===")
print(pd.DataFrame(d["family_summary"]).T.to_string())

cols = [
    "id", "sh_0", "sh_10", "sh_20", "sh_40", "sh_ex24_10", "sh_extop3_10",
    "q_bh_all_10", "q_bh_all_20", "to_month", "worst_4h_10_pct", "tail_4h_sigma",
    "hyro10_p12_f05", "hyro10_net12_f05", "hyro10_edge_net12", "hyro10_apta",
    "hyro20_p12_f05", "hyro20_edge_net12", "hyro20_apta",
]
print("\n=== 2. TOP 20 BYB (by sh_10) ===")
print(df[df["universe"] == "BYB"][cols].head(20).to_string(index=False))

print("\n=== 3. TOP 15 PIT (by sh_10) ===")
print(df[df["universe"] == "PIT"][cols].head(15).to_string(index=False))

print("\n=== 4. PLACEBO TOP 15 ===")
print(pd.DataFrame(d["placebo_top15"]).T.to_string())

print("\n=== 5. HYRO CANDIDATES BYB (10 bps & 20 bps detailed, UN_PASO & DOS_PASOS) ===")
for r in d["hyro_candidates_byb"][:15]:
    h10_u = r.get("hyro_10bps", {}).get("HYRO_UN_PASO", {})
    h10_d = r.get("hyro_10bps", {}).get("HYRO_DOS_PASOS", {})
    h20_u = r.get("hyro_20bps", {}).get("HYRO_UN_PASO", {})
    h20_d = r.get("hyro_20bps", {}).get("HYRO_DOS_PASOS", {})
    print(
        f"{r['id']:46s} | sh10={r['sh_10']:.2f} sh20={r['sh_20']:.2f} sh40={r['sh_40']:.2f} "
        f"ex24={r['sh_ex24_10']} et3={r['sh_extop3_10']} q10={r['q_bh_all_10']:.4f} q20={r['q_bh_all_20']:.4f}\n"
        f"   1P@10: vol={h10_u.get('vol_pct')}% p12={h10_u.get('p_retiro12_f05')} (0:{h10_u.get('p_retiro12_f00')}, f1:{h10_u.get('p_retiro12_f10')}) "
        f"net12={h10_u.get('neto12_f05')} (0:{h10_u.get('neto12_f00')}) edge={h10_u.get('edge_neto12')} m1={h10_u.get('meses_1er_ret_f05')} apta={h10_u.get('apta_f05')}\n"
        f"   2P@10: vol={h10_d.get('vol_pct')}% p12={h10_d.get('p_retiro12_f05')} (0:{h10_d.get('p_retiro12_f00')}) "
        f"net12={h10_d.get('neto12_f05')} (0:{h10_d.get('neto12_f00')}) edge={h10_d.get('edge_neto12')} apta={h10_d.get('apta_f05')}\n"
        f"   1P@20: vol={h20_u.get('vol_pct')}% p12={h20_u.get('p_retiro12_f05')} (0:{h20_u.get('p_retiro12_f00')}) "
        f"net12={h20_u.get('neto12_f05')} (0:{h20_u.get('neto12_f00')}) edge={h20_u.get('edge_neto12')} apta={h20_u.get('apta_f05')}"
    )

print("\n=== 6. BASELINES COMPARISON (BYB & PIT) ===")
base_ids = [
    "F_BYB_HIB_ORIG_50_50_RAW", "F_BYB_HIB_ORIG_50_50_VT30", "F_BYB_HIB_ORIG_50_50_VT30_DD20",
    "F_PIT_HIB_ORIG_50_50_RAW", "A_BYB_COMBO_CX_42_4H_S12", "A_BYB_COMBO_TRIPLE_42_8H_S6",
    "A_BYB_OFI_Z_42_8H_S6", "G_BYB_MAJ_TREND_42_RAW",
]
print(df[df["id"].isin(base_ids)][cols].to_string(index=False))

print("\n=== 7. FAMILY D (ID44 NORMAL vs INVERTED ABLATION) ===")
d_sub = df[df["family"] == "D_ID44_FUND_DISP"].sort_values(["universe", "sh_10"], ascending=[True, False])
print(d_sub[["id", "sh_0", "sh_10", "sh_20", "sh_ex24_10", "sh_extop3_10", "q_bh_all_10", "worst_4h_10_pct", "hyro10_p12_f05", "hyro10_edge_net12"]].head(25).to_string(index=False))

print("\n=== 8. FAMILY E (SESSION & 8H FUNDING WINDOWS) ===")
e_sub = df[df["family"] == "E_SESSION_WINDOWS"].sort_values("sh_10", ascending=False)
print(e_sub[["id", "sh_0", "sh_10", "sh_20", "sh_ex24_10", "to_month", "q_bh_all_10"]].head(15).to_string(index=False))

print("\n=== 9. FAMILY G (BTC/ETH MAJORS) ===")
g_sub = df[df["family"] == "G_MAJORS_BTC_ETH"].sort_values("sh_10", ascending=False)
print(g_sub[["id", "sh_0", "sh_10", "sh_20", "sh_ex24_10", "sh_extop3_10", "q_bh_all_10", "worst_4h_10_pct"]].head(12).to_string(index=False))

print("\n=== 10. STRICT VIABILITY FILTER (BYB: sh_20>1.0, sh_40>0.4, ex24>=0.6, extop3>=0.6, q10<=0.10, hyro10_apta) ===")
strict = df[
    (df["universe"] == "BYB")
    & (df["sh_20"] >= 1.0)
    & (df["sh_40"] >= 0.4)
    & (df["sh_ex24_10"] >= 0.6)
    & (df["sh_extop3_10"] >= 0.6)
    & (df["q_bh_all_10"] <= 0.10)
]
print(f"Count passing strict BYB statistical filter: {len(strict)}")
if len(strict):
    print(strict[cols].to_string(index=False))

strict_pit = df[
    (df["universe"] == "PIT")
    & (df["sh_20"] >= 1.0)
    & (df["sh_40"] >= 0.5)
    & (df["sh_ex24_10"] >= 0.8)
    & (df["sh_extop3_10"] >= 0.8)
    & (df["q_bh_all_10"] <= 0.10)
]
print(f"\nCount passing strict PIT statistical filter: {len(strict_pit)}")
if len(strict_pit):
    print(strict_pit[cols].head(20).to_string(index=False))
