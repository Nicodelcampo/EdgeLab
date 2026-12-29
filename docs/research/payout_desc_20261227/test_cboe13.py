from test_desc import DIR, exigir_desc
from canasta13 import calcular
from cboe13 import medir
import numpy as np
import pandas as pd


def test_sellado_y_costos():
    x=pd.read_csv(DIR/"CASOS13.csv")
    for k in ["sesion","d1","d2"]:
        exigir_desc(x[k])
    assert ((x.d2<x.d1)&(x.d1<x.sesion)).all()
    assert np.allclose(x.bruto-x.costo,x.neto)
    assert not x.duplicated(["regla","sesion"]).any()
    c=calcular(x)
    assert c.query("grupo=='total'").n.tolist()==[321,211]


def test_vigencia():
    x=pd.read_csv(DIR/"OPERACIONES6.csv.gz")
    d=[20200109,20200110,20200113,20200114]
    z=pd.DataFrame(dict(VIX=[20,23,1,2],VIX9D=[20,24,2,3],RVX=[30,31,500,2],GVZ=1,VXD=1),index=d)
    g=x[x.sesion.isin(d)]
    _,b=medir(g,z,[202001,202002])
    a=b.query("sesion==20200113 and regla=='RTY_revierte'").iloc[0]
    assert a.alto and a.curva and a.sube and not a.relativo
