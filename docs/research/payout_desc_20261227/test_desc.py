from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import pandas as pd
import numpy as np
import pytest
from evaluar import DIR, exigir_desc, base_causal, a5_bloque
from m1 import salida


def test_sello():
    for bloque in ("REP","HOLDOUT","EMBARGO","TERMINAL"):
        fecha=next(t for t in pd.date_range("2024-01-01","2026-10-02").strftime("%Y%m%d") if a5_bloque(t)==bloque)
        with pytest.raises(ValueError):
            exigir_desc([fecha])


def test_archivos():
    for archivo in ["M1_OPS.csv.gz","OPERACIONES.csv.gz","NOCTURNAS.csv","FLUJO.csv"]:
        exigir_desc(pd.read_csv(DIR/archivo,usecols=["sesion"]).sesion)


def test_hueco_y_salida():
    o=np.array([100,96,102])
    assert salida(o,o,o,1,2,1,1)==(-4,-4,1)
    assert salida(o,o,o,-1,2,1,1)==(-2,-2,2)
    assert salida(o,o,o,1,8,1,1)==(2,-4,2)


def test_prioridad():
    x=pd.DataFrame(dict(sesion=[1,1,1],contrato=["MNQ"]*3,pata=["B","A","B"],entra_ny=[2,1,3]))
    assert base_causal(x).pata.tolist()==["A"]
    assert base_causal(x[x.pata=="B"]).pata.tolist()==["B","B"]


def test_exposicion():
    x=pd.read_csv(DIR/"M1_OPS.csv.gz")
    assert x.riesgo.max()<=240
    assert (x.minimo<=x.neto+1e-7).all()
    assert (x.estres<=x.neto).all()
    assert not x.duplicated(["pata","sesion"]).any()


def test_plazos():
    for archivo in ["PLAZOS.csv","APORTE.csv","CRUDO_CUENTA.csv"]:
        x=pd.read_csv(DIR/archivo)
        t=[21,30,42,60,63,90,252]
        assert (np.diff(x[[f"cobra_{h}" for h in t]],axis=1)>=0).all()
        for h in t:
            assert (x[f"cobra_{h}"]>=x[f"recupera_{h}"]).all()
