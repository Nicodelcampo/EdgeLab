"""Tests unitarios y de calibración de `edgelab.research.s2i_protocolo`."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab import holdout  # noqa: E402
from edgelab.research import s2i_protocolo as S2I  # noqa: E402


def test_evaluar_ventana_m1_atr_calibracion_stop_y_limite():
    # Sesión 20250203 con ATR = 20 pts, stop_atr = 1.5 -> riesgo = 30 pts, costo = 2 pts
    df = pd.DataFrame(
        {
            "sesion": [20250203] * 6 + [20250204] * 6,
            "ses_min": [9 * 60 + 30 + i for i in range(6)] * 2,
            "open": [1000.0] * 6 + [1000.0] * 6,
            "high": [1010.0] * 6 + [1025.0] * 6,
            # Día 1 cae 32 pts (>= 30 riesgo -> stop exacto -30 pts bruto); Día 2 cae 6 pts (llena límite -5 pts, sin stop)
            "low": [999.0, 968.0, 995.0, 1005.0, 1010.0, 1010.0] + [999.0, 994.0, 998.0, 1005.0, 1010.0, 1012.0],
            "close": [1000.0, 980.0, 1000.0, 1008.0, 1012.0, 1015.0] + [1000.0, 996.0, 1002.0, 1010.0, 1015.0, 1020.0],
        }
    )
    atr = pd.Series({20250203: 20.0, 20250204: 20.0})

    ev = S2I.evaluar_ventana_m1_atr(df, "RTH_FULL", atr, costo_base_pts=2.0, stop_atr=1.5)
    # Día 1: stop hit -> bruto = -30 / 30 = -1.0 R, neto 1x = -32 / 30, neto 2x = -34 / 30
    assert abs(ev.loc[20250203, "R_bruto"] - (-1.0)) < 1e-9
    assert abs(ev.loc[20250203, "R_1x"] - (-32.0 / 30.0)) < 1e-9
    assert abs(ev.loc[20250203, "R_2x"] - (-34.0 / 30.0)) < 1e-9
    # Día 2: sin stop -> bruto = +20 / 30, neto 1x = +18 / 30, neto 2x = +16 / 30
    assert abs(ev.loc[20250204, "R_bruto"] - (20.0 / 30.0)) < 1e-9
    assert abs(ev.loc[20250204, "R_1x"] - (18.0 / 30.0)) < 1e-9
    assert abs(ev.loc[20250204, "R_2x"] - (16.0 / 30.0)) < 1e-9

    # Entrada límite en retroceso 0.25 ATR = 5 pts -> entry = 995.0; Día 2 llena en barra 1 (low=994) y cierra en 1020 (+25 pts)
    ev_lim = S2I.evaluar_ventana_m1_atr(df, "RTH_FULL", atr, costo_base_pts=2.0, stop_atr=1.5, entrada_lim_atr=0.25)
    assert bool(ev_lim.loc[20250204, "llenada"]) is True
    assert abs(ev_lim.loc[20250204, "R_bruto"] - (25.0 / 30.0)) < 1e-9


def test_correr_compuertas_s2i_detecta_edge_sintetico_y_placebo():
    fechas = pd.bdate_range("2021-01-04", "2025-12-31")
    ses_desc = [int(d.strftime("%Y%m%d")) for d in fechas if holdout.a5_bloque(int(d.strftime("%Y%m%d"))) == "DESC"]
    rng = np.random.default_rng(123)
    sig_set = {s for i, s in enumerate(ses_desc) if i % 4 == 0}

    eval_por_a = {}
    sig_por_a = {}
    for a in ("ES", "NQ"):
        base_r = rng.normal(0.0, 0.35, size=len(ses_desc))
        # Señal real aporta +0.35 R en días activos
        for i, s in enumerate(ses_desc):
            if s in sig_set:
                base_r[i] += 0.35
        eval_por_a[a] = pd.DataFrame(
            {
                "R_bruto": base_r + 0.03,
                "R_1x": base_r,
                "R_2x": base_r - 0.03,
                "fric_R": 0.03,
                "mae_R": 0.4,
                "pts_bruto": base_r * 10.0,
                "llenada": True,
            },
            index=pd.Index(ses_desc, name="sesion"),
        )
        sig_por_a[a] = sig_set

    res = S2I.correr_compuertas_s2i("TEST_S2I", eval_por_a, sig_por_a, reps_placebo=100, semilla=7)
    assert res["veredicto"] == "PASA_G1_G4_DESC"
    assert res["p_placebo"] <= 0.05
    assert res["fric_med_R"] <= 0.08
    assert res["neto_2x_R_op"] > 0.0
