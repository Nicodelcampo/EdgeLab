import numpy as np
from edgelab.discovery import recuperacion_dr as R
from tests.research.test_regimen_v4 import _velas, _valida


def test_plantar_nulo_no_cambia():
    _, v = _velas(30, 2)
    assert R.plantar(v, 0., np.random.default_rng(0)) is v


def test_plantar_revierte_la_noche_y_respeta_velas():
    _, v = _velas(400, 3)
    z = R.plantar(v, 1.5, np.random.default_rng(1))
    _valida(z)
    noche = v[0, :, 885, 3] - v[0, :, 0, 0]
    dia = (z[0, :, -1, 3] - z[0, :, 885, 3]) - (v[0, :, -1, 3] - v[0, :, 885, 3])
    assert np.corrcoef(noche, dia)[0, 1] < -.5
    np.testing.assert_array_equal(z[1], v[1])
    np.testing.assert_array_equal(z[0, :, :885], v[0, :, :885])
