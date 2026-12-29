from test_desc import DIR, exigir_desc
import numpy as np
import pandas as pd
from origen12 import perfil, OFF
from comparar12 import comparar
from union12 import separar, MICRO, costos


def test_masa_y_bordes():
    for s in OFF:
        b,w,p=perfil(np.array([0]),np.array([63]),np.array([64]),s)
        assert w==4 and b[0]==0 and b[-1]==64
        assert np.allclose(p[1:-1],1)
        assert np.allclose(p[[0,-1]],[1+s,1-s])


def test_base_sin_cambios():
    x=pd.read_csv(DIR/"EVENTOS12.csv")
    a=comparar(x)
    assert a.query("origen==0 and corte=='todo'").n.sum()==400
    assert x.inicio.le(x.minuto-10).all()


def test_micro():
    x=pd.read_csv(DIR/"MICROS12.csv")
    exigir_desc(x.sesion)
    assert len(x)==len(separar(pd.read_csv(DIR/"EVENTOS12.csv")))
    assert x.groupby(["mercado","sesion"]).minuto.diff().dropna().ge(10).all()
    assert np.allclose(x.neto,x.bruto-x.costo)
    assert np.allclose(x.control_neto,x.control_bruto-x.costo)
    assert x.pares.gt(0).all()
    for m,g in x.groupby("mercado"):
        assert np.allclose(g.costo,costos.friccion_rt_usd(MICRO[m]))
