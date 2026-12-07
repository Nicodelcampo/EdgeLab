"""Simulador Unificado de EdgeLab en el Pasado + Prop Firms (`SIMULADOR_UNIFICADO_EDGELAB_PROP`).

Unifica en un unico motor causal historico (`2011-2026-09 DESC+REP`, `HOLDOUT A5` y `>= 2026-10-01`
estrictamente sellados en `NaN`) todas las fuentes reales vigentes de EdgeLab:
  - Patas base congeladas (`Carril2_Sell16`, `Global_VolComp_M1DK`, `RP_Canasta_InvVol`, `CME_Div10`)
  - Familias de la Fabrica de Primas Ortogonales V1, V2, V3 y V4 diarias/activas (`1x` y `2x` costos)
  - Clasificador causal de confianza `C1..C4` (`edgelab/metasimu/confianza_v3.py`) con penalizacion DSR
  - Construccion walk-forward anual (`2015..2026`) de carteras anidadas (`UNIF_SOLO_C1`,
    `UNIF_ESCALONADA_C1_C2`, `UNIF_COMPLETA_C1_C2_C3`, `UNIF_CONTROL_C4`) con tope `<= 25%`,
    filtro `|corr_norm| <= 0.30` y tope de riesgo activo para estrategias esparsas (`< 25%` dias)
  - Calibracion de retencion empirica OOS (`Pasado <-> Presente`) y recomendacion de riesgo diario `B*`
    bajo mezcla bayesiana de incertidumbre (`25% Nulo + 45% Pesimista 0.5x + 30% Base 1.0x`).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.fabrica_primas_prop import corr_cola_izquierda_5pct  # noqa: E402
from edgelab.metasimu.confianza_v3 import (  # noqa: E402
    PESOS_BASE,
    calcular_neff,
    clasificar_banda,
    dsr_ajuste_t,
)

ORIGENES_SIM: tuple[int, ...] = tuple(range(2015, 2027))
PATAS_ANCHOR: frozenset[str] = frozenset({"Carril2_Sell16"})


def _sh_y_t(arr: np.ndarray) -> tuple[float, float]:
    n = len(arr)
    if n < 20:
        return 0.0, 0.0
    sd = float(np.std(arr, ddof=1))
    if sd <= 1e-12:
        return 0.0, 0.0
    mu = float(np.mean(arr))
    return (mu / sd) * math.sqrt(252.0), mu / (sd / math.sqrt(n))


def evaluar_banda_causal_is(
    s_1x_is: pd.Series,
    s_2x_is: pd.Series,
    anchor_is: pd.Series,
    nombre: str,
    m_pruebas: int = 10,
    max_corr_norm: float = 0.30,
    max_corr_cola: float = 0.25,
) -> dict[str, Any]:
    """Clasifica una estrategia en C1..C4 usando exclusivamente datos IS (< origen)."""
    a1 = s_1x_is.dropna()
    if len(a1) < 160:
        return {
            "banda": "C4",
            "t_is": 0.0,
            "t_dsr": 0.0,
            "sh_is": 0.0,
            "sh_2x_is": 0.0,
            "ret_2x": 0.0,
            "pct_anios_pos": 0.0,
            "pct_dias_activos": 0.0,
            "corr_norm": 0.0,
            "corr_cola": 0.0,
            "sd_is": 0.0,
            "pasa_ortogonal": False,
        }

    a2 = s_2x_is.reindex(a1.index).fillna(0.0)
    arr1 = a1.to_numpy(dtype=np.float64)
    arr2 = a2.to_numpy(dtype=np.float64)
    sh1, t1 = _sh_y_t(arr1)
    sh2, _ = _sh_y_t(arr2)
    sd1 = float(np.std(arr1, ddof=1))

    rec = arr1[-min(len(arr1), 504):]
    _, t_rec = _sh_y_t(rec)

    ret_2x = (sh2 / sh1) if sh1 > 1e-6 else 0.0
    anios = a1.groupby(a1.index.year).sum()
    pct_anios = float((anios > 0.0).mean()) if len(anios) else 0.0
    pct_act = float((np.abs(arr1) > 1e-12).mean()) * 100.0

    al = pd.concat([a1, anchor_is], axis=1).dropna()
    c_norm = float(al.iloc[:, 0].corr(al.iloc[:, 1])) if len(al) >= 30 and float(al.iloc[:, 0].std()) > 0 else 0.0
    c_cola = float(corr_cola_izquierda_5pct(a1, anchor_is))

    is_anchor = nombre in PATAS_ANCHOR
    pasa_ort = True if is_anchor else (abs(c_norm) <= max_corr_norm and abs(c_cola) <= max_corr_cola)

    t_dsr = dsr_ajuste_t(t1, m_pruebas=m_pruebas)
    banda = clasificar_banda(
        t_is=t1,
        t_reciente=t_rec,
        retencion_2x=ret_2x,
        pct_anios_pos=pct_anios,
        multiasset_pass_rate=0.50,
        n_assets_rule=1,
        fric_r=0.02,
    )
    if not pasa_ort or sh2 <= 0.0:
        banda = "C4"

    return {
        "banda": banda,
        "t_is": round(t1, 3),
        "t_dsr": round(t_dsr, 3),
        "sh_is": round(sh1, 3),
        "sh_2x_is": round(sh2, 3),
        "ret_2x": round(ret_2x, 3),
        "pct_anios_pos": round(pct_anios, 3),
        "pct_dias_activos": round(pct_act, 1),
        "corr_norm": round(c_norm, 4),
        "corr_cola": round(c_cola, 4),
        "sd_is": sd1,
        "pasa_ortogonal": pasa_ort,
    }


def _armar_pesos_bandas(
    evals: dict[str, dict[str, Any]],
    bandas_permitidas: tuple[str, ...],
    tope_peso: float = 0.25,
    umbral_esparsa_pct: float = 25.0,
) -> dict[str, float]:
    """Asigna pesos causales por banda C1..C3 con tope <= 25% y freno 0.5x en estrategias esparsas."""
    raw: dict[str, float] = {}
    for col, ev in evals.items():
        b = ev["banda"]
        if b not in bandas_permitidas:
            continue
        w_b = PESOS_BASE.get(b, 0.0) if b != "C4" else 1.0
        if w_b <= 0.0:
            continue
        if ev["pct_dias_activos"] < umbral_esparsa_pct:
            w_b *= 0.50
        raw[col] = w_b

    if not raw:
        return {}
    tot = sum(raw.values())
    w = {c: min(tope_peso, v / tot) for c, v in raw.items()}
    s_w = sum(w.values())
    return {c: v / s_w for c, v in w.items()} if s_w > 1e-12 else {}


def correr_maquina_unificada(
    df_1x: pd.DataFrame,
    df_2x: pd.DataFrame,
    blq: pd.Series,
    anchor_col: str = "Carril2_Sell16",
    origenes: tuple[int, ...] = ORIGENES_SIM,
    tope_peso: float = 0.25,
) -> dict[str, Any]:
    """Corre la maquina del tiempo unificada (2015..2026) estrictamente sobre filas DESC+REP."""
    mask_dr = blq.isin(["DESC", "REP"])
    idx = df_1x.index
    anchor_full = df_1x[anchor_col] if anchor_col in df_1x.columns else pd.Series(0.0, index=idx)
    m_pruebas = max(len(df_1x.columns), 1)

    esquemas = {
        "UNIF_SOLO_C1": ("C1",),
        "UNIF_ESCALONADA_C1_C2": ("C1", "C2"),
        "UNIF_COMPLETA_C1_C2_C3": ("C1", "C2", "C3"),
        "UNIF_CONTROL_C4": ("C4",),
    }
    series_1x = {k: pd.Series(np.nan, index=idx, dtype=np.float64) for k in esquemas}
    series_2x = {k: pd.Series(np.nan, index=idx, dtype=np.float64) for k in esquemas}
    neff_por_anio: dict[str, list[float]] = {k: [] for k in esquemas}

    retencion_registros: list[dict[str, Any]] = []
    historial_origenes: dict[int, dict[str, Any]] = {}

    for y in origenes:
        t_cut = pd.Timestamp(f"{y}-01-01")
        m_is = mask_dr & (idx < t_cut)
        m_oos = mask_dr & (idx.year == y)
        if not m_oos.any() or int(m_is.sum()) < 200:
            continue

        evals: dict[str, dict[str, Any]] = {}
        anchor_is = anchor_full.loc[m_is]
        for col in df_1x.columns:
            ev = evaluar_banda_causal_is(
                df_1x.loc[m_is, col],
                df_2x.loc[m_is, col],
                anchor_is,
                nombre=col,
                m_pruebas=m_pruebas,
            )
            evals[col] = ev

            s_oos = df_1x.loc[m_oos, col].dropna()
            if len(s_oos) >= 40 and ev["sd_is"] > 1e-12:
                sh_oos, _ = _sh_y_t(s_oos.to_numpy(dtype=np.float64))
                retencion_registros.append({
                    "anio": int(y),
                    "estrategia": col,
                    "banda": ev["banda"],
                    "sh_is": ev["sh_is"],
                    "sh_oos": round(sh_oos, 3),
                    "retencion": round(sh_oos / ev["sh_is"], 3) if ev["sh_is"] > 0.15 else np.nan,
                })

        pesos_y: dict[str, dict[str, float]] = {}
        for esq, bandas in esquemas.items():
            wmap = _armar_pesos_bandas(evals, bandas, tope_peso=tope_peso)
            pesos_y[esq] = {c: round(v, 4) for c, v in wmap.items()}
            if not wmap:
                continue
            cols = list(wmap.keys())
            sub1 = df_1x.loc[m_oos, cols].fillna(0.0)
            sub2 = df_2x.loc[m_oos, cols].fillna(0.0)
            p1 = pd.Series(0.0, index=sub1.index, dtype=np.float64)
            p2 = pd.Series(0.0, index=sub2.index, dtype=np.float64)
            for c, w in wmap.items():
                sd_c = max(float(evals[c]["sd_is"]), 1e-12)
                p1 = p1 + w * (sub1[c] / sd_c)
                p2 = p2 + w * (sub2[c] / sd_c)
            series_1x[esq].loc[m_oos] = p1
            series_2x[esq].loc[m_oos] = p2

            mat_is = df_1x.loc[m_is, cols].dropna(how="any").to_numpy(dtype=np.float64)
            w_arr = np.array([wmap[c] for c in cols], dtype=np.float64)
            neff_por_anio[esq].append(float(calcular_neff(mat_is, weights=w_arr)) if len(mat_is) >= 30 else float(len(cols)))

        historial_origenes[int(y)] = {
            "bandas": {c: evals[c]["banda"] for c in evals},
            "pesos": pesos_y,
        }

    eval_presente: dict[str, dict[str, Any]] = {}
    anchor_all = anchor_full.loc[mask_dr]
    for col in df_1x.columns:
        eval_presente[col] = evaluar_banda_causal_is(
            df_1x.loc[mask_dr, col],
            df_2x.loc[mask_dr, col],
            anchor_all,
            nombre=col,
            m_pruebas=m_pruebas,
        )

    df_ret = pd.DataFrame(retencion_registros)
    retencion_por_banda: dict[str, dict[str, Any]] = {}
    for b in ("C1", "C2", "C3", "C4"):
        sub = df_ret[df_ret["banda"] == b] if len(df_ret) else pd.DataFrame()
        if not len(sub):
            retencion_por_banda[b] = {"n": 0, "sh_is_med": 0.0, "sh_oos_med": 0.0, "retencion_med": 0.0, "pct_oos_pos": 0.0}
        else:
            valid_ret = sub["retencion"].dropna()
            retencion_por_banda[b] = {
                "n": int(len(sub)),
                "sh_is_med": round(float(sub["sh_is"].median()), 3),
                "sh_oos_med": round(float(sub["sh_oos"].median()), 3),
                "retencion_med": round(float(valid_ret.median()), 3) if len(valid_ret) else 0.0,
                "pct_oos_pos": round(float((sub["sh_oos"] > 0.0).mean()) * 100.0, 1),
            }

    return {
        "series_1x": series_1x,
        "series_2x": series_2x,
        "neff_medio": {k: round(float(np.mean(v)), 2) if v else 0.0 for k, v in neff_por_anio.items()},
        "retencion_por_banda": retencion_por_banda,
        "eval_presente": eval_presente,
        "pesos_presente_c1_c2": _armar_pesos_bandas(eval_presente, ("C1", "C2"), tope_peso=tope_peso),
        "pesos_presente_c1_c2_c3": _armar_pesos_bandas(eval_presente, ("C1", "C2", "C3"), tope_peso=tope_peso),
        "historial_origenes": historial_origenes,
    }


def recomendar_politica_riesgo_prop(
    props_por_escenario: dict[str, dict[str, Any]],
    pesos_bayes: tuple[float, float, float] = (0.25, 0.45, 0.30),
    max_q_dll_ftmo: float = 0.35,
) -> dict[str, Any]:
    """Elige riesgo diario optimo B* maximizando EV/mes bayesiano sujeto a EV_pesimista>0 y Q_DLL<=tope."""
    w_nulo, w_pes, w_base = pesos_bayes
    ftmo_base = props_por_escenario["Base_10x"]["ftmo_100k"]
    ftmo_pes = props_por_escenario["Pesimista_05x"]["ftmo_100k"]
    ftmo_nul = props_por_escenario["Nulo_00x"]["ftmo_100k"]

    ftmo_tabla = {}
    mejor_ftmo = None
    for k in ftmo_base:
        ev_b = float(ftmo_base[k]["ev_mes"])
        ev_p = float(ftmo_pes[k]["ev_mes"])
        ev_n = float(ftmo_nul[k]["ev_mes"])
        ev_mix = w_nulo * ev_n + w_pes * ev_p + w_base * ev_b
        q_dll = float(ftmo_base[k]["q_dll"])
        pasa = (ev_p > 0.0) and (q_dll <= max_q_dll_ftmo)
        row = {
            "ev_bayes_mes": round(ev_mix, 1),
            "ev_base_mes": round(ev_b, 1),
            "ev_pes05_mes": round(ev_p, 1),
            "ev_nulo_mes": round(ev_n, 1),
            "q_dll_base": round(q_dll, 3),
            "p_cobro_base": round(float(ftmo_base[k]["p_cobro"]), 3),
            "pasa_guardas": pasa,
        }
        ftmo_tabla[k] = row
        if pasa and (mejor_ftmo is None or ev_mix > ftmo_tabla[mejor_ftmo]["ev_bayes_mes"]):
            mejor_ftmo = k

    lucid_tabla: dict[str, dict[str, Any]] = {}
    mejor_lucid: dict[str, str | None] = {}
    for cta in ("50K", "150K"):
        lb = props_por_escenario["Base_10x"]["lucid"][cta]
        lp = props_por_escenario["Pesimista_05x"]["lucid"][cta]
        ln = props_por_escenario["Nulo_00x"]["lucid"][cta]
        lucid_tabla[cta] = {}
        best_k = None
        for k in lb:
            ev_b = float(lb[k]["ev_por_mes"])
            ev_p = float(lp[k]["ev_por_mes"])
            ev_n = float(ln[k]["ev_por_mes"])
            ev_mix = w_nulo * ev_n + w_pes * ev_p + w_base * ev_b
            pasa = ev_p > 0.0
            lucid_tabla[cta][k] = {
                "ev_bayes_mes": round(ev_mix, 1),
                "ev_base_mes": round(ev_b, 1),
                "ev_pes05_mes": round(ev_p, 1),
                "ev_nulo_mes": round(ev_n, 1),
                "p_ganar_base": round(float(lb[k]["p_ganar"]), 3),
                "pasa_guardas": pasa,
            }
            if pasa and (best_k is None or ev_mix > lucid_tabla[cta][best_k]["ev_bayes_mes"]):
                best_k = k
        mejor_lucid[cta] = best_k

    return {
        "pesos_bayes": {"Nulo_00x": w_nulo, "Pesimista_05x": w_pes, "Base_10x": w_base},
        "ftmo_100k": {"recomendado": mejor_ftmo, "tabla": ftmo_tabla},
        "lucid": {"recomendado": mejor_lucid, "tabla": lucid_tabla},
    }
