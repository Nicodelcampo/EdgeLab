from test_desc import DIR
import pandas as pd
import numpy as np
from comparar9 import pares,X,Y,resumen


def test_control_fecha():
    g=pd.DataFrame({c:np.ones(6) for c in X+Y+["mercado","lado","epoca","estado","mitad"]})
    g["sesion"]=[20200101,20200101,20200102,20200102,20200103,20200104]
    g["tratado"]=[True,False,False,False,False,False]
    g["avance10"]=[10,99,1,1,2,3]
    z=pares(g,"tratado")
    assert len(z)==1 and z.d_avance10.iloc[0]==8
    assert pares(g.iloc[:-1],"tratado").empty
    g.loc[5,"tiempo"]=1.2
    assert pares(g,"tratado",limite=.1).empty


def test_peso_dia():
    g=pd.DataFrame({c:[0,0,0] for c in Y+["d_"+k for k in X+Y]})
    g["sesion"]=[20200101,20200101,20200201]
    g["paso"]=[1,1,0]
    assert resumen(g,"a","b")["paso"]==.5


def test_estabilidad_tablas():
    a=pd.read_csv(DIR/"CONTRASTES9.csv")
    b=pd.read_csv(DIR/"CONTROL9.csv")
    for n in (6,7):
        t=a[(a.prueba==str(n)+"_pared1")&(a.grupo=="total")].iloc[0]
        u=b[(b.prueba=="original")&(b.grupo=="todo")&(b.caso=="vacio")&(b.estado==n)].iloc[0]
        assert t.n==u.n and t.dif_paso==u.dif_paso


def test_ventanas_y_sustituciones():
    from evaluar import exigir_desc
    s=pd.read_csv(DIR/"SEPARADOS9.csv")
    exigir_desc(s.sesion)
    d=s.groupby(["sesion","mercado"]).minuto.diff()
    assert d.isna().equals(s.primero) and (d.dropna()>=10).all()
    p=pd.read_csv(DIR/"SUSTITUCION9.csv")
    assert len(p)==1000
    t=pd.read_csv(DIR/"ALCANCE9.csv")
    for k in [0,1]:
        a=t[(t.grupo=="total")&(t.aumento==str(k))].iloc[0]
        b=p[(p.estado==k+6)&(p.sorteo==0)].iloc[0]
        assert np.isclose(a.avance,b["mean"],atol=1e-6) and a.fechas==b["size"]
