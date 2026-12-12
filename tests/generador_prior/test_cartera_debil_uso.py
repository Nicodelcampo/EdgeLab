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


def test_armar_cartera_es_la_regla_medida_con_pi_por_candidata():
    rng = np.random.default_rng(0)
    e1 = _medida("e1", "economico", 0.08, 400, rng)
    r1 = U.Medida(P.Candidata(id="r1", tipo="regla", potencia=0.2), e1.x.copy(), e1.dia + 10_000, 0.1)   # mismos datos, otro tipo
    ms = [e1, r1, _medida("nula", "economico", -0.1, 400, rng)]
    filas = U.armar_cartera(ms)
    S, N = U._matrices(ms)
    m, se, n = C.media_y_error(S, N)
    pi = np.array([P.prior(x.candidata) for x in ms])
    ref = C.decision(m, se, n, np.full(3, 0.1), pi, np.array([np.var(x.x, ddof=1) for x in ms]), S)
    assert np.allclose([f["peso"] for f in filas], ref["pesos"])
    assert filas[0]["pi"] > filas[1]["pi"] and filas[0]["p_real"] > filas[1]["p_real"]     # el prior del tipo pesa
    assert not filas[2]["opera"] and sum(f["peso"] for f in filas) <= 1 + 1e-12
    assert all(f["piso"] < 0 < f["techo"] for f in filas)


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
