import sys
from pathlib import Path
import numpy as np
import pandas as pd

D49 = Path(__file__).resolve().parent
sys.path.insert(0, str(D49))
from recortar49 import horas, dias, mascara_a5_desc
from medir49 import tabla


def test_londres():
    assert horas(20240105)[3].hour == 8
    assert horas(20240705)[3].hour == 7


def test_ausentes_pierden():
    x = pd.DataFrame(
        dict(
            sesion=[20230303] * 4,
            grupo=["pago"] * 4,
            reloj=["fix"] * 4,
            demora=[1, 2, 3, 6],
            medio=[1, 1, 0, np.nan],
            neto=[1, 1, 0, np.nan],
            spread=[1] * 4,
        )
    )
    v = next(tabla(x))
    assert v["n"] == 1 and v["wr"] == 0.5 and v["peor"] == -1


def test_una_fecha():
    a = pd.read_csv(D49 / "FX_DIAS49.csv")
    assert set(a.sesion) == set(dias().index)
    assert a.groupby(["sesion", "reloj"]).size().eq(4).all()
    assert not a.duplicated(["sesion", "reloj", "demora"]).any()
    assert (a.dropna().medio >= a.dropna().neto).all()
    z = pd.read_csv(D49 / "CARTERA_DIAS49.csv")
    assert z.sesion.nunique() == len(z) == 143
    assert np.allclose(z.mitad, (z.eur_ticks + z.usd_ticks) / 2)
    x = pd.read_csv(D49 / "CL_DIAS49.csv")
    assert mascara_a5_desc(x.sesion).all() and x.sesion.is_unique
    assert x.eficiencia.between(0, 1.000001).all()
