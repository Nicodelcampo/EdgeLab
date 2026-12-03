"""Pruebas de contrato, causalidad y cobertura de EXTERNAS-ESTRUCTURALES-A5."""
from __future__ import annotations

from edgelab.research import externas_estructurales_a5 as mod
from edgelab.research import grilla_generica as GG
from edgelab.research import indicadores as I
from edgelab.research import sintetico
from edgelab.research import tablas


def test_contrato_y_preflight_externas_estructurales():
    assert tablas.contrato(mod) == []
    assert tablas.preflight("edgelab.research.externas_estructurales_a5") == []


def test_causalidad_y_columnas_externas_estructurales():
    ctx = GG.contexto_m1(sintetico.bloques(dias=60, planta=False, seed=11), tick=0.25)
    assert I.causal(mod.eventos, ctx) == []
    assert I.causal_por_disparo(mod.eventos, ctx) == []
    T = tablas.generar(mod, ctx)
    assert len(T) > 0
    for d in mod.DEFINICIONES:
        assert d in T.columns
        ctrl = mod.CONTROL[d]
        assert ctrl in T.columns
    assert (T["rg"] > 0).all()


def test_perfiles_multiclase_y_fuente_costo():
    assert mod._perfil_fuente("M1NT8:CL") == (540, 990)
    assert mod._perfil_fuente("M1NT8:NG") == (540, 990)
    assert mod._perfil_fuente("M1NT8:SI") == (500, 990)
    assert mod._perfil_fuente("M1NT8:HG") == (500, 990)
    assert mod._perfil_fuente("M1NT8:6E") == (180, 990)
    assert mod._perfil_fuente("M1NT8:6B") == (180, 990)
    assert mod._perfil_fuente("M1NT8:ZB") == (500, 900)
    assert mod._perfil_fuente("M1NT8:ZN") == (500, 900)
    assert mod._perfil_fuente("SINT") == (570, 960)
    for sym in ("CL", "NG", "SI", "HG", "6E", "6B", "ZB", "ZN"):
        assert f"M1NT8:{sym}" in mod.FUENTE_COSTO
