from test_desc import DIR, exigir_desc
import pandas as pd
import numpy as np
from borde11 import vecinos


def test_cronologia():
    for nombre in ["VISITAS11","EVENTOS11"]:
        q=pd.read_csv(DIR/(nombre+".csv"))
        exigir_desc(q.sesion)
        assert q.orden.eq(2).all()
        assert (q.minuto-q.minuto_inicial>=10).all()
        assert q.lado.eq(q.lado_inicial).all()
        assert not q.duplicated(["sesion","mercado","zona"]).any()
        assert np.allclose(q.rec,q.avance10-q.avance3)


def test_reproduce_tanda10():
    q=pd.read_csv(DIR/"VISITAS11.csv")
    v=q[(q.vol<.5)&(q.frente>=1.5)&(q.huella=="larga")]
    p=pd.read_csv(DIR/"PARES10.csv").query("huella=='alcanzada'")
    a=p.merge(v,on=["sesion","mercado","minuto"],validate="one_to_one")
    assert len(a)==len(v)==len(p)==30
    assert np.allclose(a.vacio,a.avance10_y)
    assert vecinos(q).query("grupo=='ampliada' and huella=='larga'").n.sum()==137


def test_emparejamiento():
    p=pd.read_csv(DIR/"PARES11.csv")
    exigir_desc(p.sesion)
    exigir_desc(p.control)
    assert p.sesion.ne(p.control).all()
    assert (p.minuto-p.min_control).abs().le(60).all()
    assert np.allclose(p.avance10-p.avance3,p.rec)


def test_control_estratos():
    from borde11 import placebo
    x=pd.read_csv(DIR/"EVENTOS11.csv")
    p=placebo(x)
    assert len(p)==4
    assert np.allclose(p.avance10-p.control,p.diferencia)
    assert np.allclose(placebo(x[x.vol>=.5]).diferencia,p.diferencia)
