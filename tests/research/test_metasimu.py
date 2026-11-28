"""Tests de integridad causal, guarda A5 y costos para `META_SIMULADOR_EDGELAB` (Módulo 1)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from edgelab.holdout import a5_bloque
from edgelab.metasimu import CACHE_DIR
from edgelab.metasimu.datos import ASSET_CLASS, SerieActiva, mascara_dr_fechas
from edgelab.metasimu.generador import generate_universe


def _synthetic_universe(seed: int = 42) -> tuple[dict[str, SerieActiva], pd.DatetimeIndex]:
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2015-01-02", "2020-12-31")
    fechas = np.asarray(dates.strftime("%Y%m%d"), dtype=np.int64)
    bars: dict[str, SerieActiva] = {}

    def _mk_df(n: int, base: float, vol: float, has_ohlc: bool, dt_idx: pd.DatetimeIndex, f_int: np.ndarray, fric: float) -> pd.DataFrame:
        r = rng.normal(0.0002, vol, size=n)
        c = base * np.exp(np.cumsum(r))
        if has_ohlc:
            spread = np.abs(rng.normal(0.0, vol * 0.6, size=n))
            o = c * np.exp(rng.normal(0.0, vol * 0.3, size=n))
            h = np.maximum(o, c) * (1.0 + spread)
            l = np.minimum(o, c) * (1.0 - spread)
            return pd.DataFrame({"o": o, "h": h, "l": l, "c": c, "v": 1000.0, "fecha": f_int, "dow": dt_idx.dayofweek, "fric_rt_pct": fric}, index=dt_idx)
        return pd.DataFrame({"c": c, "fecha": f_int, "dow": dt_idx.dayofweek, "fric_rt_pct": fric}, index=dt_idx)

    # CME D1 (ES, GC)
    for sym in ("ES", "GC"):
        bars[sym] = SerieActiva(sym, sym, "D1", ASSET_CLASS[sym], True, _mk_df(len(dates), 2000.0, 0.01, True, dates, fechas, 0.0004))

    # ETFs D1 completos para cross-asset
    from edgelab.metasimu.datos import ETFS_D1, ETF_FRIC_RT_BPS
    for sym in ETFS_D1:
        bars[sym] = SerieActiva(sym, sym, "D1", ASSET_CLASS[sym], False, _mk_df(len(dates), 100.0, 0.01, False, dates, fechas, ETF_FRIC_RT_BPS[sym] / 10_000.0))

    # H1 (ES_H1, 8 barras/día)
    h1_idx = pd.DatetimeIndex([d + pd.Timedelta(hours=h) for d in dates for h in (9, 10, 11, 12, 13, 14, 15, 18)])
    h1_td = (h1_idx + pd.Timedelta(hours=6)).normalize()
    h1_f = np.asarray(h1_td.strftime("%Y%m%d"), dtype=np.int64)
    h1_df = _mk_df(len(h1_idx), 2000.0, 0.003, True, h1_idx, h1_f, 0.0004)
    bars["ES_H1"] = SerieActiva("ES_H1", "ES", "H1", "Equity_US", True, h1_df)

    return bars, dates


def test_causalidad_estricta_truncamiento():
    """Perturbar precios x5 desde 2018-01-01 en adelante no debe alterar en lo más mínimo (<1e-12) fechas < 2018-01-01."""
    bars1, cal = _synthetic_universe(seed=7)
    bars2, _ = _synthetic_universe(seed=7)

    cut = 20180101
    for k, sa in bars2.items():
        df = sa.df.copy()
        m = df["fecha"] >= cut
        for col in ("o", "h", "l", "c"):
            if col in df.columns:
                df.loc[m, col] = df.loc[m, col] * 5.0
        bars2[k] = SerieActiva(sa.key, sa.symbol, sa.timeframe, sa.asset_class, sa.has_ohlc, df)

    cat1, r1_a, r2_a, tr_a = generate_universe(bars1, cal, include_null=True)
    cat2, r1_b, r2_b, tr_b = generate_universe(bars2, cal, include_null=True)
    assert list(cat1["strat_id"]) == list(cat2["strat_id"])

    cal_int = np.asarray(cal.strftime("%Y%m%d"), dtype=np.int64)
    pre_m = cal_int < cut
    # Dejar 1 día de colchón solo en cross-asset si hubiera rebalance justo el día anterior? No: todo debe ser 0.0 exacto para < cut
    diff1 = np.nanmax(np.abs(np.nan_to_num(r1_a[pre_m], nan=0.0) - np.nan_to_num(r1_b[pre_m], nan=0.0)))
    diff2 = np.nanmax(np.abs(np.nan_to_num(r2_a[pre_m], nan=0.0) - np.nan_to_num(r2_b[pre_m], nan=0.0)))
    difft = np.nanmax(np.abs(tr_a[pre_m] - tr_b[pre_m]))
    assert diff1 == 0.0, f"Fuga al pasado en R1: max_diff={diff1}"
    assert diff2 == 0.0, f"Fuga al pasado en R2: max_diff={diff2}"
    assert difft == 0.0, f"Fuga al pasado en TR: max_diff={difft}"


def test_costos_monotonos_y_nulo():
    """R2 <= R1 siempre que hay costos y el promedio de GEN_NULO es cercano o menor que 0 neto de fricción."""
    bars, cal = _synthetic_universe(seed=19)
    cat, r1, r2, _ = generate_universe(bars, cal, include_null=True)
    ok = np.isfinite(r1) & np.isfinite(r2)
    assert np.all(r2[ok] <= r1[ok] + 1e-7), "Fricción 2x superó a 1x"

    null_mask = cat["is_null"].to_numpy()
    mean_null = float(np.nanmean(r1[:, null_mask]))
    assert mean_null < 0.0005, f"GEN_NULO inesperado positivo alto: {mean_null}"


def test_universo_cacheado_sin_holdout_ni_terminal():
    """Si existe `universo_base_v1.npz` en disco, verifica cero valores finitos en HOLDOUT/EMBARGO/TERMINAL."""
    npz_path = CACHE_DIR / "universo_base_v1.npz"
    if not npz_path.exists():
        return
    z = np.load(npz_path)
    fechas = z["fechas_int"]
    mask_dr = z["mask_dr"]
    R1 = z["R1"]
    R2 = z["R2"]
    assert int(fechas.max()) < 20261001, "Fecha >= TERMINAL detectada"
    assert np.array_equal(mask_dr, mascara_dr_fechas(fechas))
    for i, f in enumerate(fechas):
        if a5_bloque(int(f)) not in ("DESC", "REP"):
            assert np.all(np.isnan(R1[i, :])), f"Valor no-NaN en fecha sellada A5 {f}"
            assert np.all(np.isnan(R2[i, :])), f"Valor no-NaN en R2 fecha sellada A5 {f}"
