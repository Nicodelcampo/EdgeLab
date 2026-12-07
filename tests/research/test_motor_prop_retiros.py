"""Tests unitarios K40, causalidad y filtro de friccion/caps para MOTOR_PROP_RETIROS."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.motor_prop_retiros import (  # noqa: E402
    _ejecutar_salida_k40,
    evaluar_celdas_prop_m1,
    seleccionar_cartera_prop_causal,
)


def test_k40_sl_prioridad_sobre_tp_y_gap_open() -> None:
    # Misma vela toca tanto SL (98) como TP (105) -> debe salir en -1.0 R
    o = np.array([100.0, 100.0, 100.0])
    h = np.array([101.0, 106.0, 101.0])
    l = np.array([99.5, 97.5, 99.0])
    c = np.array([100.0, 102.0, 100.0])
    ms = np.array([931, 932, 933])
    rb, mr = _ejecutar_salida_k40(o, h, l, c, ms, 0, 3, 1, 100.0, 2.0, 105.0, True, 1360, False)
    assert rb == -1.0
    assert mr <= -1.0

    # Gap de apertura por debajo de SL (open=95 vs SL=98) -> sale en apertura (-2.5 R)
    o_g = np.array([100.0, 95.0, 96.0])
    h_g = np.array([101.0, 97.0, 97.0])
    l_g = np.array([99.5, 94.0, 95.0])
    c_g = np.array([100.0, 96.0, 96.0])
    rb_g, mr_g = _ejecutar_salida_k40(o_g, h_g, l_g, c_g, ms, 0, 3, 1, 100.0, 2.0, 105.0, True, 1360, False)
    assert abs(rb_g - (-2.5)) < 1e-9
    assert abs(mr_g - (-2.5)) < 1e-9


def test_selector_prop_causal_respeta_friccion_y_topes() -> None:
    idx = pd.bdate_range("2015-01-01", periods=600)
    rng = np.random.default_rng(19)
    # 4 celdas en NQ de distintas familias + 1 con friccion excesiva
    data = {}
    meta = {}
    for i, fam in enumerate(("F1", "F2", "F3", "F4", "F5")):
        cid = f"{fam}__NQ"
        # Ortogonales entre si con media positiva
        data[cid] = rng.normal(0.08, 0.5, size=len(idx))
        meta[cid] = {"familia": fam, "inst": "NQ", "fric_r_med": 0.12 if i == 0 else 0.04, "tr_dates": idx[::3]}
    # Otra celda en ES
    data["F1__ES"] = rng.normal(0.09, 0.5, size=len(idx))
    meta["F1__ES"] = {"familia": "F1", "inst": "ES", "fric_r_med": 0.05, "tr_dates": idx[::3]}

    df = pd.DataFrame(data, index=idx)
    w = seleccionar_cartera_prop_causal(df, meta, max_fric_r=0.08, max_por_inst=2, max_por_fam=3)
    assert "F1__NQ" not in w  # bloqueada por fric_r_med = 0.12 > 0.08
    nq_cnt = sum(1 for k in w if k.endswith("__NQ"))
    assert nq_cnt <= 2
    assert abs(sum(w.values()) - 1.0) < 1e-5


def test_caminata_aleatoria_m1_r_neto_no_positivo() -> None:
    # Sobre caminata gaussiana sin deriva, las 5 reglas tras friccion real de ES deben ser <= ~0
    rng = np.random.default_rng(123)
    dates = pd.bdate_range("2020-01-02", "2020-06-30")
    rows_idx = []
    for d in dates:
        # 480 barras por sesion desde 09:00 hasta 16:59 NY
        rows_idx.append(pd.date_range(d + pd.Timedelta(hours=9), periods=480, freq="1min"))
    idx = pd.DatetimeIndex(np.concatenate([x.to_numpy() for x in rows_idx]))
    close = 4000.0 + np.cumsum(rng.normal(0.0, 0.6, size=len(idx)))
    df = pd.DataFrame({"o": close, "h": close + 0.5, "l": close - 0.5, "c": close, "v": np.ones(len(idx))}, index=idx)
    res = evaluar_celdas_prop_m1(df, "ES", None)
    for cid, d in res.items():
        if d["n_ops"] > 10:
            assert float(d["s_r_net"].mean()) < 0.08, f"Edge espurio en caminata aleatoria {cid}"
