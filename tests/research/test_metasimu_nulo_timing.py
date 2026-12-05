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


def test_timing_neto_descuenta_friccion():
    """Verifica que `timing_neto` resta el costo 1x que cancela el desplazamiento circular."""
    from edgelab.metasimu.nulo_timing import timing_neto

    # Si R_timing bruto = +0.02 pero el costo 1x es (R1 - R2) = +0.018, el timing neto operable es +0.002
    rt = np.array([0.02, 0.01, -0.005])
    r1 = np.array([0.012, 0.005, 0.001])
    r2 = np.array([-0.006, 0.001, 0.001])
    net = timing_neto(rt, r1, r2)
    assert np.allclose(net, np.array([0.002, 0.006, -0.005]))


def test_descomponer_causal_sin_leak_futuro():
    """Perturbar barras >= fin_idx no debe modificar ni un bit el timing/exposición causal <= fin_idx."""
    from edgelab.metasimu.nulo_timing import descomponer_causal

    r1 = _ret(n=600, drift=0.0002, seed=4)
    r2 = r1.copy()
    r2[350:] *= 10.0

    p1 = np.sign(np.r_[0.0, r1[:-1]])
    p2 = p1.copy()
    p2[350:] = -1.0

    _, tim1, exp1 = descomponer_causal(lambda p: np.r_[0.0, p[:-1]] * r1[: len(p)], p1, fin_idx=350, k=10, minimo=40)
    _, tim2, exp2 = descomponer_causal(lambda p: np.r_[0.0, p[:-1]] * r2[: len(p)], p2, fin_idx=350, k=10, minimo=40)
    assert np.array_equal(tim1, tim2)
    assert np.array_equal(exp1, exp2)
