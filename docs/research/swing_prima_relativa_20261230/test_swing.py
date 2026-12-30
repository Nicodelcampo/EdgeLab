from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from control import cargar,operar,pd,np,D
from panel import exigir_desc


def test_reserva_y_no_solape():
    for archivo in ["RELEVO_OPS","INDICES","CRUCE_OPS","ROBUSTEZ_OPS"]:
        a=pd.read_csv(D/(archivo+".csv.gz"))
        exigir_desc(a.sesion)
        exigir_desc(a.salida)
        for _,x in a.groupby("regla"):
            assert (x.sesion>x.salida.shift().fillna(0)).all()
            assert x.fin.between(1,3).all()
            assert np.allclose(x[x.completo].neto,(x.bruto-x.costo)[x.completo])


def test_nq():
    a,m=cargar(True)
    q=a[(a.mercado=="NQ")&a.d7&(a.prima>0)]
    x=operar(a,"nq",q.sort_values("pos"))
    assert len(m)==130 and len(x)==94 and x.completo.sum()==92
    assert np.isclose(x.neto[x.completo].sum(),6065.64)
    p=pd.read_csv(D/"PANEL_DESC.csv.gz").query("mercado=='NQ'").set_index("pos")
    for r in x[x.completo].itertuples():
        ventana=p.loc[r.pos-6:r.pos+3]
        assert len(ventana)==10 and ventana.limpia.all()
        assert ventana.c.iloc[:7].min()==r.c
        ibs=ventana.ibs.iloc[7:].to_numpy()
        assert r.fin==next((h for h,v in enumerate(ibs,1) if v>.5),3)
