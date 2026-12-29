from test_desc import DIR, exigir_desc
from memoria10 import vincular
import pandas as pd


def test_memoria_anclada():
    x=pd.DataFrame(dict(mercado="ES",sesion=20090430,minuto=[710,700,709,718,720,730,740],
                        zona=[1,1,1,1,1,2,1],lado=[1,1,1,-1,1,1,1],
                        resultado=["paso","profundo"]+["dentro"]*5,
                        esfuerzo=[1,2,1,1,3,4,5],mov=1.,vol_rel=1.))
    y=vincular(x)
    assert y.minuto.tolist()==[710,720,740]
    assert y.orden.tolist()==[2,3,4]
    assert y.resultado_inicial.eq("profundo").all()
    assert y.esfuerzo_baja.tolist()==[True,False,False]


def test_cohorte():
    r=pd.read_csv(DIR/"REENTRADAS10.csv")
    exigir_desc(r.sesion)
    assert len(r)==332 and (r.minuto>=r.minuto_inicial+10).all()
    assert (r.lado==r.lado_inicial).all()
    assert r.orden.eq(2).sum()==128
    p=pd.read_csv(DIR/"PARES10.csv")
    exigir_desc(p.sesion)
    exigir_desc(p.fecha_control)
    assert (p.sesion!=p.fecha_control).all()
    assert (abs(p.minuto-p.min_control)<=60).all()
    assert (abs(p.vacio-p.normal-p.avance10)<1e-8).all()
