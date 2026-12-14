"""Catálogo de condiciones (2026-12-12): causalidad por prefijo, casos borde, calendario y estadística. Fixtures sintéticos chicos."""
import datetime as dt
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from edgelab.research import catalogo_condiciones as cc


def _m1(fechas, semilla=0, salto_en=None, salto=0.0):
    """Velas M1 sintéticas con marca de cierre en hora NY: sesión = 18:01 del día hábil previo .. 17:00 de la fecha."""
    rng = np.random.default_rng(semilla)
    idx, px, p = [], [], 1000.0
    for f in fechas:
        d = dt.datetime(f // 10000, f // 100 % 100, f % 100)
        ini = d - dt.timedelta(hours=5, minutes=59)                      # 18:01 del día anterior
        if salto_en is not None and f == salto_en:
            p += salto
        for k in range(0, 23 * 60, 5):                                   # una vela cada 5 min alcanza para la estructura
            idx.append(ini + dt.timedelta(minutes=k))
            p += rng.normal(0, 0.2)
            px.append(p)
    c = np.asarray(px)
    o = np.r_[c[0], c[:-1]]
    h = np.maximum(o, c) + 0.05
    l = np.minimum(o, c) - 0.05
    return pd.DataFrame(dict(o=o, h=h, l=l, c=c), index=pd.DatetimeIndex(idx))


def _habiles(desde, n, saltear_mes=None):
    d, out = desde, []
    while len(out) < n:
        if d.weekday() < 5 and (saltear_mes is None or (d.year, d.month) != saltear_mes):
            out.append(int(d.strftime("%Y%m%d")))
        d += dt.timedelta(days=1)
    return out


FECHAS = _habiles(dt.date(2015, 1, 5), 420, saltear_mes=(2015, 6))


@pytest.fixture(scope="module")
def S():
    return cc.resumen_sesiones(_m1(FECHAS))


@pytest.fixture(scope="module")
def X(S):
    return cc.condiciones_mercado(S)


def test_resumen_sesiones_campos(S):
    assert list(S.index) == FECHAS
    M = _m1(FECHAS[:3])
    s = cc.resumen_sesiones(M)
    f = FECHAS[1]
    d = M[cc.fecha_operativa(M.index) == f]
    m = d.index.hour * 60 + d.index.minute
    assert s.loc[f, "o"] == d["o"].iloc[0] and s.loc[f, "c"] == d["c"].iloc[-1]
    assert s.loc[f, "p930"] == d["c"][(m >= 18 * 60) | (m <= 570)].iloc[-1]
    assert s.loc[f, "c16"] == d["c"][(m >= 18 * 60) | (m <= 960)].iloc[-1]
    assert s.loc[f, "noche_h"] == d["h"][(m >= 18 * 60) | (m <= 570)].max()
    assert not s["contigua"].iloc[0] and s["contigua"].iloc[1]


def test_hueco_corta_contiguidad(S):
    j = FECHAS.index(_habiles(dt.date(2015, 7, 1), 1)[0])
    assert not S["contigua"].iloc[j] and S["contigua"].iloc[j - 1]


def test_columnas_y_valores(X):
    assert set(X.columns) == set(cc.POR_MERCADO)
    v = X.to_numpy()
    assert np.all(np.isnan(v) | (v == 0) | (v == 1))
    assert X.iloc[0].isna().all()                                       # primera sesión: nada definido (borde)


def _perturbar_despues(S, k, apertura=False):
    """Copia de S con el futuro (filas > k) cambiado y, en la fila k, todo lo que se conoce después del momento de decisión."""
    T = S.copy()
    rng = np.random.default_rng(99)
    cols = ["o", "h", "l", "c", "p930", "c16", "noche_h", "noche_l", "c_crudo"]
    T.iloc[k + 1:, [T.columns.get_loc(c) for c in cols]] += rng.normal(0, 30, (len(T) - k - 1, len(cols)))
    tarde = ["h", "l", "c", "c16", "c_crudo"] + ([] if apertura else ["o", "p930", "noche_h", "noche_l"])
    T.iloc[k, [T.columns.get_loc(c) for c in tarde]] += 50.0
    return T


@pytest.mark.parametrize("k", [25, 140, 300, 419])
def test_causalidad_por_prefijo(S, X, k):
    previo = [c for c in cc.POR_MERCADO if cc.CONDICIONES[c]["momento"] == "cierre_previo"]
    apert = [c for c in cc.POR_MERCADO if cc.CONDICIONES[c]["momento"] == "apertura_ny"]
    Y = cc.condiciones_mercado(_perturbar_despues(S, k))
    pd.testing.assert_series_equal(X.iloc[k][previo], Y.iloc[k][previo], check_names=False)
    Z = cc.condiciones_mercado(_perturbar_despues(S, k, apertura=True))
    pd.testing.assert_series_equal(X.iloc[k][previo + apert], Z.iloc[k][previo + apert], check_names=False)
    P = cc.condiciones_mercado(S.iloc[:k + 1])                          # prefijo: la última fila (borde) da lo mismo
    pd.testing.assert_series_equal(X.iloc[k], P.iloc[k], check_names=False)


def test_empalme_futuro_no_cambia_el_pasado():
    f = FECHAS[:200]
    M = _m1(f, semilla=3, salto_en=f[150], salto=40.0)
    A = cc.condiciones_mercado(cc.resumen_sesiones(M))
    B = cc.condiciones_mercado(cc.resumen_sesiones(M, {f[150]: 40.0}))
    pd.testing.assert_frame_equal(A.iloc[:150], B.iloc[:150])
    # sin ajustar, el salto se ve como gap y rango verdadero enorme; ajustado no
    assert A["gap_grande"].iloc[150] == 1.0
    assert B["gap_grande"].iloc[150] == 0.0


def test_umbral_por_percentil_tiene_minimo(X):
    assert X["vol_alta"].iloc[:cc.MIN_PCTL + 15].isna().all()
    assert X["vol_alta"].iloc[-50:].notna().all()
    assert 0.05 < X["vol_alta"].mean() < 0.40


def test_pctl_previo_no_se_incluye():
    x = np.array([1.0, 2, 3, 4, 100])
    p = cc._pctl_previo(x, 10, 2)
    assert np.isnan(p[:2]).all() and p[4] == 100.0 and p[2] == 100.0


def test_calendario():
    fechas = _habiles(dt.date(2019, 1, 1), 260)
    ev = [(int(dt.datetime(2019, 1, 30, 19, 0).replace(tzinfo=dt.timezone.utc).timestamp()), "FOMC_DECISION", "tier1"),
          (int(dt.datetime(2019, 3, 8, 13, 30).replace(tzinfo=dt.timezone.utc).timestamp()), "NFP_EMPLOYMENT_SITUATION", "tier1"),
          (int(dt.datetime(2019, 7, 11, 12, 30).replace(tzinfo=dt.timezone.utc).timestamp()), "CPI", "tier1")]
    C = cc.condiciones_calendario(fechas, ev, tier1=("FOMC_DECISION", "NFP_EMPLOYMENT_SITUATION", "CPI"))
    assert C.loc[20190130, "cal_fomc"] == 1 and C["cal_fomc"].sum() == 1
    assert C.loc[20190129, "cal_pre_fomc"] == 1
    assert C.loc[20190308, "cal_nfp"] == 1 and C.loc[20190308, "cal_tier1_0830"] == 1     # 13:30 UTC = 08:30 EST
    assert C.loc[20190711, "cal_cpi"] == 1 and C.loc[20190711, "cal_tier1_0830"] == 1     # 12:30 UTC = 08:30 EDT
    assert C.loc[20190130, "cal_tier1_0830"] == 0                                          # 14:00, no 08:30
    assert C.loc[20190118, "cal_opex"] == 1 and C["cal_opex"].sum() == 12
    assert C.loc[20190314, "cal_vto_trimestral"] == 1 and C.loc[20190117, "cal_vto_trimestral"] == 0
    assert C.loc[20190131, "cal_fin_mes"] == 1 and C.loc[20190130, "cal_fin_mes"] == 1 and C.loc[20190129, "cal_fin_mes"] == 0
    assert C.loc[20190101, "cal_inicio_mes"] == 1 and C.loc[20190102, "cal_inicio_mes"] == 1
    assert C["cal_semana_opex"].sum() == 60


def test_vix():
    f = _habiles(dt.date(2016, 1, 4), 400)
    v = np.r_[np.full(300, 15.0), np.full(100, 30.0)]
    V = pd.DataFrame(dict(vix_prev_close=v, vix9d_prev_close=v + np.where(np.arange(400) % 2, 1, -1)), index=f)
    C = cc.condiciones_vix(V)
    assert C["vix_alto"].iloc[:120].isna().all() and C["vix_alto"].iloc[300] == 1.0 and C["vix_alto"].iloc[200] == 0.0
    assert C["vix_invertido"].sum() == 200


def test_frecuencia():
    f = _habiles(dt.date(2020, 1, 1), 21 * 24)
    x = pd.Series(0.0, index=f)
    x.iloc[::5] = 1.0
    r = cc.frecuencia(x)
    assert r["n_eventos"] == len(f[::5]) and abs(r["tasa_base"] - 0.2) < 0.01
    assert 3.5 < r["eventos_mes_media"] < 5 and r["meses_con_evento"] == 1.0
    assert cc.frecuencia(pd.Series([np.nan, np.nan], index=[20200101, 20200102]))["n_sesiones"] == 0


def test_n_efectivo_y_phi():
    assert cc.n_efectivo(np.eye(4)) == pytest.approx(4.0)
    assert cc.n_efectivo(np.ones((4, 4))) == pytest.approx(1.0)
    rng = np.random.default_rng(1)
    idx = np.arange(1000)
    a = pd.Series((rng.random(1000) < 0.3).astype(float), index=idx)
    assert cc.phi(a, a) == pytest.approx(1.0)
    assert cc.phi(a, 1 - a) == pytest.approx(-1.0)
    assert np.isnan(cc.phi(a.iloc[:100], a.iloc[:100]))                 # pocas fechas en común
    em = cc.entre_mercados({"ES": a, "NQ": a, "GC": 1 - a})
    assert em["rho_dentro_clase"] == pytest.approx(1.0) and em["rho_entre_clases"] == pytest.approx(-1.0)
    assert em["clases"]["Equity_US"]["n_efectivo"] == pytest.approx(1.0)


def test_apto():
    assert cc.apto(5) == "apto" and cc.apto(2) == "solo_canasta_amplia" and cc.apto(0.5) == "raro" and cc.apto(None) == "sin_dato"


def test_metadatos_completos():
    for k, v in cc.CONDICIONES.items():
        assert v["momento"] in ("calendario", "cierre_previo", "apertura_ny")
        for campo in ("mecanismo", "justificacion_economica", "como_refutar"):
            assert v[campo], (k, campo)
    assert set(cc.COMUNES) | set(cc.POR_MERCADO) == set(cc.CONDICIONES)


def test_fuente_sin_palabras_vedadas():
    import inspect
    import re
    assert not re.search(r"hold\s*out|termina[l]|sellad", inspect.getsource(cc), re.I)


def test_episodios_y_persistencia():
    f = _habiles(dt.date(2021, 1, 1), 21 * 12)
    x = pd.Series(0.0, index=f)
    for i in range(0, len(f), 21): x.iloc[i:i + 5] = 1.0                 # una racha de 5 días por mes
    r = cc.frecuencia(x)
    assert r["n_episodios"] == 12 and 0.9 < r["episodios_mes_media"] < 1.3 and r["persistencia"] > 0.5


def test_script_kaggle_sin_palabras_vedadas():
    import importlib.util
    from pathlib import Path
    p = Path(__file__).resolve().parents[2] / "tools" / "kaggle_catalogo_condiciones_20261212.py"
    spec = importlib.util.spec_from_file_location("kaggle_catalogo_20261212", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    txt = m.armar()
    compile(txt, "catalogo_kaggle", "exec")
    assert "SRC_CATALOGO" in txt and "MARCAS_C = (" in txt and len(txt) < 40_000
    g = {"dt": dt}
    exec(compile(txt.split("SRC_ROLL =")[0], "cab", "exec"), g)
    cuerpo = m.CUERPO
    exec(compile(cuerpo[cuerpo.index("def marcas():"):cuerpo.index("def lista(x):")], "marcas", "exec"), g)
    from edgelab.research.eventos import TIPOS_TIER1
    from edgelab.research.eventos_datos import EVENTOS
    assert g["marcas"]() == cc.marcas_por_dia(EVENTOS, TIPOS_TIER1)
    assert max(b for _, b in m.tramos_desc()) < 20261001


def test_calendario_sin_mercado_solo_dias_desc():
    import importlib.util
    from edgelab.holdout import a5_bloque
    p = Path(__file__).resolve().parents[2] / "tools" / "catalogo_calendario_20261212.py"
    spec = importlib.util.spec_from_file_location("cal_tool", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    dias = m.dias_desc()
    assert dias and max(dias) <= 20260930 and all(a5_bloque(f) == "DESC" for f in dias[::25])
    out = m.catalogo_calendario()
    opex = out["condiciones"]["cal_opex"]["frecuencia"]
    assert abs(opex["eventos_mes_media"] - 1.0) < 0.05
    assert out["condiciones"]["cal_lunes"]["apto"] == "apto"


def test_condiciones_perfil_y_rvol_causalidad():
    M = _m1(FECHAS[:20], semilla=5)
    M["v"] = 100.0
    base = cc.condiciones_perfil_y_rvol(M, tick_size=0.25, row_ticks=2)
    assert set(base.columns) == set(cc.CONDICIONES_PERFIL_RVOL)
    assert base.iloc[0].isna().all()
    # Mutar la sesión 15 en adelante no cambia ninguna fila <= 14 (`cierre_previo` estricto)
    M_fut = M.copy()
    fe_m = cc.fecha_operativa(M_fut.index)
    f15 = FECHAS[15]
    M_fut.loc[fe_m >= f15, "v"] = 99999.0
    M_fut.loc[fe_m >= f15, "c"] += 50.0
    alt = cc.condiciones_perfil_y_rvol(M_fut, tick_size=0.25, row_ticks=2)
    pd.testing.assert_frame_equal(base.iloc[:15], alt.iloc[:15])
