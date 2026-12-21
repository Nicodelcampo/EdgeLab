import numpy as np
import pytest

pytest.importorskip("edgelab.discovery.regimen_v3", reason="regimen_v3 es código local de Astra, sin publicar")
from edgelab.discovery import escenarios_realistas as E, recuperacion_dr as R


def _mundo(n=50, m=1380, seed=0):
    rng = np.random.default_rng(seed)
    c = 4000 + np.cumsum(rng.normal(0, .5, (2, n, m)), axis=2)
    c = np.rint(c * 4) / 4
    o = np.concatenate([c[:, :, :1], c[:, :, :-1]], 2)
    return np.stack([o, np.maximum(o, c), np.minimum(o, c), c], -1)


def test_plantar_vector_constante_igual_a_escalar():
    z = _mundo()
    a = R.plantar(z, .5, np.random.default_rng(1), activos=(0,))
    b = R.plantar(z, .5 * np.ones(z.shape[1]), np.random.default_rng(1), activos=(0,))
    assert np.array_equal(a, b)


def test_pesos_cero_no_tocan_la_sesion():
    z = _mundo()
    w = np.zeros(z.shape[1]); w[::2] = 1
    out = R.plantar(z, .7 * w, np.random.default_rng(2), activos=(0,))
    assert np.array_equal(out[0, 1::2], z[0, 1::2]) and not np.array_equal(out[0, ::2], z[0, ::2])


def test_pesos_por_escenario():
    z, rng = _mundo(), np.random.default_rng(3)
    cfg = dict(desde=0, corte=885)
    for nombre in ("persistente", "intermitente", "regimen_vol", "deterioro", "bloques", "condicionada"):
        w = E.pesos(nombre, z, cfg, (0,), rng)
        assert w.shape == (z.shape[1],) and (w >= 0).all()
    assert E.pesos("deterioro", z, cfg, (0,), rng)[-1] == 0
    assert 0 < E.pesos("regimen_vol", z, cfg, (0,), rng).mean() < 1


def test_deriva_sin_media_y_ohlc_coherente():
    z = _mundo()
    d = np.linspace(-.01, .01, z.shape[1])
    out = E._deriva(z, d)
    assert (out[..., 1] >= np.maximum(out[..., 0], out[..., 3])).all()
    assert (out[..., 2] <= np.minimum(out[..., 0], out[..., 3])).all()
