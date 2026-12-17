"""Conversor m1_history -> parquet canónico: hora de apertura, roll del líder y nada de la sesión sellada."""
import pandas as pd

from edgelab.research import m1_history as M


def _csv(d, nombre, tiempos, px):
    d.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(dict(time_utc=tiempos, open=px, high=px, low=px, close=px, volume=1)).to_csv(d / nombre, index=False)


def test_lider_apertura_y_sellado(tmp_path):
    _csv(tmp_path / "XX_09-26", "202609.m1.utc.csv", ["2026-09-01T14:01:00Z", "2026-09-30T20:00:00Z", "2026-09-30T22:01:00Z"], [1.0, 2.0, 3.0])
    _csv(tmp_path / "XX_12-26", "202609.m1.utc.csv", ["2026-09-01T14:01:00Z", "2026-09-30T20:00:00Z"], [9.0, 8.0])
    s = M.serie_lider("XX", tmp_path)
    assert s.index.name == "datetime" and s.index[0] == pd.Timestamp("2026-09-01 14:00")
    assert s.loc["2026-09-01 14:00", "close"] == 1.0                     # septiembre todavía es del 09-26
    assert s.loc["2026-09-30 19:59", "close"] == 8.0                     # después del roll (10-sep) manda el 12-26
    assert s.index.max() < pd.Timestamp("2026-09-30 22:00")              # la sesión 2026-10-01 no entra
