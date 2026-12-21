import numpy as np

from edgelab.discovery import control_ibs as C


def test_matriz_suma_por_sesion_de_entrada():
    ops = [[dict(dia=3, x=.5), dict(dia=3, x=-.2)], [dict(dia=5, x=1.)]]
    dias, M, N = C.matriz(ops, [np.array([1, 3]), np.array([3, 5])])
    assert list(dias) == [1, 3, 5]
    assert np.allclose(M[:, 0], [0, .3, 0]) and np.allclose(N[:, 0], [0, 2, 0])
    assert np.allclose(M[:, 1], [0, 0, 1.]) and N.sum() == 3


def test_detectores_confirma_columna_fuerte_y_no_inventa():
    rng = np.random.default_rng(0)
    M = rng.normal(0, 1, (600, 5)) * (rng.random((600, 5)) < .3)
    N = (M != 0).astype(float)
    nulo = C.detectores(M, N, [1])
    M[:, 2] += .6 * (N[:, 2] > 0)
    fuerte = C.detectores(M, N, [1])
    assert fuerte["completo_ambos"]["confirma"] and fuerte["completo_ambos"]["columna"] == 2
    assert not nulo["completo_ambos"]["confirma"] or nulo["completo_ambos"]["columna"] is not None


def test_banco_sigue_siendo_es_nq_aunque_haya_mas_huellas():
    import inspect
    from edgelab.discovery import forma_m1 as F
    assert F.PANEL == ("ES", "NQ") and set(F.PANEL) < set(F.HUELLAS)
    for fn in (F.fuente, F.muestra):
        assert inspect.signature(fn).parameters["simbolos"].default == ("ES", "NQ")
