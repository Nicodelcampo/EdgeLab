from test_desc import DIR, exigir_desc
import numpy as np
import pandas as pd
from union17 import juntar
from medir17 import holm
from externos18 import votos, sentido


def test_holm_y_consenso():
    assert np.allclose(holm([.03,.001,.04]),[.06,.003,.06])
    x=pd.DataFrame(dict(ES=[1,1,1,1],YM=[1,-1,1,1],CL=[-1,-1,np.nan,1]))
    assert juntar(x,["ES","YM"]).tolist()==[1,0,1,1]
    assert not juntar(x,["ES"]).any()
    assert votos(x,dict(ES=1,YM=1,CL=-1))[0].tolist()==[1,0,0,0]


def test_sentido_debil_y_estable():
    x=pd.DataFrame(dict(sesion=range(200),CL=1,largo=-4,corto=2,costo=3))
    assert sentido(x,"CL")==-1
    assert sentido(x.iloc[:-1],"CL")==0
    x.loc[:99,"corto"]=-1
    assert sentido(x,"CL")==0


def test_panel_desc_y_senal_previa():
    x=pd.read_csv(DIR/"PANEL17.csv.gz")
    s=pd.read_csv(DIR/"SENSORES18.csv")
    for a in (x,s):
        exigir_desc(a.sesion)
        assert not a.sesion.isin([20201019,20201020,20201022]).any()
    j=x.merge(s,on=["mercado","sesion","inicio"],how="left",validate="1:1")
    assert j.flujo_x.eq(j.flujo_y).all()
    assert len(j)<len(s)
    for n in [17,18]:
        a=pd.read_csv(DIR/f"OPS{n}.csv.gz")
        exigir_desc(a.sesion)
        assert a.sesion.min()>=20200101
        assert np.allclose(a.neto,a.bruto-a.costo)
        assert not a[a.elegida].duplicated(["familia","sesion","inicio"]).any()
        assert (a.estres<=a.neto).all()
        assert a.duracion.between(0,120).all()


def test_reconstruccion_independiente():
    a=pd.read_csv(DIR/"ATRIBUCION19.csv")
    r=a[(a.fuente=="selector")&(a.senal=="coincide")].iloc[0]
    z=pd.read_csv(DIR/"CELDAS18.csv")
    y=z[(z.mercado=="ES")&(z.inicio==632)&(z.familia=="consenso")].iloc[0]
    assert (r.n,r.neto)==(y.n,y.neto)
