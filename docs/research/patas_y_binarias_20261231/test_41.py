import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tokio41 import D,pd,np,indice,resumen,a5_bloque
from demo41 import plantilla,comparar


def test_ultimo_conocido():
    ts=np.array([10,20,20,40],dtype=np.int64)*10**9
    assert indice(ts,9*10**9) is None
    assert indice(ts,20*10**9)==2
    assert indice(ts,26*10**9) is None


def test_pago_y_ausencias():
    x=pd.DataFrame(dict(mid=[.001,0,-.001,np.nan],cruce=[0,0,-.002,np.nan]))
    a=resumen(x.assign(temprano=x.mid,tarde=x.mid))
    assert a["n"]==3 and a["faltan"]==1
    assert np.isclose(a["ev90"],-.1/3)
    assert np.isclose(a["empate_pierde"],-1.1/3)
    assert np.isclose(a["peor_faltantes"],-1.1/4)
    assert a["margen"]==-1


def test_demo_separa_cotizaciones():
    x=plantilla(2027).iloc[:1].assign(plataforma="ejemplo",mercado="regular",estado="liquidada",
        aceptada_utc="2027-01-05T00:55:01Z",vence_utc="2027-01-05T01:00:01Z",apertura=120,cierre=119,
        pago_pct=70,resultado="gana",ref_apertura=120,ref_cierre=121)
    y=pd.concat([x,x.assign(mercado="OTC",estado="no_ofrece")],ignore_index=True)
    a=comparar(y).set_index("mercado")
    assert a.loc["regular","ev_real"]==.7 and a.loc["regular","ev_ref90"]==-1
    assert a.loc["regular","cambios_signo"]==1 and a.loc["OTC","liquidadas"]==0
    with pytest.raises(ValueError):
        comparar(pd.concat([x,x]))


def test_fechas_y_no_duplicacion():
    a=pd.read_csv(D/"TICKS41.csv.gz")
    assert not a.duplicated(["sesion","minuto","demora","plazo"]).any()
    for d in pd.to_datetime(a.sesion.unique().astype(str)):
        assert all(a5_bloque(t.strftime("%Y%m%d"))=="DESC" for t in [d,d-pd.Timedelta(days=1)])
    assert (a.cruce<=a.mid).where(a.mid.notna(),True).all()


def test_aportes():
    ops=pd.read_csv(D/"OPERACIONES41.csv.gz")
    tabla=pd.read_csv(D/"APORTE41.csv").set_index("pata")
    assert (tabla.pico<=4).all()
    assert all(a5_bloque(s)=="DESC" for s in ops.sesion.unique())
    for k,g in ops.groupby("cartera"):
        assert np.isclose(g.neto.sum(),tabla.loc[k,"aporte"])
        assert (pd.to_datetime(g.entra_ny).iloc[1:].to_numpy()>=pd.to_datetime(g.sale_ny).iloc[:-1].to_numpy()).all()
    d=pd.read_csv(D/"DIAS41.csv")
    assert np.allclose(d.neto,d.referencia+d.oro)


def test_cruce_invalida_sin_retroceder():
    from tokio41 import vigente
    assert vigente(np.array([1,2]),[100,101],[101,100],2) is None


def test_resolucion_y_controles_por_par():
    for nombre,pares,plazos in [("MINUTOS41",10,{300,900}),("EUROPA41",2,{5,60,300})]:
        q=pd.read_csv(D/(nombre+".csv"))
        assert q.par.nunique()==pares and set(q.plazo)==plazos
        assert q.groupby(["par","evento","plazo","demora"]).grupo.nunique().eq(2).all()
        assert np.allclose(q.ev90,1.9*q.acierto+q.empate-1,atol=3e-6)
        x=pd.read_csv(D/(nombre+".csv.gz"))
        assert not x.duplicated(["par","evento","sesion","plazo","demora"]).any()
        assert all(a5_bloque(s)=="DESC" for s in x.sesion.unique())
