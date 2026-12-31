#!/usr/bin/env python3
"""Correlación local y evaluación prop (DESC A5) para APERTURA_ROBOT_nico66fx."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from edgelab.holdout import a5_meses  # noqa: E402
from edgelab.propfirm import cuenta as CU  # noqa: E402

HERE = Path(__file__).resolve().parent
RES_PATH = HERE / "RESULTADOS.json"
OUT_PATH = HERE / "CORRELACION_Y_PROP.json"
EST_DIR = ROOT / "docs/estrategias"


def is_desc(ymd: int) -> bool:
    y, m = int(ymd) // 10000, (int(ymd) // 100) % 100
    if ymd >= 20261001 or y < 2006:
        return False
    return a5_meses(y)[m] == "DESC"


def load_strat_daily(name: str, all_days: pd.DatetimeIndex) -> tuple[np.ndarray, np.ndarray]:
    df = pd.read_csv(EST_DIR / f"{name}.csv.gz")
    df["ymd"] = df["sesion"].astype(int)
    df = df[df["ymd"].map(is_desc)].copy()
    df["R_neto"] = df["R_bruto"].astype(float) - df["costo"].astype(float)
    df["fecha"] = pd.to_datetime(df["ymd"].astype(str), format="%Y%m%d")
    g_sum = df.groupby("fecha")["R_neto"].sum()
    g_neg = df.groupby("fecha")["R_neto"].apply(lambda s: float(np.minimum(s, 0.0).sum()))
    r = g_sum.reindex(all_days, fill_value=0.0).to_numpy(float)
    lo = np.minimum(r, g_neg.reindex(all_days, fill_value=0.0).to_numpy(float))
    return r, lo


def main() -> None:
    payload = json.loads(RES_PATH.read_text(encoding="utf-8"))
    series = payload.get("series_diarias_desc_r_net", {})
    mn_q95 = float(payload.get("max_null", {}).get("q95", 3.0))
    res = payload.get("resultados", {})

    raw_days = pd.bdate_range("2018-01-01", "2026-09-30")
    days = raw_days[np.array([is_desc(int(d.strftime("%Y%m%d"))) for d in raw_days])]
    names = ["ORB_NQ", "RUPTURA_PREVIA", "ORO_MADRUGADA", "BCE_SIGUE"]
    base_data = {nm: load_strat_daily(nm, days) for nm in names}
    r_b2 = sum(base_data[nm][0] for nm in names)
    lo_b2 = sum(base_data[nm][1] for nm in names)

    corrs: dict[str, dict] = {}
    prop_eval: dict[str, dict] = {}
    cat = CU.planes()

    for key, dmap in series.items():
        s = pd.Series({pd.Timestamp(str(d)): float(v) for d, v in dmap.items()})
        r_new = s.reindex(days, fill_value=0.0).to_numpy(float)
        lo_new = np.minimum(r_new, 0.0)
        row = {}
        for nm in names + ["PROP_B2_LIMPIA"]:
            ref = r_b2 if nm == "PROP_B2_LIMPIA" else base_data[nm][0]
            if np.std(r_new) > 0 and np.std(ref) > 0:
                c_all = float(np.corrcoef(r_new, ref)[0, 1])
            else:
                c_all = 0.0
            both = (r_new != 0) & (ref != 0)
            if int(both.sum()) >= 15 and np.std(r_new[both]) > 0 and np.std(ref[both]) > 0:
                c_both = float(np.corrcoef(r_new[both], ref[both])[0, 1])
            else:
                c_both = None
            row[nm] = {"corr_all_days": round(c_all, 3), "corr_both_active": round(c_both, 3) if c_both is not None else None, "n_both": int(both.sum())}
        corrs[key] = row

        # Only run prop stress if candidate passes strict DESC gates (or exact base reference)
        st = res.get(key, {})
        qualifies = (
            st.get("r_net", -1.0) > 0
            and st.get("t_cl_net", 0.0) > mn_q95
            and st.get("fric_r_med", 1.0) <= 0.08
        )
        if qualifies or key in ("A_NQ_FULL_PCT033_STOP_TOUCH_1", "A_NQ_FULL_PCT033_CLOSE_M5"):
            w = 0.005
            pe = {"qualifies_strict_desc": qualifies}
            for pk in ("FTMO_DOS_PASOS", "AXI_SELECT_ACCEL_100K"):
                ev_solo = CU.estres_ejecucion(r_new * w, lo_new * w, cat[pk], vol_anual=None, caminos=4000, seed=11)
                ev_b2 = CU.estres_ejecucion(r_b2 * w, lo_b2 * w, cat[pk], vol_anual=None, caminos=4000, seed=11)
                ev_comb = CU.estres_ejecucion((r_b2 + r_new) * w, (lo_b2 + lo_new) * w, cat[pk], vol_anual=None, caminos=4000, seed=11)
                pe[pk] = {
                    "solo_veredicto": ev_solo["veredicto_estres"],
                    "solo_base_neto12": ev_solo["escenarios"]["BASE_05X"]["neto12"],
                    "solo_base_p12": ev_solo["escenarios"]["BASE_05X"]["p_retiro12"],
                    "b2_base_neto12": ev_b2["escenarios"]["BASE_05X"]["neto12"],
                    "b2_plus_new_base_neto12": ev_comb["escenarios"]["BASE_05X"]["neto12"],
                    "b2_plus_new_base_p12": ev_comb["escenarios"]["BASE_05X"]["p_retiro12"],
                    "b2_plus_new_veredicto": ev_comb["veredicto_estres"],
                    "delta_neto12_vs_b2": round(ev_comb["escenarios"]["BASE_05X"]["neto12"] - ev_b2["escenarios"]["BASE_05X"]["neto12"], 1),
                }
            prop_eval[key] = pe

    out = {
        "ventana": "2018-01-01..2026-09-30 SOLO DESC A5",
        "max_null_q95": mn_q95,
        "correlaciones": corrs,
        "estres_prop": prop_eval,
    }
    OUT_PATH.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({OUT_PATH.stat().st_size:,} bytes)")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
