import math

import pytest

from edgelab.discovery import confirmacion_sintetica as C


def test_cotas_clopper_pearson_conocidas():
    assert C.cota(0, 300, .95, "alta") == pytest.approx(1 - .05 ** (1 / 300), abs=1e-6)   # regla del 3: ~0,00994
    assert C.cota(10, 10, .95, "baja") == pytest.approx(.05 ** (1 / 10), abs=1e-6)
    lo, hi = C.cota(222, 900, .95, "baja"), C.cota(222, 900, .95, "alta")
    assert lo < 222 / 900 < hi and hi - lo < .06


def test_posterior_y_razon_necesaria_son_inversas():
    lr = C.razon_necesaria(.02, .9)
    assert C.posterior(.02, lr) == pytest.approx(.9)
    assert C.posterior(.5, 1.) == pytest.approx(.5)


def test_nulos_necesarios():
    n = C.nulos_necesarios(.01)
    assert C.cota(0, n, .95, "alta") <= .01 < C.cota(0, n - 1, .95, "alta")


def test_veredicto_no_aplica_sin_transferencia():
    v = C.veredicto(.05, .9, 300, 1000, 0, 3000, True, compatible=False, placebo_real_ok=True)
    assert v["decision"] == "NO_APLICA"
    v = C.veredicto(.05, .9, 300, 1000, 0, 3000, True, compatible=True, placebo_real_ok=True)
    assert v["decision"] == "CONFIRMA" and v["posterior"] >= .9
    v = C.veredicto(.05, .9, 222, 900, 6, 300, True, compatible=True, placebo_real_ok=True)
    assert v["decision"] == "INSUFICIENTE"


def test_objetivo_canasta_valor_esperado_cero_y_pleno():
    o = C.objetivo_canasta(.04, mu_real=.074)
    assert C.valor_esperado(o["incluir"], .04, .074) == pytest.approx(0, abs=1e-12)
    assert C.valor_esperado(o["pleno"], .04, .074) == pytest.approx(.75 * .074)
    assert 0 < o["incluir"] < o["pleno"] < 1


def test_veredicto_canasta_incluye_fraccional():
    v = C.veredicto_canasta(.10, .04, 222, 900, 6, 300, True, True, True, mu_real=.074)
    assert v["decision"] == "INCLUIR_FRACCIONAL" and v["valor_esperado"] > 0
