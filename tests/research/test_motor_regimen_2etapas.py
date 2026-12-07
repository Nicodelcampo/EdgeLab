"""Calibración K28 de `tools/run_motor_regimen_2etapas.py::_simular_trade_intradia` (motor de barras M1 del motor de régimen).

Sobre un paseo aleatorio sin fricción el R medio debe ser compatible con 0; la fricción se resta exacta (fric / riesgo por operación);
y en una vela que toca stop y objetivo a la vez gana el stop (convención conservadora declarada).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from run_motor_regimen_2etapas import _simular_trade_intradia as sim  # noqa: E402


def _dia(rng, n=390):
    c = 100 + np.cumsum(rng.normal(0, 0.1, n)); o = np.r_[100.0, c[:-1]]
    h = np.maximum(o, c) + np.abs(rng.normal(0, 0.03, n)); l = np.minimum(o, c) - np.abs(rng.normal(0, 0.03, n))
    return np.c_[o, h, l, c]


def test_calibracion_paseo_aleatorio_y_friccion_exacta():
    rng = np.random.default_rng(11); r0, r1 = [], []
    for k in range(1500):
        b = _dia(rng); d = 1 if k % 2 else -1
        r0.append(sim(b, 1, d, 0.6, 1.5, 0.0)); r1.append(sim(b, 1, d, 0.6, 1.5, 0.12))
    r0, r1 = np.array(r0), np.array(r1)
    assert abs(r0.mean()) < 3.5 * r0.std(ddof=1) / np.sqrt(len(r0)), r0.mean()
    assert np.allclose(r0 - r1, 0.12 / 0.6)


def test_empate_stop_y_objetivo_gana_stop():
    b = np.array([[100, 100, 100, 100], [100, 100, 100, 100], [100, 102, 98, 100], [100, 100, 100, 100]], float)
    assert sim(b, 1, 1, 1.0, 1.5, 0.0) == -1.0
    assert sim(b, 1, -1, 1.0, 1.5, 0.0) == -1.0
