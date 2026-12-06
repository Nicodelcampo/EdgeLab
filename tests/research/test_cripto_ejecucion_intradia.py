"""Tests unitarios de calibracion 15m, custodia A5 y calibracion K28 de presets 60m."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import edgelab.cripto_ejecucion_intradia as CEI  # noqa: E402
import edgelab.cripto_simulador as CS  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402


def _sintetico_15m(n_days: int = 25, seed: int = 77) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    # Empezar en un mes DESC de 2024
    start = pd.Timestamp("2024-01-01 00:00:00")
    rows = []
    for d in range(n_days):
        day = start + pd.Timedelta(days=d)
        if a5_bloque(int(day.strftime("%Y%m%d"))) not in ("DESC", "REP"):
            continue
        ts = pd.date_range(day, periods=20, freq="15min")
        rets = rng.normal(0.0, 0.004, size=len(ts))
        cl = 100.0 * np.exp(np.cumsum(rets))
        op = np.roll(cl, 1)
        op[0] = 100.0
        amp = np.abs(rng.normal(0.0025, 0.001, size=len(ts)))
        hi = np.maximum(op, cl) * (1.0 + amp)
        lo = np.minimum(op, cl) * (1.0 - amp)
        qv = rng.uniform(1e6, 5e6, size=len(ts))
        df_d = pd.DataFrame(
            {"open": op, "high": hi, "low": lo, "close": cl, "quote_volume": qv},
            index=ts,
        )
        rows.append(df_d)
    return pd.concat(rows)


def test_monotonicidad_fills_15m_a_4h():
    b1 = _sintetico_15m(n_days=25, seed=77)
    b2 = _sintetico_15m(n_days=25, seed=78)
    aud = CEI.auditar_fills_postonly_15m({"BTCUSDT": b1, "ETHUSDT": b2})
    assert aud["_meta"]["n_simbolos"] == 2
    assert aud["_meta"]["n_dias_simbolo"] > 0
    r15 = aud["15m"]["maker_fill_rate"]
    r30 = aud["30m"]["maker_fill_rate"]
    r60 = aud["60m"]["maker_fill_rate"]
    r4h = aud["4h"]["maker_fill_rate"]
    assert 0.0 <= r15 <= r30 <= r60 <= r4h <= 1.0
    assert aud["60m"]["rt_lighter_bps"] <= aud["60m"]["rt_binance_bnb_bps"]


def test_custodia_estricta_15m_rechaza_terminal_y_holdout():
    for ym in CEI.meses_calib_permitidos(2024, 2025):
        y, m = map(int, ym.split("-"))
        assert a5_bloque(y * 10000 + m * 100 + 15) in ("DESC", "REP")

    idx_term = pd.date_range("2026-10-01 00:00:00", periods=4, freq="15min")
    df_bad = pd.DataFrame(
        {"open": 100.0, "high": 101.0, "low": 99.0, "close": 100.0, "quote_volume": 1e6},
        index=idx_term,
    )
    with pytest.raises(AssertionError, match="Custodia 15m violada"):
        CEI._filtrar_custodia_15m(df_bad)


def test_K28_presets_po_60m_cero_alfa_fantasma():
    rng_g = np.random.default_rng(19)
    idx = pd.date_range("2024-01-01", periods=120, freq="D")
    cols = [f"M{i}USDT" for i in range(10)]

    for perfil in ("binance_bnb_po_60m", "hyperliquid_po_60m", "lighter_po_60m"):
        cap_conf = CS.PERFILES_VENUE[perfil]["p_fill_cap"]
        medias_neto = []
        fill_rates = []
        for sd in range(25):
            r_b = np.random.default_rng(300 + sd)
            rets = r_b.normal(0.0, 0.035, size=(len(idx), len(cols)))
            C = pd.DataFrame(100.0 * np.exp(np.cumsum(rets, axis=0)), index=idx, columns=cols)
            O = C.shift(1).fillna(100.0)
            amp = np.abs(r_b.normal(0.015, 0.008, size=C.shape))
            H = pd.DataFrame(np.maximum(O.to_numpy(), C.to_numpy()) * (1.0 + amp), index=idx, columns=cols)
            L = pd.DataFrame(np.minimum(O.to_numpy(), C.to_numpy()) * (1.0 - amp), index=idx, columns=cols)
            QV = pd.DataFrame(r_b.uniform(2e7, 2e8, size=C.shape), index=idx, columns=cols)
            F = pd.DataFrame(0.0, index=idx, columns=cols)

            wi = pd.DataFrame(rng_g.normal(0.0, 0.1, size=C.shape), index=idx, columns=cols)
            wi = wi.sub(wi.mean(axis=1), axis=0)
            wi = wi.div(wi.abs().sum(axis=1), axis=0)
            sim = CS.simular_cartera_cripto(O, H, L, C, QV, F, wi, perfil=perfil)
            medias_neto.append(float(sim["pnl_neto"].mean()))
            fill_rates.append(sim["maker_fill_rate"])
        assert float(np.mean(medias_neto)) < 0.0, perfil
        assert max(fill_rates) <= cap_conf + 1e-6, perfil
