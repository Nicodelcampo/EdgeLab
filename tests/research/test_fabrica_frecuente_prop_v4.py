"""Pruebas unitarias para Tanda 4 (`FABRICA_FRECUENTE_PROP_V4`): causalidad M1/diaria, alta frecuencia y costos 2x."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from edgelab import fabrica_frecuente_prop_v4 as V4
from edgelab.fabrica_frecuente_prop_v4 import (
    BONOS_METALES_ETFS,
    M1_V4_INSTS,
    generar_bonos_metales_mom_activo,
    generar_fx_g10_trend_activo,
    generar_intra_london_fix_fx,
    generar_intra_noise_band_no_eq,
    generar_intra_on_fade_rrneg,
)
from edgelab.fabrica_primas_prop import FX_PARES
from edgelab.fabrica_primas_prop_v2 import generar_global_dual_mom


def _synth_daily(idx: pd.DatetimeIndex, seed: int, drift: float = 0.0004) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rets = drift + rng.normal(0.0, 0.011, size=len(idx))
    c = 100.0 * np.exp(np.cumsum(rets))
    o = np.r_[100.0, c[:-1]]
    h = np.maximum(o, c) * 1.004
    l = np.minimum(o, c) * 0.996
    return pd.DataFrame(
        {"o": o, "h": h, "l": l, "c": c, "v": 1000.0, "fecha": idx.strftime("%Y%m%d").astype(np.int64)},
        index=idx,
    )


def _synth_m1_sesiones(n_ses: int, seed: int) -> tuple[pd.DataFrame, pd.DatetimeIndex]:
    """Construye barras M1 sinteticas por sesion CME (02:55, 08:15, 08:25, 08:55, 09:30, 10:00..15:55 NY)."""
    rng = np.random.default_rng(seed)
    ses_days = pd.bdate_range("2020-01-06", periods=n_ses)
    # Offsets horarios exactos dentro de la fecha calendario del dia de sesion (NY naive)
    hm = [
        (2, 55), (3, 0), (8, 20), (8, 30), (9, 0), (9, 30),
        (9, 31), (10, 0), (10, 1), (10, 30), (10, 31), (11, 0), (11, 1),
        (11, 30), (11, 31), (12, 0), (12, 1), (12, 30), (12, 31),
        (15, 0), (15, 55), (16, 0),
    ]
    ts = []
    for d in ses_days:
        for hh, mm in hm:
            ts.append(d + pd.Timedelta(hours=hh, minutes=mm))
    idx = pd.DatetimeIndex(ts)
    rets = rng.normal(0.0, 0.0025, size=len(idx))
    c = 2000.0 * np.exp(np.cumsum(rets))
    o = np.r_[2000.0, c[:-1]]
    h = np.maximum(o, c) + rng.uniform(0.5, 4.0, size=len(idx))
    l = np.minimum(o, c) - rng.uniform(0.5, 4.0, size=len(idx))
    return pd.DataFrame({"o": o, "h": h, "l": l, "c": c, "v": 100.0}, index=idx), ses_days


def test_causalidad_v4_m1_y_diarias() -> None:
    """Perturbar barras futuras desde t_split + 5 no cambia ni un bit <= t_split en las 5 familias V4."""
    n_ses = 60
    t_split_idx = 44
    m1_a = {}
    ses_ref = None
    for i, sym in enumerate(M1_V4_INSTS):
        df_s, ses_days = _synth_m1_sesiones(n_ses, seed=300 + i)
        m1_a[sym] = df_s
        ses_ref = ses_days
    assert ses_ref is not None
    t_cut = ses_ref[t_split_idx]
    t_pert = ses_ref[t_split_idx + 5]

    m1_b = {k: df.copy() for k, df in m1_a.items()}
    for k in m1_b:
        msk_fut = m1_b[k].index >= t_pert
        m1_b[k].loc[msk_fut, ["o", "h", "l", "c"]] *= 1.45

    for fn in (generar_intra_on_fade_rrneg, generar_intra_london_fix_fx, generar_intra_noise_band_no_eq):
        ra = fn(m1_a)
        rb = fn(m1_b)
        pd.testing.assert_series_equal(ra["net_1x"].loc[:t_cut], rb["net_1x"].loc[:t_cut])
        pd.testing.assert_series_equal(ra["net_2x"].loc[:t_cut], rb["net_2x"].loc[:t_cut])

    idx_d = pd.bdate_range("2018-01-01", periods=260)
    td_cut = idx_d[190]
    td_pert = idx_d[195]
    yah_a = {sym: _synth_daily(idx_d, seed=500 + i) for i, sym in enumerate(("SHY", *BONOS_METALES_ETFS))}
    fx_a = {sym: _synth_daily(idx_d, seed=600 + i) for i, sym in enumerate(FX_PARES)}
    yah_b = {k: df.copy() for k, df in yah_a.items()}
    fx_b = {k: df.copy() for k, df in fx_a.items()}
    for d in (yah_b, fx_b):
        for k in d:
            d[k].loc[d[k].index >= td_pert, ["o", "h", "l", "c"]] *= 0.65

    ba = generar_bonos_metales_mom_activo(yah_a)
    bb = generar_bonos_metales_mom_activo(yah_b)
    pd.testing.assert_series_equal(ba["net_1x"].loc[:td_cut], bb["net_1x"].loc[:td_cut])
    pd.testing.assert_series_equal(ba["net_2x"].loc[:td_cut], bb["net_2x"].loc[:td_cut])

    fa = generar_fx_g10_trend_activo(fx_a)
    fb = generar_fx_g10_trend_activo(fx_b)
    pd.testing.assert_series_equal(fa["net_1x"].loc[:td_cut], fb["net_1x"].loc[:td_cut])
    pd.testing.assert_series_equal(fa["net_2x"].loc[:td_cut], fb["net_2x"].loc[:td_cut])


def test_alta_frecuencia_y_costos_2x() -> None:
    """Las familias activas superan 80% dias activos tras calentamiento y net_2x <= net_1x."""
    idx_d = pd.bdate_range("2018-01-01", periods=300)
    yah = {sym: _synth_daily(idx_d, seed=700 + i, drift=0.0012) for i, sym in enumerate(("SHY", *BONOS_METALES_ETFS))}
    # Hacer SHY casi plano para que el resto tenga score positivo casi todos los dias
    yah["SHY"] = _synth_daily(idx_d, seed=999, drift=-0.0005)
    fx = {sym: _synth_daily(idx_d, seed=800 + i, drift=0.0008) for i, sym in enumerate(FX_PARES)}

    rb = generar_bonos_metales_mom_activo(yah)
    rf = generar_fx_g10_trend_activo(fx)
    for res in (rb, rf):
        act_pct = float(res["dias_activos"].iloc[80:].mean())
        assert act_pct > 0.80
        assert bool((res["net_2x"] <= res["net_1x"] + 1e-12).all())


def test_k77_cada_familia_recibe_todos_sus_activos(tmp_path) -> None:
    """Al unir dos lectores «iguales», la tanda 4 pasó a leer la lista de la tanda 2 y perdió DBC; `if k in barras` lo tapó."""
    idx_d = pd.bdate_range("2018-01-01", periods=120)
    for i, sym in enumerate(V4.TODOS_YAHOO_V4): _synth_daily(idx_d, seed=900 + i).to_parquet(tmp_path / f"{sym}.parquet")
    barras = V4._cargar_yahoo_v4(primas_dir=tmp_path); assert set(barras) == set(V4.TODOS_YAHOO_V4) and "DBC" in barras
    with pytest.raises(ValueError, match="DBC"): generar_bonos_metales_mom_activo({k: v for k, v in barras.items() if k != "DBC"})
    with pytest.raises(ValueError, match="EFA"): generar_global_dual_mom({k: barras["SHY"] for k in ("SHY", "SPY", "QQQ", "EEM", "GLD", "TLT")})
