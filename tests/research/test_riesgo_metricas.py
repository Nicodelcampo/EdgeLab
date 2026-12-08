"""Tests unitarios para `edgelab/research/riesgo_metricas.py`."""
from __future__ import annotations

import numpy as np
import pytest

from edgelab.research import riesgo_metricas as RM


def test_diagnostico_detecta_sesgo_de_puntos_vs_estrategia_sana():
    ses = np.array([20250102 + i for i in range(20)], dtype=np.int64)
    # Stops chicos pierden -1R muchas veces, stop gigante gana +0.5R pero muchos puntos:
    # sum_pts > 0 mientras sum_R < 0.
    risk = np.array([10.0] * 16 + [200.0] * 4, dtype=float)
    r_true = np.array([-1.0] * 16 + [1.2] * 4, dtype=float)
    pnl_pts = risk * r_true
    d_bad = RM.diagnostico_r_vs_puntos(ses, pnl_pts, risk, fric_base_pts=0.5, mult_usd=2.0)
    assert d_bad["mean_pts"] > 0.0
    assert d_bad["mean_R"] < 0.0
    assert d_bad["sesgo_puntos_ok"] is False
    assert d_bad["alerta_sesgo_puntos"] is True

    # Estrategia sana: positiva tanto en R como en puntos.
    r_ok = np.array([0.8 if i % 2 == 0 else -0.4 for i in range(20)], dtype=float)
    risk_ok = np.array([40.0 + 5.0 * (i % 4) for i in range(20)], dtype=float)
    d_good = RM.diagnostico_r_vs_puntos(ses, risk_ok * r_ok, risk_ok, fric_base_pts=0.5, mult_usd=2.0)
    assert d_good["mean_R"] > 0.0
    assert d_good["pf_R"] > 1.0
    assert d_good["sesgo_puntos_ok"] is True


def test_descomposicion_buckets_conserva_conteos_y_sumas():
    rng = np.random.default_rng(7)
    rsk = rng.uniform(10.0, 200.0, size=60)
    pnl = rsk * rng.normal(0.1, 0.8, size=60)
    dec = RM.descomposicion_buckets_stop(pnl, rsk, fric_base_pts=1.5)
    assert sum(b["n"] for b in dec["por_stop"]) == 60
    assert sum(b["sum_R"] for b in dec["por_stop"]) == pytest.approx(float(np.sum(pnl / rsk)), abs=1e-9)
    assert sum(b["n"] for b in dec["por_fric"]) == 60
    # Reutilizar cortes congelados en otra muestra
    dec2 = RM.descomposicion_buckets_stop(pnl[:20], rsk[:20], fric_base_pts=1.5, cortes_pts=dec["cortes_pts"])
    assert dec2["cortes_pts"] == dec["cortes_pts"]
    assert sum(b["n"] for b in dec2["por_stop"]) == 20


def test_simular_sizing_politicas_y_disyuntor():
    ses = np.array([20250102, 20250102, 20250102, 20250103, 20250104], dtype=np.int64)
    rsk = np.array([25.0, 100.0, 100.0, 200.0, 50.0], dtype=float)  # $2/pt => $50, $200, $200, $400, $100
    r = np.array([-1.0, -1.0, 2.0, 1.0, 1.0], dtype=float)
    pts = rsk * r

    ex = RM.simular_sizing_operaciones(ses, pts, rsk, 2.0, "exacto_1R_cont", riesgo_objetivo_usd=200.0)
    assert ex["sum_usd"] == pytest.approx(float(np.sum(r) * 200.0), abs=1e-9)

    sk = RM.simular_sizing_operaciones(ses, pts, rsk, 2.0, "inv_stop_cap_skip", riesgo_objetivo_usd=200.0, cap_mult=1.5)
    assert sk["n_tomadas"] == 4  # saltea rsk=200 ($400 > $300)

    # Disyuntor diario en 20250102: op 0 (-$200) + op 1 (-$200) = -$400 <= -350 => saltea op 2 (+2R = +$400)
    dll = RM.simular_sizing_operaciones(
        ses, pts, rsk, 2.0, "exacto_1R_cont", riesgo_objetivo_usd=200.0, max_loss_dia_usd=350.0
    )
    assert dll["n_tomadas"] == 4
    assert dll["pnl_diario"][20250102] == pytest.approx(-400.0, abs=1e-9)


def test_prop_mc_determinista_y_erc_pesos():
    rng = np.random.default_rng(11)
    dias = rng.normal(60.0, 180.0, size=120)
    m1 = RM.evaluar_prop_firm_mc(dias, target_usd=3000.0, max_dd_usd=2000.0, max_dll_usd=1000.0, n_sim=500, seed=42)
    m2 = RM.evaluar_prop_firm_mc(dias, target_usd=3000.0, max_dd_usd=2000.0, max_dll_usd=1000.0, n_sim=500, seed=42)
    assert m1["p_pass"] == m2["p_pass"]
    assert m1["p_pass"] + m1["p_bust"] + m1["p_timeout"] == pytest.approx(1.0, abs=1e-9)

    cov = np.array([[4.0, 0.5, 0.0], [0.5, 1.0, 0.0], [0.0, 0.0, 9.0]], dtype=float)
    w = RM.pesos_erc_numpy(cov, max_w=0.60, shrink=0.0)
    assert np.sum(w) == pytest.approx(1.0, abs=1e-7)
    rc = w * (cov @ w)
    assert np.max(rc) / np.min(rc) < 1.05
