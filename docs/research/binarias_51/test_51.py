from pathlib import Path
import sys
import pandas as pd
import numpy as np
import pytest

D51 = Path(__file__).resolve().parent
sys.path.insert(0, str(D51))
from medir51 import primero, mascara_a5_desc
from demo51 import auditar


def test_primero():
    b, _ = primero(
        np.array([1, 3, 4]),
        np.array([1.0, 2.0, 3.0]),
        np.array([1.0, 2.0, 3.0]),
        np.array([1, 2, 4]),
    )
    assert list(b[:2]) == [2e6, 2e6] and np.isnan(b[2])


def test_muestras():
    x = pd.read_csv(D51 / "DIAS51.csv")
    assert mascara_a5_desc(x.sesion.unique()).all()
    assert not x.duplicated(["regla", "modo", "sesion"]).any()
    q = x.query("modo=='publico'")
    assert len(q) == 608 and (q.grupo == "pago").sum() == 175
    y = pd.read_csv(D51 / "MESES51.csv").pivot(
        index="mes", columns="serie", values="dias"
    )
    assert ((y.usd_pago + y.no_pago) == y.union).loc[y.union.notna()].all()


def test_demo():
    y = (
        pd.read_csv(D51 / "DEMO51.csv")
        .query("par=='AUDJPY' and segundos==300")
        .head(2)
        .copy()
    )
    y["plataforma"] = "test"
    y["regular_u_otc"] = "regular"
    y["estado"] = "liquidada"
    y["resultado"] = ["gana", "pierde"]
    y["pago_pct"] = [75, 95]
    y["clic_utc"] = pd.to_datetime(y.senal_utc, utc=True)
    y["aceptada_utc"] = y.clic_utc + pd.Timedelta(seconds=2)
    y["vence_utc"] = y.aceptada_utc + pd.Timedelta(seconds=300)
    for col in [
        "apertura",
        "cierre",
        "bid_inicio",
        "ask_inicio",
        "bid_fin",
        "ask_fin",
        "pago_antes_pct",
    ]:
        y[col] = 90.0
    z = next(auditar(y))
    assert z["ev"] == -0.125 and z["p50"] == 2 and z["desvio_plazo"] == 0
    with pytest.raises(ValueError):
        next(auditar(pd.concat([y, y])))
