#!/usr/bin/env python3
"""Auditoría cuantitativa de brecha backtest→vivo sobre carteras limpias (SÓLO DESC A5).

Usa exclusivamente `docs/estrategias/*.csv.gz` filtradas a `a5_meses(anio)[mes] == "DESC"` (< 2026-10-01).
CERO REP, CERO HOLDOUT, CERO HOLDOUT_SELLADO.
Excluye explícitamente `YEN_PAGO` (NO_REPETIR) y `METALES_03` (-0,013 R afuera).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from edgelab.propfirm import cuenta as CU  # noqa: E402
from edgelab.holdout import a5_meses  # noqa: E402

OUT_JSON = Path(__file__).resolve().parent / "RESULTADOS.json"
EST_DIR = ROOT / "docs/estrategias"


def is_desc_sesion(ymd: int) -> bool:
    y, m = int(ymd) // 10000, (int(ymd) // 100) % 100
    if ymd >= 20261001 or y < 2006:
        return False
    return a5_meses(y)[m] == "DESC"


def load_daily_r(name: str, all_days: pd.DatetimeIndex) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Devuelve (r_neto_dia, lo_proxy_dia, n_ops_dia) en unidades R por día hábil (DESC A5)."""
    df = pd.read_csv(EST_DIR / f"{name}.csv.gz")
    df["ymd"] = df["sesion"].astype(int)
    df = df[df["ymd"].map(is_desc_sesion)].copy()
    df["R_neto"] = df["R_bruto"].astype(float) - df["costo"].astype(float)
    df["fecha"] = pd.to_datetime(df["ymd"].astype(str), format="%Y%m%d")
    g_sum = df.groupby("fecha")["R_neto"].sum()
    g_neg = df.groupby("fecha")["R_neto"].apply(lambda s: float(np.minimum(s, 0.0).sum()))
    g_n = df.groupby("fecha")["R_neto"].count()
    r = g_sum.reindex(all_days, fill_value=0.0).to_numpy(float)
    # Proxy conservador de mínimo intradía: suma de las operaciones negativas del día (si se tocaron stops antes de un rebote)
    lo = np.minimum(r, g_neg.reindex(all_days, fill_value=0.0).to_numpy(float))
    n = g_n.reindex(all_days, fill_value=0).to_numpy(float)
    return r, lo, n


def main() -> None:
    # Construir calendario común de días DESC desde 2018-01-01 hasta 2026-09-30 (misma base temporal para comparar carteras)
    raw_days = pd.bdate_range("2018-01-01", "2026-09-30")
    desc_mask = [is_desc_sesion(int(d.strftime("%Y%m%d"))) for d in raw_days]
    days = raw_days[np.array(desc_mask)]
    n_desc_months = len({(d.year, d.month) for d in days})

    names = [
        "ORB_NQ", "RUPTURA_PREVIA", "ORO_MADRUGADA", "BCE_SIGUE",
        "PRIMA_QQQ", "NOCHE_ARRIBA_CON_MIEDO", "NOCHE_ARRIBA",
        "PANICO", "SKEW25", "IBS_CON_MIEDO", "SIGUE_FED", "TESOROS_FIN_MES",
    ]
    data = {nm: load_daily_r(nm, days) for nm in names}
    resumen_patas = {}
    for nm, (r, lo, cnt) in data.items():
        act = cnt > 0
        ops_tot = int(cnt.sum())
        resumen_patas[nm] = {
            "ops_desc_2018_2026": ops_tot,
            "dias_activos": int(act.sum()),
            "ops_mes": round(ops_tot / n_desc_months, 2),
            "r_neto_medio_dia_op": round(float(r[act].mean()), 4) if act.any() else 0.0,
            "r_suma": round(float(r.sum()), 2),
        }

    cat = CU.planes()
    prop_planes = [k for k in ("FTMO_DOS_PASOS", "FTMO_UN_PASO") if k in cat]
    if not prop_planes:
        prop_planes = [list(cat.keys())[0]]
    plan_key = prop_planes[0]
    plan = cat[plan_key]

    # 1R = 0,5% del saldo (conservador) para evaluar el impacto real de un choque 2x de noticia en stop
    RISK_PROP = 0.005

    def combine(keys: list[str], cap_units: float | None = None, weight: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
        r_sum = sum(data[k][0] for k in keys)
        lo_sum = sum(data[k][1] for k in keys)
        n_act = sum((data[k][2] > 0).astype(float) for k in keys)
        if cap_units is not None:
            scale = np.where(n_act > cap_units, cap_units / np.maximum(n_act, 1e-9), 1.0)
            r_sum = r_sum * scale
            lo_sum = lo_sum * scale
        return r_sum * weight, lo_sum * weight

    prop_results = {}
    for label, keys in (
        ("PROP_PROPIAS_NQ", ["ORB_NQ", "RUPTURA_PREVIA"]),
        ("PROP_B2_LIMPIA", ["ORB_NQ", "RUPTURA_PREVIA", "ORO_MADRUGADA", "BCE_SIGUE"]),
        ("ORO_MADRUGADA_SOLA", ["ORO_MADRUGADA"]),
        ("PRIMA_QQQ_SOLA", ["PRIMA_QQQ"]),
    ):
        r, lo = combine(keys, cap_units=None, weight=RISK_PROP)
        ev = CU.estres_ejecucion(r, lo, plan, vol_anual=None, caminos=4000, seed=11)
        prop_results[label] = {
            "plan": plan_key,
            "riesgo_1R_pct": RISK_PROP,
            "ops_mes_total": round(sum(resumen_patas[k]["ops_mes"] for k in keys), 2),
            "dias_activos_pct": round(100.0 * float((r != 0).mean()), 1),
            "sharpe_1x": round(float(r.mean() / r.std(ddof=1) * np.sqrt(252)), 3) if r.std(ddof=1) > 0 else 0.0,
            **ev,
        }

    # Capital propio $100K swing:
    # 1) Comparación pedagógica con 1,5% por pata-índice (sin ajustar por los 4 índices simultáneos -> muestra sobre-apalancamiento)
    # 2) Comparación REAL dimensionada a vol objetivo 10% anual (usando vol_anual=0.10 en estres_capital_propio)
    RISK_SWING = 0.015
    eq_keys = ["NOCHE_ARRIBA_CON_MIEDO", "PRIMA_QQQ", "PANICO", "SKEW25", "IBS_CON_MIEDO"]
    non_eq_keys = ["ORO_MADRUGADA", "SIGUE_FED", "TESOROS_FIN_MES"]

    r_apil, lo_apil = combine(eq_keys, cap_units=None, weight=RISK_SWING)
    r_tope, lo_tope = combine(eq_keys, cap_units=1.0, weight=RISK_SWING)
    r_div_eq, lo_div_eq = combine(eq_keys, cap_units=1.0, weight=RISK_SWING * 0.70)
    r_div_ne, lo_div_ne = combine(non_eq_keys, cap_units=1.0, weight=RISK_SWING * 0.60)
    r_div = r_div_eq + r_div_ne
    lo_div = lo_div_eq + lo_div_ne

    swing_results = {}
    for label, (r, lo), v_tgt, desc_txt in (
        ("SWING_100K_EQUITY_APILADA_15PCT_SIN_TOPE", (r_apil, lo_apil), None, "5 patas × 4 índices sin techo ni escalado de vol (expone sobre-apalancamiento)"),
        ("SWING_100K_EQUITY_TOPE_1X_VOL10", (r_tope, lo_tope), 0.10, "Mismas 5 patas con tope diario 1,0x factor y escaladas a vol 10% anual"),
        ("SWING_100K_DIVERSIFICADA_LIMPIA_VOL10", (r_div, lo_div), 0.10, "Equity tope 1x (0,70x) + ORO_MADRUGADA/SIGUE_FED/TESOROS_FIN_MES (0,60x) a vol 10% anual"),
        ("SWING_100K_DIVERSIFICADA_LIMPIA_VOL08", (r_div, lo_div), 0.08, "Misma cartera diversificada limpia a vol conservadora 8% anual"),
    ):
        es = CU.estres_capital_propio(r, lo, capital=100_000.0, vol_anual=v_tgt, caminos=4000, shock_cisne_pct=0.15, seed=11)
        vol_ef = (v_tgt * 100.0) if v_tgt is not None else float(r.std(ddof=1) * np.sqrt(252) * 100.0)
        swing_results[label] = {
            "descripcion": desc_txt,
            "vol_anual_pct": round(vol_ef, 2),
            "sharpe_1x": round(float(r.mean() / r.std(ddof=1) * np.sqrt(252)), 3) if r.std(ddof=1) > 0 else 0.0,
            **es,
        }

    out = {
        "generado_utc": pd.Timestamp.utcnow().isoformat(),
        "particion": "SOLO DESC A5 (2018-01-01..2026-09-30, < 2026-10-01); CERO REP, CERO HOLDOUT",
        "dias_desc": len(days),
        "meses_desc": n_desc_months,
        "excluidas_por_auditoria": ["YEN_PAGO (NO_REPETIR, F-YEN-PAGO-HOLDOUT-CASI-NADA)", "METALES_03 (-0,013 R afuera)"],
        "planes_prop_disponibles": list(cat.keys()),
        "resumen_patas_desc_2018_2026": resumen_patas,
        "estres_vivo_prop": prop_results,
        "estres_capital_propio_100k": swing_results,
    }
    OUT_JSON.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] Saved {OUT_JSON}")
    print("\n=== ESTRES VIVO PROP ===")
    for k, v in prop_results.items():
        s2 = v["escenarios"]["SLIP_NOTICIA_X2"]
        b = v["escenarios"]["BASE_05X"]
        print(f"  {k}: {v['veredicto_estres']} | ops/m={v['ops_mes_total']} | Sh={v['sharpe_1x']} | BASE_neto12={b['neto12']} -> X2_neto12={s2['neto12']} | factor_2x={v['factor_tamano_seguro_x2']} | DLL={v['dll_broker_sugerido']}")
    print("\n=== ESTRES CAPITAL PROPIO $100K ===")
    for k, v in swing_results.items():
        b = v["escenarios"]["BASE_05X"]
        g = v["escenarios"]["GAP_OVER_X25"]
        c = v["escenarios"]["CISNE_NEGRO_UNICO"]
        print(f"  {k}: {v['veredicto_propio']} | vol={v['vol_anual_pct']}% | Sh={v['sharpe_1x']} | DD95_base={b['max_dd_p95_pct']:.3f} -> DD95_gap={g['max_dd_p95_pct']:.3f} | cisne_DD_med={c['max_dd_mediano_pct']:.3f} | factor_dd20={v['factor_tamano_max_dd20']}")


if __name__ == "__main__":
    main()
