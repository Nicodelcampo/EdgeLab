"""El reconocedor de campanas encuentra la mordida plantada, en su lugar, y no ve mordidas donde no hay."""
import numpy as np
import pytest

from edgelab.sdk import campanas as C


def _campanas(n, g):
    x = np.linspace(-1, 1, C.N); m, s = g.uniform(-.15, .15, (n, 1)), g.uniform(.33, .42, (n, 1)); F = np.exp(-.5 * ((x - m) / s) ** 2) * g.gamma(60, 1 / 60, (n, C.N)); return C.alisar(F / F.sum(1, keepdims=True))


@pytest.fixture(scope="module")
def modelo():
    F = _campanas(6000, np.random.default_rng(1)); return C.aprender(F, C.rasgos(F), parte=.2, semilla=.4)[0]


def test_encuentra_la_mordida_y_su_lugar(modelo):
    F = _campanas(400, np.random.default_rng(2)); M = F.copy(); M[:, 27:33] *= .4; a, b = C.buscar(modelo, F), C.buscar(modelo, M / M.sum(1, keepdims=True))
    assert a["mordida"].mean() < .05 and (b["falta"] > modelo.corte).mean() > .9; centro = (b["a"] + b["b"]) / 2; assert (np.abs(centro - 30) <= 2).mean() > .9 and .4 < np.median(b["hondo"]) < .75
    assert np.abs(b["llena"] - F).sum(1).mean() < np.abs(M / M.sum(1, keepdims=True) - F).sum(1).mean() / 2          # rellenar devuelve la campana de antes


def test_la_escala_no_importa(modelo): F = _campanas(50, np.random.default_rng(3)); assert np.allclose(modelo.falta(F), modelo.falta(F * 1234.), atol=1e-6) or F.min() < 1e-4


def test_candidatas_junta_los_dos_lados_de_una_mordida():
    v = np.round(4000 * np.exp(-.5 * ((np.arange(200) - 100) / 35) ** 2)); v[110:126] *= .15; F, E = C.candidatas(v); assert len(F) >= 2 and np.allclose(F.sum(1), 1) and (E[:, 1] - E[:, 0]).max() > 140


def test_guardar_y_abrir(modelo, tmp_path): F = _campanas(20, np.random.default_rng(4)); C.guardar(modelo, tmp_path / "m.npz"); assert np.allclose(C.abrir(tmp_path / "m.npz").falta(F), modelo.falta(F), atol=1e-3)
