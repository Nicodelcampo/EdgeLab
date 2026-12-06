"""Tests unitarios para FX_STOP_USDJPY_DESC (calendario DESC, alfa drift OLS y placebo flip de operaciones)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from edgelab.holdout import a5_bloque  # noqa: E402
from run_fx_stop_usdjpy_desc import (  # noqa: E402
    calcular_alfa_drift,
    calendario_desc,
    placebo_flip_operaciones,
)


def test_calendario_desc_sin_holdout_ni_terminal() -> None:
    d = calendario_desc("2012-01-01", "2026-09-29")
    assert len(d) > 2000
    bloques = {a5_bloque(int(x.strftime("%Y%m%d"))) for x in d}
    assert bloques == {"DESC"}, f"Bloques inesperados en calendario_desc: {bloques}"
    assert int(d.max().strftime("%Y%m%d")) < 20261001


def test_calcular_alfa_drift_remueve_exposicion_lineal() -> None:
    rng = np.random.default_rng(7)
    x = rng.normal(0.0005, 0.01, size=1000)
    y = 0.0 + 1.5 * x + rng.normal(0.0, 0.002, size=1000)
    res = calcular_alfa_drift(y, x)
    assert abs(res["beta"] - 1.5) < 0.05
    assert abs(res["alpha_sharpe"]) < 1.5


def test_placebo_flip_operaciones_distingue_senal_de_ruido() -> None:
    n_days = 500
    rng = np.random.default_rng(11)
    d_idx = rng.integers(0, n_days, size=300)
    fric = np.full(300, 1.0)
    # Senal genuina positiva: todas las operaciones ganan +4 pips brutos (neto +3)
    bruto_pos = np.full(300, 4.0)
    r_pos = placebo_flip_operaciones([(d_idx, bruto_pos, fric, 1.0)], n_days, sharpe_obs=3.0, n_perm=80, seed=1)
    assert r_pos["p_timing_flip"] < 0.03

    # Ruido puro alrededor de 0 (sin sesgo sistematico positivo vs su propio flip)
    bruto_noise = rng.normal(0.0, 2.0, size=300)
    r_zero = placebo_flip_operaciones([(d_idx, bruto_noise, np.zeros(300), 1.0)], n_days, sharpe_obs=-0.5, n_perm=80, seed=2)
    assert r_zero["p_timing_flip"] > 0.30
