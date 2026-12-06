"""Tests unitarios para reneutralizar_y_escalar_pesos y auditar_repeg_postonly_15m multiventana (1D y 4H)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.cripto_builder_v3 import reneutralizar_y_escalar_pesos  # noqa: E402
from edgelab.cripto_ejecucion_intradia import auditar_repeg_postonly_15m  # noqa: E402


def test_reneutralizar_y_escalar_pesos_exactitud_y_causalidad() -> None:
    idx = pd.date_range("2024-01-01", periods=10, freq="D")
    cols = pd.Index([f"C{i}" for i in range(8)])
    W = pd.DataFrame(
        [
            [0.30, 0.25, 0.05, 0.0, -0.10, -0.05, 0.0, 0.0],
            [0.10, 0.10, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],  # sin pata corta -> debe ser 0
            [0.20, 0.15, 0.10, 0.05, -0.35, -0.02, -0.02, 0.0],
        ]
        + [[0.12, 0.08, 0.0, 0.0, -0.10, -0.08, -0.02, 0.0]] * 7,
        index=idx,
        columns=cols,
    )

    W1 = reneutralizar_y_escalar_pesos(W, bruto_objetivo=1.0, max_w=0.20)
    assert W1.sum(axis=1).abs().max() < 1e-6
    assert abs(float(W1.iloc[0].abs().sum()) - 0.8) < 1e-6  # 2 cortos topeados a 0.20 -> 0.40+0.40
    assert abs(float(W1.iloc[2].abs().sum()) - 1.0) < 1e-6  # >=3 activos por lado -> bruto 1.00 exacto
    assert float(W1.iloc[1].abs().sum()) == 0.0
    assert float(W1.max().max()) <= 0.20 + 1e-6
    assert float((-W1).max().max()) <= 0.20 + 1e-6

    # Modo preservacion de escala dinamica + tope short mas estricto
    W_sqz = reneutralizar_y_escalar_pesos(W, bruto_objetivo=None, max_w=0.20, max_w_short=0.125)
    assert W_sqz.sum(axis=1).abs().max() < 1e-6
    assert float((-W_sqz).max().max()) <= 0.125 + 1e-6

    # Causalidad estricta fila a fila: cambiar fila t>=5 no afecta filas < 5
    W_mod = W.copy()
    W_mod.iloc[5:] *= -3.0
    W1_mod = reneutralizar_y_escalar_pesos(W_mod, bruto_objetivo=1.0, max_w=0.20)
    pd.testing.assert_frame_equal(W1.iloc[:5], W1_mod.iloc[:5])


def test_auditar_repeg_15m_multiventana_4h() -> None:
    idx = pd.date_range("2025-01-01 00:00:00", periods=96 * 4, freq="15min")
    rng = np.random.default_rng(17)
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.15, size=len(idx)))
    df = pd.DataFrame({
        "open": close,
        "high": close * (1.0 + rng.uniform(0.0005, 0.003, size=len(idx))),
        "low": close * (1.0 - rng.uniform(0.0005, 0.003, size=len(idx))),
        "close": close + rng.normal(0.0, 0.05, size=len(idx)),
        "quote_volume": np.full(len(idx), 1e7),
    }, index=idx)
    r1 = auditar_repeg_postonly_15m({"BTCUSDT": df}, caps_bps=(25.0,), horas_inicio=(0,))
    r4 = auditar_repeg_postonly_15m({"BTCUSDT": df}, caps_bps=(25.0,), horas_inicio=(0, 4, 8, 12, 16, 20))
    assert r4["_meta"]["n_ventanas"] == 6 * r1["_meta"]["n_ventanas"]
    assert 0.0 <= r4["repeg_60m_cap_25bps"]["maker_fill_rate"] <= 1.0
