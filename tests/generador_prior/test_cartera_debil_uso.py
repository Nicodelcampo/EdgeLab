"""Integración de la cartera débil en el generador y el forward (cartera_debil_uso)."""
import numpy as np

from edgelab.generador_prior import cartera_debil as C
from edgelab.generador_prior import cartera_debil_uso as U
from edgelab.generador_prior import presupuesto as P


def _medida(id_, tipo, mu, n, rng, fric=0.1, dias=None):
    dias = np.arange(20200101, 20200101 + n) if dias is None else dias
    return U.Medida(P.Candidata(id=id_, tipo=tipo, potencia=0.2), rng.normal(mu, 1.0, n), dias, fric)


def test_elegibles_saca_solo_costo_alto_y_mantiene_las_sin_potencia():
    cs = [P.Candidata("a", "economico", 0.9), P.Candidata("b", "regla", 0.1),
          P.Candidata("c", "economico", 0.9, bruto_evento=0.1, costo_evento=0.1)]
    ids = [c.id for c in U.elegibles(cs)]
    assert ids == ["a", "b"] and cs[1].calc["decision"] == "VALOR_ESPERADO"   # SUBIR_N hasta MDE-A1 (2026-12-12)


def test_armar_cartera_tanda_chica_usa_bayes_con_pi_aprendido():
    rng = np.random.default_rng(0)
    e1 = _medida("e1", "economico", 0.08, 400, rng)
    r1 = U.Medida(P.Candidata(id="r1", tipo="regla", potencia=0.2), e1.x.copy(), e1.dia + 10_000, 0.1)   # mismos datos, otro tipo
    ms = [e1, r1, _medida("nula", "economico", -0.1, 400, rng)]
    filas = U.armar_cartera(ms, dd_max=1e9)                       # sin tope activo
    S, N = U._matrices(ms)
    m, se, n = C.media_y_error(S, N)
    fric = np.full(3, 0.1)
    pi = C.pi_aprendido(m, se, fric, n)
    ref = C.decision(m, se, n, fric, pi, np.array([np.var(x.x, ddof=1) for x in ms]), S)
    assert {f["regla"] for f in filas} == {"BAYES_APRENDIDO"} and filas[0]["pi"] == round(pi, 4)
    assert np.allclose([f["peso"] for f in filas], ref["pesos"]) and filas[0]["escala_tope"] == 1.0
    assert filas[0]["pi_tipo"] > filas[1]["pi_tipo"]                                       # el prior del tipo queda como información
    assert not filas[2]["opera"] and sum(f["peso"] for f in filas) <= 1 + 1e-12
    assert all(f["piso"] < 0 < f["techo"] for f in filas)


def test_armar_cartera_tanda_de_40_o_mas_confirma():
    rng = np.random.default_rng(4)
    ms = [_medida(f"i{j}", "economico", 0.0 if j else 0.35, 300, rng) for j in range(40)]
    filas = U.armar_cartera(ms, dd_max=1e9)
    S, N = U._matrices(ms)
    m, se, n = C.media_y_error(S, N)
    ref = C.pesos_confirma(m, se, np.full(40, 0.1), np.array([np.var(x.x, ddof=1) for x in ms]), S, N)
    assert {f["regla"] for f in filas} == {"CONFIRMA"}
    assert np.allclose([f["peso"] for f in filas], ref)
    assert filas[0]["opera"] and filas[0]["confirma"] and all(f["opera"] == f["confirma"] for f in filas)


def test_tope_de_riesgo_achica_toda_la_cartera_y_lee_la_config():
    rng = np.random.default_rng(5)
    ms = [_medida("a", "economico", 0.3, 400, rng), _medida("b", "economico", 0.3, 400, rng)]
    libre = U.armar_cartera(ms, dd_max=1e9)
    tope = U.armar_cartera(ms, dd_max=1.0)
    esc = tope[0]["escala_tope"]
    assert 0 < esc < 1 and np.allclose([f["peso"] for f in tope], [f["peso"] * esc for f in libre])
    assert U.dd_max_config() == 8.0 and U.dd_max_config(U.CONFIG_CARTERA.parent / "no_existe.json") == C.DD_MAX_R


def test_sin_muestra_suficiente_no_opera():
    rng = np.random.default_rng(1)
    assert not U.armar_cartera([_medida("corta", "economico", 0.5, 10, rng)])[0]["opera"]


def test_vigilar_celda_corta_la_que_pierde_y_deja_la_que_gana():
    rng = np.random.default_rng(2)
    pierde = U.vigilar_celda(rng.normal(-0.3, 1.0, 400), -4.0, 4.0)
    gana = U.vigilar_celda(rng.normal(0.3, 1.0, 400), -4.0, 4.0)
    assert pierde["estado"].startswith("SUSPENDER") and pierde["operadas"] < 400
    assert gana["estado"] == "OPERA" and gana["operadas"] == 400
    fuera = U.vigilar_celda(np.r_[np.zeros(5), 9.0, np.zeros(5)], -4.0, 4.0)
    assert fuera["estado"] == "LIMITE_VIOLADO" and fuera["operadas"] == 6 and "valor" not in fuera
