"""Tests unitarios de Fase A (control squeeze 4H) y Fase C (ejecutor Re-Peg dry-run)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import edgelab.cripto_builder_4h as CB4  # noqa: E402
from edgelab.cripto_ejecutor_repeg import PlanificadorRepeg  # noqa: E402


def test_control_squeeze_4h_causal_neutral_y_reduce_cortos():
    rng = np.random.default_rng(13)
    idx = pd.date_range("2024-01-01", periods=120, freq="4h")
    cols = [f"A{i}USDT" for i in range(10)]
    rets = pd.DataFrame(rng.normal(0.0, 0.025, size=(len(idx), len(cols))), index=idx, columns=cols)

    W = pd.DataFrame(0.0, index=idx, columns=cols)
    W["A0USDT"] = 0.20
    W["A1USDT"] = 0.20
    W["A2USDT"] = 0.10
    W["A3USDT"] = -0.25
    W["A4USDT"] = -0.25

    W_ctrl = CB4.aplicar_control_squeeze_4h(W, rets, max_w_short=0.125, target_vol_ann=0.35)
    act = W_ctrl.abs().sum(axis=1) > 1e-9
    assert act.sum() > 0
    # Neutralidad exacta USD y ningun corto supera 0.125
    assert (W_ctrl.loc[act].sum(axis=1).abs() < 1e-9).all()
    assert ((-W_ctrl).max(axis=1) <= 0.125 + 1e-9).all()
    assert (W_ctrl.abs().sum(axis=1) <= 1.0 + 1e-9).all()

    # Causalidad estricta por prefijo hasta barra 80
    corte = 80
    rets2 = rets.copy()
    rets2.iloc[corte + 1:] *= 4.0
    W_ctrl2 = CB4.aplicar_control_squeeze_4h(W, rets2, max_w_short=0.125, target_vol_ann=0.35)
    assert np.allclose(W_ctrl.iloc[:corte + 1], W_ctrl2.iloc[:corte + 1], atol=1e-12)


def test_planificador_repeg_dryrun_maquina_estados():
    pl = PlanificadorRepeg(venue="binance", cap_chase_bps=25.0, max_minutos=60, paso_min=15)
    plan = pl.planificar_rebalanceo(
        pesos_actuales={"BTCUSDT": 0.10, "ETHUSDT": -0.10, "SOLUSDT": 0.0},
        pesos_objetivo={"BTCUSDT": 0.15, "ETHUSDT": 0.05, "SOLUSDT": -0.10},
        precios_mid={"BTCUSDT": 50000.0, "ETHUSDT": 3000.0, "SOLUSDT": 100.0},
        capital_usd=10_000.0,
    )
    assert set(plan) == {"BTCUSDT", "ETHUSDT", "SOLUSDT"}
    assert plan["BTCUSDT"].lado == 1 and plan["ETHUSDT"].lado == 1 and plan["SOLUSDT"].lado == -1
    assert plan["BTCUSDT"].motivo == "init_GTX"

    # Tick +15m: BTC llena maker; ETH sube +10 bps (repeg); SOL cae -30 bps en contra de venta (cap_chase)
    acc1 = pl.paso_15m(
        precios_mid={"BTCUSDT": 49970.0, "ETHUSDT": 3003.0, "SOLUSDT": 99.70},
        llenadas_maker={"BTCUSDT"},
    )
    assert any(a["simbolo"] == "BTCUSDT" and a["accion"] == "DONE_MAKER" for a in acc1)
    assert plan["BTCUSDT"].estado == "LLENA_MAKER"
    assert plan["ETHUSDT"].estado == "POST_ONLY" and plan["ETHUSDT"].repeg_count == 1
    assert plan["SOLUSDT"].estado == "TAKER_FALLBACK" and "cap_chase" in plan["SOLUSDT"].motivo

    # Avanzar hasta timeout 60m -> ETH pasa a TAKER_FALLBACK por timeout
    for _ in range(3):
        pl.paso_15m(precios_mid={"ETHUSDT": 3003.0})
    assert plan["ETHUSDT"].estado == "TAKER_FALLBACK" and plan["ETHUSDT"].motivo == "timeout_60m"
