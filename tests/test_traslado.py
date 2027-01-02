"""El traslado estándar: el reloj no pierde ni inventa precios, la regla trasladada opera lo mismo en un NQ disfrazado y el umbral sólo mira el pasado."""
import numpy as np
import pandas as pd
import pytest

from edgelab.sdk import fichas as F, senales as S, traslado as T


def _mercado(sym="NQ", n=400, semilla=1):
    g = np.random.default_rng(semilla); f = pd.bdate_range("2012-01-02", periods=n); ses = (f.year * 10000 + f.month * 100 + f.day).to_numpy(np.int64)
    C = 3000 + np.cumsum(g.normal(0, 1.0, n * S.COLUMNAS_MIN)).reshape(n, -1); O = np.c_[np.r_[3000, C[:-1, -1]], C[:, :-1]]; e = np.abs(g.normal(0, .5, C.shape)); H, L = np.maximum(O, C) + e, np.minimum(O, C) - e
    t = pd.DataFrame(dict(c16=C[:, 960 - S.M0 - 1], c=C[:, -1], c_crudo=C[:, -1], empalme=np.zeros(n, bool), atr=np.full(n, 40.0)), index=ses); return S.Mercado(sym, ses, np.full(n, "DESC"), np.r_[False, np.ones(n - 1, bool)], np.zeros(n, bool), O, H, L, C, t, np.ones(C.shape))


def _disfrazar(M, sym, escala):
    """Pone las velas de `M` en las horas de otro mercado, con otro precio. Devuelve lo mismo que queda de `M` (sin los minutos que el otro no tiene) y el disfrazado."""
    a, b = T.cortes(sym); X, Y = {}, {}
    for k in "OHLCV":
        Z = getattr(M, k).copy(); W = np.full(Z.shape, np.nan); k0 = 1.0 if k == "V" else escala
        for n, P, Q, r in ((a, 0, 930, 0), (b - a, 930, 1320, a)):
            h = n // 2
            if n <= Q - P: Z[:, P + h:Q - (n - h)] = np.nan; W[:, r:r + h] = Z[:, P:P + h] * k0; W[:, r + h:r + n] = Z[:, Q - (n - h):Q] * k0
        Z[:, 1320:] = np.nan; X[k], Y[k] = Z, W
    t = M.S.assign(atr=M.S.atr * escala, **{k: M.S[k] * escala for k in ('c16', 'c', 'c_crudo')}); return S.Mercado("NQ", M.ses, M.bloque, M.contigua, M.empalme, *(X[k] for k in "OHLC"), M.S, X["V"]), S.Mercado(sym, M.ses, M.bloque, M.contigua, M.empalme, *(Y[k] for k in "OHLC"), t, Y["V"])


@pytest.mark.parametrize("sym", ["GC", "CL", "ZN", "HG"])
def test_el_reloj_no_pierde_ni_inventa(sym):
    M = _mercado(sym, 30); R = T.reloj_propio(M); a, b = T.cortes(sym)
    assert np.allclose(R.O[:, 930], M.O[:, a]) and np.allclose(R.O[:, 0], M.O[:, 0]) and np.allclose(R.C[:, 1319], M.C[:, b - 1]) and np.allclose(R.C[:, -1], M.C[:, -1])
    assert np.allclose(np.nanmax(R.H, 1), M.H.max(1)) and np.allclose(np.nanmin(R.L, 1), M.L.min(1)) and np.allclose(np.nansum(R.V, 1), M.V.sum(1))
    assert np.allclose(R.S.c16, M.C[:, b - 1])
    for m in (-355, -200, 100, 569, 570, 600, 959, 960, 1019):
        if np.isfinite(R.O[0, m - S.M0]) and m not in (570 + 195, 990): assert np.allclose(R.O[:, m - S.M0], M.O[:, T.minuto_real(sym, m) - S.M0]), m


def test_el_hueco_se_llena_plano_y_sin_volumen():
    M = _mercado("GC", 30); R = T.reloj_propio(M); L = T.sin_hueco(R); q = slice(930, 1320); assert np.isfinite(R.C[:, q]).sum(1).max() == 310 and np.isfinite(L.C[:, q]).all() and np.allclose(np.nansum(L.V, 1), np.nansum(R.V, 1))
    v = np.isfinite(R.C); assert np.allclose(L.C[v], R.C[v]) and np.allclose(np.nanmax(L.H, 1), np.nanmax(R.H, 1)) and (L.H[:, q][~v[:, q]] == L.L[:, q][~v[:, q]]).all()


def test_mercado_con_la_misma_sesion_queda_igual():
    M = _mercado("ES", 5); assert T.reloj_propio(M) is M


FICHAS = [dict(id="ibs", senal="IBS10", ventana=["18:05", "15:55"], stop_atr=.5), dict(id="caida", senal="CAIDA_FUERTE", parametros=dict(propia=True), ventana=["09:30", "15:55"], stop_atr=.4),
          dict(id="giro", senal="SIEMPRE", ventana=["09:30", "15:55"], entrada=dict(disparador="giro", hasta="12:00"), stop_atr=.4, objetivo_r=2), dict(id="limite", senal="SIEMPRE", ventana=["18:05", "15:55"], entrada=dict(limite_atr=.2), stop_atr=.5),
          dict(id="rango", senal="SIEMPRE", ventana=["09:30", "15:55"], entrada=dict(disparador="ruptura_rango", parametros=dict(rangos=[15])), stop_atr=.4)]


@pytest.mark.parametrize("sym", ["CL", "GC", "HG"])
@pytest.mark.parametrize("f", FICHAS, ids=lambda f: f["id"])
def test_en_un_nq_disfrazado_opera_lo_mismo(f, sym):
    A, B = _disfrazar(_mercado(), sym, .01); fr = T.frecuencias(A, [f]); g, reloj, _ = T.trasladar(f, sym, fr); assert reloj == "propio"
    x = F.operar(A, {**f, "mercados": ["NQ"]}); y = F.operar(T.reloj_propio(B), g); x, y = (d[d.clase == "EVENTO"].set_index("fecha") for d in (x, y))
    if f["id"] == "ibs": i = x.index.intersection(y.index); assert len(i) > 20; x, y = x.loc[i], y.loc[i]          # el umbral por frecuencia puede elegir otros días; los comunes son iguales
    else: assert x.index.equals(y.index) and len(x) > 20
    assert np.allclose(x.bruto, y.bruto, atol=1e-6) and np.allclose(x.mae, y.mae, atol=1e-6) and np.allclose(x.unidad * .01, y.unidad) and (x.lado == y.lado).all()


def test_hacia_el_origen_es_la_misma_regla():
    M = _mercado()
    for f in FICHAS: g, r, _ = T.trasladar(f, "NQ", {}); a, b = F.operar(M, {**f, "mercados": ["NQ"]}), F.operar(M, g); assert r == "NY" and np.allclose(a.R, b.R) and g["senal"] == f["senal"]


def test_el_umbral_iguala_la_frecuencia_y_no_mira_el_futuro():
    M = _mercado(n=1500); f = S.trasladada(M, "IBS10", {}, .25, ("tope",)); assert abs(f["activa"][300:].mean() - .25) < .06
    N = _mercado(n=1500); N.C[900:] = N.O[900:]; N.H[900:] += 50; g = S.trasladada(N, "IBS10", {}, .25, ("tope",)); assert (f["activa"][:900] == g["activa"][:900]).all()


def test_lo_que_no_tiene_sentido_dice_por_que():
    with pytest.raises(T.NoAplica): T.trasladar(dict(id="x", senal="REBALANCEO_60_40", ventana=["18:05", "15:55"]), "GC", {})
    with pytest.raises(T.NoAplica): T.trasladar(dict(id="x", senal="PRIMA_IV", ventana=["18:05", "15:55"]), "CL", {})
    g, r, n = T.trasladar(dict(id="x", senal="ESTRES_VIX", ventana=["18:05", "15:55"]), "ZN", {}); assert g["invertir"] and r == "NY" and g["contrato"] == {"ZN": "ZN"}
    assert T.trasladar(dict(id="x", senal="ESTRES_VIX", ventana=["18:05", "15:55"]), "CL", {})[0]["contrato"] == {"CL": "MCL"}
    assert T.trasladar(dict(id="x", senal="SIEMPRE", ventana=["12:55", "15:55"]), "HG", {})[0]["ventana"][0] == "13:35"


def test_el_ajuste_por_cambio_de_contrato_no_entra_en_los_porcentajes():
    """Reproduce el error del 2026-12-28: con un cambio de contrato, `c16` corre todo lo anterior y un retorno o un hueco medidos contra él salen mal."""
    M = _mercado(n=60); salto = 3500.0; C16 = M.S.c16.to_numpy(); A = M.S.copy(); A.iloc[:40, [A.columns.get_loc("c16"), A.columns.get_loc("c")]] += salto; A.iloc[40, A.columns.get_loc('empalme')] = True          # el contrato cambia en la sesión 40
    r = np.r_[np.nan, C16[1:] / C16[:-1] - 1]; k = np.arange(60) != 40; assert np.allclose(S.retorno16(A)[k], r[k], equal_nan=True) and np.allclose(S.cierre16_previo(A)[1:40], C16[:39])
    mal = np.r_[np.nan, A.c16.to_numpy()[1:] / A.c16.to_numpy()[:-1] - 1]; assert abs(mal[20] / r[20] - 1) > .4          # la cuenta vieja achicaba el retorno a menos de la mitad


def test_la_revision_caza_una_senal_que_usa_el_cierre_corrido(monkeypatch):
    from edgelab.sdk import piezas as P
    M = _mercado(); s = S.Senal(lambda M: S._r(M.primera(M.O, 570, 5) > M.previo(M.S.c16.to_numpy(float)), M.contigua), S.FUTUROS_16, 571, "prueba"); monkeypatch.setitem(S.SENALES, "MALA", s); assert any("cierre corrido" in x for x in P.revisar_senal(M, "MALA"))
    s = S.Senal(lambda M: S._r(M.primera(M.O, 570, 5) > S.cierre16_previo(M.S), M.contigua), S.FUTUROS_16, 571, "prueba"); monkeypatch.setitem(S.SENALES, "BUENA", s); assert not any("cierre corrido" in x for x in P.revisar_senal(M, "BUENA"))
