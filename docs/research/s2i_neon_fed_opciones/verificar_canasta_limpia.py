#!/usr/bin/env python3
"""Quick DESC-only verification of clean virgin-REP candidate baskets without noisy standalone PCR30/PRIMA_QQQ."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(r"E:\EdgeLab-wt-s2i-neon-kaggle-20261221\docs\research\s2i_neon_fed_opciones")
spec = importlib.util.spec_from_file_location("kern", DIR / "kaggle_kernel" / "s2i_neon_fed_opciones_kernel.py")
K = importlib.util.module_from_spec(spec)
spec.loader.exec_module(K)
K.DATA_DIR = Path(r"E:\EdgeLab-rev1206\data\m1nt8")

daily_df, fomc_an, fomc_min, fed_test, fed_jh = K.load_payload()
feat = K.build_daily_features(daily_df)
U3 = ["ES", "NQ", "YM"]
mercados = {s: K.load_mercado_desc(s) for s in U3}
all_desc_dates = np.array(sorted(set(mercados["ES"].ses.tolist())), dtype=np.int64)
all_months = np.unique(all_desc_dates // 100)
date_to_pos = {int(d): i for i, d in enumerate(all_desc_dates)}

w3_1555 = {m: ("18:30", "15:55") for m in U3}
w3_fmin = {m: ("09:30", "13:55") for m in U3}
w3_fomc = {m: ("18:30", "13:55") for m in U3}


def eval_basket(name: str, legs: list[dict]):
    n_d = len(all_desc_dates)
    day_sum_end = np.zeros(n_d)
    day_sum_curve = np.zeros((n_d, K.COLUMNAS_MIN))
    day_count = np.zeros(n_d)
    for leg in legs:
        for sym in leg["markets"]:
            M = mercados[sym]
            h_in, h_out = leg["win_map"][sym]
            m_in, m_out = K.minuto(h_in), K.minuto(h_out)
            act, val_sig = K.signal_mask_for_market(leg["sig"], M, feat, fomc_an, fomc_min, fed_test, fed_jh, m_out)
            mask = act & val_sig & M.limpia
            if not mask.any():
                continue
            fr = K.fric_real_pts(sym, m_in, m_out)
            end_r, low_c, exec_m = K.sim_m1_equity_curve_numba(
                M.O, M.L, M.C, M.atr20, M.col(m_in), M.col(m_out), 15, float(leg["stop_atr"]), fr, mask
            )
            for k_i in np.flatnonzero(exec_m):
                d_int = int(M.ses[k_i])
                if d_int in date_to_pos:
                    p = date_to_pos[d_int]
                    day_sum_end[p] += end_r[k_i]
                    day_sum_curve[p] += low_c[k_i]
                    day_count[p] += 1.0
    act_d = day_count > 0
    day_net = np.where(act_d, day_sum_end / np.where(act_d, day_count, 1.0), 0.0)
    day_min = np.zeros(n_d)
    for p in np.flatnonzero(act_d):
        day_min[p] = min(0.0, float((day_sum_curve[p] / day_count[p]).min()), float(day_net[p]))

    mm = pd.Series(day_net, index=all_desc_dates).groupby(all_desc_dates // 100).sum().reindex(all_months, fill_value=0.0).to_numpy(float)
    p_b, sh_b, ic_lo, ic_hi = K._boot_p_and_sh(mm, 4000, 1500, 3, K.SEED + 20)
    top3 = np.argsort(mm)[-3:]
    m_no3 = np.ones(len(mm), dtype=bool)
    m_no3[top3] = False
    sh_no3 = K._sharpe_simple(mm[m_no3])
    sh_22 = K._sharpe_simple(mm[all_months >= 202201])
    eras = {}
    for nm, a, b in (("2008_13", 20080101, 20131231), ("2014_17", 20140101, 20171231),
                     ("2018_21", 20180101, 20211231), ("2022_26", 20220101, 20261231)):
        sel = act_d & (all_desc_dates >= a) & (all_desc_dates <= b)
        eras[nm] = round(float(day_net[sel].mean()), 4) if sel.sum() >= 5 else None

    l50_05 = K.run_lucid_eval(day_net, day_min, "50K", 600.0, True, 0.5, N=6000, seed=K.SEED + 99)
    l50_00 = K.run_lucid_eval(day_net, day_min, "50K", 600.0, True, 0.0, N=6000, seed=K.SEED + 99)
    l50_10 = K.run_lucid_eval(day_net, day_min, "50K", 600.0, True, 1.0, N=6000, seed=K.SEED + 99)
    l150_05 = K.run_lucid_eval(day_net, day_min, "150K", 1350.0, True, 0.5, N=6000, seed=K.SEED + 99)
    l150_00 = K.run_lucid_eval(day_net, day_min, "150K", 1350.0, True, 0.0, N=6000, seed=K.SEED + 99)

    out = dict(
        name=name, dias=int(act_d.sum()), dias_mes=round(float(act_d.sum() / len(all_months)), 2),
        neto_dia_R=round(float(day_net[act_d].mean()), 4), R_mes=round(float(mm.mean()), 4),
        sharpe=round(float(sh_b), 2), ic90=[round(float(ic_lo), 2), round(float(ic_hi), 2)],
        no3_sharpe=round(float(sh_no3), 2), p_boot=round(float(p_b), 4),
        sharpe_2022=round(float(sh_22), 2), eras=eras,
        worst_day_R=round(float(day_net.min()), 3), worst_intraday_MAE_R=round(float(-day_min.min()), 3),
        worst_month_R=round(float(mm.min()), 3), mdd_R=round(K._mdd(day_net), 3),
        l50_05=l50_05, l50_00=l50_00, l50_10=l50_10, l150_05=l150_05, l150_00=l150_00,
    )
    print(
        f"{name:32s} d/m={out['dias_mes']:4.2f} net/d={out['neto_dia_R']:+.4f} R/m={out['R_mes']:+.3f} "
        f"Sh={out['sharpe']:+.2f} no3={out['no3_sharpe']:+.2f} p={out['p_boot']:.4f} 22+Sh={out['sharpe_2022']:+.2f} "
        f"MAE={out['worst_intraday_MAE_R']:.2f}R Wm={out['worst_month_R']:+.2f}R mdd={out['mdd_R']:.2f}R | "
        f"L50(0.5x)=${l50_05['ev_vault_usd']:+.0f} (1.0x=${l50_10['ev_vault_usd']:+.0f}, 0.0x=${l50_00['ev_vault_usd']:+.0f}, alpha=${l50_05['ev_vault_usd']-l50_00['ev_vault_usd']:+.0f}) | "
        f"L150(0.5x)=${l150_05['ev_vault_usd']:+.0f} (alpha=${l150_05['ev_vault_usd']-l150_00['ev_vault_usd']:+.0f})"
    )
    print(f"   eras={eras}")
    return out


res = {}
res["VIRGIN_CLEAN_SKEW80_FED"] = eval_basket("VIRGIN_CLEAN_SKEW80_FED", [
    dict(sig="SPY_SKEW25_P80", markets=U3, win_map=w3_1555, stop_atr=1.5),
    dict(sig="FOMC_MIN", markets=U3, win_map=w3_fmin, stop_atr=1.0),
    dict(sig="FED_TEST", markets=U3, win_map=w3_1555, stop_atr=1.5),
])
res["VIRGIN_CLEAN_SKEW75_FED"] = eval_basket("VIRGIN_CLEAN_SKEW75_FED", [
    dict(sig="SPY_SKEW25_P75", markets=U3, win_map=w3_1555, stop_atr=1.5),
    dict(sig="FOMC_MIN", markets=U3, win_map=w3_fmin, stop_atr=1.0),
    dict(sig="FED_TEST", markets=U3, win_map=w3_1555, stop_atr=1.5),
])
res["VIRGIN_COMP_SKPCR80_FED"] = eval_basket("VIRGIN_COMP_SKPCR80_FED", [
    dict(sig="COMP_SKEW_PCR_P80", markets=U3, win_map=w3_1555, stop_atr=1.5),
    dict(sig="FOMC_MIN", markets=U3, win_map=w3_fmin, stop_atr=1.0),
    dict(sig="FED_TEST", markets=U3, win_map=w3_1555, stop_atr=1.5),
])
res["PROD_CLEAN_IBS_FEDU_SKEW80"] = eval_basket("PROD_CLEAN_IBS_FEDU_SKEW80", [
    dict(sig="IBS10", markets=U3, win_map=w3_1555, stop_atr=1.5),
    dict(sig="PRE_FOMC", markets=U3, win_map=w3_fomc, stop_atr=1.5),
    dict(sig="FOMC_MIN", markets=U3, win_map=w3_fmin, stop_atr=1.0),
    dict(sig="FED_TEST", markets=U3, win_map=w3_1555, stop_atr=1.5),
    dict(sig="SPY_SKEW25_P80", markets=U3, win_map=w3_1555, stop_atr=1.5),
])
(DIR / "canastas_limpias_desc.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
