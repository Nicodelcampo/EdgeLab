from test_desc import DIR, exigir_desc
import pandas as pd
import numpy as np
from cierre7 import fechas


def test_fechas_adyacentes():
    for m in ("NQ","ES","YM","RTY"):
        a,b=fechas(m)
        assert (a>b).all() and (a-b).days.max()<=5
        exigir_desc(a.strftime("%Y%m%d"))
        exigir_desc(b.strftime("%Y%m%d"))


def test_puerta_cierre():
    t=pd.read_csv(DIR/"CONTEO7.csv")
    x=pd.read_csv(DIR/"OPS7.csv.gz")
    exigir_desc(x.sesion)
    exigir_desc(x.previa)
    assert len(t)==24
    for (m,r),g in t.groupby(["mercado","regla"]):
        a=x[x.pata==m+"_"+r]
        if not g.estado.eq("ENCAJA").all():
            assert a.empty
            continue
        for f in g.itertuples():
            assert (a.sesion>=f.desde*10000+101).sum()==f.n
    assert not x.duplicated(["pata","sesion"]).any()
    assert np.allclose(np.where(x.lado>0,x.largo,x.corto),x.neto)
    assert x.inicio.eq(930).all() and x.fin.between(930,960).all()
    assert (x.minimo<=np.minimum(x.neto,0)+1e-6).all()
