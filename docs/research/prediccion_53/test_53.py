import pytest

from edgelab.costos import taker_kxbtc15m_centavos as fee


def test_tarifa():
    assert fee(50) == 2
    assert fee(1) == fee(99) == 1
    with pytest.raises(ValueError):
        fee(100)
