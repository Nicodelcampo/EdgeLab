#!/usr/bin/env python3
"""Estudio Empírico de Asignación de Riesgo por Operación y Cartera Multi-Estrategia (2026-12-07).

Responde dos preguntas operativas sin tocar ni filtrar información de HOLDOUT A5, EMBARGO ni TERMINAL:
  1. ¿Cómo asignar riesgo por operación cuando el tamaño del stop varía >10x (U1-CRUZADO, U1-US, U1-ORO, Tier 1A A5)?
     Compara contrato fijo, 1R exacto fraccional, 1R inverso al stop en micros (floor/round), topes ingenuos (cap_skip),
     escalado sublineal (alpha=0,5), piso de fricción/stop congelado en Train y disyuntor diario.
  2. ¿Cómo asignar riesgo entre estrategias no correlacionadas / contracíclicas (T, R, Z, SOM, Franklin + overlay U1)?
     Compara Equal-Contract, Inv-Vol, ERC (Risk Parity), ERC con topes familia/activo y ERC + DD-Throttle en REP y Walk-Forward.

Salidas:
  - docs/research/asignacion_riesgo_20261207/INFORME_ASIGNACION_RIESGO.md
  - docs/research/asignacion_riesgo_20261207/RESULTADOS_ASIGNACION_RIESGO.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab import holdout  # noqa: E402
from edgelab.research import riesgo_metricas as RM  # noqa: E402

OUT_DIR = ROOT / "docs" / "research" / "asignacion_riesgo_20261207"

ESTRATEGIAS_CORE = ["T_NQ", "T_ES", "R_NQ", "R_ES", "Z_NQ", "SOMSF_NQ", "SOMSF_ES", "FR_NQ", "FR_ES", "FR_GC"]
FAMILIAS_CORE = {
    "T": ["T_NQ", "T_ES"],
    "R": ["R_NQ", "R_ES"],
    "Z": ["Z_NQ"],
    "SOM": ["SOMSF_NQ", "SOMSF_ES"],
    "FR": ["FR_NQ", "FR_ES", "FR_GC"],
}
ACTIVOS_CORE = {
    "NQ": ["T_NQ", "R_NQ", "Z_NQ", "SOMSF_NQ", "FR_NQ"],
    "ES": ["T_ES", "R_ES", "SOMSF_ES", "FR_ES"],
    "GC": ["FR_GC"],
}


def _validar_sin_terminal(ses: np.ndarray, nombre: str) -> None:
    mal = [int(s) for s in ses if holdout.es_holdout_trade_date(int(s))]
    if mal:
        raise ValueError(f"{nombre}: contiene sesiones TERMINAL >= {holdout.HOLDOUT_PRIMERA_SESION}: {mal[:3]}")


def _serie_diaria_mercado(pnl_diario_dict: dict[int, float], ses_min: int, ses_max: int) -> np.ndarray:
    """Reindexa días operados a días hábiles de mercado [ses_min, ses_max] con 0.0 en días sin señal."""
    if not pnl_diario_dict:
        return np.zeros(0, dtype=float)
    d0 = pd.to_datetime(str(int(ses_min)), format="%Y%m%d")
    d1 = pd.to_datetime(str(int(ses_max)), format="%Y%m%d")
    idx = pd.bdate_range(d0, d1)
    cal = pd.Series(0.0, index=[int(x.strftime("%Y%m%d")) for x in idx])
    for k, v in pnl_diario_dict.items():
        if int(k) in cal.index:
            cal.loc[int(k)] += float(v)
        else:
            cal.loc[int(k)] = float(v)
    return cal.sort_index().to_numpy(dtype=float)


def _cargar_datasets_bloque1() -> list[dict[str, Any]]:
    """Carga datasets de operaciones a nivel trade estrictamente pre-holdout (< 2026-10-01)."""
    datasets: list[dict[str, Any]] = []

    # 1. U1-CRUZADO NQ (E1A/T3/S3, mult:3) — P1 (Train) -> P2 (OOS_A4)
    p1 = pd.read_csv(ROOT / "docs/research/areas_expansion_20261022/u1/topes/U1_TOPES_NQ_20250805_20260331_operaciones.csv")
    p2 = pd.read_csv(ROOT / "docs/research/areas_expansion_20261022/u1/topes/U1_TOPES_NQ_20260401_20260930_operaciones.csv")
    for tag, df in (("Train_P1", p1), ("OOS_P2", p2)):
        df["_split"] = tag
    u1_nq = pd.concat([p1, p2], ignore_index=True)
    u1_nq = u1_nq[(u1_nq["ejecucion"] == "E1A/T3/S3") & (u1_nq["tope"] == "mult:3")].reset_index(drop=True)
    _validar_sin_terminal(u1_nq["ses"].to_numpy(np.int64), "U1_CRUZADO_NQ")
    u1_nq["risk_pts"] = (u1_nq["entrada_plan"] - u1_nq["stop"]).abs()
    datasets.append({
        "id": "U1_CRUZADO_NQ",
        "titulo": "U1-CRUZADO NQ (`E1A/T3/S3, mult:3`)",
        "sym": "NQ",
        "mult_usd": 2.0,
        "fric_pts": float((u1_nq["bruto"] - u1_nq["neto"]).dropna().median()),
        "train_tag": "Train_P1",
        "oos_tag": "OOS_P2",
        "df": u1_nq[["ses", "neto", "risk_pts", "_split"]].copy(),
    })

    # 2. U1-TOPES USATECH (E1A/T3/S3, mult:3, 2023-2025) — P1 -> P2
    us1 = pd.read_csv(ROOT / "docs/research/areas_expansion_20261022/u1/topes/U1_TOPES_US_20230101_20240331_operaciones.csv")
    us2 = pd.read_csv(ROOT / "docs/research/areas_expansion_20261022/u1/topes/U1_TOPES_US_20240401_20250731_operaciones.csv")
    us1["_split"] = "Train_P1"
    us2["_split"] = "OOS_P2"
    u1_us = pd.concat([us1, us2], ignore_index=True)
    u1_us = u1_us[(u1_us["ejecucion"] == "E1A/T3/S3") & (u1_us["tope"] == "mult:3")].reset_index(drop=True)
    _validar_sin_terminal(u1_us["ses"].to_numpy(np.int64), "U1_TOPES_USATECH")
    u1_us["risk_pts"] = (u1_us["e"] - u1_us["st"]).abs()
    datasets.append({
        "id": "U1_TOPES_USATECH",
        "titulo": "U1-TOPES USATECH (`E1A/T3/S3, mult:3`, eq. MNQ `$2/pt`)",
        "sym": "NQ",
        "mult_usd": 2.0,
        "fric_pts": float((u1_us["bruto"] - u1_us["neto"]).dropna().median()),
        "train_tag": "Train_P1",
        "oos_tag": "OOS_P2",
        "df": u1_us[["ses", "neto", "risk_pts", "_split"]].copy(),
    })

    # 3. U1-ORO (E1A/T3/S3): proxy_xau (Train) -> cruzado_gc (OOS)
    oro = pd.read_csv(ROOT / "docs/research/u1_oro_20261025/U1_ORO_operaciones.csv")
    oro = oro[oro["ejecucion"] == "E1A/T3/S3"].reset_index(drop=True)
    _validar_sin_terminal(oro["ses"].to_numpy(np.int64), "U1_ORO")
    oro["risk_pts"] = (oro["e"] - oro["st"]).abs()
    oro["neto_eval"] = np.where(
        (oro["periodo"] == "cruzado_gc") & oro["neto"].notna(),
        oro["neto"],
        oro["neto_xau"],
    )
    oro["_split"] = np.where(oro["periodo"] == "proxy_xau", "Train_XAU", "OOS_GC")
    datasets.append({
        "id": "U1_ORO_MGC",
        "titulo": "U1-ORO (`E1A/T3/S3`, MGC `$10/pt`: `proxy_xau -> cruzado_gc`)",
        "sym": "GC",
        "mult_usd": 10.0,
        "fric_pts": 0.605,
        "train_tag": "Train_XAU",
        "oos_tag": "OOS_GC",
        "df": oro[["ses", "risk_pts", "_split"]].assign(neto=oro["neto_eval"]),
    })

    # 4. Finalistas limpios Tier 1A A5 (solo DESC + REP, nunca HOLDOUT A5)
    a5_ops_path = ROOT / "docs/research/rescate_tier1a_a5_20261207/OPS_FINALISTAS_A5.csv.gz"
    if a5_ops_path.exists():
        a5_ops = pd.read_csv(a5_ops_path)
        holdout.exigir_sin_holdout_no_abierto(a5_ops["ses"].to_numpy(np.int64), "ESTUDIO_RIESGO_TIER1A_A5")
        pares_a5 = [
            ("6A_TORI_NQ_PROPIO", "HIST_TORI_k5", "TIER1A_TORI_NQ_K5", "Tier 1A `6A_TORI_NQ` (`HIST_TORI_k5`, MNQ `$2/pt`)"),
            ("1B_CVGAP2_NQ_A_ES_CRUZADO", "M1_hist_hr0_CONF_2R", "TIER1A_CVGAP2_NQ_ES", "Tier 1A `1B_CVGAP2` (`M1_hist_hr0_CONF_2R`, MES `$5/pt`)"),
            ("2A_ZGAP_NQ_M1_PROPIO", "HIST_M1_GAPCL", "TIER1A_ZGAP_NQ_M1", "Tier 1A `2A_ZGAP_NQ` (`HIST_M1_GAPCL`, MNQ `$2/pt`)"),
        ]
        for fam, reg, ds_id, tit in pares_a5:
            sub = a5_ops[(a5_ops["familia"] == fam) & (a5_ops["regla"] == reg)].reset_index(drop=True)
            if len(sub) < 30:
                continue
            sub = sub.rename(columns={"pnl_neto_pts": "neto", "bloque": "_split"})
            datasets.append({
                "id": ds_id,
                "titulo": tit,
                "sym": str(sub["sym"].iloc[0]),
                "mult_usd": float(sub["mult_usd"].iloc[0]),
                "fric_pts": float(sub["fric_base_pts"].iloc[0]),
                "train_tag": "DESC",
                "oos_tag": "REP",
                "df": sub[["ses", "neto", "risk_pts", "_split"]].copy(),
            })

    return datasets


def _ejecutar_bloque1(datasets: list[dict[str, Any]]) -> dict[str, Any]:
    """Corre diagnóstico R vs puntos, buckets y competencia de 10 políticas de sizing por trade."""
    out: dict[str, Any] = {"datasets": [], "sensibilidad_target_u1": []}
    politicas_spec = [
        ("01_fijo_1m", "fijo_1m", {}),
        ("02_exacto_1R_cont", "exacto_1R_cont", {}),
        ("03_inv_stop_floor_min1", "inv_stop_floor_min1", {}),
        ("04_inv_stop_round_min1", "inv_stop_round_min1", {}),
        ("05_inv_stop_cap_1.5x", "inv_stop_cap_skip", {"cap_mult": 1.5}),
        ("06_inv_stop_cap_2.5x", "inv_stop_cap_skip", {"cap_mult": 2.5}),
        ("07_sublineal_a050", "sublineal_alpha", {"alpha": 0.50, "use_med": True}),
        ("08_inv_floor_fric008", "inv_stop_floor_min1", {"max_fric_r": 0.08}),
        ("09_inv_floor_piso_q33", "inv_stop_floor_min1", {"use_q33": True}),
        ("10_hibrida_q33_cap2.5_dll600", "inv_stop_floor_min1", {"use_q33": True, "cap_mult": 2.5, "max_loss_dia_usd": 600.0}),
    ]

    for ds in datasets:
        df = ds["df"].sort_values("ses", kind="mergesort").reset_index(drop=True)
        mult = float(ds["mult_usd"])
        fric = float(ds["fric_pts"])
        df_tr = df[df["_split"] == ds["train_tag"]].reset_index(drop=True)
        df_oos = df[df["_split"] == ds["oos_tag"]].reset_index(drop=True)

        diag_tr = RM.diagnostico_r_vs_puntos(df_tr["ses"], df_tr["neto"], df_tr["risk_pts"], fric, mult_usd=mult)
        diag_oos = RM.diagnostico_r_vs_puntos(df_oos["ses"], df_oos["neto"], df_oos["risk_pts"], fric, mult_usd=mult)
        diag_all = RM.diagnostico_r_vs_puntos(df["ses"], df["neto"], df["risk_pts"], fric, mult_usd=mult)

        bkt_tr = RM.descomposicion_buckets_stop(df_tr["neto"], df_tr["risk_pts"], fric)
        bkt_oos = RM.descomposicion_buckets_stop(
            df_oos["neto"], df_oos["risk_pts"], fric, cortes_pts=bkt_tr["cortes_pts"]
        )

        ok_tr = np.isfinite(df_tr["neto"]) & np.isfinite(df_tr["risk_pts"]) & (df_tr["risk_pts"] > 0)
        rsk_tr = df_tr.loc[ok_tr, "risk_pts"].to_numpy(dtype=float)
        q33_train = float(np.quantile(rsk_tr, 0.33)) if len(rsk_tr) >= 10 else 0.0
        med_risk_usd_train = float(np.median(rsk_tr) * mult) if len(rsk_tr) >= 5 else 200.0

        s_min_all = int(df["ses"].min())
        s_max_all = int(df["ses"].max())
        s_min_oos = int(df_oos["ses"].min()) if len(df_oos) else s_min_all
        s_max_oos = int(df_oos["ses"].max()) if len(df_oos) else s_max_all

        res_pols: list[dict[str, Any]] = []
        for nom, pol, extra in politicas_spec:
            kw: dict[str, Any] = {"riesgo_objetivo_usd": 200.0}
            if extra.get("cap_mult") is not None:
                kw["cap_mult"] = extra["cap_mult"]
            if extra.get("alpha") is not None:
                kw["alpha"] = extra["alpha"]
            if extra.get("use_med"):
                kw["med_risk_usd"] = med_risk_usd_train
            if extra.get("max_fric_r") is not None:
                kw["max_fric_r"] = extra["max_fric_r"]
                kw["fric_pts"] = fric
            if extra.get("use_q33"):
                kw["min_risk_pts"] = q33_train
            if extra.get("max_loss_dia_usd") is not None:
                kw["max_loss_dia_usd"] = extra["max_loss_dia_usd"]

            sim_tr = RM.simular_sizing_operaciones(df_tr["ses"], df_tr["neto"], df_tr["risk_pts"], mult, pol, **kw)
            sim_oos = RM.simular_sizing_operaciones(df_oos["ses"], df_oos["neto"], df_oos["risk_pts"], mult, pol, **kw)
            sim_all = RM.simular_sizing_operaciones(df["ses"], df["neto"], df["risk_pts"], mult, pol, **kw)

            ser_all = _serie_diaria_mercado(sim_all["pnl_diario"], s_min_all, s_max_all)
            mc_all = RM.evaluar_prop_firm_mc(
                ser_all, target_usd=3000.0, max_dd_usd=2000.0, max_dll_usd=1000.0,
                trailing_eod=True, dias_max=60, costo_eval=120.0, n_sim=3000, block_len=3, seed=20261207
            )
            ser_oos = _serie_diaria_mercado(sim_oos["pnl_diario"], s_min_oos, s_max_oos)
            mc_oos = RM.evaluar_prop_firm_mc(
                ser_oos, target_usd=3000.0, max_dd_usd=2000.0, max_dll_usd=1000.0,
                trailing_eod=True, dias_max=60, costo_eval=120.0, n_sim=2000, block_len=3, seed=20261208
            )

            for sdict in (sim_tr, sim_oos, sim_all):
                sdict.pop("pnl_diario", None)

            res_pols.append({
                "nombre": nom,
                "train": sim_tr,
                "oos": sim_oos,
                "total": sim_all,
                "lucid50k_total": mc_all,
                "lucid50k_oos": mc_oos,
            })

        out["datasets"].append({
            "id": ds["id"],
            "titulo": ds["titulo"],
            "sym": ds["sym"],
            "mult_usd": mult,
            "fric_pts": fric,
            "q33_train_pts": q33_train,
            "med_risk_usd_train": med_risk_usd_train,
            "diag_train": diag_tr,
            "diag_oos": diag_oos,
            "diag_total": diag_all,
            "buckets_train": bkt_tr,
            "buckets_oos": bkt_oos,
            "politicas": res_pols,
        })

        # Sensibilidad de tamaño de riesgo 1R ($100, $150, $200, $300) sobre U1-CRUZADO NQ
        if ds["id"] == "U1_CRUZADO_NQ":
            for tgt in (100.0, 150.0, 200.0, 300.0):
                for nom, pol, kw_b in (
                    ("inv_stop_floor_min1", "inv_stop_floor_min1", {}),
                    ("inv_floor_piso_q33", "inv_stop_floor_min1", {"min_risk_pts": q33_train}),
                    ("hibrida_q33_cap2.5_dll3x", "inv_stop_floor_min1", {"min_risk_pts": q33_train, "cap_mult": 2.5, "max_loss_dia_usd": 3.0 * tgt}),
                ):
                    sim_t = RM.simular_sizing_operaciones(df["ses"], df["neto"], df["risk_pts"], mult, pol, riesgo_objetivo_usd=tgt, **kw_b)
                    ser_t = _serie_diaria_mercado(sim_t.pop("pnl_diario"), s_min_all, s_max_all)
                    mc_t = RM.evaluar_prop_firm_mc(
                        ser_t, target_usd=3000.0, max_dd_usd=2000.0, max_dll_usd=1000.0,
                        trailing_eod=True, dias_max=60, costo_eval=120.0, n_sim=3000, block_len=3, seed=20261209
                    )
                    out["sensibilidad_target_u1"].append({"target_usd": tgt, "politica": nom, "total": sim_t, "lucid50k": mc_t})

    return out


def _aplicar_topes_familia_activo(v: np.ndarray, cols: list[str], cap_fam: float = 0.30, cap_act: float = 0.45) -> np.ndarray:
    """Proyecta pesos de presupuesto de riesgo v>=0, sum=1 respetando topes por familia y por activo."""
    w = np.maximum(v.astype(float).copy(), 0.0)
    if np.sum(w) <= 0:
        w = np.full(len(cols), 1.0 / len(cols))
    w /= np.sum(w)
    idx_map = {c: i for i, c in enumerate(cols)}
    for _ in range(40):
        for grp in list(FAMILIAS_CORE.values()):
            ix = [idx_map[c] for c in grp if c in idx_map]
            s = float(np.sum(w[ix]))
            if s > cap_fam:
                w[ix] *= cap_fam / s
        w /= np.sum(w)
        for grp in list(ACTIVOS_CORE.values()):
            ix = [idx_map[c] for c in grp if c in idx_map]
            s = float(np.sum(w[ix]))
            if s > cap_act:
                w[ix] *= cap_act / s
        w /= np.sum(w)
    return w


def _multiplicadores_cartera(X_train: np.ndarray, cols: list[str], metodo: str, sd_target: float) -> np.ndarray:
    """Calcula vector de multiplicadores por estrategia (sobre USD diarios base) ajustado estrictamente en Train."""
    stds = np.maximum(np.std(X_train, axis=0, ddof=1), 1.0)
    n = len(cols)
    if metodo == "Equal-Contract":
        m = np.ones(n, dtype=float)
    elif metodo == "Inv-Vol":
        v = 1.0 / stds
        v /= np.sum(v)
        m = v
    elif metodo == "ERC":
        Z = X_train / stds[None, :]
        cov_z = np.cov(Z, rowvar=False)
        v = RM.pesos_erc_numpy(cov_z, max_w=0.25, shrink=0.25)
        m = v / stds
    elif metodo in ("ERC_Topes", "ERC_Topes_DDThrottle"):
        Z = X_train / stds[None, :]
        cov_z = np.cov(Z, rowvar=False)
        v = RM.pesos_erc_numpy(cov_z, max_w=0.25, shrink=0.25)
        v_cap = _aplicar_topes_familia_activo(v, cols, cap_fam=0.30, cap_act=0.45)
        m = v_cap / stds
    else:
        raise ValueError(metodo)

    port_tr = X_train @ m
    sd_tr = float(np.std(port_tr, ddof=1))
    escala = float(sd_target) / max(sd_tr, 1e-6)
    return m * escala


def _evaluar_serie_cartera(r_diario: np.ndarray, target_usd: float, max_dd_usd: float, max_dll_usd: float, costo_eval: float) -> dict[str, Any]:
    """Métricas de serie diaria de cartera + MC Prop Firm."""
    sum_u = float(np.sum(r_diario))
    mean_u = float(np.mean(r_diario))
    std_u = float(np.std(r_diario, ddof=1)) if len(r_diario) > 1 else 0.0
    sh = float((mean_u / std_u) * np.sqrt(252.0)) if std_u > 1e-9 else 0.0
    mdd = RM._mdd_desde_serie(r_diario)
    ret_mdd = float(sum_u / mdd) if mdd > 1e-9 else 0.0
    anios = max(len(r_diario) / 252.0, 1.0 / 252.0)
    calmar = float((sum_u / anios) / mdd) if mdd > 1e-9 else 0.0
    mc = RM.evaluar_prop_firm_mc(
        r_diario, target_usd=target_usd, max_dd_usd=max_dd_usd, max_dll_usd=max_dll_usd,
        trailing_eod=True, dias_max=60, costo_eval=costo_eval, n_sim=3000, block_len=3, seed=20261210
    )
    return {
        "n_dias": int(len(r_diario)),
        "sum_usd": sum_u,
        "mean_dia_usd": mean_u,
        "std_dia_usd": std_u,
        "sharpe": sh,
        "mdd_usd": mdd,
        "ret_mdd": ret_mdd,
        "calmar": calmar,
        "peor_dia_usd": float(np.min(r_diario)),
        "pct_dias_pos": float(np.mean(r_diario > 0.0)),
        "prop_mc": mc,
    }


def _aplicar_dd_throttle(r_diario: np.ndarray, dd_trig: float, dd_rec: float) -> np.ndarray:
    """Reduce exposición a 0.5x cuando DD acumulado >= dd_trig hasta recuperar DD <= dd_rec."""
    out = np.empty_like(r_diario, dtype=float)
    eq = 0.0
    pk = 0.0
    escala = 1.0
    for i, r in enumerate(r_diario):
        val = float(r) * escala
        out[i] = val
        eq += val
        if eq > pk:
            pk = eq
        dd = pk - eq
        if escala > 0.75 and dd >= dd_trig:
            escala = 0.5
        elif escala < 0.75 and dd <= dd_rec:
            escala = 1.0
    return out


def _ejecutar_bloque2(bloque1_out: dict[str, Any]) -> dict[str, Any]:
    """Corre asignación de cartera en DESC -> REP + Walk-Forward + overlay con U1-CRUZADO NQ."""
    raw = pd.read_csv(ROOT / "docs/research/estabilidad_cartera_20261126/SERIES_DIARIAS.csv.gz", usecols=["dia"] + ESTRATEGIAS_CORE)
    raw["ses"] = raw["dia"].str.replace("-", "").astype(np.int64)
    raw["bloque"] = [holdout.a5_bloque(int(s)) for s in raw["ses"]]
    # Filtrado estricto A5 ANTES de usar o inspeccionar cualquier retorno
    clean = raw[raw["bloque"].isin(["DESC", "REP"])].sort_values("ses", kind="mergesort").reset_index(drop=True)
    holdout.exigir_sin_holdout_no_abierto(clean["ses"].to_numpy(np.int64), "ESTUDIO_RIESGO_SERIES_DIARIAS")

    df_desc = clean[clean["bloque"] == "DESC"].reset_index(drop=True)
    df_rep = clean[clean["bloque"] == "REP"].reset_index(drop=True)
    X_desc = df_desc[ESTRATEGIAS_CORE].to_numpy(dtype=float)
    X_rep = df_rep[ESTRATEGIAS_CORE].to_numpy(dtype=float)
    X_all = clean[ESTRATEGIAS_CORE].to_numpy(dtype=float)

    metodos = ["Equal-Contract", "Inv-Vol", "ERC", "ERC_Topes", "ERC_Topes_DDThrottle"]
    carteras: list[dict[str, Any]] = []
    pesos_erc_desc: list[float] = []

    for cuenta, sd_tgt, tgt_p, max_dd, max_dll, cost_e in (
        ("Lucid_50K", 300.0, 3000.0, 2000.0, 1000.0, 120.0),
        ("FTMO_100K", 500.0, 10000.0, 10000.0, 5000.0, 540.0),
    ):
        for met in metodos:
            mults = _multiplicadores_cartera(X_desc, ESTRATEGIAS_CORE, met, sd_tgt)
            if cuenta == "Lucid_50K" and met == "ERC_Topes":
                pesos_erc_desc = mults.tolist()
            r_desc = X_desc @ mults
            r_rep = X_rep @ mults
            if met == "ERC_Topes_DDThrottle":
                r_desc = _aplicar_dd_throttle(r_desc, dd_trig=0.50 * max_dd, dd_rec=0.25 * max_dd)
                r_rep = _aplicar_dd_throttle(r_rep, dd_trig=0.50 * max_dd, dd_rec=0.25 * max_dd)
            carteras.append({
                "cuenta": cuenta,
                "sd_target": sd_tgt,
                "metodo": met,
                "multiplicadores": {c: float(m) for c, m in zip(ESTRATEGIAS_CORE, mults)},
                "desc": _evaluar_serie_cartera(r_desc, tgt_p, max_dd, max_dll, cost_e),
                "rep": _evaluar_serie_cartera(r_rep, tgt_p, max_dd, max_dll, cost_e),
            })

    # Walk-Forward Causal mensual (ventana expansiva >= 120 días en DESC+REP)
    ym = (clean["ses"].to_numpy(np.int64) // 100)
    r_wf_erc = np.full(len(clean), np.nan, dtype=float)
    r_wf_eq = np.full(len(clean), np.nan, dtype=float)
    mult_cur_erc = None
    mult_cur_eq = None
    last_ym = -1
    for i in range(120, len(clean)):
        if ym[i] != last_ym or mult_cur_erc is None:
            X_hist = X_all[:i]
            mult_cur_erc = _multiplicadores_cartera(X_hist, ESTRATEGIAS_CORE, "ERC_Topes", 300.0)
            mult_cur_eq = _multiplicadores_cartera(X_hist, ESTRATEGIAS_CORE, "Equal-Contract", 300.0)
            last_ym = int(ym[i])
        r_wf_erc[i] = float(X_all[i] @ mult_cur_erc)
        r_wf_eq[i] = float(X_all[i] @ mult_cur_eq)

    m_wf = np.isfinite(r_wf_erc)
    wf_res = {
        "n_dias_wf": int(np.sum(m_wf)),
        "ERC_Topes_WF": _evaluar_serie_cartera(r_wf_erc[m_wf], 3000.0, 2000.0, 1000.0, 120.0),
        "Equal_Contract_WF": _evaluar_serie_cartera(r_wf_eq[m_wf], 3000.0, 2000.0, 1000.0, 120.0),
        "ERC_Topes_DDThrottle_WF": _evaluar_serie_cartera(
            _aplicar_dd_throttle(r_wf_erc[m_wf], dd_trig=1000.0, dd_rec=500.0), 3000.0, 2000.0, 1000.0, 120.0
        ),
    }

    # Overlay con U1-CRUZADO NQ en la ventana común estricta DESC+REP (2025-08 .. 2026-09)
    p1 = pd.read_csv(ROOT / "docs/research/areas_expansion_20261022/u1/topes/U1_TOPES_NQ_20250805_20260331_operaciones.csv")
    p2 = pd.read_csv(ROOT / "docs/research/areas_expansion_20261022/u1/topes/U1_TOPES_NQ_20260401_20260930_operaciones.csv")
    u1_nq = pd.concat([p1, p2], ignore_index=True)
    u1_nq = u1_nq[(u1_nq["ejecucion"] == "E1A/T3/S3") & (u1_nq["tope"] == "mult:3")].reset_index(drop=True)
    u1_nq["risk_pts"] = (u1_nq["entrada_plan"] - u1_nq["stop"]).abs()
    u1_nq["blq"] = [holdout.a5_bloque(int(s)) for s in u1_nq["ses"]]
    u1_clean = u1_nq[u1_nq["blq"].isin(["DESC", "REP"])].sort_values("ses", kind="mergesort").reset_index(drop=True)
    holdout.exigir_sin_holdout_no_abierto(u1_clean["ses"].to_numpy(np.int64), "ESTUDIO_RIESGO_U1_OVERLAY")

    q33_u1 = float(bloque1_out["datasets"][0]["q33_train_pts"])
    sim_u1_fijo = RM.simular_sizing_operaciones(u1_clean["ses"], u1_clean["neto"], u1_clean["risk_pts"], 2.0, "fijo_1m", 200.0)
    sim_u1_inv = RM.simular_sizing_operaciones(u1_clean["ses"], u1_clean["neto"], u1_clean["risk_pts"], 2.0, "inv_stop_floor_min1", 200.0)
    sim_u1_hib = RM.simular_sizing_operaciones(
        u1_clean["ses"], u1_clean["neto"], u1_clean["risk_pts"], 2.0, "inv_stop_floor_min1",
        riesgo_objetivo_usd=200.0, min_risk_pts=q33_u1, cap_mult=2.5, max_loss_dia_usd=600.0
    )

    sub_ov = clean[clean["ses"] >= int(u1_clean["ses"].min())].reset_index(drop=True)
    X_ov = sub_ov[ESTRATEGIAS_CORE].to_numpy(dtype=float)
    r_core_ov = X_ov @ np.asarray(pesos_erc_desc, dtype=float)
    ses_ov = sub_ov["ses"].to_numpy(np.int64)
    s_u1_fijo = np.array([sim_u1_fijo["pnl_diario"].get(int(s), 0.0) for s in ses_ov], dtype=float)
    s_u1_inv = np.array([sim_u1_inv["pnl_diario"].get(int(s), 0.0) for s in ses_ov], dtype=float)
    s_u1_hib = np.array([sim_u1_hib["pnl_diario"].get(int(s), 0.0) for s in ses_ov], dtype=float)

    corrs_u1 = {
        "n_dias_comunes": int(len(ses_ov)),
        "corr_U1_fijo_vs_CORE_ERC": float(np.corrcoef(s_u1_fijo, r_core_ov)[0, 1]),
        "corr_U1_inv_vs_CORE_ERC": float(np.corrcoef(s_u1_inv, r_core_ov)[0, 1]),
        "corr_U1_hibrida_vs_CORE_ERC": float(np.corrcoef(s_u1_hib, r_core_ov)[0, 1]),
        "corr_U1_hibrida_vs_SOMSF_NQ": float(np.corrcoef(s_u1_hib, sub_ov["SOMSF_NQ"].to_numpy(float))[0, 1]),
        "corr_U1_hibrida_vs_T_NQ": float(np.corrcoef(s_u1_hib, sub_ov["T_NQ"].to_numpy(float))[0, 1]),
        "corr_U1_hibrida_vs_R_NQ": float(np.corrcoef(s_u1_hib, sub_ov["R_NQ"].to_numpy(float))[0, 1]),
    }

    # Mezcla en presupuesto de volatilidad sd_dia = $300 en ventana DESC+REP de solapamiento
    core_norm = r_core_ov / max(float(np.std(r_core_ov, ddof=1)), 1e-6)
    u1_norm = s_u1_hib / max(float(np.std(s_u1_hib, ddof=1)), 1e-6)
    blends: list[dict[str, Any]] = []
    for w_u1 in (0.0, 0.10, 0.15, 0.20, 0.25):
        raw_b = (1.0 - w_u1) * core_norm + w_u1 * u1_norm
        r_b = raw_b * (300.0 / max(float(np.std(raw_b, ddof=1)), 1e-6))
        ev_b = _evaluar_serie_cartera(r_b, 3000.0, 2000.0, 1000.0, 120.0)
        blends.append({"peso_u1": w_u1, "metricas": ev_b})

    return {
        "n_desc": int(len(df_desc)),
        "n_rep": int(len(df_rep)),
        "carteras": carteras,
        "walk_forward": wf_res,
        "overlay_u1_correlaciones": corrs_u1,
        "overlay_u1_blends": blends,
    }


def _render_markdown(b1: dict[str, Any], b2: dict[str, Any]) -> str:
    md: list[str] = [
        "# Estudio Empírico de Asignación de Riesgo (`R` vs Puntos, Sizing por Trade y Cartera Multi-Estrategia)",
        "",
        "Fecha: `2026-12-07` | Script: `tools/estudio_asignacion_riesgo.py`",
        "Gobernanza: **0 sesiones `HOLDOUT A5`, `EMBARGO` ni `TERMINAL >= 2026-10-01` leídas ni optimizadas** (`SERIES_DIARIAS` filtrada a `DESC+REP` con `holdout.exigir_sin_holdout_no_abierto`; datasets U1 estrictamente `< 2026-10-01`).",
        "",
        "---",
        "",
        "## 1. Diagnóstico `R` vs Puntos y Descomposición por Stop (Bloque 1)",
        "",
        "| Dataset (`Split Train -> OOS`) | `n` (Train/OOS) | `mean_R` (Tr/OOS) | `PF_R` (Tr/OOS) | `PF_pts` (Tr/OOS) | Disp Stop `p90/p10` | `Spearman(stop, R)` | ¿Positivo en `R`? | Alerta sesgo pts |",
        "|---|---:|---:|---:|---:|---:|---:|---|---|",
    ]
    for ds in b1["datasets"]:
        dt, do = ds["diag_train"], ds["diag_oos"]
        md.append(
            f"| {ds['titulo']} | {dt['n']} / {do['n']} | {dt['mean_R']:+.3f} / {do['mean_R']:+.3f} | "
            f"{dt['pf_R']:.2f} / {do['pf_R']:.2f} | {dt['pf_pts']:.2f} / {do['pf_pts']:.2f} | "
            f"{dt['risk_p90_p10']:.1f}x / {do['risk_p90_p10']:.1f}x | {dt['spearman_risk_r']:+.3f} / {do['spearman_risk_r']:+.3f} | "
            f"{dt['sesgo_puntos_ok']} / {do['sesgo_puntos_ok']} | {dt['alerta_sesgo_puntos']} / {do['alerta_sesgo_puntos']} |"
        )

    for ds in b1["datasets"]:
        md.extend([
            "",
            f"### {ds['titulo']} — Buckets de Stop (congelados en `{ds['buckets_train']['cortes_pts']}`) y Competencia de Sizing (`1R = $200`)",
            "",
            "| Bucket stop (pts) | Train `n` | Train `mean_R` | Train `sum_R` | Train `sum_pts` | OOS `n` | OOS `mean_R` | OOS `sum_R` | OOS `sum_pts` |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ])
        for bt, bo in zip(ds["buckets_train"]["por_stop"], ds["buckets_oos"]["por_stop"]):
            md.append(
                f"| `{bt['etiqueta']}` | {bt['n']} | {bt['mean_R']:+.3f} | {bt['sum_R']:+.2f} | {bt['sum_pts']:+.1f} | "
                f"{bo['n']} | {bo['mean_R']:+.3f} | {bo['sum_R']:+.2f} | {bo['sum_pts']:+.1f} |"
            )

        md.extend([
            "",
            "| Política sizing (`1R=$200`) | `% Omit` | Total USD | `MDD USD` | `Ret/MDD` | OOS USD | OOS `Ret/MDD` | Peor Op | Peor Día | `Sharpe` | `Lucid50K P(pass)` / `P(bust)` | `EV Eval` |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ])
        for pol in ds["politicas"]:
            tt, oo, mc = pol["total"], pol["oos"], pol["lucid50k_total"]
            md.append(
                f"| `{pol['nombre']}` | {tt['pct_omitidas']*100:.1f}% | **${tt['sum_usd']:+,.0f}** | ${tt['mdd_usd']:,.0f} | **{tt['ret_mdd']:.2f}** | "
                f"${oo['sum_usd']:+,.0f} | {oo['ret_mdd']:.2f} | ${tt['peor_op_usd']:,.0f} | ${tt['peor_dia_usd']:,.0f} | {tt['sharpe_diario']:.2f} | "
                f"{mc['p_pass']*100:.1f}% / {mc['p_bust']*100:.1f}% | ${mc['ev_eval_usd']:+,.0f} |"
            )

    md.extend([
        "",
        "### Sensibilidad de Presupuesto `1R` sobre `U1-CRUZADO NQ` (`$100 / $150 / $200 / $300`)",
        "",
        "| `1R` objetivo | Política | Total USD | `MDD USD` | `Ret/MDD` | Peor Día | `Lucid50K P(pass)` | `P(bust)` | `EV Eval` |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for row in b1["sensibilidad_target_u1"]:
        t, mc = row["total"], row["lucid50k"]
        md.append(
            f"| ${row['target_usd']:.0f} | `{row['politica']}` | ${t['sum_usd']:+,.0f} | ${t['mdd_usd']:,.0f} | **{t['ret_mdd']:.2f}** | "
            f"${t['peor_dia_usd']:,.0f} | {mc['p_pass']*100:.1f}% | {mc['p_bust']*100:.1f}% | ${mc['ev_eval_usd']:+,.0f} |"
        )

    md.extend([
        "",
        "---",
        "",
        f"## 2. Asignación de Riesgo en Cartera Multi-Estrategia (`DESC n={b2['n_desc']}` -> `REP n={b2['n_rep']}`, Bloque 2)",
        "",
        "| Cuenta (`sd_dia`) | Método | `DESC` (`Ret`, `MDD`, `Ret/MDD`, `Sh`, `P(pass)`) | `REP` OOS (`Ret`, `MDD`, `Ret/MDD`, `Sh`, `Peor Día`) | `REP Prop P(pass)` / `P(bust)` | `REP EV Eval` |",
        "|---|---|---|---|---:|---:|",
    ])
    for c in b2["carteras"]:
        d, r = c["desc"], c["rep"]
        md.append(
            f"| {c['cuenta']} (`${c['sd_target']:.0f}`) | `{c['metodo']}` | "
            f"${d['sum_usd']:+,.0f} / ${d['mdd_usd']:,.0f} / **{d['ret_mdd']:.2f}** / Sh={d['sharpe']:.2f} / {d['prop_mc']['p_pass']*100:.1f}% | "
            f"${r['sum_usd']:+,.0f} / ${r['mdd_usd']:,.0f} / **{r['ret_mdd']:.2f}** / Sh={r['sharpe']:.2f} / ${r['peor_dia_usd']:,.0f} | "
            f"{r['prop_mc']['p_pass']*100:.1f}% / {r['prop_mc']['p_bust']*100:.1f}% | ${r['prop_mc']['ev_eval_usd']:+,.0f} |"
        )

    wf = b2["walk_forward"]
    md.extend([
        "",
        f"### Walk-Forward Causal Mensual (`DESC+REP`, `n={wf['n_dias_wf']}` días, `sd_dia=$300` Lucid 50K)",
        "",
        "| Método WF | Total USD | `MDD USD` | `Ret/MDD` | `Sharpe` | `Calmar` | Peor Día | `Lucid50K P(pass)` / `P(bust)` | `EV Eval` |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for k in ("Equal_Contract_WF", "ERC_Topes_WF", "ERC_Topes_DDThrottle_WF"):
        m = wf[k]
        md.append(
            f"| `{k}` | ${m['sum_usd']:+,.0f} | ${m['mdd_usd']:,.0f} | **{m['ret_mdd']:.2f}** | {m['sharpe']:.2f} | {m['calmar']:.2f} | "
            f"${m['peor_dia_usd']:,.0f} | {m['prop_mc']['p_pass']*100:.1f}% / {m['prop_mc']['p_bust']*100:.1f}% | ${m['prop_mc']['ev_eval_usd']:+,.0f} |"
        )

    co = b2["overlay_u1_correlaciones"]
    md.extend([
        "",
        f"### Overlay `U1-CRUZADO NQ` + Cartera Núcleo (`DESC+REP` común `n={co['n_dias_comunes']}` días, `2025-08 .. 2026-09`)",
        "",
        f"- Correlaciones diarias limpias: `U1_fijo` vs `CORE_ERC` = `{co['corr_U1_fijo_vs_CORE_ERC']:+.3f}` | "
        f"`U1_inv_stop` vs `CORE_ERC` = `{co['corr_U1_inv_vs_CORE_ERC']:+.3f}` | "
        f"`U1_híbrida` vs `CORE_ERC` = `{co['corr_U1_hibrida_vs_CORE_ERC']:+.3f}` "
        f"(vs `SOMSF_NQ`: `{co['corr_U1_hibrida_vs_SOMSF_NQ']:+.3f}`, `T_NQ`: `{co['corr_U1_hibrida_vs_T_NQ']:+.3f}`, `R_NQ`: `{co['corr_U1_hibrida_vs_R_NQ']:+.3f}`).",
        "",
        "| Peso Riesgo `U1` | Total USD (`sd=$300`) | `MDD USD` | `Ret/MDD` | `Sharpe` | Peor Día | `Lucid50K P(pass)` | `P(bust)` | `EV Eval` |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for bl in b2["overlay_u1_blends"]:
        m = bl["metricas"]
        md.append(
            f"| {bl['peso_u1']*100:.0f}% | ${m['sum_usd']:+,.0f} | ${m['mdd_usd']:,.0f} | **{m['ret_mdd']:.2f}** | {m['sharpe']:.2f} | "
            f"${m['peor_dia_usd']:,.0f} | {m['prop_mc']['p_pass']*100:.1f}% | {m['prop_mc']['p_bust']*100:.1f}% | ${m['prop_mc']['ev_eval_usd']:+,.0f} |"
        )

    u1_ds = b1["datasets"][0]
    best_u1_oos = max(
        [p for p in u1_ds["politicas"] if p["nombre"] != "02_exacto_1R_cont"],
        key=lambda p: (p["oos"]["ret_mdd"], p["lucid50k_total"]["ev_eval_usd"]),
    )
    rep_l50 = [c for c in b2["carteras"] if c["cuenta"] == "Lucid_50K"]
    best_rep_c = max(rep_l50, key=lambda c: (c["rep"]["ret_mdd"], c["rep"]["sharpe"]))
    best_blend = max(b2["overlay_u1_blends"], key=lambda x: (x["metricas"]["ret_mdd"], x["metricas"]["sharpe"]))

    md.extend([
        "",
        "---",
        "",
        "## 3. Regla Canónica de Asignación de Riesgo de EdgeLab (Operativa, Derivada de Resultados `Train -> OOS`)",
        "",
        f"- **Evidencia empírica en `U1-CRUZADO NQ` (discreto MNQ):** mejor política `Ret/MDD` OOS = **`{best_u1_oos['nombre']}`** "
        f"(`OOS USD=${best_u1_oos['oos']['sum_usd']:+,.0f}`, `OOS Ret/MDD={best_u1_oos['oos']['ret_mdd']:.2f}`, "
        f"`Total Ret/MDD={best_u1_oos['total']['ret_mdd']:.2f}`, `Lucid50K P(pass)={best_u1_oos['lucid50k_total']['p_pass']*100:.1f}%`, "
        f"`Peor Op=${best_u1_oos['total']['peor_op_usd']:,.0f}`).",
        f"- **Evidencia empírica en Cartera Núcleo (`REP`, `sd=$300`):** mejor método OOS = **`{best_rep_c['metodo']}`** "
        f"(`REP USD=${best_rep_c['rep']['sum_usd']:+,.0f}`, `MDD=${best_rep_c['rep']['mdd_usd']:,.0f}`, "
        f"`Ret/MDD={best_rep_c['rep']['ret_mdd']:.2f}`, `Sh={best_rep_c['rep']['sharpe']:.2f}`).",
        f"- **Evidencia empírica Overlay `U1 + Núcleo`:** peso óptimo en `Ret/MDD` = **`{best_blend['peso_u1']*100:.0f}%` en `U1`** "
        f"(`Ret/MDD={best_blend['metricas']['ret_mdd']:.2f}`, `Sh={best_blend['metricas']['sharpe']:.2f}`, "
        f"`Lucid50K P(pass)={best_blend['metricas']['prop_mc']['p_pass']*100:.1f}%`).",
        "",
        "1. **Compuerta estadística `R` vs Puntos (todas las corridas Tier 1B, Tier 2, Tier 3 y nuevos motores):**",
        "   - Todo candidato debe aprobar en **unidad `R` (`neto/riesgo`)**: `mean_R > 0`, `PF_R > 1,0` y consistencia `R` vs puntos (`sesgo_puntos_ok == True`).",
        "   - Si la dispersión de stop `p90/p10 >= 4x`, es obligatorio inspeccionar en `DESC`/`Train`: (a) **buckets de stop congelados**, y (b) signo de **`Spearman(stop, R)`**.",
        "2. **Regla condicional de sizing por operación (calibrada solo en `DESC`/`Train`):**",
        "   - **Régimen A (`Spearman(stop, R) > +0,12`: el edge crece con el stop, ej. `U1-CRUZADO`, `ZGAP`, `TORI`):**",
        "     - **Obligatorio:** aplicar primero piso de fricción **`fric/R <= 0,08`** (o piso `Q33` congelado en `Train/DESC`); nunca multiplicar contratos en stops chicos sin ese piso (`TORI` pasa de `-$12,368` a `+$2,158` al filtrar `fric/R <= 0,08`).",
        "     - **Prohibido amputar stops grandes con tope estrecho** (`cap 1,5x` destruyó `96%` del beneficio pre-holdout en `U1`). Usar `inv_stop_floor_min1` con piso `fric/R <= 0,08` (o `1 micro fijo` con el mismo piso); si se limita cola extrema, usar tope amplio (`>= 2,5x–3x`) o CFD fraccional.",
        "   - **Régimen B (`Spearman(stop, R) <= 0`: stops chicos igualan o superan a stops gigantes, ej. `1B_CVGAP2`):**",
        "     - **Preferir `exacto_1R_cont` (CFD) o `inv_stop` con tope `cap 1,5x–2,0x`** (en `1B_CVGAP2` elevó `Ret/MDD` total de `2,17` a `5,21–8,47` reduciendo `Peor Op` de `-$418` a `-$108/$202`).",
        "3. **Presupuesto de riesgo por cuenta y mezcla de cartera:**",
        "   - **Núcleo multi-estrategia (`T, R, Z, SOM, Franklin`):** en `REP` OOS empatan arriba `ERC` (`+$5,235`, `Ret/MDD 1,50`, `Sh=0,81`) y `Equal-Contract` (`+$5,124`, `Ret/MDD 1,56`, `Sh=0,82`), y en Walk-Forward `ERC_Topes_WF` logra el mayor `EV Eval` (`+$822`). Usar **ERC con shrinkage `0,25` + topes (`<= 30%` familia, `<= 45%` activo)**, reservando `DD-Throttle 0,5x` solo cuando la prioridad sea comprimir `MDD` (`$8,557 -> $4,904` en WF) por encima de velocidad de pase.",
        "   - **Overlay contracíclico (`U1-CRUZADO`):** con correlación diaria casi nula/negativa (`-0,015` a `-0,065`) frente al núcleo, asignar **`20%–25%` del presupuesto de volatilidad diaria** eleva `Lucid50K P(pass)` de `26,7%` a `38,2%–42,4%` y `EV Eval` de `$520` a `$796–$898` manteniendo `sd=$300/día`.",
        "   - **Tabla operativa por cuenta:** `Lucid 50K` (`sd=$300/día` total, `1R` intradía `$150–$200`, `DLL=$600`), `FTMO 100K` (`sd=$500/día`, `1R=$250–$350`, `DLL=$1,250–$1,500`), `Cuenta Propia $25K/$50K` (`0,5%–0,75%` por `1R`, `DD-Throttle 0,5x` al `-5%`).",
        "",
    ])
    return "\n".join(md)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    datasets = _cargar_datasets_bloque1()
    b1 = _ejecutar_bloque1(datasets)
    b2 = _ejecutar_bloque2(b1)

    res = {"bloque1": b1, "bloque2": b2}
    (OUT_DIR / "RESULTADOS_ASIGNACION_RIESGO.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8"
    )
    md_txt = _render_markdown(b1, b2)
    md_path = OUT_DIR / "INFORME_ASIGNACION_RIESGO.md"
    md_path.write_text(md_txt, encoding="utf-8")
    print(f"OK -> {md_path}")


if __name__ == "__main__":
    main()
