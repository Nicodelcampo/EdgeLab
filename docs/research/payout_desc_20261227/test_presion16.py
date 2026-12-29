from test_desc import DIR,exigir_desc
import pandas as pd
import numpy as np
from relativo16 import reglas
from presion16 import fallo
from reloj16 import EXCLUIR
from canasta16 import cargar,analizar


def test_fallo_simetrico():
    o=np.array([100,100,100,100])
    p=np.array([90,110,90,110])
    lado=np.array([-1,1,-1,1])
    c=np.array([[94,96],[106,104],[95,94],[104,105]])
    fin=np.array([91,109,91,103])
    assert fallo(o,p,c,fin,lado).tolist()==[True,True,False,False]


def test_datos_y_fechas():
    g=pd.read_csv(DIR/"PRESION16.csv")
    exigir_desc(g.sesion)
    assert g.sesion.is_unique and not g.sesion.isin(EXCLUIR).any()
    assert g.participacion.dropna().between(0,1).all()
    assert (g.grandes.dropna()==(g.dropna(subset=["grandes"]).cantidad>=4)).all()
    a=pd.read_csv(DIR/"RELOJ16.csv")
    assert a.loc[a.excluir,"sesion"].tolist()==EXCLUIR
    assert set(a.sesion)-set(g.sesion)==set(EXCLUIR)
    z=g[g.libre]
    r=reglas(z)
    assert (r["compras_filtradas"]<=r["original"]).all()
    assert ((r["original"]&~r["compras_filtradas"])==(z.evento&(z.lado==1)&(z.relativo==0))).all()


def test_pares16():
    a=pd.read_csv(DIR/"PARES16.csv")
    for k in ["sesion","control"]:
        exigir_desc(a[k])
        assert a[k].is_unique
    assert a.d_mov.le(10).all() and a.d_rango.le(25).all()
    assert (a.sesion//10000==a.control//10000).all()


def test_carteras16():
    x=analizar(*cargar()).set_index("grupo")
    assert x.loc["compras_filtradas","mes"]==4
    y=pd.read_csv(DIR/"CUENTAS16.csv").rename(columns={"regla":"grupo"})
    z=pd.read_csv(DIR/"COBROS16.csv")
    u=y.merge(z,on=["grupo","sem","ret","extra","plan"],validate="one_to_one")
    assert len(u)==48 and np.allclose(u.caja_x,u.caja_y)
