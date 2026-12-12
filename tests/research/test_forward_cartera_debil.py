"""Cartera débil en el forward: congelar la cartera en el generador y vigilar cada celda con el freno medido (sólo datos sintéticos)."""
import sys
import types
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import forward_eproceso as FE  # noqa: E402
from edgelab.generador_prior import cartera_debil_uso as U  # noqa: E402


@pytest.fixture
def celdas_sinteticas(monkeypatch):
    m = types.ModuleType("celdas_sinteticas_cd")
    rng = np.random.default_rng(3)
    m.gana = lambda F, desde, hasta: rng.normal(0.3, 1.0, 300)
    m.pierde = lambda F, desde, hasta: rng.normal(-0.3, 1.0, 300)
    m.rota = lambda F, desde, hasta: (_ for _ in ()).throw(KeyError("sin datos"))
    monkeypatch.setitem(sys.modules, "celdas_sinteticas_cd", m)
    return m


def _cartera(*fns):
    return dict(celdas=[dict(id=f, peso=0.1, piso=-4.0, techo=4.0, preregistro="docs/research/no_existe/PREREGISTRO.md",
                             modulo="celdas_sinteticas_cd", funcion=f) for f in fns])


def test_vigila_cada_celda_aparte(celdas_sinteticas):
    r = FE.vigilar_cartera_debil(None, 20270115, _cartera("gana", "pierde", "rota"), exigir=False)
    assert r["gana"]["estado"] == "OPERA" and r["gana"]["peso"] == 0.1
    assert r["pierde"]["estado"].startswith("SUSPENDER") and r["pierde"]["operadas"] < 300
    assert r["rota"]["estado"] == "ERROR_DATOS"


def test_celda_sin_preregistro_contado_no_se_calcula(celdas_sinteticas):
    assert FE.vigilar_cartera_debil(None, 20270115, _cartera("gana"))["gana"]["estado"] == "NO_REGISTRADA"


def test_sin_cartera_congelada_no_agrega_nada(monkeypatch, tmp_path):
    monkeypatch.setattr(FE, "CARTERA_DEBIL", tmp_path / "no.json")
    assert FE.vigilar_cartera_debil(None, 20270115) == {}


def test_congelar_solo_lo_que_opera_y_una_sola_vez(tmp_path):
    filas = [dict(id="a", opera=True, peso=0.2, piso=-3.0, techo=3.0, p_real=0.6, pi=0.1),
             dict(id="b", opera=False, peso=0.0, piso=-3.0, techo=3.0, p_real=0.01, pi=0.04)]
    celdas = {"a": dict(preregistro="p.md", modulo="m", funcion="f")}
    out = U.congelar(filas, celdas, tmp_path / "c.json")
    assert [c["id"] for c in out["celdas"]] == ["a"] and (tmp_path / "c.json").exists()
    with pytest.raises(FileExistsError):
        U.congelar(filas, celdas, tmp_path / "c.json")
    with pytest.raises(ValueError):
        U.congelar(filas, {}, tmp_path / "d.json")
