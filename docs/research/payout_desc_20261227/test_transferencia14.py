from test_desc import DIR,exigir_desc
import numpy as np
import pandas as pd
from transferencia14 import reglas
from matriz14 import seleccionar
from aporte14 import preparar,base_causal


def test_barrido_y_ruptura():
    o=np.full(31,10.)
    h=np.full(30,11.)
    l=np.full(30,9.)
    h[21]=12
    assert list(reglas(o,h,l,2))==[("barrido",-1)]
    l[24]=8
    assert not list(reglas(o,h,l,2))
    o[-1]=12
    assert list(reglas(o,h,l,-1))==[("revierte",1),("ruptura",1)]


def test_operaciones14():
    x=pd.read_csv(DIR/"OPERACIONES14.csv.gz")
    for k in ["sesion","d1","d2"]:
        exigir_desc(x[k])
    assert ((x.d2<x.d1)&(x.d1<x.sesion)).all()
    assert (x.fin<1000).all() and (x.fin>=x.inicio).all()
    assert np.allclose(x.neto,x.bruto-x.costo)
    for r in ["apertura","dos_turnos"]:
        assert not seleccionar(x,r).duplicated(["sesion","mercado","inicio"]).any()
    a=x[x.regla=="revierte"].copy()
    a.regla=a.mercado+"_revierte"
    u=a.merge(pd.read_csv(DIR/"CASOS13.csv"),on=["sesion","regla"],validate="one_to_one")
    assert len(u)==1018 and np.allclose(u.neto_x,u.neto_y)


def test_sin_solapes():
    x=pd.read_csv(DIR/"OPERACIONES14.csv.gz")
    b=base_causal(pd.read_csv(DIR/"OPERACIONES.csv.gz"))
    g=preparar(x[x.sesion>=20200101],b)["cierre_libre"]
    assert len(g)==214
    assert not g.sesion.isin(b[(b.contrato=="MNQ")&(b.sale_ny.str[-5:]>="15:02")].sesion).any()
    p=pd.read_csv(DIR/"UNIDOS14.csv")
    for k in ["sesion","control"]:
        exigir_desc(p[k])
        assert not p.duplicated(["mercado",k]).any()
    assert p.distancia.max()<=10


def test_simulador_igual():
    a=pd.read_csv(DIR/"TAMANO14.csv").query("tam==1 and h==90")
    b=pd.read_csv(DIR/"CUENTAS14.csv").rename(columns={"semilla":"sem","plan":"firma"})
    u=a.merge(b,on=["grupo","sem","firma","ret","extra"],validate="one_to_one")
    assert len(u)==len(a)
    assert np.allclose(u.cobro,u.cobra_90) and np.allclose(u.caja,u.media_90)
