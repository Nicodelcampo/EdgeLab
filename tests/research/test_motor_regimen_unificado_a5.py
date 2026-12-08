"""Tests unitarios de humo para `tools/motor_regimen_unificado_a5.py`."""
from __future__ import annotations

import pytest

from edgelab import holdout
from edgelab.research import motor_regimen_2etapas as MR
from tools import motor_regimen_unificado_a5 as MRU


@pytest.mark.skipif(
    not (MRU.ROOT / "docs/research/estabilidad_cartera_20261126/SERIES_DIARIAS.csv.gz").exists(),
    reason="SERIES_DIARIAS local ausente",
)
def test_construccion_universo_unificado_sin_holdout_y_wf_corto():
    univ, cal, meta = MRU.construir_universo_unificado(incluir_ops=True)
    assert univ.R.shape[0] > 1000
    assert univ.R.shape[1] >= 100
    assert set(cal["bloque"]).issubset({"DESC", "REP"})
    for s in univ.fechas:
        assert holdout.a5_bloque(int(s)) in ("DESC", "REP")

    # Smoke walk-forward determinista en sub-ventana corta
    u_sub = MR.UniversoDiario(
        fechas=univ.fechas[:350],
        R=univ.R[:350, :40],
        C=univ.C[:350, :40],
        nombres=univ.nombres[:40],
        familias=univ.familias[:40],
        instrumentos=univ.instrumentos[:40],
        vecinos=[[] for _ in range(40)],
    )
    wf = MR.ejecutar_walk_forward(
        u_sub, w_is=150, w_rep=60, paso=30, k_top=8,
        min_ops_is=10, min_dias_is=10, min_ops_rep=5, min_dias_rep=5,
        min_meseta=0.0, max_por_grupo=2, alpha_bh=0.20, exigir_a5=True, max_corr_mismo_grupo=0.45,
    )
    assert wf["n_folds"] >= 3
