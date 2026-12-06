"""Tests de causalidad, neutralidad USD, custodia A5 y placebo para CRIPTO_BUILDER_FLUJO."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import edgelab.cripto_builder_flujo as CBF  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402


def _sintetico_flujo(n_days: int = 160, n_coins: int = 14, seed: int = 23):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2023-01-01", periods=n_days, freq="D")
    cols = [f"COIN{i}USDT" for i in range(n_coins)]
    rets = rng.normal(0.0, 0.035, size=(n_days, n_coins))
    C = pd.DataFrame(100.0 * np.exp(np.cumsum(rets, axis=0)), index=idx, columns=cols)
    QV = pd.DataFrame(rng.uniform(2e7, 2e8, size=(n_days, n_coins)), index=idx, columns=cols)
    CNT = pd.DataFrame(rng.uniform(2e4, 2e5, size=(n_days, n_coins)), index=idx, columns=cols)
    frac_buy = rng.uniform(0.35, 0.65, size=(n_days, n_coins))
    TQV = QV * frac_buy
    E = pd.DataFrame(True, index=idx, columns=cols)
    inv_vol = pd.DataFrame(1.0 / 0.55, index=idx, columns=cols)
    return C, QV, CNT, TQV, E, inv_vol


def test_causalidad_estricta_por_prefijo_y_neutralidad():
    C, QV, CNT, TQV, E, inv_vol = _sintetico_flujo()
    w1 = CBF.generar_pesos_candidatos(C, QV, CNT, TQV, E, inv_vol, staggers=(5,), k_side=4, min_n=10)

    corte = 110  # mutamos precios y flujo estrictamente posteriores al dia 110
    C2, QV2, CNT2, TQV2 = (df.copy() for df in (C, QV, CNT, TQV))
    C2.iloc[corte + 1:] *= 4.0
    QV2.iloc[corte + 1:] *= 6.0
    CNT2.iloc[corte + 1:] *= 3.0
    TQV2.iloc[corte + 1:] = QV2.iloc[corte + 1:] * 0.90
    w2 = CBF.generar_pesos_candidatos(C2, QV2, CNT2, TQV2, E, inv_vol, staggers=(5,), k_side=4, min_n=10)

    assert len(w1) == 9
    for cname, mat1 in w1.items():
        mat2 = w2[cname]
        assert np.allclose(mat1.iloc[:corte + 1], mat2.iloc[:corte + 1], atol=1e-12, equal_nan=True), (
            f"Fuga futura en {cname}"
        )
        activos = mat1.abs().sum(axis=1) > 1e-9
        assert activos.sum() > 20, cname
        # Neutralidad en dolares (~0 neto), gross <= 1.0 y tope por moneda <= 0.20
        assert (mat1.loc[activos].sum(axis=1).abs() < 1e-9).all(), cname
        assert (mat1.loc[activos].abs().sum(axis=1) <= 1.0 + 1e-6).all(), cname
        assert (mat1.abs().max(axis=1) <= 0.20 + 1e-6).all(), cname


def test_custodia_holdout_y_error_terminal():
    idx = pd.date_range("2022-01-01", "2024-12-31", freq="D")
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in idx], index=idx)
    rng = np.random.default_rng(7)
    cols = [f"C{i}" for i in range(6)]
    mask_dr = blq.isin(["DESC", "REP"])

    # Fuga simulada en HOLDOUT A5 debe fallar cerrado
    df_leak = pd.DataFrame(rng.normal(0.0, 50.0, size=(len(idx), len(cols))), index=idx, columns=cols)
    with pytest.raises(AssertionError, match="Custodia violada"):
        CBF.ejecutar_builder_proceso({20: df_leak}, blq, base_bps=20, n_placebo=3)

    # Limpio en HOLDOUT/EMBARGO -> corre sin fuga
    df_clean = df_leak.where(mask_dr, np.nan)
    res = CBF.ejecutar_builder_proceso({20: df_clean}, blq, base_bps=20, min_train_m=8, n_placebo=3, seed=9)
    wf_20 = res["wf_by_bps"][20]
    ens_20 = res["ens_by_bps"][20]
    assert wf_20.loc[~mask_dr].isna().all()
    assert ens_20.loc[~mask_dr].isna().all()


def test_reproducibilidad_placebo_y_wf():
    idx = pd.date_range("2022-01-01", "2024-12-31", freq="D")
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in idx], index=idx)
    mask_dr = blq.isin(["DESC", "REP"])
    rng = np.random.default_rng(101)
    cols = [f"B{i}" for i in range(6)]
    df = pd.DataFrame(rng.normal(0.0, 40.0, size=(len(idx), len(cols))), index=idx, columns=cols).where(mask_dr, np.nan)

    r1 = CBF.ejecutar_builder_proceso({20: df}, blq, base_bps=20, min_train_m=8, n_placebo=5, seed=42)
    r2 = CBF.ejecutar_builder_proceso({20: df}, blq, base_bps=20, min_train_m=8, n_placebo=5, seed=42)
    assert r1["placebo_wf_sh_dr"] == r2["placebo_wf_sh_dr"]
    assert r1["p_placebo_wf"] == r2["p_placebo_wf"]
    assert np.allclose(
        r1["wf_by_bps"][20].fillna(0.0),
        r2["wf_by_bps"][20].fillna(0.0),
        atol=1e-12,
    )
