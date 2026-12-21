"""Tests unitarios de `edgelab.research.s2i_caida_previa_rep`."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.research import s2i_caida_previa_rep as CP  # noqa: E402


def test_contraste_permutacion_y_pareado_detectan_senal_sintetica():
    rng = np.random.default_rng(7)
    a = rng.normal(0.25, 0.3, size=80)
    b = rng.normal(-0.15, 0.3, size=80)
    res_p = CP.contraste_permutacion_grupos(a, b, reps=300, semilla=11)
    assert res_p["delta"] > 0.2
    assert res_p["p_unilateral"] < 0.05

    idx = pd.bdate_range("2022-01-03", "2024-12-31")
    sb = pd.Series(rng.normal(0.0, 0.2, size=len(idx)), index=idx)
    sa = sb + 0.05
    res_m = CP.contraste_pareado_mensual(sa, sb, reps=300, semilla=11)
    assert res_m["delta_R_total"] > 0.0
    assert res_m["p_unilateral"] < 0.05
