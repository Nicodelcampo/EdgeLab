"""Protocolo de control de Nullius (pre-registro docs/research/evaluador_nullius_banco_20261211/PREREGISTRO.md)."""
import numpy as np
import pandas as pd
import pytest

from edgelab.discovery import control_nullius as CN


def test_media_sin_top_saca_el_5_por_ciento_mejor():
    y = np.r_[np.zeros(19), 100.0]                      # 20 operaciones: el 5 % mejor es una
    assert CN.media_sin_top(y) == 0.0
    assert CN.media_sin_top(np.arange(1.0, 101.0)) == pytest.approx(np.arange(1.0, 96.0).mean())
    assert np.isnan(CN.media_sin_top(np.array([1.0])))


def test_p_control_detecta_celda_mejor_que_el_pool_y_no_una_igual():
    rng = np.random.default_rng(0)
    pool = rng.normal(0, 1, 20_000)
    p_igual = CN.p_control(rng.choice(pool, 200), pool, np.random.default_rng(1), B=2000)
    p_mejor = CN.p_control(pool[:200] + 0.5, pool, np.random.default_rng(1), B=2000)
    assert p_mejor < 0.01 < p_igual
    assert 1 / 2001 <= p_mejor                         # el mínimo posible con B corridas
    assert CN.p_control(np.array([1.0]), pool, np.random.default_rng(1), B=10) == 1.0


def test_p_control_recortado_no_premia_una_sola_operacion_enorme():
    pool = np.random.default_rng(2).normal(0, 1, 20_000)
    y = np.r_[np.random.default_rng(3).normal(0, 1, 99), 500.0]
    assert CN.p_control(y, pool, np.random.default_rng(4), B=2000) < 0.01                  # la media la ve
    assert CN.p_control(y, pool, np.random.default_rng(4), B=2000, recortar=True) > 0.05   # la recortada no


def test_bh():
    assert CN._bh([0.001, 0.02, 0.5]).tolist() == [True, True, False]
    assert CN._bh([0.5, 0.6]).tolist() == [False, False]


def test_diferencia_pareada_y_resumen():
    filas = []
    for r in range(50):
        for pn, det in (("N", r % 2 == 0), ("E", False)):
            filas.append(dict(familia="f", mundo="realista", protocolo=pn, efecto=0.1, rep=r, descubiertas=int(det),
                              verdaderas=int(det), falsas=0, detecto=det))
    D = pd.DataFrame(filas)
    d = CN.diferencia_pareada(D, "N", "E", "realista", 0.1, "detecto")
    assert d["dif"] == pytest.approx(0.5) and d["lo"] > 0
    R = CN.resumir(D).set_index("protocolo")
    assert R.loc["N", "potencia"] == 0.5 and R.loc["E", "potencia"] == 0.0


def test_cargador_estricto_solo_parsea_desc():
    BP = pytest.importorskip("edgelab.discovery.banco_plantado")
    if not any(BP.TABLAS.glob("*/tablas/*.json")):
        pytest.skip("sin tablas del banco en este checkout")
    from edgelab.holdout import a5_bloque
    T = CN.cargar_tabla_desc_estricta("edgelab.research.reversion_extremos_mc")
    assert {a5_bloque(s) for s in pd.unique(T.ses)} == {"DESC"}
