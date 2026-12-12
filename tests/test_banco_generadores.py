"""Mini-Builder y SQX sobre el banco de señales plantadas (complemento de PR 210)."""
import numpy as np
import pytest

pytest.importorskip("scipy")

from edgelab.discovery import banco_plantado as BP  # noqa: E402
from edgelab.discovery import banco_generadores as BG  # noqa: E402

MOD = "edgelab.research.reversion_extremos_mc"


@pytest.fixture(scope="module")
def panel():
    try:
        return BP.panel_desde_tabla(MOD)
    except (FileNotFoundError, ValueError) as e:
        pytest.skip(str(e))


def test_protocolos_registrados():
    assert set(BG.PROTOCOLOS) <= set(BP.PROTOCOLOS)


def test_nulo_sin_verdaderas(panel):
    D = BP.correr(panel, [0.0], 2, protocolos=list(BG.PROTOCOLOS), mundo="neto_cero")
    assert D.verdaderas.sum() == 0


def test_sin_plantar_devuelve_el_mundo_base(panel):
    rng = np.random.default_rng(3)
    Y, info = BP.replica(panel, 0.5, rng)
    Y0 = BG._sin_plantar(panel, Y)
    j = info["j"]; idx = info["eventos"]
    assert np.nanmean(Y[idx, j] - Y0[idx, j]) > 0.4


def test_efecto_enorme_en_celda_grande(panel):
    P = panel
    viejo = P.celdas.plantable.copy()
    P.celdas["plantable"] = viejo & (P.celdas.n >= 1500)
    try:
        D = BP.correr(P, [1.0], 3, protocolos=["mini_builder_top30", "sqx_contrato"])
    finally:
        P.celdas["plantable"] = viejo
    assert D.groupby("protocolo").detecto.mean().min() >= 2 / 3


def test_top_k_respeta_ops_mes():
    f = dict(t=np.array([3.0, 2.0, 1.0]), delta=np.zeros(3), pctl=np.ones(3), ops_mes=np.array([1.0, 3.0, 2.0]))
    assert list(BG._top_k(f)) == [1, 2]
