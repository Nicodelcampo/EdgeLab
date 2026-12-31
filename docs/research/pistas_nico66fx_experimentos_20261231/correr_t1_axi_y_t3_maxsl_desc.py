#!/usr/bin/env python3
"""Tracks 1 & 3 of nico66fx experiments (LOCAL, STRICTLY DESC A5, < 2026-10-01).

Track 1: Compare Axi Select (Incubation 20K / Acceleration 100K) vs FTMO_DOS_PASOS on clean EdgeLab DESC baskets.
Track 3: Test causal Max-SL cap (RAW NASDAQ style) on ORB_NQ and RUPTURA_PREVIA with LOYO + sign-flip placebo + estres_ejecucion.
"""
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

OUT_JSON = Path(__file__).resolve().parent / "RESULTADOS_T1_T3_LOCAL.json"
EST_DIR = ROOT / "docs/estrategias"


def is_desc_sesion(ymd: int) -> bool:
    y, m = int(ymd) // 10000, (int(ymd) // 100) % 100
    if ymd >= 20261001 or y < 2006:
        return False
    return a5_meses(y)[m] == "DESC"


def load_daily_r(name: str, all_days: pd.DatetimeIndex) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    df = pd.read_csv(EST_DIR / f"{name}.csv.gz")
    df["ymd"] = df["sesion"].astype(int)
    df = df[df["ymd"].map(is_desc_sesion)].copy()
    df["R_neto"] = df["R_bruto"].astype(float) - df["costo"].astype(float)
    df["fecha"] = pd.to_datetime(df["ymd"].astype(str), format="%Y%m%d")
    g_sum = df.groupby("fecha")["R_neto"].sum()
    g_neg = df.groupby("fecha")["R_neto"].apply(lambda s: float(np.minimum(s, 0.0).sum()))
    g_n = df.groupby("fecha")["R_neto"].count()
    r = g_sum.reindex(all_days, fill_value=0.0).to_numpy(float)
    lo = np.minimum(r, g_neg.reindex(all_days, fill_value=0.0).to_numpy(float))
    n = g_n.reindex(all_days, fill_value=0).to_numpy(float)
    return r, lo, n


def run_track1_axi_select() -> dict:
    raw_days = pd.bdate_range("2018-01-01", "2026-09-30")
    days = raw_days[np.array([is_desc_sesion(int(d.strftime("%Y%m%d"))) for d in raw_days])]
    names = [
        "ORB_NQ", "RUPTURA_PREVIA", "ORO_MADRUGADA", "BCE_SIGUE",
        "PRIMA_QQQ", "NOCHE_ARRIBA_CON_MIEDO", "PANICO", "SKEW25", "IBS_CON_MIEDO",
        "SIGUE_FED", "TESOROS_FIN_MES",
    ]
    data = {nm: load_daily_r(nm, days) for nm in names}

    def combine(keys: list[str], cap_units: float | None = None, weight: float = 0.005):
        r_sum = sum(data[k][0] for k in keys)
        lo_sum = sum(data[k][1] for k in keys)
        n_act = sum((data[k][2] > 0).astype(float) for k in keys)
        if cap_units is not None:
            sc = np.where(n_act > cap_units, cap_units / np.maximum(n_act, 1e-9), 1.0)
            r_sum = r_sum * sc
            lo_sum = lo_sum * sc
        return r_sum * weight, lo_sum * weight

    eq_keys = ["NOCHE_ARRIBA_CON_MIEDO", "PRIMA_QQQ", "PANICO", "SKEW25", "IBS_CON_MIEDO"]
    ne_keys = ["ORO_MADRUGADA", "SIGUE_FED", "TESOROS_FIN_MES"]
    r_eq, lo_eq = combine(eq_keys, cap_units=1.0, weight=0.005 * 0.70)
    r_ne, lo_ne = combine(ne_keys, cap_units=1.0, weight=0.005 * 0.60)

    baskets = {
        "PROP_B2_LIMPIA": combine(["ORB_NQ", "RUPTURA_PREVIA", "ORO_MADRUGADA", "BCE_SIGUE"], weight=0.005),
        "PROP_PROPIAS_NQ": combine(["ORB_NQ", "RUPTURA_PREVIA"], weight=0.005),
        "ORO_MADRUGADA_SOLA": combine(["ORO_MADRUGADA"], weight=0.005),
        "PRIMA_QQQ_SOLA": combine(["PRIMA_QQQ"], weight=0.005),
        "SWING_DIVERSIFICADA_LIMPIA": (r_eq + r_ne, lo_eq + lo_ne),
    }

    cat = CU.planes()
    planes_cmp = ("FTMO_DOS_PASOS", "AXI_SELECT_INCUBATION_20K", "AXI_SELECT_ACCEL_100K")
    out = {}
    for bname, (r, lo) in baskets.items():
        row = {"sharpe_1x": round(float(r.mean() / r.std(ddof=1) * np.sqrt(252)), 3)}
        for pk in planes_cmp:
            ev = CU.estres_ejecucion(r, lo, cat[pk], vol_anual=None, caminos=4000, seed=11)
            row[pk] = {
                "veredicto_estres": ev["veredicto_estres"],
                "factor_2x": ev["factor_tamano_seguro_x2"],
                "base_05x": ev["escenarios"]["BASE_05X"],
                "slip_x2": ev["escenarios"]["SLIP_NOTICIA_X2"],
                "slip_lat": ev["escenarios"]["SLIP_Y_LATENCIA"],
            }
        out[bname] = row
    return out


def eval_maxsl_strategy(name: str) -> dict:
    df = pd.read_csv(EST_DIR / f"{name}.csv.gz")
    df["ymd"] = df["sesion"].astype(int)
    df = df[df["ymd"].map(is_desc_sesion)].sort_values(["ymd", "entra_ny"]).reset_index(drop=True)
    df["year"] = df["ymd"] // 10000
    df["R_neto"] = df["R_bruto"].astype(float) - df["costo"].astype(float)
    assert "R_puntos" in df.columns, f"Missing ex-ante R_puntos in {name}"
    assert df["R_puntos"].dtype != bool, f"R_puntos must not be boolean in {name}"
    df["stop_dist"] = df["R_puntos"].astype(float)
    assert (df["stop_dist"] > 0).all(), f"Non-positive R_puntos in {name}"
    df["U"] = df["U"].astype(float)
    # Strictly causal rolling 60-trade median ex-ante stop distance (shift 1)
    df["stop_med60"] = df["stop_dist"].shift(1).rolling(60, min_periods=20).median()
    df["stop_ratio"] = df["stop_dist"] / df["stop_med60"]
    df["stop_over_u"] = df["stop_dist"] / df["U"]
    df = df.dropna(subset=["stop_ratio", "stop_over_u"]).reset_index(drop=True)

    ks = (1.25, 1.50, 1.75, 2.00)
    years = sorted(df["year"].unique())

    def stats_sub(sub: pd.DataFrame) -> dict:
        if len(sub) < 5:
            return {"n": len(sub)}
        r = sub["R_neto"].to_numpy()
        sd = float(np.std(r, ddof=1))
        t_val = float(np.mean(r) / (sd / np.sqrt(len(r)))) if sd > 0 else 0.0
        # Annualized Sharpe approximation using trades/year in DESC
        ops_yr = len(r) / max(1.0, len(years) * 7.0 / 12.0)
        sh = float(np.mean(r) / sd * np.sqrt(ops_yr)) if sd > 0 else 0.0
        return {
            "n": int(len(r)),
            "keep_pct": round(100.0 * len(r) / len(df), 1),
            "r_neto_mean": round(float(np.mean(r)), 4),
            "r_suma": round(float(np.sum(r)), 2),
            "t_stat": round(t_val, 3),
            "sharpe_est": round(sh, 3),
            "worst_r": round(float(np.min(r)), 3),
        }

    # Unconditional summary per cap on stop_ratio
    por_k_ratio = {f"k={k}": stats_sub(df[df["stop_ratio"] <= k]) for k in ks}
    por_k_ratio["RAW"] = stats_sub(df)
    por_k_u = {f"u_k={q}": stats_sub(df[df["stop_over_u"] <= float(df["stop_over_u"].shift(1).rolling(60, min_periods=20).quantile(q).fillna(99.0).iloc[-1])]) for q in (0.75, 0.85, 0.90)}

    # Leave-one-year-out (LOYO) selection on stop_ratio by Sharpe (never peeks at held-out year!)
    loyo_trades = []
    chosen_ks = {}
    for y in years:
        tr = df[df["year"] != y]
        va = df[df["year"] == y]
        best_k, best_sh = None, -1e9
        for k in (None,) + ks:
            sub = tr if k is None else tr[tr["stop_ratio"] <= k]
            if len(sub) < 50:
                continue
            r = sub["R_neto"].to_numpy()
            sh = float(np.mean(r) / np.std(r, ddof=1) * np.sqrt(len(r))) if np.std(r, ddof=1) > 0 else -1e9
            if sh > best_sh:
                best_sh, best_k = sh, k
        chosen_ks[str(y)] = "RAW" if best_k is None else f"k={best_k}"
        loyo_trades.append(va if best_k is None else va[va["stop_ratio"] <= best_k])
    loyo_df = pd.concat(loyo_trades, ignore_index=True)

    # Sign-flip placebo: does capping beat RAW on randomly flipped signs? (Should be ~0 difference)
    rng = np.random.default_rng(42)
    r_all = df["R_neto"].to_numpy()
    obs_diff = {}
    p_placebo = {}
    for k in ks:
        mask = (df["stop_ratio"] <= k).to_numpy()
        if mask.sum() < 20 or mask.sum() == len(mask):
            continue
        obs = float(r_all[mask].mean() - r_all.mean())
        obs_diff[f"k={k}"] = round(obs, 4)
        cnt = 0
        for _ in range(2000):
            fl = r_all * rng.choice([-1.0, 1.0], size=len(r_all))
            if float(fl[mask].mean() - fl.mean()) >= obs:
                cnt += 1
        p_placebo[f"k={k}"] = round((1 + cnt) / 2001, 4)

    # Compare estres_ejecucion (FTMO_DOS_PASOS, 1R=0.5%) RAW vs best cap k=1.50 & LOYO
    raw_days = pd.bdate_range(f"{years[0]}-01-01", "2026-09-30")
    days = raw_days[np.array([is_desc_sesion(int(d.strftime("%Y%m%d"))) for d in raw_days])]
    plan = CU.planes()["FTMO_DOS_PASOS"]
    estres_cmp = {}
    for tag, sub in (("RAW", df), ("k=1.50", df[df["stop_ratio"] <= 1.50]), ("LOYO", loyo_df)):
        s_f = pd.to_datetime(sub["ymd"].astype(str), format="%Y%m%d")
        g_s = sub.assign(fecha=s_f).groupby("fecha")["R_neto"].sum().reindex(days, fill_value=0.0).to_numpy() * 0.005
        g_n = sub.assign(fecha=s_f).groupby("fecha")["R_neto"].apply(lambda s: float(np.minimum(s, 0.0).sum())).reindex(days, fill_value=0.0).to_numpy() * 0.005
        lo = np.minimum(g_s, g_n)
        ev = CU.estres_ejecucion(g_s, lo, plan, caminos=3000, seed=11)
        estres_cmp[tag] = {
            "veredicto_estres": ev["veredicto_estres"],
            "base_neto12": ev["escenarios"]["BASE_05X"]["neto12"],
            "slip_x2_neto12": ev["escenarios"]["SLIP_NOTICIA_X2"]["neto12"],
            "p_retiro12_base": ev["escenarios"]["BASE_05X"]["p_retiro12"],
            "p_retiro12_x2": ev["escenarios"]["SLIP_NOTICIA_X2"]["p_retiro12"],
        }

    return {
        "n_total_desc": len(df),
        "por_k_stop_ratio": por_k_ratio,
        "por_q_stop_over_u": por_k_u,
        "loyo_chosen_ks": chosen_ks,
        "loyo_oos_stats": stats_sub(loyo_df),
        "raw_vs_cap_diff_r": obs_diff,
        "placebo_p_diff": p_placebo,
        "estres_vivo_ftmo": estres_cmp,
    }


def main() -> None:
    print("=== TRACK 1: AXI SELECT vs FTMO ===", flush=True)
    t1 = run_track1_axi_select()
    for bk, bv in t1.items():
        print(f"  {bk} (Sh={bv['sharpe_1x']}):")
        for pk in ("FTMO_DOS_PASOS", "AXI_SELECT_INCUBATION_20K", "AXI_SELECT_ACCEL_100K"):
            b = bv[pk]["base_05x"]
            x2 = bv[pk]["slip_x2"]
            print(f"    {pk:26} BASE_n12={b['neto12']:>6} (P12={b['p_retiro12']:.2f}) | X2_n12={x2['neto12']:>6} (evals24={x2['evals24']:.2f}) | {bv[pk]['veredicto_estres']}")

    print("\n=== TRACK 3: RAW NASDAQ MAX-SL CAP (LOYO + PLACEBO) ===", flush=True)
    t3 = {nm: eval_maxsl_strategy(nm) for nm in ("ORB_NQ", "RUPTURA_PREVIA")}
    for nm, tv in t3.items():
        print(f"  {nm} (n={tv['n_total_desc']}): RAW mean={tv['por_k_stop_ratio']['RAW']['r_neto_mean']} Sh={tv['por_k_stop_ratio']['RAW']['sharpe_est']} | LOYO mean={tv['loyo_oos_stats']['r_neto_mean']} Sh={tv['loyo_oos_stats']['sharpe_est']} (keep={tv['loyo_oos_stats']['keep_pct']}%)")
        print(f"    diff_r={tv['raw_vs_cap_diff_r']} | p_placebo={tv['placebo_p_diff']}")
        print(f"    estres_ftmo={tv['estres_vivo_ftmo']}")

    out = {
        "generado_utc": pd.Timestamp.now("UTC").isoformat(),
        "particion": "SOLO DESC A5 (< 2026-10-01); CERO REP, CERO HOLDOUT",
        "track_1_axi_select_vs_ftmo": t1,
        "track_3_raw_nasdaq_max_sl_cap": t3,
    }
    OUT_JSON.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[OK] Saved {OUT_JSON}", flush=True)


if __name__ == "__main__":
    main()
