from test_desc import DIR, exigir_desc
from perfil8 import perfil,observar
import pandas as pd
import numpy as np


def test_masa():
    l=np.array([0,0,32])
    h=np.array([32,0,32])
    _,w,p,t,z,a=perfil(l,h,h,np.array([33,5,10]))
    assert w==33/16 and np.allclose(a.sum(1),1)
    assert np.isclose(p.sum(),48) and z.sum()==48 and np.isclose(t.sum(),3)
    assert p[0]==8 and p[-1]==12


def test_entrada_y_retorno():
    x=np.full((385,5),8.)
    x[:,4]=1
    x[0,1]=31
    x[0,2]=0
    x[120:123,:4]=10
    x[123,:4]=12
    y,_=observar(x)
    assert y.iloc[0].paso==1 and y.iloc[0].duracion==3
    assert y.iloc[1].rechazo==1
    x[130:,:4]=25
    z,_=observar(x)
    pd.testing.assert_series_equal(y.iloc[0],z.iloc[0])


def test_contrastes():
    t=pd.read_csv(DIR/"TICKS8.csv")
    exigir_desc(t.sesion)
    assert (t.coinciden<=t.vacios).all()
    a=pd.read_csv(DIR/"CONTRASTES8.csv")
    assert a.q.notna().sum()==8
    assert (a.paso.dropna().between(0,1)).all()
    assert ((a.paso+a.rechazo).dropna()<=1.000001).all()
