"""K28: calibración de la cuenta HyroTrader de tools/cripto_prop_hyro_20261215.py con resultados conocidos a mano."""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
pytest.importorskip("numba")


def _correr(p, lo, N=20, H=100, B=10, obj2=0.05, devuelve=True, seed=1):
    import cripto_prop_hyro_20261215 as C
    return C._sim_hyro(np.asarray(p, float), np.asarray(lo, float), N, H, B, 0.10, obj2, 0.05, 0.10, 4, 579.0, devuelve, 0.0, seed)


def test_gana_siempre():
    x = _correr(np.full(50, 0.0101), np.zeros(50))        # +1,01 % por día: fase 1 en 10 días, fase 2 en 5, un retiro cada 5 días
    assert (x[:, 2] == 1).all() and (x[:, 3] == 1).all()
    assert (x[:, 5] == 20).all() and (x[:, 4] == 17).all()  # (100 - 15) / 5
    assert x[0, 1] == pytest.approx(17 * 4000.0)            # 80 % de 5.000 cada uno; el depósito vuelve con el primero


def test_pierde_siempre_y_limite_diario():
    x = _correr(np.full(50, -0.0201), np.full(50, -0.0201))  # -2,01 % por día: rompe el total el 5.º día, 20 veces en 100 días
    assert (x[:, 2] == 21).all() and x[0, 1] == pytest.approx(-21 * 579.0)
    y = _correr(np.full(50, 0.01), np.full(50, -0.051))      # el mínimo del día toca el límite diario aunque cierre en positivo
    assert (y[:, 2] == 101).all()


def test_tope_40_por_dia():
    p = np.full(50, 0.06)                                     # +6 % por día cuenta 4 %: fase 1 en 3 días, pero mínimo 4; fase 2: 2 % por día, 4 días
    assert (_correr(p, np.zeros(50))[:, 5] == 9).all()


def test_ruina_browniana():
    z = np.random.default_rng(3).choice([-0.0025, 0.0025], 400_000)   # simétrico: P(+10 % antes que -10 %) = 1/2
    x = _correr(z, np.minimum(z, 0), N=1500, H=4000, B=1, obj2=0.0)
    pasa = x[:, 3].sum() / (x[:, 2].sum() - 1500 * 0.5)
    assert 0.40 < pasa < 0.60
