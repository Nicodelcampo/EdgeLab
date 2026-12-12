import numpy as np

from edgelab.generador_prior import cartera_debil as C


def test_posterior_sin_dato_vuelve_al_prior_y_con_dato_fuerte_lo_sigue():
    p = C.posterior_mezcla([0.0], [1e6], [0.03], 0.10)
    assert abs(p["p_real"][0] - 0.10) < 1e-6
    assert abs(p["media"][0] - (0.10 * C.MU_REAL - 0.9 * 0.03)) < 1e-6
    f = C.posterior_mezcla([0.12, -0.03], [0.01, 0.01], [0.03, 0.03], 0.10)
    assert f["p_real"][0] > 0.99 and abs(f["media"][0] - 0.12) < 0.01
    assert f["p_real"][1] < 0.01 and f["media"][1] < 0


def test_e_futilidad_reproduce_eproceso():
    EProceso = C._secuencial().EProceso
    x = np.random.default_rng(3).normal(-0.05, 0.5, 200).clip(-1.4, 1.9)
    ep = EProceso(0.0, -1.5, 2.0, "menor")
    ref = np.array([ep.agregar(v) for v in x])
    assert np.allclose(C.e_futilidad(x, -1.5, 2.0), ref, rtol=1e-12)


def test_freno_corta_lo_que_pierde_y_deja_lo_que_gana():
    rng = np.random.default_rng(5)
    malo = rng.normal(-0.3, 0.5, 400).clip(-1.4, 1.9)
    bueno = rng.normal(0.2, 0.5, 400).clip(-1.4, 1.9)
    k, motivo = C.corte_freno(malo, -1.5, 2.0)
    assert motivo is not None and k < 400
    assert C.corte_freno(bueno, -1.5, 2.0) == (400, None)
    assert C.corte_freno(np.array([0.1, 5.0, 0.1]), -1.5, 2.0) == (2, "LIMITE_VIOLADO")


def test_pesos_topes_y_correlacion():
    post = dict(media=np.array([0.2, 0.2, 0.01, -0.05]), var=np.zeros(4))
    S = np.vstack([np.sin(np.arange(50)), np.sin(np.arange(50)) + 1e-3, np.cos(np.arange(50)), np.ones(50)])
    w = C.pesos(post, np.ones(4), S)
    assert w[0] == C.PESO_MAX and w[1] == 0 and 0 < w[2] < C.PESO_MAX and w[3] == 0
    assert C.escalar(np.full(10, 1.0)).sum() <= 1 + 1e-12
    wi = C.pesos(post, np.ones(4), S, igual=True)
    assert abs(wi.sum() - w.sum()) < 1e-12 and wi[0] == wi[2]


def test_pi_aprendido_recupera_la_tasa_de_la_tanda():

    rng = np.random.default_rng(7)
    k, se, fric = 4000, 0.02, 0.03
    real = rng.random(k) < 0.05
    mu = np.where(real, rng.normal(C.MU_REAL, C.TAU_REAL, k), -fric)
    m = mu + rng.normal(0, se, k)
    pi = C.pi_aprendido(m, np.full(k, se), np.full(k, fric), np.full(k, 100))
    assert 0.03 < pi < 0.08
    assert C.pi_aprendido(m, np.full(k, se), np.full(k, fric), np.full(k, 5)) == 0.10   # sin dato: el prior fijo


def test_regla_por_tanda_y_bh_igual_al_banco():
    from edgelab.discovery import banco_plantado as BP
    assert C.regla_por_tanda(20) == "BAYES_APRENDIDO" and C.regla_por_tanda(39) == "BAYES_APRENDIDO"
    assert C.regla_por_tanda(40) == "CONFIRMA" and C.regla_por_tanda(160) == "CONFIRMA"
    ps = np.random.default_rng(3).uniform(0, 0.2, 50)
    assert (C._bh(ps, 0.1) == BP._bh(ps, 0.1)).all()


def test_confirma_y_tope_de_riesgo():
    rng = np.random.default_rng(5)
    k, d = 40, 400
    N = (rng.random((k, d)) < 0.3).astype(float)
    S = N * rng.normal(0, 1, (k, d)); S[0] += N[0] * 0.6        # una sola idea con ventaja clara
    m, se, n = C.media_y_error(S, N)
    conf = C.confirma(m, se, S, N)
    assert conf[0] and conf.sum() <= 3
    w = C.pesos_confirma(m, se, np.full(k, 0.02), np.ones(k), S, N)
    assert w[0] > 0 and w.sum() <= 1 + 1e-12
    w2, esc = C.tope_riesgo(w, S, dd_max=1e9, k_dd=2.0)
    assert esc == 1.0 and np.allclose(w2, w)
    w3, esc3 = C.tope_riesgo(w, S, dd_max=0.5, k_dd=2.0, holgura=1.0)
    assert 0 < esc3 < 1 and np.isclose(2.0 * C.sd_diaria(w3, S) * np.sqrt(C.HORIZONTE_SESIONES), 0.5)
    assert np.isclose(C.k_dd_tanda(20), C.K_DD_TANDA[20]) and np.isclose(C.k_dd_tanda(500), C.K_DD_TANDA[160])
    assert C.K_DD_TANDA[80] > C.k_dd_tanda(100) > C.K_DD_TANDA[160]
    w4, _ = C.tope_riesgo(w, S, dd_max=0.5, holgura=1.0)        # por defecto, el multiplicador de la tanda (40 filas)
    assert np.isclose(C.k_dd_tanda(40) * C.sd_diaria(w4, S) * np.sqrt(C.HORIZONTE_SESIONES), 0.5)
    w5, _ = C.tope_riesgo(w, S, dd_max=0.5, k_dd=2.0, holgura=1.44)   # la holgura sólo mueve el objetivo: 1,44 × dd_max
    assert np.isclose(2.0 * C.sd_diaria(w5, S) * np.sqrt(C.HORIZONTE_SESIONES), 0.72)
    w6, _ = C.tope_riesgo(w, S, dd_max=0.5, k_dd=2.0)                 # sin holgura, la de la constante HOLGURA_TOPE
    assert np.isclose(2.0 * C.sd_diaria(w6, S) * np.sqrt(C.HORIZONTE_SESIONES), 0.5 * C.HOLGURA_TOPE)
