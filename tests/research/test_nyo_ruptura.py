"""K28: el simulador por operación de NYO_RUPTURA reproduce al motor calibrado de la Fase 2 del Mini-Builder (suma de R y conteo)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]


def test_k28_paridad_contra_fase2():
    import nyo_ruptura_20261203 as M
    from kaggle_mini_builder.fase2_cpu_numba import simular_estado_cpu
    rng = np.random.default_rng(7)
    T = 3000
    c = 1000 + np.cumsum(rng.normal(0, 2, T))
    o = np.r_[c[0], c[:-1]] + rng.normal(0, 0.3, T)
    hi = np.maximum(o, c) + rng.exponential(1.5, T)
    lo = np.minimum(o, c) - rng.exponential(1.5, T)
    idx = pd.date_range("2020-01-01", periods=T, freq="h")
    b = pd.DataFrame({"open": o, "high": hi, "low": lo, "close": c, "atr": 3.0 + rng.random(T), "dia": idx.normalize()}, index=idx)
    for semilla in range(5):
        sen = np.random.default_rng(semilla).random(T) < 0.08
        S = M.simular(b, sen, 0.5)
        f = simular_estado_cpu(o, hi, lo, c, b.atr.to_numpy(), sen.astype(np.int8)[:, None], 1.5, 3.0, 24, 0.5)
        assert len(S) == int(f["n_trades"][0])
        assert abs(S.R.sum() - float(f["pnl_total"][0])) < 1e-6
