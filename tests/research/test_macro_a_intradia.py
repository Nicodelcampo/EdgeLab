"""Tests unitarios de `edgelab.research.macro_a_intradia` (datos sintéticos)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab import holdout  # noqa: E402
from edgelab.research import macro_a_intradia as MI  # noqa: E402


def test_asignar_sesion_cme_y_recorte():
    # Domingo 18:05 ET (2025-01-05) -> sesión lunes 20250106
    # Lunes 10:00 ET (2025-01-06) -> sesión lunes 20250106
    # Lunes 17:10 ET (2025-01-06) -> excluido por pausa/flat < 16:40 ET
    idx = pd.DatetimeIndex(
        [
            "2025-01-05 18:05",
            "2025-01-05 18:10",
            "2025-01-06 09:30",
            "2025-01-06 10:00",
            "2025-01-06 15:55",
            "2025-01-06 17:10",
        ],
        tz="America/New_York",
    )
    df = pd.DataFrame(
        {
            "open": [100.0, 101.0, 102.0, 103.0, 104.0, 999.0],
            "high": [101.0, 102.0, 104.0, 105.0, 106.0, 999.0],
            "low": [99.0, 100.0, 101.0, 102.0, 103.0, 999.0],
            "close": [101.0, 102.0, 103.0, 104.0, 105.0, 999.0],
        },
        index=idx,
    )
    out = MI.recortar_sesion_ventana(df, ventanas={"GLOBEX_NIGHT": ("18:05", "03:00"), "RTH_FULL": ("09:30", "15:55")})
    assert set(out["sesion"]) == {20250106}
    gn = out[out["ventana"] == "GLOBEX_NIGHT"].iloc[0]
    rth = out[out["ventana"] == "RTH_FULL"].iloc[0]
    assert gn["open_px"] == 100.0 and gn["close_px"] == 102.0 and gn["n_bars"] == 2
    assert rth["open_px"] == 102.0 and rth["close_px"] == 105.0 and rth["n_bars"] == 3


def test_evaluar_descomposicion_filtra_solo_desc_y_detecta_edge():
    # Construir fechas reales en 2022–2024 mezclando DESC y REP para verificar exclusión estricta
    fechas = pd.bdate_range("2022-01-03", "2024-12-31")
    ses_all = np.array([int(d.strftime("%Y%m%d")) for d in fechas], dtype=np.int64)
    desc_mask = np.array([holdout.a5_bloque(int(s)) == "DESC" for s in ses_all])
    rep_mask = np.array([holdout.a5_bloque(int(s)) == "REP" for s in ses_all])
    assert desc_mask.any() and rep_mask.any()

    senales = pd.Series(0.0, index=ses_all)
    # Plantar señal positiva sólo cada 3er día en DESC; en REP poner -999 para probar que nunca se lee
    senales.iloc[::3] = 1.0
    op = np.full(len(ses_all), 5000.0)
    cl = np.where(senales.to_numpy() == 1.0, 5015.0, 5000.0)
    cl = np.where(rep_mask, 1.0, cl)  # veneno en REP: si se leyera, destruiría la media
    lo = np.where(senales.to_numpy() == 1.0, 4990.0, 4998.0)
    hi = np.full(len(ses_all), 5020.0)

    rv = pd.DataFrame(
        {
            "sesion": ses_all,
            "ventana": "RTH_FULL",
            "open_px": op,
            "close_px": cl,
            "high_px": hi,
            "low_px": lo,
            "n_bars": 100,
        }
    )
    res = MI.evaluar_descomposicion(rv, senales, costo_base_pts=0.5, costo_adv_pts=1.0, valor_punto_usd=5.0, reps_placebo=200)
    w = res["ventanas"]["RTH_FULL"]
    assert w["bruto_pb"] > 29.0
    assert w["neto_pb"] > 28.0
    assert w["p_placebo"] <= 0.02
    assert w["mae_max_usd"] == (10.0 + 0.5) * 5.0


def test_evaluar_canasta_prop_detecta_quiebra_mae_intradia():
    idx = pd.RangeIndex(100)
    # Cierre diario siempre positivo (+$300/día >= min_dia_usd de 50K y 150K), pero MAE intradía = $2,500 > piso EOD $2,000 de 50K
    pnl = pd.DataFrame({"PATA_A": np.full(len(idx), 300.0)}, index=idx)
    mae = pd.Series(np.full(len(idx), 2500.0), index=idx)
    res = MI.evaluar_canasta_prop_intradia(pnl, mae, reps=100, bloque=5, max_dias=50, semilla=7)
    r50 = res["planes"]["LUCID_FLEX_50K"]["completa"]
    assert r50["p_quiebra_mae_intradia"] == 1.0
    assert r50["p_pasa_eval"] == 0.0
    # En 150K (piso EOD $4,500, objetivo $9,000 -> alcanzado en 30 días) sobrevive sin quiebra
    r150 = res["planes"]["LUCID_FLEX_150K"]["completa"]
    assert r150["p_quiebra_mae_intradia"] == 0.0
    assert r150["p_pasa_eval"] == 1.0
