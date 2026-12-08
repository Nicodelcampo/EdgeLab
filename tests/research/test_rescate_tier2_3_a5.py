"""Tests unitarios de humo para `tools/rescate_tier2_3_a5.py`."""
from __future__ import annotations

import pytest

from edgelab.research import doble_retroceso, espejo_regla, expansion_zonas, regimen_meseta as RG, segundo_intento
from tools import rescate_tier1a_a5 as RT1A
from tools import rescate_tier1b_a5 as RT1B
from tools import rescate_tier2_3_a5 as RT23


@pytest.mark.skipif(
    not (RT1A.DATA_M1 / "NQ_M1_nonadj_utc.parquet").exists(),
    reason="M1 NT8 local ausente en CI",
)
def test_constructores_celdas_tier3_validos():
    ctx = RT1A.cargar_ctx_m1("NQ", 0.25, d0=20241101, d1=20250201)
    tab_reg = RG.cargar_tabla_regimenes_causales()
    for nom, mod, ctor in (
        ("SMOKE_DR", doble_retroceso, RT23._construir_celdas_doble_retroceso),
        ("SMOKE_SI", segundo_intento, RT23._construir_celdas_segundo_intento),
        ("SMOKE_EZ", expansion_zonas, RT23._construir_celdas_expansion_zonas),
        ("SMOKE_ER", espejo_regla, RT23._construir_celdas_espejo_regla),
    ):
        r = RT1B.evaluar_familia_1b_a5(nom, mod, ctx, "NQ", ctor, tab_reg, k_top=2)
        assert r["vecindad_total"] >= 5
