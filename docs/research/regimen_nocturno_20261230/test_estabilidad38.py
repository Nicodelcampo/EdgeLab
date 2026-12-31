import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from estabilidad38 import BASE,pd,np,panel,plan
from panel import exigir_desc


def test_cartera_de_referencia():
    ref=pd.read_csv(BASE/"APERTURA_OPS.csv.gz").query("completo").set_index(["sesion","mercado"])
    base=pd.read_csv(BASE/"OPS38.csv.gz").query("regla=='base' and completo").set_index(["sesion","mercado"])
    assert len(base)==len(ref)==579
    np.testing.assert_allclose(base.neto,ref.loc[base.index,"neto"])
    assert np.isclose(base.neto.sum(),18052.906)


def test_todas_las_variantes():
    for suf in ["38","38B","38C","38D","38E"]:
        r=pd.read_csv(BASE/f"RESUMEN{suf}.csv")
        x=pd.read_csv(BASE/f"OPS{suf}.csv.gz")
        z=pd.read_csv(BASE/f"MARCAS{suf}.csv.gz")
        exigir_desc(x.sesion)
        exigir_desc(x.salida if "salida" in x else x.salida_plan)
        exigir_desc(z.sesion)
        for fila in r.itertuples():
            t=x[x.completo & (x.regla==fila.regla)]
            v=z[z.regla==fila.regla]
            assert len(t)==fila.n and not t.duplicated(["sesion","mercado"]).any()
            assert np.allclose(t.bruto-t.costo,t.neto)
            assert np.isclose(t.neto.sum(),fila.neto) and np.isclose(v.neto.sum(),fila.neto)
            assert np.isclose(v.dd.max(),fila.dd)
            assert np.isclose(fila.delta,fila.salida_comun+fila.rotacion,atol=1e-5)
            assert (v.dd_cota+1e-6>=v.dd).all()


def test_prioridad_no_mira_la_salida():
    a,_,_=panel()
    x=plan(a,"doble_2")
    b=a.copy()
    b["fin"]=3
    b["c1"]=0
    b["apertura"]=0
    y=plan(b,"doble_2")
    assert x.index.equals(y.index) and x.manana.equals(y.manana)


def test_stops_respetan_huecos():
    x=pd.read_csv(BASE/"OPS38D.csv.gz").query("completo and stop_activo")
    assert (x.ejecucion<=x.stop+1e-8).all()
    assert (x.ejecucion<x.stop-1e-8).any()
    assert (x.retraso_stop<=x.neto+1e-8).all()


def test_espera_ejecucion_y_cartera():
    a=pd.read_csv(BASE/"OPS38F.csv.gz")
    exigir_desc(a.sesion)
    exigir_desc(a.salida)
    r=pd.read_csv(BASE/"RESUMEN38F.csv").set_index("regla")
    for k,x in a[a.completo].groupby("regla"):
        t=x[~x.cancelada]
        assert len(t)==r.loc[k,"n"]
        assert np.isclose(t.neto.sum(),r.loc[k,"neto"])
        assert np.allclose(t.neto,(t.precio_salida-t.precio_entrada)*t.mult-t.costo)
        assert np.isclose(x.dos_ticks.sum(),r.loc[k,"dos_ticks"])
        assert np.isclose(x.tarde.sum(),r.loc[k,"demora"])
    y=a[(a.regla=="espera")&a.completo]
    doble=(y.nivel==1)&(y.am<y.noche)&(y.c<y.am)
    assert np.allclose(y.loc[doble,"precio_entrada"],y.loc[doble,"apertura"])
    reg=(~doble)&(y.nivel!=2)
    assert np.allclose(y.loc[reg,"precio_entrada"],y.loc[reg,"ord_precio"])
    assert np.allclose(y.loc[y.nivel==2,"precio_entrada"],y.loc[y.nivel==2,"p"])
    assert not y.cancelada.any()
    assert len(y)==579


def test_marca_minuto():
    r=pd.read_csv(BASE/"RIESGO38.csv").set_index("regla")
    z=pd.read_csv(BASE/"INTRADIA38.csv")
    for k,t in z.groupby("regla"):
        assert np.isclose(r.loc[k,"dd_m1"],t.caida.max())
        assert np.isclose(r.loc[k,"neto"],t.cierre.iloc[-1])


def test_conteo_avisos_y_promedio_por_operacion():
    x=pd.read_csv(BASE/"CARTERA38.csv")
    assert len(x)==579 and x.sesion.nunique()==312
    assert not x.duplicated(["sesion","mercado"]).any()
    a=pd.read_csv(BASE/"OPS38F.csv.gz").query("regla=='espera' and completo")
    assert (a.d7 & a.positiva | a.ibs10 & a.positiva | a.lunes & ~a.positiva).all()
    assert np.isclose(x.neto.mean(),a.neto.sum()/len(a))
    assert not np.isclose(x.neto.mean(),x.groupby("sesion").neto.mean().mean())
