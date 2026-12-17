"""Enmienda propuesta LECTURA-A1: la pregunta 1 (¿gana neto?) decide; la pregunta 2 (¿de dónde?) clasifica y no mata.

Casos que la lectura de una sola pregunta leía mal: una prima que gana pero no le gana al placebo de momento (antes: descartada; ahora:
OPERAR_LO_MAS_SIMPLE), y una serie que «gana» sobre los mismos datos con que se eligió (antes podía promoverse; ahora: TRIAJE)."""
import numpy as np

from edgelab.research import lectura_dos_preguntas as L


def _serie(sharpe, meses, semilla):
    r = np.random.default_rng(semilla).normal(0, 1, meses)
    r = (r - r.mean()) / r.std(ddof=1)
    return r + sharpe / np.sqrt(12)                      # Sharpe anual exacto = sharpe


def test_prima_que_no_le_gana_al_placebo_se_opera_en_su_forma_simple():
    fam = L.leer_familia({"PRIMA": _serie(1.2, 120, 1), "RUIDO": _serie(0.0, 120, 2)}, no_usados_para_elegir=True)
    assert fam["PRIMA"]["estado"] == "GANA" and fam["RUIDO"]["estado"] != "GANA"
    f = L.pregunta_fuente(1.2, placebos_direccion=np.full(200, -0.1), placebos_momento=np.full(200, 1.5), exposicion_equivalente=1.3)
    assert f["fuente"] == "LADO" and f["lo_simple_rinde_igual_o_mas"]
    assert L.decidir(fam["PRIMA"], f, prior_economico=True) == "OPERAR_LO_MAS_SIMPLE"


def test_acierto_real_se_opera_como_regla():
    g = L.leer_familia({"A": _serie(1.2, 120, 3)}, no_usados_para_elegir=True)["A"]
    f = L.pregunta_fuente(1.2, placebos_direccion=np.zeros(200), placebos_momento=np.linspace(-0.5, 0.6, 200), exposicion_equivalente=0.4)
    assert f["fuente"] == "ACIERTO" and L.decidir(g, f, prior_economico=True) == "OPERAR_REGLA"


def test_datos_usados_para_elegir_nunca_dan_gana():
    g = L.leer_familia({"A": _serie(2.0, 120, 4)}, no_usados_para_elegir=False)["A"]
    assert g["estado"] == "TRIAJE" and L.decidir(g, {"fuente": "ACIERTO"}, prior_economico=True) == "TRIAJE"


def test_no_gana_solo_con_potencia_y_no_concluyente_va_a_forward_si_hay_prior():
    corto = L.leer_familia({"A": _serie(0.0, 24, 5)}, no_usados_para_elegir=True)["A"]       # 2 años: IC ancho, no refuta
    assert corto["estado"] == "NO_CONCLUYENTE" and corto["ic90"][1] >= L.SHARPE_UTIL
    assert L.decidir(corto, {"fuente": "EXPOSICION"}, prior_economico=True) == "FORWARD_LO_MAS_SIMPLE"
    assert L.decidir(corto, {"fuente": "ACIERTO"}, prior_economico=True) == "FORWARD_REGLA"
    assert L.decidir(corto, {"fuente": "EXPOSICION"}, prior_economico=False) == "DESCARTAR"
    largo = L.leer_familia({"A": _serie(-0.4, 360, 6)}, no_usados_para_elegir=True)["A"]     # 30 años negativos: IC debajo de lo útil
    assert largo["estado"] == "NO_GANA" and L.decidir(largo, {"fuente": "ACIERTO"}, prior_economico=True) == "DESCARTAR"


def test_bh_es_de_la_familia_y_mde_al_nivel_corregido():
    muchas = {f"R{i}": _serie(0.0, 120, 10 + i) for i in range(40)}; muchas["P"] = _serie(0.75, 120, 99)
    fam = L.leer_familia(muchas, no_usados_para_elegir=True)
    assert sum(e["estado"] == "GANA" for e in fam.values()) <= 2
    assert L.mde_sharpe(105, 0.10 / 3) > L.mde_sharpe(105, 0.10) > L.mde_sharpe(420, 0.10)
    assert abs(L.mde_sharpe(105, 0.10 / 3) - 0.90) < 0.05                 # el MDE declarado en el pre-registro del catálogo v5


def test_decidir_exige_estado_y_no_opera_lo_ya_usado():
    import numpy as np
    import pytest
    from edgelab.research import lectura_dos_preguntas as L
    r = np.random.default_rng(1).normal(0.02, 0.03, 120)
    with pytest.raises(ValueError):
        L.decidir(L.pregunta_gana(r, no_usados_para_elegir=False), {"fuente": "ACIERTO"}, prior_economico=True)
    g = dict(L.pregunta_gana(r, no_usados_para_elegir=False), estado="GANA")     # estado forzado a mano
    assert L.decidir(g, {"fuente": "ACIERTO"}, prior_economico=True) == "TRIAJE"


def test_potencia_siguiente_y_calendario():
    from edgelab.research import lectura_dos_preguntas as L
    bl = L.meses_por_bloque("2021-01", "2026-09")
    assert sum(bl.values()) == 69 and bl["DESC"] == 39 and "TERMINAL" not in bl      # CRIPTO_INTRADIA_20261212 midió 39 meses DESC
    assert L.meses_por_bloque("2026-09", "2026-10").get("TERMINAL") == 1
    r = L.potencia_siguiente(1.0, 39, 12)
    assert 0.5 < r["t_esperado"] < 0.6 and r["potencia_encogida"] < r["potencia"] < 0.5
    assert L.potencia_siguiente(4.0, 39, 39)["potencia"] > 0.95
