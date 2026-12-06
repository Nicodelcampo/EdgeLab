"""Tests de causalidad, neutralidad USD y custodia A5 para CRIPTO_OI_POSICIONAMIENTO."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import cripto_oi_posicionamiento_20261205 as CO  # noqa: E402


def _sintetico_cripto(n_days: int = 120, n_coins: int = 10, seed: int = 17):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2024-01-01", periods=n_days, freq="D")
    cols = [f"COIN{i}USDT" for i in range(n_coins)]
    rets = rng.normal(0.0, 0.04, size=(n_days, n_coins))
    C = pd.DataFrame(100.0 * np.exp(np.cumsum(rets, axis=0)), index=idx, columns=cols)
    QV = pd.DataFrame(rng.uniform(1e7, 1e8, size=(n_days, n_coins)), index=idx, columns=cols)
    is_mon = idx.dayofweek == 0
    OI = pd.DataFrame(np.nan, index=idx, columns=cols)
    TOP = pd.DataFrame(np.nan, index=idx, columns=cols)
    RET = pd.DataFrame(np.nan, index=idx, columns=cols)
    OI.loc[is_mon] = rng.uniform(5e7, 2e8, size=(is_mon.sum(), n_coins))
    TOP.loc[is_mon] = rng.uniform(0.7, 2.5, size=(is_mon.sum(), n_coins))
    RET.loc[is_mon] = rng.uniform(0.7, 2.5, size=(is_mon.sum(), n_coins))
    E = pd.DataFrame(True, index=idx, columns=cols)
    inv_vol = pd.DataFrame(1.0 / 0.60, index=idx, columns=cols)
    return C, QV, OI, TOP, RET, E, inv_vol


def test_causalidad_estricta_por_prefijo_y_neutralidad():
    C, QV, OI, TOP, RET, E, inv_vol = _sintetico_cripto()
    w1 = CO.construir_pesos_oi(C, QV, OI, TOP, RET, E, inv_vol)

    corte = 70  # después del día 70 mutamos precios y métricas
    C2, QV2, OI2, TOP2, RET2 = (df.copy() for df in (C, QV, OI, TOP, RET))
    C2.iloc[corte + 1:] *= 3.0
    QV2.iloc[corte + 1:] *= 5.0
    OI2.iloc[corte + 1:] *= 4.0
    TOP2.iloc[corte + 1:] = 9.0
    RET2.iloc[corte + 1:] = 0.1
    w2 = CO.construir_pesos_oi(C2, QV2, OI2, TOP2, RET2, E, inv_vol)

    for name in ("OI1_SmartVsRetail_Div", "OI2_CrowdedRetail_Fade", "OI3_OI_Trend_Confirm", "OI4_Leverage_Unwind"):
        assert name in w1
        assert np.allclose(w1[name].iloc[:corte + 1], w2[name].iloc[:corte + 1], atol=1e-12), f"Fuga futura en {name}"
        activos = w1[name].abs().sum(axis=1) > 1e-9
        assert activos.sum() > 0, name
        # Neutralidad exacta USD (~0 neto) y tope max_w <= 0.20 por pata
        assert (w1[name].loc[activos].sum(axis=1).abs() < 1e-9).all(), name
        assert (w1[name].abs().max(axis=1) <= 0.20 + 1e-9).all(), name


def test_custodia_fechas_holdout_selladas():
    assert CO.CORTE_TS == pd.Timestamp("2026-10-01", tz="UTC")
    u = pd.DataFrame({
        "mes": ["2024-06", "2026-09", "2026-10"],
        "simbolo": ["BTCUSDT", "BTCUSDT", "BTCUSDT"],
        "rango": [1, 1, 1],
    })
    bars = {"BTCUSDT": pd.DataFrame({"close": [1.0]}, index=pd.DatetimeIndex([pd.Timestamp("2026-09-30", tz="UTC")]))}
    sd = CO.fechas_lunes_metricas(u, bars)
    for d in sd.get("BTCUSDT", []):
        assert d < "2026-10-01", f"Fecha prohibida: {d}"
