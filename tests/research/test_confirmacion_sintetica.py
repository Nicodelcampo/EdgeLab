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


def _fila(mec, p, t1, t2, efecto=None, ok=True):
    d = dict(columna=0, p=p, m1_t=t1, m2_t=t2, mecanismo_max="X" if ok else "Y")
    return dict(mecanismo=mec, efecto=efecto, completo_ambos=dict(detalle=d))


def test_curva_umbral_mas_estricto_baja_falsos():
    filas = [_fila(None, .01, 1.5, .2) for _ in range(20)] + [_fila(None, .5, 1, 1) for _ in range(80)]
    filas += [_fila("m", .001, 2, 2, efecto=.074) for _ in range(30)] + [_fila("m", .2, 1, 1, efecto=.074) for _ in range(20)]
    filas += [_fila("m", .001, 2, 2, efecto=.5) for _ in range(50)]          # fuera del rango de efecto: no cuenta
    C.marcar_objetivo(filas, {"m": "X"})
    flojo, duro = C.curva_umbral(filas, .074, [(.05, 0.), (.005, 1.)])
    assert flojo["k_falsos"] == 20 and duro["k_falsos"] == 0
    assert flojo["plantados"] == 50 and duro["k_recupera"] == 30
    assert duro["razon_conservadora"] > flojo["razon_conservadora"]
    m = C.mejor_umbral([flojo, duro], .1, .04, mu_real=.074)
    assert m["alfa"] == .005


def test_centrar_y_falsos_reales_sin_ventaja():
    import numpy as np
    rng = np.random.default_rng(2)
    N = (rng.random((500, 4)) < .3).astype(float)
    M = (rng.normal(0, 1, (500, 4)) + .8) * N                     # ventaja fuerte en todas
    Mc = C.centrar(M, N)
    assert np.allclose(Mc.sum(0), 0) and np.all(Mc[N == 0] == 0)
    r = C.falsos_reales(M, N, .05, 0., 40, 3, sorteos=99)
    assert r["reps"] == 40 and r["confirmaciones"] <= 8          # sin la ventaja casi no confirma
