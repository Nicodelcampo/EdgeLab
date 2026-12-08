"""Pruebas chicas de `tools/metodo_hobbiecode.py`: operaciones sin solape y filtros causales por prefijo."""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import metodo_hobbiecode as H  # noqa: E402


def test_sin_solape_respeta_tenencia_y_validez():
    S = np.zeros((20, 2), np.int8)
    S[[0, 3, 7, 8], 0] = 1
    S[[2, 5], 1] = -1
    valido = np.ones(20, bool)
    valido[2] = False
    j, t, lado = H._operaciones_sin_solape(S, valido, 7)
    assert list(zip(j.tolist(), t.tolist(), lado.tolist())) == [(0, 0, 1), (0, 7, 1), (1, 5, -1)]


def _dias(n, desde="2008-01-02"):
    return (np.datetime64(desde, "ns") + np.arange(n) * np.timedelta64(1, "D")).astype(np.int64)


def test_filtros_pasan_regla_estable_y_rechazan_ruido():
    rng = np.random.default_rng(0)
    n = 1500
    buena = np.where(rng.random(n) < 0.75, 1.0, -0.8)         # PF ≈ 3,7, sin 7 pérdidas seguidas, curva casi recta
    ruido = rng.normal(0, 1, n)
    rid = np.r_[np.zeros(n, np.int64), np.ones(n, np.int64)]
    dia = np.r_[_dias(n), _dias(n)]
    e = H.elegibles_hobbie(rid, dia, np.r_[buena, ruido], 2)
    assert e[2013][0] and not e[2013][1]
    rid1 = np.zeros(150, np.int64)
    assert not H.elegibles_hobbie(rid1, _dias(150), buena[:150], 1)[2013][0]   # n ≤ 200: nunca elegible
    # causalidad: cambiar lo posterior al origen no cambia la máscara del origen
    buena2 = buena.copy()
    buena2[_dias(n) >= np.datetime64("2011-01-01", "ns").astype(np.int64)] = -5
    e2 = H.elegibles_hobbie(rid, dia, np.r_[buena2, ruido], 2)
    assert (e2[2011] == e[2011]).all()


def test_puntaje_relativo_llena_k():
    s = np.array([7, 6, 6, 5, 5, 5, 0])
    m = H.elegibles_por_puntaje(s, minimo=3)
    assert m.tolist() == [True, True, True, False, False, False, False]
