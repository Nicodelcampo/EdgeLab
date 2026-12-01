"""Tests de integridad V2 (`open[i+1]`, Timing 100 despl., Alpha sin deriva pasiva, Netting, fechas_publicacion y guarda A5)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from edgelab.holdout import a5_bloque
from edgelab.metasimu import CACHE_DIR, nulo_timing as NT
from edgelab.metasimu.datos_v2 import ASSET_CLASS_V2, ETFS_D1_V2, ETF_FRIC_RT_BPS_V2, SerieActivaV2, mascara_dr_fechas_v2
from edgelab.metasimu.fechas_publicacion import anio_regla
from edgelab.metasimu.generador_v2 import generate_universe_v2
from edgelab.metasimu.motor_v2 import backtest_single_v2


def _synthetic_universe_v2(seed: int = 11) -> tuple[dict[str, SerieActivaV2], pd.DatetimeIndex]:
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2016-01-04", "2020-12-31")
    fechas = np.asarray(dates.strftime("%Y%m%d"), dtype=np.int64)
    bars: dict[str, SerieActivaV2] = {}

    def _mk_df(n: int, base: float, vol: float, has_ohlc: bool, dt_idx: pd.DatetimeIndex, f_int: np.ndarray, fric: float) -> pd.DataFrame:
        r = rng.normal(0.0003, vol, size=n)
        c = base * np.exp(np.cumsum(r))
        if has_ohlc:
            sp = np.abs(rng.normal(0.0, vol * 0.5, size=n))
            o = c * np.exp(rng.normal(0.0, vol * 0.3, size=n))
            h = np.maximum(o, c) * (1.0 + sp)
            l = np.minimum(o, c) * (1.0 - sp)
            return pd.DataFrame({"o": o, "h": h, "l": l, "c": c, "v": 1000.0, "fecha": f_int, "dow": dt_idx.dayofweek, "fric_rt_pct": fric}, index=dt_idx)
        return pd.DataFrame({"c": c, "fecha": f_int, "dow": dt_idx.dayofweek, "fric_rt_pct": fric}, index=dt_idx)

    for sym in ("ES", "GC"):
        bars[sym] = SerieActivaV2(sym, sym, "D1", ASSET_CLASS_V2[sym], True, _mk_df(len(dates), 2200.0, 0.01, True, dates, fechas, 0.0004))

    for sym in ETFS_D1_V2:
        bars[sym] = SerieActivaV2(sym, sym, "D1", ASSET_CLASS_V2[sym], False, _mk_df(len(dates), 100.0, 0.01, False, dates, fechas, ETF_FRIC_RT_BPS_V2[sym] / 10_000.0))

    h1_idx = pd.DatetimeIndex([d + pd.Timedelta(hours=h) for d in dates for h in (9, 10, 11, 12, 13, 14, 15, 18)])
    h1_td = (h1_idx + pd.Timedelta(hours=6)).normalize()
    h1_f = np.asarray(h1_td.strftime("%Y%m%d"), dtype=np.int64)
    bars["ES_H1"] = SerieActivaV2("ES_H1", "ES", "H1", "Equity_US", True, _mk_df(len(h1_idx), 2200.0, 0.003, True, h1_idx, h1_f, 0.0004))
    return bars, dates


def test_v2_causalidad_bit_a_bit():
    """Perturbar precios x5 desde 2018-06-01 en adelante debe dejar intacto bit-a-bit (< 2018-06-01) todo R1, R_dyn, R_alpha y P_daily."""
    bars1, cal = _synthetic_universe_v2(seed=31)
    bars2, _ = _synthetic_universe_v2(seed=31)
    cut = 20180601
    for k, sa in bars2.items():
        df = sa.df.copy()
        m = df["fecha"] >= cut
        for col in ("o", "h", "l", "c"):
            if col in df.columns:
                df.loc[m, col] = df.loc[m, col] * 5.0
        bars2[k] = SerieActivaV2(sa.key, sa.symbol, sa.timeframe, sa.asset_class, sa.has_ohlc, df)

    u1 = generate_universe_v2(bars1, cal, include_nulls=True, save_h1_pos_dir="NONE", compute_timing_100=False)
    u2 = generate_universe_v2(bars2, cal, include_nulls=True, save_h1_pos_dir="NONE", compute_timing_100=False)
    assert list(u1["cat"]["strat_id"]) == list(u2["cat"]["strat_id"])

    cal_int = np.asarray(cal.strftime("%Y%m%d"), dtype=np.int64)
    pre = cal_int < cut
    for key in ("r1", "r_dyn", "r2", "r_delay1", "r_alpha", "p_daily", "tr"):
        a = np.nan_to_num(u1[key][pre], nan=0.0)
        b = np.nan_to_num(u2[key][pre], nan=0.0)
        assert np.max(np.abs(a - b)) == 0.0, f"Fuga al pasado detectada en {key}"


def test_v2_paridad_exacta_con_nulo_timing_100():
    """Verifica paridad < 1e-5 entre vectorización de 100 desplazamientos en motor_v2 y nulo_timing.descomponer (D1 OHLC y H1)."""
    bars, cal = _synthetic_universe_v2(seed=21)
    rng = np.random.default_rng(21)
    for k in ("ES", "ES_H1"):
        sa = bars[k]
        df = sa.df
        pos = pd.Series(rng.choice([-1.0, 0.0, 1.0], size=len(df)), index=df.index)
        out = backtest_single_v2(df, pos, cal, has_ohlc=True, compute_timing_100=True)
        tot_nt, tim_nt, exp_nt = NT.descomponer(
            lambda q: backtest_single_v2(df, q, cal, has_ohlc=True, compute_timing_100=False)["r1"],
            pos.to_numpy(np.float64),
            k=NT.N_DESPL,
            semilla=NT.SEMILLA,
        )
        assert np.nanmax(np.abs(out["r1"] - tot_nt)) < 1e-6
        assert np.nanmax(np.abs(out["r_expo"] - exp_nt)) < 1e-5
        assert np.nanmax(np.abs(out["r_timing"] - tim_nt)) < 1e-5


def test_v2_alpha_descuenta_buy_and_hold():
    """Una posición constante Buy&Hold (+1 siempre) en un activo alcista debe tener alpha neto <= 0 (cero ilusión de drift)."""
    bars, cal = _synthetic_universe_v2(seed=9)
    sa = bars["SPY"]
    df = sa.df.copy()
    df["c"] = 100.0 * np.exp(0.0008 * np.arange(len(df)))
    pos_bh = pd.Series(1.0, index=df.index)
    out = backtest_single_v2(df, pos_bh, cal, has_ohlc=False, compute_timing_100=True)
    tot_mean = float(np.nanmean(out["r1"][100:]))
    alp_mean = float(np.nanmean(out["r_alpha"][100:]))
    tim_mean = float(np.nanmean(out["r_timing"][100:]))
    assert tot_mean > 0.0, "Buy&Hold debería tener retorno total positivo"
    assert alp_mean < 1e-5 and alp_mean < 0.01 * tot_mean, f"Alpha no descontó Buy&Hold: tot={tot_mean}, alp={alp_mean}"
    assert abs(tim_mean) < 1e-5, f"Timing de Buy&Hold constante debe ser ~0: {tim_mean}"


def test_v2_netting_ahorra_friccion():
    """Dos señales exactamente opuestas sobre el mismo activo netean a posición 0 y ahorran el 100% de la fricción."""
    dates = pd.bdate_range("2020-01-02", "2020-12-31")
    fechas = np.asarray(dates.strftime("%Y%m%d"), dtype=np.int64)
    rng = np.random.default_rng(5)
    c = 100.0 * np.exp(np.cumsum(rng.normal(0.0, 0.01, size=len(dates))))
    df = pd.DataFrame({"c": c, "fecha": fechas, "dow": dates.dayofweek, "fric_rt_pct": 0.0010}, index=dates)

    p_alt = pd.Series(np.where(np.arange(len(dates)) % 2 == 0, 1.0, -1.0), index=dates)
    o1 = backtest_single_v2(df, p_alt, dates, has_ohlc=False)
    o2 = backtest_single_v2(df, -p_alt, dates, has_ohlc=False)

    net_pos = o1["p_daily"] + o2["p_daily"]
    assert np.nanmax(np.abs(net_pos)) == 0.0
    sep_mean = float(np.nanmean(0.5 * (o1["r1"] + o2["r1"])))
    assert sep_mean < -1e-4, "Ejecución separada debería perder por churn de fricción"


def test_v2_todas_las_reglas_tienen_fecha_publicacion():
    """100% de las reglas del catálogo V2 deben resolver en fechas_publicacion.anio_regla."""
    bars, cal = _synthetic_universe_v2(seed=7)
    u = generate_universe_v2(bars, cal, include_nulls=True, save_h1_pos_dir="NONE", compute_timing_100=False)
    for rname in u["cat"]["rule_name"].unique():
        yr = anio_regla(str(rname))
        assert 1950 <= yr <= 2020


def test_v2_universo_cacheado_sin_holdout_ni_terminal():
    """Si existe `universo_v2.npz`, verifica de forma vectorizada cero valores no-NaN en HOLDOUT/EMBARGO/TERMINAL."""
    npz = CACHE_DIR / "universo_v2.npz"
    if not npz.exists():
        return
    z = np.load(npz)
    fechas = z["fechas_int"]
    mask_dr = z["mask_dr"]
    assert int(fechas.max()) < 20261001
    assert np.array_equal(mask_dr, mascara_dr_fechas_v2(fechas))
    bad = np.asarray([a5_bloque(int(f)) not in ("DESC", "REP") for f in fechas], dtype=bool)
    keys = [k for k in ("r1", "r_dyn", "r2", "r_delay1", "r_alpha", "r_timing", "r_expo", "p_daily") if k in z]
    for k in keys:
        arr = z[k]
        assert np.all(np.isnan(arr[bad, :])), f"Fuga A5 en {k}"


def test_6j_usdjpy_friccion_reciproca():
    """CME 6J cotiza en USD/JPY (~0.0085), recíproco de Dukascopy USDJPY (~115): la fricción porcentual es pts*px (~2 bps), no pts/px."""
    from edgelab.metasimu.datos import _friccion_cme_pct
    from edgelab.metasimu.datos_v2 import _friccion_pct_series

    px_usdjpy = pd.Series([110.0, 115.0, 120.0], dtype=float)
    f1 = _friccion_cme_pct("6J", px_usdjpy)
    f2 = _friccion_pct_series("6J", 0.0, px_usdjpy)
    assert np.allclose(f1.to_numpy(), f2.to_numpy())
    assert 0.00018 < float(f2.median()) < 0.00035, f"Fricción USDJPY fuera de rango esperado (~2.2 bps): {f2.median()}"

    # Cotización directa CME 6J (~0.0085 USD/JPY) conserva pts / px
    px_directo = pd.Series([0.0083, 0.0085, 0.0087], dtype=float)
    f_dir = _friccion_pct_series("6J", 0.0, px_directo)
    assert 0.00018 < float(f_dir.median()) < 0.00035
