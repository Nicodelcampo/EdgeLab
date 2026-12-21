"""Tests sintéticos de `edgelab.research.macro_intradia_limpia7p`."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab import holdout  # noqa: E402
from edgelab.research import macro_intradia_limpia7p as L7  # noqa: E402


def test_stop_conservador_barra_m1():
    df = pd.DataFrame(
        {
            "sesion": [20250203] * 6,
            "ses_min": [9 * 60 + 30 + i for i in range(6)],
            "open": [1000.0] * 6,
            "high": [1002.0] * 6,
            # En barra 2 cae 35 pts -> con mult=5.0 son $175 adversos (>= $150 - $5 = $145) -> stop!
            "low": [999.0, 998.0, 965.0, 999.0, 1000.0, 1000.0],
            "close": [1001.0, 1001.0, 990.0, 1005.0, 1010.0, 1012.0],
        }
    )
    p1, p2 = L7.simular_todas_sesiones_pata(df, "RTH_OPEN", costo_base_pts=1.0, valor_punto_usd=5.0, stop_usd=150.0)
    assert p1.loc[20250203] == -150.0
    assert p2.loc[20250203] == -150.0

    # Caso sin stop: valida aritmética exacta 1× y 2× costo
    df_ok = df.copy()
    df_ok["low"] = [999.0] * 6
    p1_ok, p2_ok = L7.simular_todas_sesiones_pata(df_ok, "RTH_OPEN", costo_base_pts=1.0, valor_punto_usd=5.0, stop_usd=150.0)
    assert p1_ok.loc[20250203] == (1012.0 - 1000.0) * 5.0 - 5.0
    assert p2_ok.loc[20250203] == (1012.0 - 1000.0) * 5.0 - 10.0


def test_evaluar_bloques_aisla_desc_rep_sin_embargo_holdout():
    fechas = pd.bdate_range("2022-01-03", "2026-09-30")
    ses_all = [int(d.strftime("%Y%m%d")) for d in fechas]
    ses_desc = [s for s in ses_all if holdout.a5_bloque(s) == "DESC"]
    ses_rep = [s for s in ses_all if holdout.a5_bloque(s) == "REP"]
    rng = np.random.default_rng(42)

    all_p1, all_p2, act_mask = {}, {}, {}
    for leg_id in ("L1", "L2"):
        vals = rng.normal(5.0, 40.0, size=len(ses_all))
        s1 = pd.Series(vals, index=ses_all)
        # Veneno en HOLDOUT/EMBARGO
        for s in ses_all:
            b = holdout.a5_bloque(s)
            if b in ("HOLDOUT", "EMBARGO"):
                s1.loc[s] = 1e9
        all_p1[leg_id] = s1
        all_p2[leg_id] = s1 - 5.0
        act_mask[leg_id] = {s: (i % 5 == 0) for i, s in enumerate(ses_all)}

    ev = L7.evaluar_bloques_desde_patas(
        {"DESC": ses_desc, "REP": ses_rep},
        all_p1,
        all_p2,
        act_mask,
        stop_usd=150.0,
        reps_placebo=30,
        semilla=7,
    )
    assert set(ev["bloques"].keys()) == {"DESC", "REP"}
    assert abs(ev["bloques"]["DESC"]["neto_usd_sum"]) < 1e6
    assert abs(ev["bloques"]["REP"]["neto_usd_sum"]) < 1e6
    assert 0.0 < ev["bloques"]["REP"]["p_placebo"] <= 1.0
    for bname, df_s in ev["series"].items():
        assert all(holdout.a5_bloque(int(d.strftime("%Y%m%d"))) == bname for d in df_s.index)
