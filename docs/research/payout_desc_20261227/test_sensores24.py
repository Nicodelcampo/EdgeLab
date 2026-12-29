from test_desc import DIR,pd,np,exigir_desc
from sensores24 import EXTERNOS,negativas


def test_causalidad_umbral():
    s=pd.read_csv(DIR/"SENSORES24.csv.gz")
    exigir_desc(s.sesion)
    for m in EXTERNOS:
        x=s[s.mercado==m]
        assert x.sesion.is_monotonic_increasing and x.sesion.is_unique
        assert np.allclose(x.umbral,x.rango.shift().rolling(40).median(),equal_nan=True)


def test_filtro_solo_pasado():
    g=pd.read_csv(DIR/"OPS24.csv.gz").set_index("sesion")
    exigir_desc(g.index)
    for m in EXTERNOS:
        assert negativas(g,m)==negativas(g.loc[g.index<20200101],m)
    x=g[(g.index>=20200101)&g.CL.notna()]
    r=pd.read_csv(DIR/"VETOS24.csv").set_index("regla").loc["CL"]
    assert np.isclose(-x[x.CL.eq(True)].neto.sum(),r.delta)
    assert np.isclose(x[x.CL.eq(False)].neto.mean(),r.neto)
    assert np.allclose(g.bruto-g.costo,g.neto)


def test_perfil_y_contraste():
    x=pd.read_csv(DIR/"VISITAS26.csv.gz")
    exigir_desc(x.sesion)
    assert not x.duplicated(["mercado","sesion","vacio"]).any()
    assert x.apoya.eq(x.lado==x.externo).all()
    q=pd.read_csv(DIR/"FLUJO28.csv")
    exigir_desc(q.sesion)
    assert q.mercado.eq("YM").all() and q.acuerdo.eq(q.firmado==q.externo).all()


def test_cuentas_sin_solape():
    r=pd.read_csv(DIR/"CUENTA27.csv")
    assert len(r)==80
    assert r.cobro.between(0,1).all()
    assert r.pierde.between(0,1).all()
