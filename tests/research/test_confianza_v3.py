"""Tests del Calibrador Histórico de Confianza V3 y su integración en exploración."""
from __future__ import annotations

import numpy as np

from edgelab.metasimu import confianza_v3 as V3
from edgelab.research import analizar_tabla as AT


def test_clasificar_banda_c1_c2_c3_c4():
    assert V3.clasificar_banda(2.4, 1.1, 0.72, 0.65, multiasset_pass_rate=0.60, n_assets_rule=4, fric_r=0.03) == "C1"
    assert V3.clasificar_banda(1.7, 0.4, 0.55, 0.58, multiasset_pass_rate=0.20, n_assets_rule=4, fric_r=0.04) == "C2"
    assert V3.clasificar_banda(1.2, 0.2, 0.55, 0.55, fric_r=0.04) == "C3"
    assert V3.clasificar_banda(0.8, 0.5, 0.80, 0.70, fric_r=0.03) == "C4"
    assert V3.clasificar_banda(2.5, 1.0, 0.35, 0.70, fric_r=0.03) == "C4"
    assert V3.clasificar_banda(2.5, 1.0, 0.80, 0.70, fric_r=0.09) == "C4"


def test_dsr_ajuste_t_y_neff():
    assert V3.dsr_ajuste_t(2.5, 1) == 2.5
    adj = V3.dsr_ajuste_t(2.5, 50)
    assert adj < 2.5 and adj > 1.0

    rng = np.random.default_rng(7)
    ind = rng.normal(size=(250, 4))
    assert 3.0 < V3.calcular_neff(ind) <= 4.0
    cop = np.column_stack([ind[:, 0]] * 4)
    assert np.isclose(V3.calcular_neff(cop), 1.0, atol=1e-6)


def test_evaluar_candidata_y_resumen():
    cal = V3.cargar_calibracion()
    assert cal is not None
    assert "politicas" in cal and "regla_decision" in cal
    line = V3.resumen_linea(cal)
    assert "Confianza V3" in line

    ev = V3.evaluar_candidata(
        t_is=2.6,
        retencion_2x=0.75,
        pct_anios_pos=0.70,
        timeframe="D1",
        archetype="TREND_BO",
        fric_r=0.03,
        t_reciente=1.2,
        multiasset_pass_rate=0.60,
        n_assets_rule=4,
        m_pruebas=4,
        n_eff_actual=4.0,
        cal=cal,
    )
    assert ev["banda"] in ("C1", "C2")
    assert ev["peso_sugerido"] >= 0.6


def test_informe_exploracion_incluye_bloque_v3():
    res = {
        "modulo": "edgelab.research.dummy",
        "cortes": {
            "todos": {
                "eventos": 100,
                "celdas": 12,
                "nulo_busqueda": {"t_max_p50": 1.5, "t_max_p95": 2.4},
                "arriba": [
                    {
                        "defn": "R1",
                        "ejec": "P_obj",
                        "filtro": "todos",
                        "n": 80,
                        "r_bruto": 0.14,
                        "r_neto": 0.10,
                        "t": 2.35,
                        "bloques": 4,
                        "p": 0.01,
                        "fric_r": 0.04,
                        "sobre_nulo_p95": False,
                    }
                ],
                "control": [],
            }
        },
    }
    txt = AT.informe_exploracion(res)
    assert "Calibración histórica de confianza (V3)" in txt
