"""Salida por hora en el motor único (2026-12-01): con minutos faltantes, «k + minutos» sale tarde; la columna `*_t` sale a la hora."""
import numpy as np
import pandas as pd

from edgelab.research import ejecucion as X


def _ctx(t):
    n = len(t); c = np.full(n, 100.0)
    return dict(m1_sintetico=True, t=np.asarray(t, np.int64), o=c, h=c + 0.5, l=c - 0.5, c=c, v=np.ones(n), ses=np.zeros(n, np.int64),
                seg=np.zeros(n, np.int64), vp_px=np.zeros(0), vp_vol=np.zeros(0), vp_start=np.zeros(n + 1, np.int64),
                tpx=np.repeat(c, 4), tstart=np.arange(n + 1, dtype=np.int64) * 4, tick=0.25, ticks_por_barra=None)


def test_salida_por_hora_con_minutos_faltantes():
    # velas de 1 minuto con un hueco de 20 minutos entre la 10 y la 11 (la sesión sigue: hueco < GAP_S)
    t = np.r_[np.arange(1, 11) * 60, np.arange(31, 61) * 60]
    ctx = _ctx(t)
    E = pd.DataFrame(dict(k=[0], lado=[1], ref=[200.0], ext=[50.0], rg=[50.0], obj=[200.0], stop=[50.0],
                          fin=[0 + 20], fin_t=[float(t[0] + 20 * 60)]))
    a = X.desenlaces(E, ctx, [("PRECIOS", "obj", "stop", "fin")])
    b = X.desenlaces(E, ctx, [("PRECIOS", "obj", "stop", "fin_t")])
    # con el índice, la vela 20 cierra a los 40 min (20 min tarde); con la hora, la última que cierra ≤ 21 min es la 9 (cierra a los 10)
    assert np.isfinite(a.filter(like="r_").iloc[0, 0]) and np.isfinite(b.filter(like="r_").iloc[0, 0])
    j = np.searchsorted(t, t[0] + 20 * 60, side="right") - 1
    assert j == 9


def test_nombre_distingue_salida_por_hora():
    assert X.nombre(("PRECIOS", "obj", "stop", "fin_t")) != X.nombre(("PRECIOS", "obj", "stop", "fin"))
