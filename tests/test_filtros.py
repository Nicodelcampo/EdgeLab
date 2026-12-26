"""Los rasgos de `edgelab/sdk/filtros.py` no miran el futuro y las zonas se leen del lado correcto."""
import numpy as np
import pandas as pd

from edgelab.sdk import filtros as FI
from edgelab.sdk.senales import Mercado


def _mercado(n: int) -> Mercado:
    """Sesiones inventadas con huecos de precio y minutos faltantes, para que haya zonas de todos los tipos."""
    r = np.random.default_rng(7); ses = pd.bdate_range("2015-01-05", periods=n).strftime("%Y%m%d").astype(int).to_numpy(); w = np.where(r.random((n, 1380)) < 0.02, 8, 1) * r.normal(0, 1.5, (n, 1380)); c = 4000 + np.cumsum(w).reshape(n, 1380); o = c - 0.6 * w; h, l = np.maximum(o, c) + 0.3, np.minimum(o, c) - 0.3; falta = r.random((n, 1380)) < 0.03; falta[:, 0] = False
    for A in (o, h, l, c): A[falta] = np.nan
    si = np.ones(n, bool); si[0] = False; return Mercado("INVENTADO", ses, np.full(n, "DESC"), si, np.zeros(n, bool), o, h, l, c, pd.DataFrame(index=ses), np.where(falta, np.nan, r.integers(50, 500, (n, 1380)).astype(float)))


def _entradas(M: Mercado, u: np.ndarray) -> pd.DataFrame:
    f = []
    for i in range(40, len(M.ses)):
        for j in (0, 1, 4, 20, 700, 955 - 360, 1200):
            if np.isfinite(M.O[i, j]) and np.isfinite(u[i]): f += [(M.ses[i], j + FI.M0, M.O[i, j], s, u[i]) for s in (1.0, -1.0)]
    return pd.DataFrame(f, columns=["ses", "m_ent", "p_ent", "lado", "u"])


def test_cambiar_el_futuro_no_cambia_nada(monkeypatch):
    d = pd.bdate_range("2014-10-01", "2015-06-01"); monkeypatch.setattr(FI, "_cboe", lambda: pd.DataFrame(dict(vix_close=15 + np.sin(np.arange(len(d)))), index=d))
    M = _mercado(60); u = FI.ancho_sesion(M); T = _entradas(M, u); X, F = FI.rasgos(M, T); assert X.shape[1] > 120
    for i in (45, 58):
        for j in (0, 4, 700):
            N = _mercado(60)
            for A in (N.O, N.H, N.L, N.C): A[i, j:] *= 1.07; A[i + 1:] *= 0.9
            N.O[i, j] = M.O[i, j]                                                      # la apertura de la vela de entrada es el precio al que se entra
            N.V[i, j:] *= 9; N.V[i + 1:] *= 9; q = (T.ses == M.ses[i]) & (T.m_ent == j + FI.M0); assert q.any(); Y, G = FI.rasgos(N, T); np.testing.assert_allclose(X[q], Y[q], rtol=1e-5, atol=1e-6)
            for a, b in zip(F, G): np.testing.assert_allclose(a[q], b[q], rtol=1e-5, atol=1e-6)


def test_lado_y_distancia_de_las_zonas():
    e, tramo = np.array([10, 10]), np.zeros(30, np.int64); z = lambda *x: np.array(x, float); mira = lambda s: FI._mirar(e, np.array([s, s]), z(100, 100), z(10, 10), np.array([3, 5, 10]), np.array([99, 99, 99]), z(102, 95, 101), z(103, 97, 101.5), z(-1, 1, -1), tramo, 1000)[0]
    c, v = mira(1.0), mira(-1.0); np.testing.assert_allclose(c[[0, 1, 2, 3, 4, 5]], [0.2, 0.2, 0.3, 0.3, 1, 1]); np.testing.assert_allclose(v[[0, 1, 2, 3]], [0.3, 0.3, 0.2, 0.2])      # la nacida en la vela de entrada no cuenta


def test_examinar_encuentra_lo_que_hay_y_no_lo_que_no():
    r = np.random.default_rng(3); n = 4000; X = r.uniform(-1, 1, (n, 30)); y = 0.3 * X[:, 4] + r.normal(size=n); t, nulo = FI.examinar(X, y, np.repeat(np.arange(n // 4), 4)); lim = np.quantile(nulo, 0.95); assert t.argmax() == 4 and t[4] > lim and (np.abs(np.delete(t, 4)) < lim + 1).all()


def test_el_cambio_de_contrato_no_mezcla_precios(monkeypatch):
    d = pd.bdate_range("2014-10-01", "2015-06-01"); monkeypatch.setattr(FI, "_cboe", lambda: pd.DataFrame(dict(vix_close=15 + np.sin(np.arange(len(d)))), index=d)); A = _mercado(60); B = _mercado(60)
    for m in (A, B):
        m.empalme[50] = True
        for X in (m.O, m.H, m.L, m.C, m.V): X[50, :245] = np.nan                                       # el contrato nuevo suele arrancar cuatro horas tarde
    for X in (B.O, B.H, B.L, B.C): X[50:] += 300.0                                                    # el mismo mercado con otro salto de contrato
    u = FI.ancho_sesion(A); T = _entradas(A, u); Z = T.copy(); Z.loc[Z.ses >= A.ses[50], "p_ent"] += 300.0; X, _ = FI.rasgos(A, T); Y, _ = FI.rasgos(B, Z); q = T.ses >= A.ses[50]; assert q.any(); np.testing.assert_allclose(X[q], Y[q], rtol=1e-3, atol=1e-3)
    c = FI.corrimiento(B) - FI.corrimiento(A); np.testing.assert_allclose(c, np.where(np.arange(60) >= 50, 300.0, 0.0))
    assert X.loc[T.ses == A.ses[50], ["AYER:lugar_en_ayer", "PERFIL:poc_de_ayer"]].isna().all().all() and X.loc[T.ses > A.ses[50], "CONTEXTO:tendencia_20"].notna().all()
