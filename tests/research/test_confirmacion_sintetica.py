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
    pytest.importorskip("edgelab.discovery.regimen_v3", reason="código local de Astra sin publicar")
    import numpy as np
    rng = np.random.default_rng(2)
    N = (rng.random((500, 4)) < .3).astype(float)
    M = (rng.normal(0, 1, (500, 4)) + .8) * N                     # ventaja fuerte en todas
    Mc = C.centrar(M, N)
    assert np.allclose(Mc.sum(0), 0) and np.all(Mc[N == 0] == 0)
    r = C.falsos_reales(M, N, .05, 0., 40, 3, sorteos=99)
    assert r["reps"] == 40 and r["confirmaciones"] <= 8          # sin la ventaja casi no confirma


def test_calibracion_detecta_metodo_optimista():
    ok = [dict(p_real=.9, potencia_rep=.8, falsos_rep=.05, confirma_rep=i < 15) for i in range(20)]
    mal = [dict(p_real=.9, potencia_rep=.8, falsos_rep=.05, confirma_rep=i < 3) for i in range(20)]
    assert C.rep_esperado(.9, .8, .05) == pytest.approx(.725)
    assert C.calibracion(ok)[0]["p_cola_baja"] > .2
    assert C.calibracion(mal)[0]["p_cola_baja"] < 1e-4


def test_veredicto_desde_archivos(tmp_path):
    pytest.importorskip("edgelab.discovery.regimen_v3", reason="código local de Astra sin publicar")
    import json
    import numpy as np
    filas = [_fila(None, .5, 1, 1) for _ in range(300)]
    filas += [_fila("m", .001, 2, 2, efecto=.074) for _ in range(60)] + [_fila("m", .3, 1, 1, efecto=.074) for _ in range(40)]
    for f in filas:
        f["completo_ambos"]["detalle"].update(m1_suma=1., m2_suma=1., n=50)
    (tmp_path / "s.json").write_text(json.dumps(dict(filas=filas)))
    rng = np.random.default_rng(4)
    N = (rng.random((800, 4)) < .3).astype(float)
    M = (rng.normal(0, 1, (800, 4)) + np.array([0, 0, .5, 0])) * N
    np.savez(tmp_path / "r.npz", M=M, N=N)
    v = C.veredicto_desde_archivos([str(tmp_path / "s.json")], str(tmp_path / "r.npz"), .01, .5, .1, .045, True,
                                   {"m": "X"}, reps_placebo=60, mu_real=.074)
    assert v["confirma_real"] and v["real"]["columna"] == 2
    assert v["decision"] in ("CONFIRMA", "INCLUIR_FRACCIONAL", "INSUFICIENTE")
    assert v["nulo_usado"] in ("sintetico", "placebo_real") and v["sintetico"]["plantados"] == 100


def test_prior_desde_replica():
    r = C.prior_desde_replica(25, 100, .5, 0.)
    assert r["prior"] == pytest.approx(.5) and r["prior_alto"] > .5
    r = C.prior_desde_replica(1, 2024, .25, .004)
    assert r["prior"] == 0. and 0 < r["prior_alto"] < .02


def test_umbral_inalcanzable_con_pocos_sorteos():
    assert C.alfa_minimo(399) == pytest.approx(.0025)
    assert C.alcanzable(.005, 399) and not C.alcanzable(.002, 399) and C.alcanzable(.002, 3999)
    filas = [_fila(None, .0025, 2, 2) for _ in range(10)] + [_fila("m", .0025, 2, 2, efecto=.074) for _ in range(10)]
    C.marcar_objetivo(filas, {"m": "X"})
    c = C.curva_umbral(filas, .074, [(.002, 0.), (.005, 0.)])
    assert c[0].get("inalcanzable") and not c[1].get("inalcanzable")
