"""Barrido de factores: encuentra uno plantado entre miles, no inventa con ruido y no mira el dato de hoy."""
import numpy as np
import pandas as pd
import pytest

from edgelab.sdk import barrido as R


def _datos(efecto, n=1500, k=60):
    g = np.random.default_rng(4); S = pd.DataFrame(g.normal(size=(n, k)), columns=[f"s{i}" for i in range(k)]); E = pd.DataFrame(g.normal(size=(n, 5)), columns=list("abcde")); X = pd.concat([S, R.cruces(S, E)], axis=1)
    return X, g.normal(size=n) + efecto * S.s7 * (E.c > .43)


def test_encuentra_el_plantado_y_se_conserva():
    X, y = _datos(.6); g = np.random.default_rng(1); T, j = R.barrer(X, y, g, 100, dia=None); assert T.factor[0] == "s7 | c alto" and T.p_todos[0] < .02 and j["mejor_t"] > j["tope_azar"]
    assert R.eligen_afuera(X, y, np.arange(len(y)) % 2 == 0, g, 5, 60, dia=None)["p"] < .05


def test_con_ruido_no_pasa_nada():
    X, y = _datos(0.); T, j = R.barrer(X, y, np.random.default_rng(1), 100, dia=None); assert T.p_todos[0] > .05 and abs(R.eligen_afuera(X, y, np.arange(len(y)) % 2 == 0, np.random.default_rng(2), 30, 60, dia=None)["t_afuera"]) < .6


def test_causal_no_cuenta_hoy():
    x = np.random.default_rng(1).normal(size=400); a = R.causal(x); x2 = x.copy(); x2[300:] = 50.; b = R.causal(x2); assert np.array_equal(a[:300], b[:300]) and b[300] == 3 and (R.causal(np.full(400, np.nan)) == 0).all()


def test_pocos_dias_no_alcanzan():
    with pytest.raises(ValueError): R.corridas(100, 300, np.random.default_rng(1))


def test_adelante_aprende_solo_del_pasado():
    X, y = _datos(.8); y = np.asarray(y); a = np.arange(len(y)) // 150; g = np.random.default_rng(1); j = R.juzgar(X, y, a, g, "mejor", 40, dia=None); assert j["corr"] > .15 and j["p"] < .05 and j["alto"] > j["bajo"]
    Y = y[:, None].copy(); Z = Y.copy(); Z[a >= 6] = 99.
    for f in R.FORMAS: assert np.array_equal(R.adelante(X, Y, a, f)[a <= 6], R.adelante(X, Z, a, f)[a <= 6], equal_nan=True)
    with pytest.raises(ValueError): R.adelante(X, Y, a[::-1])


def test_en_grupo():
    assert list(R.en_grupo([.001, .5, .03, .9])) == [True, False, True, False] and not R.en_grupo([.2, .5]).any()


def test_k79_varios_casos_por_dia_no_inventan():
    """Diez casos por día, de los dos lados; el factor y el resultado son del día y no tienen nada que ver. Corriendo filas pasa casi siempre; con el día declarado, casi nunca."""
    malas = {"sin": 0, "con": 0}
    for i in range(20):
        g = np.random.default_rng(i); d = np.repeat(np.arange(130), 10); l = g.choice([-1., 1.], len(d)); X = pd.DataFrame({"f": l * g.normal(size=130)[d], "g": l * g.normal(size=130)[d]}); y = l * g.normal(size=130)[d]
        for k, dia in (("sin", None), ("con", d)): malas[k] += R.barrer(X, y, np.random.default_rng(1), 100, dia=dia)[1]["mejor_t"] > R.barrer(X, y, np.random.default_rng(1), 100, dia=dia)[1]["tope_azar"]
    assert malas["sin"] >= 10 and malas["con"] <= 4
    with pytest.raises(TypeError): R.barrer(X, y, np.random.default_rng(1), 100)
