import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from riesgo import limitar,pd,np,BASE
from panel import exigir_desc


def test_capacidad():
    q=pd.DataFrame(dict(pos=[1,1,1,2,3,4],mercado=list("AABBCA"),fin=[2,1,1,1,1,1]))
    assert limitar(q,2).index.tolist()==[0,2,4,5]
    assert limitar(q,1).index.tolist()==[0,5]


def test_carteras():
    ops=pd.read_csv(BASE/"LIMITES_OPS.csv.gz")
    exigir_desc(ops.sesion)
    exigir_desc(ops.salida)
    curvas=pd.read_csv(BASE/"CURVAS.csv")
    for (k,t),x in ops.groupby(["regla","tope"]):
        c=curvas[(curvas.regla==k)&(curvas.tope==t)]
        assert c.abiertas.max()<=t
        assert (c.dd_cota+1e-6>=c.dd).all()
        assert np.isclose(x[x.completo].neto.sum(),c.neto.sum())
        for _,g in x.groupby("mercado"):
            assert (g.sesion>g.salida.shift(fill_value=0)).all()


def test_referencia():
    a=pd.read_csv(BASE/"RESULTADOS.csv").query("regla=='nq' and reg=='pos'").iloc[0]
    assert a.n==92 and np.isclose(a.total,6065.64)
    x=pd.read_csv(BASE/"INCREMENTAL.csv")
    assert np.allclose(x.suma-x.resta,x.total,atol=.002)


def test_conteo_publicado_contra_operaciones():
    from edgelab.research.encaje import proyectar_operaciones
    for fila in pd.read_csv(BASE / "LIMITES.csv").itertuples():
        r = proyectar_operaciones(BASE / "LIMITES_OPS.csv.gz", "2008-01", "2026-09",
                                  [f"regla={fila.regla}", f"tope={fila.tope}"])
        assert (r["completas"], r["incompletas"], r["fechas"]) == (fila.n, fila.faltan, fila.fechas)
        assert r["simultaneas"] <= fila.tope
        assert np.isclose(r["ops_mes"], fila.ops, atol=1e-5)
        assert np.isclose(r["ops_rep"], fila.rep, atol=1e-5)
