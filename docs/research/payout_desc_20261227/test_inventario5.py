from test_desc import DIR, exigir_desc
from inventario5 import contraste
import pandas as pd
import numpy as np


def test_seleccion():
    x=pd.read_csv(DIR/"SENALES5.csv")
    exigir_desc(x.sesion)
    assert not x.duplicated(["pata","sesion"]).any()
    assert len(x)==353
    assert x.miedo.isna().equals(x.vix_previo.isna())
    assert x.miedo.eq(True).equals(x.vix_previo.gt(22))
    assert x.consenso.isna().equals(x[["miedo","volumen","macro","barrido","recorrido"]].isna().any(axis=1))
    c=contraste(x[x.pata=="RTY_inventario"],"miedo")
    assert c["n"]==38 and np.isclose(c["control"],9.222284)


def test_cuentas():
    a=pd.read_csv(DIR/"CUENTAS5.csv")
    b=pd.read_csv(DIR/"DUO4.csv")
    assert len(a)==56
    for k in ["cobra_63","pierde_252","media_252"]:
        assert np.allclose(a[a.muestra=="original"][k],b[k])
    assert len(pd.read_csv(DIR/"MIXTA5.csv"))==8
    assert len(pd.read_csv(DIR/"FILTROS5.csv"))==12
