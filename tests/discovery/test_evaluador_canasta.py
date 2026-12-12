"""Evaluador que agrupa la canasta de mercados (docs/research/evaluador_canasta_20261211/PREREGISTRO.md)."""
import numpy as np
import pandas as pd

from edgelab.discovery import evaluador_canasta as EC


def _dias(medias, n_dias=200, sd=1.0, seed=0):
    rng = np.random.default_rng(seed)
    S = np.vstack([rng.normal(m, sd, n_dias) for m in medias]); N = np.ones_like(S)
    return S, N


def test_mercados_muy_distintos_no_se_encogen():
    Sd, Nd = _dias([3.0, -3.0, 0.0, 6.0], sd=0.1)
    Sr, Nr = _dias([0.2, 0.0, 0.0, 0.0], n_dias=60, seed=1)
    coef, info = EC.coeficientes(Sd, Nd, Sr, Nr)
    assert info["w"] > 0.99 and abs(coef[0] - 1 / 60) < 1e-3 and np.abs(coef[1:]).max() < 1e-4


def test_mercados_iguales_se_agrupan_del_todo():
    Sd, Nd = _dias([0.1, 0.1, 0.1, 0.1], sd=0.0001)
    Sd = Sd + np.random.default_rng(3).normal(0, 1, Sd.shape)        # mismas medias verdaderas, ruido igual
    Sr, Nr = _dias([0.1, 0.1, 0.1, 0.1], n_dias=60, seed=2)
    coef, info = EC.coeficientes(Sd, Nd, Sr, Nr)
    assert info["w"] < 0.2                                            # casi todo el peso va a la canasta
    assert coef[1:].min() > 0.5 * coef[0] and abs(coef.sum() - 1 / 60) < 1e-9


def test_p_por_signo_de_dia():
    F = np.random.default_rng(0).choice([-1.0, 1.0], (2000, 80))
    assert EC.p_signo_dias(np.full(80, 0.5), F) < 0.001
    g = np.r_[np.ones(40), -np.ones(40)]
    assert 0.3 < EC.p_signo_dias(g, F) < 0.7


def test_corte_todos_no_agrupa():
    class P:
        celdas = pd.DataFrame(dict(corte=["todos", "A", "B"], defn=[None] * 3, ejec=["x"] * 3, filtro=["todos"] * 3))
    clave, por_idea = EC.mapa_ideas(P)
    assert EC.cesta_de(0, P, clave, por_idea, None) == [0]
    assert EC.cesta_de(1, P, clave, por_idea, None) == [1, 2]
    assert EC.cesta_de(1, P, clave, por_idea, {"A": ["A"]}) == [1]
