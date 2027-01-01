"""Controles de integridad de la tanda 45, sólo DESC."""

from pathlib import Path
import sys
import pandas as pd
import numpy as np

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
from binarias import cotizar, calendario
from preparar import mascara_a5_desc, Q
from estres import stress
from edgelab.research.holdout_ventanas import ultima_consumida


def test_fuentes():
    x = pd.read_csv(D / "SALUD45.csv")
    assert set(x.que) == set(Q.FUTUROS_16)
    assert x.fallas.eq("[]").all()
    for file in ["YEN45.csv", "CL_OPS45.csv.gz", "FX_OPS45.csv.gz"]:
        assert mascara_a5_desc(
            pd.read_csv(D / file, usecols=["sesion"]).sesion.unique()
        ).all()
    assert ultima_consumida("M2_WMR_DAILY_PREFIX") >= 20260930


def test_hora():
    ts = np.array([1, 3, 4]) * 10**9
    b = np.array([2.0, 4.0, 7.0])
    a = np.array([3.0, 5.0, 6.0])
    assert cotizar(ts, b, a, 2 * 10**9, 5) == 5000000
    assert np.isnan(cotizar(ts, b, a, 4 * 10**9, 5))
    assert np.isnan(cotizar(ts, b, a, 12 * 10**9, 5))
    assert calendario()[0] != calendario()[1]


def test_sensibilidad():
    x = pd.DataFrame(stress(pd.read_csv(D / "FX_OPS45.csv.gz")))
    assert (x.peor <= x.ev80 + 1e-8).all()
    assert (x.groupby(["par", "cal", "grupo"]).ev80.diff().dropna() <= 0).all()
    assert (
        x.to_csv(index=False, float_format="%.6f") == (D / "ESTRES45.csv").read_text()
    )


def test_calendario():
    z = pd.read_csv(D / "CL_OPS45.csv.gz")
    assert not z.duplicated(["fila", "reloj", "sesion"]).any()
    assert z.fila.nunique() == 16
    assert ((z.sesion % 100 <= 4) == (z.tramo == "inicio")).all()
    assert ((z.sesion % 100 >= 26) == (z.tramo == "fin")).all()
    x = pd.read_csv(D / "YEN45.csv").set_index("sesion")
    assert x.loc[[20230309, 20231207], "empalme"].all()
