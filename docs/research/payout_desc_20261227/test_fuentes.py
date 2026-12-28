from test_desc import DIR, exigir_desc
import numpy as np
import pandas as pd
from fuentes import alta, consenso, incertidumbre, SIGNOS
from cuenta_fuentes import extra_neto


def test_votos():
    v=pd.DataFrame([[1]*6+[-1]*2,[-1]*6+[0]*2,[1]*5+[0]*3,[1]*7+[np.nan]],columns=SIGNOS)
    assert consenso(v).fillna(9).tolist()==[1,-1,0,9]


def test_umbral_previo():
    x=pd.Series(np.arange(85,dtype=float))
    y=x.copy()
    y.iloc[63:]=1e5
    assert alta(x).iloc[63]==alta(y).iloc[63]
    assert alta(x).iloc[:40].isna().all()


def test_fuentes():
    x=pd.read_csv(DIR/"FUENTES_OPS.csv.gz")
    exigir_desc(x.sesion)
    assert not x.duplicated(["sesion","pata"]).any()
    assert (x.minimo<=np.minimum(x.neto,0)+1e-7).all()
    assert (x.fin>=x.inicio).all() and x.fin.max()<=955
    assert (x.riesgo<=240).all()
    assert np.allclose(x.bruto-x.costo,x.neto)
    r=pd.read_csv(DIR/"FUENTES.csv").set_index("pata")
    assert len(r)==19
    assert (x.groupby("pata").evento.sum()==r.n.sort_index()).all()
    a=x[x.pata=="RTY_replica"]
    e=a[a.evento]
    assert np.allclose(incertidumbre(a,e),r.loc["RTY_replica",["p_bloques","ic_inf","ic_sup"]].astype(float),atol=1e-6)
    assert np.isclose(extra_neto(e,0).neto.mean(),-e.costo.mean())


def test_cuenta_fuentes():
    x=pd.read_csv(DIR/"FUENTES_CUENTA.csv")
    assert len(x)==104
    assert (x.cobra_63<=x.cobra_252).all()
    assert set(x.retencion)=={.3,.5}
    assert set(x.semilla)=={5,77}
    assert x.groupby(["plan","semilla","retencion"]).size().eq(13).all()
