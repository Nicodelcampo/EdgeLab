from test_desc import DIR, exigir_desc
import pandas as pd
import numpy as np


def test_conteo_ejecucion():
    c=pd.read_csv(DIR/"CONTEO6.csv")
    o=pd.read_csv(DIR/"OPERACIONES6.csv.gz")
    exigir_desc(o.sesion)
    assert (o.lado.abs()==1).all()
    assert o.fin.max()<16*60+40
    assert np.allclose(o.bruto-o.costo,o.neto)
    for r in c.itertuples():
        fecha=int(r.desde.replace("-",""))*100+1
        e=o[(o.regla==r.regla)&o.evento&(o.sesion>=fecha)]
        assert len(e)==r.n
        assert np.isclose(r.n/r.meses_desc,r.ops_mes)
        assert np.isclose(r.ops_mes*r.meses_rep,r.ops_rep)
        assert r.estado=="ENCAJA"
    assert o[o.evento].groupby(["pata","sesion"]).size().max()==1
