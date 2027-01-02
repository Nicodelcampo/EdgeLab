from pathlib import Path

import pandas as pd

from edgelab.costos import friccion_funding59


def test_cronologia(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    from relativo59 import block, shift

    times = pd.to_datetime(
        [
            "2025-02-10 04:00",
            "2025-02-10 08:00",
            "2025-02-10 12:00",
            "2025-02-11 08:00",
        ],
        utc=True,
    )
    s = block(pd.Series([1, 2, 5, 10], index=times))
    assert s.tolist() == [3, 5, 10]
    assert shift(s, 1).iloc[1] == 3
    assert pd.isna(shift(s, 1).iloc[2])


def test_costos_relativos():
    assert friccion_funding59("bn", 1, 4) == 14
    assert friccion_funding59("bb", 1) == 15
