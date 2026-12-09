import numpy as np
import pytest

L = pytest.importorskip("ath_lote2") if False else None
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import ath_lote2 as L2  # noqa: E402


def _barras():
    o = np.array([100., 100, 101, 99, 102, 103]); h = o + 0.5; l = o - 0.5; c = o.copy(); ok = np.ones(6, bool)
    return h, l, o, c, ok


def test_stop_gana_si_la_vela_toca_ambos_y_hueco_llena_en_apertura():
    h, l, o, c, ok = _barras(); h[2] = 110; l[2] = 90
    assert L2._uno(h, l, o, c, ok, 0, 1.0, 100., 95., 105., -1, np.nan, np.nan)[2] == 0
    h, l, o, c, ok = _barras(); o[3] = 94; l[3] = 93.5; h[3] = 94.5
    px, k, cod = L2._uno(h, l, o, c, ok, 0, 1.0, 100., 95., np.nan, -1, np.nan, np.nan)
    assert (px, k, cod) == (94., 3, 0)


def test_salida_por_hora_y_forzada_por_a5():
    h, l, o, c, ok = _barras()
    assert L2._uno(h, l, o, c, ok, 0, 1.0, 100., np.nan, np.nan, 3, np.nan, np.nan) == (99., 3, 3)
    ok[2] = False
    assert L2._uno(h, l, o, c, ok, 0, 1.0, 100., np.nan, np.nan, 5, np.nan, np.nan) == (100., 1, 2)


def test_trailing_sube_el_stop():
    o = np.array([100., 100.2, 100.8, 100.6, 100.4]); h = o + 0.1; l = o - 0.1; c = o.copy(); ok = np.ones(5, bool)
    px, k, cod = L2._uno(h, l, o, c, ok, 0, 1.0, 100., 99.5, 101., -1, 0.005, 0.001)
    assert cod == 0 and k == 3 and abs(px - 100.6) < 1e-9          # best 100.9 → stop 100.8; la vela 3 abre debajo → apertura


def test_donch_bloquea_el_lado_hasta_cruzar_el_medio():
    n = 8; c = np.array([10., 12, 12.5, 13, 9, 12, 12, 12]); h = c + .01; l = c - .01; o = c.copy()
    up = np.full(n, 11.); lo = np.full(n, 8.); mid = np.full(n, 10.); ok = np.ones(n, bool)
    k = L2._donch(c, h, l, o, ok, up, lo, mid, ok, 1, np.full(n, 0.005))
    assert list(k) == [1, 5]                                         # 2 y 3 bloqueadas; reabre tras cerrar bajo el medio (vela 4)
