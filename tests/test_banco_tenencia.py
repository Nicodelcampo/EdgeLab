"""Banco de tenencia: panel sólo DESC, deriva plantada exacta, placebo y réplica determinista (datos sintéticos)."""
import math

import numpy as np
import pandas as pd
import pytest

from edgelab.discovery import banco_tenencia as B
from edgelab.holdout import a5_bloque


def _sintetico(desde="2008-02-01", hasta="2013-12-31", semilla=0):
    rng = np.random.default_rng(semilla)
    dias = [d for d in pd.bdate_range(desde, hasta) if a5_bloque(int(d.strftime("%Y%m%d"))) == "DESC"]
    filas = []
    for m in B.MERCADOS:
        p = 100.0
        for d in dias:
            pts = p + np.cumsum(rng.normal(0, [0.5, 0.4, 0.2, 0.3]))
            filas.append(dict(f=int(d.strftime("%Y%m%d")), mercado=m, p_ini=p, p_0930=pts[0], min_0930=570, p_1400=pts[1],
                              min_1400=840, p_1600=pts[2], min_1600=960, p_fin=pts[3], roll=0))
            p = pts[3]
    return pd.DataFrame(filas)


@pytest.fixture(scope="module")
def panel():
    return B.armar_panel(_sintetico(), {m: 0.05 for m in B.MERCADOS})


def test_rechaza_sesiones_fuera_de_desc():
    T = _sintetico("2009-03-02", "2009-03-31")
    malo = T.iloc[:1].copy()
    malo["f"] = 20090105                                   # enero 2009 no es DESC
    with pytest.raises(ValueError):
        B.armar_panel(pd.concat([T, malo]), {m: 0.05 for m in B.MERCADOS})


def test_no_hay_tenencia_entre_tramos(panel):
    corte = B._cortes_desc(panel.fechas)
    assert corte.sum() > 1
    assert np.isnan(panel.tramos[corte, :, 0]).all()


def test_deriva_suma_el_efecto_en_desvios(panel):
    o = B.Ops(np.array([4 * 200 + 3]), np.array([4 * 203 + 3]), np.array([2]), np.array([-1.0]), np.array([200]))
    der = B.deriva_plantada(panel, o, np.array([0.3]))
    cero = np.ones(panel.n_dias)
    r0, _, ok0 = B.rendimiento(panel, o, B._acum(panel, cero, None))
    r1, _, ok1 = B.rendimiento(panel, o, B._acum(panel, cero, der))
    assert ok0[0] and ok1[0]
    assert math.isclose(r1[0] - r0[0], 0.3, rel_tol=1e-9)


def test_placebo_conserva_la_tenencia(panel):
    o = B.Ops(np.array([40, 80]), np.array([52, 95]), np.array([0, 1]), np.array([1.0, -1.0]), np.array([10, 20]))
    p = o.desplazar(7, panel.n_dias)
    assert (p.b1 - p.b0 == o.b1 - o.b0).all() and (p.b0 == o.b0 + 28).all()


@pytest.mark.parametrize("familia", B.FAMILIAS)
def test_replica_determinista(panel, familia):
    a = B.replica(panel, familia, "realista", 0.2, "clase", 3, n_placebo=10, n_min_plantar=15)
    b = B.replica(panel, familia, "realista", 0.2, "clase", 3, n_placebo=10, n_min_plantar=15)
    assert a == b or all((a[k] == b[k]) or (isinstance(a[k], float) and math.isnan(a[k]) and math.isnan(b[k])) for k in a)
    assert a["celdas"] == len(B.grilla(familia)) and a["n_plantadas"] >= 1


def test_bh():
    assert B.bh(np.array([0.001, 0.02, 0.5]), 0.10).tolist() == [True, True, False]
    assert not B.bh(np.array([0.2, 0.5]), 0.10).any()
