"""Tests unitarios de causalidad estricta K36, resiliencia NaN inicial y neutralidad USD para AlgoCloud SCORES en Cripto."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.cripto_algocloud_scores import (  # noqa: E402
    NOMBRES_SCORES_ALGOCLOUD,
    calcular_scores_algocloud,
    generar_pesos_algocloud,
)


def _panel_sintetico(n_days: int = 80, n_coins: int = 12, seed: int = 99) -> dict:
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2024-01-01", periods=n_days, freq="D")
    cols = pd.Index([f"COIN{i}USDT" for i in range(n_coins)])
    rets = rng.normal(0.0, 0.03, size=(n_days, n_coins))
    C = pd.DataFrame(100.0 * np.exp(np.cumsum(rets, axis=0)), index=idx, columns=cols)
    # Listado tardio para las ultimas 2 monedas (NaNs iniciales)
    C.iloc[:25, -2:] = np.nan
    spread = rng.uniform(0.005, 0.04, size=(n_days, n_coins))
    H = C * (1.0 + spread)
    L = C * (1.0 - spread)
    QV = pd.DataFrame(rng.uniform(1e7, 5e7, size=(n_days, n_coins)), index=idx, columns=cols)
    QV = QV.where(C.notna())
    E_hyst = C.notna()
    inv_vol = pd.DataFrame(1.0, index=idx, columns=cols).where(E_hyst)
    return {"H": H, "L": L, "C": C, "QV": QV, "E_hyst": E_hyst, "inv_vol": inv_vol}


def test_causalidad_estricta_por_prefijo_algocloud_scores() -> None:
    p1 = _panel_sintetico()
    s1 = calcular_scores_algocloud(p1["H"], p1["L"], p1["C"], p1["QV"])

    p2 = {k: v.copy() if isinstance(v, pd.DataFrame) else v for k, v in p1.items()}
    t_mut = 65
    p2["C"].iloc[t_mut:] *= 4.0
    p2["H"].iloc[t_mut:] *= 4.5
    p2["L"].iloc[t_mut:] *= 3.5
    p2["QV"].iloc[t_mut:] *= 10.0
    s2 = calcular_scores_algocloud(p2["H"], p2["L"], p2["C"], p2["QV"])

    for nombre in NOMBRES_SCORES_ALGOCLOUD:
        a = s1[nombre].iloc[:t_mut]
        b = s2[nombre].iloc[:t_mut]
        pd.testing.assert_frame_equal(a, b, check_exact=False, rtol=1e-12, atol=1e-12)


def test_resiliencia_nan_inicial_y_neutralidad_usd() -> None:
    p = _panel_sintetico()
    sc = calcular_scores_algocloud(p["H"], p["L"], p["C"], p["QV"])
    for nombre, df in sc.items():
        # Monedas listadas desde t=25 no tienen valores antes de t=25 y si son finitas al final
        assert df.iloc[:25, -2:].isna().all().all(), f"Fuga previa a listado en {nombre}"
        assert np.isfinite(df.iloc[-1]).all(), f"NaN al final en {nombre}"

    pesos = generar_pesos_algocloud(p, k_side=4, min_n=10, k_stag=5)
    for nombre, W in pesos.items():
        net_usd = W.sum(axis=1).abs().max()
        assert net_usd < 1e-6, f"No neutral USD en {nombre}: {net_usd}"
