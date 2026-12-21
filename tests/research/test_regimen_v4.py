import numpy as np
import pytest

pytest.importorskip("edgelab.discovery.regimen_v3", reason="regimen_v3 es código local de Astra, sin publicar")
from edgelab.discovery import regimen_v4 as R


def _velas(n, seed):
    f = R.F.B.calendario(0)[1][::1380][:n]
    rng = np.random.default_rng(seed)
    x = np.rint(rng.normal(scale=2, size=(2, len(f), 1380)).cumsum(2) * 4) / 4 + 4000
    o = x + np.rint(rng.uniform(-1, 1, size=x.shape) * 4) / 4
    v = np.stack((o, np.maximum(o, x) + .25, np.minimum(o, x) - .25, x), axis=-1)
    return f, v


def _valida(z):
    assert np.all(z * 4 == np.round(z * 4))
    assert np.all(z[..., 1] >= np.maximum(z[..., 0], z[..., 3]))
    assert np.all(z[..., 2] <= np.minimum(z[..., 0], z[..., 3]))
    assert np.isfinite(R.V3.rasgos(z)).all()


def test_escalas_causales():
    f, v = _velas(70, 3)
    e = R.escalas(f, v)
    assert np.isnan(e[:, :, :20]).all()
    w = v.copy()
    w[:, 40:, :, 1] += 300
    np.testing.assert_array_equal(R.escalas(f, w)[:, :, :41], e[:, :, :41])


def test_perfil_movil_causal():
    f, v = _velas(70, 4)
    base = np.full((2, 46), 1 / 46)
    p = R.perfiles_moviles(f, v, base)
    w = v.copy()
    w[:, 50:, :, 3] += 50
    np.testing.assert_array_equal(R.perfiles_moviles(f, w, base)[:, :51], p[:, :51])
    np.testing.assert_allclose(np.linalg.norm(p, axis=2), 1)


def test_motores_forma_valida():
    f, v = _velas(110, 5)
    e = R.escalas(f, v)[:, :, 60:]
    z = R.remuestrear(f, v, e, np.random.default_rng(1))
    assert z.shape == (2, 50, 1380, 4)
    _valida(z)
    b = R.Parametrico(f, v, np.random.default_rng(2), df=4.)
    p = R.V3.previos(f, v)[:, 60:]
    z = b.simular(f[60:], v[:, 60:], p, np.random.default_rng(3))
    assert z.shape == (2, 50, 1380, 4)
    _valida(z)


def test_redondeo_estocastico_insesgado():
    v = np.full(200_000, .1)
    r = R.redondeo_estocastico(v, np.random.default_rng(0))
    assert set(np.unique(r)) <= {0., .25}
    assert abs(r.mean() - .1) < .005


def test_K28_calibracion_generador_parametrico():
    """K28: el generador reproduce, fuera de la grilla de ajuste (semilla nueva), los blancos con que se calibró:
    nivel del log-rango relativo a la escala previa, su dispersión entre días y la correlación ES/NQ de cuerpos."""
    f, v = _velas(110, 5)
    b = R.Parametrico(f, v, np.random.default_rng(2), df=4.)
    p = R.V3.previos(f, v)[:, 60:]
    ok = np.isfinite(p[0])
    z = b.simular(f[60:], v[:, 60:], p, np.random.default_rng(11))
    uz = np.log(R.V3.rangos(z)[:, ok] / p[:, ok]).mean(axis=0)
    assert abs(uz.mean() - b.u.mean()) < .1
    assert abs(uz.std() - b.sd_obj) / b.sd_obj < .3
    c = (z[..., 3] - z[..., 0]).reshape(2, -1)
    assert abs(np.corrcoef(c)[0, 1] - b.correl) < .05
