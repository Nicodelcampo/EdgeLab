import numpy as np
import pandas as pd

from edgelab.metasimu.nulo_timing import descomponer, descomponer_pesos, desplazar


def _ret(n=3000, drift=0.0005, seed=0):
    return np.random.default_rng(seed).normal(drift, 0.01, n)


def test_regla_siempre_comprada_es_toda_exposicion():
    r = _ret()
    total, timing, expo = descomponer(lambda p: np.r_[0.0, p[:-1]] * r, np.ones(len(r)))
    assert abs(np.nansum(timing)) < 1e-9 and np.nansum(expo) > 0


def test_regla_que_conoce_el_futuro_es_todo_timing():
    r = _ret(drift=0.0)
    pos = np.sign(np.r_[r[1:], 0.0])          # mira el retorno siguiente: timing perfecto, exposición media ≈ 0
    total, timing, expo = descomponer(lambda p: np.r_[0.0, p[:-1]] * r, pos)
    assert np.nansum(timing) > 10 * abs(np.nansum(expo))


def test_desplazar_conserva_exposicion_y_pesos():
    W = pd.DataFrame(np.random.default_rng(1).normal(size=(500, 3)), columns=list("abc"))
    assert np.allclose(desplazar(W.to_numpy(), 77).sum(axis=0), W.to_numpy().sum(axis=0))
    R = pd.DataFrame(np.random.default_rng(2).normal(0, 0.01, (500, 3)), columns=list("abc"))
    tot, tim, exp = descomponer_pesos(lambda w: (w.shift(1).fillna(0.0) * R).sum(axis=1).to_numpy(), W, k=5)
    assert np.allclose(tot, tim + exp, equal_nan=True)
