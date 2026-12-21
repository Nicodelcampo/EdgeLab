import pandas as pd
import pytest

pytest.importorskip("tools.solapamiento_04", reason="solapamiento_04 es código local de Astra, sin publicar")
from tools.contraste_iv_05 import analizar


def test_diferencia_conocida():
    filas=[]
    for y in range(2022,2026):
        for m in range(1,8):
            for j in range(1,5):
                for sym in ("ES","NQ"):
                    v=y-2022+(sym=="ES")+.5*(j%2)
                    filas.append(dict(fecha=y*10000+m*100+j,g=v+.1,c=.1,net=v,adv=v-.2,iv=j%2,sym=sym))
    r=analizar(pd.DataFrame(filas).set_index("fecha"))
    assert abs(r["delta"]-.5)<1e-8 and abs(r["delta_inverso"]+.5)<1e-8
    assert r["normal"]["dias"]==56 and r["p"]<.001
