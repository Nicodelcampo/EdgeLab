import sys
from pathlib import Path
import numpy as np
import pandas as pd

D48 = Path(__file__).resolve().parent
sys.path.insert(0, str(D48))
from estudio48 import perfil, mascara_a5_desc


def test_perfil():
    lo = np.array([1, 2, 3, 4])
    hi = np.array([1, 2, 3, 5])
    v = np.array([10, 50, 40, 60])
    assert perfil(lo, hi, v, 1)
    assert not perfil(lo, hi, v, 2)


def test_pares():
    x = pd.read_csv(D48 / "FX_DIAS48.csv")
    assert x.sesion.is_unique and mascara_a5_desc(x.sesion).all()
    assert (x.puntas <= x.medio).all()
    assert np.allclose(x.sintetico5, x.AUDJPY5 + x.AUDUSD5, atol=2e-8, equal_nan=True)
    z = pd.read_csv(D48 / "YEN_DIAS48.csv")
    assert mascara_a5_desc(z.sesion).all()
    for par in ["EURJPY", "GBPJPY", "AUDJPY"]:
        a = z[par + "_puntas"].dropna()
        assert (a <= z.loc[a.index, par + "_medio"]).all()


def test_una_entrada():
    x = pd.read_csv(D48 / "CL_DIAS48.csv")
    assert x.sesion.is_unique and mascara_a5_desc(x.sesion).all()
    y = x[x.estado == "ok"]
    assert y.minuto.between(601, 720).all()
    r = (
        pd.read_csv(D48 / "UNION48.csv")
        .query("periodo=='reciente' and tramo=='inicio'")
        .iloc[0]
    )
    z = y[(y.sesion >= 20230101) & (y.sesion % 100 <= 4)]
    assert r.n == len(z) == 63 and np.isclose(r.bruto, z.bruto.mean())
