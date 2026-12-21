import numpy as np
import pytest

pytest.importorskip("edgelab.discovery.regimen_v3", reason="regimen_v3 es código local de Astra, sin publicar")
from edgelab.discovery import banco_dr as D
from tests.research.test_regimen_v4 import _velas, _valida


def test_choques_centrados_y_persistentes():
    u = D.choques(4000, .9, .2, np.random.default_rng(0), p_salto=.03, salto=.8)
    assert abs(np.median(u)) < 1e-12
    assert np.corrcoef(u[1:], u[:-1])[0, 1] > .8
    assert np.all(D.choques(50, 0., 0., np.random.default_rng(1)) == 0)


def test_mundo_valido_y_cola_cambia_colas():
    f, v = _velas(110, 7)
    e = D.V4.escalas(f, v)[:, :, 60:]
    q95 = []
    for c in (.3, 2.):
        z = D.mundo(f, v, e, dict(cola=c, rho=.5, sigma=.1), np.random.default_rng(3))
        _valida(z)
        r = D.V3.rangos(z)
        q95.append(np.percentile(r / np.median(r, axis=1, keepdims=True), 95))
    assert q95[1] > q95[0]


def test_validos_exige_historia_real():
    f, _ = _velas(80, 1)
    u = np.ones(80, bool); u[30] = False
    m = D.validos(f, u)
    assert not m[:20].any() and not m[30:51].any() and m[51]


def test_banda():
    mundos = [dict(a=float(i), b=dict(x=float(i))) for i in range(100)]
    r = D.banda(dict(a=50., b=dict(x=200.)), mundos)
    assert r == {"a": True, "b|x": False}
