#!/usr/bin/env python3
"""Rescate sistemático del Tier 1B bajo partición HOLDOUT-A5 distribuida (2018-01 .. 2026-09).

Evalúa en orden estricto del TIER las familias compatibles con M1 NT8 (sin proxies falsos de footprint/10T):
  1. 1B_1_CVGAP2_YM_PROPIO         (`cvgap2` YM -> YM, equivalente futuro de USA30)
  2. 1B_2A_CONF_CVR_NQ_PROPIO      (`confluencia_cvgap_racimos` NQ -> NQ)
  3. 1B_2B_CONF_CVR_ES_PROPIO      (`confluencia_cvgap_racimos` ES -> ES)
  4. 1B_3A_IFH_LUX_NQ_PROPIO       (`intento_fallido_hacia_lux` NQ -> NQ)
  5. 1B_3B_IFH_LUX_ES_A_NQ_CRUZADO (`intento_fallido_hacia_lux` ES -> NQ)
  6. 1B_4A_U1_CFD_6B_PROPIO        (`u1_cfd` 6B -> 6B, escala mensual adaptativa)
  7. 1B_4B_U1_CFD_NQ_ESCALADO      (`u1_cfd` NQ -> NQ, escala mensual adaptativa)

Integra obligatoriamente en todas las corridas:
  - Partición HOLDOUT-A5 (`7 DESC / 2 REP / 3 HOLDOUT` por año, cero HOLDOUT/EMBARGO/TERMINAL).
  - Estándar `R` vs Puntos + buckets de stop congelados en `DESC` (`riesgo_metricas`).
  - Mapa causal de regímenes (`VOL/ESTRES/TASAS/EVENTO`) y gestor dinámico E-process (`regimen_meseta`).
  - Búsqueda de pares de meseta amplia decorrelacionados intra-familia (`corr_DESC <= 0,45`) validados en `REP`.

Salidas:
  - docs/research/rescate_tier1b_a5_20261208/INFORME_TIER1B_A5.md
  - docs/research/rescate_tier1b_a5_20261208/RESULTADOS_TIER1B_A5.json
  - docs/research/rescate_tier1b_a5_20261208/OPS_FINALISTAS_TIER1B_A5.csv.gz
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab import costos  # noqa: E402
from edgelab.research import (  # noqa: E402
    confluencia_cvgap_racimos,
    cvgap2,
    grilla_generica as GG,
    grilla_masiva as GM,
    intento_fallido_hacia_lux,
    regimen_meseta as RG,
    riesgo_metricas as RM,
    u1_cfd,
)
from tools import rescate_tier1a_a5 as RT1A  # noqa: E402

OUT_DIR = ROOT / "docs" / "research" / "rescate_tier1b_a5_20261208"
DESDE_A5 = 20180102
HASTA_A5 = 20260930
FRIC_MAX_R = 0.08
MULT_MICRO = {"ES": 5.0, "NQ": 2.0, "GC": 10.0, "YM": 0.5, "6B": 6250.0}

NO_M1_TIER1B = [
    ("U1-ZONAS-ES-R", "u1_zonas", "REQUIERE_ALMACEN_FOOTPRINT (`ZONAS_AVZP2_ES.parquet` generado en ticks 25T; no usar proxy LUX-IMB)"),
    ("IF-AVCL-NQ-R", "intento_fallido_avcl", "REQUIERE_ALMACEN_FOOTPRINT (`ZONAS_AVCL_NQ.parquet` generado en ticks 50T)"),
    ("ESPEJO10TT-GC", "espejo_macro_tiempo", "REQUIERE_TICKS_NATIVOS_10T (barras 10 ticks)"),
    ("HFT-GC-P10-VETO-R", "hft_gc_p10_veto", "REQUIERE_TICKS_NATIVOS_HFTGCP10 (almacén HFT GC)"),
    ("HFT-GC-P10-CAPTP-R", "hft_gc_p10_captp", "REQUIERE_TICKS_NATIVOS_HFTGCP10 (almacén HFT GC)"),
    ("CVGAP-CFD-NQ-R", "corredor_vol_gaps", "BLOQUEADA_HIST (familia `CORREDOR_VOL_GAPS_CFD_NQ` ya consumió su única apertura A4)"),
]


def _construir_celdas_conf_cvr(exp, cortes: dict) -> list[dict[str, Any]]:
    """Vecindad estructurada alrededor de CONF-CVR-NQ (históricas + sector/gatillo/racimo/NY)."""
    P = GG.perillas(exp, cortes)
    any_lv = [RT1A._any_lv(p) for p in P[:-1]]
    ej_map = {ej: i for i, ej in enumerate(exp.EJECUCIONES)}
    cands: list[dict[str, Any]] = []
    seen = set()

    def add(nom: str, cel: list[int], es_hist: bool = False):
        tc = tuple(cel)
        if tc in seen:
            return
        seen.add(tc)
        cands.append({"nombre": nom, "celda": list(cel), "es_hist": es_hist})

    add("HIST_CONF_TOP1", [0, 0, 0, 0, any_lv[4], any_lv[5], 1, 0, any_lv[8], 1], True)
    add("HIST_CONF_TOP2", [1, 2, 0, 0, 0, 0, 0, any_lv[7], any_lv[8], 5], True)

    ejs_clave = [
        ("REVERSION_ORIGEN", "SIG", "ORIG_100", "S_CAJA_AMARILLA"),
        ("REVERSION_ORIGEN", "SIG", "MID_50", "S_CAJA_AMARILLA"),
        ("REVERSION_ORIGEN", "CIERRE", "MID_50", "S_CAJA_AMARILLA"),
        ("REVERSION_ORIGEN", "SIG", "ORIG_100", "S_EXT_RACIMO"),
        ("REVERSION_ORIGEN", "SIG", "MID_50", "S_EXT_RACIMO"),
        ("CONTINUACION_IMPULSO", "SIG", "MID_50", "S_CAJA_AMARILLA"),
    ]
    for ws in (0, 1):
        for gat in (0, 1, 2):
            for rac in (0, 1):
                for ny in (1, any_lv[6]):
                    for ej_t in ejs_clave:
                        add(
                            f"w{ws}_g{gat}_r{rac}_ny{ny}_{ej_t[0][:3]}_{ej_t[1][:3]}_{ej_t[2]}_{ej_t[3][2:5]}",
                            [ws, gat, 0, rac, any_lv[4], any_lv[5], ny, any_lv[7], any_lv[8], ej_map[ej_t]],
                        )
    return cands


def _construir_celdas_ifh_lux(exp, cortes: dict) -> list[dict[str, Any]]:
    """Vecindad estructurada para `intento_fallido_hacia_lux` (r x A/H x vol_zona x ejecuciones clave)."""
    P = GG.perillas(exp, cortes)
    any_lv = [RT1A._any_lv(p) for p in P[:-1]]
    ej_map = {ej: i for i, ej in enumerate(exp.EJECUCIONES)}
    cands: list[dict[str, Any]] = []
    seen = set()

    def add(nom: str, cel: list[int], es_hist: bool = False):
        tc = tuple(cel)
        if tc in seen:
            return
        seen.add(tc)
        cands.append({"nombre": nom, "celda": list(cel), "es_hist": es_hist})

    ejs_clave = [
        ("MERC", "Z1"), ("MERC", "Z2"), ("MERC", "2R"),
        ("CONF", "Z1"), ("CONF", "Z2"), ("CONF", "2R"),
        ("LIM", "Z1"), ("LIM", "Z2"), ("LIM", "2R"),
    ]
    for r_i in (0, 1, 2):
        for ah in (0, any_lv[1]):
            for vz in (0, any_lv[2]):
                for ej_t in ejs_clave:
                    add(
                        f"r{r_i}_ah{ah}_vz{vz}_{ej_t[0]}_{ej_t[1]}",
                        [r_i, ah, vz, any_lv[3], any_lv[4], any_lv[5], any_lv[6], any_lv[7], any_lv[8], ej_map[ej_t]],
                    )
    return cands


def _construir_celdas_u1_cfd(exp, cortes: dict) -> list[dict[str, Any]]:
    """Vecindad estructurada para `u1_cfd` (escala mensual 0,5/1/2 x N x x x A/H x ejecuciones U1)."""
    P = GG.perillas(exp, cortes)
    any_lv = [RT1A._any_lv(p) for p in P[:-1]]
    ej_map = {ej: i for i, ej in enumerate(exp.EJECUCIONES)}
    cands: list[dict[str, Any]] = []
    seen = set()

    def add(nom: str, cel: list[int], es_hist: bool = False):
        tc = tuple(cel)
        if tc in seen:
            return
        seen.add(tc)
        cands.append({"nombre": nom, "celda": list(cel), "es_hist": es_hist})

    add("BASE_U1_ESCALA1", [0, 1, 1, any_lv[3], any_lv[4], any_lv[5], any_lv[6], any_lv[7], any_lv[8], 1, ej_map[("E1A", "T1", "S3", 0)]], True)

    ejs_clave = [
        ("E1A", "T1", "S3", 0),
        ("E1A", "T2", "S3", 0),
        ("E1A", "T3", "S3", 0),
        ("RET05", "T1", "S3", 0),
        ("RET10", "T1", "S3", 0),
        ("VOL_VUELTA", "T1", "S3", 0),
    ]
    for esc in (0, 1, 2):
        for n_i in (0, 1):
            for x_i in (0, 1, 2):
                for ah_i in (0, 1):
                    for ej_t in ejs_clave:
                        add(
                            f"esc{esc}_N{n_i}_x{x_i}_AH{ah_i}_{ej_t[0]}_{ej_t[1]}",
                            [n_i, x_i, ah_i, any_lv[3], any_lv[4], any_lv[5], any_lv[6], any_lv[7], any_lv[8], esc, ej_map[ej_t]],
                        )
    return cands


def _serie_diaria_r(ses: np.ndarray, r_vals: np.ndarray, fechas_all: np.ndarray) -> np.ndarray:
    """Agrega retornos `R` por sesión y alinea sobre `fechas_all`."""
    if len(ses) == 0:
        return np.zeros(len(fechas_all), dtype=float)
    s_grp = pd.Series(r_vals).groupby(ses, sort=True).sum()
    return np.array([float(s_grp.get(int(f), 0.0)) for f in fechas_all], dtype=float)


def evaluar_familia_1b_a5(
    nombre: str,
    exp,
    ctx_sen: dict[str, Any],
    sym_ej: str,
    constructor_celdas,
    tab_reg: pd.DataFrame,
    cx_ej: dict[str, Any] | None = None,
    k_top: int = 6,
) -> dict[str, Any]:
    """Corre DESC -> Integridad -> REP + R vs pts + Regímenes + E-process + Meseta Decorrelacionada."""
    t0 = time.perf_counter()
    print(f"\n>>> Evaluando {nombre} (ej={sym_ej}, cruzado={cx_ej is not None})...", flush=True)
    D_raw = exp.disparos(ctx_sen)
    D = RT1A.filtrar_disparos_a5(D_raw, ctx_sen, f"RESCATE_1B_{nombre}")
    print(f"    disparos totales={len(D_raw)} -> visibles A5 (DESC+REP)={len(D)} ({time.perf_counter()-t0:.1f}s)", flush=True)

    D_desc = D[D["bloque"] == "DESC"].reset_index(drop=True)
    cortes = GG.cortes_e0(D_desc, exp.VARIABLES)
    P = GG.perillas(exp, cortes)
    b_all = GG.discretizar(D, exp.VARIABLES, cortes)
    cands = constructor_celdas(exp, cortes)

    mask_union = np.zeros(len(D), dtype=bool)
    for cd in cands:
        mask_union |= GM.mascara(P[:-1], b_all, tuple(cd["celda"][:-1]))

    D_sub = D[mask_union].reset_index(drop=True)
    b_sub = [arr[mask_union] for arr in b_all]
    used_ej = sorted({int(cd["celda"][-1]) for cd in cands})
    proxy_exp = RT1A._ExpEjecSubset(exp, used_ej)
    used_ej_arr = np.asarray(used_ej, dtype=np.int64)

    sim_ctx = cx_ej if cx_ej is not None else ctx_sen
    fric_base = float(costos.friccion_rt_puntos(sym_ej, "base"))
    fric_adv = float(costos.friccion_rt_puntos(sym_ej, "adverso"))
    mult_usd = float(MULT_MICRO.get(sym_ej, 1.0))

    di, ei_sub, pnl, _, _, O, fb, _ = GG.simular_ops(
        proxy_exp, D_sub, ctx_sen, cx_ej=cx_ej, retraso=0, devolver_O=True, devolver_barras=True
    )
    ei = used_ej_arr[ei_sub] if len(ei_sub) else ei_sub
    risk = GG.riesgo_ops(O, fb, sim_ctx) if len(O) else np.array([], dtype=float)
    geo_ok = RT1A._geo_valida(O, fb, sim_ctx)
    ok_base = np.isfinite(pnl) & np.isfinite(risk) & (risk > 0.0)
    n_inv_geo = int((ok_base & ~geo_ok).sum())
    ok_sim = ok_base & geo_ok

    pnl_neto_pts = np.where(ok_sim, pnl - fric_base, np.nan)
    r_bruto = np.where(ok_sim, pnl / risk, np.nan)
    r_neto = np.where(ok_sim, (pnl - fric_base) / risk, np.nan)
    r_adv = np.where(ok_sim, (pnl - fric_adv) / risk, np.nan)
    fric_rel = np.where(ok_sim, fric_base / risk, np.inf)

    idx_sub = [arr[di] for arr in b_sub] + [ei]
    ses_ops = D_sub["ses"].to_numpy(dtype=np.int64)[di]
    blq_ops = D_sub["bloque"].to_numpy()[di]
    is_desc = (blq_ops == "DESC") & ok_sim
    is_rep = (blq_ops == "REP") & ok_sim
    op_ok = fric_rel <= FRIC_MAX_R

    evaluadas = []
    for cd in cands:
        cel = tuple(cd["celda"])
        m_c = GM.mascara(P, idx_sub, cel) if len(di) else np.zeros(0, dtype=bool)
        m_desc_all = m_c & is_desc
        m_desc_ok = m_desc_all & op_ok
        st_all = RT1A._metricas_subconjunto(ses_ops, r_bruto, r_neto, r_adv, fric_rel, m_desc_all)
        st_ok = RT1A._metricas_subconjunto(ses_ops, r_bruto, r_neto, r_adv, fric_rel, m_desc_ok)
        m_desc_22 = m_desc_ok & ((ses_ops // 10000) >= 2022)
        st_22 = RT1A._metricas_subconjunto(ses_ops, r_bruto, r_neto, r_adv, fric_rel, m_desc_22)
        evaluadas.append({
            "nombre": cd["nombre"],
            "celda": list(cel),
            "es_hist": cd["es_hist"],
            "ej_spec": list(exp.EJECUCIONES[cel[-1]]),
            "desc_all": st_all,
            "desc_ok": st_ok,
            "desc_ok_22_26": st_22,
            "_mask_cel": m_c,
        })

    eleg_desc = [
        ev for ev in evaluadas
        if ev["desc_ok"]["n"] >= 30 and ev["desc_ok"]["neto"] > 0 and ev["desc_ok"]["bruto"] > 0
        and np.isfinite(ev["desc_ok"]["ic90_low"]) and ev["desc_ok"]["ic90_low"] > 0
    ]
    eleg_desc.sort(key=lambda x: (-x["desc_ok"]["neto"] / max(x["desc_ok"]["se"], 1e-6)))

    eleg_22 = [
        ev for ev in evaluadas
        if ev["desc_ok_22_26"]["n"] >= 20 and ev["desc_ok_22_26"]["neto"] > 0 and ev["desc_ok_22_26"]["bruto"] > 0
        and np.isfinite(ev["desc_ok_22_26"]["ic90_low"]) and ev["desc_ok_22_26"]["ic90_low"] > 0
    ]
    eleg_22.sort(key=lambda x: (-x["desc_ok_22_26"]["neto"] / max(x["desc_ok_22_26"]["se"], 1e-6)))

    top_finalistas: list[dict[str, Any]] = []
    seen_nom = set()
    for pool, tag in ((eleg_desc, "DESC_18_26"), (eleg_22, "DESC_22_26")):
        for ev in pool:
            if len([x for x in top_finalistas if not x["es_hist"]]) >= k_top:
                break
            if ev["nombre"] not in seen_nom:
                seen_nom.add(ev["nombre"])
                top_finalistas.append(dict(ev, origen_sel=tag))
    for ev in evaluadas:
        if ev["es_hist"] and ev["nombre"] not in seen_nom:
            seen_nom.add(ev["nombre"])
            top_finalistas.append(dict(ev, origen_sel="HIST_REF"))

    # Latencia +1 y +2 velas M1 en DESC
    if top_finalistas and len(D_sub):
        used_fin = sorted({int(x["celda"][-1]) for x in top_finalistas})
        proxy_fin = RT1A._ExpEjecSubset(exp, used_fin)
        uf_arr = np.asarray(used_fin, dtype=np.int64)

        di1, ei1_s, pnl1, _, _, O1, fb1, _ = GG.simular_ops(
            proxy_fin, D_sub, ctx_sen, cx_ej=cx_ej, retraso=1, devolver_O=True, devolver_barras=True
        )
        ei1 = uf_arr[ei1_s] if len(ei1_s) else ei1_s
        rk1 = GG.riesgo_ops(O1, fb1, sim_ctx) if len(O1) else np.array([], dtype=float)
        ok1 = np.isfinite(pnl1) & np.isfinite(rk1) & (rk1 > 0.0) & RT1A._geo_valida(O1, fb1, sim_ctx)
        rn1 = np.where(ok1, (pnl1 - fric_base) / rk1, np.nan)
        fr1 = np.where(ok1, fric_base / rk1, np.inf)
        idx1 = [arr[di1] for arr in b_sub] + [ei1]
        is_d1 = (D_sub["bloque"].to_numpy()[di1] == "DESC") & ok1 & (fr1 <= FRIC_MAX_R)

        di2, ei2_s, pnl2, _, _, O2, fb2, _ = GG.simular_ops(
            proxy_fin, D_sub, ctx_sen, cx_ej=cx_ej, retraso=2, devolver_O=True, devolver_barras=True
        )
        ei2 = uf_arr[ei2_s] if len(ei2_s) else ei2_s
        rk2 = GG.riesgo_ops(O2, fb2, sim_ctx) if len(O2) else np.array([], dtype=float)
        ok2 = np.isfinite(pnl2) & np.isfinite(rk2) & (rk2 > 0.0) & RT1A._geo_valida(O2, fb2, sim_ctx)
        rn2 = np.where(ok2, (pnl2 - fric_base) / rk2, np.nan)
        fr2 = np.where(ok2, fric_base / rk2, np.inf)
        idx2 = [arr[di2] for arr in b_sub] + [ei2]
        is_d2 = (D_sub["bloque"].to_numpy()[di2] == "DESC") & ok2 & (fr2 <= FRIC_MAX_R)
    else:
        idx1 = idx2 = None

    resultados_fin: list[dict[str, Any]] = []
    ops_rows: list[pd.DataFrame] = []
    for x in top_finalistas:
        mc = x["_mask_cel"]
        m_rep_all = mc & is_rep
        m_rep_ok = m_rep_all & op_ok
        m_rep_22 = m_rep_ok & ((ses_ops // 10000) >= 2022)
        st_rep_all = RT1A._metricas_subconjunto(ses_ops, r_bruto, r_neto, r_adv, fric_rel, m_rep_all)
        st_rep_ok = RT1A._metricas_subconjunto(ses_ops, r_bruto, r_neto, r_adv, fric_rel, m_rep_ok)
        st_rep_22 = RT1A._metricas_subconjunto(ses_ops, r_bruto, r_neto, r_adv, fric_rel, m_rep_22)

        ret1_m = ret2_m = np.nan
        if idx1 is not None and len(di1):
            m1_d = GM.mascara(P, idx1, tuple(x["celda"])) & is_d1
            if m1_d.sum() >= 5:
                ret1_m = float(np.mean(rn1[m1_d]))
            m2_d = GM.mascara(P, idx2, tuple(x["celda"])) & is_d2
            if m2_d.sum() >= 5:
                ret2_m = float(np.mean(rn2[m2_d]))

        p_null_rep = RT1A._sign_flip_rep(ses_ops[m_rep_ok], r_neto[m_rep_ok], B=200) if st_rep_ok["n"] >= 5 else 1.0

        m_desc_sel = (mc & is_desc & op_ok & ((ses_ops // 10000) >= 2022)) if x["origen_sel"] == "DESC_22_26" else (mc & is_desc & op_ok)
        m_rep_sel = m_rep_22 if x["origen_sel"] == "DESC_22_26" else m_rep_ok
        diag_desc = RM.diagnostico_r_vs_puntos(ses_ops[m_desc_sel], pnl_neto_pts[m_desc_sel], risk[m_desc_sel], fric_base, mult_usd=mult_usd)
        diag_rep = RM.diagnostico_r_vs_puntos(ses_ops[m_rep_sel], pnl_neto_pts[m_rep_sel], risk[m_rep_sel], fric_base, mult_usd=mult_usd)
        bkt_desc = RM.descomposicion_buckets_stop(pnl_neto_pts[m_desc_sel], risk[m_desc_sel], fric_base)
        bkt_rep = RM.descomposicion_buckets_stop(
            pnl_neto_pts[m_rep_sel], risk[m_rep_sel], fric_base, cortes_pts=bkt_desc["cortes_pts"]
        )

        # Regímenes causales + E-process
        reg_info = None
        ep_info = None
        if diag_desc["n"] >= 15:
            reg_info = RG.analizar_regimenes_estrategia(
                ses_ops[m_desc_sel], r_neto[m_desc_sel],
                ses_ops[m_rep_sel], r_neto[m_rep_sel],
                sym_ej, tab_reg, min_n_bucket=15,
            )
            m_vis_ok = m_desc_sel | m_rep_sel
            ep_info = RG.gestor_eprocess_regimen(ses_ops[m_vis_ok], r_neto[m_vis_ok])

        m_vis_fin = mc & ok_sim & np.isin(blq_ops, ["DESC", "REP"])
        if np.any(m_vis_fin):
            ops_rows.append(pd.DataFrame({
                "familia": nombre,
                "regla": x["nombre"],
                "origen_sel": x["origen_sel"],
                "sym": sym_ej,
                "mult_usd": mult_usd,
                "fric_base_pts": fric_base,
                "ses": ses_ops[m_vis_fin],
                "bloque": blq_ops[m_vis_fin],
                "pnl_neto_pts": pnl_neto_pts[m_vis_fin],
                "risk_pts": risk[m_vis_fin],
                "fric_rel": fric_rel[m_vis_fin],
            }))

        resultados_fin.append({
            "nombre": x["nombre"],
            "celda": x["celda"],
            "ej_spec": x["ej_spec"],
            "es_hist": x["es_hist"],
            "origen_sel": x["origen_sel"],
            "desc_all": x["desc_all"],
            "desc_ok": x["desc_ok"],
            "desc_ok_22_26": x["desc_ok_22_26"],
            "latencia_desc_ok_1m": ret1_m,
            "latencia_desc_ok_2m": ret2_m,
            "rep_all": st_rep_all,
            "rep_ok": st_rep_ok,
            "rep_ok_22_26": st_rep_22,
            "p_null_rep_ok": p_null_rep,
            "diag_r_pts_desc": diag_desc,
            "diag_r_pts_rep": diag_rep,
            "buckets_stop_desc": bkt_desc,
            "buckets_stop_rep": bkt_rep,
            "regimenes": reg_info,
            "eprocess": ep_info,
        })

    ps_lote = [
        (r["rep_ok_22_26"]["p_ses"] if r["origen_sel"] == "DESC_22_26" else r["rep_ok"]["p_ses"])
        for r in resultados_fin if r["origen_sel"] != "HIST_REF"
    ]
    q_vals, p_simes_lote = RT1A._bh(ps_lote)
    qi = 0
    for r in resultados_fin:
        if r["origen_sel"] != "HIST_REF":
            r["q_bh_lote"] = float(q_vals[qi])
            qi += 1
        else:
            r["q_bh_lote"] = np.nan

    # Búsqueda de pares de meseta amplia decorrelacionados intra-familia en DESC (validados en REP)
    top_pos_vec = [
        ev for ev in evaluadas
        if ev["desc_ok"]["n"] >= 20 and ev["desc_ok"]["neto"] > 0 and np.isfinite(ev["desc_ok"]["se"])
    ]
    top_pos_vec.sort(key=lambda x: (-x["desc_ok"]["neto"] / max(x["desc_ok"]["se"], 1e-6)))
    top_pos_vec = top_pos_vec[:25]
    pares_decorr: list[dict[str, Any]] = []
    if len(top_pos_vec) >= 2 and len(di):
        ses_desc_u = np.unique(ses_ops[is_desc])
        ses_rep_u = np.unique(ses_ops[is_rep])
        if len(ses_desc_u) >= 20 and len(ses_rep_u) >= 10:
            cols_d, cols_r, meta_p = {}, {}, {}
            for ev in top_pos_vec:
                mc = ev["_mask_cel"]
                md = mc & is_desc & op_ok
                mr = mc & is_rep & op_ok
                cols_d[ev["nombre"]] = _serie_diaria_r(ses_ops[md], r_neto[md], ses_desc_u)
                cols_r[ev["nombre"]] = _serie_diaria_r(ses_ops[mr], r_neto[mr], ses_rep_u)
                meta_p[ev["nombre"]] = {"familia": nombre, "instrumento": sym_ej}
            pares_decorr = RG.buscar_pares_meseta_decorrelacionados(
                pd.DataFrame(cols_d), pd.DataFrame(cols_r), meta_p,
                corr_max=0.45, overlap_max=0.75, min_dias_desc=15, min_t_desc=1.0,
            )

    n_pos_desc_ok = sum(1 for ev in evaluadas if ev["desc_ok"]["n"] >= 20 and ev["desc_ok"]["neto"] > 0)
    n_eval_desc_ok = sum(1 for ev in evaluadas if ev["desc_ok"]["n"] >= 20)
    dt_s = time.perf_counter() - t0
    print(f"    listo en {dt_s:.1f}s | inv_geo={n_inv_geo} | vecindad={n_pos_desc_ok}/{n_eval_desc_ok} pos | eleg={len(eleg_desc)}/{len(eleg_22)} | p_Simes={p_simes_lote:.4f} | pares_decorr={len(pares_decorr)}", flush=True)

    return {
        "nombre": nombre,
        "sym_ejecucion": sym_ej,
        "es_cruzado": cx_ej is not None,
        "fric_base_pts": fric_base,
        "fric_adv_pts": fric_adv,
        "disparos_a5": int(len(D)),
        "disparos_vecindad": int(len(D_sub)),
        "n_inv_geo": n_inv_geo,
        "vecindad_total": len(evaluadas),
        "vecindad_desc_ok_eval": n_eval_desc_ok,
        "vecindad_desc_ok_pos": n_pos_desc_ok,
        "elegibles_desc_18_26": len(eleg_desc),
        "elegibles_desc_22_26": len(eleg_22),
        "p_simes_lote": float(p_simes_lote),
        "finalistas": resultados_fin,
        "pares_decorrelacionados": pares_decorr,
        "tiempo_s": round(dt_s, 1),
        "_ops_df": pd.concat(ops_rows, ignore_index=True) if ops_rows else pd.DataFrame(),
    }


def main() -> None:
    t_ini = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    parcial_path = OUT_DIR / "PARCIAL_TIER1B_A5.json"
    tab_reg = RG.cargar_tabla_regimenes_causales()
    res: dict[str, Any] = {
        "fecha": "2026-12-08",
        "particion": "HOLDOUT-A5 (DESC+REP)",
        "familias": [],
        "no_m1_tier1b": [{"cid": c, "modulo": m, "motivo": r} for c, m, r in NO_M1_TIER1B],
    }
    ops_frames: list[pd.DataFrame] = []

    def _ckpt(item: dict[str, Any]) -> None:
        ops_df = item.pop("_ops_df", None)
        if ops_df is not None and len(ops_df):
            ops_frames.append(ops_df)
        res["familias"].append(item)
        parcial_path.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8")

    # 1. CVGAP2-YM
    print("[1/3] Cargando YM 2018-01 .. 2026-09...", flush=True)
    ctx_ym = RT1A.cargar_ctx_m1("YM", 1.0, DESDE_A5, HASTA_A5)
    _ckpt(evaluar_familia_1b_a5("1B_1_CVGAP2_YM_PROPIO", cvgap2, ctx_ym, "YM", RT1A._construir_celdas_cvgap2, tab_reg))
    del ctx_ym

    # 2. U1-CFD-6B
    print("[2/3] Cargando 6B 2018-01 .. 2026-09...", flush=True)
    ctx_6b = RT1A.cargar_ctx_m1("6B", 0.0001, DESDE_A5, HASTA_A5)
    _ckpt(evaluar_familia_1b_a5("1B_4A_U1_CFD_6B_PROPIO", u1_cfd, ctx_6b, "6B", _construir_celdas_u1_cfd, tab_reg))
    del ctx_6b

    # 3. NQ + ES (CONF_CVR, IFH_LUX, U1_CFD_NQ)
    print("[3/3] Cargando NQ y ES 2018-01 .. 2026-09...", flush=True)
    ctx_nq = RT1A.cargar_ctx_m1("NQ", 0.25, DESDE_A5, HASTA_A5)
    ctx_es = RT1A.cargar_ctx_m1("ES", 0.25, DESDE_A5, HASTA_A5)
    _ckpt(evaluar_familia_1b_a5("1B_2A_CONF_CVR_NQ_PROPIO", confluencia_cvgap_racimos, ctx_nq, "NQ", _construir_celdas_conf_cvr, tab_reg))
    _ckpt(evaluar_familia_1b_a5("1B_2B_CONF_CVR_ES_PROPIO", confluencia_cvgap_racimos, ctx_es, "ES", _construir_celdas_conf_cvr, tab_reg))
    _ckpt(evaluar_familia_1b_a5("1B_3A_IFH_LUX_NQ_PROPIO", intento_fallido_hacia_lux, ctx_nq, "NQ", _construir_celdas_ifh_lux, tab_reg))
    _ckpt(evaluar_familia_1b_a5("1B_3B_IFH_LUX_ES_A_NQ_CRUZADO", intento_fallido_hacia_lux, ctx_es, "NQ", _construir_celdas_ifh_lux, tab_reg, cx_ej=ctx_nq))
    _ckpt(evaluar_familia_1b_a5("1B_4B_U1_CFD_NQ_ESCALADO", u1_cfd, ctx_nq, "NQ", _construir_celdas_u1_cfd, tab_reg))
    del ctx_nq, ctx_es

    (OUT_DIR / "RESULTADOS_TIER1B_A5.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8"
    )
    if ops_frames:
        pd.concat(ops_frames, ignore_index=True).to_csv(OUT_DIR / "OPS_FINALISTAS_TIER1B_A5.csv.gz", index=False, compression="gzip")
    if parcial_path.exists():
        parcial_path.unlink()

    md = [
        "# Rescate Tier 1B bajo `HOLDOUT-A5` distribuido (`2018-01 .. 2026-09`)",
        "",
        f"Fecha: `2026-12-08` | Script: `tools/rescate_tier1b_a5.py` | Tiempo total: `{time.perf_counter()-t_ini:.1f}s`",
        "Gobernanza: **0 sesiones `HOLDOUT`, `EMBARGO` ni `TERMINAL >= 2026-10-01` leídas**; cortes solo en `DESC`; estándar **`R` vs puntos**, buckets de stop, regímenes causales (`VOL/ESTRES/TASAS/EVENTO`), gestor E-process y pares decorrelacionados intra-familia.",
        "",
        "## Resumen ejecutivo por familia (Tier 1B M1-compatibles)",
        "",
        "| Familia | Vecindad DESC (`<=0,08R`) | Eleg. `18-26`/`22-26` | `p_Simes` REP | Mejor finalista (`n`, neto `R`, `PF_R/pts`, `p_ses`, `q_BH`) | Pares decorr. | Veredicto A5 |",
        "|---|---|---|---:|---|---:|---|",
    ]

    for f in res["familias"]:
        non_hist = [r for r in f["finalistas"] if r["origen_sel"] != "HIST_REF"]
        best = min(
            non_hist,
            key=lambda r: (r["rep_ok_22_26"]["p_ses"] if r["origen_sel"] == "DESC_22_26" else r["rep_ok"]["p_ses"]),
        ) if non_hist else (f["finalistas"][0] if f["finalistas"] else None)
        if best:
            sr = best["rep_ok_22_26"] if best["origen_sel"] == "DESC_22_26" else best["rep_ok"]
            dr = best["diag_r_pts_rep"]
            b_txt = f"`{best['nombre']}` ({best['origen_sel']}): n={sr['n']}, **{sr['neto']:+.3f} R**, PF_R/pts={dr['pf_R']:.2f}/{dr['pf_pts']:.2f}, p={sr['p_ses']:.4f}, q={best['q_bh_lote']:.3f}"
            pasa = (
                best["origen_sel"] != "HIST_REF"
                and sr["n"] >= 15 and sr["neto"] > 0 and sr["bruto"] > 0 and dr["sesgo_puntos_ok"]
                and sr["p_ses"] <= 0.05 and (best["q_bh_lote"] <= 0.15 or f["p_simes_lote"] <= 0.15)
            )
            verd = "**CANDIDATA A HOLDOUT A5**" if pasa else ("PISTA_REGIMEN_DEBIL" if sr["neto"] > 0 and dr["sesgo_puntos_ok"] and sr["p_ses"] <= 0.10 else "DESCARTADA_EN_A5")
        else:
            b_txt, verd = "Sin finalistas", "DESCARTADA_EN_A5"
        md.append(
            f"| **{f['nombre']}** | {f['vecindad_desc_ok_pos']}/{f['vecindad_desc_ok_eval']} | "
            f"{f['elegibles_desc_18_26']}/{f['elegibles_desc_22_26']} | {f['p_simes_lote']:.4f} | {b_txt} | "
            f"{len(f['pares_decorrelacionados'])} | {verd} |"
        )

    md.extend(["", "## Corridas Tier 1B excluidas de proxy M1", ""])
    for x in res["no_m1_tier1b"]:
        md.append(f"- **{x['cid']}** (`{x['modulo']}`): {x['motivo']}")

    md.extend(["", "---", "", "## Detalle por familia (`R` vs Puntos, Regímenes, E-Process y Pares Decorrelacionados)", ""])
    for f in res["familias"]:
        md.append(f"### {f['nombre']} (`sym={f['sym_ejecucion']}`, `p_Simes={f['p_simes_lote']:.4f}`, `tiempo={f['tiempo_s']}s`)")
        if f["finalistas"]:
            md.append("| Regla (`origen`) | DESC `<=0,08R` (`n`, neto, `18-21`/`22-26`, `lat +1/+2`) | REP `<=0,08R` (`n`, neto, `adv`, `p_ses`, `q_BH`, `p_null`) | `R` vs Puntos (`REP PF_R/pts`, `disp`, `ok`) | Régimen / E-Process |")
            md.append("|---|---|---|---|---|")
            for r in f["finalistas"]:
                d = r["desc_ok_22_26"] if r["origen_sel"] == "DESC_22_26" else r["desc_ok"]
                rp = r["rep_ok_22_26"] if r["origen_sel"] == "DESC_22_26" else r["rep_ok"]
                dr = r["diag_r_pts_rep"]
                rg = r.get("regimenes") or {}
                ep = r.get("eprocess") or {}
                rg_s = f"`{rg.get('perfil', '-')}`"
                if rg.get("filtro_eje"):
                    rep_f = (rg.get("rep_con_filtro") or {}).get("mean_R", float("nan"))
                    rg_s += f" (exc `{rg['filtro_excluir']}` -> REP `{rep_f:+.3f}`)"
                if ep:
                    rg_s += f" | E-proc `Ret/MDD` {ep['base']['ret_mdd']:.2f}->{ep['gestionada']['ret_mdd']:.2f}"
                md.append(
                    f"| `{r['nombre']}` ({r['origen_sel']}) | "
                    f"n={d['n']}, **{d['neto']:+.3f}** ({d['neto_18_21']:+.3f}/{d['neto_22_26']:+.3f}), lat={r['latencia_desc_ok_1m']:+.3f}/{r['latencia_desc_ok_2m']:+.3f} | "
                    f"n={rp['n']}, **{rp['neto']:+.3f}**, adv={rp['adv']:+.3f}, **p={rp['p_ses']:.4f}**, q={r['q_bh_lote']:.3f}, null={r['p_null_rep_ok']:.3f} | "
                    f"PF={dr['pf_R']:.2f}/{dr['pf_pts']:.2f}, disp={dr['risk_p90_p10']:.1f}x, ok={dr['sesgo_puntos_ok']} | {rg_s} |"
                )
        if f["pares_decorrelacionados"]:
            md.append("")
            md.append(f"Pares decorrelacionados intra-familia en `DESC -> REP` ({f['nombre']}):")
            for pr in f["pares_decorrelacionados"][:5]:
                md.append(
                    f"- `{pr['var_a']}` + `{pr['var_b']}`: `corr={pr['corr_desc']:+.2f}->{pr['corr_rep']:+.2f}`, "
                    f"`Sh combo={pr['sh_combo_desc']:.2f}->{pr['sh_combo_rep']:.2f}`, veredicto=`{pr['veredicto']}`"
                )
        md.append("")

    md_path = OUT_DIR / "INFORME_TIER1B_A5.md"
    md_path.write_text("\n".join(md), encoding="utf-8")
    print(f"\nOK -> {md_path}")


if __name__ == "__main__":
    main()
