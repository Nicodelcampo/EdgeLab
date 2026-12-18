"""Motor de fills pasivos: llena sólo según el modelo, el stop gana en empate, vence sin fill y sale por tiempo."""
import numpy as np
import pytest

from edgelab.research import fill_pasivo as FP

S = 1_000_000_000


@pytest.mark.parametrize("lado",[-1,1])
def test_orden_ventana_estricta_y_un_tick(lado):
    t = np.array([0,1,1,2,3,4,5])
    p = 100 + lado*np.array([2,-1,-1,2,0,-1,-1])
    args = dict(disponible_ns=0, latencia_ns=1, limite_ticks=100, lado=lado)
    r = FP.auditar_orden(t,p,vence_ns=4,**args)
    assert r["estado"] == "SOLO_TOQUE" and r["diferencia_ticks"] is None
    r = FP.auditar_orden(t,p,vence_ns=5,**args)
    assert r["j_toca"] == 4 and r["j_penetra"] == 5 and r["espera_ns"] == 3
    assert r["diferencia_ticks"] == -2
    assert FP.auditar_orden(t,p,vence_ns=6,**args)["estado"] == "SIN_COBERTURA"
    assert FP.auditar_orden(t,p,vence_ns=2,**args)["estado"] == "SIN_IMPRESIONES"
    with pytest.raises(ValueError):
        FP.auditar_orden(t[::-1],p,vence_ns=4,**args)


def _serie(p):
    p = np.asarray(p, float); return 1_700_000_000 * S + np.arange(len(p)) * S, p


def test_toca_llena_atraviesa_no():
    ts, px = _serie([105, 104, 103, 100.0, 101, 106, 112])                       # baja al límite 100 justo, rebota
    a = FP.operar(ts, px, 0, 7, 100.0, +1, 5.0, 5.0, 60, 0.25, "toca")
    assert a["llena"] and a["salida"] == "objetivo" and a["r_bruto"] == 1.0
    b = FP.operar(ts, px, 0, 7, 100.0, +1, 5.0, 5.0, 60, 0.25, "atraviesa")
    assert not b["llena"] and b["salida"] == "vencida"                           # nunca imprimió 99,75: la cola no se consumió


def test_atraviesa_y_stop_gana_en_empate_y_tiempo():
    ts, px = _serie([105, 99.5, 98, 94.0, 110])                                    # atraviesa, sigue y toca el stop
    r = FP.operar(ts, px, 0, 5, 100.0, +1, 5.0, 5.0, 60, 0.25, "atraviesa")
    assert r["llena"] and r["salida"] == "stop" and r["r_bruto"] == -1.0
    ts, px = _serie([95, 100.5, 101, 102.0, 101.5])                                # venta límite en 100, sale por tiempo
    r = FP.operar(ts, px, 0, 5, 100.0, -1, 5.0, 5.0, 2, 0.25, "atraviesa")
    assert r["llena"] and r["salida"] == "tiempo" and r["r_bruto"] == pytest.approx(-(102.0 - 100.0) / 5.0)


def test_orden_fuera_de_su_vida_no_llena():
    ts, px = _serie([105, 104, 103, 99.0, 98])
    assert not FP.operar(ts, px, 0, 3, 100.0, +1, 5.0, 5.0, 60, 0.25, "toca")["llena"]   # vence antes del tick 3


def test_mercado_entra_en_el_tick_y_stop_gana_en_empate():
    ts, px = _serie([100, 101, 103, 106.0])
    assert FP.operar_mercado(ts, px, 0, +1, 5.0, 5.0, 60) == dict(r_bruto=1.0, salida="objetivo")
    ts, px = _serie([100, 99, 94.0, 110])
    assert FP.operar_mercado(ts, px, 0, +1, 5.0, 5.0, 60)["salida"] == "stop"
    ts, px = _serie([100, 98, 97.0])
    assert FP.operar_mercado(ts, px, 0, -1, 5.0, 5.0, 60)["r_bruto"] == pytest.approx(0.6)   # venta a 100, sale por tiempo a 97
