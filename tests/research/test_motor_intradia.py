"""Mini-Builder intradía: causalidad por prefijo de gatillos y contextos, y propiedades del nulo por franja (fixture sintético)."""
import numpy as np
import pandas as pd

from tools.kaggle_mini_builder import motor_intradia as M


def _serie(n_ses=320, semilla=1):
    rng = np.random.default_rng(semilla)
    filas = []
    dia = pd.Timestamp("2015-01-05 18:00")
    precio = 1000.0
    k = 0
    while k < n_ses:
        if dia.weekday() == 5:                       # sábado 18:00 no abre
            dia += pd.Timedelta(days=1)
            continue
        t = pd.date_range(dia, dia + pd.Timedelta(hours=22, minutes=55), freq="5min")
        r = rng.normal(0, 0.0012, len(t))
        c = precio * np.exp(np.cumsum(r))
        o = np.r_[precio, c[:-1]]
        h = np.maximum(o, c) * (1 + np.abs(rng.normal(0, 4e-4, len(t))))
        l = np.minimum(o, c) * (1 - np.abs(rng.normal(0, 4e-4, len(t))))
        filas.append(pd.DataFrame({"o": o, "h": h, "l": l, "c": c, "v": rng.integers(1, 100, len(t)).astype(float)}, index=t))
        precio = c[-1]
        dia += pd.Timedelta(days=1)
        k += 1
    b = pd.concat(filas)
    ses = (b.index + pd.Timedelta(hours=6)).strftime("%Y%m%d").astype(np.int64)
    return b, ses


def _S(b, ses):
    return M.Serie(b.index, b.o, b.h, b.l, b.c, b.v, ses, np.array(["DESC"] * len(b)))


def test_causalidad_por_prefijo():
    b, ses = _serie()
    S = _S(b, ses)
    G, C = M.gatillos(S), M.contextos(S)
    corte = int(len(b) * 0.6)
    Sp = _S(b.iloc[:corte], ses[:corte])
    Gp, Cp = M.gatillos(Sp), M.contextos(Sp)
    nS = len(Sp.us) - 1                              # la última sesión del prefijo queda incompleta
    for g in M.GATILLOS:
        assert np.array_equal(G[g][:nS], Gp[g][:nS]), g
        assert (G[g] >= 0).sum() > 0, g
    for c in M.CONTEXTOS:
        a, p = C[c][:nS], Cp[c][:nS]
        assert np.array_equal(np.asarray(a, bool), np.asarray(p, bool)), c


def test_simulacion_dentro_de_la_sesion_y_R_finito():
    b, ses = _serie()
    S = _S(b, ses)
    G = M.gatillos(S)
    for s in M.SALIDAS:
        r = M.resultado(S, G["SOM_L"], 1, s, 0.25)
        x = r[np.isfinite(r)]
        assert len(x) > 50
        assert np.all(x >= -2.0 * 1.2 - 1)             # stop 2x como mucho (más gap y fricción)


def test_nulo_por_franja_conserva_franjas_y_rompe_orden():
    b, ses = _serie()
    S = _S(b, ses)
    N = M.nulo_por_franja(S, np.ones(len(S.us), bool), 7)
    assert N.n == S.n
    assert np.array_equal(N.mins, S.mins)
    assert not np.allclose(N.c, S.c)
    assert np.all(N.h >= np.maximum(N.o, N.c) - 1e-9) and np.all(N.l <= np.minimum(N.o, N.c) + 1e-9)
    # misma volatilidad por franja (los retornos son una permutación dentro de cada franja)
    r_s = np.diff(np.log(S.c)); r_n = np.diff(np.log(N.c))
    assert abs(r_s.std() - r_n.std()) / r_s.std() < 0.05


def test_eleccion_respeta_topk_y_diversidad():
    b, ses = _serie()
    S = _S(b, ses)
    R = M.todas_las_reglas(S, 0.25)
    el = M.elegir(R, np.ones(len(S.us), bool), len({int(s) // 100 for s in S.us}))
    assert len(el) <= M.TOP_K
    mecs = [f.split("|")[1].rsplit("_", 1)[0] for f in el]
    assert all(mecs.count(m) <= M.MAX_POR_MEC for m in set(mecs))


def test_K28_paridad_contra_fase2_calibrada():
    """K28: `_simular` da lo mismo que el kernel calibrado de la Fase 2 (`fase2_cpu_numba.resultado_por_entrada`, calibrado contra la
    caminata y contra ejecucion.py) con velas continuas (apertura = cierre previo), stop, objetivo y salida por tiempo."""
    from tools.kaggle_mini_builder.fase2_cpu_numba import resultado_por_entrada
    rng = np.random.default_rng(11)
    T = 4000
    c = 1000 + np.cumsum(rng.normal(0, 2, T))
    o = np.r_[c[0], c[:-1]]
    h = np.maximum(o, c) + rng.exponential(1.0, T)
    l = np.minimum(o, c) - rng.exponential(1.0, T)
    x = np.full(T, 6.0)
    mins = np.zeros(T, np.int64)                                 # sin tope horario dentro del fixture
    for lado in (1, -1):
        for sk, ok_, nb in ((1.0, 0.0, 24), (2.0, 0.0, 12), (1.0, 2.0, 40), (1.0, 1.0, 8)):
            pts, _ = resultado_por_entrada(o, h, l, c, x, lado, sk, ok_, nb)
            t = np.arange(50, T - nb - 2, 7)
            r = M._simular(o, h, l, c, mins, np.full(len(t), T - 1, np.int64), (t + 1).astype(np.int64), np.full(len(t), float(lado)),
                           x[t], sk, ok_, nb, 10_000, 0.0)
            assert np.allclose(r * 6.0, pts[t], atol=1e-9), (lado, sk, ok_, nb)


def test_gap_llena_a_la_apertura_y_respeta_el_tope():
    o = np.array([100., 100., 95., 96., 97.]); h = np.array([101., 101., 96., 97., 98.]); l = np.array([99., 99., 94., 95., 96.])
    c = np.array([100., 100., 95., 96., 97.]); mins = np.array([570, 575, 580, 585, 590], np.int64)
    # compra en la vela 1 (apertura 100), stop 1x con x = 2 → 98; la vela 2 abre en 95: se llena a 95, no a 98
    r = M._simular(o, h, l, c, mins, np.array([4]), np.array([1]), np.array([1.0]), np.array([2.0]), 1.0, 0.0, 0, 10_000, 0.0)
    assert np.isclose(r[0], (95 - 100) / 2)
    # sin stop alcanzable y tope en 580: sale al cierre de la vela que abre a las 580
    r = M._simular(o, h + 10, l - 10, c, mins, np.array([4]), np.array([1]), np.array([1.0]), np.array([20.0]), 1.0, 0.0, 0, 580, 0.0)
    assert np.isclose(r[0], (95 - 100) / 20)
