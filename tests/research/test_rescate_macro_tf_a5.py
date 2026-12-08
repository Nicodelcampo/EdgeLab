"""Tests unitarios y de paridad OHLCV para `tools/rescate_macro_tf_a5.py`."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest

from edgelab import holdout
from edgelab.research import doble_retroceso, tori_trend_toque3, zonas_gaps
from tools import rescate_macro_tf_a5 as RMAC
from tools import rescate_tier1a_a5 as RT1A


def test_cargar_ctx_macro_rechaza_terminal_y_tf():
    with pytest.raises(ValueError, match="TERMINAL"):
        RMAC.cargar_ctx_macro("NQ", 0.25, 5, d0=20250102, d1=20261001)
    with pytest.raises(ValueError, match="tf_min"):
        RMAC.cargar_ctx_macro("NQ", 0.25, 7, d0=20250102, d1=20250110)


@pytest.mark.skipif(
    not (RMAC.DATA_M1 / "NQ_M1_nonadj_utc.parquet").exists(),
    reason="M1 NT8 local ausente en CI",
)
def test_cargar_ctx_macro_m5_paridad_y_smoke():
    ctx_m5 = RMAC.cargar_ctx_macro("NQ", 0.25, 5, d0=20241101, d1=20250201)
    assert ctx_m5["m1_sintetico"] is True
    assert ctx_m5["tf_min"] == 5
    assert np.all(np.diff(ctx_m5["t"]) > 0)
    assert int(ctx_m5["tstart"][-1]) == len(ctx_m5["tpx"])
    assert not any(holdout.es_holdout_trade_date(int(s)) for s in ctx_m5["ses"])

    # Paridad exacta de una barra de 5 min contra agregación manual del parquet M1
    raw = pq.read_table(RMAC.DATA_M1 / "NQ_M1_nonadj_utc.parquet").to_pandas()
    sl = raw.loc["2024-11-04 14:30:00":"2024-11-04 14:34:00"]
    # Cierre de bloque 14:30..14:35 UTC = 2024-11-04 14:35:00
    t_target = int(pd.Timestamp("2024-11-04 14:35:00", tz="UTC").timestamp())
    pos = int(np.flatnonzero(ctx_m5["t"] == t_target)[0])
    assert ctx_m5["o"][pos] == pytest.approx(float(sl["open"].iloc[0]), abs=1e-6)
    assert ctx_m5["h"][pos] == pytest.approx(float(sl["high"].max()), abs=1e-6)
    assert ctx_m5["l"][pos] == pytest.approx(float(sl["low"].min()), abs=1e-6)
    assert ctx_m5["c"][pos] == pytest.approx(float(sl["close"].iloc[-1]), abs=1e-6)
    assert ctx_m5["v"][pos] == pytest.approx(float(sl["volume"].sum()), abs=1e-6)

    # Smoke rápido de módulos clave en M5
    assert len(tori_trend_toque3.disparos(ctx_m5)) > 0
    assert len(zonas_gaps.disparos(ctx_m5)) > 0
    assert len(doble_retroceso.disparos(ctx_m5)) > 0
