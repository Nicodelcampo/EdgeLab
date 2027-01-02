import pytest

from edgelab.costos import taker_kxbtc15m_centavos as fee


def test_tarifa():
    assert fee(50) == 2
    assert fee(1) == fee(99) == 1
    with pytest.raises(ValueError):
        fee(100)


def test_friccion_all():
    from edgelab.costos import costo_all_bp

    assert costo_all_bp(1, 1, 0, 0, 1, 1) == 19
    assert costo_all_bp(1, 1, 3, 4, 1, 1) == 26


def test_extremos_all():
    from edgelab.costos import costo_all_bp, extremo_all_bp

    assert extremo_all_bp(1, 1, 2, 1, True) == 5.5
    assert extremo_all_bp(1, 1, 2, 1) == 12.5
    assert 2 * extremo_all_bp(1, 1, 2, 1) == costo_all_bp(1, 1, 4, 2, 1, 1)


def test_cobertura_cruce_estricto():
    import importlib.util
    from pathlib import Path

    spec = importlib.util.spec_from_file_location(
        "m56", Path(__file__).with_name("medir56.py")
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.vwap([[10, 1], [12, 1]], 2) == 11
    h = [[20000, 20100, 99, 101], [21500, 21600, "A", 99], [22000, 22100, "A", 98]]
    b = [[t, t + 50, [[99, 5]], [[101, 5]]] for t in range(20000, 37000, 100)]
    counts = {"X": [0, 0]}
    rows = list(mod.events("X", h, b, counts))
    assert counts["X"] == [2, 1]
    assert rows[0][3:6] == [22000, 22100, 100]
    assert abs(rows[0][-1] - 6.5) < 1e-8
