"""Evaluador de 6 arquetipos ortogonales `AlgoCloud SCORES` sobre Cripto PIT 1D.

Traduce causalmente (forzando desplazamiento t-1 cuando el XML original de AWCloud usa Shift=0)
6 scores continuos cross-sectional de `CustomBlocksImport.xml`:
1. `AC_S1_ATR_NORM_MOM20`: `ROC(20) / NATR(14)`
2. `AC_S2_PRICE_POS20`: `(Close - Min20(Low)) / (Max20(High) - Min20(Low))`
3. `AC_S3_AROON_OSC25`: `AroonOsc(25)`
4. `AC_S4_MFI14`: `MFI(14)` sobre precio tipico y quote volume `QV`
5. `AC_S5_NEG_NATR20`: `-NATR(20)`
6. `AC_S6_NEG_RSI2`: `-RSI(2)`

Evaluacion exclusiva en `edgelab/cripto_simulador.py::simular_cartera_cripto` (`binance_taker`, $10k)
sobre `DESC+REP` (`2021-01..2026-09`); `HOLDOUT A5` y `>= 2026-10-01` sellados (`NaN`).
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from cripto_pit_v2 import CORTE, stats_serie  # noqa: E402
from edgelab.cripto_builder_flujo import _assert_sin_terminal, _pesos_top_bot  # noqa: E402
from edgelab.cripto_builder_v2 import _evaluar_en_simulador  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.research.estrategias._indicadores_ext import aroon_osc, atr, mfi, rsi  # noqa: E402

NOMBRES_SCORES_ALGOCLOUD: tuple[str, ...] = (
    "AC_S1_ATR_NORM_MOM20",
    "AC_S2_PRICE_POS20",
    "AC_S3_AROON_OSC25",
    "AC_S4_MFI14",
    "AC_S5_NEG_NATR20",
    "AC_S6_NEG_RSI2",
)


def _segmentos_contiguos_finitos(mask: np.ndarray, min_len: int) -> list[tuple[int, int]]:
    """Devuelve rangos [ini, fin) contiguos donde `mask` es True."""
    segs: list[tuple[int, int]] = []
    n = len(mask)
    i = 0
    while i < n:
        if not mask[i]:
            i += 1
            continue
        j = i + 1
        while j < n and mask[j]:
            j += 1
        if (j - i) >= min_len:
            segs.append((i, j))
        i = j
    return segs


def _aplicar_en_segmentos(
    index: pd.DatetimeIndex,
    cols: pd.Index,
    arrays_fn: Callable[[str, int, int], np.ndarray],
    valid_mats: list[np.ndarray],
    warmup: int,
) -> pd.DataFrame:
    """Aplica `arrays_fn(col, i0, i1)` en cada tramo finito contiguo anulando primeros `warmup` puntos."""
    n_rows = len(index)
    n_cols = len(cols)
    out = np.full((n_rows, n_cols), np.nan, dtype=np.float64)
    for j, col in enumerate(cols):
        ok = np.ones(n_rows, dtype=bool)
        for m in valid_mats:
            ok &= np.isfinite(m[:, j])
        for i0, i1 in _segmentos_contiguos_finitos(ok, warmup + 1):
            vals = arrays_fn(col, i0, i1)
            if warmup > 0:
                vals[:warmup] = np.nan
            out[i0:i1, j] = vals
    return pd.DataFrame(out, index=index, columns=cols)


def calcular_scores_algocloud(
    H: pd.DataFrame,
    L: pd.DataFrame,
    C: pd.DataFrame,
    QV: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    """Calcula los 6 arquetipos SCORES de AlgoCloud de forma estrictamente causal hasta barra t."""
    _assert_sin_terminal(C.index)
    idx, cols = C.index, C.columns
    h_m = H.reindex(index=idx, columns=cols).to_numpy(dtype=np.float64)
    l_m = L.reindex(index=idx, columns=cols).to_numpy(dtype=np.float64)
    c_m = C.reindex(index=idx, columns=cols).to_numpy(dtype=np.float64)
    qv_m = QV.reindex(index=idx, columns=cols).fillna(0.0).to_numpy(dtype=np.float64)
    col_pos = {col: j for j, col in enumerate(cols)}

    # 1. NATR(14) y NATR(20)
    def _natr_fn(period: int) -> Callable[[str, int, int], np.ndarray]:
        def _f(col: str, i0: int, i1: int) -> np.ndarray:
            j = col_pos[col]
            a = atr(h_m[i0:i1, j], l_m[i0:i1, j], c_m[i0:i1, j], period=period, usar_rma=False)
            return (a / np.clip(c_m[i0:i1, j], 1e-9, None)) * 100.0
        return _f

    natr14 = _aplicar_en_segmentos(idx, cols, _natr_fn(14), [h_m, l_m, c_m], warmup=14)
    natr20 = _aplicar_en_segmentos(idx, cols, _natr_fn(20), [h_m, l_m, c_m], warmup=20)
    roc20 = C.pct_change(20, fill_method=None) * 100.0
    s1_atr_norm_mom = roc20 / natr14.clip(lower=0.10)

    # 2. Price Position 20d dentro [Min20(Low), Max20(High)]
    hi20 = H.rolling(20, min_periods=12).max()
    lo20 = L.rolling(20, min_periods=12).min()
    s2_price_pos = (C - lo20) / (hi20 - lo20).clip(lower=1e-9)

    # 3. Aroon Oscillator 25
    def _aroon_fn(col: str, i0: int, i1: int) -> np.ndarray:
        j = col_pos[col]
        return aroon_osc(h_m[i0:i1, j], l_m[i0:i1, j], period=25)

    s3_aroon = _aplicar_en_segmentos(idx, cols, _aroon_fn, [h_m, l_m], warmup=25)

    # 4. MFI 14 con quote volume QV
    def _mfi_fn(col: str, i0: int, i1: int) -> np.ndarray:
        j = col_pos[col]
        return mfi(h_m[i0:i1, j], l_m[i0:i1, j], c_m[i0:i1, j], qv_m[i0:i1, j], period=14)

    s4_mfi = _aplicar_en_segmentos(idx, cols, _mfi_fn, [h_m, l_m, c_m], warmup=14)

    # 5. Neg NATR 20 (baja volatilidad)
    s5_neg_natr = -natr20

    # 6. Neg RSI 2 (reversion a la media corta)
    def _neg_rsi_fn(col: str, i0: int, i1: int) -> np.ndarray:
        j = col_pos[col]
        return -rsi(c_m[i0:i1, j], period=2)

    s6_neg_rsi = _aplicar_en_segmentos(idx, cols, _neg_rsi_fn, [c_m], warmup=3)

    return {
        "AC_S1_ATR_NORM_MOM20": s1_atr_norm_mom,
        "AC_S2_PRICE_POS20": s2_price_pos,
        "AC_S3_AROON_OSC25": s3_aroon,
        "AC_S4_MFI14": s4_mfi,
        "AC_S5_NEG_NATR20": s5_neg_natr,
        "AC_S6_NEG_RSI2": s6_neg_rsi,
    }


def generar_pesos_algocloud(
    paneles: dict,
    k_side: int = 4,
    min_n: int = 10,
    k_stag: int = 5,
) -> dict[str, pd.DataFrame]:
    """Construye pesos L/S dollar-neutral escalonados Stagger 5d con el mismo universo PIT de v2."""
    scores = calcular_scores_algocloud(paneles["H"], paneles["L"], paneles["C"], paneles["QV"])
    E_hyst = paneles["E_hyst"]
    inv_vol = paneles["inv_vol"]
    return {
        nombre: _pesos_top_bot(sc, E_hyst, inv_vol, k_side=k_side, min_n=min_n, k_stag=k_stag)
        for nombre, sc in scores.items()
    }


def evaluar_scores_algocloud(
    paneles: dict,
    fecha_inicio: str = "2021-01-01",
    perfil: str = "binance_taker",
    capital_usd: float = 10_000.0,
) -> dict:
    """Evalua los 6 scores AlgoCloud en `edgelab/cripto_simulador.py` (DESC+REP; HOLDOUT NaN)."""
    C = paneles["C"]
    _assert_sin_terminal(C.index)
    idx_eval = C.index[(C.index >= fecha_inicio) & (C.index < CORTE)]
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in idx_eval], index=idx_eval)
    assert not blq.isin(["TERMINAL"]).any(), "Brecha TERMINAL detectada!"
    mask_dr = blq.isin(["DESC", "REP"])

    pesos = generar_pesos_algocloud(paneles)
    series_dr = pd.DataFrame(index=idx_eval)
    resultados: dict[str, dict] = {}
    for nombre in NOMBRES_SCORES_ALGOCLOUD:
        ev = _evaluar_en_simulador(
            paneles, pesos[nombre], idx_eval, blq, mask_dr, perfil=perfil, capital_usd=capital_usd
        )
        series_dr[nombre] = ev["pnl_dr"]
        resultados[nombre] = {k: v for k, v in ev.items() if k not in ("pnl_dr", "stress_dr")}

    return {
        "idx_eval": idx_eval,
        "blq": blq,
        "mask_dr": mask_dr,
        "resultados": resultados,
        "series_dr": series_dr,
        "pesos": pesos,
    }
