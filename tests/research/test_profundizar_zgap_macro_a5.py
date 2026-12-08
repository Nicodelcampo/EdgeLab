"""Tests unitarios y de gobernanza para `indagar_n0_segundo_intento.py` y `profundizar_zgap_macro_a5.py`."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from edgelab import holdout
from edgelab.research import zonas_gaps
from tools import indagar_n0_segundo_intento as IND
from tools import rescate_macro_tf_a5 as RMT

OPS_ZGAP_PATH = Path(__file__).resolve().parents[2] / "docs/research/zgap_macro_a5_20261208/OPS_ZGAP_MACRO_A5.csv.gz"


def test_prob_normal_cola_izq_y_bootstrap_sesiones():
    # Simetría exacta y cola izquierda conocida
    assert IND.prob_normal_cola_izq(0.0, 0.0, 1.0) == pytest.approx(0.5, abs=1e-9)
    assert IND.prob_normal_cola_izq(-1.9599639845, 0.0, 1.0) == pytest.approx(0.025, abs=1e-5)

    # Bootstrap por sesión sobre serie positiva estable da baja probabilidad de media negativa
    ses = np.repeat(np.arange(20240102, 20240162, dtype=np.int64), 2)
    r = np.tile([0.35, 0.15], 60)
    b = IND.bootstrap_sesiones_media(ses, r, n_ses_target=30, obs_mean=-0.10, B=500, seed=42)
    assert 0.0 <= b["p_le_obs"] < 0.01
    assert b["q05"] > 0.0


@pytest.mark.skipif(
    not (RMT.DATA_M1 / "ES_M1_nonadj_utc.parquet").exists(),
    reason="M1 NT8 local ausente en CI",
)
def test_cargar_ctx_macro_m30_es_smoke():
    ctx_m30 = RMT.cargar_ctx_macro("ES", 0.25, 30, d0=20241101, d1=20250201)
    assert ctx_m30["m1_sintetico"] is True
    assert ctx_m30["tf_min"] == 30
    assert np.all(np.diff(ctx_m30["t"]) > 0)
    assert not any(holdout.es_holdout_trade_date(int(s)) for s in ctx_m30["ses"])
    D = zonas_gaps.disparos(ctx_m30)
    assert len(D) > 0


@pytest.mark.skipif(
    not OPS_ZGAP_PATH.exists(),
    reason="Artefacto de corrida ZGAP macro no generado en CI",
)
def test_ops_zgap_macro_solo_desc_y_rep():
    df = pd.read_csv(OPS_ZGAP_PATH)
    assert len(df) > 0
    bloques = {holdout.a5_bloque(int(s)) for s in df["ses"].unique()}
    assert bloques <= {"DESC", "REP"}
