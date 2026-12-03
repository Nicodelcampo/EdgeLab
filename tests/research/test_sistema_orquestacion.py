"""Tests del orquestador multi-cuenta zero-token y del tablero de 4 compuertas."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import embudo_sistema as ES  # noqa: E402
import kaggle_orquestador as KO  # noqa: E402


def test_seleccionar_cuenta_balanceo_y_cooldown():
    cuentas = ["nicolasbuttaro", "nicobuttaro", "nicolasbutta"]
    activas = {"nicolasbuttaro": 5, "nicobuttaro": 2, "nicolasbutta": 1}
    assert KO.seleccionar_cuenta(cuentas, activas, ahora=100.0) == "nicolasbutta"
    cd = {"nicolasbutta": 200.0}
    assert KO.seleccionar_cuenta(cuentas, activas, cooldown_hasta=cd, ahora=100.0) == "nicobuttaro"
    assert KO.seleccionar_cuenta(cuentas, {"nicolasbuttaro": 5, "nicobuttaro": 5, "nicolasbutta": 5}, ahora=100.0) is None


def test_resumir_novedades_silencioso_sin_eventos():
    assert KO.resumir_novedades([], [], []) == ""
    txt = KO.resumir_novedades(["mod:NQ"], ["mod"], [{"banda": "C1", "modulo": "mod", "corte": "NQ", "defn": "D1", "filtro": "f", "t_observado": 2.8, "ops_mes": 4.2}])
    assert "Señales C1/C2" in txt and "mod:NQ" in txt


def test_calcular_n_eff_y_tablero(tmp_path):
    assert ES.calcular_n_eff(0, 0.2) == 0.0
    assert ES.calcular_n_eff(1, 0.25) == 1.0
    assert ES.calcular_n_eff(10, 0.10) == pytest.approx(10.0 / 1.9, abs=1e-4)

    tdir = tmp_path / "tablas" / "EXP-DEMO"
    tdir.mkdir(parents=True)
    exp = {
        "modulo": "edgelab.research.demo",
        "cortes": {
            "NQ/DESC": {
                "eventos": 500,
                "celdas": 10,
                "arriba": [{
                    "defn": "D1", "ejec": "P_obj_stop_fin_t", "filtro": "f", "n": 250,
                    "ops_mes": 3.5, "frec_tag": "OK", "r_neto": 0.25, "t": 3.2,
                    "bloques": 4, "fric_r": 0.02, "sobre_nulo_p95": True,
                }],
            }
        },
    }
    (tdir / "EXPLORACION.json").write_text(json.dumps(exp), encoding="utf-8")
    vivo = tmp_path / "VIVO.md"
    vivo.write_text(
        "## Por estrategia\n| estrategia | familia | inst | estado | ops | neto | t | semillas | t_placebo_medio | pctl_vs_placebo | viable | V1_frecuencia | V2_mov_friccion |\n"
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|\n"
        "| F15__USDJPY__e0300 | F15 | USDJPY | nueva | 468 | 0.034 | 2.73 | 10 | -2.5 | 1 | True | True | True |\n",
        encoding="utf-8",
    )
    res = ES.generar_tablero(tmp_path / "tablas", vivo, tmp_path / "TAB.md", tmp_path / "TAB.json")
    assert res["resumen"]["sqx_aprobadas_v4"] == 1
    assert res["resumen"]["k_nucleo"] >= 1
    assert (tmp_path / "TAB.md").exists() and (tmp_path / "TAB.json").exists()
