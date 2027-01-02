"""Guarda de `sdk.desvio`: el rebote entre puntas no es ganancia y ninguna posición mira el futuro."""
import numpy as np
import pytest

from edgelab.sdk.desvio import medir, posiciones

FECHAS = np.array([int(str(x).replace("-", "")) for x in np.arange("2012-01-02", "2020-01-01", dtype="datetime64[D]")])


def _puntas():
    """Precio quieto que cierra a veces en una punta y a veces en la otra: no hay nada que ganar."""
    e = np.random.default_rng(1).choice([-.01, .01], (len(FECHAS), 8)); return e, np.diff(e, axis=0, prepend=e[:1])


def test_el_salto_entre_puntas_no_se_cobra():
    e, R = _puntas(); s = medir(posiciones(e, .009, .0, 5), R, 0., FECHAS)
    assert abs(s["bruto"]) < .1
    H = np.zeros_like(e); H[1:] = np.where(e[:-1] < 0, 1., -1.)                # el error: operar en el mismo cierre que avisa
    assert (H * R).sum() / len(e) / 8 > .009


def test_exige_esperar():
    with pytest.raises(ValueError): posiciones(np.zeros((5, 1)), 1, 0, 3, espera=0)


def test_el_futuro_no_cambia_lo_ya_decidido():
    Z = np.random.default_rng(2).normal(size=(300, 4)); W = Z.copy(); W[200:] = 9.
    assert (posiciones(Z, 1, .2, 9)[:202] == posiciones(W, 1, .2, 9)[:202]).all()


def test_cobra_un_desvio_que_vuelve_despacio():
    rng = np.random.default_rng(3); z = np.zeros((len(FECHAS), 4))
    for t in range(1, len(z)): z[t] = .9 * z[t - 1] + rng.normal(0, .01, 4)
    s = medir(posiciones(z, .03, .005, 30), np.diff(z, axis=0, prepend=z[:1]), .002, FECHAS, rng, 100)
    assert s["neto"] > 1 and s["t"] > 3 and s["p_azar"] < .05
