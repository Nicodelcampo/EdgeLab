import pytest
from edgelab import costos
from edgelab.autopilot import friccion

LEGACY = {"ES": 3.55, "MES": 4.62, "6E": 4.16, "NQ": 6.18, "GC": 6.05, "MNQ": 7.91}   # REFERENCIA_COSTOS §4, tabla literal previa de friccion.py


def test_reproduce_la_tabla_documentada_y_no_cambia_el_autopilot():
    assert friccion.FRICCION_RT_TICKS == LEGACY
    for k, v in LEGACY.items():
        assert costos.friccion_rt_ticks(k) == pytest.approx(v, abs=0.006)


def test_escenarios_y_unidades():
    b = costos.friccion_rt_ticks("NQ")
    assert costos.friccion_rt_ticks("NQ", "adverso") == pytest.approx(b + 2)
    assert costos.friccion_rt_ticks("NQ", "severo") == pytest.approx(b + 4)
    assert costos.friccion_rt_ticks("NQ", "ideal") == 0.0
    assert costos.friccion_rt_ticks("NQ", incluye_spread=False) == pytest.approx(b - 3.03)
    assert costos.friccion_rt_puntos("NQ") == pytest.approx(b * 0.25)
    assert costos.friccion_rt_usd("ES") == pytest.approx(costos.friccion_rt_ticks("ES") * 12.5)
    assert costos.friccion_rt_ticks("ES", criterio="min") < costos.friccion_rt_ticks("ES")


def test_no_transporta_costos_entre_instrumentos():
    with pytest.raises(costos.CostoNoMedido):
        costos.friccion_rt_ticks("QG")          # spread sin medir (6J se midió el 2026-12-17)
    with pytest.raises(costos.CostoNoMedido):
        costos.friccion_rt_ticks("EURUSD")      # spot: no está en la tabla
    assert costos.desglose("QG")["friccion_rt_ticks"] is None


def test_swap_overnight_y_carry_venue():
    sw = costos.swap_overnight_r(precio_entrada=100.0, atr_entrada=1.0, dias_calendario=3.65, tasa_rf=0.0415, recargo_broker=0.0250)
    assert sw == pytest.approx(0.0665, abs=1e-6)
    assert costos.swap_overnight_r(precio_entrada=100.0, atr_entrada=0.0, dias_calendario=3.0) == 0.0
    c_fut = costos.carry_anual_venue("ibkr_futuros", apalancamiento_medio=0.5, tasa_rf=0.04)
    c_cfd = costos.carry_anual_venue("cfd_personal", apalancamiento_medio=0.5, tasa_rf=0.04, recargo_cfd=0.025)
    assert c_fut > 0.0 and c_cfd < 0.0 and c_fut > c_cfd



def test_costos_al_conserva_el_spread_de_lo_ya_registrado():
    hoy = costos.friccion_rt_ticks("NG")
    with costos.costos_al("2026-12-12"), costos.estimados_permitidos("prueba"): assert abs(costos.friccion_rt_ticks("NG") - hoy - 0.93) < 1e-9
    with costos.costos_al("2026-12-12"), pytest.raises(costos.CostoNoMedido): costos.friccion_rt_ticks("NG")      # entonces era un estimado
    with costos.costos_al("2026-12-17"): assert costos.friccion_rt_ticks("NG") == hoy
    assert costos.friccion_rt_ticks("NG") == hoy
