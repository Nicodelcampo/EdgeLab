from pathlib import Path

import pandas as pd


def test_contexto_y_faltantes(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    from contexto60 import classify

    frame = pd.DataFrame(
        {
            "signal": [12, -12, 12, 12, 12, 12, 12],
            "oi0": [10] * 7,
            "oi1": [9, 9, 9, 10, 9, None, 9],
            "vol": [10] * 6 + [0],
            "buy": [6, 4, 5, 7, 4, 7, 0],
        }
    )
    result = classify(frame)
    assert result.filtro.tolist() == [True, True, False, False, False]
    assert result.index.tolist() == list(range(5))
