"""Banco de señales plantadas, banco de primas y metamodelo (handoff 2026-12-11, puntos 2 y 12)."""
import numpy as np
import pandas as pd
import pytest

pytest.importorskip("scipy")

from edgelab.discovery import banco_plantado as BP  # noqa: E402
from edgelab.discovery import banco_primas as BQ  # noqa: E402
from edgelab.discovery import metamodelo as MM  # noqa: E402
from edgelab.holdout import a5_bloque, a5_meses  # noqa: E402

MOD = "edgelab.research.reversion_extremos_mc"


@pytest.fixture(scope="module")
def panel():
    try:
        return BP.panel_desde_tabla(MOD)
    except (FileNotFoundError, ValueError) as e:  # tablas no presentes en un clon parcial
        pytest.skip(str(e))


def test_panel_solo_desc(panel):
    assert len(panel.fechas) > 100
    assert {a5_bloque(int(f)) for f in panel.fechas[:: max(1, len(panel.fechas) // 200)]} == {"DESC"}


def test_nulo_neto_cero_no_planta_y_cadena_casi_no_confirma(panel):
    D = BP.correr(panel, [0.0], 3, protocolos=["cadena_tablas"], mundo="neto_cero")
    assert (D.plantada.isna() | (D.n_plantada == 0)).all()
    assert D.verdaderas.sum() == 0


def test_efecto_enorme_se_detecta(panel):
    D = BP.correr(panel, [1.0], 3, protocolos=["cadena_tablas", "nulo_busqueda_p95"])
    assert D.groupby("protocolo").detecto.mean().max() >= 2 / 3


def test_candidatas_rasgos_solo_desc(panel):
    C = BP.candidatas(panel, 3)
    assert set(BP.RASGOS) <= set(C.columns)
    assert C.groupby("rep").size().max() <= BP.K_MAX


def test_meses_desc_descarta_todo_lo_demas():
    idx = pd.date_range("2018-01-01", "2027-12-01", freq="MS")
    R = pd.DataFrame({"x": np.arange(len(idx), dtype=float)}, index=idx)
    D = BQ.meses_desc(R)
    assert len(D) > 0
    assert all(a5_meses(d.year)[d.month] == "DESC" and d < pd.Timestamp("2026-10-01") for d in D.index)


def test_primas_nulo_calibrado_y_potencia_sube():
    rng = np.random.default_rng(0)
    idx = [d for d in pd.date_range("2006-01-01", "2025-07-01", freq="MS") if a5_meses(d.year)[d.month] == "DESC"]
    R = pd.DataFrame(rng.normal(0, 0.04, (len(idx), 6)), index=idx, columns=list("abcdef"))
    S = BQ.resumir_primas(BQ.correr_primas(R, sharpes=(0.0, 1.5), reps=400, anios=10))
    pre = S[S.protocolo == "prespecificada"].set_index("sharpe")
    assert 0.02 <= pre.loc[0.0, "p_algun_falso"] <= 0.09
    assert pre.loc[1.5, "potencia"] > 0.8


def test_logistica_y_auc():
    rng = np.random.default_rng(1)
    X = rng.normal(size=(2000, 2))
    y = (rng.random(2000) < 1 / (1 + np.exp(-(2 * X[:, 0])))).astype(int)
    b, _, _ = MM.ajustar_logistica(X, y)
    assert b[1] > 1 and abs(b[2]) < 0.3
    assert MM.auc([0, 0, 1, 1], [0.1, 0.2, 0.8, 0.9]) == 1.0
    assert MM.fdr_confirmadas(0.5, 0.05, [0.5])[0] == pytest.approx(0.05 / 0.55)
