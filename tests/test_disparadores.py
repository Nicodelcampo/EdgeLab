"""Entradas incrustadas: ninguna mira el futuro, y el ejecutor respeta stop, objetivo, huecos y tope de disparos."""
import numpy as np
import pandas as pd
import pytest

from edgelab.sdk import disparadores as DI
from edgelab.sdk import fichas as F
from test_fichas import FICHA, _mercado


def _sesion(n=40, c=600, semilla=1):
    r = np.random.default_rng(semilla); C = r.normal(0, 1, (n, c)).cumsum(1); O = np.c_[C[:, :1], C[:, :-1]]; H, L = np.maximum(O, C) + r.random((n, c)), np.minimum(O, C) - r.random((n, c)); V = r.exponential(100, (n, c)); q = r.random((n, c)) < .05
    for X in (O, H, L, C, V): X[q] = np.nan
    return DI.Sesion(O, H, L, C, V, 100, np.full(n, 20.0))


@pytest.mark.parametrize("nombre", sorted(DI.DISPARADORES))
def test_disparador_es_causal(nombre):
    s = _sesion(); D, S = DI.DISPARADORES[nombre](s); k = 400; t = DI.Sesion(*(X.copy() for X in (s.O, s.H, s.L, s.C, s.V)), s.i0, s.u); assert D[:, s.i0:].any()
    for X in (t.O, t.H, t.L, t.C, t.V): X[:, k:] = X[:, k:] * 3 + 50
    E, Z = DI.DISPARADORES[nombre](t); assert (E[:, :k] == D[:, :k]).all(); np.testing.assert_allclose(np.where(D, S, 0)[:, :k], np.where(E, Z, 0)[:, :k])


def test_extremos_iguales_a_pandas():
    s = _sesion(); d = pd.DataFrame(s.L.T); np.testing.assert_allclose(DI.minimo(s.L, 30), d.rolling(30, min_periods=1).min().to_numpy().T); np.testing.assert_allclose(DI.maximo(s.L, 7), d.rolling(7, min_periods=1).max().to_numpy().T)


def _plano(c=50): return [np.full((1, c), 100.0) for _ in range(4)]


def _correr(O, H, L, D, **k):
    a = dict(stop_atr=1.0, estructural=False, objetivo=0.0, tope=1, riesgo_min=0.05, riesgo_max=1.5); a.update(k); S = np.full(O.shape, 97.0)
    return DI.ejecutar(D, S, O, L, H, np.array([5.0]), 0, 50, np.array([49]), np.array([102.0]), np.array([True]), *a.values())


def test_ejecutor():
    O, H, L, _ = _plano(); D = np.zeros((1, 50), bool); D[0, [3, 10, 20]] = True
    x = _correr(O, H, L, D); assert len(x) == 1 and x[0, 1] == 4 and x[0, 4] == 102.0                       # entra en la vela siguiente, sale al final
    L[0, 8] = 90; O[0, 8] = 92; x = _correr(O, H, L, D, tope=3); assert x[0, 4] == 92.0 and x[0, 6] == 1      # hueco: sale en la apertura
    assert len(x) == 2 and x[1, 1] == 11                                                                       # segundo disparo, y el tercero no: está adentro
    x = _correr(O, H, L, D, estructural=True); assert x[0, 5] == 3.0                                           # riesgo hasta el nivel del disparador
    O, H, L, _ = _plano(); H[0, 6] = 110; x = _correr(O, H, L, D, objetivo=1.5); assert x[0, 4] == 107.5 and x[0, 2] == 6
    L[0, 6] = 90; assert _correr(O, H, L, D, objetivo=1.5)[0, 4] == 95.0                                       # misma vela: cuenta el stop


def test_ficha_con_disparador():
    M = _mercado(); M.V = np.full(M.O.shape, 10.0); f = {**FICHA, "entrada": {"disparador": "retroceso", "parametros": {"atr": 0.3}, "disparos": 3}, "stop_atr": 0.5}; O = F.operar(M, f)
    assert len(O) > 5 and O.fecha.is_unique and O.disparos.max() > 1 and np.allclose(O.R, O.bruto - O.costo)
    N = _mercado(); N.V = M.V.copy()
    for X in (N.O, N.H, N.L, N.C): X[40, M.col(955) + 1:] += 500; X[41:] += 500
    B = F.operar(N, f); k = M.ses[40]; pd.testing.assert_frame_equal(O[O.fecha <= k], B[B.fecha <= k])
    with pytest.raises(ValueError): F.completar({**FICHA, "stop_atr": "estructura"})
    with pytest.raises(ValueError): F.completar({**FICHA, "entrada": {"disparador": "no_existe"}})


def test_inmediata_con_enfriamiento():
    O, H, L, C = _plano(60)
    D, S = DI.DISPARADORES["inmediata"](DI.Sesion(O, H, L, C, np.ones_like(O), 0, np.array([5.0])))
    L[0, 5] = 90; O[0, 5] = 92                                           # primer stop en vela 5
    x0 = _correr(O, H, L, D, tope=3, enfriamiento=0)
    x10 = _correr(O, H, L, D, tope=3, enfriamiento=10)
    assert len(x0) == 2 and x0[0, 1] == 1 and x0[0, 2] == 5 and x0[1, 1] == 6
    assert len(x10) == 2 and x10[0, 2] == 5 and x10[1, 1] == 16          # espera 10 velas antes de reentrar
    with pytest.raises(ValueError): F.completar({**FICHA, "entrada": {"disparador": "inmediata", "enfriamiento": -1}})
