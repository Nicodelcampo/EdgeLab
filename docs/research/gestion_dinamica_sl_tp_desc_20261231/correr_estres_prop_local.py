#!/usr/bin/env python3
"""Local prop stress (--estres-vivo) comparison for PROP_B2_LIMPIA: Base vs dynamic SL<->TP overlays."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.propfirm import cuenta as CU  # noqa: E402

HERE = Path(__file__).resolve().parent
SER_FP = HERE / "PROP_B2_SERIES.json"
OUT_FP = HERE / "ESTRES_PROP_B2.json"


def main() -> None:
    data = json.loads(SER_FP.read_text(encoding="utf-8"))
    ymds = [int(y) for y in data["ymds"]]
    assert all(a5_bloque(y) == "DESC" and y < 20261001 for y in ymds), "Non-DESC date found!"
    dates = pd.to_datetime([str(y) for y in ymds], format="%Y%m%d")
    raw_days = pd.bdate_range(dates.min(), min(dates.max(), pd.Timestamp("2026-09-30")))
    days = raw_days[np.array([a5_bloque(int(d.strftime("%Y%m%d"))) == "DESC" for d in raw_days])]

    cat = CU.planes()
    planes = ("FTMO_DOS_PASOS", "AXI_SELECT_ACCEL_100K")
    keys = [
        "ov_BASE_NATIVE_SL1",
        "ov_RESCUE_TP0_MAE50",
        "ov_RESCUE_TP0_MAE70",
        "ov_RESCUE_TP0_TRED40",
        "ov_RESCUE_TP0_HV50",
        "ov_RATCHET_BE_MFE075",
        "ov_RATCHET_BE_MFE100",
        "ov_RATCHET_BE_TGRN40",
        "ov_RATCHET_BE_HVF50",
        "ov_DUAL_RESCUE0_BE100",
        "tp2_BASE",
        "tp2_P_SL2TP_SHRINK_LIN_05",
        "tp2_P_SL2TP_BE_50",
        "tp2_P_TP2SL_TIGHT_LIN_05",
        "tp2_P_TP2SL_BE_50",
        "tp2_P_DUAL_SHRINK05_TIGHT05",
        "tp2_T_TP_DECAY_05",
        "tp2_T_RED_TP_SHRINK",
        "tp2_T_DUAL_ASYM",
        "tp2_V_ADV_TP_SHRINK_NORM",
        "tp2_V_DUAL_NORM",
    ]
    out: dict = {"n_desc_days": int(len(days)), "planes": {}}
    for pk in planes:
        plan = cat[pk]
        out["planes"][pk] = {}
        print(f"\n=== {pk} (PROP_B2_LIMPIA, 1R=0.5%, {len(days)} DESC days) ===", flush=True)
        for k in keys:
            if k not in data["sum"]:
                continue
            s_sum = pd.Series(data["sum"][k], index=dates).reindex(days, fill_value=0.0).to_numpy(float) * 0.005
            s_neg = pd.Series(data["neg"][k], index=dates).reindex(days, fill_value=0.0).to_numpy(float) * 0.005
            lo = np.minimum(s_sum, s_neg)
            sh = float(s_sum.mean() / s_sum.std(ddof=1) * np.sqrt(252)) if s_sum.std(ddof=1) > 0 else 0.0
            ev = CU.estres_ejecucion(s_sum, lo, plan, vol_anual=None, caminos=4000, seed=11)
            b = ev["escenarios"]["BASE_05X"]
            x2 = ev["escenarios"]["SLIP_NOTICIA_X2"]
            sl = ev["escenarios"]["SLIP_Y_LATENCIA"]
            out["planes"][pk][k] = {
                "sharpe_1x": round(sh, 3),
                "veredicto_estres": ev["veredicto_estres"],
                "base_neto12": b["neto12"],
                "base_p12": b["p_retiro12"],
                "x2_neto12": x2["neto12"],
                "x2_evals24": x2["evals24"],
                "sl_neto12": sl["neto12"],
            }
            print(f"  {k:28} Sh={sh:+.3f} | BASE={b['neto12']:>6} (P12={b['p_retiro12']:.2f}) | X2={x2['neto12']:>6} | SL={sl['neto12']:>6} | {ev['veredicto_estres']}", flush=True)

    OUT_FP.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[OK] Saved {OUT_FP}", flush=True)


if __name__ == "__main__":
    main()
