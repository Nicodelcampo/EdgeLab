"""Tanda de ideas: entra después de mirar, no usa futuro, encuentra un efecto plantado y no inventa uno."""
import numpy as np
import pandas as pd
import pytest

from edgelab.sdk import senales as Q
from edgelab.sdk import tanda as N


class M_:
    def __init__(s, n=600):
        g = np.random.default_rng(1); f = pd.bdate_range("2020-01-02", periods=n); s.ses = f.strftime("%Y%m%d").astype(int).to_numpy(); s.ok = np.ones(n, bool); s.u = np.full(n, 10.); s.F = 1000 + np.cumsum(g.normal(0, .3, (n, 1500)), 1)
    def p(s, a): return np.asarray(s.F[:, a - Q.M0 - 1], float)
    def ayer(s, x): return np.r_[np.nan, x[:-1]]


def _operar(plantado, efecto):
    def f(M, fila, ent, sal, lado, stop): g = np.random.default_rng(2).normal(0, .3, len(fila)); return pd.DataFrame(dict(fecha=M.ses[fila], bruto=lado * (g + efecto * plantado), costo=.01, u=10.))
    return f


def test_entra_despues_de_mirar():
    with pytest.raises(ValueError): N.Regla("RTY", np.sign, "10:00", "15:55", mira="10:00")


def test_encuentra_lo_plantado_y_no_inventa():
    M = M_(); w = np.random.default_rng(3).choice([-1., 0., 1.], len(M.ses)); r = N.Regla("RTY", lambda s: w, "09:32", "15:55")
    e, p = N.correr(M, _operar(w, .2), r); assert len(e) == (w != 0).sum() and e.bruto.mean() > .15 and p < .01
    assert abs(N.correr(M, _operar(w, 0.), r)[0].bruto.mean()) < .05


def test_no_usa_futuro_y_lo_detecta(monkeypatch):
    M = M_(); r = N.Regla("RTY", lambda s: np.ones(len(s)), "10:01", "15:55", mira="10:00"); F = M.F; assert N.cambian_con_futuro(M, r) == 0 and M.F is F
    monkeypatch.setattr(M_, "p", lambda s, a: np.asarray(s.F[:, a - Q.M0 + 5], float)); assert N.cambian_con_futuro(M, r) > 0


def test_tercios_no_cuenta_hoy():
    x = pd.Series(np.r_[np.arange(30.), 100., 0.]); t = N.tercios(x, 20); assert t.iloc[30] == 1 and t.iloc[31] == -1 and t.iloc[5] == 0
