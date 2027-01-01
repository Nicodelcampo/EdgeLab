import sys
from pathlib import Path
import numpy as np
import pandas as pd

D47 = Path(__file__).resolve().parent
sys.path.insert(0, str(D47))
from medir47 import ruptura, mascara_a5_desc
from seguimiento47 import pasado


def test_esperar_cierre():
    h = np.array([5, 6])
    l = np.array([3, 4])
    assert ruptura(h, l, [6, 3, 7, 1]) == (3, 1)
    assert ruptura(h, l, [2, 7]) == (1, -1)
    assert ruptura(h, l, [np.nan, 7]) is None


def test_pasado():
    x = pd.DataFrame(
        dict(
            sesion=range(64),
            grupo=["control"] * 60 + ["pago"] * 2 + ["control"] * 2,
            medio=[1.0] * 60 + [0.0] * 4,
        )
    )
    r = pasado(x)
    assert r[:60].isna().all()
    assert np.allclose(r[60:63], 0.9)
    assert r.iloc[63] < 0.9


def test_integridad():
    x = pd.read_csv(D47 / "REGIMEN_DIAS47.csv")
    assert mascara_a5_desc(x.sesion).all()
    assert (x.acierto + x.call <= 1).all()
    assert (x.medio >= x.acierto).all()
    assert abs(1.9 * x.query("grupo=='pago'").acierto.mean() - 1 - 0.0992206) < 1e-6
    y = pd.read_csv(D47 / "CURVA_DIAS47.csv")
    assert mascara_a5_desc(y.sesion).all()
    assert np.allclose(y["120"], y.ruptura)
    assert np.allclose(y.ruptura.abs(), y.previa.abs())
