import numpy as np
import pandas as pd

from edgelab.fabrica_primas_prop import (
    _evaluar_sl_tp_d1_k40,
    _generar_xsec_algocloud_df,
    aplicar_posiciones_y_costos_d1,
    corr_cola_izquierda_5pct,
    tamizar_y_empaquetar_prop,
)
from edgelab.holdout import a5_bloque


def _sintetico_activos(n_activos: int = 7, n_dias: int = 500, seed: int = 13) -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2018-01-01", periods=n_dias)
    out = {}
    for k in range(n_activos):
        rets = 0.008 * rng.standard_normal(n_dias)
        c = 100.0 * np.exp(np.cumsum(rets))
        o = np.r_[100.0, c[:-1]]
        h = np.maximum(o, c) * 1.005
        l = np.minimum(o, c) * 0.995
        out[f"A{k}"] = pd.DataFrame({"o": o, "h": h, "l": l, "c": c, "v": np.ones(n_dias)}, index=idx)
    return out


def test_causalidad_estricta_shift1() -> None:
    d1 = _sintetico_activos(7, 400, seed=5)
    d2 = {k: df.copy() for k, df in d1.items()}
    cut = 280
    for k in d2:
        d2[k].iloc[cut:, d2[k].columns.get_loc("c")] *= 1.5
        d2[k].iloc[cut:, d2[k].columns.get_loc("h")] *= 1.6
        d2[k].iloc[cut:, d2[k].columns.get_loc("l")] *= 0.6

    r1 = _generar_xsec_algocloud_df(d1, 0.0004)["net_1x"]
    r2 = _generar_xsec_algocloud_df(d2, 0.0004)["net_1x"]
    np.testing.assert_allclose(r1.iloc[:cut].to_numpy(), r2.iloc[:cut].to_numpy(), atol=1e-12)


def test_corr_cola_izquierda_y_tamiz() -> None:
    rng = np.random.default_rng(99)
    idx = pd.bdate_range("2015-01-01", periods=1000)
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in idx], index=idx)
    anchor = pd.Series(0.01 * rng.standard_normal(len(idx)), index=idx)
    good = pd.Series(0.002 + 0.008 * rng.standard_normal(len(idx)), index=idx)
    # Clonar cola negativa en el ancla para verificar rechazo por |corr_cola| > 0.25
    tail_bad = good.copy()
    q05 = anchor.quantile(0.05)
    tail_bad.loc[anchor <= q05] = anchor.loc[anchor <= q05] * 2.0

    df1 = pd.DataFrame({"GOOD": good, "TAIL_BAD": tail_bad}, index=idx).where(blq.isin(["DESC", "REP"]), np.nan)
    df2 = df1 * 0.9
    res = tamizar_y_empaquetar_prop(df1, df2, blq, anchor)
    assert res["diagnostico"]["TAIL_BAD"]["pasa_tamiz_desc"] is False
    assert abs(corr_cola_izquierda_5pct(tail_bad, anchor)) > 0.25


def test_k40_sl_prioridad_y_caminata_aleatoria() -> None:
    # Misma barra toca tanto SL como TP -> K40 obliga a salir en SL
    o = np.array([100.0, 100.0, 100.0])
    h = np.array([101.0, 110.0, 101.0])
    l = np.array([99.0, 90.0, 99.0])
    c = np.array([100.0, 105.0, 100.0])
    sig = np.array([0.0, 1.0, 0.0])
    atr = np.array([1.0, 1.0, 1.0])
    mtm, _ = _evaluar_sl_tp_d1_k40(o, h, l, c, sig, atr, fric_pts=0.1, sl_mult=2.0, tp_mult=1.0, max_hold=5)
    assert mtm[1] < -0.9  # SL (-1.0 R menos friccion) gana sobre TP (+0.5 R)

    # Caminata aleatoria sin deriva no gana neto
    rw = _sintetico_activos(7, 1500, seed=77)
    r = _generar_xsec_algocloud_df(rw, 0.0004)["net_1x"].dropna()
    assert float(r.mean()) < 0.0005
