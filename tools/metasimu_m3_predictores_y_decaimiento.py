#!/usr/bin/env python3
"""Módulo 3 (`META_SIMULADOR_EDGELAB`): Predictores causales, curvas de decaimiento (Half-Life), regeneración y régimen."""
from __future__ import annotations

import json
import shutil
import sys
import time
from pathlib import Path

try:  # dependencia opcional fuera del lock (tests/test_dependencias_lock.py)
    import matplotlib
except ImportError as _e:  # pragma: no cover
    raise SystemExit(f"falta {_e.name}: instalalo para usar tools/metasimu_m3_predictores_y_decaimiento.py") from _e
matplotlib.use("Agg")
try:  # dependencia opcional fuera del lock (tests/test_dependencias_lock.py)
    import matplotlib.pyplot as plt
except ImportError as _e:  # pragma: no cover
    raise SystemExit(f"falta {_e.name}: instalalo para usar tools/metasimu_m3_predictores_y_decaimiento.py") from _e
import numpy as np
import pandas as pd
try:  # dependencia opcional fuera del lock (tests/test_dependencias_lock.py)
    from scipy.stats import spearmanr
except ImportError as _e:  # pragma: no cover
    raise SystemExit(f"falta {_e.name}: instalalo para usar tools/metasimu_m3_predictores_y_decaimiento.py") from _e

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.metasimu import CACHE_DIR, OUT_DIR, PRE_PATH  # noqa: E402
from edgelab.metasimu.datos import verificar_universo_sin_holdout  # noqa: E402
from edgelab.metasimu.maquina_tiempo import (  # noqa: E402
    ORIGENES_INT,
    _add_months_int,
    compute_col_stats,
    greedy_decorr_select,
)
from registro_global import exigir_contada  # noqa: E402

ART_PNG = Path(r"C:\Users\nicoc\.gemini\antigravity\brain\417d395c-1bd7-4157-b782-277352881af1\m3_predictores_decaimiento.png")


def _curve_linearity_r2(series_1d: np.ndarray) -> np.ndarray:
    """R^2 de la curva acumulada vs línea recta causal (0..1) por columna."""
    n, m = series_1d.shape
    out = np.zeros(m, dtype=np.float64)
    for j in range(m):
        v = series_1d[:, j]
        v = v[np.isfinite(v)]
        if len(v) < 60:
            continue
        eq = np.cumsum(v)
        x = np.arange(len(eq), dtype=np.float64)
        c = np.corrcoef(x, eq)[0, 1] if np.std(eq) > 1e-12 else 0.0
        out[j] = float(c * c) if np.isfinite(c) else 0.0
    return out


def _select_p5_indices(
    cat: pd.DataFrame,
    gen_mask: np.ndarray,
    R1: np.ndarray,
    R2: np.ndarray,
    TR: np.ndarray,
    fechas_int: np.ndarray,
    mask_dr: np.ndarray,
    blq_arr: np.ndarray,
    t_cut: int,
    max_k: int = 25,
) -> tuple[np.ndarray, np.ndarray]:
    """Ejecuta selección causal P5 usando estrictamente fechas < t_cut; devuelve (indices, weights)."""
    is_exp = (fechas_int < t_cut) & mask_dr
    m_desc = is_exp & (blq_arr == "DESC")
    m_rep = is_exp & (blq_arr == "REP")
    sd_desc = compute_col_stats(R1, TR, m_desc, fechas_int, min_days=150)
    sd_rep = compute_col_stats(R1, TR, m_rep, fechas_int, min_days=50)
    st_full = compute_col_stats(R1, TR, is_exp, fechas_int, min_days=200)
    st_2x = compute_col_stats(R2, TR, is_exp, fechas_int, min_days=200)

    sh_desc = sd_desc["sh"].to_numpy()
    ok_desc = sd_desc["ok"].to_numpy()
    pass_rate = np.zeros(len(cat), dtype=np.float64)
    for _, idxs in cat.groupby(["rule_name", "timeframe", "is_null"]).groups.items():
        ix = np.asarray(list(idxs), dtype=np.int64)
        if cat["is_multi_asset"].iloc[ix[0]]:
            pass_rate[ix] = 1.0
        else:
            vix = ix[ok_desc[ix]]
            if len(vix) >= 3:
                pass_rate[ix] = float(np.mean(sh_desc[vix] > 0.0))

    cand = np.flatnonzero(
        gen_mask
        & sd_desc["ok"].to_numpy()
        & sd_rep["ok"].to_numpy()
        & st_full["ok"].to_numpy()
        & (sd_desc["t"].to_numpy() >= 1.2)
        & (sd_rep["t"].to_numpy() >= 0.5)
        & (pass_rate >= 0.50)
        & (st_2x["sh"].to_numpy() > 0.25)
        & (st_full["top5_share"].to_numpy() < 0.60)
    )
    sel = greedy_decorr_select(cand, st_full["t"].to_numpy(), R1[is_exp], max_corr=0.25, max_k=max_k)
    if len(sel) == 0:
        return sel, np.array([], dtype=np.float64)
    sd_is = np.nanstd(R1[np.ix_(is_exp, sel)].astype(np.float64), axis=0, ddof=1)
    sd_is = np.clip(np.where(np.isfinite(sd_is) & (sd_is > 1e-5), sd_is, 0.01), 0.0005, 0.15)
    w = (1.0 / sd_is)
    w = w / np.sum(w)
    return sel, w


def _select_p1_indices(
    gen_mask: np.ndarray,
    R1: np.ndarray,
    TR: np.ndarray,
    fechas_int: np.ndarray,
    mask_dr: np.ndarray,
    t_cut: int,
) -> tuple[np.ndarray, np.ndarray]:
    w_start = int((pd.Timestamp(str(t_cut)) - pd.DateOffset(years=6)).strftime("%Y%m%d"))
    is_6y = (fechas_int >= w_start) & (fechas_int < t_cut) & mask_dr
    st = compute_col_stats(R1, TR, is_6y, fechas_int, min_days=200)
    sel = np.flatnonzero(gen_mask & st["ok"].to_numpy() & (st["t"].to_numpy() >= 2.0))
    if len(sel) == 0:
        return sel, np.array([], dtype=np.float64)
    sd_is = np.nanstd(R1[np.ix_(is_6y, sel)].astype(np.float64), axis=0, ddof=1)
    sd_is = np.clip(np.where(np.isfinite(sd_is) & (sd_is > 1e-5), sd_is, 0.01), 0.0005, 0.15)
    w = (1.0 / sd_is)
    return sel, w / np.sum(w)


def _stats_daily(r: np.ndarray) -> dict:
    v = r[np.isfinite(r)]
    if len(v) < 20 or np.std(v, ddof=1) < 1e-9:
        return {"sh": 0.0, "ret10": 0.0, "mdd10": 0.0, "calmar10": 0.0}
    sd = float(np.std(v, ddof=1))
    sh = float(np.sqrt(252.0) * np.mean(v) / sd)
    v10 = v / (sd * np.sqrt(252.0)) * 10.0
    eq = np.cumsum(v10)
    mdd = float(np.min(eq - np.maximum.accumulate(np.r_[0.0, eq])[1:]))
    ret10 = float(np.mean(v10) * 252.0)
    return {
        "sh": round(sh, 3),
        "ret10": round(ret10, 2),
        "mdd10": round(mdd, 2),
        "calmar10": round(ret10 / abs(mdd), 2) if mdd < -1e-6 else 9.99,
    }


def main() -> int:
    exigir_contada(PRE_PATH)
    t0 = time.time()
    cat = pd.read_parquet(CACHE_DIR / "catalogo_v1.parquet")
    z = np.load(CACHE_DIR / "universo_base_v1.npz")
    fechas_int = z["fechas_int"].astype(np.int64)
    mask_dr = z["mask_dr"].astype(bool)
    R1 = z["R1"].astype(np.float32)
    R2 = z["R2"].astype(np.float32)
    TR = z["TR"].astype(np.float32)

    verificar_universo_sin_holdout(fechas_int, mask_dr)
    blq_arr = np.asarray([a5_bloque(int(f)) for f in fechas_int])

    mask_real = ~cat["is_null"].to_numpy()
    mask_prior = mask_real & cat["is_edgelab_prior"].to_numpy()
    mask_null = cat["is_null"].to_numpy()
    real_idx = np.flatnonzero(mask_real)

    # --------------------------------------------------------------------------------------------- 3A. Predictores causales (< T_k -> OOS 24m)
    features_list = [
        "Sharpe_IS", "t_IS", "R2_linealidad", "Calmar_IS", "top5_days_share_IS",
        "skew_IS", "pct_anios_pos_IS", "retencion_2x_IS", "N_trades_anio",
        "multiasset_pass_rate", "neg_corr_media_pool", "es_multiactivo", "es_H1_intradia",
        "es_MEAN_REV", "es_TREND_BO", "es_VOL_REGIME", "es_CALENDAR_SESS",
    ]
    rows_3a = []
    for org in ORIGENES_INT:
        is_m = (fechas_int < org) & mask_dr
        oos_end = min(_add_months_int(org, 24), 20261001)
        oos_m = (fechas_int >= org) & (fechas_int < oos_end) & mask_dr

        st1 = compute_col_stats(R1, TR, is_m, fechas_int, min_days=200)
        st2 = compute_col_stats(R2, TR, is_m, fechas_int, min_days=200)
        sto = compute_col_stats(R1, TR, oos_m, fechas_int, min_days=120)

        r2_lin = _curve_linearity_r2(R1[is_m])

        # Calmar IS & Skew IS
        sub_is = R1[is_m].astype(np.float64)
        calmar_is = np.zeros(len(cat), dtype=np.float64)
        skew_is = np.zeros(len(cat), dtype=np.float64)
        for j in real_idx:
            v = sub_is[np.isfinite(sub_is[:, j]), j]
            if len(v) >= 200 and np.std(v, ddof=1) > 1e-9:
                eq = np.cumsum(v)
                mdd = float(np.min(eq - np.maximum.accumulate(np.r_[0.0, eq])[1:]))
                calmar_is[j] = (float(np.mean(v)) * 252.0) / abs(mdd) if mdd < -1e-9 else 0.0
                s3 = float(pd.Series(v).skew())
                skew_is[j] = s3 if np.isfinite(s3) else 0.0

        # Multi-asset pass rate causal
        sh_is = st1["sh"].to_numpy()
        ok_is = st1["ok"].to_numpy()
        pass_rate = np.zeros(len(cat), dtype=np.float64)
        for _, idxs in cat.groupby(["rule_name", "timeframe", "is_null"]).groups.items():
            ix = np.asarray(list(idxs), dtype=np.int64)
            if cat["is_multi_asset"].iloc[ix[0]]:
                pass_rate[ix] = 1.0
            else:
                vix = ix[ok_is[ix]]
                if len(vix) >= 3:
                    pass_rate[ix] = float(np.mean(sh_is[vix] > 0.0))

        # Correlación media absoluta respecto al pool real válido en IS
        valid_real = [int(j) for j in real_idx if ok_is[j] and sto["ok"].iloc[j]]
        X = np.nan_to_num(R1[np.ix_(is_m, valid_real)].astype(np.float64), nan=0.0)
        C_mat = np.corrcoef(X, rowvar=False)
        C_mat = np.nan_to_num(C_mat, nan=0.0)
        mean_abs_corr = (np.sum(np.abs(C_mat), axis=1) - 1.0) / max(len(valid_real) - 1, 1)

        for pos_j, j in enumerate(valid_real):
            sh1 = float(st1["sh"].iloc[j])
            sh2 = float(st2["sh"].iloc[j])
            ret_2x = (sh2 / sh1) if sh1 > 0.2 else (1.0 if sh2 > 0 else 0.0)
            arch = str(cat["archetype"].iloc[j])
            rows_3a.append({
                "origen": org,
                "strat_id": cat["strat_id"].iloc[j],
                "Sharpe_IS": sh1,
                "t_IS": float(st1["t"].iloc[j]),
                "R2_linealidad": float(r2_lin[j]),
                "Calmar_IS": float(calmar_is[j]),
                "top5_days_share_IS": float(st1["top5_share"].iloc[j]),
                "skew_IS": float(skew_is[j]),
                "pct_anios_pos_IS": float(st1["pct_yr_pos"].iloc[j]),
                "retencion_2x_IS": float(np.clip(ret_2x, -1.0, 1.5)),
                "N_trades_anio": float(st1["tr_yr"].iloc[j]),
                "multiasset_pass_rate": float(pass_rate[j]),
                "neg_corr_media_pool": float(-mean_abs_corr[pos_j]),
                "es_multiactivo": float(cat["is_multi_asset"].iloc[j]),
                "es_H1_intradia": float(cat["timeframe"].iloc[j] == "H1"),
                "es_MEAN_REV": float(arch == "MEAN_REV"),
                "es_TREND_BO": float(arch == "TREND_BO"),
                "es_VOL_REGIME": float(arch == "VOL_REGIME"),
                "es_CALENDAR_SESS": float(arch == "CALENDAR_SESS"),
                "Sh_OOS": float(sto["sh"].iloc[j]),
                "OOS_pos": float(sto["sh"].iloc[j] > 0.0),
            })

    df3a = pd.DataFrame(rows_3a)
    pred_summary = []
    for feat in features_list:
        ics = []
        lifts = []
        for org, g in df3a.groupby("origen"):
            if g[feat].nunique() < 2:
                continue
            ic, _ = spearmanr(g[feat], g["Sh_OOS"])
            if np.isfinite(ic):
                ics.append(float(ic))
            if g[feat].nunique() >= 5:
                q_lo = g[feat].quantile(0.20)
                q_hi = g[feat].quantile(0.80)
                m_hi = g.loc[g[feat] >= q_hi, "Sh_OOS"].mean()
                m_lo = g.loc[g[feat] <= q_lo, "Sh_OOS"].mean()
                if np.isfinite(m_hi) and np.isfinite(m_lo):
                    lifts.append(float(m_hi - m_lo))
            else:
                m_hi = g.loc[g[feat] > 0.5, "Sh_OOS"].mean()
                m_lo = g.loc[g[feat] <= 0.5, "Sh_OOS"].mean()
                if np.isfinite(m_hi) and np.isfinite(m_lo):
                    lifts.append(float(m_hi - m_lo))
        mean_ic = float(np.mean(ics)) if ics else 0.0
        sd_ic = float(np.std(ics, ddof=1)) if len(ics) > 1 else 1.0
        t_ic = mean_ic / (sd_ic / np.sqrt(len(ics))) if (ics and sd_ic > 1e-9) else 0.0
        pred_summary.append({
            "predictor": feat,
            "ic_spearman_medio": round(mean_ic, 4),
            "t_cluster_origen": round(t_ic, 2),
            "oos_lift_q5_q1": round(float(np.mean(lifts)), 3) if lifts else 0.0,
            "pct_origenes_mismo_signo": round(float(np.mean([np.sign(x) == np.sign(mean_ic) for x in ics])), 2) if ics else 0.0,
        })
    pred_summary.sort(key=lambda r: -abs(r["ic_spearman_medio"]))

    # --------------------------------------------------------------------------------------------- 3B. Curvas de decaimiento (m=1..36)
    horizons = ((0, 6, "1-6m"), (6, 12, "7-12m"), (12, 18, "13-18m"), (18, 24, "19-24m"), (24, 36, "25-36m"))
    decay_groups = {
        "Arq_MEAN_REV": [], "Arq_TREND_BO": [], "Arq_VOL_REGIME": [],
        "Arq_CALENDAR_SESS": [], "Arq_CROSS_ASSET": [],
        "TF_H1": [], "TF_D1": [],
        "Port_K1_Top1": [], "Port_K10_Decorr": [], "Port_K50_Broad": [],
    }
    decay_acc = {g: {lbl: [] for _, _, lbl in horizons} for g in decay_groups}

    for org in ORIGENES_INT:
        is_m = (fechas_int < org) & mask_dr
        st_is = compute_col_stats(R1, TR, is_m, fechas_int, min_days=200)
        ok_is = st_is["ok"].to_numpy()
        t_is = st_is["t"].to_numpy()

        # Grupos por arquetipo y timeframe (ganadores IS t>=1.2)
        groups_map = {
            "Arq_MEAN_REV": np.flatnonzero(mask_real & ok_is & (t_is >= 1.2) & (cat["archetype"].to_numpy() == "MEAN_REV")),
            "Arq_TREND_BO": np.flatnonzero(mask_real & ok_is & (t_is >= 1.2) & (cat["archetype"].to_numpy() == "TREND_BO")),
            "Arq_VOL_REGIME": np.flatnonzero(mask_real & ok_is & (t_is >= 1.2) & (cat["archetype"].to_numpy() == "VOL_REGIME")),
            "Arq_CALENDAR_SESS": np.flatnonzero(mask_real & ok_is & (t_is >= 1.2) & (cat["archetype"].to_numpy() == "CALENDAR_SESS")),
            "Arq_CROSS_ASSET": np.flatnonzero(mask_real & ok_is & (t_is >= 1.0) & (cat["archetype"].to_numpy() == "CROSS_ASSET")),
            "TF_H1": np.flatnonzero(mask_real & ok_is & (t_is >= 1.2) & (cat["timeframe"].to_numpy() == "H1")),
            "TF_D1": np.flatnonzero(mask_real & ok_is & (t_is >= 1.2) & (cat["timeframe"].to_numpy() == "D1")),
        }
        pool_prior = np.flatnonzero(mask_prior & ok_is & (t_is >= 1.0))
        sel50 = greedy_decorr_select(pool_prior, t_is, R1[is_m], max_corr=0.30, max_k=50)
        groups_map["Port_K1_Top1"] = sel50[:1]
        groups_map["Port_K10_Decorr"] = sel50[:10]
        groups_map["Port_K50_Broad"] = sel50[:50]

        for m0, m1, lbl in horizons:
            f0 = _add_months_int(org, m0)
            f1 = min(_add_months_int(org, m1), 20261001)
            hm = (fechas_int >= f0) & (fechas_int < f1) & mask_dr
            if int(hm.sum()) < 45:
                continue
            for gname, sidx in groups_map.items():
                if len(sidx) == 0:
                    continue
                is_sub = R1[np.ix_(is_m, sidx)].astype(np.float64)
                sd_is = np.clip(np.nanstd(is_sub, axis=0, ddof=1), 0.0005, 0.15)
                w = (1.0 / np.where(np.isfinite(sd_is) & (sd_is > 1e-5), sd_is, 0.01))
                w = w / np.sum(w)
                p_h = np.nan_to_num(R1[np.ix_(hm, sidx)].astype(np.float64), nan=0.0) @ w
                sd_h = float(np.std(p_h, ddof=1))
                sh_h = float(np.sqrt(252.0) * np.mean(p_h) / sd_h) if sd_h > 1e-9 else 0.0
                decay_acc[gname][lbl].append(sh_h)

    decay_table = {
        g: {lbl: round(float(np.mean(vals)), 3) if vals else None for lbl, vals in d.items()}
        for g, d in decay_acc.items()
    }

    # --------------------------------------------------------------------------------------------- 3C. Walk-Forward Continuo (2012..2026-09) y Régimen
    wf_idx = np.flatnonzero((fechas_int >= 20120101) & mask_dr)
    wf_dates = fechas_int[wf_idx]

    def _run_wf(cadence_months: int, mode: str) -> tuple[np.ndarray, dict]:
        pnl = np.full(len(wf_idx), np.nan, dtype=np.float64)
        cur_sel = np.array([], dtype=np.int64)
        cur_w = np.array([], dtype=np.float64)
        next_reb = 20120101

        for k_pos, g_i in enumerate(wf_idx):
            d_int = int(fechas_int[g_i])
            if d_int >= next_reb:
                if mode == "PRIOR_P5":
                    cur_sel, cur_w = _select_p5_indices(cat, mask_prior, R1, R2, TR, fechas_int, mask_dr, blq_arr, d_int, max_k=25)
                elif mode == "ADAPTIVE_P5":
                    cur_sel, cur_w = _select_p5_indices(cat, mask_prior, R1, R2, TR, fechas_int, mask_dr, blq_arr, d_int, max_k=25)
                    if len(cur_sel) >= 3:
                        # Shrinkage causal de pesos por Sharpe de arquetipo en los últimos 12m (< d_int)
                        w_start = int((pd.Timestamp(str(d_int)) - pd.DateOffset(months=12)).strftime("%Y%m%d"))
                        m_12 = (fechas_int >= w_start) & (fechas_int < d_int) & mask_dr
                        if int(m_12.sum()) >= 80:
                            sub12 = R1[np.ix_(m_12, cur_sel)].astype(np.float64)
                            sh12 = np.array([
                                np.sqrt(252.0) * np.nanmean(sub12[:, j]) / max(float(np.nanstd(sub12[:, j], ddof=1)), 1e-6)
                                for j in range(len(cur_sel))
                            ])
                            archs = cat["archetype"].iloc[cur_sel].to_numpy()
                            arch_mult = np.ones(len(cur_sel), dtype=np.float64)
                            for a in np.unique(archs):
                                m_a = archs == a
                                z_a = float(np.clip(np.mean(sh12[m_a]), -1.0, 2.0))
                                arch_mult[m_a] = float(np.clip(1.0 + 0.30 * z_a, 0.55, 1.50))
                            cur_w = (cur_w * arch_mult)
                            cur_w = cur_w / np.sum(cur_w)
                elif mode == "NEUTRO_P1":
                    cur_sel, cur_w = _select_p1_indices(mask_real, R1, TR, fechas_int, mask_dr, d_int)
                elif mode == "NULO_P1":
                    cur_sel, cur_w = _select_p1_indices(mask_null, R1, TR, fechas_int, mask_dr, d_int)
                next_reb = 99999999 if cadence_months >= 900 else _add_months_int(d_int, cadence_months)

            if len(cur_sel) > 0:
                pnl[k_pos] = float(np.nan_to_num(R1[g_i, cur_sel].astype(np.float64), nan=0.0) @ cur_w)
            else:
                pnl[k_pos] = 0.0
        return pnl, _stats_daily(pnl)

    wf_configs = [
        ("PRIOR_P5_Frozen_2012", 999, "PRIOR_P5"),
        ("PRIOR_P5_Regen_24m", 24, "PRIOR_P5"),
        ("PRIOR_P5_Regen_12m", 12, "PRIOR_P5"),
        ("PRIOR_P5_Regen_6m", 6, "PRIOR_P5"),
        ("PRIOR_P5_Regen_3m", 3, "PRIOR_P5"),
        ("PRIOR_P5_RegimeAdapt_6m", 6, "ADAPTIVE_P5"),
        ("NEUTRO_P1_Regen_12m", 12, "NEUTRO_P1"),
        ("NULO_P1_Regen_12m", 12, "NULO_P1"),
    ]
    wf_series = {}
    wf_stats = {}
    for lbl, cad, mode in wf_configs:
        s, st = _run_wf(cad, mode)
        wf_series[lbl] = s
        wf_stats[lbl] = st

    out = {
        "n_obs_3a": int(len(df3a)),
        "predictores_3a": pred_summary,
        "decaimiento_3b": decay_table,
        "walk_forward_3c": wf_stats,
        "elapsed_s": round(time.time() - t0, 1),
    }
    (OUT_DIR / "M3_RESULTADOS.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    # --------------------------------------------------------------------------------------------- Gráfico 2x2 M3
    plt.rcParams.update({"figure.facecolor": "#fff", "axes.facecolor": "#fafafa", "axes.grid": True, "grid.alpha": 0.3, "font.size": 8.6})
    fig, axes = plt.subplots(2, 2, figsize=(15.0, 9.4), dpi=150)
    fig.suptitle("Meta-Simulador EdgeLab (2012-2026-09) — Predictores Causales, Decaimiento y Regeneración", fontsize=12.5, fontweight="bold", y=0.98)

    # Panel A: Ranking de predictores (Top 12 por |IC|)
    ax = axes[0, 0]
    top_p = pred_summary[:12][::-1]
    py = np.arange(len(top_p))
    p_vals = [r["ic_spearman_medio"] for r in top_p]
    p_cols = ["#198754" if v > 0 else "#dc3545" for v in p_vals]
    ax.barh(py, p_vals, color=p_cols, edgecolor="#333", linewidth=0.5)
    ax.set_yticks(py)
    ax.set_yticklabels([f"{r['predictor']} (t={r['t_cluster_origen']})" for r in top_p], fontsize=7.5)
    ax.axvline(0, color="#222", lw=0.9)
    ax.set_title("A. PREDICTORES CAUSALES (<T_k -> Sh_OOS 24m)", fontweight="bold")
    ax.set_xlabel("Spearman IC medio (clúster 7 orígenes)")

    # Panel B: Curvas de decaimiento (1..36m)
    ax = axes[0, 1]
    hx = [lbl for _, _, lbl in horizons]
    for gname, col, ls in [
        ("Port_K50_Broad", "#198754", "-"),
        ("Port_K10_Decorr", "#0d6efd", "--"),
        ("Port_K1_Top1", "#dc3545", ":"),
        ("TF_H1", "#6f42c1", "-."),
        ("TF_D1", "#fd7e14", "-"),
    ]:
        ys = [decay_table[gname][l] if decay_table[gname][l] is not None else np.nan for l in hx]
        ax.plot(hx, ys, marker="o", lw=1.9, ls=ls, color=col, label=gname)
    ax.axhline(0, color="#222", lw=0.8)
    ax.set_title("B. CURVAS DE DECAIMIENTO POST-SELECCIÓN (m=1..36)", fontweight="bold")
    ax.set_ylabel("Sharpe OOS por tramo de horizonte")
    ax.legend(fontsize=7.3)

    # Panel C: Walk-forward continuo 2012..2026-09 (10% vol)
    ax = axes[1, 0]
    dt_wf = pd.to_datetime(wf_dates.astype(str), format="%Y%m%d")
    for lbl, col, ls in [
        ("PRIOR_P5_RegimeAdapt_6m", "#198754", "-"),
        ("PRIOR_P5_Regen_6m", "#0d6efd", "--"),
        ("PRIOR_P5_Frozen_2012", "#fd7e14", "-."),
        ("NEUTRO_P1_Regen_12m", "#6c757d", ":"),
        ("NULO_P1_Regen_12m", "#dc3545", ":"),
    ]:
        v = wf_series[lbl]
        sd = np.std(v, ddof=1) * np.sqrt(252.0)
        eq = np.cumsum(v / max(sd, 1e-6) * 10.0)
        ax.plot(dt_wf, eq, lw=1.8, ls=ls, color=col, label=f"{lbl} (Sh={wf_stats[lbl]['sh']})")
    ax.axhline(0, color="#222", lw=0.8)
    ax.set_title("C. WALK-FORWARD 14 AÑOS (2012-2026-09, 10% vol, DESC+REP)", fontweight="bold")
    ax.set_ylabel("Retorno acumulado (% a 10% vol)")
    ax.legend(loc="upper left", fontsize=7.0)

    # Panel D: Sharpe OOS por cadencia de regeneración + Régimen
    ax = axes[1, 1]
    cads = ["PRIOR_P5_Frozen_2012", "PRIOR_P5_Regen_24m", "PRIOR_P5_Regen_12m", "PRIOR_P5_Regen_6m", "PRIOR_P5_Regen_3m", "PRIOR_P5_RegimeAdapt_6m"]
    c_lbls = ["Congelada\n2012", "Regen\n24m", "Regen\n12m", "Regen\n6m", "Regen\n3m", "Adapt.\nRégimen 6m"]
    c_vals = [wf_stats[c]["sh"] for c in cads]
    c_cols = ["#fd7e14", "#0d6efd", "#0d6efd", "#0d6efd", "#0d6efd", "#198754"]
    ax.bar(np.arange(len(cads)), c_vals, color=c_cols, edgecolor="#333")
    ax.set_xticks(np.arange(len(cads)))
    ax.set_xticklabels(c_lbls, fontsize=7.8)
    for i, v in enumerate(c_vals):
        ax.text(i, v + 0.02, f"{v:.3f}", ha="center", va="bottom", fontsize=7.8)
    ax.set_ylim(0, max(c_vals + [0.5]) * 1.22)
    ax.set_title("D. CADENCIA ÓPTIMA DE REGENERACIÓN Y ADAPTACIÓN AL RÉGIMEN", fontweight="bold")
    ax.set_ylabel("Sharpe OOS 2012-2026-09")

    plt.tight_layout(rect=[0.01, 0.01, 0.99, 0.95])
    fig.savefig(OUT_DIR / "m3_predictores_decaimiento.png", dpi=150)
    plt.close(fig)
    shutil.copy2(OUT_DIR / "m3_predictores_decaimiento.png", ART_PNG)

    # --------------------------------------------------------------------------------------------- Markdown M3
    md = [
        "# Módulo 3 — Predictores Causales, Curvas de Decaimiento, Regeneración y Régimen",
        "",
        "Estado: RESULTADO — evaluación causal sobre `2012–2026-09` (`HOLDOUT A5` `63m` y `TERMINAL` sellados en `NaN`).",
        "",
        "![Predictores, Decaimiento y Regeneración](m3_predictores_decaimiento.png)",
        "",
        f"## 1. Qué rasgos del presente (`< T_k`) predicen el rendimiento futuro (`24m`, `N_obs = {len(df3a)}`)",
        "| Predictor causal | `Spearman IC medio` | `t (clúster 7 orígenes)` | `OOS Lift (Q5-Q1)` | `% orígenes mismo signo` |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ]
    for r in pred_summary:
        md.append(f"| `{r['predictor']}` | **`{r['ic_spearman_medio']:+.4f}`** | `{r['t_cluster_origen']:+.2f}` | `{r['oos_lift_q5_q1']:+.3f}` | `{r['pct_origenes_mismo_signo']}` |")

    md.extend([
        "",
        "## 2. Curvas de Decaimiento OOS (`m = 1 .. 36` meses post-selección)",
        "| Grupo / Cartera | `1-6m` | `7-12m` | `13-18m` | `19-24m` | `25-36m` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ])
    for gname, d in decay_table.items():
        vals = [f"`{d[lbl]}`" if d[lbl] is not None else "—" for _, _, lbl in horizons]
        md.append(f"| `{gname}` | " + " | ".join(vals) + " |")

    md.extend([
        "",
        "## 3. Simulación Walk-Forward Continua (`2012-01 → 2026-09`, `10% vol`, `DESC+REP` A5)",
        "| Estrategia Meta-Motor | `Sh OOS` | `Ret ann (@10% vol)` | `MDD (@10% vol)` | `Calmar` |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ])
    for lbl, st in wf_stats.items():
        md.append(f"| `{lbl}` | **`{st['sh']}`** | `{st['ret10']}%` | `{st['mdd10']}%` | `{st['calmar10']}` |")

    md.extend([
        "",
        "Diagnóstico de grilla: no aplica — evaluación estrictamente walk-forward causal sin optimización sobre tramos futuros.",
        "Episodios: medidos en los `7` orígenes (`2012..2024`) y en el tramo continuo `2012–2026-09` (`DESC+REP` A5).",
        "",
        f"Aporte al referente: identifica qué predictores causales predicen mejor `Sh_OOS` y compara el half-life, cadencia óptima de regeneración y adaptación al régimen en {out['elapsed_s']}s.",
    ])
    (OUT_DIR / "M3_PREDICTORES_DECAIMIENTO_REGIMEN.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"M3 completado en {out['elapsed_s']}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
