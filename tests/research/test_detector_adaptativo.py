import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("edgelab.discovery.regimen_v3", reason="regimen_v3 es código local de Astra, sin publicar")
from edgelab.discovery import detector_adaptativo as A
from edgelab.discovery import evaluador_fuentes as E

COPIA_ASTRA = Path(__file__).resolve().parents[2] / "runs" / "auditoria_evidencia_v1" / "piloto.py"


def _datos(seed=0, t=400, k=8, senal=None):
    rng = np.random.default_rng(seed)
    M = rng.normal(size=(t, k))
    if senal is not None:
        M[:, senal] += .35
    return M, np.ones_like(M), [str(i // 2) for i in range(k)]


def test_lambda_cero_es_el_maximo_individual():
    M, N, f = _datos(1, senal=[3])
    a = A.detectar_combinado(M, N, f, (0.,), 199, 5, 30, mitades=False)
    b = E.detectar(M, N, 199, 5, 30)
    assert a["cols"] == b["cols"] == [3] and abs(a["z"] - b["z"]) < 1e-9


def test_formula_del_panel_y_columnas_sin_hermanas():
    Z = np.random.default_rng(2).normal(size=(50, 3))
    Z /= np.linalg.norm(Z, axis=0)
    P = A.panel_apoyo(Z, ["a", "a", "b"], .5)
    v = Z[:, 0] + .5 * Z[:, 1]
    np.testing.assert_allclose(P[:, 0], v / np.linalg.norm(v))
    np.testing.assert_array_equal(P[:, 2], Z[:, 2])
    np.testing.assert_array_equal(A.panel_apoyo(Z, ["a", "a", "b"], 0.), Z)


def test_invariancia_a_permutar_columnas_y_renombrar_familias():
    M, N, f = _datos(3, senal=[2, 3])
    pi = np.random.default_rng(4).permutation(M.shape[1])
    ren = {x: "fam_" + x[::-1] + "z" for x in set(f)}
    a = A.detectar_combinado(M, N, f, (0., .5, 1.), 199, 7, 30)
    b = A.detectar_combinado(M[:, pi], N[:, pi], [ren[f[i]] for i in pi], (0., .5, 1.), 199, 7, 30)
    assert sorted(int(pi[c]) for c in b["cols"]) == a["cols"]
    assert a["p"] == b["p"] and a["lam"] == b["lam"]


def test_empates_y_columnas_duplicadas():
    M, N, f = _datos(5)
    M[:, 1] = M[:, 0]
    M[:, 0] += 1.  # dos columnas idénticas con la mayor señal, en la misma familia
    M[:, 1] = M[:, 0]
    r = A.detectar_combinado(M, N, f, (0., .5), 199, 1, 30)
    assert r["cols"] == [0, 1]


def test_nulo_del_maximo_conjunto_aproximadamente_uniforme():
    ps = []
    for s in range(300):
        M, N, f = _datos(100 + s, t=200)
        ps.append(A.detectar_combinado(M, N, f, (0., .5, 1.), 99, s, 30, mitades=False)["p"])
    ps = np.array(ps)
    assert .01 <= np.mean(ps <= .05) <= .10 and .05 <= np.mean(ps <= .2) <= .32


def test_mitades_y_envoltura_del_evaluador():
    M, N, f = _datos(6)
    M[:200, 0] = -.01
    M[200:, 0] = 3.
    r = A.detectar_combinado(M, N, f, (0.,), 199, 1, 30)
    assert r["cols"] == [0] and not r["confirmable"]
    s = A.para_evaluador((0.,), 199, 1, 30)(M, N, f)
    assert s["p"] == 1. and s["p_maximo"] == r["p"]
    assert A.detectar_combinado(M[:20], N[:20], f, (0.,), 199, 1, 30)["cols"] == []


def test_panel_artificial_casos_nuevos():
    for caso in ("opuesta", "mal_declarada", "estres_familiar"):
        M, N, v, f = A.panel_artificial(caso, np.random.default_rng(9))
        assert M.shape == (958, 20) and len(f) == 20 and np.all((N == 0) <= (M == 0))
    assert len(A.panel_artificial("mal_declarada", np.random.default_rng(1))[2]) == 4
    assert sorted(A.panel_artificial("mal_declarada", np.random.default_rng(1))[3]) == sorted(str(i // 4) for i in range(20))


@pytest.mark.skipif(not COPIA_ASTRA.exists(), reason="sin la copia local del piloto de Astra")
def test_reproduce_los_mundos_del_piloto_de_astra():
    sys.path.insert(0, str(COPIA_ASTRA.parent))
    spec = importlib.util.spec_from_file_location("piloto_astra", COPIA_ASTRA)
    P = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)
    for caso in ("nulo", "compartida", "par", "aislada", "correlacion", "estres"):
        for i in (0, 7):
            m, n, v, _ = P.mundo(caso, i)
            rng = np.random.default_rng([18122026, list(P.CASOS).index(caso), i])
            M, N, w, f = A.panel_artificial(caso, rng)
            np.testing.assert_array_equal(M, m)
            assert w == v and np.array_equal(N, n)


def test_familias_de_dos_eligen_una_columna_aunque_gane_lambda_uno():
    rng = np.random.default_rng(11)
    M = rng.normal(size=(500, 10))
    M[:, 4] += .35
    M[:, 5] += .30
    N = np.ones_like(M)
    fam = [str(i // 2) for i in range(10)]
    Z = M / np.linalg.norm(M, axis=0)
    P = A.panel_apoyo(Z, fam, 1.)
    np.testing.assert_allclose(P[:, 4], P[:, 5])  # empate estructural del panel
    r = A.detectar_combinado(M, N, fam, (0., .5, 1.), 199, 3, 30)
    assert len(r["cols"]) == 1 and r["cols"][0] == int(np.argmax(Z[:, [4, 5]].sum(0))) + 4


def test_etiquetas_de_tipos_distintos_no_se_confunden():
    Z = np.random.default_rng(2).normal(size=(50, 3))
    Z /= np.linalg.norm(Z, axis=0)
    np.testing.assert_array_equal(A.panel_apoyo(Z, [1, "1", 2], .5), Z)
    P = A.panel_apoyo(Z, [("a", 1), ("a", 1), ("b", 2)], .5)
    assert not np.allclose(P[:, 0], Z[:, 0]) and np.array_equal(P[:, 2], Z[:, 2])
