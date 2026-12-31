from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from aporte39 import BASE,pd,np,dd,exigir_desc


def test_conciliar_carteras():
    ops=pd.read_csv(BASE/"PATAS39.csv.gz")
    d=pd.read_csv(BASE/"DIAS39.csv",index_col=0)
    exigir_desc(d.index)
    exigir_desc(ops.sesion)
    assert len(np.unique(d.index//100))==46
    assert ops.groupby("regla").size().to_dict()==dict(ORB_NQ=590,RUPTURA_PREVIA=429,YEN_PAGO=77,tope4=427)
    assert np.allclose(ops.bruto-ops.costo,ops.neto)
    for r in pd.read_csv(BASE/"APORTE39.csv").itertuples():
        y=d[r.base]
        x=d[r.extra] if r.extra!="sola" else y*0
        assert np.isclose((x+y).sum(),r.neto)
        assert np.isclose(dd(x+y),r.dd)
        assert np.isclose(x[y.nsmallest(10).index].sum(),r.aporte_peor10)
        assert np.isclose(ops[ops.regla==r.extra].neto.sum(),r.aporte)


def test_capacidad():
    v=pd.read_csv(BASE/"CAPACIDAD39.csv")
    assert (v.aceptada==(v.restantes+v.durante.abs()<=4)).all()
    assert (v.durante==v.antes+np.where(v.lado=="VENTA",-1,1)).all()
    for k,t in v.groupby("base"):
        assert len(t)==429 and t.aceptada.sum()==427
        assert (t.durante==0).sum()==12
