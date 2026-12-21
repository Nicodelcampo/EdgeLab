import numpy as np
import pandas as pd
import pytest
from edgelab.research import lente_direccional as L


def entrada(monkeypatch, minuto, lado=1):
    def datos(*args):
        frames = []
        for f, p, n in [(20240102,99,386),(20240103,102,385),(20240104,101,386)]:
            o = np.full(n,float(p))
            o[30:] += 1
            l = o.copy()
            l[[12,48]] -= 2
            frames.append(pd.DataFrame(dict(f=f,m=np.arange(n)+570,o=o,h=o,l=l,c=o)))
        S = pd.DataFrame(dict(empalme=False,contigua=True), index=[20240102,20240103,20240104])
        return S, pd.concat(frames)
    monkeypatch.setattr(L,"sesiones_y_velas_nt8",datos)
    monkeypatch.setattr(L.MC,"costo_pb",lambda *a,**kw:0)
    s = pd.DataFrame([dict(d=lado,clase="EVENTO",bloque="DESC",unidad_pb=100,disponible_ny=minuto)], index=[20240104])
    return L.medir(s,"NQ","MNQ",("DESC",)).set_index("entrada")


@pytest.mark.parametrize("minuto",[575,600])
@pytest.mark.parametrize("lado",[-1,1])
def test_disponibilidad_y_base(monkeypatch,minuto,lado):
    f = entrada(monkeypatch,minuto,lado)
    assert f.vela.min() == minuto-570
    assert f.loc["BASE_DISPONIBLE","R"] == pytest.approx(f.R_base.iloc[0])
    assert not {"GAP_A_FAVOR","GAP_EN_CONTRA"} & set(f.index)
    if minuto == 600:
        assert f.loc["BASE_DISPONIBLE","R"] == 0
        assert "ESPERA_0945" not in f.index
        if lado == 1:
            assert f.loc["RETROCESO_025U","vela"] == 48


def test_no_saltar_vispera_incompleta(monkeypatch):
    assert "GAP_A_FAVOR" not in entrada(monkeypatch,570).index


@pytest.mark.parametrize("minuto",[569,955,600.5,np.nan])
def test_minutos_invalidos(monkeypatch,minuto):
    with pytest.raises(ValueError):
        entrada(monkeypatch,minuto)
