import numpy as np

from edgelab.discovery import politica_motor as PM


def test_t_ar1_iid_aproxima_t_clasico():
    rng = np.random.default_rng(0)
    z = rng.normal(0.3, 1, (400, 3))
    clasico = z.mean(0) / (z.std(0, ddof=1) / np.sqrt(len(z)))
    assert np.allclose(PM.t_ar1(z), clasico, rtol=0.2)


def test_pesos_contraidos_suman_uno_o_cero():
    rng = np.random.default_rng(1)
    X = rng.normal(0.2, 1, (80, 6))
    w = PM.pesos_contraidos(X)
    assert abs(w.sum() - 1) < 1e-9 and (w >= 0).all()
    assert PM.pesos_contraidos(-np.abs(rng.normal(1, 0.1, (80, 4)))).sum() == 0


def test_celda_fuerte_se_nomina_y_ruido_no():
    rng = np.random.default_rng(2)
    placebos = [rng.normal(0, 1, (80, 12)) for _ in range(200)]
    cortes = PM.calibrar(placebos)
    X = rng.normal(0, 1, (80, 12))
    X[:, 3] += 0.9
    d = PM.decidir(X, cortes)
    assert d["nomina"] and d["politica"] == "individual" and d["celda_ind"] == 3
    falsos = np.mean([PM.decidir(rng.normal(0, 1, (80, 12)), cortes)["nomina"] for _ in range(200)])
    assert falsos <= 0.08


def test_ventaja_compartida_elige_contraida():
    rng = np.random.default_rng(3)
    cortes = PM.calibrar([rng.normal(0, 1, (80, 12)) for _ in range(200)])
    X = rng.normal(0.35, 1, (80, 12))
    d = PM.decidir(X, cortes)
    assert d["nomina"] and d["politica"] == "contraida"


def test_vigencia_frena_ventaja_muerta():
    rng = np.random.default_rng(4)
    cortes = PM.calibrar([rng.normal(0, 1, (80, 12)) for _ in range(200)])
    X = rng.normal(0, 1, (80, 12))
    X[:40] += 0.8
    X[40:] -= 0.3
    assert not PM.decidir(X, cortes)["nomina"]
