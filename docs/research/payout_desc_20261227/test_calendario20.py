from test_desc import pd,DIR,exigir_desc,np
from medir17 import holm


def test_reproduce_bordes_y_calendario():
    a=pd.read_csv(DIR/"OPS20.csv.gz")
    exigir_desc(a.sesion)
    assert a.centro.eq(a.dia.between(5,25)).all()
    assert not a.duplicated(["muestra","familia","sesion"]).any()
    z=a[(a.muestra=="selector")&(a.familia=="pareja")&~a.centro]
    assert len(z)==54 and np.isclose(z.neto.sum(),2245.65)
    x=a[(a.muestra=="NQ")&(a.familia=="pareja")]
    assert x.NQ.eq(x.crudo).all()
    assert x.estres.le(x.neto).all()
    assert x.inicio.eq(632).all()
    assert np.allclose(x.neto,x.bruto-x.costo)


def test_caja_y_ajuste():
    r=pd.read_csv(DIR/"CALENDARIO20.csv")
    x=r[r.holm_delta.notna()]
    assert len(x)==2
    assert np.allclose(holm(x[["p_extra","p_delta"]].to_numpy().ravel()),x[["holm_extra","holm_delta"]].to_numpy().ravel())
    y=pd.read_csv(DIR/"APORTE21.csv")
    assert np.allclose(y.delta,y.total_pareja-y.total_nq)
    s=y[(y.periodo=="reciente")&(y.zona=="total")].iloc[0]
    assert np.isclose(s.total_pareja,r[(r.periodo=="reciente")&(r.zona=="total")&(r.regla=="pareja")&(r.muestra=="NQ")].total.iloc[0])
    e=pd.read_csv(DIR/"ENERGIA22.csv")
    assert e[(e.periodo=="reciente")&(e.es_alto=="todos")].n.sum()==s.n_pareja


def test_veto_y_costos():
    a=pd.read_csv(DIR/"OPS23.csv.gz")
    exigir_desc(a.sesion)
    assert (a.veto==((a.rango>.01)&(a.NQ==-a.crudo))).all()
    assert a.sesion.is_unique and a.fin.between(632,752).all()
    assert np.allclose(a.neto,np.where(a.lado>0,a.largo,a.corto)-a.costo)
    y=a[(a.anio>=2020)&~a.veto]
    r=pd.read_csv(DIR/"VETO23.csv")
    f=r[(r.umbral==.01)&(r.etapa=="reciente")&(r.regla=="veto")].iloc[0]
    assert len(y)==f.n and np.isclose(y.neto.sum(),f.total)


def test_cuenta():
    a=pd.read_csv(DIR/"CUENTA23.csv")
    assert len(a)==36
    assert a.cobra_90.ge(a.recupera_90).all()
    assert a.cobra_252.ge(a.cobra_90).all()
