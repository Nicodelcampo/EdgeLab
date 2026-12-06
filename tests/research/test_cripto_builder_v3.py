"""Tests unitarios para CRIPTO_BUILDER_V3 (causalidad 4H/1D, neutralidad USD y reduccion de rotacion Signal Netting)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.cripto_builder_v3 import calcular_aroon_4h, construir_pesos_v3_1d  # noqa: E402
from tests.research.test_algocloud_scores_cripto import _panel_sintetico  # noqa: E402


def test_causalidad_y_neutralidad_v3() -> None:
    p1 = _panel_sintetico(n_days=90, n_coins=14, seed=7)
    # Agregar CNT y TQV para calcular_bloques_v2
    p1["CNT"] = p1["QV"] / 500.0
    p1["TQV"] = p1["QV"] * 0.52

    w1 = construir_pesos_v3_1d(p1, k_side=4, min_n=10)
    ar1 = calcular_aroon_4h(p1["H"], p1["L"], period=42)

    p2 = {k: v.copy() if isinstance(v, pd.DataFrame) else v for k, v in p1.items()}
    t_mut = 72
    p2["C"].iloc[t_mut:] *= 3.0
    p2["H"].iloc[t_mut:] *= 3.5
    p2["L"].iloc[t_mut:] *= 2.5
    p2["QV"].iloc[t_mut:] *= 4.0
    p2["CNT"].iloc[t_mut:] *= 4.0
    p2["TQV"].iloc[t_mut:] *= 4.0
    w2 = construir_pesos_v3_1d(p2, k_side=4, min_n=10)
    ar2 = calcular_aroon_4h(p2["H"], p2["L"], period=42)

    pd.testing.assert_frame_equal(ar1.iloc[:t_mut], ar2.iloc[:t_mut], check_exact=False, rtol=1e-12, atol=1e-12)
    for k in ("V3_1D_AROON_NATR_NET", "V3_1D_AROON_ONLY_NET", "V2_1D_BASE"):
        pd.testing.assert_frame_equal(w1[k].iloc[:t_mut], w2[k].iloc[:t_mut], check_exact=False, rtol=1e-12, atol=1e-12)
        assert w1[k].sum(axis=1).abs().max() < 1e-6

    # Signal Netting reduce o iguala la rotacion media de componentes
    t_v3 = float(w1["V3_1D_AROON_NATR_NET"].diff().abs().sum(axis=1).mean())
    t_comps = (
        0.30 * float(w1["V3_COMP_CM4"].diff().abs().sum(axis=1).mean())
        + 0.30 * float(w1["V3_COMP_XSM"].diff().abs().sum(axis=1).mean())
        + 0.25 * float(w1["V3_COMP_AROON"].diff().abs().sum(axis=1).mean())
        + 0.15 * float(w1["V3_COMP_NATR"].diff().abs().sum(axis=1).mean())
    )
    assert t_v3 <= t_comps + 1e-12
