#!/usr/bin/env python3
"""Deep-dive de `ZONAS_GAPS` macro (`M15`/`M30`) en `NQ`, `ES`, `YM` + integración a cartera + pre-registro A5.

Gobernanza estricta (`HOLDOUT-A5` limpio):
  - Ventana 2018-01-02 .. 2026-09-30 filtrada estrictamente a `DESC` y `REP`.
  - CERO sesiones `HOLDOUT A5`, `EMBARGO` ni `TERMINAL >= 2026-10-01` (validado con `holdout.exigir_sin_holdout_no_abierto`).
  - El archivo `BORRADOR_PREREGISTRO_ZGAP_M15.md` se genera como BORRADOR PARA APROBACIÓN DE NICO (NO modifica
    `HOLDOUT_VENTANAS.jsonl` ni abre `HOLDOUT A5`).

Salidas en `docs/research/zgap_macro_a5_20261208/`:
  - INFORME_ZGAP_MACRO_A5.md
  - RESULTADOS_ZGAP_MACRO_A5.json
  - OPS_ZGAP_MACRO_A5.csv.gz
  - BORRADOR_PREREGISTRO_ZGAP_M15.md
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab import costos, holdout  # noqa: E402
from edgelab.research import (  # noqa: E402
    grilla_generica as GG,
    grilla_masiva as GM,
    motor_regimen_2etapas as MR,
    regimen_meseta as RG,
    riesgo_metricas as RM,
    zonas_gaps,
)
from tools import calibrar_generador_a5 as CG  # noqa: E402
from tools import estudio_asignacion_riesgo as EAR  # noqa: E402
from tools import motor_regimen_unificado_a5 as MRU  # noqa: E402
from tools import rescate_macro_tf_a5 as RMT  # noqa: E402
from tools import rescate_tier1a_a5 as RT1A  # noqa: E402
from tools import rescate_tier1b_a5 as RT1B  # noqa: E402

OUT_DIR = ROOT / "docs" / "research" / "zgap_macro_a5_20261208"
DESDE_A5 = 20180102
HASTA_A5 = 20260930
FRIC_MAX_R = 0.08
MULT_MICRO = {"NQ": 2.0, "ES": 5.0, "YM": 0.5}
TICKS = {"NQ": 0.25, "ES": 0.25, "YM": 1.0}
NOM_FAV = "M1_c0_o0_m1_e11(FAV_LIM)"
NOM_CON = "M1_c0_o0_m0_e23(CON_LIM)"
NOM_HIST = "HIST_M1_GAPCL"

CAMPAÑAS = [
    ("ZGAP_NQ_M15", "NQ", 15),
    ("ZGAP_NQ_M30", "NQ", 30),
    ("ZGAP_ES_M15", "ES", 15),
    ("ZGAP_ES_M30", "ES", 30),
    ("ZGAP_YM_M15", "YM", 15),
    ("ZGAP_YM_M30", "YM", 30),
]

CFG_G3 = dict(usar_e2=False, usar_eproc_ind=False, w_is=189, w_rep=0, k_top=10, alpha_bh=1.0, min_meseta=0.35, max_corr=0.45)


def _desglose_anual_ops(df_ops: pd.DataFrame) -> dict[str, list[dict[str, Any]]]:
    """Desglose anual `2018..2026` por bloque (`DESC` y `REP`) para un subconjunto de operaciones."""
    out: dict[str, list[dict[str, Any]]] = {}
    if not len(df_ops):
        return {"DESC": [], "REP": []}
    r = df_ops["pnl_neto_pts"].to_numpy(dtype=float) / df_ops["risk_pts"].to_numpy(dtype=float)
    ses = df_ops["ses"].to_numpy(dtype=np.int64)
    blq = df_ops["bloque"].to_numpy()
    for part in ("DESC", "REP"):
        rows = []
        mp = blq == part
        yrs = sorted({int(x // 10000) for x in ses[mp]})
        for y in yrs:
            my = mp & ((ses // 10000) == y)
            if not np.any(my):
                continue
            ry = r[my]
            sy = ses[my]
            m_y, _, p_y = RT1A.A5.cluster(sy, ry)
            rows.append({
                "anio": int(y),
                "n": int(np.sum(my)),
                "n_ses": int(len(np.unique(sy))),
                "sum_R": float(np.sum(ry)),
                "mean_R": float(m_y),
                "p_ses": float(p_y),
                "wr": float(np.mean(ry > 0.0)),
                "pf_R": RM._pf(ry),
            })
        out[part] = rows
    return out


def _latencia_congelada_rep(
    sym: str,
    tf_min: int,
    nombres_reglas: list[str],
    ctx: dict[str, Any] | None = None,
) -> tuple[dict[str, dict[str, Any]], pd.DataFrame, dict[str, Any]]:
    """Mide sensibilidad `+0/+1/+2` velas macro y extrae ops limpias (`retraso=0`) para reglas congeladas."""
    if ctx is None:
        ctx = RMT.cargar_ctx_macro(sym, TICKS[sym], tf_min, DESDE_A5, HASTA_A5)
    D_raw = zonas_gaps.disparos(ctx)
    D = RT1A.filtrar_disparos_a5(D_raw, ctx, f"LAT_{sym}_M{tf_min}")
    D_desc = D[D["bloque"] == "DESC"].reset_index(drop=True)
    cortes = GG.cortes_e0(D_desc, zonas_gaps.VARIABLES)
    P = GG.perillas(zonas_gaps, cortes)
    b_all = GG.discretizar(D, zonas_gaps.VARIABLES, cortes)
    cands_all = {c["nombre"]: list(c["celda"]) for c in RT1A._construir_celdas_zgap(zonas_gaps, cortes)}
    reglas_celdas = [(n, cands_all[n]) for n in nombres_reglas if n in cands_all]

    mask_u = np.zeros(len(D), dtype=bool)
    for _, cel in reglas_celdas:
        mask_u |= GM.mascara(P[:-1], b_all, tuple(cel[:-1]))
    D_sub = D[mask_u].reset_index(drop=True)
    b_sub = [arr[mask_u] for arr in b_all]
    used_ej = sorted({int(cel[-1]) for _, cel in reglas_celdas})
    proxy = RT1A._ExpEjecSubset(zonas_gaps, used_ej)
    uf_arr = np.asarray(used_ej, dtype=np.int64)
    fric_base = float(costos.friccion_rt_puntos(sym, "base"))
    fric_adv = float(costos.friccion_rt_puntos(sym, "adverso"))
    mult_u = float(MULT_MICRO[sym])

    res: dict[str, dict[str, Any]] = {nom: {} for nom, _ in reglas_celdas}
    celdas_out: dict[str, list[int]] = {nom: cel for nom, cel in reglas_celdas}
    ops_extra: list[pd.DataFrame] = []

    for ret in (0, 1, 2):
        di, ei_s, pnl, _, _, O, fb, _ = GG.simular_ops(proxy, D_sub, ctx, retraso=ret, devolver_O=True, devolver_barras=True)
        ei = uf_arr[ei_s] if len(ei_s) else ei_s
        risk = GG.riesgo_ops(O, fb, ctx) if len(O) else np.array([], dtype=float)
        ok_s = np.isfinite(pnl) & np.isfinite(risk) & (risk > 0.0) & RT1A._geo_valida(O, fb, ctx)
        pnl_neto = np.where(ok_s, pnl - fric_base, np.nan)
        rn = np.where(ok_s, pnl_neto / risk, np.nan)
        ra = np.where(ok_s, (pnl - fric_adv) / risk, np.nan)
        rb = np.where(ok_s, pnl / risk, np.nan)
        fr = np.where(ok_s, fric_base / risk, np.inf)
        idx_s = [arr[di] for arr in b_sub] + [ei]
        ses_s = D_sub["ses"].to_numpy(dtype=np.int64)[di]
        blq_s = D_sub["bloque"].to_numpy()[di]
        for nom, cel in reglas_celdas:
            mc_raw = GM.mascara(P, idx_s, tuple(cel)) & ok_s
            mc = mc_raw & (fr <= FRIC_MAX_R)
            res[nom][f"ret_{ret}"] = {
                "desc": RT1A._metricas_subconjunto(ses_s, rb, rn, ra, fr, mc & (blq_s == "DESC")),
                "rep": RT1A._metricas_subconjunto(ses_s, rb, rn, ra, fr, mc & (blq_s == "REP")),
            }
            if ret == 0 and np.any(mc_raw):
                ops_extra.append(pd.DataFrame({
                    "familia": f"ZGAP_{sym}_M{tf_min}",
                    "regla": nom,
                    "origen_sel": "PAR_DECORR",
                    "sym": sym,
                    "mult_usd": mult_u,
                    "fric_base_pts": fric_base,
                    "ses": ses_s[mc_raw],
                    "bloque": blq_s[mc_raw],
                    "pnl_neto_pts": pnl_neto[mc_raw],
                    "risk_pts": risk[mc_raw],
                    "fric_rel": fr[mc_raw],
                    "tf": f"M{tf_min}",
                }))

    df_extra = pd.concat(ops_extra, ignore_index=True) if ops_extra else pd.DataFrame()
    return res, df_extra, {"celdas": celdas_out}


def _sizing_rep_regla(df_regla: pd.DataFrame) -> dict[str, Any]:
    """Compara políticas de sizing sobre `REP` (`1R = $200`) para una regla."""
    rep = df_regla[(df_regla["bloque"] == "REP") & (df_regla["fric_rel"] <= FRIC_MAX_R)].reset_index(drop=True)
    desc = df_regla[(df_regla["bloque"] == "DESC") & (df_regla["fric_rel"] <= FRIC_MAX_R)].reset_index(drop=True)
    if len(rep) < 5:
        return {}
    mult_u = float(rep["mult_usd"].iloc[0])
    fb = float(rep["fric_base_pts"].iloc[0])
    med_rk_d = float(np.median(desc["risk_pts"].to_numpy(dtype=float) * mult_u)) if len(desc) else None

    out = {}
    for k_pol, pol, kw in (
        ("fijo_1m", "fijo_1m", {}),
        ("inv_stop_floor_min1", "inv_stop_floor_min1", {}),
        ("inv_stop_cap_2.5x", "inv_stop_cap_skip", {"cap_mult": 2.5}),
        ("exacto_1R_cont", "exacto_1R_cont", {}),
        ("sublineal_a050", "sublineal_alpha", {"alpha": 0.50, "med_risk_usd": med_rk_d}),
    ):
        s_r = RM.simular_sizing_operaciones(
            rep["ses"].to_numpy(dtype=np.int64),
            rep["pnl_neto_pts"].to_numpy(dtype=float),
            rep["risk_pts"].to_numpy(dtype=float),
            mult_u,
            pol,
            riesgo_objetivo_usd=200.0,
            max_fric_r=FRIC_MAX_R,
            fric_pts=fb,
            **kw,
        )
        s_r.pop("pnl_diario", None)
        out[k_pol] = s_r
    return out


def _matriz_corr_diaria(df_ops: pd.DataFrame, claves: list[tuple[str, str, str]], ses_desc: np.ndarray, ses_rep: np.ndarray) -> dict[str, Any]:
    """Construye matrices de correlación diaria `R` en `DESC` y `REP` + búsqueda de pares decorrelacionados."""
    cols_d: dict[str, pd.Series] = {}
    cols_r: dict[str, pd.Series] = {}
    meta: dict[str, dict[str, str]] = {}
    for etiq, fam, reg in claves:
        sub = df_ops[(df_ops["familia"] == fam) & (df_ops["regla"] == reg) & (df_ops["fric_rel"] <= FRIC_MAX_R)].copy()
        if not len(sub):
            continue
        sub["r_neto"] = sub["pnl_neto_pts"] / sub["risk_pts"]
        sd = sub[sub["bloque"] == "DESC"]
        sr = sub[sub["bloque"] == "REP"]
        cols_d[etiq] = RT1B._serie_diaria_r(sd["ses"].to_numpy(np.int64), sd["r_neto"].to_numpy(float), ses_desc)
        cols_r[etiq] = RT1B._serie_diaria_r(sr["ses"].to_numpy(np.int64), sr["r_neto"].to_numpy(float), ses_rep)
        sym = str(sub["sym"].iloc[0])
        meta[etiq] = {"familia": "ZONAS_GAPS_MACRO", "instrumento": sym}

    df_d = pd.DataFrame(cols_d)
    df_r = pd.DataFrame(cols_r)
    corr_d = df_d.corr().fillna(0.0).round(3).to_dict() if len(df_d.columns) >= 2 else {}
    corr_r = df_r.corr().fillna(0.0).round(3).to_dict() if len(df_r.columns) >= 2 else {}
    pares = (
        RG.buscar_pares_meseta_decorrelacionados(df_d, df_r, meta, corr_max=0.45, overlap_max=0.75, min_dias_desc=15, min_t_desc=1.0)
        if len(df_d.columns) >= 2 else []
    )
    return {
        "claves": list(df_d.columns),
        "corr_desc": corr_d,
        "corr_rep": corr_r,
        "pares_decorrelacionados": pares,
        "series_desc": df_d,
        "series_rep": df_r,
    }


def _integracion_cartera(
    df_ops: pd.DataFrame,
    sleeves: dict[str, list[tuple[str, str]]],
) -> dict[str, Any]:
    """Integra sleeves ZGAP_M15 al generador `G3_1ET_MESETA_DECORR` y al núcleo `SERIES_DIARIAS` ERC_Topes."""
    univ, cal_df, _ = MRU.construir_universo_unificado(incluir_ops=True)
    out_g3 = CG._correr_variante(univ, CFG_G3)
    ses_g3 = out_g3["_ses_vivo"]
    r_g3 = out_g3["_r_vivo"]
    g3_s = pd.Series(r_g3, index=ses_g3)

    # Fechas y bloques del calendario limpio
    raw = pd.read_csv(ROOT / "docs/research/estabilidad_cartera_20261126/SERIES_DIARIAS.csv.gz", usecols=["dia"] + EAR.ESTRATEGIAS_CORE)
    raw["ses"] = raw["dia"].str.replace("-", "").astype(np.int64)
    raw["bloque"] = [holdout.a5_bloque(int(s)) for s in raw["ses"]]
    clean = raw[raw["bloque"].isin(["DESC", "REP"])].sort_values("ses", kind="mergesort").reset_index(drop=True)
    holdout.exigir_sin_holdout_no_abierto(clean["ses"].to_numpy(np.int64), "ZGAP_MACRO_PORTFOLIO")

    clean_v = clean[clean["ses"].isin(ses_g3)].reset_index(drop=True)
    ses_v = clean_v["ses"].to_numpy(dtype=np.int64)
    blq_v = clean_v["bloque"].to_numpy()
    m_desc = blq_v == "DESC"
    m_rep = blq_v == "REP"

    # Normalizar G3 en R diario por su SD en DESC para combinar por presupuesto de riesgo (vol targeting causal)
    g3_arr = np.array([float(g3_s.loc[int(s)]) for s in ses_v], dtype=float)
    sd_g3_d = max(float(np.std(g3_arr[m_desc], ddof=1)), 1e-6)
    g3_z = g3_arr / sd_g3_d

    # ERC_Topes core desde SERIES_DIARIAS (ajustado estrictamente en DESC)
    X_desc_core = clean_v.loc[m_desc, EAR.ESTRATEGIAS_CORE].to_numpy(dtype=float)
    X_all_core = clean_v[EAR.ESTRATEGIAS_CORE].to_numpy(dtype=float)
    mults_erc = EAR._multiplicadores_cartera(X_desc_core, EAR.ESTRATEGIAS_CORE, "ERC_Topes", 1.0)
    erc_arr = X_all_core @ mults_erc
    sd_erc_d = max(float(np.std(erc_arr[m_desc], ddof=1)), 1e-6)
    erc_z = erc_arr / sd_erc_d

    # Construir series diarias R de cada sleeve ZGAP
    ses_idx = {int(s): i for i, s in enumerate(ses_v)}
    sleeves_z: dict[str, np.ndarray] = {}
    corrs: dict[str, dict[str, float]] = {}
    for slv_nom, pares_fr in sleeves.items():
        part_vecs = []
        for fam, reg in pares_fr:
            sub = df_ops[(df_ops["familia"] == fam) & (df_ops["regla"] == reg) & (df_ops["fric_rel"] <= FRIC_MAX_R)].copy()
            if not len(sub):
                continue
            sub["r_neto"] = sub["pnl_neto_pts"] / sub["risk_pts"]
            v = np.zeros(len(ses_v), dtype=float)
            for s_i, grp in sub.groupby("ses"):
                pos = ses_idx.get(int(s_i))
                if pos is not None:
                    v[pos] = float(grp["r_neto"].sum())
            sd_v_d = max(float(np.std(v[m_desc], ddof=1)), 1e-6)
            part_vecs.append(v / sd_v_d)
        if not part_vecs:
            continue
        raw_slv = np.mean(np.column_stack(part_vecs), axis=1)
        sd_slv_d = max(float(np.std(raw_slv[m_desc], ddof=1)), 1e-6)
        z_slv = raw_slv / sd_slv_d
        sleeves_z[slv_nom] = z_slv
        corrs[slv_nom] = {
            "corr_g3_desc": float(np.corrcoef(z_slv[m_desc], g3_z[m_desc])[0, 1]),
            "corr_g3_rep": float(np.corrcoef(z_slv[m_rep], g3_z[m_rep])[0, 1]),
            "corr_erc_desc": float(np.corrcoef(z_slv[m_desc], erc_z[m_desc])[0, 1]),
            "corr_erc_rep": float(np.corrcoef(z_slv[m_rep], erc_z[m_rep])[0, 1]),
        }

    # Evaluar mezclas en REP para G3_1ET_MESETA_DECORR y ERC_Topes bajo Lucid 50K ($300/dia) y FTMO 100K ($500/dia)
    tablas: list[dict[str, Any]] = []
    for base_nom, base_z in (("G3_1ET_MESETA_DECORR", g3_z), ("ERC_Topes_CORE", erc_z)):
        for slv_nom, slv_z in sleeves_z.items():
            for w in (0.0, 0.10, 0.15, 0.20, 0.25):
                combo_all = (1.0 - w) * base_z + w * slv_z
                sd_c_d = max(float(np.std(combo_all[m_desc], ddof=1)), 1e-6)
                combo_unit = combo_all / sd_c_d  # SD diaria = 1 en DESC causal
                rep_unit = combo_unit[m_rep]

                sh_rep = float((np.mean(rep_unit) / max(np.std(rep_unit, ddof=1), 1e-9)) * np.sqrt(252.0))
                sum_rep = float(np.sum(rep_unit))
                mdd_rep = RM._mdd_desde_serie(rep_unit)
                ret_mdd_rep = float(sum_rep / mdd_rep) if mdd_rep > 1e-9 else 0.0

                mc_lucid = RM.evaluar_prop_firm_mc(
                    rep_unit * 300.0, target_usd=3000.0, max_dd_usd=2000.0, max_dll_usd=1000.0,
                    trailing_eod=True, dias_max=60, costo_eval=120.0, n_sim=3000, block_len=3, seed=20261212,
                )
                mc_ftmo = RM.evaluar_prop_firm_mc(
                    rep_unit * 500.0, target_usd=10000.0, max_dd_usd=10000.0, max_dll_usd=5000.0,
                    trailing_eod=True, dias_max=60, costo_eval=540.0, n_sim=3000, block_len=3, seed=20261213,
                )
                tablas.append({
                    "base": base_nom,
                    "sleeve": slv_nom,
                    "w_sleeve": float(w),
                    "n_dias_rep": int(np.sum(m_rep)),
                    "sharpe_rep": sh_rep,
                    "ret_mdd_rep": ret_mdd_rep,
                    "lucid_p_pass": float(mc_lucid["p_pass"]),
                    "lucid_ev_usd": float(mc_lucid["ev_eval_usd"]),
                    "lucid_mdd_p95": float(mc_lucid["mdd_p95"]),
                    "ftmo_p_pass": float(mc_ftmo["p_pass"]),
                    "ftmo_ev_usd": float(mc_ftmo["ev_eval_usd"]),
                })

    return {
        "n_dias_desc": int(np.sum(m_desc)),
        "n_dias_rep": int(np.sum(m_rep)),
        "correlaciones": corrs,
        "mezclas_rep": tablas,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solo-post", action="store_true", help="Reutiliza campañas cacheadas en JSON/CSV y recalcula post-proceso.")
    args = parser.parse_args()

    t_ini = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tab_reg = RG.cargar_tabla_regimenes_causales()

    json_path = OUT_DIR / "RESULTADOS_ZGAP_MACRO_A5.json"
    ops_path = OUT_DIR / "OPS_ZGAP_MACRO_A5.csv.gz"
    lat_congelada: dict[str, Any] = {}
    con_celda: list[int] | None = None

    if args.solo_post and json_path.exists() and ops_path.exists():
        res = json.loads(json_path.read_text(encoding="utf-8"))
        df_ops = pd.read_csv(ops_path)
        ya_lat = set((res.get("latencia_nq_m15") or {}).keys())
        ya_ops = set(zip(df_ops["familia"], df_ops["regla"]))
        if {NOM_FAV, NOM_CON} <= ya_lat and ("ZGAP_NQ_M15", NOM_CON) in ya_ops:
            print(">>> Modo --solo-post: usando latencia NQ_M15 y CON_LIM cacheados; recalculando cartera e informes...", flush=True)
            lat_congelada["NQ_M15"] = res["latencia_nq_m15"]
            con_celda = res.get("con_celda")
            if con_celda is None:
                camp_tmp = next(c for c in res["campanias"] if c["nombre"] == "ZGAP_NQ_M15")
                fav_tmp = next(r for r in camp_tmp["finalistas"] if r["nombre"] == NOM_FAV)
                con_celda = [fav_tmp["celda"][0], fav_tmp["celda"][1], fav_tmp["celda"][2], 0] + fav_tmp["celda"][4:-1] + [23]
        else:
            print(">>> Modo --solo-post: recalculando latencia NQ_M15, CON_LIM e integración en cartera...", flush=True)
            lat_nq, df_extra, meta_lat = _latencia_congelada_rep("NQ", 15, [NOM_FAV, NOM_CON], ctx=None)
            lat_congelada["NQ_M15"] = lat_nq
            con_celda = meta_lat["celdas"].get(NOM_CON)
            if len(df_extra):
                df_con = df_extra[df_extra["regla"] == NOM_CON].copy()
                if len(df_con) and ("ZGAP_NQ_M15", NOM_CON) not in ya_ops:
                    df_ops = pd.concat([df_ops, df_con], ignore_index=True)
    else:
        res = {"fecha": "2026-12-08", "particion": "HOLDOUT-A5 (DESC+REP)", "campanias": []}
        ops_frames: list[pd.DataFrame] = []
        for sym, tfs in (("NQ", (15, 30)), ("ES", (15, 30)), ("YM", (15, 30))):
            for tf_m in tfs:
                nom_c = f"ZGAP_{sym}_M{tf_m}"
                print(f">>> Cargando {sym} M{tf_m} (2018-01 .. 2026-09, DESC+REP estrictos)...", flush=True)
                ctx = RMT.cargar_ctx_macro(sym, TICKS[sym], tf_m, DESDE_A5, HASTA_A5)
                out = RT1B.evaluar_familia_1b_a5(nom_c, zonas_gaps, ctx, sym, RT1A._construir_celdas_zgap, tab_reg)
                ops_df = out.pop("_ops_df", None)
                if ops_df is not None and len(ops_df):
                    ops_frames.append(ops_df.assign(tf=f"M{tf_m}"))
                out["tf"] = f"M{tf_m}"
                res["campanias"].append(out)

                if nom_c == "ZGAP_NQ_M15":
                    print("    Midiendo latencia +0/+1/+2 M15 congelada en DESC y REP para FAV_LIM y CON_LIM...", flush=True)
                    lat_nq, df_extra, meta_lat = _latencia_congelada_rep("NQ", 15, [NOM_FAV, NOM_CON], ctx=ctx)
                    lat_congelada["NQ_M15"] = lat_nq
                    con_celda = meta_lat["celdas"].get(NOM_CON)
                    if len(df_extra):
                        df_con = df_extra[df_extra["regla"] == NOM_CON].copy()
                        if len(df_con):
                            ops_frames.append(df_con)
                del ctx
        df_ops = pd.concat(ops_frames, ignore_index=True) if ops_frames else pd.DataFrame()

    if len(df_ops):
        holdout.exigir_sin_holdout_no_abierto(df_ops["ses"].to_numpy(np.int64), "ZGAP_MACRO_OPS_ALL")
        df_ops.to_csv(ops_path, index=False, compression="gzip")

    # Elegir mejor finalista por campaña + agregar diagnóstico profundo para ZGAP_NQ_M15 y cualquier aprobada
    mejores_claves: list[tuple[str, str, str]] = []
    detalles_reglas: dict[str, Any] = {}
    for camp in res["campanias"]:
        non_hist = [r for r in camp["finalistas"] if r["origen_sel"] != "HIST_REF"]
        best = min(
            non_hist,
            key=lambda r: (r["rep_ok_22_26"]["p_ses"] if r["origen_sel"] == "DESC_22_26" else r["rep_ok"]["p_ses"]),
        ) if non_hist else (camp["finalistas"][0] if camp["finalistas"] else None)
        if best is None:
            continue
        sr = best["rep_ok_22_26"] if best["origen_sel"] == "DESC_22_26" else best["rep_ok"]
        dr = best["diag_r_pts_rep"]
        pasa = (
            best["origen_sel"] != "HIST_REF"
            and sr["n"] >= 15 and sr["neto"] > 0 and sr["bruto"] > 0 and dr["sesgo_puntos_ok"]
            and sr["p_ses"] <= 0.055 and (best["q_bh_lote"] <= 0.15 or camp["p_simes_lote"] <= 0.15)
        )
        camp["mejor_regla"] = best["nombre"]
        if sr["p_ses"] <= 0.05 and pasa:
            camp["veredicto"] = "**CANDIDATA A HOLDOUT A5**"
        elif pasa:
            camp["veredicto"] = "**CANDIDATA BORDE A HOLDOUT A5**"
        elif sr["neto"] > 0 and sr["p_ses"] <= 0.10 and dr["sesgo_puntos_ok"]:
            camp["veredicto"] = "PISTA_POSITIVA_DEBIL"
        else:
            camp["veredicto"] = "DESCARTADA_EN_A5"
        etiq = f"{camp['sym_ejecucion']}_{camp['tf']}:{best['nombre']}"
        mejores_claves.append((etiq, camp["nombre"], best["nombre"]))

        if camp["nombre"] == "ZGAP_NQ_M15":
            mejores_claves.append((f"NQ_M15:{NOM_CON}", camp["nombre"], NOM_CON))

        # Deep diagnostics (anual + sizing REP) para todas las ganadoras por campaña
        sub_b = df_ops[(df_ops["familia"] == camp["nombre"]) & (df_ops["regla"] == best["nombre"]) & (df_ops["fric_rel"] <= FRIC_MAX_R)]
        detalles_reglas[etiq] = {
            "anual": _desglose_anual_ops(sub_b),
            "sizing_rep": _sizing_rep_regla(sub_b),
        }

    # También detalle explícito de NQ_M15 CON_LIM y HIST_M1_GAPCL
    for r_extra in (NOM_CON, NOM_HIST):
        sub_e = df_ops[(df_ops["familia"] == "ZGAP_NQ_M15") & (df_ops["regla"] == r_extra) & (df_ops["fric_rel"] <= FRIC_MAX_R)]
        if len(sub_e):
            detalles_reglas[f"NQ_M15:{r_extra}"] = {
                "anual": _desglose_anual_ops(sub_e),
                "sizing_rep": _sizing_rep_regla(sub_e),
            }

    ses_d_u = np.sort(df_ops.loc[df_ops["bloque"] == "DESC", "ses"].unique().astype(np.int64))
    ses_r_u = np.sort(df_ops.loc[df_ops["bloque"] == "REP", "ses"].unique().astype(np.int64))
    mat_cross = _matriz_corr_diaria(df_ops, mejores_claves, ses_d_u, ses_r_u)

    # Integración con G3_1ET_MESETA_DECORR y SERIES_DIARIAS ERC_Topes
    sleeves = {
        "NQ_M15_FAV_LIM": [("ZGAP_NQ_M15", NOM_FAV)],
        "NQ_M15_PAR_FAV_CON": [("ZGAP_NQ_M15", NOM_FAV), ("ZGAP_NQ_M15", NOM_CON)],
    }
    extras_m15 = [
        (c["nombre"], c["mejor_regla"])
        for c in res["campanias"]
        if c["tf"] == "M15" and c["sym_ejecucion"] in ("ES", "YM") and "DESCARTADA" not in c["veredicto"]
    ]
    if extras_m15:
        sleeves["M15_MULTI_ACTIVO"] = [("ZGAP_NQ_M15", NOM_FAV)] + extras_m15

    print(">>> Evaluando integración en cartera con G3_1ET_MESETA_DECORR y ERC_Topes...", flush=True)
    port_out = _integracion_cartera(df_ops, sleeves)

    res["latencia_nq_m15"] = lat_congelada.get("NQ_M15", {})
    res["detalles_reglas"] = detalles_reglas
    res["cross_asset"] = {
        "claves": mat_cross["claves"],
        "corr_desc": mat_cross["corr_desc"],
        "corr_rep": mat_cross["corr_rep"],
        "pares_decorrelacionados": mat_cross["pares_decorrelacionados"],
    }
    res["integracion_cartera"] = port_out
    res["tiempo_s"] = round(time.perf_counter() - t_ini, 1)

    (OUT_DIR / "RESULTADOS_ZGAP_MACRO_A5.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8"
    )

    # Informe Markdown
    md = [
        "# Deep-Dive `ZONAS_GAPS` Macro (`M15` y `M30` en `NQ`, `ES`, `YM`) + Integración a Cartera",
        "",
        f"Fecha: `2026-12-08` | Script: `tools/profundizar_zgap_macro_a5.py` | Tiempo: `{res['tiempo_s']}s`",
        "Gobernanza: **0 sesiones `HOLDOUT A5`, `EMBARGO` ni `TERMINAL >= 2026-10-01` leídas**; cortes congelados en `DESC`; piso `fric/R <= 0,08`.",
        "",
        "## 1. Barrido Macro Multi-Activo (`NQ`, `ES`, `YM` en `M15` y `M30`)",
        "",
        "| Campaña | Vecindad DESC (`<=0,08R`) | Eleg. | `p_Simes` | Mejor regla (`origen`) | `REP` (`n`, neto `R`, adv `R`, `p_ses`, `q_BH`, `null`) | `PF_R/pts`, `Sp(stop,R)` | Veredicto A5 |",
        "|---|---|---:|---:|---|---|---|---|",
    ]
    for camp in res["campanias"]:
        b_nom = camp.get("mejor_regla")
        best = next((r for r in camp["finalistas"] if r["nombre"] == b_nom), None)
        if best:
            sr = best["rep_ok_22_26"] if best["origen_sel"] == "DESC_22_26" else best["rep_ok"]
            dr = best["diag_r_pts_rep"]
            b_txt = f"`{best['nombre']}` ({best['origen_sel']})"
            rep_txt = f"n={sr['n']}, **{sr['neto']:+.3f}** (adv {sr['adv']:+.3f}), p={sr['p_ses']:.4f}, q={best['q_bh_lote']:.3f}, null={best['p_null_rep_ok']:.3f}"
            pf_txt = f"{dr['pf_R']:.2f}/{dr['pf_pts']:.2f}, Sp={dr['spearman_risk_r']:+.3f}"
        else:
            b_txt, rep_txt, pf_txt = "-", "-", "-"
        md.append(
            f"| **{camp['nombre']}** | {camp['vecindad_desc_ok_pos']}/{camp['vecindad_desc_ok_eval']} | "
            f"{camp['elegibles_desc_18_26']}/{camp['elegibles_desc_22_26']} | {camp['p_simes_lote']:.4f} | "
            f"{b_txt} | {rep_txt} | {pf_txt} | {camp.get('veredicto', '-')} |"
        )

    # Detalle de ZGAP_NQ_M15
    camp_nq15 = next(c for c in res["campanias"] if c["nombre"] == "ZGAP_NQ_M15")
    fav = next(r for r in camp_nq15["finalistas"] if r["nombre"] == NOM_FAV)
    hist_nq15 = next((r for r in camp_nq15["finalistas"] if r["nombre"] == NOM_HIST), None)
    con_lat = res["latencia_nq_m15"].get(NOM_CON, {}).get("ret_0", {})
    par_nq15 = next((p for p in camp_nq15.get("pares_decorrelacionados", []) if p.get("var_b") == NOM_CON), None)
    sp_d = float(fav["diag_r_pts_desc"]["spearman_risk_r"])
    reg_stop_txt = (
        "Régimen A (`> +0,12` -> piso obligatorio `fric/R <= 0,08` + `inv_stop_floor_min1`, nunca `cap` estrecho)"
        if sp_d > 0.12
        else "Régimen B (`<= +0,12` -> `exacto_1R_cont` o `cap`)"
    )
    md.extend([
        "",
        f"## 2. Diagnóstico Profundo de `ZGAP_NQ_M15` (`{NOM_FAV}` + par `{NOM_CON}`)",
        "",
        f"- **Primaria (`FAV_LIM`, celda=`{fav['celda']}`):** `DESC n={fav['desc_ok']['n']}` (`{fav['desc_ok']['neto']:+.3f} R`, `p_ses={fav['desc_ok']['p_ses']:.4f}`) -> `REP n={fav['rep_ok']['n']}` (`{fav['rep_ok']['neto']:+.3f} R`, `adv={fav['rep_ok']['adv']:+.3f} R`, `p_ses={fav['rep_ok']['p_ses']:.4f}` [borde `0,05`], `q_BH={fav['q_bh_lote']:.3f}`, `p_null={fav['p_null_rep_ok']:.3f}`, `%yr+={fav['rep_ok']['frac_anios_pos']*100:.0f}%`).",
        f"- **`R` vs Puntos y `Spearman(stop, R)`:** en `REP` `PF_R={fav['diag_r_pts_rep']['pf_R']:.2f}` vs `PF_pts={fav['diag_r_pts_rep']['pf_pts']:.2f}`, dispersión `p90/p10={fav['diag_r_pts_rep']['risk_p90_p10']:.1f}x`, `Spearman(stop, R)`: `DESC={sp_d:+.3f}` | `REP={fav['diag_r_pts_rep']['spearman_risk_r']:+.3f}` -> **{reg_stop_txt}**.",
        f"- **Regímenes y E-process:** perfil=`{fav['regimenes']['perfil']}`, E-process `Ret/MDD {fav['eprocess']['base']['ret_mdd']:.2f} -> {fav['eprocess']['gestionada']['ret_mdd']:.2f}` (`{fav['eprocess']['estado_final']}`).",
    ])
    if con_lat:
        cd, cr = con_lat["desc"], con_lat["rep"]
        par_s = (
            f", par `{par_nq15['veredicto']}` (`corr {par_nq15['corr_desc']:+.2f}->{par_nq15['corr_rep']:+.2f}`, `Sh combo={par_nq15['sh_combo_rep']:.2f}`)"
            if par_nq15 else ""
        )
        md.append(
            f"- **Par decorrelacionado (`{NOM_CON}`, celda=`{con_celda}`):** `DESC n={cd['n']}` (`{cd['neto']:+.3f} R`) -> `REP n={cr['n']}` (`{cr['neto']:+.3f} R`, `p_ses={cr['p_ses']:.4f}`){par_s}."
        )
    if hist_nq15:
        md.append(
            f"- **Referencia histórica (`{NOM_HIST}`):** `DESC n={hist_nq15['desc_ok']['n']}` (`{hist_nq15['desc_ok']['neto']:+.3f} R`) -> `REP n={hist_nq15['rep_ok']['n']}` (`{hist_nq15['rep_ok']['neto']:+.3f} R`, `p_ses={hist_nq15['rep_ok']['p_ses']:.4f}`, `{hist_nq15['rep_ok']['frac_anios_pos']*100:.0f}% yr+`)."
        )

    # Latencia M15
    md.extend(["", "### 2A. Sensibilidad a latencia (`+0 / +1 / +2` velas `M15`) en `DESC` y `REP` (`NQ_M15`)", "| Regla | Latencia | `DESC` (`n`, neto `R`) | `REP` (`n`, neto `R`, adv `R`, `p_ses`) |", "|---|---|---|---:|"])
    for rnom, rlat in res["latencia_nq_m15"].items():
        for rk in ("ret_0", "ret_1", "ret_2"):
            ld, lr = rlat[rk]["desc"], rlat[rk]["rep"]
            md.append(
                f"| `{rnom}` | `+{rk.split('_')[1]}` vela M15 | n={ld['n']}, {ld['neto']:+.3f} | n={lr['n']}, **{lr['neto']:+.3f}** (adv {lr['adv']:+.3f}), p={lr['p_ses']:.4f} |"
            )

    # Sizing en REP
    md.extend(["", "### 2B. Sizing por operación en `REP` (`MNQ $2/pt`, `1R = $200`)", "| Regla | Política | Tomadas (`% om.`) | Suma USD | `PF` | `MDD USD` | `Ret/MDD` | `Sharpe día` |", "|---|---|---:|---:|---:|---:|---:|---:|"])
    for r_et in (f"NQ_M15:{NOM_FAV}", f"NQ_M15:{NOM_CON}", f"NQ_M15:{NOM_HIST}"):
        sz_map = detalles_reglas.get(r_et, {}).get("sizing_rep", {})
        for pol, sv in sz_map.items():
            md.append(
                f"| `{r_et.split(':')[1]}` | `{pol}` | {sv['n_tomadas']}/{sv['n_total']} ({sv['pct_omitidas']*100:.0f}%) | "
                f"**${sv['sum_usd']:+,.0f}** | {sv['pf_usd']:.2f} | ${sv['mdd_usd']:,.0f} | **{sv['ret_mdd']:.2f}** | {sv['sharpe_diario']:.2f} |"
            )

    # Año a año NQ_M15 FAV_LIM
    md.extend(["", f"### 2C. Desglose año por año de `NQ_M15 {NOM_FAV}` (`DESC` vs `REP`)", "| Bloque | Año | `n` (`ses`) | Suma `R` | Media `R` | `WR` | `PF_R` |", "|---|---:|---:|---:|---:|---:|---:|"])
    an_nq = detalles_reglas.get(f"NQ_M15:{NOM_FAV}", {}).get("anual", {})
    for part in ("DESC", "REP"):
        for rw in an_nq.get(part, []):
            md.append(f"| `{part}` | {rw['anio']} | {rw['n']} ({rw['n_ses']}) | {rw['sum_R']:+.2f} | **{rw['mean_R']:+.3f}** | {rw['wr']*100:.0f}% | {rw['pf_R']:.2f} |")

    # Cross-asset pairs
    md.extend(["", "## 3. Correlación Cross-Asset e Intra-Familia (`M15`/`M30`)", ""])
    pares_ca = res["cross_asset"]["pares_decorrelacionados"]
    if pares_ca:
        md.append("| Par (`A + B`) | Tipo | `corr DESC -> REP` | `Sh combo DESC -> REP` | `Ret/MDD REP` | Veredicto |")
        md.append("|---|---|---:|---:|---:|---|")
        for pr in pares_ca[:8]:
            md.append(
                f"| `{pr['var_a']}` + `{pr['var_b']}` | `{pr['tipo']}` | {pr['corr_desc']:+.2f} -> {pr['corr_rep']:+.2f} | "
                f"{pr['sh_combo_desc']:.2f} -> **{pr['sh_combo_rep']:.2f}** | {pr.get('ret_mdd_combo_rep', pr.get('ret_mdd_rep', 0.0)):.2f} | `{pr['veredicto']}` |"
            )
    else:
        md.append("Sin pares adicionales por encima de los filtros mínimos.")

    # Integración con G3 y ERC
    md.extend(["", "## 4. Integración en Cartera con `G3_1ET_MESETA_DECORR` y `SERIES_DIARIAS ERC_Topes` (`REP`, `n=" + str(port_out["n_dias_rep"]) + "` días)", ""])
    for slv_n, cr in port_out["correlaciones"].items():
        md.append(
            f"- Sleeve **`{slv_n}`**: `corr` vs `G3_1ET_MESETA_DECORR` = `{cr['corr_g3_desc']:+.3f}` (`DESC`) / **`{cr['corr_g3_rep']:+.3f}` (`REP`)** | "
            f"`corr` vs `ERC_Topes` = `{cr['corr_erc_desc']:+.3f}` (`DESC`) / **`{cr['corr_erc_rep']:+.3f}` (`REP`)**."
        )
    md.extend(["", "| Base | Sleeve `ZGAP` | Peso `w` | `Sharpe REP` | `Ret/MDD REP` | `Lucid 50K P(pass)` (`EV`, `MDD p95`) | `FTMO 100K P(pass)` (`EV`) |", "|---|---|---:|---:|---:|---|---|"])
    for tb in port_out["mezclas_rep"]:
        md.append(
            f"| `{tb['base']}` | `{tb['sleeve']}` | {tb['w_sleeve']*100:.0f}% | **{tb['sharpe_rep']:.2f}** | **{tb['ret_mdd_rep']:.2f}** | "
            f"{tb['lucid_p_pass']*100:.1f}% (`${tb['lucid_ev_usd']:+.0f}`, `${tb['lucid_mdd_p95']:,.0f}`) | "
            f"{tb['ftmo_p_pass']*100:.1f}% (`${tb['ftmo_ev_usd']:+.0f}`) |"
        )

    md_path = OUT_DIR / "INFORME_ZGAP_MACRO_A5.md"
    md_path.write_text("\n".join(md), encoding="utf-8")

    # Borrador de Pre-Registro HOLDOUT A5 (SIN ABRIR HOLDOUT NI TOCAR HOLDOUT_VENTANAS.jsonl)
    sz_fijo_rep = detalles_reglas[f"NQ_M15:{NOM_FAV}"]["sizing_rep"]["fijo_1m"]
    sz_inv_rep = detalles_reglas[f"NQ_M15:{NOM_FAV}"]["sizing_rep"]["inv_stop_floor_min1"]
    con_lat_d = con_lat.get("desc", {})
    con_lat_r = con_lat.get("rep", {})
    prereg = [
        "# BORRADOR DE PRE-REGISTRO `HOLDOUT A5` — `ZONAS_GAPS_M15` (`ZGAP_NQ_M15`)",
        "",
        "> **ESTADO: BORRADOR PARA APROBACIÓN DE NICO — `HOLDOUT A5` AÚN SELLADO**",
        "> Este documento NO abre el holdout ni escribe en `docs/research/HOLDOUT_VENTANAS.jsonl`. La apertura requiere confirmación explícita de Nico y verificar `holdout_ventanas.problemas(...)` antes de ejecutarse.",
        "",
        "## 1. Auditoría de Gobernanza (`docs/research/HOLDOUT_VENTANAS.jsonl`)",
        "- **Registro histórico existente (línea 9):** `{\"tipo\": \"apertura\", \"familia\": \"ZONAS_GAPS\", \"cid\": \"ZGAP-NQ-CANASTA\", \"desde\": 20261001, \"n_fijo\": 530}`.",
        "  - Dicho registro corresponde a una apertura A4 terminal (`>= 2026-10-01`) de `zonas_gaps` M1/canasta antigua, **NO** a la partición intercalada `HOLDOUT A5` (`2018-01..2026-09`).",
        "  - Esta campaña macro `M15` se identifica bajo la clave distinta **`ZONAS_GAPS_M15`** (`cid = ZONAS_GAPS_M15::holdout_a5_20261208`, ventana `2018-01-02 .. 2026-09-30`), manteniendo **`TERMINAL >= 2026-10-01` 100% SELLADO**.",
        "  - Antes de ejecutar la lectura única, deberá verificarse `holdout_ventanas.problemas(\"ZONAS_GAPS_M15\", 20180102, \"ZONAS_GAPS_M15::holdout_a5_20261208\") == []` y `plan_potencia` (`K27`).",
        "",
        "## 2. Reglas Congeladas (`cortes_e0` solo sobre `DESC`, `fric_base / risk <= 0,08`)",
        f"- **Regla Primaria:** `{NOM_FAV}` (`NQ` M15, `zonas_gaps`, celda=`{fav['celda']}`, ejecución=`('FAVOR', 'LIM15', 1.5, 0.5, 0)`).",
        f"  - Evidencia previa (`DESC -> REP`): `DESC n={fav['desc_ok']['n']}` (`{fav['desc_ok']['neto']:+.3f} R`), `REP n={fav['rep_ok']['n']}` (`{fav['rep_ok']['neto']:+.3f} R`, `adv={fav['rep_ok']['adv']:+.3f} R`, `p_ses={fav['rep_ok']['p_ses']:.4f}` [borde `0,05`], `q_BH={fav['q_bh_lote']:.3f}`, `p_null={fav['p_null_rep_ok']:.3f}`).",
        f"- **Regla Secundaria / Par Decorrelacionado:** `{NOM_CON}` (`NQ` M15, celda=`{con_celda}`, ejecución=`('CONTRA', 'LIM15', 1.5, 0.5, 0)`, `DESC n={con_lat_d.get('n', 0)}` `{con_lat_d.get('neto', 0.0):+.3f} R` -> `REP n={con_lat_r.get('n', 0)}` `{con_lat_r.get('neto', 0.0):+.3f} R`, combo 50/50).",
        "",
        "## 3. Reglas de Ejecución, Costos y Sizing Congeladas",
        f"- Instrumento y tick: `NQ` / `MNQ` (`$2,00/pt`), velas causales `M15` con ticks intrabarra M1 (`cargar_ctx_macro(..., tf_min=15)`), `retraso = 0`.",
        f"- Costos (`edgelab.costos`): `base = {camp_nq15['fric_base_pts']:.2f} pts` (`1R >= {camp_nq15['fric_base_pts']/FRIC_MAX_R:.2f} pts`) y `adverso = {camp_nq15['fric_adv_pts']:.2f} pts`.",
        f"- Regla de sizing condicional (`Spearman(stop, R) = {sp_d:+.3f}` en `DESC`, {reg_stop_txt}): reportar `1 MNQ fijo` (`REP=${sz_fijo_rep['sum_usd']:+,.0f}`, `Ret/MDD={sz_fijo_rep['ret_mdd']:.2f}`) y `inv_stop_floor_min1` con piso `<= 0,08 R` a `1R=$200` (`REP=${sz_inv_rep['sum_usd']:+,.0f}`, `Ret/MDD={sz_inv_rep['ret_mdd']:.2f}`).",
        "",
        "## 4. Criterios Cuantitativos de Aprobación en la Lectura Única `HOLDOUT A5`",
        f"- La regla primaria `{NOM_FAV}` **APRUEBA** si y solo si en `HOLDOUT A5` (`2018-01 .. 2026-09`) cumple simultáneamente:",
        "  1. `n >= 200` operaciones válidas (`fric/R <= 0,08`);",
        "  2. `neto_R > +0,05 R` y `adverso_R > 0,0 R`;",
        "  3. `p_ses <= 0,05` (`a5.cluster`) y `p_null <= 0,05` (`B=500` volteos por sesión);",
        "  4. `sesgo_puntos_ok == True` (`PF_R > 1,0` y coherencia entre `R` y puntos).",
        "- Se reportará en la misma lectura el desempeño del combo 50/50 `FAV_LIM + CON_LIM` y la correlación realizada frente a `G3_1ET_MESETA_DECORR`.",
    ]
    pre_path = OUT_DIR / "BORRADOR_PREREGISTRO_ZGAP_M15.md"
    pre_path.write_text("\n".join(prereg), encoding="utf-8")
    print(f"OK -> {md_path} y {pre_path} ({res['tiempo_s']}s)")


if __name__ == "__main__":
    main()
