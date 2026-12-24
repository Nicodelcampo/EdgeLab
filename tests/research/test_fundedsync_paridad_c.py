"""Reglas de llenado de `CapstoneGap` que reproducen las operaciones exportadas de NT8."""
from edgelab.research.fundedsyncstack.modulos_p_c_v_o import (
    _check_capstone_working_fill,
    _tick_mitad_arriba,
    _WorkingCapstoneOrder,
)


def _limitada(lado: int) -> _WorkingCapstoneOrder:
    return _WorkingCapstoneOrder(lado, "LIMIT", 100.0, 0.0, 1, 75.0, 125.0)


def test_limitada_exige_atravesar_y_no_mejora_con_la_apertura():
    assert _check_capstone_working_fill(_limitada(+1), 101.0, 102.0, 100.0) is None
    assert _check_capstone_working_fill(_limitada(+1), 98.0, 102.0, 97.0) == 100.0
    assert _check_capstone_working_fill(_limitada(+1), 98.0, 99.0, 97.0) == 99.0
    assert _check_capstone_working_fill(_limitada(-1), 99.0, 100.0, 98.0) is None
    assert _check_capstone_working_fill(_limitada(-1), 102.0, 103.0, 98.0) == 100.0


def test_medio_tick_sube():
    assert _tick_mitad_arriba(100.125, 0.25) == 100.25
    assert _tick_mitad_arriba(100.375, 0.25) == 100.5
