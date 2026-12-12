"""Más muestra para la confirmación (docs/research/muestra_confirmacion_20261212/PREREGISTRO.md)."""
import numpy as np
import pytest

from edgelab.discovery import muestra_confirmacion as MC
from edgelab.funnel.secuencial import EProceso


class _X:
    def __init__(self, cota):
        self.cota = np.asarray(cota, float)


def test_e_valor_igual_al_eproceso_del_repo():
    x = np.random.default_rng(0).normal(0.3, 1.0, 120).clip(-3.9, 3.9)
    e = MC.e_valores(_X([4.0]), x[None, :], [0], np.ones(len(x), bool))[0]
    ep = EProceso(0.0, -4.0, 4.0, "mayor")
    for v in x:
        ep.agregar(float(v))
    assert e == pytest.approx(ep.e_valor, rel=1e-9)


def test_cota_violada_no_confirma():
    x = np.array([[0.5, 0.5, 9.0, 0.5]])
    assert MC.e_valores(_X([4.0]), x, [0], np.ones(4, bool))[0] == 0.0


def test_ebh():
    assert MC._ebh([1000.0, 1.0, 0.5]).tolist() == [True, False, False]
    assert MC._ebh([20.0] * 10 + [1.0, 1.0]).sum() == 10          # m = 12, k = 10: 20 ≥ 12 / (0,1 · 10)
    assert not MC._ebh([5.0, 5.0, 5.0]).any()


def test_e0_reproduce_el_banco():
    pytest.importorskip("edgelab.discovery.banco_plantado")
    from edgelab.discovery import banco_plantado as BP, control_nullius as CN
    m = "edgelab.research.reversion_extremos_mc"
    try:
        T = CN.cargar_tabla_desc_estricta(m)
    except FileNotFoundError:
        pytest.skip("sin tablas")
    P = BP.panel_desde_tabla(m, T)
    X = MC.Contexto(P, T.fuente.to_numpy())
    for r in range(3):
        s = [20261211, 1000, r]
        Y, _ = BP.replica(P, 0.10, np.random.default_rng(s + [1]), "realista")
        a = BP.cadena_tablas_sin_mde(P, Y, BP.particion_meses(P.fechas), np.random.default_rng(s + [7]))[0]
        assert sorted(a) == sorted(MC.armas_w1(X, Y, s + [7])["E0"])


def test_armas_nulos_coinciden_con_armas_w1():
    """MUESTRA_NULOS usa el mismo código: en un mundo nulo, sus armas dan lo mismo que `armas_w1`."""
    import numpy as np
    import pytest
    try:
        from edgelab.discovery import banco_plantado as BP, control_nullius as CN, muestra_confirmacion as MC
        modulo = "edgelab.research.reversion_extremos_mc"
        T = CN.cargar_tabla_desc_estricta(modulo)
    except (ImportError, FileNotFoundError):
        pytest.skip("sin banco o sin tabla DESC")
    X = MC.Contexto(BP.panel_desde_tabla(modulo, T), T.fuente.to_numpy())
    for r in range(2):
        s = [20261212, 0, r]
        Y, _ = BP.replica(X.P, 0.0, np.random.default_rng(s + [2]), "neto_cero")
        a, b = MC.armas_nulos(X, Y, s + [7]), MC.armas_w1(X, Y, s + [7])
        for k in MC.ARMAS_NULOS:
            assert sorted(a[k]) == sorted(b[k])


def test_armas_umbral_con_q_010_coinciden_con_armas_nulos():
    """UMBRAL_MUESTRA guarda p y puertas de las candidatas; con q 0,10 confirma lo mismo que `armas_nulos`, y q menor confirma un subconjunto."""
    import numpy as np
    import pytest
    try:
        from edgelab.discovery import banco_plantado as BP, control_nullius as CN, muestra_confirmacion as MC
        modulo = "edgelab.research.reversion_extremos_mc"
        T = CN.cargar_tabla_desc_estricta(modulo)
    except (ImportError, FileNotFoundError):
        pytest.skip("sin banco o sin tabla DESC")
    X = MC.Contexto(BP.panel_desde_tabla(modulo, T), T.fuente.to_numpy())
    for ef, r in ((0.0, 0), (0.10, 1)):
        s = [20261212, int(round(ef * 1e4)), r]
        Y, _ = BP.replica(X.P, ef, np.random.default_rng(s + [1]), "realista")
        a, b = MC.armas_umbral(X, Y, s + [7]), MC.armas_nulos(X, Y, s + [7])
        for k in MC.ARMAS_NULOS:
            assert sorted(MC.confirmadas_con_q(a[k], 0.10)) == sorted(b[k])
            assert set(MC.confirmadas_con_q(a[k], 0.02)) <= set(MC.confirmadas_con_q(a[k], 0.10))
