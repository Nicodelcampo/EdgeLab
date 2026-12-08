"""U1-CRUZADO trasladado: la escala del primer mes del sellado (2 h de 202609 unidas a 202610, semilla de septiembre)."""
import numpy as np
import pandas as pd

from edgelab.research import u1_cruzado_traslado as T
from edgelab.research import u1_oro as UO


def _ctx(desde: str, minutos: int, rango: float, sensor: str):
    t = ((pd.date_range(desde, periods=minutos, freq="min") - pd.Timestamp(0)) // pd.Timedelta("1s") + 60).to_numpy()
    c = np.full(minutos, 100.0)
    return dict(t=t, h=c + rango / 2, l=c - rango / 2, c=c, sensor=sensor)


def test_primer_mes_parcial_se_une_a_octubre_con_la_semilla():
    ctx = _ctx("2026-09-30 22:00", 120 + 3000, 3.0, "DK:USA500IDXUSD")
    mes, f = T.escala(ctx)
    assert set(np.unique(mes)) == {202610}
    assert f[202610] == UO.RANGO_M1_202609["DK:USA500IDXUSD"] / UO.R_USATECH       # no la mediana de las 2 h de septiembre


def test_primer_mes_parcial_fuera_de_octubre_no_dispara():
    mes, f = T.escala(_ctx("2026-11-30 22:00", 120 + 3000, 3.0, "DK:USA30IDXUSD"))
    assert set(np.unique(mes)) == {202612} and np.isnan(f[202612])


def test_meses_completos_usan_el_mes_anterior():
    mes, f = T.escala(_ctx("2026-10-01 00:00", 60 * 24 * 62, 2.5, "X"))
    assert np.isclose(f[202611], 2.5 / UO.R_USATECH)
