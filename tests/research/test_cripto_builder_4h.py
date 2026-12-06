"""Tests unitarios de Re-Peg 15m, simulador multi-timeframe 4H y Builder 4H PIT."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import edgelab.cripto_builder_4h as CB4  # noqa: E402
import edgelab.cripto_ejecucion_intradia as CEI  # noqa: E402
import edgelab.cripto_simulador as CS  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402


def _sintetico_4h(n_bars: int = 360, n_coins: int = 12, seed: int = 81):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2024-01-01 00:00:00", periods=n_bars, freq="4h")
    cols = [f"C{i}USDT" for i in range(n_coins)]
    rets = rng.normal(0.0, 0.015, size=(n_bars, n_coins))
    C = pd.DataFrame(100.0 * np.exp(np.cumsum(rets, axis=0)), index=idx, columns=cols)
    O = C.shift(1).fillna(100.0)
    amp = np.abs(rng.normal(0.008, 0.004, size=C.shape))
    H = pd.DataFrame(np.maximum(O.to_numpy(), C.to_numpy()) * (1.0 + amp), index=idx, columns=cols)
    L = pd.DataFrame(np.minimum(O.to_numpy(), C.to_numpy()) * (1.0 - amp), index=idx, columns=cols)
    QV = pd.DataFrame(rng.uniform(5e6, 4e7, size=C.shape), index=idx, columns=cols)
    CNT = pd.DataFrame(rng.uniform(5e3, 4e4, size=C.shape), index=idx, columns=cols)
    TQV = QV * rng.uniform(0.35, 0.65, size=C.shape)
    F = pd.DataFrame(0.0, index=idx, columns=cols)
    E = pd.DataFrame(True, index=idx, columns=cols)
    inv_vol = pd.DataFrame(1.0 / 0.55, index=idx, columns=cols)
    return O, H, L, C, QV, CNT, TQV, F, E, inv_vol


def test_repeg_postonly_15m_estructura_y_corte():
    rng = np.random.default_rng(91)
    start = pd.Timestamp("2024-01-01 00:00:00")
    rows = []
    for d in range(25):
        day = start + pd.Timedelta(days=d)
        if a5_bloque(int(day.strftime("%Y%m%d"))) not in ("DESC", "REP"):
            continue
        ts = pd.date_range(day, periods=8, freq="15min")
        rets = rng.normal(0.0, 0.004, size=len(ts))
        cl = 100.0 * np.exp(np.cumsum(rets))
        op = np.roll(cl, 1)
        op[0] = 100.0
        amp = np.abs(rng.normal(0.002, 0.001, size=len(ts)))
        rows.append(
            pd.DataFrame(
                {
                    "open": op,
                    "high": np.maximum(op, cl) * (1.0 + amp),
                    "low": np.minimum(op, cl) * (1.0 - amp),
                    "close": cl,
                    "quote_volume": 1e6,
                },
                index=ts,
            )
        )
    df_15m = pd.concat(rows)
    res = CEI.auditar_repeg_postonly_15m({"BTCUSDT": df_15m}, caps_bps=(10.0, 25.0))
    k10 = res["repeg_60m_cap_10bps"]
    k25 = res["repeg_60m_cap_25bps"]
    assert k10["n_ordenes"] == k25["n_ordenes"] and k10["n_ordenes"] > 0
    assert 0.0 <= k10["maker_fill_rate"] <= k25["maker_fill_rate"] <= 1.0
    assert k10["pct_cut_early"] >= k25["pct_cut_early"]


def test_simulador_multitf_4h_k28_caminata_aleatoria():
    rng_g = np.random.default_rng(5)
    medias_neto = []
    turns = []
    for sd in range(15):
        O, H, L, C, QV, _, _, F, _, _ = _sintetico_4h(n_bars=300, n_coins=10, seed=700 + sd)
        wi = pd.DataFrame(rng_g.normal(0.0, 0.1, size=C.shape), index=C.index, columns=C.columns)
        wi = wi.sub(wi.mean(axis=1), axis=0)
        wi = wi.div(wi.abs().sum(axis=1), axis=0)
        sim = CS.simular_cartera_cripto(O, H, L, C, QV, F, wi, perfil="binance_taker")
        medias_neto.append(float(sim["pnl_neto"].mean()))
        turns.append(sim["turnover_x_mes"])
    assert float(np.mean(medias_neto)) < 0.0
    # 300 barras 4H = 50 dias (~1.64 meses); con rebalanceo diario-aleatorio debe dar > 10x/mes
    assert float(np.mean(turns)) > 10.0


def test_builder_4h_causalidad_prefijo_y_neutralidad():
    _, _, _, C, QV, CNT, TQV, _, E, inv_vol = _sintetico_4h(n_bars=360, n_coins=14, seed=82)
    blk = CB4.calcular_bloques_4h(C, QV, CNT, TQV, E)
    assert (blk["cnt_ratio_24"].dropna().to_numpy() >= 0.0).all()
    assert (blk["cnt_ratio_42"].dropna().to_numpy() >= 0.0).all()

    w1 = CB4.generar_pesos_4h(C, QV, CNT, TQV, E, inv_vol)
    assert len(w1) == 8

    corte = 260
    C2, QV2, CNT2, TQV2 = (df.copy() for df in (C, QV, CNT, TQV))
    C2.iloc[corte + 1:] *= 3.0
    QV2.iloc[corte + 1:] *= 4.0
    CNT2.iloc[corte + 1:] *= 2.0
    TQV2.iloc[corte + 1:] = QV2.iloc[corte + 1:] * 0.90
    w2 = CB4.generar_pesos_4h(C2, QV2, CNT2, TQV2, E, inv_vol)

    for cname, mat1 in w1.items():
        mat2 = w2[cname]
        assert np.allclose(mat1.iloc[:corte + 1], mat2.iloc[:corte + 1], atol=1e-12, equal_nan=True), cname
        activos = mat1.abs().sum(axis=1) > 1e-9
        assert activos.sum() > 20, cname
        assert (mat1.loc[activos].sum(axis=1).abs() < 1e-9).all(), cname
        assert (mat1.loc[activos].abs().sum(axis=1) <= 1.0 + 1e-6).all(), cname
        assert (mat1.abs().max(axis=1) <= 0.20 + 1e-6).all(), cname
