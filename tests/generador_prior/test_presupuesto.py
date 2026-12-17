from edgelab.generador_prior.presupuesto import Candidata, costo_evento_desvios, fdr_confirmacion, ordenar, potencia_a_alfa, potencia_mapa, prior


def test_fdr_formula():
    assert abs(fdr_confirmacion(0.05, 0.5, 0.1) - 0.045 / (0.045 + 0.05)) < 1e-12
    assert fdr_confirmacion(0.05, 0.0, 0.0) == 1.0


def test_prior_origen_reemplaza_tipo():
    a = Candidata("a", "regla", 0.8, origen="transferencia_misma_clase")
    b = Candidata("b", "regla", 0.8)
    assert prior(a) > prior(b)
    assert prior(Candidata("c", "economico", 0.8)) > prior(b)


def test_sin_potencia_clasifica_como_valor_esperado():
    r = ordenar([Candidata("x", "economico", 0.3)])
    assert r[0].calc["decision"] == "VALOR_ESPERADO"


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


def test_puerta_de_costo_antes_que_la_potencia():
    # VOLUMEN_REVERSION 2026-12-11, ZN: bruto 0,077 contra costo 0,129 por evento
    r = ordenar([Candidata("zn", "economico", 0.95, alfa=0.01, bruto_evento=0.077, costo_evento=0.129),
                 Candidata("ok", "economico", 0.95, alfa=0.01, bruto_evento=0.30, costo_evento=0.10)])
    d = {c.id: c.calc["decision"] for c in r}
    assert d == {"zn": "COSTO_ALTO", "ok": "CORRER"} and r[0].id == "ok"
    assert ordenar([Candidata("sin", "economico", 0.95, alfa=0.01)])[0].calc["decision"] == "CORRER"   # sin declarar no frena


def test_costo_evento_desvios():
    import pytest
    from edgelab import costos
    with pytest.raises(costos.CostoNoMedido):   # K33: un spread estimado no se usa sin pre-registro que lo declare
        costo_evento_desvios("QG", 3.0, 0.004)   # QG sigue estimado (6J se midió el 2026-12-17)
    with costos.estimados_permitidos("docs/research/volumen_reversion_20261211/PREREGISTRO.md"):
        c = costo_evento_desvios("6J", 0.0067, 0.004)
        assert abs(c - costos.friccion_rt_puntos("6J", "base") / 0.0067 / 0.004) < 1e-12 and c > 0


def test_calibracion_solo_endurece_la_puerta():
    # CARRY_FUTUROS 2026-12-12: con el bruto del paper (≈ 0,35 contra costo 0,04) pasaba; con el propio (0,052) no
    paper = Candidata("carry", "economico", 0.95, alfa=0.01, bruto_evento=0.35, costo_evento=0.0415)
    assert ordenar([paper])[0].calc["decision"] == "CORRER"
    cal = Candidata("carry", "economico", 0.95, alfa=0.01, bruto_evento=0.35, bruto_calibracion=0.052, costo_evento=0.0415)
    r = ordenar([cal])[0]
    assert r.calc["decision"] == "COSTO_ALTO" and r.calc["bruto_puerta"] == 0.052
    # una calibración alta no salva al bruto declarado bajo
    alta = Candidata("zn", "economico", 0.95, alfa=0.01, bruto_evento=0.077, bruto_calibracion=0.9, costo_evento=0.129)
    assert ordenar([alta])[0].calc["decision"] == "COSTO_ALTO"
    # sólo la calibración declarada también frena
    solo = Candidata("s", "economico", 0.95, alfa=0.01, bruto_calibracion=0.01, costo_evento=0.1)
    assert ordenar([solo])[0].calc["decision"] == "COSTO_ALTO"
