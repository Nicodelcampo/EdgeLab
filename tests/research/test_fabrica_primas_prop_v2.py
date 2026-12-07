import numpy as np
import pandas as pd

from edgelab.fabrica_primas_prop_v2 import (
    SECTORES_SPDR,
    generar_credito_ftq,
    generar_fx_g10_meanrev,
    generar_global_dual_mom,
    generar_sectores_bab,
)


def _sintetico(syms: tuple[str, ...], n: int = 450, seed: int = 31) -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2018-01-01", periods=n)
    out = {}
    for s in syms:
        rets = 0.009 * rng.standard_normal(n)
        c = 100.0 * np.exp(np.cumsum(rets))
        o = np.r_[100.0, c[:-1]]
        h = np.maximum(o, c) * 1.005
        l = np.minimum(o, c) * 0.995
        out[s] = pd.DataFrame({"o": o, "h": h, "l": l, "c": c, "v": np.ones(n)}, index=idx)
    return out


def test_causalidad_v2_shift1() -> None:
    d1 = _sintetico(("EURUSD", "GBPUSD", "JPYUSD", "AUDUSD", "CADUSD", "CHFUSD", "NZDUSD"), 400, seed=17)
    d2 = {k: df.copy() for k, df in d1.items()}
    cut = 280
    for k in d2:
        d2[k].iloc[cut:, d2[k].columns.get_loc("c")] *= 1.4
    r1 = generar_fx_g10_meanrev(d1)["net_1x"]
    r2 = generar_fx_g10_meanrev(d2)["net_1x"]
    np.testing.assert_allclose(r1.iloc[:cut].to_numpy(), r2.iloc[:cut].to_numpy(), atol=1e-12)


def test_sectores_bab_y_credito_neutralidad() -> None:
    y = _sintetico((*SECTORES_SPDR, "HYG", "LQD", "TLT", "IEF", "SPY", "QQQ", "EFA", "EEM", "GLD", "SHY"), 500, seed=51)
    bab = generar_sectores_bab(y)["net_1x"].dropna()
    assert float(bab.mean()) < 0.001
    cr = generar_credito_ftq(y)["net_1x"].dropna()
    dm = generar_global_dual_mom(y)["net_1x"].dropna()
    assert len(cr) == len(dm)
