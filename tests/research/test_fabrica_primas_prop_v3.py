"""Pruebas unitarias para Tanda 3 (`FABRICA_PRIMAS_PROP_V3`): causalidad shift(1), neutralidad y filtro corr_normal_DESC."""
from __future__ import annotations

import numpy as np
import pandas as pd

from edgelab.fabrica_primas_prop_v2 import SECTORES_SPDR
from edgelab.fabrica_primas_prop_v3 import (
    CME_V3_INSTS,
    generar_commod_xsec_mom,
    generar_curva_tasas_steepener,
    generar_eventos_fomc_drift,
    generar_metales_ratio_macro,
    generar_sectores_xsec_mom,
    tamizar_v3_ortogonal,
)


def _synth_bars(idx: pd.DatetimeIndex, seed: int, drift: float = 0.0002) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rets = drift + rng.normal(0.0, 0.012, size=len(idx))
    c = 100.0 * np.exp(np.cumsum(rets))
    o = np.r_[100.0, c[:-1]]
    h = np.maximum(o, c) * 1.004
    l = np.minimum(o, c) * 0.996
    return pd.DataFrame(
        {"o": o, "h": h, "l": l, "c": c, "v": 1000.0, "fecha": idx.strftime("%Y%m%d").astype(np.int64)},
        index=idx,
    )


def test_causalidad_v3_shift1() -> None:
    """Perturbar precios desde t_split + 10 no altera ni un bit de los retornos <= t_split en las 5 familias V3."""
    idx = pd.bdate_range("2018-01-01", periods=320)
    t_split = idx[240]

    cme_a = {sym: _synth_bars(idx, seed=100 + i) for i, sym in enumerate(CME_V3_INSTS)}
    cme_b = {k: df.copy() for k, df in cme_a.items()}
    for k in cme_b:
        cme_b[k].loc[cme_b[k].index > idx[250], ["o", "h", "l", "c"]] *= 1.35

    yahoo_a = {sym: _synth_bars(idx, seed=200 + i) for i, sym in enumerate(("GLD", *SECTORES_SPDR))}
    yahoo_b = {k: df.copy() for k, df in yahoo_a.items()}
    for k in yahoo_b:
        yahoo_b[k].loc[yahoo_b[k].index > idx[250], ["o", "h", "l", "c"]] *= 0.72

    ev_vals = np.tile([4, 3, 2, 1, 0, 5, 6, 7], len(idx) // 8 + 1)[: len(idx)]
    events_df = pd.DataFrame({"market_days_to_next_fomc": ev_vals}, index=idx)

    pares = [
        (generar_curva_tasas_steepener(cme_a), generar_curva_tasas_steepener(cme_b)),
        (generar_commod_xsec_mom(cme_a), generar_commod_xsec_mom(cme_b)),
        (generar_metales_ratio_macro(cme_a), generar_metales_ratio_macro(cme_b)),
        (generar_eventos_fomc_drift(cme_a, yahoo_a, events_df), generar_eventos_fomc_drift(cme_b, yahoo_b, events_df)),
        (generar_sectores_xsec_mom(yahoo_a), generar_sectores_xsec_mom(yahoo_b)),
    ]
    for res_a, res_b in pares:
        pd.testing.assert_series_equal(res_a["net_1x"].loc[:t_split], res_b["net_1x"].loc[:t_split])
        pd.testing.assert_series_equal(res_a["net_2x"].loc[:t_split], res_b["net_2x"].loc[:t_split])


def test_neutralidad_y_filtro_corr_normal() -> None:
    """Neutralidad cross-sectional ante series identicas y rechazo de corr_normal_DESC > 0.30."""
    idx = pd.bdate_range("2018-01-01", periods=260)
    base = _synth_bars(idx, seed=7)
    cme_eq = {sym: base.copy() for sym in ("GC", "SI", "HG", "CL", "NG")}
    yah_eq = {sym: base.copy() for sym in SECTORES_SPDR}

    res_comm = generar_commod_xsec_mom(cme_eq)
    res_sec = generar_sectores_xsec_mom(yah_eq)
    # Con precios identicos, la pierna larga y la corta se anulan al neto salvo friccion inicial -> |media| <= 1e-4
    assert float(res_comm["net_1x"].abs().mean()) <= 1e-4
    assert float(res_sec["net_1x"].abs().mean()) <= 1e-4

    # Verificar que tamizar_v3_ortogonal rechaza alta correlacion normal aunque |corr_cola| <= 0.25 y Sh > 0.15
    idx2 = pd.bdate_range("2012-01-02", periods=600)
    rng = np.random.default_rng(42)
    z = rng.normal(0.0, 0.01, size=len(idx2))
    anchor = pd.Series(z, index=idx2)
    # Correlacion normal ~0.70 fuera de la cola izquierda de anchor (plana en cola 5% -> corr_cola = 0.0)
    q5_desc = anchor.iloc[:450].quantile(0.06)
    sig_alta = pd.Series(0.001 + 0.8 * z + rng.normal(0.0, 0.004, size=len(idx2)), index=idx2)
    sig_alta.loc[anchor <= q5_desc] = 0.0

    blq = pd.Series("DESC", index=idx2)
    blq.iloc[450:] = "REP"
    df_1x = pd.DataFrame({"ALTA_CORR": sig_alta})
    res_tamiz = tamizar_v3_ortogonal(df_1x, df_1x * 0.9, blq, anchor, max_corr_normal_desc=0.30)
    diag = res_tamiz["diagnostico"]["ALTA_CORR"]
    assert abs(diag["DESC"]["corr_cola_izq"]) <= 0.25
    assert diag["DESC"]["sh"] > 0.15
    assert abs(diag["corr_normal_desc"]) > 0.30
    assert diag["pasa_tamiz_desc"] is False
    assert diag["banda_confianza"] == "C4_DESCARTE"
    assert "ALTA_CORR" not in res_tamiz["sobreviven"]
