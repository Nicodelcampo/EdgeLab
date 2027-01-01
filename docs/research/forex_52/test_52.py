import sys
from pathlib import Path
import pandas as pd
import numpy as np

D52 = Path(__file__).resolve().parent
sys.path.insert(0, str(D52))
from medir52 import horario, mascara_a5_desc


def test_relojes():
    d = pd.Index([20241101, 20241105])
    assert pd.to_datetime(horario(d, "tokio"), utc=True).strftime("%H:%M").tolist() == [
        "06:00",
        "06:30",
    ]
    s = pd.Index([20240105, 20240705])
    assert pd.to_datetime(horario(s, "sydney"), utc=True).strftime(
        "%H:%M"
    ).tolist() == ["05:11", "06:11"]


def test_una_por_dia():
    x = pd.read_csv(D52 / "EVENTOS52.csv")
    assert mascara_a5_desc(x.sesion.unique()).all()
    assert not x.duplicated(["sesion", "lugar", "h", "clase"]).any()
    assert (x.medio >= x.m05).all()
    z = pd.read_csv(D52 / "MESES52.csv")
    assert (z.groupby(["lugar", "h"]).size() == 25).all()
    for _, g in z.groupby(["lugar", "h"]):
        assert (g.n - g.extras).sum() == 136
        assert np.isclose((g.base - g.incremento).sum() / 136, 0.1944853)


def test_aporte_y_control():
    a = pd.read_csv(D52 / "APORTE52.csv")
    assert (a.base + a.extra == a.n).all()
    assert len(a) == 13 and a.extra.sum() == 43
    f = pd.read_csv(D52 / "FECHAS52.csv")
    assert mascara_a5_desc(f.sesion).all() and f.sesion.is_unique
    assert np.allclose(f.ev, f.AUDJPY0)
    assert len(f[f.sesion >= 20241105]) == 65
