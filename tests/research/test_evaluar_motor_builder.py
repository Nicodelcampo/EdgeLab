"""Tests unitarios de evaluar_motor_builder (Fisher, costos 6E/6J, calendario REP y K58)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import evaluar_motor_builder as EMB  # noqa: E402
from edgelab.holdout import HOLDOUT_PRIMERA_SESION, a5_bloque  # noqa: E402


def test_fisher_p_2_exacto():
    # Para p1=1, p2=1 -> chi2=0 -> p=1
    assert abs(EMB.fisher_p_2(1.0, 1.0) - 1.0) < 1e-12
    # Caso conocido p1=0.05, p2=0.05 -> chi2 = -4*ln(0.05) ≈ 11.9829 -> p ≈ 0.0175
    p = EMB.fisher_p_2(0.05, 0.05)
    chi2 = -4.0 * math.log(0.05)
    esp = (1.0 + 0.5 * chi2) * math.exp(-0.5 * chi2)
    assert abs(p - esp) < 1e-12 and 0.015 < p < 0.020


def test_friccion_canonica_eurusd_y_usdjpy():
    fe = EMB.friccion_pips_por_op("EURUSD", np.array([1.05, 1.20]))
    assert np.allclose(fe, 2.0796, atol=1e-3)

    from edgelab import costos
    with costos.costos_al("2026-12-12"):                       # valores fijados antes de medir 6J (2026-12-17)
        fj = EMB.friccion_pips_por_op("USDJPY", np.array([110.0, 150.0]))
    assert abs(fj[0] - 2.3106) < 1e-2
    assert abs(fj[1] - 4.2966) < 1e-2


def test_calendario_rep_y_k58():
    dv = EMB.calendario_rep("2012-01-01", "2026-09-29")
    assert 600 <= len(dv) <= 700
    assert dv.max() < pd.Timestamp(HOLDOUT_PRIMERA_SESION)
    blqs = {a5_bloque(int(d.strftime("%Y%m%d"))) for d in dv}
    assert blqs == {"REP"}

    # Viernes 19:00 EST+07 = Viernes 12:00 NY (0 sabados); Sabado 10:00 EST+07 = Sabado 03:00 NY (1 sabado)
    s_ok = pd.Series(["2024.01.05 19:00:00", "2024.01.08 02:00:00"])
    assert EMB.contar_aperturas_sabado_ny(s_ok) == 0
    s_bad = pd.Series(["2024.01.06 10:00:00"])
    assert EMB.contar_aperturas_sabado_ny(s_bad) == 1
