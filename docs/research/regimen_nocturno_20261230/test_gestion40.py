import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from gestion40 import admitir,BASE,pd,np,dd,exigir_desc


def test_reserva_al_salir_una_pata():
    assert not admitir(1,3,[-1,1],"con_orb")
    assert admitir(1,3,[-1,-1],"con_orb")
    assert not admitir(1,0,[1],"uno")
    assert not admitir(0,0,[-1,-1],"uno")


def test_resultados_y_referencia():
    d=pd.read_csv(BASE/"DIAS40.csv.gz")
    x=pd.read_csv(BASE/"ADMISION40.csv.gz")
    exigir_desc(x.sesion)
    a=x[x.admitida]
    assert (a.otros+a.despues.abs()<=4).all()
    assert a[a.modo=="uno"].despues.abs().max()<=1
    r=pd.read_csv(BASE/"CARTERAS40.csv")
    anterior=pd.read_csv(BASE/"APORTE39.csv").query("extra=='tope4'").set_index("base")
    for t in r.itertuples():
        q=d[(d.base==t.base)&(d.modo==t.modo)&(d.caso=="historico")]
        assert np.isclose(q.neto.sum(),t.neto)
        assert np.isclose(dd(q.neto),t.dd)
        assert (q.piso<=q.neto+1e-6).all()
        if t.modo=="referencia":
            assert np.isclose(t.neto,anterior.loc[t.base,"neto"])
            assert np.isclose(t.dd_m1,anterior.loc[t.base,"dd_m1"])


def test_escenarios():
    r=pd.read_csv(BASE/"RETIROS40.csv")
    assert len(r)==64
    assert ((r.positivo<=r.retiro)&(r.retiro<=r.fondeada)).all()


def test_reproduce_escala_original():
    originales=pd.read_csv(BASE/"RETIROS40.csv")
    s=pd.read_csv(BASE/"ESCALA40.csv")
    assert len(s)==128
    claves=["base","modo","caso","plan","h"]
    a=s[s.escala==1].merge(originales,on=claves,validate="one_to_one")
    assert len(a)==32
    for k in ["caja","positivo","retiro","fondeada","primera"]:
        assert np.allclose(a[k+"_x"],a[k+"_y"])
