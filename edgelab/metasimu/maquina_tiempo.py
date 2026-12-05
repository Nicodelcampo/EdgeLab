"""Máquina del Tiempo (`Módulo 2` de `META_SIMULADOR_EDGELAB`): 7 orígenes 2012..2024, protocolos P1..P5 y 4 ejes de N."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np
import pandas as pd

from edgelab.holdout import a5_bloque

ORIGENES_INT = (20120101, 20140101, 20160101, 20180101, 20200101, 20220101, 20240101)


def _add_months_int(ymd: int, months: int) -> int:
    dt = pd.Timestamp(str(ymd)) + pd.DateOffset(months=months)
    return int(dt.strftime("%Y%m%d"))


def _sub_years_int(ymd: int, years: int) -> int:
    if years >= 50:
        return 19000101
    dt = pd.Timestamp(str(ymd)) - pd.DateOffset(years=years)
    return int(dt.strftime("%Y%m%d"))


def compute_col_stats(M: np.ndarray, TR: np.ndarray, row_mask: np.ndarray, fechas_int: np.ndarray, min_days: int = 180) -> pd.DataFrame:
    """Estadísticas vectorizadas por columna sobre `row_mask` (totalmente causales al rango dado)."""
    sub = M[row_mask].astype(np.float64)
    tr_sub = TR[row_mask].astype(np.float64)
    f_sub = fechas_int[row_mask]
    yrs = f_sub // 10000

    valid = np.isfinite(sub)
    cnt = valid.sum(axis=0)
    clean = np.where(valid, sub, 0.0)

    # Medir solo donde hay días válidos suficientes; donde cnt == 0 evitar divisiones
    ok = cnt >= min_days
    mu = np.zeros(sub.shape[1], dtype=np.float64)
    sd = np.zeros(sub.shape[1], dtype=np.float64)
    sh = np.zeros(sub.shape[1], dtype=np.float64)
    tstat = np.zeros(sub.shape[1], dtype=np.float64)
    top5_share = np.ones(sub.shape[1], dtype=np.float64)
    tr_yr = np.zeros(sub.shape[1], dtype=np.float64)
    pct_yr_pos = np.zeros(sub.shape[1], dtype=np.float64)

    for j in range(sub.shape[1]):
        if not ok[j]:
            continue
        v = sub[valid[:, j], j]
        m = float(np.mean(v))
        s = float(np.std(v, ddof=1)) if len(v) > 1 else 0.0
        mu[j] = m
        sd[j] = s
        if s > 1e-9:
            sh[j] = np.sqrt(252.0) * m / s
            tstat[j] = np.sqrt(len(v)) * m / s
        tot = float(np.sum(v))
        if tot > 1e-8:
            t5 = float(np.sum(np.sort(v)[-5:]))
            top5_share[j] = t5 / tot
        tr_j = tr_sub[valid[:, j], j]
        tr_yr[j] = 252.0 * float(np.mean(tr_j))

        # % años positivos
        yv = yrs[valid[:, j]]
        uy = np.unique(yv)
        if len(uy) > 0:
            pos_y = sum(1 for y in uy if np.sum(v[yv == y]) > 0.0)
            pct_yr_pos[j] = pos_y / len(uy)

    return pd.DataFrame({
        "cnt": cnt,
        "ok": ok,
        "mu": mu,
        "sd": sd,
        "sh": sh,
        "t": tstat,
        "top5_share": top5_share,
        "tr_yr": tr_yr,
        "pct_yr_pos": pct_yr_pos,
    })


def _n_eff_pca(M_sub: np.ndarray) -> float:
    if M_sub.shape[1] <= 1 or M_sub.shape[0] < 20:
        return float(M_sub.shape[1])
    X = np.nan_to_num(M_sub, nan=0.0)
    sd = X.std(axis=0)
    keep = sd > 1e-9
    if keep.sum() <= 1:
        return float(keep.sum())
    X = X[:, keep]
    corr = np.corrcoef(X, rowvar=False)
    corr = np.nan_to_num(corr, nan=0.0)
    eig = np.maximum(np.linalg.eigvalsh(corr), 0.0)
    s = float(eig.sum())
    if s <= 1e-9:
        return 1.0
    p = eig / s
    return float(1.0 / np.sum(p * p))


def greedy_decorr_select(
    candidates: np.ndarray,
    scores: np.ndarray,
    M_is: np.ndarray,
    max_corr: float = 0.25,
    max_k: int = 30,
) -> np.ndarray:
    """Selecciona greedy por score decreciente exigiendo |corr_IS| <= max_corr respecto a ya seleccionadas."""
    if len(candidates) == 0:
        return candidates
    order = candidates[np.argsort(-scores[candidates])]
    X = np.nan_to_num(M_is[:, order], nan=0.0)
    # Normalizar columnas para producto punto = correlacion aproximada rápida
    norms = np.linalg.norm(X, axis=0)
    chosen_idx: list[int] = []
    chosen_cols: list[np.ndarray] = []

    for pos_in_ord, idx in enumerate(order):
        if norms[pos_in_ord] < 1e-9:
            continue
        col = X[:, pos_in_ord] - np.mean(X[:, pos_in_ord])
        nrm = float(np.linalg.norm(col))
        if nrm < 1e-9:
            continue
        col_u = col / nrm
        ok = True
        for cu in chosen_cols:
            if abs(float(np.dot(col_u, cu))) > max_corr:
                ok = False
                break
        if ok:
            chosen_idx.append(int(idx))
            chosen_cols.append(col_u)
            if len(chosen_idx) >= max_k:
                break
    return np.asarray(chosen_idx, dtype=np.int64)


def eval_portfolio(
    sel_idx: np.ndarray,
    R1: np.ndarray,
    R2: np.ndarray,
    is_mask: np.ndarray,
    oos_mask: np.ndarray,
    oos_stats: pd.DataFrame,
    weights_raw: np.ndarray | None = None,
) -> dict:
    """Evalúa cartera ponderada por 1/sd_IS causal (jamás usa sd_OOS) sobre IS y OOS."""
    if len(sel_idx) == 0:
        return {
            "n_sel": 0, "n_eff": 0.0, "sh_is": 0.0, "sh_oos": 0.0, "sh_oos_2x": 0.0,
            "retention": 0.0, "oos_pos": False, "fdr_oos": 1.0, "mdd10_oos": 0.0,
        }
    is_sub = R1[np.ix_(is_mask, sel_idx)].astype(np.float64)
    oos_sub1 = R1[np.ix_(oos_mask, sel_idx)].astype(np.float64)
    oos_sub2 = R2[np.ix_(oos_mask, sel_idx)].astype(np.float64)

    sd_is = np.nanstd(is_sub, axis=0, ddof=1)
    sd_is = np.clip(np.where(np.isfinite(sd_is) & (sd_is > 1e-5), sd_is, 0.01), 0.0005, 0.15)
    inv_sd = (0.0063 / sd_is)  # normalizar cada pata a ~10% vol anual IS
    if weights_raw is not None:
        w = inv_sd * weights_raw
    else:
        w = inv_sd
    w = w / np.sum(w)

    p_is = np.nan_to_num(is_sub, nan=0.0) @ w
    p_oos1 = np.nan_to_num(oos_sub1, nan=0.0) @ w
    p_oos2 = np.nan_to_num(oos_sub2, nan=0.0) @ w

    sh_is = float(np.sqrt(252.0) * np.mean(p_is) / np.std(p_is, ddof=1)) if np.std(p_is, ddof=1) > 1e-9 else 0.0
    sd_o1 = float(np.std(p_oos1, ddof=1))
    sd_o2 = float(np.std(p_oos2, ddof=1))
    sh_oos = float(np.sqrt(252.0) * np.mean(p_oos1) / sd_o1) if sd_o1 > 1e-9 else 0.0
    sh_oos2 = float(np.sqrt(252.0) * np.mean(p_oos2) / sd_o2) if sd_o2 > 1e-9 else 0.0

    # MDD en OOS normalizado a 10% vol anual (usando sd_o1 para comparabilidad de forma)
    if sd_o1 > 1e-9:
        p10 = p_oos1 / (sd_o1 * np.sqrt(252.0)) * 10.0
        eq = np.cumsum(p10)
        mdd10 = float(np.min(eq - np.maximum.accumulate(np.r_[0.0, eq])[1:]))
    else:
        mdd10 = 0.0

    fdr_oos = float(np.mean(oos_stats["sh"].to_numpy()[sel_idx] <= 0.0))
    ret = (sh_oos / sh_is) if sh_is > 0.05 else 0.0
    return {
        "n_sel": int(len(sel_idx)),
        "n_eff": round(_n_eff_pca(is_sub), 2),
        "sh_is": round(sh_is, 3),
        "sh_oos": round(sh_oos, 3),
        "sh_oos_2x": round(sh_oos2, 3),
        "retention": round(ret, 3),
        "oos_pos": bool(sh_oos > 0.0),
        "fdr_oos": round(fdr_oos, 3),
        "mdd10_oos": round(mdd10, 2),
    }


def run_protocol_at_origin(
    proto: str,
    cat: pd.DataFrame,
    gen_mask: np.ndarray,
    R1: np.ndarray,
    R2: np.ndarray,
    TR: np.ndarray,
    fechas_int: np.ndarray,
    mask_dr: np.ndarray,
    blq_arr: np.ndarray,
    origin_ymd: int,
) -> dict:
    """Ejecuta un protocolo congelado en el origen `origin_ymd` (IS estrictamente < origin_ymd, OOS [origin, +24m) en DR)."""
    is_exp = (fechas_int < origin_ymd) & mask_dr
    is_6y = (fechas_int >= _sub_years_int(origin_ymd, 6)) & (fechas_int < origin_ymd) & mask_dr
    oos_end = min(_add_months_int(origin_ymd, 24), 20261001)
    oos_m = (fechas_int >= origin_ymd) & (fechas_int < oos_end) & mask_dr

    st_oos = compute_col_stats(R1, TR, oos_m, fechas_int, min_days=120)

    if proto == "P1_Naive_IS":
        st = compute_col_stats(R1, TR, is_6y, fechas_int, min_days=200)
        sel = np.flatnonzero(gen_mask & st["ok"].to_numpy() & (st["t"].to_numpy() >= 2.0))
        return eval_portfolio(sel, R1, R2, is_6y, oos_m, st_oos)

    if proto == "P2_Split_Chrono":
        f_is = fechas_int[is_exp]
        if len(f_is) < 400:
            return eval_portfolio(np.array([], dtype=np.int64), R1, R2, is_exp, oos_m, st_oos)
        cut_chrono = int(f_is[int(len(f_is) * 0.70)])
        m_a = is_exp & (fechas_int < cut_chrono)
        m_b = is_exp & (fechas_int >= cut_chrono)
        sa = compute_col_stats(R1, TR, m_a, fechas_int, min_days=150)
        sb = compute_col_stats(R1, TR, m_b, fechas_int, min_days=100)
        sel = np.flatnonzero(
            gen_mask & sa["ok"].to_numpy() & sb["ok"].to_numpy()
            & (sa["t"].to_numpy() >= 1.5) & (sb["t"].to_numpy() >= 0.8)
        )
        return eval_portfolio(sel, R1, R2, is_exp, oos_m, st_oos)

    m_desc = is_exp & (blq_arr == "DESC")
    m_rep = is_exp & (blq_arr == "REP")
    sd_desc = compute_col_stats(R1, TR, m_desc, fechas_int, min_days=150)
    sd_rep = compute_col_stats(R1, TR, m_rep, fechas_int, min_days=50)
    st_full = compute_col_stats(R1, TR, is_exp, fechas_int, min_days=200)

    if proto == "P3_Interleaved_A5":
        sel = np.flatnonzero(
            gen_mask & sd_desc["ok"].to_numpy() & sd_rep["ok"].to_numpy()
            & (sd_desc["t"].to_numpy() >= 1.5) & (sd_rep["t"].to_numpy() >= 0.8)
        )
        return eval_portfolio(sel, R1, R2, is_exp, oos_m, st_oos)

    # Tasa de paso multi-activo por (rule_name, timeframe, is_null) en DESC < origin_ymd
    sh_desc = sd_desc["sh"].to_numpy()
    ok_desc = sd_desc["ok"].to_numpy()
    pass_rate = np.zeros(len(cat), dtype=np.float64)
    grp_cols = ["rule_name", "timeframe", "is_null"]
    for _, idxs in cat.groupby(grp_cols).groups.items():
        ix = np.asarray(list(idxs), dtype=np.int64)
        if cat["is_multi_asset"].iloc[ix[0]]:
            pass_rate[ix] = 1.0
        else:
            valid_ix = ix[ok_desc[ix]]
            if len(valid_ix) >= 3:
                rate = float(np.mean(sh_desc[valid_ix] > 0.0))
                pass_rate[ix] = rate

    if proto == "P4_MultiAsset_Transfer":
        sel = np.flatnonzero(
            gen_mask & sd_desc["ok"].to_numpy()
            & (sd_desc["t"].to_numpy() >= 1.2)
            & (pass_rate >= 0.50)
        )
        return eval_portfolio(sel, R1, R2, is_exp, oos_m, st_oos)

    if proto == "P5_EdgeLab_Full":
        st_2x = compute_col_stats(R2, TR, is_exp, fechas_int, min_days=200)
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
        sel = greedy_decorr_select(cand, st_full["t"].to_numpy(), R1[is_exp], max_corr=0.25, max_k=30)
        return eval_portfolio(sel, R1, R2, is_exp, oos_m, st_oos)

    raise ValueError(f"Protocolo desconocido: {proto}")
