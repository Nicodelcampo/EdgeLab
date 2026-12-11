from edgelab.generador_prior.presupuesto import Candidata, fdr_confirmacion, ordenar, potencia_a_alfa, potencia_mapa, prior


def test_fdr_formula():
    assert abs(fdr_confirmacion(0.05, 0.5, 0.1) - 0.045 / (0.045 + 0.05)) < 1e-12
    assert fdr_confirmacion(0.05, 0.0, 0.0) == 1.0


def test_prior_origen_reemplaza_tipo():
    a = Candidata("a", "regla", 0.8, origen="transferencia_misma_clase")
    b = Candidata("b", "regla", 0.8)
    assert prior(a) > prior(b)
    assert prior(Candidata("c", "economico", 0.8)) > prior(b)


def test_puerta_de_potencia_antes_de_gastar():
    r = ordenar([Candidata("x", "economico", 0.3)])
    assert r[0].calc["decision"] == "SUBIR_N"


def test_baja_prior_y_orden():
    cs = ordenar([Candidata("regla", "regla", 0.9, alfa=0.05), Candidata("eco", "economico", 0.9, alfa=0.01),
                  Candidata("otra", "regla", 0.9, origen="transferencia_otra_clase")])
    d = {c.id: c.calc["decision"] for c in cs}
    assert d["eco"] == "CORRER" and cs[0].id == "eco"
    assert d["otra"] == "BAJA_PRIOR"


def test_presupuesto():
    cs = ordenar([Candidata(f"e{i}", "economico", 0.9, alfa=0.01, k_pruebas=2) for i in range(3)], presupuesto_k=4)
    assert [c.calc["decision"] for c in cs].count("FUERA_DE_PRESUPUESTO") == 1


def test_potencia_mapa():
    m = {"potencia": [{"escenario": "clase:FX", "eventos_por_mes": 1, "efecto_desvios": 0.1, "potencia": 0.42}]}
    assert potencia_mapa(m, "clase:FX", 1.0, 0.1) == 0.42
    assert potencia_mapa(m, "clase:FX", 4.0, 0.1) is None


def test_potencia_a_alfa():
    assert abs(potencia_a_alfa(0.8, 0.05) - 0.8) < 1e-9
    assert potencia_a_alfa(0.8, 0.005) < 0.5
