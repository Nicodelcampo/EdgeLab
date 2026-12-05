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
