from pathlib import Path

import pandas as pd


def test_reglas(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    from adaptar58 import route

    assert route(pd.Series([10, 26, 50]), 16, 0.1, 8).tolist() == [
        "skip",
        "post",
        "take",
    ]


def test_sin_futuro(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    from adaptar58 import forecast

    days = pd.to_datetime(["2025-02-10"] * 40 + ["2025-02-11", "2025-02-18"])
    x = pd.DataFrame(
        {"fecha": days, "gross": [5] * 40 + [999, 999], "high_signal": False}
    )
    y = forecast(x)
    assert y.pred.tolist() == [5]
    assert y.history.tolist() == [40]
