#!/usr/bin/env python3
"""Extra Phase-3 diagnostics on DESC outputs (cross-asset, top-20, plateaus, LucidFlex sizing & payout policy)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

DIR = Path(r"E:\EdgeLab-wt-s2i-neon-kaggle-20261221\docs\research\s2i_neon_fed_opciones")
D = json.loads((DIR / "RESULTADOS_KAGGLE.json").read_text(encoding="utf-8"))
df = pd.DataFrame([r for r in D["trials"] if "sharpe_real" in r])
by_id = {r["id"]: r for r in D["trials"]}

print("=== 1. CROSS-ASSET (RATES & GC) ===")
xa = df[df["id"].str.contains("RATES|GC")]
for _, r in xa.sort_values("sharpe_real", ascending=False).iterrows():
    print(
        f"  {r['id']:42s} ops={r['ops']:4d} d/m={r['dias_mes']:4.2f} netR={r['neto_real']:+.4f} "
        f"ShR={r['sharpe_real']:+.2f} no3={r['no3_sharpe']:+.2f} 22+={r['sharpe_2022']} "
        f"p={r['p_boot_real']:.3f} ppl={r['p_placebo']:.3f}"
    )

print("\n=== 2. TOP 20 OVERALL BY SHARPE_REAL (ALL 505 TRIALS) ===")
for _, r in df.sort_values("sharpe_real", ascending=False).head(20).iterrows():
    print(
        f"  {r['id']:45s} d/m={r['dias_mes']:4.2f} netR={r['neto_real']:+.4f} ShR={r['sharpe_real']:+.2f} "
        f"no3={r['no3_sharpe']:+.2f} 22+={r['sharpe_2022']} p={r['p_boot_real']:.3f} "
        f"q={r['q_fdr_real']:.3f} ppl={r['p_placebo']:.3f} qpl={r['q_fdr_placebo']:.3f} eras={r['eras']}"
    )

print("\n=== 3. KEY PLATEAUS (P75/P80/P85) & MECHANISM ===")
keys = [
    "B3_SPY_SKEW25_P75_3I_1830_1555_S15", "B3_SPY_SKEW25_P80_3I_1830_1555_S15", "B3_SPY_SKEW25_P85_3I_1830_1555_S15",
    "B3_SPY_SKEW25_NORM_P75_3I_1830_1555_S15", "B3_SPY_SKEW25_NORM_P80_3I_1830_1555_S15", "B3_SPY_SKEW25_NORM_P85_3I_1830_1555_S15",
    "B3_COMP_SKEW_PCR_P75_3I_1830_1555_S15", "B3_COMP_SKEW_PCR_P80_3I_1830_1555_S15", "B3_COMP_SKEW_PCR_P85_3I_1830_1555_S15",
    "B3_SPY_PCR30_P75_3I_1830_1555_S15", "B3_SPY_PCR30_P80_3I_1830_1555_S15", "B3_SPY_PCR30_P85_3I_1830_1555_S15",
    "B3_PRIMA_QQQ_P75_3I_1830_1555_S15", "B3_PRIMA_QQQ_P80_3I_1830_1555_S15", "B3_PRIMA_QQQ_P85_3I_1830_1555_S15",
    "B4_PRIMA_VIX_PUB_P75_3I_1830_1555_S15", "B4_PRIMA_VIX_PUB_P80_3I_1830_1555_S15", "B4_PRIMA_VIX_PUB_P85_3I_1830_1555_S15",
    "B4_PRIMA_VXN_PUB_P75_3I_1830_1555_S15", "B4_PRIMA_VXN_PUB_P80_3I_1830_1555_S15", "B4_PRIMA_VXN_PUB_P85_3I_1830_1555_S15",
    "B4_CBOE_SKEW_P80_3I_1830_1555_S15", "B4_CBOE_SKEW_X_VIX_P80_3I_1830_1555_S15",
    "B4_CBOE_VVIX_P80_3I_1830_1555_S15", "B4_CBOE_VIX_P80_3I_1830_1555_S15",
]
for k in keys:
    r = by_id[k]
    print(
        f"  {k:42s} d/m={r['dias_mes']:4.2f} netR={r['neto_real']:+.4f} ShR={r['sharpe_real']:+.2f} "
        f"no3={r['no3_sharpe']:+.2f} 22+={r['sharpe_2022']} p={r['p_boot_real']:.3f} ppl={r['p_placebo']:.3f} eras={r['eras']}"
    )

print("\n=== 4. STOP vs SINSTOP INTRADAY MAE & LUCID 50K COMPARISON (ALL R SIZES) ===")
for bn in [
    "IBS10_BASE_4I_S15", "IBS10_BASE_4I_SINSTOP",
    "VIRGIN_OPT2_FED_3I_1555_S15", "VIRGIN_OPT3_FED_3I_1555_S15",
    "PROD_FULL_OPT_3I_1555_S15", "PROD_FULL_OPT_SINSTOP",
    "VIRGIN_PUBLIC_ONLY_3I_1555_S15", "PROD_FULL_PUBLIC_3I_1555_S15",
]:
    b = D["baskets"][bn]
    print(f"\n  {bn}: MAE={b['worst_intraday_MAE_R']:.2f}R (p99={b['p99_intraday_MAE_R']:.2f}R)")
    for k, v in b["lucid_table"].items():
        if k.startswith("50K|") and k.endswith("|mu0.5"):
            kz = k.replace("mu0.5", "mu0.0")
            k1 = k.replace("mu0.5", "mu1.0")
            vz = b["lucid_table"][kz]
            v1 = b["lucid_table"][k1]
            print(
                f"    {k:26s} Ppass={v['p_pass']:.3f} PblowE={v['p_blow_eval']:.3f} Ppay12={v['p_payout_12m']:.3f} "
                f"EV05=${v['ev_vault_usd']:+6.0f} (EV10=${v1['ev_vault_usd']:+6.0f}, EV00=${vz['ev_vault_usd']:+5.0f}, "
                f"alpha=${v['ev_vault_usd'] - vz['ev_vault_usd']:+6.0f})"
            )

# 5. Check LucidFlex 50K & 150K with earlier payout policy (withdraw >= $500 asap once 5 green days) vs max payout
@njit(cache=False)
def _sim_lucid_early(pnl_usd, min_usd, N, seed, obj, mll, dll, dmin, tope, cons, max_d, wait_max):
    np.random.seed(seed)
    L = len(pnl_usd)
    pasa = np.zeros(N); cob = np.zeros(N); t1 = np.full(N, -1.0); npg = np.zeros(N)
    for k in range(N):
        pos = np.random.randint(L); paso = 0
        bal = 0.0; piso = -mll; maxc = 0.0; mayor = 0.0; d = 0; ok = False
        while d < max_d:
            if paso % 5 == 0: pos = np.random.randint(L)
            idx = (pos + paso % 5) % L; paso += 1
            p = pnl_usd[idx]; lo = min_usd[idx]; d += 1
            if bal + lo <= piso: break
            if dll > 0 and lo <= -dll:
                p = -dll
                if bal + p <= piso: break
            bal += p
            if p > mayor: mayor = p
            if bal <= piso: break
            if bal > maxc: maxc = bal
            npiso = min(100.0, maxc - mll)
            if npiso > piso: piso = npiso
            if bal >= obj and mayor <= cons * bal: ok = True; break
        if not ok: continue
        pasa[k] = 1.0
        bal = 0.0; piso = -mll; maxc = 0.0; c0 = 0.0; dok = 0; f = 0; n = 0; tot = 0.0
        while f < max_d and n < 5:
            if paso % 5 == 0: pos = np.random.randint(L)
            idx = (pos + paso % 5) % L; paso += 1
            p = pnl_usd[idx]; lo = min_usd[idx]; f += 1
            if bal + lo <= piso: break
            if dll > 0 and lo <= -dll:
                p = -dll
                if bal + p <= piso: break
            bal += p
            if p >= dmin: dok += 1
            if bal <= piso: break
            if bal > maxc: maxc = bal
            if piso < 100.0:
                if maxc >= mll + 100.0: piso = 100.0
                elif maxc - mll > piso: piso = maxc - mll
            monto = min(tope, 0.5 * bal)
            cond = (monto >= tope) if wait_max else (monto >= 500.0)
            if dok >= 5 and bal > c0 and cond:
                tot += 0.9 * monto; bal -= monto
                if t1[k] < 0: t1[k] = d + f
                n += 1; piso = 100.0; c0 = bal; dok = 0
        npg[k] = n; cob[k] = tot
    return pasa, npg, cob, t1

bd = pd.read_csv(DIR / "kaggle_out" / "baskets_daily.csv")
print("\n=== 5. LUCIDFLEX 50K EARLY-PAYOUT ($500+) & HIGHER R ($800/$1000) SENSITIVITY (mu=0.5x vs 0.0x) ===")
for bn in ("VIRGIN_OPT2_FED_3I_1555_S15", "VIRGIN_OPT3_FED_3I_1555_S15", "PROD_FULL_OPT_3I_1555_S15", "PROD_FULL_OPT_SINSTOP"):
    dn = bd[f"{bn}_net"].to_numpy(float)
    dm = bd[f"{bn}_min"].to_numpy(float)
    act = (dn != 0) | (dm != 0)
    mu = dn[act].mean()
    for r_usd in (600.0, 900.0):
        for wait_max, lbl in ((False, "early$500+"), (True, "max$2000")):
            res_m = {}
            for ms in (0.5, 0.0):
                sh = (ms - 1.0) * mu
                ar = np.where(act, dn + sh, 0.0)
                am = np.minimum(np.where(act, np.minimum(dm + sh, ar), 0.0), 0.0)
                pa, npg, cob, t1 = _sim_lucid_early(ar * r_usd, am * r_usd, 6000, 20261221, 3000.0, 2000.0, 1200.0, 150.0, 2000.0, 0.5, 504, wait_max)
                c1 = npg > 0
                res_m[ms] = (pa.mean(), (c1 & (t1 <= 252)).mean(), cob.mean() - 95.2, np.median(t1[c1]) if c1.any() else -1)
            print(
                f"  {bn:28s} R=${r_usd:4.0f} {lbl:10s} | "
                f"0.5x: Ppass={res_m[0.5][0]:.3f} Ppay12={res_m[0.5][1]:.3f} EV=${res_m[0.5][2]:+6.0f} t1={res_m[0.5][3]:5.1f}d | "
                f"0.0x EV=${res_m[0.0][2]:+5.0f} | alpha=${res_m[0.5][2]-res_m[0.0][2]:+6.0f}"
            )
