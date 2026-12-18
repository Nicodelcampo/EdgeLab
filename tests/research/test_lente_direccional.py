"""Lente direccional: las entradas disparan con velas cerradas y entran después (K61)."""
import numpy as np

from edgelab.research import lente_direccional as LD


def _dia(n=385, o0=0.0):
    o = np.full(n, o0); h = o + 0.001; l = o - 0.001; c = o.copy(); return o, h, l, c


def test_base_y_espera():
    o, h, l, c = _dia()
    assert LD.base(o, h, l, c, 0.01, np.nan, 0.0) == (0, o[0])
    assert LD.esperar("10:00")(o, h, l, c, 0.01, np.nan, 0.0)[0] == 30


def test_retroceso_toca_limite_y_no_mira_despues():
    o, h, l, c = _dia(); l[40] = -0.006
    i, p = LD.retroceso(0.5)(o, h, l, c, 0.01, np.nan, 0.0)
    assert i == 40 and p == -0.005
    l2 = l.copy(); l2[40] = -0.001; l2[200] = -0.02       # después de las 12:00 no cuenta
    assert LD.retroceso(0.5)(o, h, l2, c, 0.01, np.nan, 0.0) is None


def test_ruptura_entra_en_la_vela_siguiente():
    o, h, l, c = _dia(); c[50] = 0.01; o[51] = 0.011
    assert LD.ruptura_apertura(30)(o, h, l, c, 0.01, np.nan, 0.0) == (51, 0.011)


def test_gap_y_minimo_previo():
    o, h, l, c = _dia()
    assert LD.con_gap(True)(o, h, l, c, 0.01, np.nan, -0.002) == (0, 0.0)
    assert LD.con_gap(True)(o, h, l, c, 0.01, np.nan, 0.002) is None
    l[10] = -0.01; c[10:20] = -0.008; c[20] = 0.0005; o[21] = 0.0007
    assert LD.recupera_minimo_previo()(o, h, l, c, 0.01, -0.005, 0.0) == (21, 0.0007)


def test_catalogo_fijo():
    k = LD.catalogo(); assert "BASE_0930" in k and len(k) == 22
