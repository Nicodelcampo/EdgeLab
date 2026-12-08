"""Tests unitarios de humo para `tools/rescate_tier1b_a5.py`."""
from __future__ import annotations

import pytest

from edgelab.research import confluencia_cvgap_racimos, intento_fallido_hacia_lux, regimen_meseta as RG, u1_cfd
from tools import rescate_tier1a_a5 as RT1A
from tools import rescate_tier1b_a5 as RT1B


@pytest.mark.skipif(
    not (RT1A.DATA_M1 / "NQ_M1_nonadj_utc.parquet").exists(),
    reason="M1 NT8 local ausente en CI",
)
def test_constructores_celdas_tier1b_validos():
    ctx = RT1A.cargar_ctx_m1("NQ", 0.25, d0=20241101, d1=20250201)
    tab_reg = RG.cargar_tabla_regimenes_causales()
    r_cc = RT1B.evaluar_familia_1b_a5(
        "SMOKE_CONF_CVR", confluencia_cvgap_racimos, ctx, "NQ", RT1B._construir_celdas_conf_cvr, tab_reg, k_top=2
    )
    assert r_cc["disparos_a5"] > 0
    assert r_cc["vecindad_total"] > 10

    r_uc = RT1B.evaluar_familia_1b_a5(
        "SMOKE_U1_CFD", u1_cfd, ctx, "NQ", RT1B._construir_celdas_u1_cfd, tab_reg, k_top=2
    )
    assert r_uc["disparos_a5"] > 0
    assert r_uc["vecindad_total"] > 10

    r_ifh = RT1B.evaluar_familia_1b_a5(
        "SMOKE_IFH", intento_fallido_hacia_lux, ctx, "NQ", RT1B._construir_celdas_ifh_lux, tab_reg, k_top=2
    )
    assert r_ifh["vecindad_total"] > 10
