"""Calibración K28 de `tools/luximb_reacciones_pb.py::simular` (motor de barras propio de LUXIMB_REACCIONES).

Sobre un paseo aleatorio sin fricción el bruto medio debe ser compatible con 0 (sin sesgo del motor de llenados), y la fricción
debe restarse exacta por operación. Es el mismo control que `luximb_reacciones_pb.py sintetico`, en tamaño de test.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

import luximb_reacciones_pb as L  # noqa: E402


def _rw(k_ses: int = 40, n: int = 1300, seed: int = 7) -> dict:
    rng = np.random.default_rng(seed); S = {}
    for k in range(k_ses):
        c = 5000 + np.cumsum(rng.normal(0, 1.0, n)); o = np.r_[c[0], c[:-1]] + rng.normal(0, 0.4, n)
        h = np.maximum(o, c) + np.abs(rng.normal(0, 0.5, n)); l = np.minimum(o, c) - np.abs(rng.normal(0, 0.5, n))
        q = lambda x: np.round(x / L.TICK) * L.TICK  # noqa: E731
        S[20000101 + k] = np.c_[np.arange(n) * 60.0 + k * 10**6, q(o), q(h), q(l), q(c)]
    return S


def test_calibracion_simular_paseo_aleatorio():
    S = _rw()
    cs = [c for c in L.celdas() if c["n_act"] == 1 and c["a"] == 2.0][:1]
    r0, _ = L.correr(S, cs, fr=0.0)
    r1, _ = L.correr(S, cs, fr=0.5)
    ops0 = next(iter(r0.values())); ops1 = next(iter(r1.values()))
    b = np.array([o["bruto"] for o in ops0]); assert len(b) > 100
    se = b.std(ddof=1) / np.sqrt(len(b))
    assert abs(b.mean()) < 3.5 * se, (b.mean(), se)                        # sin sesgo de llenado en ruido
    assert np.allclose([o["neto"] for o in ops0], b)                        # fricción 0: neto = bruto
    assert np.allclose([o["bruto"] - o["neto"] for o in ops1], 0.5)         # la fricción se resta exacta por operación
