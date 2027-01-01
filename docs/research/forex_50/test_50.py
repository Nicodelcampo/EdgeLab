from pathlib import Path
import sys
import pandas as pd
import numpy as np

D50 = Path(__file__).resolve().parent
sys.path.insert(0, str(D50))
from fx50 import mascara_a5_desc, muestra
from recortar50 import horas50


def test_horarios():
    assert horas50(20240105)[1].hour == 8 and horas50(20240705)[1].hour == 7
    assert horas50(20240705)[0].minute == 55


def test_cruzada():
    b, a = muestra(
        np.array([1, 2, 3]),
        np.array([1.0, 3.0, 1.0]),
        np.array([2.0, 2.0, 2.0]),
        np.array([2]),
    )
    assert np.isnan(b[0]) and np.isnan(a[0])


def test_integridad():
    x = pd.read_csv(D50 / "EVENTOS50.csv.gz")
    assert mascara_a5_desc(x.sesion.unique()).all()
    assert not x.duplicated(["par", "sesion", "reloj", "h", "demora"]).any()
    v = x.dropna()
    assert (v.neto <= v.medio + 1e-7).all()
    y = x.query("grupo=='pago' and reloj=='fix' and h==300 and demora in [1,2,3,6]")
    assert y.groupby(["par", "sesion"]).size().eq(4).all()
    for par, ref in [("eurjpy", 0.07622378), ("usdjpy", 0.15594406)]:
        z = y[y.par == par]
        assert len(z) == 572 and abs(1.9 * (z.neto > 0).mean() - 1 - ref) < 1e-7
    a = pd.read_csv(D50 / "CL_DIAS50.csv")
    assert mascara_a5_desc(a.sesion).all() and a.sesion.is_unique
    assert a[a.sesion >= 20240412].curva.isna().all()
