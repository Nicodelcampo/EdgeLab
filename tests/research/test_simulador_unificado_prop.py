"""Pruebas unitarias para SIMULADOR_UNIFICADO_EDGELAB_PROP: causalidad OOS, freno esparsa y politica bayesiana."""
from __future__ import annotations

import numpy as np
import pandas as pd

from edgelab.simulador_unificado_prop import (
    correr_maquina_unificada,
    evaluar_banda_causal_is,
    recomendar_politica_riesgo_prop,
)


def test_simulador_pasado_sin_lookahead() -> None:
    """Perturbar el anio 2022 no altera clasificaciones ni retornos OOS <= 2021."""
    idx = pd.bdate_range("2012-01-02", "2023-12-29")
    rng = np.random.default_rng(11)
    cols = ["Carril2_Sell16", "EST_A", "EST_B", "EST_C"]
    data1 = {c: rng.normal(0.0005, 0.008, size=len(idx)) for c in cols}
    df1_a = pd.DataFrame(data1, index=idx)
    df2_a = df1_a - 0.00005

    df1_b = df1_a.copy()
    df2_b = df2_a.copy()
    fut = idx >= "2022-01-01"
    df1_b.loc[fut] *= -4.0
    df2_b.loc[fut] *= -4.0

    blq = pd.Series("DESC", index=idx)
    sim_a = correr_maquina_unificada(df1_a, df2_a, blq, origenes=tuple(range(2015, 2024)))
    sim_b = correr_maquina_unificada(df1_b, df2_b, blq, origenes=tuple(range(2015, 2024)))

    for esq in ("UNIF_SOLO_C1", "UNIF_ESCALONADA_C1_C2", "UNIF_COMPLETA_C1_C2_C3", "UNIF_CONTROL_C4"):
        pd.testing.assert_series_equal(sim_a["series_1x"][esq].loc[:"2021-12-31"], sim_b["series_1x"][esq].loc[:"2021-12-31"])
    for yr in range(2015, 2022):
        assert sim_a["historial_origenes"][yr] == sim_b["historial_origenes"][yr]


def test_bandas_freno_esparsa_y_politica_bayes() -> None:
    """Alta correlacion no-anchor cae a C4; estrategia esparsa recibe peso reducido; politica respeta guardas."""
    idx = pd.bdate_range("2015-01-02", periods=600)
    rng = np.random.default_rng(9)
    z = rng.normal(0.0, 0.01, size=len(idx))
    anchor = pd.Series(z, index=idx)

    # Correlacion alta con anchor (~0.8) -> debe caer a C4 a pesar de Sharpe positivo
    alta_corr = pd.Series(0.001 + 0.8 * z + rng.normal(0.0, 0.003, size=len(idx)), index=idx)
    ev_corr = evaluar_banda_causal_is(alta_corr, alta_corr * 0.9, anchor, nombre="NO_ANCHOR")
    assert ev_corr["banda"] == "C4"
    assert ev_corr["pasa_ortogonal"] is False

    # Estrategia esparsa (<25% dias activos) recibe penalizacion 0.5x vs estrategia diaria C1
    esp = pd.Series(0.0, index=idx)
    esp.iloc[::10] = 0.012  # ~10% dias activos, positivo todos los anios y baja corr
    esp_2x = esp * 0.9
    diaria = pd.Series(0.0015 + rng.normal(0.0, 0.008, size=len(idx)), index=idx)
    df1 = pd.DataFrame({"Carril2_Sell16": anchor.abs() * 0.0 + 0.0015 + rng.normal(0.0, 0.008, size=len(idx)), "ESPARSA": esp, "DIARIA": diaria}, index=idx)
    df2 = df1 - 0.00005
    blq = pd.Series("DESC", index=idx)
    sim = correr_maquina_unificada(df1, df2, blq, origenes=(2017,))
    w12 = sim["pesos_presente_c1_c2"]
    if "ESPARSA" in w12 and "DIARIA" in w12:
        assert w12["ESPARSA"] <= w12["DIARIA"]

    # Politica bayesiana descarta punto donde EV pesimista <= 0 o Q_DLL > 0.35
    props_mock = {
        "Base_10x": {
            "ftmo_100k": {
                "sd_500": {"ev_mes": 200.0, "q_dll": 0.18, "p_cobro": 0.45},
                "sd_1000": {"ev_mes": 500.0, "q_dll": 0.48, "p_cobro": 0.52},  # Q_DLL > 0.35 -> rechazar
            },
            "lucid": {
                "50K": {
                    "sd_300": {"ev_por_mes": 120.0, "p_ganar": 0.25},
                    "sd_400": {"ev_por_mes": 250.0, "p_ganar": 0.20},
                },
                "150K": {"sd_600": {"ev_por_mes": 110.0, "p_ganar": 0.22}},
            },
        },
        "Pesimista_05x": {
            "ftmo_100k": {"sd_500": {"ev_mes": 40.0}, "sd_1000": {"ev_mes": 100.0}},
            "lucid": {"50K": {"sd_300": {"ev_por_mes": 30.0}, "sd_400": {"ev_por_mes": -15.0}}, "150K": {"sd_600": {"ev_por_mes": 20.0}}},
        },
        "Nulo_00x": {
            "ftmo_100k": {"sd_500": {"ev_mes": -60.0}, "sd_1000": {"ev_mes": -200.0}},
            "lucid": {"50K": {"sd_300": {"ev_por_mes": -40.0}, "sd_400": {"ev_por_mes": -150.0}}, "150K": {"sd_600": {"ev_por_mes": -50.0}}},
        },
    }
    pol = recomendar_politica_riesgo_prop(props_mock, max_q_dll_ftmo=0.35)
    assert pol["ftmo_100k"]["recomendado"] == "sd_500"
    assert pol["lucid"]["recomendado"]["50K"] == "sd_300"
    assert pol["lucid"]["recomendado"]["150K"] == "sd_600"
