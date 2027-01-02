import math
from pathlib import Path

import pytest


@pytest.fixture
def model(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    import cancelar57

    return cancelar57


def test_cancelaciones(model):
    assert model.policy(1500, math.inf, 1000, 500) == "original"
    assert model.policy(1501, 2000, 1000, 500) == "fuera"
    assert model.policy(1501, 2001, 1000, 500) == "nueva"
    assert model.policy(1200, math.inf, None, 500) == "original"
    assert model.price(0.12345, 1, 1, 0) == pytest.approx(0.12343)
    assert model.price(0.12345, -1, 1, 0) == pytest.approx(0.12347)


def test_recepcion_no_anticipada(model):
    h = [
        [20000, 20100, 99, 101, 2, 2],
        [22500, 22600, "A", 98, 1],
        [24700, 24800, "A", 93, 1],
    ]

    def books(lag):
        return [
            [t, t + lag, [[99 if t < 21500 else 96, 20]], [[101, 20]]]
            for t in range(20000, 35000, 100)
        ]

    early = list(model.replay("X", h, books(50), 2))
    late = books(50)
    for row in late:
        if row[0] >= 21500:
            row[1] = row[0] + 900
    delayed = list(model.replay("X", h, late, 2))
    assert early[1][2] == 1 and early[1][10] == "nueva"
    assert delayed[1][10] == "original"


def test_umbral(model):
    from resumen57 import summarize

    data = model.pd.DataFrame(
        {
            "action": ["fuera", "original", "nueva"],
            "old": [10, 4, 7],
            "new": [None, None, 5],
            "alarm": [True, False, True],
            "lead": [800, None, 700],
            "delay": [500] * 3,
            "hit": [True] * 3,
        }
    )
    result = summarize(data)
    assert result["umbral_recotizar"] == 12
    assert result["ahorro_pareado"] == 1
