from test_desc import DIR, exigir_desc
import numpy as np
import pandas as pd
from complementos import reglas


def test_senal():
    x=pd.DataFrame(dict(arriba=[True,False,True,False],abajo=[False,True,True,False],
                        dentro=[True,True,True,False],noche=[.02,-.02,.001,.02],
                        am=[-.1,.1,-.1,.1],q=.01))
    tr,inv,cob=list(reglas("GC",x,x,x.assign(am=1)))
    assert tr[2].fillna(0).tolist()==[-1,1,0,0]
    assert inv[3].tolist()==[True,True,False,False]
    assert cob[3].tolist()==[False,False,True,False]


def test_continuidad():
    orig=pd.read_csv(DIR/"COMPLEMENTOS_OPS.csv.gz")
    nuevo=pd.read_csv(DIR/"HUECOS_OPS.csv.gz")
    for x in [orig,nuevo]:
        exigir_desc(x.sesion)
        assert (x.minimo<=np.minimum(x.neto,0)+1e-6).all()
        assert x.inicio.eq(602).all() and x.fin.between(602,861).all()
    a=orig[orig.pata.isin(nuevo.pata)].set_index(["pata","sesion"])
    b=nuevo.set_index(["pata","sesion"]).loc[a.index]
    assert np.allclose(a.neto,b.neto) and a.evento.equals(b.evento)


def test_sin_reemplazos():
    r=pd.read_csv(DIR/"COMPLEMENTOS.csv")
    assert len(r)==15
    x=pd.read_csv(DIR/"COMPLEMENTOS_CUENTA.csv")
    assert x.reemplazadas.eq(0).all()
    y=pd.read_csv(DIR/"CESTA4.csv")
    assert len(y)==16
    assert (y.cobra_63<=y.cobra_252).all()


def test_duo():
    y=pd.read_csv(DIR/"DUO4.csv")
    assert len(y)==8 and y.cobra_63.le(y.cobra_252).all()
    a=pd.read_csv(DIR/"ANIOS4.csv")
    assert np.allclose(a.query("pata=='duo'").total,
                       a.query("pata!='duo'").groupby("anio").total.sum())
