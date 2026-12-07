"""Pruebas unitarias para Tanda 5 (`MOTOR_TIMING_DESMEDIADO_V5`): causalidad desmediado, topes y no look-ahead."""
from __future__ import annotations

import numpy as np
import pandas as pd

from edgelab.motor_timing_desmediado_v5 import (
    correr_wf_timing_desmediado_v5,
    desmediar_posicion_causal,
)


def test_desmediar_causalidad_y_media_cero() -> None:
    """Perturbar pos > t_split no altera [:t_split]; senal con sesgo +40% converge a exposicion ~0 y >95% activa."""
    idx = pd.bdate_range("2015-01-01", periods=600)
    rng = np.random.default_rng(123)
    pos_a = pd.Series((rng.random(len(idx)) < 0.40).astype(float), index=idx)
    pos_b = pos_a.copy()
    pos_b.iloc[300:] = -1.0

    da = desmediar_posicion_causal(pos_a, min_periods=60)
    db = desmediar_posicion_causal(pos_b, min_periods=60)
    pd.testing.assert_series_equal(da.iloc[:300], db.iloc[:300])

    tail = da.iloc[120:]
    assert abs(float(tail.mean())) < 0.05
    assert float((tail.abs() > 1e-6).mean()) > 0.95


def test_wf_topes_y_no_lookahead() -> None:
    """Walk-forward respeta tope_activo y tope_arq y es inmune a perturbaciones de anios futuros."""
    dates = pd.bdate_range("2012-01-02", "2016-12-30")
    f_int = (dates.year * 10000 + dates.month * 100 + dates.day).to_numpy(dtype=np.int64)
    dr = np.ones(len(dates), dtype=bool)

    rng = np.random.default_rng(77)
    n_rows = len(dates)
    # 8 columnas: 4 mismo activo ("GC") y 4 distinto activo, todos mismo arquetipo "TREND_BO" excepto 2 "MEAN_REV"
    assets = ["GC", "GC", "GC", "GC", "CL", "ZB", "ZN", "6E"]
    arqs = ["TREND_BO", "TREND_BO", "TREND_BO", "TREND_BO", "TREND_BO", "MEAN_REV", "MEAN_REV", "VOL_REGIME"]
    rules = ["DONCH20_LS", "DONCH50_LS", "TSMOM21_LS", "TSMOM63_LS", "EMA10_40_LS", "Z3_MR_L", "Z3_MR_S", "NR_BO_LS"]
    cat = pd.DataFrame({
        "strat_id": [f"{r}__{a}" for r, a in zip(rules, assets)],
        "rule_name": rules,
        "archetype": arqs,
        "asset_key": assets,
        "asset_class": ["Metals", "Metals", "Metals", "Metals", "Energy", "Bonds", "Bonds", "FX"],
    })

    r1_a = rng.normal(0.0008, 0.006, size=(n_rows, len(assets)))
    r2_a = r1_a - 0.0001
    p_a = np.ones_like(r1_a) * 0.4
    tr_a = np.ones_like(r1_a)

    uni_a = {"cat": cat, "r1": r1_a, "r2": r2_a, "p_daily": p_a, "tr": tr_a, "fechas_int": f_int, "cal_dt": dates, "dr": dr}
    uni_b = {**uni_a, "r1": r1_a.copy(), "r2": r2_a.copy()}
    fut_msk = dates >= "2016-01-01"
    uni_b["r1"][fut_msk] *= -3.0
    uni_b["r2"][fut_msk] *= -3.0

    wf_a = correr_wf_timing_desmediado_v5(uni_a, origenes=(2014, 2015, 2016), k=6, tope_activo=2, tope_arq=3, min_days=160)
    wf_b = correr_wf_timing_desmediado_v5(uni_b, origenes=(2014, 2015, 2016), k=6, tope_activo=2, tope_arq=3, min_days=160)

    # Anios 2014-2015 identicos bit a bit ante perturbacion de 2016
    pd.testing.assert_series_equal(wf_a["net_1x"].loc[:"2015-12-31"], wf_b["net_1x"].loc[:"2015-12-31"])
    for yr in (2014, 2015, 2016):
        sel = wf_a["selecciones"][yr]
        por_act = {}
        por_arq = {}
        for row in sel:
            por_act[row["asset_key"]] = por_act.get(row["asset_key"], 0) + 1
            por_arq[row["archetype"]] = por_arq.get(row["archetype"], 0) + 1
        assert max(por_act.values()) <= 2
        assert max(por_arq.values()) <= 3
