import numpy as np

from edgelab.generador_prior.concentracion import concentracion, elegir_estadistico, estadistico, media_sin_top


def test_media_sin_top():
    y = np.arange(100, dtype=float)
    assert media_sin_top(y) == np.arange(95).mean()


def test_concentracion_dias():
    y = np.array([1.0] * 10 + [50.0])
    c = concentracion(y, dias=np.arange(11))
    assert c["frac_neto_top"] > 0.8 and c["frac_neto_5_dias"] > 0.8


def test_elegir_estadistico():
    rng = np.random.default_rng(0)
    assert elegir_estadistico(rng.standard_normal(2000))["estadistico"] == "media"
    assert elegir_estadistico(rng.standard_t(3, 2000))["estadistico"] == "media_recortada_5"
    assert elegir_estadistico(rng.standard_normal(200), hay_dias_de_noticia=True)["estadistico"] == "media_recortada_5"
    assert estadistico([1, 2, 3], "media") == 2.0
