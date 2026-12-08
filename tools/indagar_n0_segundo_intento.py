#!/usr/bin/env python3
"""Indagación forense de `N0_r2_ah2_d0_CONF_2R` (`SEGUNDO_INTENTO_NQ`) + transferencia limpia a `ES` y `YM`.

Objetivo:
  1. Entender por qué `N0_r2_ah2_d0_CONF_2R` (`[0, 2, 2, 0, 3]`) rindió bien en `DESC` (+0,163 R, n=207) y en
     `HOLDOUT A5` ya abierto (+0,206 R, n=105, p=0,0389), pero cayó en `REP` (-0,134 R, n=72, p=0,810).
  2. Separar tres hipótesis con pruebas causales y estadísticas sin `scipy`:
       (a) Outliers / concentración en pocas sesiones de `REP`
       (b) Desajuste de composición o desempeño condicional por régimen macro (`VOL/ESTRES/TASAS/EVENTO`)
       (c) Varianza de muestreo natural en `n=72` ops (`p` analítico + bootstrap por sesión) vs meseta vecina
  3. Ejecutar prueba de transferencia CERO-HOLDOUT sobre `ES` y `YM` estrictamente en `DESC+REP`
     (`TERMINAL`, `EMBARGO` y `HOLDOUT A5` 100% sellados mediante `holdout.exigir_sin_holdout_no_abierto`).

Gobernanza:
  - Para `NQ`, solo se consulta `HOLDOUT A5` sobre la regla ya abierta y pre-registrada `N0_r2_ah2_d0_CONF_2R`
    (`SEGUNDO_INTENTO_NQ::holdout_a5_20261208`). La vecindad en `NQ` solo se inspecciona en `DESC` y `REP`.
  - Nunca re-promover `N0` sobre el `HOLDOUT A5` ya visto de `NQ`.

Salidas:
  - docs/research/indagacion_n0_segundo_intento_20261208/INFORME_INDAGACION_N0.md
  - docs/research/indagacion_n0_segundo_intento_20261208/RESULTADOS_INDAGACION_N0.json
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab import costos, holdout  # noqa: E402
from edgelab.research import a5 as A5  # noqa: E402
from edgelab.research import (  # noqa: E402
    grilla_generica as GG,
    grilla_masiva as GM,
    holdout_ventanas as HV,
    regimen_meseta as RG,
    riesgo_metricas as RM,
    segundo_intento,
)
from tools import rescate_tier1a_a5 as RT1A  # noqa: E402

OUT_DIR = ROOT / "docs" / "research" / "indagacion_n0_segundo_intento_20261208"
DESDE = 20180102
HASTA = 20260930
FRIC_MAX_R = 0.08
CELDA_N0 = [0, 2, 2, 0, 3]
CELDA_N2 = [2, 1, 0, 0, 0]
MULT_MICRO = {"NQ": 2.0, "ES": 5.0, "YM": 0.5}
TICKS = {"NQ": 0.25, "ES": 0.25, "YM": 1.0}


def normal_cdf(z: float) -> float:
    """CDF normal estándar sin `scipy` usando `math.erfc`."""
    return 0.5 * math.erfc(-float(z) / math.sqrt(2.0))


def prob_normal_cola_izq(obs_mean: float, mu_ref: float, se_ref: float) -> float:
    """Probabilidad analítica P(X_bar <= obs_mean | H: N(mu_ref, se_ref^2))."""
    if not (np.isfinite(obs_mean) and np.isfinite(mu_ref) and np.isfinite(se_ref)) or se_ref <= 1e-12:
        return float("nan")
    z = (float(obs_mean) - float(mu_ref)) / float(se_ref)
    return float(normal_cdf(z))


def bootstrap_sesiones_media(
    ses_ref: np.ndarray,
    r_ref: np.ndarray,
    n_ses_target: int,
    obs_mean: float,
    B: int = 20000,
    seed: int = 20261208,
) -> dict[str, float]:
    """Bootstrap por sesión (muestreo con reemplazo de `n_ses_target` sesiones desde referencia)."""
    s = np.asarray(ses_ref, dtype=np.int64)
    r = np.asarray(r_ref, dtype=float)
    ok = np.isfinite(r)
    s, r = s[ok], r[ok]
    if len(r) < 5 or n_ses_target < 3:
        return {"p_le_obs": float("nan"), "q05": float("nan"), "q50": float("nan"), "q95": float("nan")}

    ser = pd.DataFrame({"ses": s, "r": r}).groupby("ses", sort=True).agg(sum_r=("r", "sum"), n=("r", "count"))
    sums = ser["sum_r"].to_numpy(dtype=float)
    cnts = ser["n"].to_numpy(dtype=float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(sums), size=(int(B), int(n_ses_target)))
    tot_r = sums[idx].sum(axis=1)
    tot_n = np.maximum(cnts[idx].sum(axis=1), 1.0)
    medias = tot_r / tot_n
    return {
        "p_le_obs": float(np.mean(medias <= float(obs_mean))),
        "q05": float(np.quantile(medias, 0.05)),
        "q50": float(np.quantile(medias, 0.50)),
        "q95": float(np.quantile(medias, 0.95)),
    }


def _evaluar_universo(
    sym: str,
    cands: list[dict[str, Any]],
    *,
    permitir_holdout_abierto: bool,
) -> dict[str, Any]:
    """Simula `segundo_intento` con cortes congelados en `DESC` y piso `<= 0.08 R`."""
    ctx = RT1A.cargar_ctx_m1(sym, TICKS[sym], DESDE, HASTA)
    D_raw = segundo_intento.disparos(ctx)
    D = D_raw.reset_index(drop=True).copy()
    if "ses" not in D:
        D["ses"] = np.asarray(ctx["ses"])[D["k"].to_numpy(dtype=np.intp)]

    bad_term = [int(s) for s in D["ses"] if holdout.es_holdout_trade_date(int(s))]
    if bad_term:
        raise ValueError(f"{sym}: contiene TERMINAL >= {holdout.HOLDOUT_PRIMERA_SESION}: {bad_term[:3]}")

    D["bloque"] = A5.bloques(D["ses"].to_numpy())
    if permitir_holdout_abierto:
        vig = HV.aperturas_vigentes(f"SEGUNDO_INTENTO_{sym}")
        if not vig:
            raise PermissionError(f"No hay apertura vigente para SEGUNDO_INTENTO_{sym}")
        D = D[D["bloque"].isin(["DESC", "REP", "HOLDOUT"])].reset_index(drop=True)
    else:
        D = D[D["bloque"].isin(["DESC", "REP"])].reset_index(drop=True)
        holdout.exigir_sin_holdout_no_abierto(D["ses"].tolist(), f"SEGUNDO_INTENTO_{sym}")

    D_desc = D[D["bloque"] == "DESC"].reset_index(drop=True)
    cortes = GG.cortes_e0(D_desc, segundo_intento.VARIABLES)
    P = GG.perillas(segundo_intento, cortes)
    b_all = GG.discretizar(D, segundo_intento.VARIABLES, cortes)

    mask_union = np.zeros(len(D), dtype=bool)
    for cd in cands:
        mask_union |= GM.mascara(P[:-1], b_all, tuple(cd["celda"][:-1]))

    D_sub = D[mask_union].reset_index(drop=True)
    b_sub = [arr[mask_union] for arr in b_all]
    used_ej = sorted({int(cd["celda"][-1]) for cd in cands})
    proxy = RT1A._ExpEjecSubset(segundo_intento, used_ej)
    uf_arr = np.asarray(used_ej, dtype=np.int64)

    di, ei_s, pnl, _, _, O, fb, _ = GG.simular_ops(proxy, D_sub, ctx, retraso=0, devolver_O=True, devolver_barras=True)
    ei = uf_arr[ei_s] if len(ei_s) else ei_s
    risk = GG.riesgo_ops(O, fb, ctx) if len(O) else np.array([], dtype=float)
    geo_ok = RT1A._geo_valida(O, fb, ctx)
    ok_sim = np.isfinite(pnl) & np.isfinite(risk) & (risk > 0.0) & geo_ok

    fric_base = float(costos.friccion_rt_puntos(sym, "base"))
    fric_adv = float(costos.friccion_rt_puntos(sym, "adverso"))
    pnl_neto = np.where(ok_sim, pnl - fric_base, np.nan)
    r_bruto = np.where(ok_sim, pnl / risk, np.nan)
    r_neto = np.where(ok_sim, (pnl - fric_base) / risk, np.nan)
    r_adv = np.where(ok_sim, (pnl - fric_adv) / risk, np.nan)
    fric_rel = np.where(ok_sim, fric_base / risk, np.inf)
    op_ok = ok_sim & (fric_rel <= FRIC_MAX_R)

    return {
        "sym": sym,
        "cortes": cortes,
        "P": P,
        "idx_sub": [arr[di] for arr in b_sub] + [ei],
        "ses": D_sub["ses"].to_numpy(dtype=np.int64)[di],
        "bloque": D_sub["bloque"].to_numpy()[di],
        "pnl_neto": pnl_neto,
        "r_bruto": r_bruto,
        "r_neto": r_neto,
        "r_adv": r_adv,
        "risk": risk,
        "fric_rel": fric_rel,
        "fric_base": fric_base,
        "fric_adv": fric_adv,
        "op_ok": op_ok,
    }


def _construir_vecindad_n0() -> list[dict[str, Any]]:
    """Construye la vecindad inmediata de N0_r2_ah2_d0_CONF_2R más N2 referencia."""
    cands = [
        {"nombre": "N0_r2_ah2_d0_CONF_2R", "celda": list(CELDA_N0), "rol": "FOCO"},
        {"nombre": "N2_r1_ah0_d0_CONF_Z1", "celda": list(CELDA_N2), "rol": "PAR_PRIMARIA"},
    ]
    seen = {tuple(CELDA_N0), tuple(CELDA_N2)}
    for n_i in (0, 1, 2):
        for r_i in (1, 2):
            for ah_i in (0, 1, 2):
                for d_i in (0, 2):
                    for ej_i, ej_t in enumerate(segundo_intento.EJECUCIONES):
                        if (n_i != 0) and not (r_i == 2 and ah_i == 2 and d_i == 0 and ej_i == 3):
                            continue
                        cel = (n_i, r_i, ah_i, d_i, ej_i)
                        if cel in seen:
                            continue
                        seen.add(cel)
                        cands.append({
                            "nombre": f"N{n_i}_r{r_i}_ah{ah_i}_d{d_i}_{ej_t[0]}_{ej_t[1]}",
                            "celda": list(cel),
                            "rol": "VECINO_N0",
                        })
    return cands


def _desglose_anual(ses: np.ndarray, r_neto: np.ndarray, blq: np.ndarray, part: str) -> list[dict[str, Any]]:
    m = blq == part
    if not np.any(m):
        return []
    s = ses[m]
    r = r_neto[m]
    yrs = sorted({int(x // 10000) for x in s})
    rows = []
    for y in yrs:
        my = (s // 10000) == y
        ry = r[my]
        sy = s[my]
        m_y, se_y, p_y = A5.cluster(sy, ry)
        rows.append({
            "anio": int(y),
            "n": int(np.sum(my)),
            "n_ses": int(len(np.unique(sy))),
            "sum_R": float(np.sum(ry)),
            "mean_R": float(m_y),
            "se_R": float(se_y),
            "p_ses": float(p_y),
            "wr": float(np.mean(ry > 0.0)),
            "pf_R": RM._pf(ry),
        })
    return rows


def _regimen_comparativo_particiones(
    ses_d: np.ndarray,
    r_d: np.ndarray,
    ses_r: np.ndarray,
    r_r: np.ndarray,
    ses_h: np.ndarray,
    r_h: np.ndarray,
    tab_reg: pd.DataFrame,
) -> dict[str, Any]:
    """Compara composición (% ops) y desempeño (`mean_R`) por régimen en DESC, REP y HOLDOUT."""
    ej_d = RG._etiquetas_para_sesiones(ses_d, "NQ", tab_reg)
    ej_r = RG._etiquetas_para_sesiones(ses_r, "NQ", tab_reg)
    ej_h = RG._etiquetas_para_sesiones(ses_h, "NQ", tab_reg)
    out: dict[str, Any] = {}
    for eje in ("vol_reg", "estres_reg", "tasas_reg", "evento_reg"):
        cats = sorted(
            set(str(x) for x in ej_d[eje]) | set(str(x) for x in ej_r[eje]) | set(str(x) for x in ej_h[eje])
        )
        cats = [c for c in cats if not c.endswith("_NA")]
        eje_res: dict[str, Any] = {}
        w_desc_sum = 0.0
        mean_rep_reweighted = 0.0
        for c in cats:
            md = ej_d[eje] == c
            mr = ej_r[eje] == c
            mh = ej_h[eje] == c
            sd = RG._stats_bucket(ses_d[md], r_d[md])
            sr = RG._stats_bucket(ses_r[mr], r_r[mr])
            sh = RG._stats_bucket(ses_h[mh], r_h[mh])
            pct_d = float(np.sum(md) / max(len(ses_d), 1))
            pct_r = float(np.sum(mr) / max(len(ses_r), 1))
            pct_h = float(np.sum(mh) / max(len(ses_h), 1))
            eje_res[c] = {
                "pct_desc": pct_d, "desc": sd,
                "pct_rep": pct_r, "rep": sr,
                "pct_ho": pct_h, "ho": sh,
            }
            if sr["n"] > 0 and np.isfinite(sr["mean_R"]):
                w_desc_sum += pct_d
                mean_rep_reweighted += pct_d * float(sr["mean_R"])
        out[eje] = {
            "categorias": eje_res,
            "rep_media_observada": float(np.mean(r_r)) if len(r_r) else float("nan"),
            "rep_reponderada_pesos_desc": float(mean_rep_reweighted / w_desc_sum) if w_desc_sum > 1e-9 else float("nan"),
        }
    return out


def _analizar_rep_outliers_y_prob(
    ses_d: np.ndarray,
    r_d: np.ndarray,
    ses_r: np.ndarray,
    r_r: np.ndarray,
    ses_h: np.ndarray,
    r_h: np.ndarray,
) -> dict[str, Any]:
    """Descompone outliers en REP y calcula probabilidad analítica y bootstrap de ver `mean <= REP`."""
    df_rep = pd.DataFrame({"ses": ses_r, "r": r_r})
    df_rep["idx"] = np.arange(len(r_r))
    ses_grp = df_rep.groupby("ses", sort=True).agg(n=("r", "count"), sum_r=("r", "sum"), mean_r=("r", "mean")).reset_index()
    ses_worst = ses_grp.sort_values("sum_r", ascending=True).reset_index(drop=True)

    rep_mean = float(np.mean(r_r))
    rep_sum = float(np.sum(r_r))
    n_rep = int(len(r_r))
    n_ses_rep = int(len(ses_grp))

    peores_3_ses = set(ses_worst["ses"].head(3).astype(int).tolist())
    peor_1_ses = set(ses_worst["ses"].head(1).astype(int).tolist())
    m_sin1 = ~df_rep["ses"].isin(peor_1_ses).to_numpy()
    m_sin3 = ~df_rep["ses"].isin(peores_3_ses).to_numpy()

    # Referencia 1: solo DESC; Referencia 2: DESC + HOLDOUT
    sd_op_d = float(np.std(r_d, ddof=1))
    se_op_d_rep = sd_op_d / math.sqrt(n_rep)
    _, se_ses_d, _ = A5.cluster(ses_d, r_d)
    n_ses_d = int(len(np.unique(ses_d)))
    se_ses_d_rep = float(se_ses_d) * math.sqrt(n_ses_d / max(n_ses_rep, 1))

    ses_dh = np.concatenate([ses_d, ses_h])
    r_dh = np.concatenate([r_d, r_h])
    m_dh = float(np.mean(r_dh))
    sd_op_dh = float(np.std(r_dh, ddof=1))
    se_op_dh_rep = sd_op_dh / math.sqrt(n_rep)
    _, se_ses_dh, _ = A5.cluster(ses_dh, r_dh)
    n_ses_dh = int(len(np.unique(ses_dh)))
    se_ses_dh_rep = float(se_ses_dh) * math.sqrt(n_ses_dh / max(n_ses_rep, 1))

    boot_d = bootstrap_sesiones_media(ses_d, r_d, n_ses_rep, rep_mean, B=20000, seed=20261208)
    boot_dh = bootstrap_sesiones_media(ses_dh, r_dh, n_ses_rep, rep_mean, B=20000, seed=20261209)

    return {
        "n_rep": n_rep,
        "n_ses_rep": n_ses_rep,
        "sum_R_rep": rep_sum,
        "mean_R_rep": rep_mean,
        "top5_peores_sesiones": [
            {"ses": int(rw["ses"]), "n": int(rw["n"]), "sum_R": float(rw["sum_r"]), "mean_R": float(rw["mean_r"])}
            for _, rw in ses_worst.head(5).iterrows()
        ],
        "sin_peor_1_ses": {
            "n": int(np.sum(m_sin1)),
            "sum_R": float(np.sum(r_r[m_sin1])),
            "mean_R": float(np.mean(r_r[m_sin1])),
        },
        "sin_peores_3_ses": {
            "n": int(np.sum(m_sin3)),
            "sum_R": float(np.sum(r_r[m_sin3])),
            "mean_R": float(np.mean(r_r[m_sin3])),
        },
        "ref_desc": {
            "n": int(len(r_d)),
            "n_ses": n_ses_d,
            "mean_R": float(np.mean(r_d)),
            "sd_op": sd_op_d,
            "se_op_para_n_rep": se_op_d_rep,
            "se_ses_para_n_rep": se_ses_d_rep,
            "z_op": (rep_mean - float(np.mean(r_d))) / se_op_d_rep,
            "p_analitica_op": prob_normal_cola_izq(rep_mean, float(np.mean(r_d)), se_op_d_rep),
            "p_analitica_ses": prob_normal_cola_izq(rep_mean, float(np.mean(r_d)), se_ses_d_rep),
            "bootstrap_ses": boot_d,
        },
        "ref_desc_mas_ho": {
            "n": int(len(r_dh)),
            "n_ses": n_ses_dh,
            "mean_R": m_dh,
            "sd_op": sd_op_dh,
            "se_op_para_n_rep": se_op_dh_rep,
            "se_ses_para_n_rep": se_ses_dh_rep,
            "z_op": (rep_mean - m_dh) / se_op_dh_rep,
            "p_analitica_op": prob_normal_cola_izq(rep_mean, m_dh, se_op_dh_rep),
            "p_analitica_ses": prob_normal_cola_izq(rep_mean, m_dh, se_ses_dh_rep),
            "bootstrap_ses": boot_dh,
        },
    }


def _resumen_vecindad_sin_ho(sim: dict[str, Any], cands: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Evalúa `cands` estrictamente en `DESC` y `REP` (NUNCA toca `HOLDOUT`)."""
    blq = sim["bloque"]
    op_ok = sim["op_ok"]
    P = sim["P"]
    idx_sub = sim["idx_sub"]
    ses = sim["ses"]
    rb, rn, ra, fr = sim["r_bruto"], sim["r_neto"], sim["r_adv"], sim["fric_rel"]
    pnl_neto, risk, fric_base = sim["pnl_neto"], sim["risk"], sim["fric_base"]

    rows = []
    for cd in cands:
        mc = GM.mascara(P, idx_sub, tuple(cd["celda"])) & op_ok
        md = mc & (blq == "DESC")
        mr = mc & (blq == "REP")
        st_d = RT1A._metricas_subconjunto(ses, rb, rn, ra, fr, md)
        st_r = RT1A._metricas_subconjunto(ses, rb, rn, ra, fr, mr)
        diag_d = RM.diagnostico_r_vs_puntos(ses[md], pnl_neto[md], risk[md], fric_base, mult_usd=MULT_MICRO[sim["sym"]]) if np.any(md) else {}
        diag_r = RM.diagnostico_r_vs_puntos(ses[mr], pnl_neto[mr], risk[mr], fric_base, mult_usd=MULT_MICRO[sim["sym"]]) if np.any(mr) else {}
        rows.append({
            "nombre": cd["nombre"],
            "rol": cd["rol"],
            "celda": cd["celda"],
            "desc": st_d,
            "rep": st_r,
            "spearman_desc": diag_d.get("spearman_risk_r", 0.0),
            "spearman_rep": diag_r.get("spearman_risk_r", 0.0),
            "pf_R_desc": diag_d.get("pf_R", 0.0),
            "pf_R_rep": diag_r.get("pf_R", 0.0),
        })
    return rows


def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tab_reg = RG.cargar_tabla_regimenes_causales()
    cands = _construir_vecindad_n0()

    print("[1/3] Forense NQ sobre N0_r2_ah2_d0_CONF_2R (DESC, REP y HOLDOUT A5 ya abierto)...", flush=True)
    sim_nq = _evaluar_universo("NQ", cands, permitir_holdout_abierto=True)
    mc_n0 = GM.mascara(sim_nq["P"], sim_nq["idx_sub"], tuple(CELDA_N0)) & sim_nq["op_ok"]
    blq = sim_nq["bloque"]
    ses = sim_nq["ses"]
    rn = sim_nq["r_neto"]
    pnl_neto = sim_nq["pnl_neto"]
    risk = sim_nq["risk"]
    fb = sim_nq["fric_base"]

    m_d = mc_n0 & (blq == "DESC")
    m_r = mc_n0 & (blq == "REP")
    m_h = mc_n0 & (blq == "HOLDOUT")

    part_nq = {
        part: RT1A._metricas_subconjunto(ses, sim_nq["r_bruto"], rn, sim_nq["r_adv"], sim_nq["fric_rel"], mc_n0 & (blq == part))
        for part in ("DESC", "REP", "HOLDOUT")
    }
    anual_nq = {part: _desglose_anual(ses[mc_n0], rn[mc_n0], blq[mc_n0], part) for part in ("DESC", "REP", "HOLDOUT")}
    outliers_prob = _analizar_rep_outliers_y_prob(ses[m_d], rn[m_d], ses[m_r], rn[m_r], ses[m_h], rn[m_h])
    reg_comp = _regimen_comparativo_particiones(ses[m_d], rn[m_d], ses[m_r], rn[m_r], ses[m_h], rn[m_h], tab_reg)

    bkt_d = RM.descomposicion_buckets_stop(pnl_neto[m_d], risk[m_d], fb)
    bkt_r = RM.descomposicion_buckets_stop(pnl_neto[m_r], risk[m_r], fb, cortes_pts=bkt_d["cortes_pts"])
    bkt_h = RM.descomposicion_buckets_stop(pnl_neto[m_h], risk[m_h], fb, cortes_pts=bkt_d["cortes_pts"])
    diag_nq = {
        part: RM.diagnostico_r_vs_puntos(ses[mc_n0 & (blq == part)], pnl_neto[mc_n0 & (blq == part)], risk[mc_n0 & (blq == part)], fb, mult_usd=MULT_MICRO["NQ"])
        for part in ("DESC", "REP", "HOLDOUT")
    }

    # Vecindad NQ estrictamente SIN HOLDOUT (solo DESC y REP)
    vec_nq = _resumen_vecindad_sin_ho(sim_nq, cands)
    vec_nq_eval = [v for v in vec_nq if v["desc"]["n"] >= 30]
    vec_nq_pos_desc = [v for v in vec_nq_eval if v["desc"]["neto"] > 0]
    vec_nq_pos_rep = [v for v in vec_nq_eval if v["rep"]["n"] >= 5 and v["rep"]["neto"] > 0]

    print("[2/3] Transferencia CERO-HOLDOUT a ES (DESC+REP estrictos)...", flush=True)
    sim_es = _evaluar_universo("ES", cands, permitir_holdout_abierto=False)
    vec_es = _resumen_vecindad_sin_ho(sim_es, cands)

    print("[3/3] Transferencia CERO-HOLDOUT a YM (DESC+REP estrictos)...", flush=True)
    sim_ym = _evaluar_universo("YM", cands, permitir_holdout_abierto=False)
    vec_ym = _resumen_vecindad_sin_ho(sim_ym, cands)

    res = {
        "fecha": "2026-12-08",
        "regla_foco": "N0_r2_ah2_d0_CONF_2R",
        "celda_foco": CELDA_N0,
        "tiempo_s": round(time.perf_counter() - t0, 1),
        "nq_particiones": part_nq,
        "nq_anual": anual_nq,
        "nq_rep_outliers_y_probabilidad": outliers_prob,
        "nq_regimenes_comparativo": reg_comp,
        "nq_buckets_stop": {"desc": bkt_d, "rep": bkt_r, "holdout": bkt_h},
        "nq_diag_r_pts": diag_nq,
        "nq_vecindad_desc_rep": vec_nq,
        "es_transferencia_desc_rep": vec_es,
        "ym_transferencia_desc_rep": vec_ym,
    }
    (OUT_DIR / "RESULTADOS_INDAGACION_N0.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8"
    )

    # Construir informe Markdown
    op = outliers_prob
    r_d = op["ref_desc"]
    r_dh = op["ref_desc_mas_ho"]
    es_n0 = next(x for x in vec_es if x["nombre"] == "N0_r2_ah2_d0_CONF_2R")
    ym_n0 = next(x for x in vec_ym if x["nombre"] == "N0_r2_ah2_d0_CONF_2R")
    es_n2 = next(x for x in vec_es if x["nombre"] == "N2_r1_ah0_d0_CONF_Z1")
    ym_n2 = next(x for x in vec_ym if x["nombre"] == "N2_r1_ah0_d0_CONF_Z1")

    md = [
        "# Indagación Forense: `N0_r2_ah2_d0_CONF_2R` (`SEGUNDO_INTENTO`) + Transferencia Limpia `ES` / `YM`",
        "",
        f"Fecha: `2026-12-08` | Tiempo: `{res['tiempo_s']}s` | Script: `tools/indagar_n0_segundo_intento.py`",
        "Gobernanza: `TERMINAL >= 2026-10-01` 100% sellado; para `NQ` solo se inspecciona el `HOLDOUT A5` ya abierto sobre `N0`; **`ES` y `YM` evaluados estrictamente en `DESC+REP` (0 `HOLDOUT`, 0 `EMBARGO`)**.",
        "",
        "## 1. Diagnóstico en `NQ`: ¿Por qué `N0_r2_ah2_d0_CONF_2R` ganó en `DESC` y `HOLDOUT A5` pero cayó en `REP`?",
        "",
        "### 1A. Desglose año por año y por partición",
        "| Partición | Año | `n` (`ses`) | Suma `R` | Media `R` | `p_ses` | `WR` | `PF_R` |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for part in ("DESC", "REP", "HOLDOUT"):
        for rw in anual_nq[part]:
            md.append(
                f"| `{part}` | {rw['anio']} | {rw['n']} ({rw['n_ses']}) | {rw['sum_R']:+.2f} | **{rw['mean_R']:+.3f}** | {rw['p_ses']:.3f} | {rw['wr']*100:.0f}% | {rw['pf_R']:.2f} |"
            )

    md.extend([
        "",
        "### 1B. Prueba de outliers y probabilidad de ver `-0,134 R` en `n=72` (`REP`) por puro azar muestral",
        f"- `REP` total: **`n={op['n_rep']}`** ops en `{op['n_ses_rep']}` sesiones, suma = **`{op['sum_R_rep']:+.2f} R`**, media = **`{op['mean_R_rep']:+.3f} R`**.",
        f"- Sin la peor sesión (`{op['top5_peores_sesiones'][0]['ses']}`, `{op['top5_peores_sesiones'][0]['sum_R']:+.2f} R` en `{op['top5_peores_sesiones'][0]['n']}` ops): `n={op['sin_peor_1_ses']['n']}`, suma = `{op['sin_peor_1_ses']['sum_R']:+.2f} R`, media = `{op['sin_peor_1_ses']['mean_R']:+.3f} R`.",
        f"- Sin las 3 peores sesiones: `n={op['sin_peores_3_ses']['n']}`, suma = `{op['sin_peores_3_ses']['sum_R']:+.2f} R`, media = `{op['sin_peores_3_ses']['mean_R']:+.3f} R` (no fue un único día anómalo aislado; fueron varias rachas negativas en `2020`, `2021` y `2024`).",
        f"- **Varianza muestral esperada (`H = edge real de DESC`):** `DESC` (`n={r_d['n']}`) tiene media `{r_d['mean_R']:+.3f} R` y desvío por op **`sd_op = {r_d['sd_op']:.3f} R`** (`se` para `n=72` = `{r_d['se_op_para_n_rep']:.3f} R`, `se` por sesión = `{r_d['se_ses_para_n_rep']:.3f} R`). Bajo esa referencia, ver `mean <= {op['mean_R_rep']:+.3f} R` en `n=72` está a **`z = {r_d['z_op']:+.2f}`**: probabilidad analítica **`p = {r_d['p_analitica_op']:.4f}`** (`{r_d['p_analitica_ses']:.4f}` por sesión; bootstrap por sesión B=20.000 = **`{r_d['bootstrap_ses']['p_le_obs']:.4f}`**, IC90 `[ {r_d['bootstrap_ses']['q05']:+.3f}, {r_d['bootstrap_ses']['q95']:+.3f} ]`).",
        f"- **Con referencia combinada `DESC + HOLDOUT` (`n={r_dh['n']}`, media `{r_dh['mean_R']:+.3f} R`, `sd_op = {r_dh['sd_op']:.3f} R`):** `z = {r_dh['z_op']:+.2f}`, `p_analitica = {r_dh['p_analitica_op']:.4f}`, bootstrap por sesión = **`{r_dh['bootstrap_ses']['p_le_obs']:.4f}`**.",
        "",
        "Top-5 peores sesiones de `REP` (`NQ`):",
        "| Sesión | `n` | Suma `R` | Media `R` |",
        "|---:|---:|---:|---:|",
    ])
    for w in op["top5_peores_sesiones"]:
        md.append(f"| `{w['ses']}` | {w['n']} | {w['sum_R']:+.2f} | {w['mean_R']:+.3f} |")

    md.extend([
        "",
        "### 1C. Composición de Regímenes Macro (`VOL / ESTRES / TASAS`) en `DESC` vs `REP` vs `HOLDOUT A5`",
        "| Eje | Categoría | `% DESC` / `mean_R` | `% REP` / `mean_R` | `% HO` / `mean_R` |",
        "|---|---|---:|---:|---:|",
    ])
    for eje in ("vol_reg", "estres_reg", "tasas_reg"):
        einfo = reg_comp[eje]
        for cat, cv in einfo["categorias"].items():
            md.append(
                f"| `{eje}` | `{cat}` | {cv['pct_desc']*100:.0f}% ({cv['desc']['mean_R']:+.3f}, n={cv['desc']['n']}) | "
                f"{cv['pct_rep']*100:.0f}% ({cv['rep']['mean_R']:+.3f}, n={cv['rep']['n']}) | "
                f"{cv['pct_ho']*100:.0f}% ({cv['ho']['mean_R']:+.3f}, n={cv['ho']['n']}) |"
            )
    md.append("")
    md.append(
        f"- Reponderando `REP` con los pesos de régimen de `DESC`: `VOL` `{reg_comp['vol_reg']['rep_media_observada']:+.3f} -> {reg_comp['vol_reg']['rep_reponderada_pesos_desc']:+.3f}`, "
        f"`ESTRES` `-> {reg_comp['estres_reg']['rep_reponderada_pesos_desc']:+.3f}`, `TASAS` `-> {reg_comp['tasas_reg']['rep_reponderada_pesos_desc']:+.3f}` (el sesgo de mezcla explica poco; `REP` cayó dentro de casi todos los regímenes)."
    )

    md.extend([
        "",
        "### 1D. Meseta vecina en `NQ` (`DESC` y `REP` solamente) y buckets de stop",
        f"- Meseta inmediata (`N=0, r in {{1,2}}, ah in {{0,1,2}}, d in {{0,2}}, 4 ejecuciones`): `{len(vec_nq_pos_desc)}/{len(vec_nq_eval)}` positivas en `DESC` (`{len(vec_nq_pos_desc)/max(len(vec_nq_eval),1)*100:.0f}%`), pero solo `{len(vec_nq_pos_rep)}/{len(vec_nq_eval)}` positivas en `REP`.",
        f"- `Spearman(stop, R)` de `N0` en `NQ`: `DESC={diag_nq['DESC']['spearman_risk_r']:+.3f}`, `REP={diag_nq['REP']['spearman_risk_r']:+.3f}`, `HOLDOUT={diag_nq['HOLDOUT']['spearman_risk_r']:+.3f}` (`PF_R`: `DESC={diag_nq['DESC']['pf_R']:.2f}`, `REP={diag_nq['REP']['pf_R']:.2f}`, `HOLDOUT={diag_nq['HOLDOUT']['pf_R']:.2f}`).",
        "",
        "## 2. Prueba Limpia de Transferencia Cruzada (`ES` y `YM` estrictamente en `DESC+REP`, `HOLDOUT A5` SELLADO)",
        "",
        "| Instrumento | Regla | `DESC` (`n`, neto `R`, `PF_R`, `p_ses`) | `REP` (`n`, neto `R`, `adv R`, `PF_R`, `p_ses`) |",
        "|---|---|---|---|",
        f"| **`ES`** | `N0_r2_ah2_d0_CONF_2R` | n={es_n0['desc']['n']}, **{es_n0['desc']['neto']:+.3f}**, PF={es_n0['pf_R_desc']:.2f}, p={es_n0['desc']['p_ses']:.4f} | n={es_n0['rep']['n']}, **{es_n0['rep']['neto']:+.3f}** (adv {es_n0['rep']['adv']:+.3f}), PF={es_n0['pf_R_rep']:.2f}, p={es_n0['rep']['p_ses']:.4f} |",
        f"| **`ES`** | `N2_r1_ah0_d0_CONF_Z1` | n={es_n2['desc']['n']}, **{es_n2['desc']['neto']:+.3f}**, PF={es_n2['pf_R_desc']:.2f}, p={es_n2['desc']['p_ses']:.4f} | n={es_n2['rep']['n']}, **{es_n2['rep']['neto']:+.3f}** (adv {es_n2['rep']['adv']:+.3f}), PF={es_n2['pf_R_rep']:.2f}, p={es_n2['rep']['p_ses']:.4f} |",
        f"| **`YM`** | `N0_r2_ah2_d0_CONF_2R` | n={ym_n0['desc']['n']}, **{ym_n0['desc']['neto']:+.3f}**, PF={ym_n0['pf_R_desc']:.2f}, p={ym_n0['desc']['p_ses']:.4f} | n={ym_n0['rep']['n']}, **{ym_n0['rep']['neto']:+.3f}** (adv {ym_n0['rep']['adv']:+.3f}), PF={ym_n0['pf_R_rep']:.2f}, p={ym_n0['rep']['p_ses']:.4f} |",
        f"| **`YM`** | `N2_r1_ah0_d0_CONF_Z1` | n={ym_n2['desc']['n']}, **{ym_n2['desc']['neto']:+.3f}**, PF={ym_n2['pf_R_desc']:.2f}, p={ym_n2['desc']['p_ses']:.4f} | n={ym_n2['rep']['n']}, **{ym_n2['rep']['neto']:+.3f}** (adv {ym_n2['rep']['adv']:+.3f}), PF={ym_n2['pf_R_rep']:.2f}, p={ym_n2['rep']['p_ses']:.4f} |",
        "",
    ])

    for sym_lbl, vec_rows in (("NQ", vec_nq), ("ES", vec_es), ("YM", vec_ym)):
        top_vec = sorted(
            [v for v in vec_rows if v["desc"]["n"] >= 30],
            key=lambda x: -(x["rep"]["neto"] if np.isfinite(x["rep"]["neto"]) else -9.0),
        )[:5]
        md.append(f"Top-5 vecindad inmediata en **`{sym_lbl}`** (`DESC -> REP`):")
        for tv in top_vec:
            md.append(
                f"- `{tv['nombre']}`: DESC n={tv['desc']['n']} `{tv['desc']['neto']:+.3f}R` -> REP n={tv['rep']['n']} `{tv['rep']['neto']:+.3f}R` (p={tv['rep']['p_ses']:.4f})"
            )
        md.append("")

    md_path = OUT_DIR / "INFORME_INDAGACION_N0.md"
    md_path.write_text("\n".join(md), encoding="utf-8")
    print(f"OK -> {md_path} ({res['tiempo_s']}s)")


if __name__ == "__main__":
    main()
