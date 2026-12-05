"""Tests unitarios del Validador Histórico de Procesos (`edgelab/metasimu/validador_proceso.py`)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from edgelab.metasimu import validador_proceso as VP


def test_cargar_matriz_desde_ops_bloquea_terminal_y_holdout(tmp_path):
    p = tmp_path / "ops.csv.gz"
    df = pd.DataFrame({
        "estrategia": ["E1", "E1", "E1"],
        "nulo": [False, False, False],
        "semilla": [0, 0, 0],
        "familia": ["F01", "F01", "F01"],
        "instrumento": ["NQ", "NQ", "NQ"],
        "arquetipo": ["NOCHE", "NOCHE", "NOCHE"],
        "estado": ["nueva", "nueva", "nueva"],
        "salida": ["2020-01-03", "2020-02-03", "2026-10-05"],
        "dia": ["2020-01-03", "2020-02-03", "2026-10-05"],
        "bruto": [10.0, 12.0, 5.0],
        "neto": [8.0, 10.0, 3.0],
        "bloque": ["DESC", "HOLDOUT", "TERMINAL"],
    })
    df.to_csv(p, index=False, compression="gzip")

    with pytest.raises(ValueError, match="prohibido"):
        VP.cargar_matriz_desde_ops(p, solo_bloques=("DESC", "HOLDOUT"))

    with pytest.raises(RuntimeError, match="Custodia violada"):
        VP.cargar_matriz_desde_ops(p, solo_bloques=("DESC",))

    # Sin TERMINAL: filtra sólo DESC ignorando HOLDOUT
    df2 = df.iloc[:2].copy()
    df2.to_csv(p, index=False, compression="gzip")
    ret, meta, _ = VP.cargar_matriz_desde_ops(p, solo_bloques=("DESC",))
    assert list(meta.index) == ["E1"] and int(meta.loc["E1", "ops_desc"]) == 1


def test_cargar_matriz_desde_ops_corrige_6j_usdjpy(tmp_path):
    p = tmp_path / "ops_jpy.csv.gz"
    df = pd.DataFrame({
        "estrategia": ["F15__USDJPY__e0300", "F15__USDJPY__e0300"],
        "nulo": [False, False],
        "semilla": [0, 0],
        "familia": ["F15", "F15"],
        "instrumento": ["USDJPY", "USDJPY"],
        "arquetipo": ["FLUJO", "FLUJO"],
        "estado": ["nueva", "nueva"],
        "salida": ["2015-01-05", "2015-01-06"],
        "dia": ["2015-01-05", "2015-01-06"],
        "bruto": [0.10, -0.05],
        "neto": [0.10 - 1.91e-6, -0.05 - 1.91e-6],   # bug 10,000x
        "bloque": ["DESC", "DESC"],
    })
    df.to_csv(p, index=False, compression="gzip")
    ret, meta, ext = VP.cargar_matriz_desde_ops(p, solo_bloques=("DESC",), corregir_6j=True)
    assert ext["requiere_reingesta_6j"] is True
    assert float(meta.loc["F15__USDJPY__e0300", "fric_media"]) > 0.015


def test_simular_proceso_pasado_causalidad_topes_y_compuerta():
    rng = np.random.default_rng(2026)
    dates = pd.bdate_range("2012-01-02", "2020-12-31")
    n = len(dates)
    # 6 estrategias: E1, E2, E3 (NQ con deriva real), E4 (ES), E5 (CL), E6 (ZN - cara edge_req > 0.07)
    data = {}
    for i, name in enumerate(["E1", "E2", "E3", "E4", "E5", "E6"]):
        drift = 0.0018 if i < 5 else 0.0050
        data[name] = rng.normal(drift, 0.01, size=n)
    # E2 casi idéntica a E1 (corr > 0.9) para probar filtro corr_max
    data["E2"] = data["E1"] + rng.normal(0.0, 0.0005, size=n)
    ret = pd.DataFrame(data, index=dates)
    meta = pd.DataFrame({
        "instrumento": ["NQ", "NQ", "NQ", "ES", "CL", "ZN"],
        "arquetipo": ["A", "B", "C", "D", "E", "F"],
        "edge_requerido": [0.03, 0.03, 0.04, 0.03, 0.05, 0.15],
    }, index=list(data.keys()))

    # Placebos centrados en cero (10 semillas)
    placebos = {
        s: pd.DataFrame(rng.normal(0.0, 0.01, size=(n, 6)), index=dates, columns=list(data.keys()))
        for s in range(1, 11)
    }

    res1 = VP.simular_proceso_pasado(
        ret, meta, tuple(range(2015, 2021)),
        k=3, tope_activo=1, tope_arq=2, corr_max=0.50, edge_req_max=0.07, min_dias_is=100,
        placebos_diarios=placebos,
    )
    assert res1["compuerta_lanzamiento"] == "APROBADO_LANZAR"
    assert res1["placebo"]["percentil_real"] >= 0.90
    assert "E6" not in res1["seleccion_ultima"]           # excluida por edge_req 0.15 > 0.07
    assert not ({"E1", "E2"} <= set(res1["seleccion_ultima"]))  # corr > 0.50 y tope_activo=1 impiden ambas

    # Causalidad estricta: alterar datos >= 2018 no cambia OOS de 2015..2017
    ret_pert = ret.copy()
    ret_pert.loc[ret_pert.index >= "2018-01-01", :] = -0.10
    res2 = VP.simular_proceso_pasado(
        ret_pert, meta, tuple(range(2015, 2021)),
        k=3, tope_activo=1, tope_arq=2, corr_max=0.50, edge_req_max=0.07, min_dias_is=100,
    )
    for y in (2015, 2016, 2017):
        assert res1["por_origen"][y] == res2["por_origen"][y]

    # Timing neto negativo bloquea lanzamiento
    rtn_neg = pd.DataFrame(rng.normal(-0.002, 0.01, size=(n, 6)), index=dates, columns=list(data.keys()))
    res_block = VP.simular_proceso_pasado(
        ret, meta, tuple(range(2015, 2021)),
        k=3, tope_activo=1, tope_arq=2, corr_max=0.50, edge_req_max=0.07, min_dias_is=100,
        ret_timing_neto=rtn_neg, placebos_diarios=placebos,
    )
    assert res_block["compuerta_lanzamiento"] == "NO_LANZAR"
    assert any("timing_neto_negativo" in m for m in res_block["motivos_compuerta"])


def test_calibracion_k28_contra_calculo_independiente():
    """K28: en un caso determinístico (la mejor estrategia por mucho, k=1, pesos iguales) el resultado del simulador debe coincidir con el
    cálculo a mano sobre la serie elegida: misma selección por origen, Sharpe mensual anualizado y retorno anual del tramo fuera de muestra."""
    d = pd.bdate_range("2018-01-02", "2021-12-31")
    rng = np.random.default_rng(1)
    ret = pd.DataFrame({"A": 0.001 + rng.normal(0, 0.002, len(d)), "B": rng.normal(0, 0.002, len(d)),
                        "C": -0.001 + rng.normal(0, 0.002, len(d))}, index=d)
    meta = pd.DataFrame({"instrumento": ["NQ", "ES", "CL"], "arquetipo": ["a", "b", "c"], "edge_requerido": [0.0, 0.0, 0.0]},
                        index=list("ABC"))
    r = VP.simular_proceso_pasado(ret, meta, (2020, 2021), k=1, tope_activo=1, tope_arq=1, corr_max=0.9, edge_req_max=None,
                                  min_dias_is=100, equal_weight=True)
    assert r["seleccion_ultima"] == ["A"]
    oos = ret.loc["2020-01-01":"2021-12-31", "A"]
    m = oos.groupby(oos.index.to_period("M")).sum()
    sh = m.mean() / m.std(ddof=1) * np.sqrt(12)
    assert r["exceso"]["meses"] == 24
    assert abs(r["exceso"]["sh"] - sh) < 2e-3
    for y in (2020, 2021):
        my = m[m.index.year == y]
        assert abs(r["por_origen"][y]["sh"] - my.mean() / my.std(ddof=1) * np.sqrt(12)) < 2e-3
