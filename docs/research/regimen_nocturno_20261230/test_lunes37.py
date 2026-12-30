import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lunes37 import BASE,pd,np,con_reserva
from panel import exigir_desc


def test_cupo_reservado():
    q=pd.DataFrame(dict(pos=[1,1,2,3,4],mercado=list("ABCDE"),nivel=[1,1,0,1,2],fin=[1,1,1,1,1]))
    assert con_reserva(q,2).index.tolist()==[0,2,4]


def test_contabilidad_y_calendario():
    anterior=pd.read_csv(BASE/"LIMITES.csv").set_index(["regla","tope"])
    for archivo,resumen in [("OPS37","LUNES"),("PARTES_OPS","PARTES"),("APERTURA_OPS","APERTURA")]:
        a=pd.read_csv(BASE/(archivo+".csv.gz"))
        exigir_desc(a.sesion)
        exigir_desc(a.salida)
        for fila in pd.read_csv(BASE/(resumen+".csv")).itertuples():
            t=getattr(fila,"tope",4)
            k=getattr(fila,"regla","apertura")
            x=a[a.regla==k]
            if "tope" in x: x=x[x.tope==t]
            assert x.completo.sum()==fila.n
            assert np.isclose(x[x.completo].neto.sum(),fila.total)
            assert np.isclose(fila.total-anterior.loc[("pareja",t),"total"],fila.aporte,atol=.0001)
            if k in ("pareja","union","d7"):
                assert np.isclose(fila.dd,anterior.loc[(k,t),"dd"])
            for _,b in x.groupby("mercado"):
                assert (b.sesion>b.salida.shift(fill_value=0)).all()


def test_precios_apertura():
    a=pd.read_csv(BASE/"APERTURA_OPS.csv.gz")
    y=a[a.nivel==2]
    assert y.hora_salida.eq("09:30").all() and y.fin.eq(1).all()
    assert y.prima.le(0).all() and y.lunes.all()
    assert np.allclose(y.neto,(y.sal-y.entrada)*y.mult-y.costo)
    assert np.allclose(y.tarde,(y.sal_tarde-y.entrada1)*y.mult-y.costo)
    assert np.allclose(y.apertura,y.precio_salida)
