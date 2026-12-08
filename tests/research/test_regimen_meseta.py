"""Tests unitarios para `edgelab/research/regimen_meseta.py` y mejora del generador."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from edgelab.research import motor_regimen_2etapas as MR
from edgelab.research import regimen_meseta as RG

_SIN_VIX = pytest.mark.skipif(
    not (RG.DATA_M1_DEF / "cboe_volatility_daily.parquet").exists(),
    reason="Parquets CBOE/eventos locales ausentes en CI",
)


@_SIN_VIX
def test_cargar_tabla_regimenes_causales_real():
    tab = RG.cargar_tabla_regimenes_causales()
    assert len(tab) > 4000
    assert {"vol_reg_ES", "vol_reg_NQ", "vol_reg_GC", "estres_reg", "tasas_reg", "evento_reg"}.issubset(tab.columns)
    assert int((tab["vol_reg_NQ"] != "VOL_NA").sum()) > 3000


@_SIN_VIX
def test_analizar_regimenes_detecta_vol_alta_y_mejora_rep():
    tab = RG.cargar_tabla_regimenes_causales()
    sub = tab.loc[(tab.index >= 20200102) & (tab.index <= 20250930)].copy()
    ses = sub.index.to_numpy(dtype=np.int64)
    es_alta = sub["vol_reg_NQ"].to_numpy() == "VOL_ALTA"
    rng = np.random.default_rng(7)
    r = np.where(es_alta, 0.35 + rng.normal(0.0, 0.4, len(ses)), -0.25 + rng.normal(0.0, 0.4, len(ses)))

    mitad = len(ses) // 2
    out = RG.analizar_regimenes_estrategia(ses[:mitad], r[:mitad], ses[mitad:], r[mitad:], "NQ", tab, min_n_bucket=25)
    assert out["perfil"] == "REGIMEN_VOL_ALTA"
    assert out["filtro_eje"] == "vol_reg"
    assert out["rep_con_filtro"]["mean_R"] > out["base_rep"]["mean_R"]


def test_gestor_eprocess_recorta_mdd_en_deterioro():
    ses = np.array([20240102 + i for i in range(60)], dtype=np.int64)
    # 20 días buenos, luego 40 días de deterioro estructural severo (-0.6R)
    r = np.array([0.5] * 20 + [-0.6] * 40, dtype=float)
    g = RG.gestor_eprocess_regimen(ses, r, lam=0.40, umb_apagado=0.30, umb_encendido=1.60, escala_sonda=0.25)
    assert g["estado_final"] == "SONDA"
    assert g["gestionada"]["mdd_R"] < g["base"]["mdd_R"] * 0.65
    assert g["gestionada"]["sum_R"] > g["base"]["sum_R"]


def test_pares_meseta_decorrelacionados_distingue_clon_de_ortogonal():
    rng = np.random.default_rng(19)
    n_d, n_r = 250, 120
    a_d = rng.normal(0.25, 1.0, n_d)
    clon_d = 0.96 * a_d + rng.normal(0.0, 0.08, n_d)
    ort_d = rng.normal(0.25, 1.0, n_d)

    a_r = rng.normal(0.25, 1.0, n_r)
    clon_r = 0.96 * a_r + rng.normal(0.0, 0.08, n_r)
    ort_r = rng.normal(0.25, 1.0, n_r)

    df_d = pd.DataFrame({"V_A": a_d, "V_CLON": clon_d, "V_ORT": ort_d})
    df_r = pd.DataFrame({"V_A": a_r, "V_CLON": clon_r, "V_ORT": ort_r})
    meta = {
        "V_A": {"familia": "CVGAP", "instrumento": "NQ"},
        "V_CLON": {"familia": "CVGAP", "instrumento": "NQ"},
        "V_ORT": {"familia": "CVGAP", "instrumento": "NQ"},
    }
    pares = RG.buscar_pares_meseta_decorrelacionados(df_d, df_r, meta, corr_max=0.45, overlap_max=1.0, min_dias_desc=20, min_t_desc=1.0)
    nombres = {(p["var_a"], p["var_b"]) for p in pares}
    assert ("V_A", "V_ORT") in nombres
    assert ("V_A", "V_CLON") not in nombres


def test_motor_2etapas_max_corr_rechaza_clon():
    rng = np.random.default_rng(31)
    d = 220
    fechas = np.array([20220103 + i for i in range(d)], dtype=np.int64)
    # Hacer fechas crecientes simples válidas (enteros crecientes)
    base = rng.normal(0.55, 1.0, d)
    clon = base + rng.normal(0.0, 0.03, d)
    ort = rng.normal(0.22, 1.0, d)
    R = np.column_stack([base, clon, ort])
    C = np.ones((d, 3), dtype=np.float32)
    u = MR.UniversoDiario(
        fechas=fechas, R=R, C=C,
        nombres=["BASE", "CLON", "ORT"],
        familias=["FAM", "FAM", "FAM"],
        instrumentos=["NQ", "NQ", "NQ"],
        vecinos=[[1, 2], [0, 2], [0, 1]],
    )
    e1_sin = MR.seleccionar_etapa1(u, 0, d, k_top=2, max_por_grupo=2, min_meseta=0.5, max_corr_mismo_grupo=None)
    e1_con = MR.seleccionar_etapa1(u, 0, d, k_top=2, max_por_grupo=2, min_meseta=0.5, max_corr_mismo_grupo=0.45)
    assert len(e1_sin["indices"]) == 2
    assert set(e1_sin["indices"]) == {0, 1}
    assert len(e1_con["indices"]) == 2
    assert 2 in e1_con["indices"]
    assert len({0, 1}.intersection(e1_con["indices"])) == 1
