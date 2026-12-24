"""Tests sintéticos de `edgelab.research.cripto_id17_vol_ratio`."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab import holdout  # noqa: E402
from edgelab.research import cripto_id17_vol_ratio as ID17  # noqa: E402


def test_id17_causal_y_excluye_embargo_holdout():
    idx = pd.date_range("2022-01-01", "2026-09-30", freq="D")
    rng = np.random.default_rng(7)
    cols = [f"C{i}USDT" for i in range(10)]
    rets = rng.normal(0.0005, 0.03, size=(len(idx), len(cols)))
    close = pd.DataFrame(100.0 * np.exp(np.cumsum(rets, axis=0)), index=idx, columns=cols)
    qvol = pd.DataFrame(rng.uniform(6e7, 2e8, size=(len(idx), len(cols))), index=idx, columns=cols)
    fund = pd.DataFrame(0.0001, index=idx, columns=cols)

    # Veneno en HOLDOUT/EMBARGO: si se filtraran, romperían las métricas DESC/REP
    blq = np.array([holdout.a5_bloque(int(d.strftime("%Y%m%d"))) for d in idx])
    close.loc[blq == "HOLDOUT", :] = 1e9
    close.loc[blq == "EMBARGO", :] = 1e-6

    ev = ID17.evaluar_panel_id17(close, qvol, fund, min_qvol_usd=5e7, reps_placebo=50, semilla=11)
    assert set(ev["bloques"].keys()) == {"DESC", "REP"}
    assert ev["bloques"]["DESC"]["dias"] > 500
    assert ev["bloques"]["REP"]["dias"] > 100
    # Verificar que no haya ningún día HOLDOUT o EMBARGO en las series devueltas
    for bname, ser in ev["series"].items():
        assert all(holdout.a5_bloque(int(d.strftime("%Y%m%d"))) == bname for d in ser.index)
