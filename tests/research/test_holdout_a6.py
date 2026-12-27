"""HOLDOUT-A6 (firmada por Nico 2026-12-09): relectura por integridad, lectura informativa y apertura combinada, con el costo en α."""
import json

import pytest

from edgelab.research import holdout_ventanas as HV


def _err(tmp_path):
    e = tmp_path / "err.json"
    e.write_text(json.dumps({"K99": {"afecta": [], "familias": ["PADRE"]}}), encoding="utf-8")
    return e


def test_relectura_exige_k_y_alfa_mitad(tmp_path):
    lib, err = tmp_path / "v.jsonl", _err(tmp_path)
    HV.registrar_apertura_a6("PADRE", "c0", 20100101, 50, plan=dict(alfa=0.05, problemas=["potencia 0,1"]), informativa=True, libro=lib, errores=err)
    plan = dict(alfa=0.025, problemas=["potencia 0,1"])
    with pytest.raises(ValueError, match="K de errores"):
        HV.registrar_apertura_a6("HIJA", "c1", 20100101, 50, plan=plan, ancestros=("PADRE",), motivo_k="K1", informativa=True, libro=lib, errores=err)
    with pytest.raises(ValueError, match="α"):
        HV.registrar_apertura_a6("HIJA", "c1", 20100101, 50, plan=dict(alfa=0.05), ancestros=("PADRE",), motivo_k="K99", informativa=True, libro=lib, errores=err)
    with pytest.raises(ValueError, match="no se abre"):
        HV.registrar_apertura_a6("HIJA", "c1", 20100101, 50, plan=plan, ancestros=("PADRE",), motivo_k="K99", libro=lib, errores=err)
    r = HV.registrar_apertura_a6("HIJA", "c1", 20100101, 50, plan=plan, ancestros=("PADRE",), motivo_k="K99", informativa=True, libro=lib, errores=err)
    assert r["a6"]["lectura"] == 2 and r["a6"]["h_extra"] == 0.15


def test_tope_de_relecturas(tmp_path):
    lib, err = tmp_path / "v.jsonl", _err(tmp_path)
    for i in range(3):
        HV.registrar_apertura_a6("PADRE", f"c{i}", 20100101, 50, plan=dict(alfa=HV.alfa_a6(i + 1)), motivo_k="K99", informativa=True, libro=lib, errores=err)
    with pytest.raises(ValueError, match="relecturas"):
        HV.registrar_apertura_a6("PADRE", "c9", 20100101, 50, plan=dict(alfa=HV.alfa_a6(4)), motivo_k="K99", informativa=True, libro=lib, errores=err)


def test_primera_lectura_sin_potencia_sólo_informativa(tmp_path):
    lib = tmp_path / "v.jsonl"
    with pytest.raises(ValueError, match="informativa"):
        HV.registrar_apertura_a6("X", "c", 20100101, 50, plan=dict(alfa=0.05, problemas=["p"]), libro=lib)


def test_combinada(tmp_path):
    lib = tmp_path / "v.jsonl"
    with pytest.raises(ValueError, match="no se abre"):
        HV.registrar_apertura_combinada(["A", "B"], "g", 20100101, 50, plan=dict(alfa=0.05, problemas=["p"]), libro=lib)
    filas = HV.registrar_apertura_combinada(["A", "B"], "g", 20100101, 50, plan=dict(alfa=0.05), libro=lib)
    assert len(filas) == 2 and HV.aperturas_vigentes("A", lib)
    with pytest.raises(ValueError, match="ya abierta"):
        HV.registrar_apertura_combinada(["A", "C"], "g2", 20100101, 50, plan=dict(alfa=0.05), libro=lib)


def test_excepcion_firmada_vale_para_un_solo_cid_y_no_baja_la_exigencia(tmp_path):
    lib, err = tmp_path / "v.jsonl", _err(tmp_path)
    fam, cid = "ACCIONES_CON_BALANCE", "RUPTURA_CON_BALANCE::holdout_a5_20261227"
    exc = "docs/incidents/EXCEPCION_HOLDOUT_RUPTURA_BALANCE_2026-12-27.md"
    HV.registrar_apertura_a6(fam, "c0", 20100101, 50, plan=dict(alfa=0.05), informativa=True, libro=lib, errores=err)
    with pytest.raises(ValueError, match="K de errores"):
        HV.registrar_apertura_a6(fam, "otro", 20100101, 50, plan=dict(alfa=0.025), informativa=True, libro=lib, errores=err, excepcion=exc)
    with pytest.raises(ValueError, match="K de errores"):
        HV.registrar_apertura_a6(fam, cid, 20100101, 50, plan=dict(alfa=0.025), informativa=True, libro=lib, errores=err, excepcion="docs/incidents/no_existe.md")
    with pytest.raises(ValueError, match="α"):
        HV.registrar_apertura_a6(fam, cid, 20100101, 50, plan=dict(alfa=0.05), informativa=True, libro=lib, errores=err, excepcion=exc)
    r = HV.registrar_apertura_a6(fam, cid, 20100101, 50, plan=dict(alfa=0.025), informativa=True, libro=lib, errores=err, excepcion=exc)
    assert r["a6"]["lectura"] == 2 and r["a6"]["excepcion"] == exc


def test_enmienda_firmada():
    from pathlib import Path
    t = (Path(__file__).resolve().parents[2] / "docs/incidents/AMENDMENT_HOLDOUT-A6_2026-12-09.md").read_text(encoding="utf-8")
    assert "Estado: VIGENTE" in t
