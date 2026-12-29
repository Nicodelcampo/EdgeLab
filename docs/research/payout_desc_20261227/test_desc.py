from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import pandas as pd
import numpy as np
import pytest
from evaluar import DIR, exigir_desc, base_causal, a5_bloque
from m1 import salida


def test_sello():
    for bloque in ("REP","HOLDOUT","EMBARGO","TERMINAL"):
        fecha=next(t for t in pd.date_range("2024-01-01","2026-10-02").strftime("%Y%m%d") if a5_bloque(t)==bloque)
        with pytest.raises(ValueError):
            exigir_desc([fecha])


def test_archivos():
    for archivo in ["M1_OPS.csv.gz","OPERACIONES.csv.gz","NOCTURNAS.csv","FLUJO.csv"]:
        exigir_desc(pd.read_csv(DIR/archivo,usecols=["sesion"]).sesion)


def test_hueco_y_salida():
    o=np.array([100,96,102])
    assert salida(o,o,o,1,2,1,1)==(-4,-4,1)
    assert salida(o,o,o,-1,2,1,1)==(-2,-2,2)
    assert salida(o,o,o,1,8,1,1)==(2,-4,2)


def test_prioridad():
    x=pd.DataFrame(dict(sesion=[1,1,1],contrato=["MNQ"]*3,pata=["B","A","B"],entra_ny=[2,1,3]))
    assert base_causal(x).pata.tolist()==["A"]
    assert base_causal(x[x.pata=="B"]).pata.tolist()==["B","B"]


def test_exposicion():
    x=pd.read_csv(DIR/"M1_OPS.csv.gz")
    assert x.riesgo.max()<=240
    assert (x.minimo<=x.neto+1e-7).all()
    assert (x.estres<=x.neto).all()
    assert not x.duplicated(["pata","sesion"]).any()


def test_plazos():
    for archivo in ["PLAZOS.csv","APORTE.csv","CRUDO_CUENTA.csv"]:
        x=pd.read_csv(DIR/archivo)
        t=[21,30,42,60,63,90,252]
        assert (np.diff(x[[f"cobra_{h}" for h in t]],axis=1)>=0).all()
        for h in t:
            assert (x[f"cobra_{h}"]>=x[f"recupera_{h}"]).all()


def test_sesiones_sin_fuga():
    from sesiones import tendencia
    fechas=[20240102,20240103,20240104,20240105,20240109]
    a=pd.Series([1,1,1,-5,2],index=fechas)
    assert tendencia(a)[3]==1
    assert np.isnan(tendencia(a)[4])
    assert tendencia(-a)[3]==-1


def test_sesiones_trace():
    x=pd.read_csv(DIR/"SESIONES_OPS.csv.gz")
    exigir_desc(x.sesion)
    assert (x.inicio<=x.fin).all()
    assert (x.riesgo<=240).all()
    assert (x.minimo<=x.neto+1e-6).all()
    assert (x.estres<=x.neto).all()
    assert not x.duplicated(["sesion","pata"]).any()
    s=pd.read_csv(DIR/"SESIONES.csv").set_index("pata")
    assert len(s)==44
    e=x[x.evento].groupby("pata")
    assert e.size().eq(s.n).all()
    assert np.allclose(e.neto.mean(),s.loc[e.size().index,"neto"],atol=.00001)


def test_sesiones_cuenta():
    x=pd.read_csv(DIR/"SESIONES_CUENTA.csv")
    for grupo,g in x.groupby("grupo"):
        assert set(g.semilla)=={5,77}
        assert (g.dias_nuevos<=g.operaciones).all()
        assert (g.cobra_63<=g.cobra_252).all()
    y=pd.read_csv(DIR/"PLAZOS.csv")
    y=y[(y.grupo=="cuatro") & (y.plan=="Flex50_50") & (y.excursion==0) & y.retencion.isin([.25,.5])]
    for k in ("cobra_63","cobra_252","pierde_252"):
        def filas(t):
            return t.set_index(["semilla","retencion"])[k].sort_index()
        pd.testing.assert_series_equal(filas(x[x.grupo=="base"]),filas(y))
