"""Contratos, exposición y DD. Sólo operaciones ficticias."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import cartera_lucid as C

T = pd.Timestamp("2024-01-01")


def pata(stop=20., amp=0.):
    return pd.DataFrame(dict(dt=pd.date_range("2023-01-01", periods=12, freq="MS"),
                             R=np.tile([-amp,amp],6), stop_usd=stop))


def trade(date, side=1):
    return pd.DataFrame([dict(dt=pd.Timestamp(date), en_ny=date+" 10:00", ex_ny=date+" 11:00",
                              R=0., usd1=1., stop_usd=1., side=side)])


def test_fijo_no_se_renombra_ni_excede():
    legs = {str(i): pata() for i in range(8)}
    with pytest.raises(C.TopeInviable):
        C.contratos(legs,T,0,"UNOx3",20)
    assert set(C.contratos(legs,T,0,"UNOx3",24).values()) == {3}
    with pytest.raises(C.TopeInviable):
        C.contratos(legs,T,200,"INV_VOL",7)


def test_reparto_reproducible_con_minimo():
    legs = {str(i): pata(1 if not i else 200) for i in range(8)}
    n = C.contratos(legs,T,200,"INV_VOL",100)
    assert n["0"] == 93 and min(n.values()) == 1 and sum(n.values()) == 100
    assert n == C.contratos(dict(reversed(list(legs.items()))),T,200,"INV_VOL",100)


def test_caida_desde_capital_inicial():
    assert C.caida_usd(pd.Series([-100,50])) == -100
    assert C.caida_usd(pd.Series([100,-30,5])) == -30


def test_fecha_real_de_corte_y_pata_vacia():
    ops = {"a":trade("2024-01-05"),"b":trade("2024-01-31")}
    x, tabla = C.serie(ops,0,"UNOx1",desde="2024-01-04",hasta="2024-01-30")
    assert x.sum() == 1
    assert C.simultaneos(ops,tabla) == 1
    assert C.simultaneos(ops,tabla,sesiones=x.index[3:]) == 0


def test_bruto_y_neto_por_instrumento():
    ops = {"a":trade("2024-01-05"),"b":trade("2024-01-05",-1)}
    _, tabla = C.serie(ops,0,"UNOx1",desde=T,hasta="2024-01-30")
    assert C.simultaneos(ops,tabla) == 2
    assert C.simultaneos(ops,tabla,netear={"a":"MNQ","b":"MNQ"}) == 0
    assert C.simultaneos(ops,tabla,netear={"a":"MNQ","b":"MES"}) == 2


def test_no_inventar_orden_intrabar():
    ops = {"a":trade("2024-01-05")}
    ops["a"]["ex_ny"] = ops["a"].en_ny
    _, tabla = C.serie(ops,0,"UNOx1",desde=T,hasta="2024-01-30")
    assert C.simultaneos(ops,tabla) == 1
    ops["a"]["ex_ny"] = "2024-01-05 09:59"
    with pytest.raises(ValueError):
        C.simultaneos(ops,tabla)
