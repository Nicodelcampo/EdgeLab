import numpy as np, pandas as pd, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import ath_plantillas as A


def test_escanear_stop_antes_que_objetivo_y_hueco():
    o = np.array([100., 100, 98]); h = np.array([101., 104, 99]); l = np.array([99., 99.4, 97]); c = np.array([100., 100, 98]); ok = np.ones(3, bool)
    px, k, cod = A._escanear(h, l, o, c, ok, 0, 100., 99.5, 103.5, 1.0)
    assert cod == 0 and k == 0 and px == 99.5            # vela 0 toca stop (99) antes de mirar objetivo
    px, k, cod = A._escanear(h, l, o, c, ok, 1, 100., 99.5, 103.5, 1.0)
    assert cod == 0 and k == 1                           # vela 1 toca los dos: cuenta el stop
    o2 = np.array([100., 95]); h2 = np.array([100.5, 96]); l2 = np.array([99.8, 94]); c2 = np.array([100., 95])
    px, k, cod = A._escanear(h2, l2, o2, c2, np.ones(2, bool), 1, 100., 99.5, 103.5, 1.0)
    assert px == 95 and cod == 0                         # hueco por debajo del stop: llena a la apertura


def test_escanear_forzada_en_bloque_prohibido():
    o = np.array([100., 100, 100]); h = o + .1; l = o - .1; c = o.copy(); ok = np.array([True, True, False])
    px, k, cod = A._escanear(h, l, o, c, ok, 0, 100., 99.5, 103.5, 1.0)
    assert cod == 2 and k == 1


def test_salidas_ibs_espera_ibs_alto_y_fuerza_ante_dia_prohibido():
    T = pd.DataFrame(dict(ibs=[0.05, 0.3, 0.6, 0.05, 0.2, 0.9], blq=["DESC", "DESC", "DESC", "DESC", "HOLDOUT", "DESC"]))
    sal, forz = A.salidas_ibs(T)
    assert sal[0] == 2 and not forz[0]                   # sale el primer día con IBS > 0,5
    assert sal[3] == 3 and forz[3]                       # el día siguiente es prohibido: cierre forzado en su propia sesión
