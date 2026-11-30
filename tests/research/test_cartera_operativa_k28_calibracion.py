"""K28: calibración de los simuladores de cuenta de tools/cartera_operativa_20261127.py contra reglas escritas y casos con respuesta
conocida (no sólo invariantes). FTMO Swing 100K: P1 +10.000 (>= 4 días), P2 +5.000 (>= 4 días), DLL −5.000 sobre el mínimo del día,
pérdida máxima −10.000, cobro cada 10 días con >= 1.000 al 80 % y reintegro del fee en el primero."""
import inspect
import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

CO = pytest.importorskip("cartera_operativa_20261127")


def _ftmo(y, ym, n=5):
    return CO._mc_ftmo_100k(np.asarray(y, float), np.asarray(ym, float), n, 1)


def test_ftmo_pasa_fases_y_cobra_exacto():
    y = np.full(50, 600.0)
    p1, p2, cob, ev, ev_m, pw, qd, qm, dias = _ftmo(y, y)
    assert (p1, p2, cob, qd, qm) == (1.0, 1.0, 1.0, 0.0, 0.0)
    # P1 en 17 días (10.200), P2 en 9 (5.400), 6 cobros de 10 días con 6.000 → 0,8 × 6.000 × 6 = 28.800 (+580 −580)
    assert dias == 17 + 9 + 60
    assert ev == pytest.approx(28_800.0)
    assert ev_m == pytest.approx(28_800.0 / 86 * 21)


def test_ftmo_perdida_maxima_y_limite_diario():
    y = np.full(50, -1100.0)
    *_, qd, qm, dias = _ftmo(y, y)
    assert (qd, qm) == (0.0, 1.0) and dias == 9             # rompe el día 10: −9.900 + −1.100 ≤ −10.000
    up, low = np.full(50, 100.0), np.full(50, -5000.0)      # cierra +100 pero toca −5.000 en el día
    *_, qd, qm, dias = _ftmo(up, low)
    assert (qd, qm, dias) == (1.0, 0.0, 0)


def test_ftmo_minimo_de_dias_por_fase():
    y = np.full(50, 6000.0)                                  # llega a +10.000 el día 2, pero la fase exige 4 días
    p1, p2, *_ , dias = _ftmo(y, y, n=1)
    assert p1 == 1.0 and p2 == 1.0


def test_bootstrap_propio_conserva_media_y_no_inventa_caidas():
    r, m, w = CO._mc_propia_tails(np.full(30, 0.001), 100, 50, 3)
    assert np.allclose(r, 0.1) and np.allclose(m, 0.0) and np.allclose(w, 0.0)
    rng = np.random.default_rng(0)
    y = rng.normal(0.0004, 0.01, 2000)
    r, m, w = CO._mc_propia_tails(y, 252, 4000, 7)
    assert abs(r.mean() / 252 - y.mean()) < 3 * y.std() / math.sqrt(252 * 4000) + 2e-5
    assert (m <= 0).all() and (w <= 0).all()


def test_eproceso_sin_ventaja_respeta_ville():
    rng = np.random.default_rng(1)
    x = rng.normal(0.0, 1.0, 240)
    res = CO._simular_eproceso(x, 0.0, 0.3, -4.0, 4.0, sh_eval=0.0, sd_m=1.0, dd_corte=-1e9, n_paths=1500, max_m=120)
    assert res["p_edge_20"] <= 0.05 + 0.015                  # P(e alguna vez ≥ 20 | sin ventaja) ≤ 1/20


def test_lucid_es_envoltorio_del_simulador_calibrado():
    src = inspect.getsource(CO.simular_lucid)
    assert "CL._sim_cuenta(" in src                          # calibrado en tests/research/test_cartera_lucid_calibracion.py


def test_maestra_y_binance_reusan_bootstrap_calibrado():
    assert "_mc_propia_tails(" in inspect.getsource(CO.simular_binance)
    assert "_mc_propia_tails(" in inspect.getsource(CO.simular_propia)


def test_recentrar_serie_fija_el_sharpe_sin_tocar_la_forma():
    rng = np.random.default_rng(2)
    y = rng.standard_t(4, 3000) * 0.01
    low = y - np.abs(rng.normal(0, 0.005, 3000))
    yc, lc = CO.recentrar_serie(y, 0.5, 252.0, low)
    assert yc.mean() / yc.std(ddof=1) * math.sqrt(252) == pytest.approx(0.5, abs=1e-9)
    assert np.std(yc) == pytest.approx(np.std(y)) and (lc <= np.minimum(yc, 0.0) + 1e-15).all()


def test_arrastre_swap_es_costo_sobre_desvio():
    sys.path.insert(0, str(ROOT / "tools"))
    import ftmo_swap_20261130 as FS
    mtm = np.random.default_rng(3).normal(0, 1.0, 5000)
    a = FS.arrastre_sharpe(mtm, np.full(5000, 100.0), np.full(5000, 0.04), 0.02)
    assert a == pytest.approx(100 * 0.06 / 252 / np.std(mtm, ddof=1) * math.sqrt(252))
