"""Tests de calibracion K28, causalidad y custodia A5 para el Simulador Cripto y Builder v2."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import cripto_pit_v2 as CP2  # noqa: E402
import edgelab.cripto_builder_v2 as CB2  # noqa: E402
import edgelab.cripto_simulador as CS  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402


def _sintetico_ohlcv_flujo(n_days: int = 160, n_coins: int = 12, seed: int = 31):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2023-01-01", periods=n_days, freq="D")
    cols = [f"COIN{i}USDT" for i in range(n_coins)]
    rets = rng.normal(0.0, 0.035, size=(n_days, n_coins))
    C = pd.DataFrame(100.0 * np.exp(np.cumsum(rets, axis=0)), index=idx, columns=cols)
    O = C.shift(1).fillna(100.0)
    rng_hl = np.abs(rng.normal(0.015, 0.008, size=(n_days, n_coins)))
    H = pd.DataFrame(np.maximum(O.to_numpy(), C.to_numpy()) * (1.0 + rng_hl), index=idx, columns=cols)
    L = pd.DataFrame(np.minimum(O.to_numpy(), C.to_numpy()) * (1.0 - rng_hl), index=idx, columns=cols)
    QV = pd.DataFrame(rng.uniform(2e7, 2e8, size=(n_days, n_coins)), index=idx, columns=cols)
    CNT = pd.DataFrame(rng.uniform(2e4, 2e5, size=(n_days, n_coins)), index=idx, columns=cols)
    TQV = QV * rng.uniform(0.35, 0.65, size=(n_days, n_coins))
    F = pd.DataFrame(rng.normal(0.0001, 0.0002, size=(n_days, n_coins)), index=idx, columns=cols)
    E = pd.DataFrame(True, index=idx, columns=cols)
    inv_vol = pd.DataFrame(1.0 / 0.55, index=idx, columns=cols)
    return O, H, L, C, QV, CNT, TQV, F, E, inv_vol


def test_K28_calibracion_simulador_cripto():
    O, H, L, C, QV, _, _, F, _, _ = _sintetico_ohlcv_flujo(n_days=140, n_coins=10, seed=11)
    rng = np.random.default_rng(12)
    w_raw = pd.DataFrame(rng.normal(0.0, 0.1, size=C.shape), index=C.index, columns=C.columns)
    w_raw = w_raw.sub(w_raw.mean(axis=1), axis=0)
    w_raw = w_raw.div(w_raw.abs().sum(axis=1), axis=0)

    # 1. Paridad exacta contra _pnl cuando dinamico=False y spread/impacto=0
    p_bar, p_stress, turn_m, dh = CP2._pnl(C, w_raw, F, cost_rt=0.0020, cap=10_000.0)
    sim_eq = CS.simular_cartera_cripto(
        O, H, L, C, QV, F, w_raw,
        perfil="binance_taker",
        capital_usd=10_000.0,
        dinamico=False,
        overrides={"taker_bps": 10.0, "base_spread_bps": 0.0, "k_impact": 0.0},
    )
    assert np.allclose(sim_eq["pnl_neto"], p_bar, atol=1e-9)
    assert np.allclose(sim_eq["pnl_stress"], p_stress, atol=1e-9)
    assert sim_eq["delist_hits"] == dh
    assert abs(sim_eq["turnover_x_mes"] - turn_m) <= 0.02

    # 2. Caminata aleatoria: cero alfa fantasma bajo taker y post-only (atraviesa)
    for perfil in ("binance_taker", "binance_bnb_postonly", "lighter_postonly"):
        medias_bruto = []
        medias_neto = []
        for sd in range(30):
            Oi, Hi, Li, Ci, QVi, _, _, Fi, _, _ = _sintetico_ohlcv_flujo(n_days=150, n_coins=10, seed=100 + sd)
            r_g = np.random.default_rng(500 + sd)
            wi = pd.DataFrame(r_g.normal(0.0, 0.1, size=Ci.shape), index=Ci.index, columns=Ci.columns)
            wi = wi.sub(wi.mean(axis=1), axis=0)
            wi = wi.div(wi.abs().sum(axis=1), axis=0)
            s = CS.simular_cartera_cripto(Oi, Hi, Li, Ci, QVi, pd.DataFrame(0.0, index=Ci.index, columns=Ci.columns), wi, perfil=perfil)
            medias_bruto.append(float(s["pnl_precio"].mean()))
            medias_neto.append(float(s["pnl_neto"].mean()))
        assert abs(float(np.mean(medias_bruto))) < 10.0
        assert float(np.mean(medias_neto)) < 0.0, f"Alfa fantasma en caminata aleatoria para {perfil}"

    # 3. Capacidad y Signal Netting: costo($1M)/$1M > costo($10k)/$10k y netting reduce turnover
    s10k = CS.simular_cartera_cripto(O, H, L, C, QV, F, w_raw, perfil="binance_taker", capital_usd=10_000.0)
    s1m = CS.simular_cartera_cripto(O, H, L, C, QV, F, w_raw, perfil="binance_taker", capital_usd=1_000_000.0)
    assert s1m["avg_cost_bps_rt"] > s10k["avg_cost_bps_rt"]

    w1 = w_raw.copy()
    w2 = -w_raw.copy()
    s_net = CS.simular_cartera_cripto(O, H, L, C, QV, F, 0.5 * w1 + 0.5 * w2, perfil="binance_taker")
    assert s_net["turnover_x_mes"] == 0.0

    # 4. Custodia terminal >= 2026-10-01
    idx_bad = pd.date_range("2026-09-25", periods=10, freq="D")
    C_bad = pd.DataFrame(100.0, index=idx_bad, columns=["BTCUSDT", "ETHUSDT"])
    with pytest.raises(AssertionError, match="Custodia violada"):
        CS.simular_cartera_cripto(C_bad, C_bad, C_bad, C_bad, C_bad * 1e6, C_bad * 0.0, C_bad * 0.0)


def test_builder_v2_causalidad_prefijo_y_sin_inversion_signo():
    _, _, _, C, QV, CNT, TQV, _, E, inv_vol = _sintetico_ohlcv_flujo(n_days=160, n_coins=14, seed=41)
    blk = CB2.calcular_bloques_v2(C, QV, CNT, TQV, E)
    assert (blk["cnt_ratio14"].dropna().to_numpy() >= 0.0).all()
    assert ((blk["avg_ticket_rk"].dropna().to_numpy() >= 0.0) & (blk["avg_ticket_rk"].dropna().to_numpy() <= 1.0)).all()

    w1 = CB2.generar_pesos_v2(C, QV, CNT, TQV, E, inv_vol)
    assert len(w1) == 12

    corte = 110
    C2, QV2, CNT2, TQV2 = (df.copy() for df in (C, QV, CNT, TQV))
    C2.iloc[corte + 1:] *= 3.5
    QV2.iloc[corte + 1:] *= 5.0
    CNT2.iloc[corte + 1:] *= 2.5
    TQV2.iloc[corte + 1:] = QV2.iloc[corte + 1:] * 0.85
    w2 = CB2.generar_pesos_v2(C2, QV2, CNT2, TQV2, E, inv_vol)

    for cname, mat1 in w1.items():
        mat2 = w2[cname]
        assert np.allclose(mat1.iloc[:corte + 1], mat2.iloc[:corte + 1], atol=1e-12, equal_nan=True), cname
        activos = mat1.abs().sum(axis=1) > 1e-9
        assert activos.sum() > 20, cname
        assert (mat1.loc[activos].sum(axis=1).abs() < 1e-9).all(), cname
        assert (mat1.loc[activos].abs().sum(axis=1) <= 1.0 + 1e-6).all(), cname
        assert (mat1.abs().max(axis=1) <= 0.20 + 1e-6).all(), cname


def test_builder_v2_custodia_holdout_y_reproducibilidad():
    O, H, L, C, QV, CNT, TQV, F, E, inv_vol = _sintetico_ohlcv_flujo(n_days=900, n_coins=14, seed=55)
    idx = pd.date_range("2022-01-01", periods=len(C), freq="D")
    for df in (O, H, L, C, QV, CNT, TQV, F, E, inv_vol):
        df.index = idx

    r_safe = CP2._safe_close_returns(C, max_gap=5).where(lambda x: x.abs() <= 2.5, 0.0)
    paneles = {
        "n_coins": 14, "n_ofi": 14,
        "O": O, "H": H, "L": L, "C": C, "F": F,
        "QV": QV, "CNT": CNT, "TQV": TQV,
        "r_safe": r_safe, "inv_vol": inv_vol, "E_hyst": E,
    }
    res1 = CB2.ejecutar_builder_v2(
        paneles, min_train_m=8, min_sh=0.0, n_placebo=3, seed=42, fecha_inicio="2022-01-01",
        perfiles=("binance_taker",), capacidades_usd=(10_000.0,),
    )
    res2 = CB2.ejecutar_builder_v2(
        paneles, min_train_m=8, min_sh=0.0, n_placebo=3, seed=42, fecha_inicio="2022-01-01",
        perfiles=("binance_taker",), capacidades_usd=(10_000.0,),
    )
    mask_dr = res1["mask_dr"]
    for nombre in ("V2_WF_FAMILIA_NET", "V2_ENS_FAMILIA_NET"):
        s = res1["evals"][nombre]["por_perfil"]["binance_taker"]["pnl_dr"]
        assert s.loc[~mask_dr].isna().all()
    assert res1["placebo_wf_sh_dr"] == res2["placebo_wf_sh_dr"]
    assert res1["p_placebo_wf"] == res2["p_placebo_wf"]
