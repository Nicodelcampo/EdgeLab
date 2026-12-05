"""Calibrador Histórico de Canastas por Nivel de Confianza — Máquina del Tiempo V3.

Clasifica estrategias estrictamente causales en bandas objetivas (`C1`..`C4`), compara
canastas anidadas (`Solo_C1`, `Solo_C2`, `C1_C2_Igual`, `C1_C2_Escalonada`,
`C1_C2_C3_Escalonada`, `Control_C4`, `NULO_SIM_P2`) en el pasado (`DESC+REP` A5,
sin tocar jamás `HOLDOUT A5` ni `TERMINAL`), y construye la matriz de equivalencia
Presente <-> Pasado indexada por `(banda, timeframe, archetype, N_eff, regimen_vix)`.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgelab.metasimu import CACHE_DIR, ROOT
from edgelab.metasimu.datos_v2 import verificar_sin_holdout_v2
from edgelab.metasimu.fechas_publicacion import habilitada
from edgelab.metasimu.maquina_tiempo import ORIGENES_INT, _add_months_int, _n_eff_pca, compute_col_stats

BANDAS = ("C1", "C2", "C3", "C4")
ORIGENES_V3_16 = tuple(y * 10000 + 101 for y in range(2010, 2026))
ORIGENES_V3_7 = ORIGENES_INT
NEFF_TARGETS = (3, 6, 10, 15, 20)
CONFIG_PATH = ROOT / "config/metasimu/calibracion_confianza_v3.json"
OUT_DIR = ROOT / "docs/research/metasimu_confianza_v3_20261201"
PRE_PATH = "docs/research/metasimu_confianza_v3_20261201/PREREGISTRO.md"
FAMILIA = "META_SIMULADOR_CONFIANZA_V3"

PESOS_BASE = {"C1": 1.0, "C2": 0.6, "C3": 0.25, "C4": 0.0}


def clasificar_banda(
    t_is: float,
    t_reciente: float,
    retencion_2x: float,
    pct_anios_pos: float,
    multiasset_pass_rate: float = 0.5,
    n_assets_rule: int = 1,
    fric_r: float = 0.03,
) -> str:
    """Clasifica una estrategia en banda C1..C4 con criterios estrictamente causales."""
    if not np.isfinite(t_is) or not np.isfinite(retencion_2x) or not np.isfinite(pct_anios_pos):
        return "C4"
    if fric_r > 0.08 or t_is < 1.0 or retencion_2x < 0.40:
        return "C4"
    pasa_multi = (multiasset_pass_rate >= 0.40) or (int(n_assets_rule) <= 1 and t_is >= 2.2)
    if (
        t_is >= 2.0
        and t_reciente > 0.5
        and retencion_2x >= 0.65
        and pct_anios_pos >= 0.60
        and pasa_multi
    ):
        return "C1"
    if t_is >= 1.5 and t_reciente > 0.0 and retencion_2x >= 0.50 and pct_anios_pos >= 0.55:
        return "C2"
    return "C3"


def dsr_ajuste_t(t_obs: float, m_pruebas: int) -> float:
    """Penalización conservadora por presión de búsqueda M_efectivo (inspirada en DSR)."""
    m = max(int(m_pruebas), 1)
    if m <= 1:
        return float(t_obs)
    return float(t_obs - math.sqrt(2.0 * math.log(m)) * 0.35)


def calcular_neff(ret_mat: np.ndarray, weights: np.ndarray | None = None) -> float:
    """Número efectivo de fuentes independientes vía razón de participación PCA."""
    arr = np.asarray(ret_mat, dtype=np.float64)
    if arr.ndim == 1:
        return 1.0
    k = arr.shape[1]
    if k <= 1 or arr.shape[0] < 10:
        return float(max(k, 1))
    arr = np.nan_to_num(arr, nan=0.0)
    sd = arr.std(axis=0)
    keep = sd > 1e-9
    n_keep = int(keep.sum())
    if n_keep <= 1:
        return 1.0
    sub = arr[:, keep]
    corr = np.corrcoef(sub, rowvar=False)
    corr = np.nan_to_num(corr, nan=0.0)
    if weights is not None and len(weights) == k:
        w_sub = np.abs(np.asarray(weights, dtype=np.float64)[keep])
        w_sum = float(w_sub.sum())
        if w_sum > 1e-12:
            w_norm = w_sub / w_sum
            mat = corr * (w_norm[:, None] * w_norm[None, :])
        else:
            mat = corr
    else:
        mat = corr
    eig = np.maximum(np.linalg.eigvalsh(mat), 0.0)
    s = float(eig.sum())
    if s <= 1e-12:
        return 1.0
    p = eig / s
    neff = float(1.0 / np.sum(p * p))
    return float(np.clip(neff, 1.0, float(k)))


def _greedy_select_scored(
    candidates: np.ndarray,
    scores: np.ndarray,
    M_is: np.ndarray,
    max_corr: float = 0.35,
    max_k: int = 40,
    existing_cols: list[np.ndarray] | None = None,
) -> tuple[np.ndarray, list[np.ndarray]]:
    """Selección greedy por score decreciente respetando |corr_IS| <= max_corr."""
    chosen_cols = list(existing_cols or [])
    if len(candidates) == 0:
        return np.asarray([], dtype=np.int64), chosen_cols
    order = candidates[np.argsort(-scores[candidates])]
    X = np.nan_to_num(M_is[:, order], nan=0.0)
    chosen_idx: list[int] = []
    for pos, idx in enumerate(order):
        col = X[:, pos] - np.mean(X[:, pos])
        nrm = float(np.linalg.norm(col))
        if nrm < 1e-9:
            continue
        col_u = col / nrm
        if all(abs(float(np.dot(col_u, cu))) <= max_corr for cu in chosen_cols):
            chosen_idx.append(int(idx))
            chosen_cols.append(col_u)
            if len(chosen_idx) >= max_k:
                break
    return np.asarray(chosen_idx, dtype=np.int64), chosen_cols


def _series_cartera(
    sel_idx: np.ndarray,
    band_weights: np.ndarray,
    R1: np.ndarray,
    R2: np.ndarray,
    RTim: np.ndarray,
    RAlp: np.ndarray,
    is_mask: np.ndarray,
    oos_mask: np.ndarray,
) -> dict[str, Any]:
    """Construye retornos OOS de cartera escalados causalmente por 1/sd_IS y pesos de banda."""
    if len(sel_idx) == 0:
        return {
            "n_sel": 0, "n_eff": 0.0, "sh_is": 0.0,
            "sh_tot": 0.0, "sh_tim": 0.0, "sh_alp": 0.0, "sh_2x": 0.0,
            "mdd10": 0.0, "p_oos": np.zeros(int(oos_mask.sum())),
            "p_tim": np.zeros(int(oos_mask.sum())),
            "p_alp": np.zeros(int(oos_mask.sum())),
            "p_2x": np.zeros(int(oos_mask.sum())),
        }
    is_sub = R1[np.ix_(is_mask, sel_idx)].astype(np.float64)
    sd_is = np.nanstd(is_sub, axis=0, ddof=1)
    sd_is = np.clip(np.where(np.isfinite(sd_is) & (sd_is > 1e-5), sd_is, 0.01), 0.0005, 0.15)
    w = (0.0063 / sd_is) * np.asarray(band_weights, dtype=np.float64)
    w = w / np.sum(w)

    p_is = np.nan_to_num(is_sub, nan=0.0) @ w
    p_oos = np.nan_to_num(R1[np.ix_(oos_mask, sel_idx)], nan=0.0) @ w
    p_tim = np.nan_to_num(RTim[np.ix_(oos_mask, sel_idx)], nan=0.0) @ w
    p_alp = np.nan_to_num(RAlp[np.ix_(oos_mask, sel_idx)], nan=0.0) @ w
    p_2x = np.nan_to_num(R2[np.ix_(oos_mask, sel_idx)], nan=0.0) @ w

    def _sh(arr: np.ndarray) -> float:
        s = float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0
        return float(np.sqrt(252.0) * np.mean(arr) / s) if s > 1e-9 else 0.0

    sd_o = float(np.std(p_oos, ddof=1)) if len(p_oos) > 1 else 0.0
    if sd_o > 1e-9:
        scaled = p_oos / (sd_o * np.sqrt(252.0)) * 10.0
        eq = np.cumsum(scaled)
        mdd10 = float(np.min(eq - np.maximum.accumulate(np.r_[0.0, eq])[1:]))
    else:
        mdd10 = 0.0

    return {
        "n_sel": int(len(sel_idx)),
        "n_eff": calcular_neff(is_sub, w),
        "n_eff_unw": _n_eff_pca(is_sub),
        "sh_is": _sh(p_is),
        "sh_tot": _sh(p_oos),
        "sh_tim": _sh(p_tim),
        "sh_alp": _sh(p_alp),
        "sh_2x": _sh(p_2x),
        "mdd10": mdd10,
        "p_oos": p_oos,
        "p_tim": p_tim,
        "p_alp": p_alp,
        "p_2x": p_2x,
    }


def _sharpe_vec(v: np.ndarray) -> float:
    if len(v) < 2:
        return 0.0
    s = float(np.std(v, ddof=1))
    return float(np.sqrt(252.0) * np.mean(v) / s) if s > 1e-9 else 0.0


def _tstat_vec(v: np.ndarray) -> float:
    if len(v) < 2:
        return 0.0
    s = float(np.std(v, ddof=1))
    return float(np.sqrt(len(v)) * np.mean(v) / s) if s > 1e-9 else 0.0


def _mdd_10_vec(v: np.ndarray) -> float:
    s = float(np.std(v, ddof=1)) if len(v) > 1 else 0.0
    if s <= 1e-9:
        return 0.0
    sc = v / (s * np.sqrt(252.0)) * 10.0
    eq = np.cumsum(sc)
    return float(np.min(eq - np.maximum.accumulate(np.r_[0.0, eq])[1:]))


def ejecutar_calibracion_v3(
    npz_path: Path | None = None,
    cat_path: Path | None = None,
) -> dict[str, Any]:
    """Ejecuta la calibración histórica de bandas C1..C4 sobre `universo_v2.npz` (DESC+REP A5)."""
    npz_p = Path(npz_path) if npz_path else (CACHE_DIR / "universo_v2.npz")
    cat_p = Path(cat_path) if cat_path else (CACHE_DIR / "catalogo_v2.parquet")
    cat = pd.read_parquet(cat_p)
    z = np.load(npz_p)

    fechas_int = z["fechas_int"].astype(np.int64)
    mask_dr = z["mask_dr"].astype(bool)
    verificar_sin_holdout_v2(fechas_int, mask_dr)

    R1 = z["r1"].astype(np.float64)
    R2 = z["r2"].astype(np.float64)
    RTim = z["r_timing"].astype(np.float64)
    RAlp = z["r_alpha"].astype(np.float64)
    TR = z["tr"].astype(np.float64)
    vix_prev = z["vix_prev"].astype(np.float64)

    nk = cat["null_kind"].to_numpy()
    rules = cat["rule_name"].to_numpy()
    tf_arr = cat["timeframe"].to_numpy()
    arq_arr = cat["archetype"].to_numpy()
    is_real = nk == "REAL"
    is_nulo_sim = nk == "NULO_SIM"
    rule_base = np.asarray([str(r).split("_h")[0] for r in rules])

    politicas = (
        "Solo_C1",
        "Solo_C2",
        "C1_C2_Igual",
        "C1_C2_Escalonada",
        "C1_C2_C3_Escalonada",
        "Control_C4",
        "NULO_SIM_P2",
    )
    pol_series: dict[str, list[dict[str, Any]]] = {p: [] for p in politicas}
    neff_series: dict[int, list[dict[str, Any]]] = {nt: [] for nt in NEFF_TARGETS}
    ind_rows: list[dict[str, Any]] = []

    for org in ORIGENES_V3_16:
        is_mask = (fechas_int < org) & mask_dr
        oos_end = _add_months_int(org, 12)
        oos_mask = (fechas_int >= org) & (fechas_int < oos_end) & mask_dr
        if is_mask.sum() < 252 or oos_mask.sum() < 40:
            continue

        fech = np.asarray([habilitada(str(rn), org) for rn in rules], dtype=bool)
        w3y = _add_months_int(org, -36)
        rec_mask = (fechas_int >= w3y) & is_mask

        st1 = compute_col_stats(R1, TR, is_mask, fechas_int, min_days=180)
        st2 = compute_col_stats(R2, TR, is_mask, fechas_int, min_days=180)
        st_rec = compute_col_stats(R1, TR, rec_mask, fechas_int, min_days=90)
        st_oos1 = compute_col_stats(R1, TR, oos_mask, fechas_int, min_days=40)
        st_tim = compute_col_stats(RTim, TR, oos_mask, fechas_int, min_days=40)

        t1 = st1["t"].to_numpy()
        sh1 = st1["sh"].to_numpy()
        sh2 = st2["sh"].to_numpy()
        ok1 = st1["ok"].to_numpy()
        pct_pos = st1["pct_yr_pos"].to_numpy()
        t_rec = np.where(st_rec["ok"].to_numpy(), st_rec["t"].to_numpy(), t1 * 0.5)
        ret_2x = np.where(sh1 > 1e-6, sh2 / np.maximum(sh1, 1e-6), 0.0)

        # Tasa multi-activo por regla base dentro de reales habilitadas
        elig_real = is_real & fech & ok1
        rule_pass: dict[str, tuple[float, int]] = {}
        for rb in np.unique(rule_base[elig_real]):
            m_rb = elig_real & (rule_base == rb)
            cnt_rb = int(m_rb.sum())
            rate_rb = float(np.mean(t1[m_rb] >= 1.5)) if cnt_rb > 0 else 0.0
            rule_pass[str(rb)] = (rate_rb, cnt_rb)

        bandas_org = np.full(len(cat), "C4", dtype=object)
        for j in np.flatnonzero(elig_real):
            rate_rb, cnt_rb = rule_pass.get(str(rule_base[j]), (0.0, 1))
            b = clasificar_banda(
                t_is=float(t1[j]),
                t_reciente=float(t_rec[j]),
                retencion_2x=float(ret_2x[j]),
                pct_anios_pos=float(pct_pos[j]),
                multiasset_pass_rate=rate_rb,
                n_assets_rule=cnt_rb,
                fric_r=0.03,
            )
            bandas_org[j] = b
            if st_oos1["ok"].iloc[j]:
                ind_rows.append({
                    "origen": int(org),
                    "banda": b,
                    "timeframe": str(tf_arr[j]),
                    "archetype": str(arq_arr[j]),
                    "sh_oos": float(st_oos1["sh"].iloc[j]),
                    "tim_oos": float(st_tim["sh"].iloc[j]),
                    "oos_pos": float(st_oos1["sh"].iloc[j] > 0.0),
                })

        scores = t1
        idx_c1, cols_c1 = _greedy_select_scored(
            np.flatnonzero(elig_real & (bandas_org == "C1")), scores, R1[is_mask], max_corr=0.35, max_k=30
        )
        idx_c2, _ = _greedy_select_scored(
            np.flatnonzero(elig_real & (bandas_org == "C2")), scores, R1[is_mask], max_corr=0.35, max_k=30
        )
        idx_c12 = np.concatenate([idx_c1, idx_c2]).astype(np.int64)
        _, cols_c12 = _greedy_select_scored(
            idx_c12, scores, R1[is_mask], max_corr=0.35, max_k=40
        )
        # Reconstruir C1+C2 permitiendo C2 decorrelacionada frente a C1 ya elegida
        idx_c2_after_c1, cols_c12_real = _greedy_select_scored(
            np.flatnonzero(elig_real & (bandas_org == "C2")),
            scores,
            R1[is_mask],
            max_corr=0.35,
            max_k=25,
            existing_cols=cols_c1,
        )
        idx_c12_comb = np.concatenate([idx_c1, idx_c2_after_c1]).astype(np.int64)
        w_c12_igual = np.ones(len(idx_c12_comb), dtype=np.float64)
        w_c12_esc = np.concatenate([
            np.full(len(idx_c1), PESOS_BASE["C1"], dtype=np.float64),
            np.full(len(idx_c2_after_c1), PESOS_BASE["C2"], dtype=np.float64),
        ])

        idx_c3_extra, _ = _greedy_select_scored(
            np.flatnonzero(elig_real & (bandas_org == "C3")),
            scores,
            R1[is_mask],
            max_corr=0.25,
            max_k=15,
            existing_cols=cols_c12_real,
        )
        idx_c123_comb = np.concatenate([idx_c12_comb, idx_c3_extra]).astype(np.int64)
        w_c123_esc = np.concatenate([
            w_c12_esc,
            np.full(len(idx_c3_extra), PESOS_BASE["C3"], dtype=np.float64),
        ])

        idx_c4, _ = _greedy_select_scored(
            np.flatnonzero(elig_real & (bandas_org == "C4")),
            scores,
            R1[is_mask],
            max_corr=0.35,
            max_k=20,
        )
        elig_nulo = is_nulo_sim & fech & ok1 & (t1 >= 1.5) & (t_rec > 0.0) & (ret_2x >= 0.50) & (pct_pos >= 0.55)
        idx_nulo, _ = _greedy_select_scored(np.flatnonzero(elig_nulo), scores, R1[is_mask], max_corr=0.35, max_k=20)

        specs = {
            "Solo_C1": (idx_c1, np.ones(len(idx_c1))),
            "Solo_C2": (idx_c2, np.ones(len(idx_c2))),
            "C1_C2_Igual": (idx_c12_comb, w_c12_igual),
            "C1_C2_Escalonada": (idx_c12_comb, w_c12_esc),
            "C1_C2_C3_Escalonada": (idx_c123_comb, w_c123_esc),
            "Control_C4": (idx_c4, np.ones(len(idx_c4))),
            "NULO_SIM_P2": (idx_nulo, np.ones(len(idx_nulo))),
        }
        vix_oos = vix_prev[oos_mask]
        for p_name, (p_idx, p_w) in specs.items():
            ev = _series_cartera(p_idx, p_w, R1, R2, RTim, RAlp, is_mask, oos_mask)
            ev["origen"] = int(org)
            ev["vix_hi"] = vix_oos >= 20.0
            pol_series[p_name].append(ev)

        # Barrido de N_eff objetivo sobre C1_C2_Escalonada (más C3 decorrelacionada si hace falta para llegar a 20)
        pool_ord = np.concatenate([idx_c12_comb, idx_c3_extra]).astype(np.int64)
        w_pool = np.concatenate([w_c12_esc, np.full(len(idx_c3_extra), PESOS_BASE["C3"], dtype=np.float64)])
        for nt in NEFF_TARGETS:
            sel_nt = pool_ord[:1]
            w_nt = w_pool[:1]
            for k_end in range(1, len(pool_ord) + 1):
                sel_nt = pool_ord[:k_end]
                w_nt = w_pool[:k_end]
                ne_cur = calcular_neff(R1[np.ix_(is_mask, sel_nt)], w_nt)
                if ne_cur >= float(nt):
                    break
            ev_nt = _series_cartera(sel_nt, w_nt, R1, R2, RTim, RAlp, is_mask, oos_mask)
            ev_nt["origen"] = int(org)
            neff_series[nt].append(ev_nt)

    def _agg_runs(runs: list[dict[str, Any]]) -> dict[str, Any]:
        if not runs:
            return {"origenes": 0, "sh_tot": 0.0, "sh_tim": 0.0, "sh_alp": 0.0, "sh_2x": 0.0}
        cat_oos = np.concatenate([r["p_oos"] for r in runs])
        cat_tim = np.concatenate([r["p_tim"] for r in runs])
        cat_alp = np.concatenate([r["p_alp"] for r in runs])
        cat_2x = np.concatenate([r["p_2x"] for r in runs])
        sh_orgs = [r["sh_tot"] for r in runs if r["n_sel"] > 0]
        tim_orgs = [r["sh_tim"] for r in runs if r["n_sel"] > 0]
        return {
            "origenes": int(sum(1 for r in runs if r["n_sel"] > 0)),
            "n_sel_medio": round(float(np.mean([r["n_sel"] for r in runs])), 2),
            "n_eff_medio": round(float(np.mean([r["n_eff"] for r in runs])), 2),
            "sh_is": round(float(np.mean([r["sh_is"] for r in runs])), 3),
            "sh_tot": round(_sharpe_vec(cat_oos), 3),
            "t_tot": round(_tstat_vec(cat_oos), 2),
            "sh_tim": round(_sharpe_vec(cat_tim), 3),
            "t_tim": round(_tstat_vec(cat_tim), 2),
            "sh_alp": round(_sharpe_vec(cat_alp), 3),
            "sh_2x": round(_sharpe_vec(cat_2x), 3),
            "p_oos_pos": round(float(np.mean([x > 0.0 for x in sh_orgs])), 3) if sh_orgs else 0.0,
            "p_tim_pos": round(float(np.mean([x > 0.0 for x in tim_orgs])), 3) if tim_orgs else 0.0,
            "p10_sharpe": round(float(np.percentile(sh_orgs, 10)), 3) if sh_orgs else 0.0,
            "mdd10_oos": round(_mdd_10_vec(cat_oos), 2),
        }

    res_pol = {p: _agg_runs(runs) for p, runs in pol_series.items()}
    res_neff = {str(nt): _agg_runs(runs) for nt, runs in neff_series.items()}

    # Matriz de equivalencia por (banda, timeframe, archetype)
    df_ind = pd.DataFrame(ind_rows)
    eq_bta: list[dict[str, Any]] = []
    por_banda_ind: dict[str, dict[str, Any]] = {}
    if len(df_ind):
        for b, g in df_ind.groupby("banda"):
            por_banda_ind[str(b)] = {
                "n_obs": int(len(g)),
                "sh_oos_medio": round(float(g["sh_oos"].mean()), 3),
                "tim_oos_medio": round(float(g["tim_oos"].mean()), 3),
                "p_oos_pos": round(float(g["oos_pos"].mean()), 3),
            }
        for (b, tf, arq), g in df_ind.groupby(["banda", "timeframe", "archetype"]):
            eq_bta.append({
                "banda": str(b),
                "timeframe": str(tf),
                "archetype": str(arq),
                "n_obs": int(len(g)),
                "sh_oos_medio": round(float(g["sh_oos"].mean()), 3),
                "tim_oos_medio": round(float(g["tim_oos"].mean()), 3),
                "p_oos_pos": round(float(g["oos_pos"].mean()), 3),
            })

    # Régimen VIX (< 20 vs >= 20) por política
    reg_vix: dict[str, dict[str, Any]] = {}
    for p_name in ("Solo_C1", "C1_C2_Escalonada", "C1_C2_C3_Escalonada"):
        runs = pol_series[p_name]
        lo_r = np.concatenate([r["p_oos"][~r["vix_hi"]] for r in runs if (~r["vix_hi"]).any()])
        hi_r = np.concatenate([r["p_oos"][r["vix_hi"]] for r in runs if r["vix_hi"].any()])
        lo_t = np.concatenate([r["p_tim"][~r["vix_hi"]] for r in runs if (~r["vix_hi"]).any()])
        hi_t = np.concatenate([r["p_tim"][r["vix_hi"]] for r in runs if r["vix_hi"].any()])
        reg_vix[p_name] = {
            "vix_bajo": {"n_dias": int(len(lo_r)), "sh_tot": round(_sharpe_vec(lo_r), 3), "sh_tim": round(_sharpe_vec(lo_t), 3)},
            "vix_alto": {"n_dias": int(len(hi_r)), "sh_tot": round(_sharpe_vec(hi_r), 3), "sh_tim": round(_sharpe_vec(hi_t), 3)},
        }

    # Regla de decisión basada en datos observados en el pasado
    cand_ops = ["Solo_C1", "C1_C2_Escalonada", "C1_C2_C3_Escalonada"]
    opt_pol = max(
        cand_ops,
        key=lambda p: (res_pol[p]["sh_tim"] + 0.5 * res_pol[p]["sh_tot"] + 0.25 * res_pol[p]["p10_sharpe"]),
    )
    opt_neff = max(
        NEFF_TARGETS,
        key=lambda nt: (res_neff[str(nt)]["sh_tim"] + 0.5 * res_neff[str(nt)]["sh_tot"]),
    )
    pesos_dec = dict(PESOS_BASE)
    if res_pol["C1_C2_C3_Escalonada"]["sh_tim"] < res_pol["C1_C2_Escalonada"]["sh_tim"] - 0.05:
        pesos_dec["C3"] = 0.0

    regla = {
        "politica_optima": opt_pol,
        "n_eff_objetivo": int(opt_neff),
        "rango_neff_recomendado": [max(3, int(opt_neff) - 3), int(opt_neff) + 5],
        "cadencia_regeneracion_meses": 12,
        "pesos_banda": pesos_dec,
        "umbrales": {
            "C1": "t_IS >= 2.0, t_rec36m > 0.5, ret2x >= 0.65, anios+ >= 60%, multiasset >= 40% (o solo-activo t >= 2.2), fric <= 0.08R",
            "C2": "t_IS >= 1.5, t_rec36m > 0.0, ret2x >= 0.50, anios+ >= 55%, fric <= 0.08R",
            "C3": "1.0 <= t_IS < 1.5 (o C2 sin consistencia) con ret2x >= 0.40, solo entra si |corr| <= 0.25",
            "C4": "fric > 0.08R o t_IS < 1.0 o ret2x < 0.40 (control negativo / excluida)",
        },
    }

    return {
        "familia": FAMILIA,
        "ventana": "2010-01-04..2026-09-30 (DESC+REP A5; HOLDOUT/TERMINAL sellados)",
        "origenes_anuales": list(ORIGENES_V3_16),
        "politicas": res_pol,
        "curva_neff": res_neff,
        "por_banda_individual": por_banda_ind,
        "equivalencia_bta": eq_bta,
        "regimen_vix": reg_vix,
        "regla_decision": regla,
    }


def cargar_calibracion(path: Path | None = None) -> dict[str, Any] | None:
    p = Path(path) if path else CONFIG_PATH
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def evaluar_candidata(
    t_is: float,
    retencion_2x: float,
    pct_anios_pos: float,
    timeframe: str = "H1",
    archetype: str = "TREND_BO",
    fric_r: float = 0.04,
    t_reciente: float | None = None,
    multiasset_pass_rate: float = 0.5,
    n_assets_rule: int = 1,
    m_pruebas: int = 1,
    n_eff_actual: float = 1.0,
    cal: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Evalúa una estrategia o celda presente contra la matriz calibrada Presente <-> Pasado."""
    c = cal if cal is not None else cargar_calibracion()
    t_adj = dsr_ajuste_t(t_is, m_pruebas)
    t_rec = (t_adj * 0.6) if t_reciente is None else float(t_reciente)
    banda = clasificar_banda(
        t_is=t_adj,
        t_reciente=t_rec,
        retencion_2x=retencion_2x,
        pct_anios_pos=pct_anios_pos,
        multiasset_pass_rate=multiasset_pass_rate,
        n_assets_rule=n_assets_rule,
        fric_r=fric_r,
    )

    pesos = (c or {}).get("regla_decision", {}).get("pesos_banda", PESOS_BASE)
    peso = float(pesos.get(banda, 0.0))
    esperado = None
    if c:
        for row in c.get("equivalencia_bta", []):
            if row["banda"] == banda and row["timeframe"] == timeframe and row["archetype"] == archetype:
                esperado = row
                break
        if esperado is None:
            esperado = c.get("por_banda_individual", {}).get(banda)

    alertas: list[str] = []
    if timeframe == "H1":
        alertas.append("TF=H1: decay más rápido (regenerar cada 12m y cuidar fricción)")
    if m_pruebas > 10:
        alertas.append(f"M_pruebas={m_pruebas}: t ajustado {t_is:.2f} -> {t_adj:.2f}")
    if n_eff_actual < 4.0:
        alertas.append(f"N_eff={n_eff_actual:.1f} < 4: priorizar ortogonalidad (|corr|<=0.25)")
    if fric_r > 0.06:
        alertas.append(f"fric_R={fric_r:.3f} cerca de techo 0.08R")

    veredicto = (
        "DESCARTAR_C4" if banda == "C4" or peso <= 0.0
        else ("NUCLEO_C1" if banda == "C1" else ("EXPANSION_C2" if banda == "C2" else "CONDICIONAL_DECORR_C3"))
    )
    return {
        "banda": banda,
        "t_observado": round(float(t_is), 3),
        "t_ajustado_m": round(float(t_adj), 3),
        "peso_sugerido": peso,
        "veredicto_cartera": veredicto,
        "esperado_oos": esperado,
        "alertas_equivalencia": alertas,
    }


def resumen_linea(cal: dict[str, Any] | None = None) -> str:
    """Resumen compacto de 1 línea para mostrar en lanzar/preflight/diagnóstico."""
    c = cal if cal is not None else cargar_calibracion()
    if not c:
        return "Confianza V3: sin calibrar (correr `python tools/calibrar_confianza_v3.py correr`)"
    reg = c.get("regla_decision", {})
    pol = reg.get("politica_optima", "?")
    ps = c.get("politicas", {}).get(pol, {})
    return (
        f"Confianza V3 [{pol} | N_eff objetivo={reg.get('n_eff_objetivo', '?')}]: "
        f"Sh_tot={ps.get('sh_tot', 0):+.2f}, Sh_timing={ps.get('sh_tim', 0):+.2f}, "
        f"p10={ps.get('p10_sharpe', 0):+.2f}, pesos={reg.get('pesos_banda', {})}"
    )


def generar_markdown(res: dict[str, Any]) -> str:
    """Genera RESULTADO.md conforme al protocolo (con Diagnóstico de grilla y Episodios)."""
    md = [
        "# META_SIMULADOR_CONFIANZA_V3: Calibración Histórica de Canastas por Nivel de Confianza (`C1..C4`)",
        "",
        f"Estado: RESULTADO — EF2 sobre `{res['ventana']}`.",
        "",
        "## 1. Competencia de Canastas por Nivel de Confianza (16 orígenes anuales 2010–2025, `10% vol` causal)",
        "| Política / Banda | `N sel` | `N_eff` | `Sh IS` | `Sh OOS (1x)` | **`Sh Timing`** | `Sh Alpha` | `Sh 2x` | `P(OOS>0)` | `p10 Sh` | `MDD@10%` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for p, r in res["politicas"].items():
        md.append(
            f"| `{p}` | {r.get('n_sel_medio', 0):.1f} | {r.get('n_eff_medio', 0):.2f} | "
            f"{r.get('sh_is', 0):+.3f} | {r.get('sh_tot', 0):+.3f} | **{r.get('sh_tim', 0):+.3f}** | "
            f"{r.get('sh_alp', 0):+.3f} | {r.get('sh_2x', 0):+.3f} | {r.get('p_oos_pos', 0):.3f} | "
            f"{r.get('p10_sharpe', 0):+.3f} | {r.get('mdd10_oos', 0):.2f}% |"
        )
    md += [
        "",
        "## 2. Escalado por `N_eff` sobre Canasta Escalonada (`C1 + 0,6·C2 + 0,25·C3`)",
        "| `N_eff` objetivo | `N sel` | `N_eff` real | `Sh OOS (1x)` | **`Sh Timing`** | `Sh 2x` | `P(OOS>0)` | `p10 Sh` | `MDD@10%` |",
        "| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for nt, r in res["curva_neff"].items():
        md.append(
            f"| `{nt}` | {r.get('n_sel_medio', 0):.1f} | {r.get('n_eff_medio', 0):.2f} | "
            f"{r.get('sh_tot', 0):+.3f} | **{r.get('sh_tim', 0):+.3f}** | {r.get('sh_2x', 0):+.3f} | "
            f"{r.get('p_oos_pos', 0):.3f} | {r.get('p10_sharpe', 0):+.3f} | {r.get('mdd10_oos', 0):.2f}% |"
        )
    reg = res["regla_decision"]
    md += [
        "",
        "## 3. Regla Operativa Derivada (Presente ↔ Pasado)",
        f"- **Política óptima:** `{reg['politica_optima']}` con **`N_eff` objetivo = `{reg['n_eff_objetivo']}`** (rango `{reg['rango_neff_recomendado']}`), regeneración cada `{reg['cadencia_regeneracion_meses']}` meses.",
        f"- **Pesos por banda:** `{reg['pesos_banda']}`.",
        "",
        "Diagnóstico de grilla: no aplica — evaluación walk-forward sobre 7 políticas anidadas y 5 niveles de `N_eff` pre-registrados, sin optimización sobre el OOS.",
        "Episodios: evaluado sobre 16 orígenes anuales no solapados (`2010..2025`, OOS de 12 meses cada uno) estrictamente en `DESC+REP` A5.",
    ]
    return "\n".join(md) + "\n"
