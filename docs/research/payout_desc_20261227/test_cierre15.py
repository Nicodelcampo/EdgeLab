from test_desc import DIR, exigir_desc
import numpy as np
import pandas as pd
from voto15 import seleccionar


def test_replicacion_y_sensor():
    a=pd.read_csv(DIR/"CIERRE15.csv")
    for k in ["sesion","d1","d2"]:
        exigir_desc(a[k])
    assert a.sesion.is_unique
    assert (a.d2<a.d1).all() and (a.d1<a.sesion).all()
    assert np.allclose(a.sin_stop_pb,a.primero_pb+a.ultimo_pb)
    u=a[~a.stop]
    assert np.allclose(u.sin_stop_pb,u.bruto_pb)
    z=a[a.evento&(a.sesion>=20200101)]
    assert len(z)==293 and z.libre.sum()==214
    assert a.agresion.count()==94 and z.agresion.count()==15
    assert a[a.sesion<20221006].vix_opuesto.isna().all()


def test_soporte():
    for f in ["ESCALA15","PARES15"]:
        p=pd.read_csv(DIR/(f+".csv"))
        exigir_desc(p.sesion)
        exigir_desc(p.control)
        assert p.sesion.is_unique and p.control.is_unique
        assert p.d_mov.max()<=10 and p.d_rango.max()<=25
        assert np.allclose(p.neto-p.otro,p.dif)
        if f=="ESCALA15":
            assert (p.sesion>=20200101).all() and (p.control<20200101).all()
        else:
            assert (p.sesion//10000==p.control//10000).all()


def test_reglas_y_base():
    x=pd.read_csv(DIR/"CIERRE15.csv").query("libre")
    s=seleccionar(x)
    assert s["heredada"].sum()==214 and s["ventas"].sum()==107
    assert (s["selectiva"]<=s["heredada"]).all()
    assert (s["selectiva"]<=s["dos_de_tres"]).all()
    a=pd.read_csv(DIR/"CUENTAS15.csv").query("regla=='heredada'")
    b=pd.read_csv(DIR/"TAMANO14.csv").query("h==90 and grupo=='cierre_libre' and tam==1").rename(columns={"firma":"plan"})
    u=a.merge(b,on=["sem","plan","ret","extra"],validate="one_to_one")
    assert len(u)==len(a) and np.allclose(u.caja_x,u.caja_y)
