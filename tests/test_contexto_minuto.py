"""El contexto de cada operación usa sólo precios anteriores a la entrada y se da vuelta con el lado."""
import numpy as np
import pandas as pd
import pytest

from edgelab.sdk import contexto_minuto as X
from edgelab.sdk import senales as Q


class _M:
    def __init__(s, ses): s.ses = ses; n = len(ses); s.u = np.full(n, 10.); s.F = 1000 + np.random.default_rng(2).normal(0, 1, (n, 1380)).cumsum(1)
    def p(s, a): return s.F[:, a - Q.M0 - 1].copy()
    def ayer(s, x): return np.r_[np.nan, np.asarray(x, float)[:-1]]


def _caso(monkeypatch):
    ses = pd.bdate_range("2015-01-01", periods=300).strftime("%Y%m%d").astype(int).to_numpy(); d = pd.Series(np.arange(300.) + 1, ses); monkeypatch.setattr(X.C, "leer", lambda n: pd.DataFrame({"real10": d}))
    monkeypatch.setattr("edgelab.sdk.datos.cargar_vix_dtb3_causal", lambda: pd.DataFrame(dict(fecha=ses, vc=d.to_numpy())))
    return _M(ses), pd.DataFrame(dict(mercado="NQ", ses=ses, minuto=np.where(np.arange(300) % 2, 600, 700), lado=1., r=0.))


def test_no_mira_despues_de_entrar(monkeypatch):
    M, T = _caso(monkeypatch); a = pd.concat(X.contexto({"NQ": M}, T), axis=1); M.F[250, T.minuto[250] - Q.M0:] += 500; M.F[251:] += 900; b = pd.concat(X.contexto({"NQ": M}, T), axis=1); pd.testing.assert_frame_equal(a[:251], b[:251])
    s, _ = X.contexto({"NQ": M}, T.assign(lado=-1.)); assert np.allclose(s[:251], -a[s.columns][:251])


def test_de_operaciones_rechaza_entradas_fuera_de_la_sesion():
    T = pd.DataFrame(dict(mercado="NQ", sesion=[20200103, 20200102], lado=["VENTA", "COMPRA"], entra_ny=["2020-01-02 18:05", "2020-01-02 09:31"], R_bruto=[.1, .2])); x = X.de_operaciones(T); assert list(x.minuto) == [571, -355] and list(x.lado) == [1., -1.]
    with pytest.raises(ValueError): X.de_operaciones(T.assign(entra_ny="2020-01-05 09:31"))
