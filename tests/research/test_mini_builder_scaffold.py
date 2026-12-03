"""Tests de estructura y contratos del Mini-Builder Kaggle (sin minería de datos)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from tools.kaggle_mini_builder import contratos, fase1_gpu_matricial, fase2_cpu_numba, orquestar_builder

ROOT = Path(__file__).resolve().parents[2]
CATALOGO = ROOT / "config" / "mini_builder" / "catalogo_bloques.json"


def test_validar_catalogo_esqueleto_vacio():
    ok, errores = contratos.validar_catalogo(CATALOGO)
    assert ok, f"Errores inesperados: {errores}"


def test_validar_catalogo_rechaza_bidireccional(tmp_path):
    malo = {
        "version": "1.0",
        "estado": "EN_REVISION",
        "reglas": {},
        "contextos": [],
        "gatillos": [
            {
                "id": "G_MALO",
                "tipo": "gatillo",
                "mecanismo_economico": "Mezcla cont y rev en el mismo bloque",
                "fuente": "edgelab",
                "requiere_datos": ["ohlcv"],
                "parametros": {"sentido": ["cont", "rev"]},
                "fase_compatible": "gpu_matricial",
                "monodireccional": False,
            }
        ],
        "salidas": [],
        "lista_negra": [],
    }
    p = tmp_path / "malo.json"
    p.write_text(json.dumps(malo), encoding="utf-8")
    ok, errores = contratos.validar_catalogo(p)
    assert not ok
    assert any("monodireccional" in e for e in errores)


def test_fase1_matriz_numpy_calcula_t_rho_y_lift():
    rng = np.random.default_rng(42)
    T = 600
    ret = rng.normal(0.0, 1.0, T).astype(np.float32)
    # Col 0 sigue exactamente el signo de ret (fuerte señal real); Col 1 es ruido
    s_buena = np.sign(ret)
    s_ruido = rng.choice([-1.0, 0.0, 1.0], size=T).astype(np.float32)
    S = np.column_stack([s_buena, s_ruido])
    canasta = rng.normal(0.0, 1.0, T).astype(np.float32)
    nulos = rng.normal(0.0, 1.0, (5, T)).astype(np.float32)

    res = fase1_gpu_matricial.evaluar_matriz_gpu_o_numpy(S, ret, canasta_T=canasta, nulos_retornos_NT=nulos, usar_gpu=False)
    assert res["backend"] == "numpy"
    assert res["t_real"][0] > 10.0
    assert res["lift_vs_max_nulo"][0] > 2.0
    assert abs(res["rho_canasta"][0]) < 0.25
    assert res["ops_mes"][0] > 10.0


def test_fase2_simular_estado_cpu_conservador():
    T = 100
    open_ = np.full(T, 100.0)
    high = np.full(T, 105.0)
    low = np.full(T, 95.0)
    close = np.full(T, 101.0)
    atr = np.full(T, 2.0)
    senales = np.zeros((T, 1), dtype=np.int8)
    senales[5, 0] = 1  # compra en barra 6; high=105 toca TP=104 y low=95 toca SL=98 -> SL primero (conservador)
    res = fase2_cpu_numba.simular_estado_cpu(open_, high, low, close, atr, senales, sl_atr=1.0, tp_atr=2.0, max_barras=10, friccion=0.5)
    assert res["n_trades"][0] == 1
    assert res["unidad"] == "R"
    assert res["pnl_total"][0] == pytest.approx(-1.25)  # -2.5 pts / (1.0 * atr=2.0) = -1.25R


def test_cli_orquestar_validar():
    assert orquestar_builder.main(["validar", "--catalogo", str(CATALOGO)]) == 0
    assert orquestar_builder.main(["planear", "--catalogo", str(CATALOGO)]) == 0
