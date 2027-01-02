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
