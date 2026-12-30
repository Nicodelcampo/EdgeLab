from test_desc import DIR,exigir_desc,pd,np
from aporte32 import mezclar


def test_petróleo_causal_y_caja():
    x=pd.read_csv(DIR/"OPS29.csv.gz")
    exigir_desc(x.sesion)
    r=pd.read_csv(DIR/"FILTROS29.csv").set_index("regla")
    assert x.loc[x.veto,"mediana"].notna().all()
    assert not x.loc[x.pata=="TESTIMONIO","veto"].any()
    assert x.loc[x.veto,"lado"].eq(x.loc[x.veto,"flujo"]).all()
    for k,y in r.iterrows():
        z=x[x.pata==k]
        assert np.isclose(y.delta,-z[z.veto].neto.sum(),atol=1e-5)
        assert np.isclose(y.total_base+y.delta,y.total_filtro,atol=1e-5)


def test_flujo_disponible():
    x=pd.read_csv(DIR/"OPS30.csv.gz")
    exigir_desc(x.sesion)
    assert x.inicio.eq(602).all()
    assert not x.duplicated(["sesion","mercado"]).any()
    q=x[x.firmado.notna()]
    assert set(q.mercado)=={"GC","6J","6B","6E"}
    assert np.allclose(x.bruto-x.costo,x.neto)
    assert x.estres.le(x.neto).all()
    y=q[q.firmado.isin([-1,1])&q.proxy.isin([-1,1])]
    assert len(y)==pd.read_csv(DIR/"ALINEACION30.csv")["size"].sum()


def test_prioridad_cme():
    g=pd.DataFrame(dict(sesion=[1,1,1,2,2,2,3,3],contrato=["MES","MNQ","6E","MYM","M2K","MNQ","MNQ","M2K"],
                         inicio=[1110,590,571,602,602,603,602,602],pata=list("abcdefgh")))
    assert set(mezclar(g).pata)==set("acdg")


def test_comparacion():
    a=pd.read_csv(DIR/"APORTE32.csv").set_index("grupo")
    assert np.allclose(a.total-a.loc["base","total"],a.delta)
    assert (a.n==a.loc["base","n"]+a.agregadas-a.desplazadas).all()
    assert len(pd.read_csv(DIR/"CUENTA32.csv"))==60


def test_trio_reproduce_el_mismo_escenario():
    a=pd.read_csv(DIR/"CUENTA32.csv")
    b=pd.read_csv(DIR/"CUENTA33.csv")
    y=a[(a.nombre=="trio_con")&(a.retencion==.5)]
    z=b[(b.grupo=="trio")&b.filtro&(b.retencion==.5)]
    u=y.merge(z,on=["semilla","ruedas"],validate="one_to_one")
    assert len(u)==4 and np.allclose(u.caja_x,u.caja_y)
    assert np.allclose(u.cobro_x,u.cobro_y)
