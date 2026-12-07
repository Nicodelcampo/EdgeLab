#!/usr/bin/env python3
"""Censo Unificado Swing + Intradia y Evaluador de Cuentas Prop (FTMO Swing + Lucid).

Gobernanza:
  - Solo diagnostico operativo sobre series congeladas en DESC+REP (<= 2026-09-30).
  - CERO pruebas estadisticas nuevas (no toca TRIAL_REGISTRY_GLOBAL.jsonl).
  - CERO lecturas de HOLDOUT A5 ni de TERMINAL >= 2026-10-01.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import cartera_lucid as CL  # noqa: E402
import cartera_operativa_20261127 as CO  # noqa: E402
from edgelab.holdout import a5_bloque, exigir_sin_holdout_no_abierto  # noqa: E402
from edgelab.research import sqx_catalogo as Q  # noqa: E402
from m1_largo import cargar as cargar_m1  # noqa: E402

OUT = ROOT / "docs/research/censo_prop_swing_intradia_20261206"
CUTOFF_STR = "2026-09-30"

BELIEFS_BASE = {
    "Carril2_Sell16": 0.50,
    "Global_VolComp_M1DK": 0.45,
    "MVC1_CTA_NonEq": 0.30,
    "RP5_NonEq_Trend": 0.35,
    "MRV3_PreFOMC": 0.25,
    "CME_Div10": 0.40,
}


def _filtrar_desc_rep(s: pd.Series, name: str) -> pd.Series:
    idx = pd.to_datetime(s.index).tz_localize(None).normalize()
    out = pd.Series(pd.to_numeric(s.values, errors="coerce"), index=idx, name=name).dropna()
    out = out.loc[out.index <= pd.Timestamp(CUTOFF_STR)]
    blq = [a5_bloque(int(d.strftime("%Y%m%d"))) for d in out.index]
    keep = [b in ("DESC", "REP") for b in blq]
    out = out.loc[keep]
    if len(out):
        exigir_sin_holdout_no_abierto(out.index.strftime("%Y%m%d").astype(int).tolist(), f"CENSO_SWING_{name}")
    return out


def _construir_carril2_mtm_local() -> tuple[pd.Series, pd.Series]:
    """Reconstruye MTM diario y minimo intradia de Carril2_Sell16 leyendo data/m1nt8 local."""
    pesos = json.loads((ROOT / "docs/research/canasta_amplia_20261127/PESOS_CARRIL2_SELLADA.json").read_text(encoding="utf-8"))
    canon = pd.read_csv(ROOT / "docs/research/canasta_amplia_20261127/SERIE_CANONICA_CARRIL2.csv.gz", index_col=0, parse_dates=True)
    ops = pd.read_csv(ROOT / "docs/research/confianza_sin_forward_20261127/OPS_H3_PLACEBO.csv.gz")

    reg = ops[(ops["tipo"] == "regla") & (ops["serie"].isin(pesos.keys()))].copy()
    exigir_sin_holdout_no_abierto(reg["fecha"].astype(int).tolist() + reg["fecha_sal"].astype(int).tolist(), "CARRIL2_A5")
    reg["inst"] = reg["serie"].str.split("_").str[-1]
    reg["w"] = reg["serie"].map(pesos).astype(float)

    bars_map: dict[str, dict] = {}
    all_fechas: set[int] = set()
    m1_dir = str(ROOT / "data/m1nt8")
    for inst in sorted(reg["inst"].unique()):
        D = cargar_m1(inst, m1_dir)
        B = Q.barras_desde_m1(D, "D1")
        B = B[B["fecha"] <= 20260930].copy()
        f_arr = B["fecha"].to_numpy(np.int64)
        bars_map[inst] = {
            "fecha": f_arr,
            "c": B["c"].to_numpy(np.float64),
            "l": B["l"].to_numpy(np.float64),
            "pos": {int(x): i for i, x in enumerate(f_arr)},
        }
        all_fechas.update(int(x) for x in f_arr)

    cal_int = np.array(sorted(all_fechas), dtype=np.int64)
    cal_idx = pd.to_datetime(cal_int.astype(str), format="%Y%m%d")
    pos_cal = {int(f): i for i, f in enumerate(cal_int)}
    N_d = len(cal_int)
    mtm_wR = np.zeros(N_d, dtype=np.float64)
    low_wR = np.zeros(N_d, dtype=np.float64)
    realized_wR = np.zeros(N_d, dtype=np.float64)

    for row in reg.itertuples(index=False):
        rg = abs(float(row.entrada) - float(row.stop0))
        if rg <= 0:
            continue
        bm = bars_map[row.inst]
        i0 = bm["pos"].get(int(row.fecha))
        i1 = bm["pos"].get(int(row.fecha_sal))
        if i0 is None or i1 is None or i1 < i0:
            raise ValueError(f"Fecha fuera de barras D1 para {row.inst}: {row.fecha} -> {row.fecha_sal}")
        lado, w = float(row.lado), float(row.w)
        R_tr_w = float(row.R)
        R_tr = R_tr_w / w
        fric_R = (lado * (float(row.salida_px) - float(row.entrada)) / rg) - R_tr
        realized_wR[pos_cal[int(bm["fecha"][i1])]] += R_tr_w
        v_prev = 0.0
        c_arr, l_arr, ent = bm["c"], bm["l"], float(row.entrada)
        for k in range(i0, i1 + 1):
            jk = pos_cal[int(bm["fecha"][k])]
            v_curr = R_tr if k == i1 else (lado * (c_arr[k] - ent) / rg - fric_R)
            dv = v_curr - v_prev
            d_low_raw = (lado * (l_arr[k] - ent) / rg - fric_R) if k == i0 else (lado * (l_arr[k] - c_arr[k - 1]) / rg)
            d_low = min(dv, d_low_raw)
            mtm_wR[jk] += w * dv
            low_wR[jk] += w * d_low
            v_prev = v_curr

    err_ops = float(abs(mtm_wR.sum() - realized_wR.sum()))
    err_can = float(abs(mtm_wR.sum() - float(canon["Carril2_Sell16_Canonica"].sum())))
    if err_ops > 1e-6 or err_can > 1e-3:
        raise AssertionError(f"Fallo telescopico MTM Carril2: ops={err_ops}, canon={err_can}")
    return pd.Series(mtm_wR, index=cal_idx, name="Carril2_Sell16"), pd.Series(low_wR, index=cal_idx, name="Carril2_Low")


def _cargar_series_congeladas() -> tuple[pd.DataFrame, pd.Series]:
    # 1. Carril2 MTM + Low intradia
    s_c2_raw, s_c2_low_raw = _construir_carril2_mtm_local()
    s_c2 = _filtrar_desc_rep(s_c2_raw, "Carril2_Sell16")
    s_c2_low_excess = _filtrar_desc_rep(s_c2_low_raw - s_c2_raw, "Carril2_LowExcess")
    s_c2_low_excess = s_c2_low_excess.clip(upper=0.0)

    # 2. Global_VolComp_M1DK
    gvc_df = pd.read_csv(
        ROOT / "docs/research/frentes_ortogonales_20261127/SERIES_FRENTES_ORTOGONALES_DR.csv.gz",
        index_col=0,
        parse_dates=True,
    )
    s_gvc = _filtrar_desc_rep(gvc_df["Global_VolComp_M1DK"], "Global_VolComp_M1DK")

    # 3. MVC1_CTA_NonEq
    mvc_df = pd.read_csv(
        ROOT / "docs/research/macro_cta_vrp_20261127/SERIES_DESC_REP.csv.gz",
        index_col=0,
        parse_dates=True,
    )
    s_mvc = _filtrar_desc_rep(mvc_df["MVC1_CTA_NonEq_MultiHorizon"], "MVC1_CTA_NonEq")

    # 4. RP5_NonEq_Trend y RP_Canasta_InvVol
    rp_df = pd.read_csv(
        ROOT / "docs/research/macro_risk_premia_20261127/SERIES_MACRO_RP_DR.csv.gz",
        index_col=0,
        parse_dates=True,
    )
    s_rp5 = _filtrar_desc_rep(rp_df["RP5_NonEq_MultiSpeed_Trend"], "RP5_NonEq_Trend")
    s_rpc = _filtrar_desc_rep(rp_df["RP_Canasta_InvVol"], "RP_Canasta_InvVol")

    # 5. MRV3_PreFOMC
    mrv_df = pd.read_csv(
        ROOT / "docs/research/m1_relval_eventos_20261127/SERIES_DESC_REP.csv.gz",
        index_col=0,
        parse_dates=True,
    )
    s_mrv = _filtrar_desc_rep(mrv_df["MRV3_PreFOMC_Drift_M1"], "MRV3_PreFOMC")

    # 6. CME_Div10 (2020-2026-09)
    ops_d10 = CL.cargar(CL.UNIVERSOS["DIVERSIFICADA10"])
    x_d10, _ = CL.serie(ops_d10, B=300.0, esquema="INV_VOL", desde="2020-01-01", hasta="2026-09-29", tope=40)
    s_d10 = _filtrar_desc_rep(x_d10, "CME_Div10")

    panel = pd.concat([s_c2, s_gvc, s_mvc, s_rp5, s_rpc, s_mrv, s_d10], axis=1).sort_index()
    return panel, s_c2_low_excess


def _metricas_serie(s: pd.Series) -> dict:
    y = s.dropna()
    n = len(y)
    if n < 30:
        return {"dias": n, "sharpe": 0.0, "pct_meses_pos": 0.0, "max_racha_no_pos": 0, "mdd_10vol": 0.0}
    arr = y.to_numpy(dtype=np.float64)
    mu = float(arr.mean())
    sd = max(float(arr.std(ddof=1)), 1e-12)
    sh = (mu / sd) * math.sqrt(252.0)

    # Escalado a 10% volatilidad anual
    ann_scale = 0.10 / (sd * math.sqrt(252.0))
    eq = np.cumsum(arr * ann_scale)
    pk = np.maximum.accumulate(np.r_[0.0, eq])[1:]
    mdd10 = float(np.min(eq - pk))

    mens = y.groupby(y.index.to_period("M")).sum()
    pct_m = float((mens > 0).mean() * 100.0) if len(mens) else 0.0
    racha = 0
    max_racha = 0
    for val in mens:
        if val <= 0:
            racha += 1
            max_racha = max(max_racha, racha)
        else:
            racha = 0

    return {
        "dias": int(n),
        "sharpe": round(sh, 3),
        "pct_meses_pos": round(pct_m, 1),
        "max_racha_no_pos": int(max_racha),
        "mdd_10vol_pct": round(mdd10 * 100.0, 2),
    }


def _n_eff(corr: pd.DataFrame) -> dict:
    k = corr.shape[0]
    c = corr.to_numpy(dtype=np.float64)
    w = np.full(k, 1.0 / k)
    n_eq = float(1.0 / (w @ c @ w))
    eig = np.maximum(np.linalg.eigvalsh(c), 0.0)
    s1 = float(eig.sum())
    s2 = float(np.sum(eig ** 2))
    n_eig = (s1 * s1 / s2) if s2 > 0 else 1.0
    return {"n_frentes": k, "n_eff_corr": round(n_eq, 2), "n_eff_eig": round(n_eig, 2)}


def _armar_cartera(
    df_win: pd.DataFrame,
    low_excess_c2: pd.Series,
    weights: dict[str, float],
    beliefs: dict[str, float],
    escenario_mult: float,
) -> tuple[np.ndarray, np.ndarray, dict]:
    """Arma cartera normalizada a sigma_diaria=1.0 bajo creencias vivas calibradas."""
    cols = list(weights.keys())
    sub = df_win[cols].fillna(0.0)
    idx = sub.index

    c2_sd = max(float(sub["Carril2_Sell16"].std(ddof=1)), 1e-12) if "Carril2_Sell16" in cols else 1.0
    low_exc_norm = low_excess_c2.reindex(idx).fillna(0.0).to_numpy(dtype=np.float64) / c2_sd

    y_port = np.zeros(len(sub), dtype=np.float64)
    low_exc_port = np.zeros(len(sub), dtype=np.float64)

    for col, w in weights.items():
        raw = sub[col].to_numpy(dtype=np.float64)
        sd = max(float(raw.std(ddof=1)), 1e-12)
        norm = raw / sd
        sh_tgt = beliefs[col] * escenario_mult
        cal, _ = CO.recentrar_serie(norm, sh_tgt=sh_tgt, ann=252.0, r_low=None)
        y_port += w * cal
        if col == "Carril2_Sell16":
            low_exc_port += w * low_exc_norm
        else:
            # Estres conservador para activos sin serie intradia low: +35% sobre dias negativos
            low_exc_port += w * (0.35 * np.minimum(cal, 0.0))

    sd_p = max(float(np.std(y_port, ddof=1)), 1e-12)
    y_norm = y_port / sd_p
    low_norm = np.minimum(y_norm + (low_exc_port / sd_p), np.minimum(y_norm, 0.0))
    stats = _metricas_serie(pd.Series(y_norm, index=idx))
    return y_norm, low_norm, stats


def _evaluar_en_props(y_norm: np.ndarray, low_norm: np.ndarray) -> dict:
    ftmo = {}
    for sd_usd in (750.0, 1000.0, 1250.0, 1500.0):
        y_usd = np.ascontiguousarray(y_norm * sd_usd, dtype=np.float64)
        ym_usd = np.ascontiguousarray(low_norm * sd_usd, dtype=np.float64)
        p1, p2, p_cob, ev, ev_m, p_win, q_dll, q_ml, dias = CO._mc_ftmo_100k(y_usd, ym_usd, 10000, 7)
        ftmo[f"sd_{int(sd_usd)}"] = {
            "p_p1": round(float(p1), 3),
            "p_p2": round(float(p2), 3),
            "p_cobro": round(float(p_cob), 3),
            "ev": round(float(ev), 0),
            "ev_mes": round(float(ev_m), 1),
            "p_ganar": round(float(p_win), 3),
            "q_dll": round(float(q_dll), 3),
            "q_ml": round(float(q_ml), 3),
            "dias": round(float(dias), 0),
        }

    lucid = {}
    for cta, b_list in (("50K", (300.0, 400.0)), ("150K", (600.0,))):
        lucid[cta] = {}
        for sd_usd in b_list:
            y_usd = np.ascontiguousarray(y_norm * sd_usd, dtype=np.float64)
            ym_usd = np.ascontiguousarray(low_norm * sd_usd, dtype=np.float64)
            res = CL._sim_cuenta(y_usd, float(y_usd.mean()), 5000, 7, cta, xmin=ym_usd)
            lucid[cta][f"sd_{int(sd_usd)}"] = {k: round(float(v), 3) for k, v in res.items()}

    return {"ftmo_100k": ftmo, "lucid": lucid}


def main() -> int:
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    panel, s_c2_low_exc = _cargar_series_congeladas()
    panel.to_csv(OUT / "SERIES_UNIFICADAS_DR.csv.gz")

    # Ventana 1: 2014-07..2026-09 DESC+REP (Swing + Macro)
    swing_cols = ["Carril2_Sell16", "Global_VolComp_M1DK", "MVC1_CTA_NonEq", "RP5_NonEq_Trend", "RP_Canasta_InvVol", "MRV3_PreFOMC"]
    w1 = panel.loc[panel.index >= "2014-07-01", swing_cols].dropna(how="any")
    corr1_d = w1.corr().round(3)
    w1_m = w1.groupby(w1.index.to_period("M")).sum()
    corr1_m = w1_m.corr().round(3)
    stats_w1 = {c: _metricas_serie(w1[c]) for c in swing_cols}
    neff_w1 = _n_eff(w1[["Carril2_Sell16", "Global_VolComp_M1DK", "MVC1_CTA_NonEq", "RP5_NonEq_Trend", "MRV3_PreFOMC"]].corr())

    # Ventana 2: 2020-01..2026-09 DESC+REP (Swing + Macro + Intradia CME_Div10)
    all_cols = ["Carril2_Sell16", "Global_VolComp_M1DK", "MVC1_CTA_NonEq", "RP5_NonEq_Trend", "MRV3_PreFOMC", "CME_Div10"]
    w2 = panel.loc[panel.index >= "2020-01-01", all_cols].dropna(how="any")
    corr2_d = w2.corr().round(3)
    w2_m = w2.groupby(w2.index.to_period("M")).sum()
    corr2_m = w2_m.corr().round(3)
    stats_w2 = {c: _metricas_serie(w2[c]) for c in all_cols}
    neff_w2 = _n_eff(corr2_d)

    # 4 Carteras a igual volatilidad con creencias calibradas en vivo
    port_defs = {
        "A_Solo_Carril2": (w1, {"Carril2_Sell16": 1.0}),
        "B_Swing_4F_Limpio": (w1, {
            "Carril2_Sell16": 0.25,
            "Global_VolComp_M1DK": 0.25,
            "MVC1_CTA_NonEq": 0.25,
            "RP5_NonEq_Trend": 0.25,
        }),
        "C_Swing_5F_Eventos": (w1, {
            "Carril2_Sell16": 0.20,
            "Global_VolComp_M1DK": 0.20,
            "MVC1_CTA_NonEq": 0.20,
            "RP5_NonEq_Trend": 0.20,
            "MRV3_PreFOMC": 0.20,
        }),
        "D_Hibrida_70_30": (w2, {
            "Carril2_Sell16": 0.175,
            "Global_VolComp_M1DK": 0.175,
            "MVC1_CTA_NonEq": 0.175,
            "RP5_NonEq_Trend": 0.175,
            "CME_Div10": 0.30,
        }),
    }

    simulaciones: dict[str, dict] = {}
    for esc_name, mult in (("Base_10x", 1.0), ("Pesimista_07x", 0.7), ("Nulo_00x", 0.0)):
        simulaciones[esc_name] = {}
        for pname, (df_src, wmap) in port_defs.items():
            yn, lwn, pst = _armar_cartera(df_src, s_c2_low_exc, wmap, BELIEFS_BASE, mult)
            simulaciones[esc_name][pname] = {
                "stats": pst,
                "props": _evaluar_en_props(yn, lwn),
            }

    out_json = {
        "ventana_swing_2014_2026": {
            "n_dias": int(len(w1)),
            "n_meses": int(len(w1_m)),
            "stats": stats_w1,
            "n_eff": neff_w1,
            "corr_diaria": corr1_d.to_dict(),
            "corr_mensual": corr1_m.to_dict(),
        },
        "ventana_hibrida_2020_2026": {
            "n_dias": int(len(w2)),
            "n_meses": int(len(w2_m)),
            "stats": stats_w2,
            "n_eff": neff_w2,
            "corr_diaria": corr2_d.to_dict(),
            "corr_mensual": corr2_m.to_dict(),
        },
        "creencias_base_sharpe": BELIEFS_BASE,
        "simulaciones": simulaciones,
    }
    (OUT / "RESULTADO.json").write_text(json.dumps(out_json, indent=2, ensure_ascii=False), encoding="utf-8")

    # Markdown report
    md = [
        "# Censo Unificado Swing + Intradía en Simuladores Prop (2026-12-06)",
        "",
        f"Estado: DIAGNÓSTICO OPERATIVO (`DESC+REP <= 2026-09-30`, `{time.time() - t0:.1f}s`). **CERO pruebas nuevas y `HOLDOUT A5` / `>= 2026-10-01` sellados.**",
        "",
        f"## 1. Frentes individuales en `2014-07 → 2026-09` (`{len(w1)}` días / `{len(w1_m)}` meses `DESC+REP`, `N_eff = {neff_w1['n_eff_corr']}` / `{neff_w1['n_eff_eig']}`)",
        "",
        "| Frente | Sh histórico DR | `% meses +` | Peor racha no `+` | `MDD@10% vol` |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ]
    for c in swing_cols:
        st = stats_w1[c]
        md.append(f"| `{c}` | `{st['sharpe']}` | `{st['pct_meses_pos']}%` | `{st['max_racha_no_pos']}m` | `{st['mdd_10vol_pct']}%` |")

    md.extend(["", "### Correlación diaria (`2014–2026 DESC+REP`)", ""])
    cols_c1 = ["Carril2_Sell16", "Global_VolComp_M1DK", "MVC1_CTA_NonEq", "RP5_NonEq_Trend", "MRV3_PreFOMC"]
    short_names = {"Carril2_Sell16": "C2", "Global_VolComp_M1DK": "GVC", "MVC1_CTA_NonEq": "MVC1", "RP5_NonEq_Trend": "RP5", "MRV3_PreFOMC": "PreFOMC", "CME_Div10": "Div10"}
    md.append("| | " + " | ".join(short_names[c] for c in cols_c1) + " |")
    md.append("| :--- | " + " | ".join([":---:"] * len(cols_c1)) + " |")
    for r in cols_c1:
        vals = " | ".join(f"`{corr1_d.loc[r, c]:.2f}`" for c in cols_c1)
        md.append(f"| **{short_names[r]}** | {vals} |")

    md.extend([
        "",
        f"## 2. Correlación diaria incluyendo Intradía `CME_Div10` (`2020-01 → 2026-09` `{len(w2)}` días `DESC+REP`, `N_eff = {neff_w2['n_eff_corr']}`)",
        "",
        "| | " + " | ".join(short_names[c] for c in all_cols) + " | `Sh 20-26` | `% meses +` |",
        "| :--- | " + " | ".join([":---:"] * (len(all_cols) + 2)) + " |",
    ])
    for r in all_cols:
        vals = " | ".join(f"`{corr2_d.loc[r, c]:.2f}`" for c in all_cols)
        st2 = stats_w2[r]
        md.append(f"| **{short_names[r]}** | {vals} | `{st2['sharpe']}` | `{st2['pct_meses_pos']}%` |")

    md.extend([
        "",
        "## 3. Carteras Combinadas en FTMO Swing 100K y Lucid (con Creencias Calibradas en Vivo `Base_10x`)",
        "",
        "Creencias Base usadas (`recentrar_serie` manteniendo colas/vol reales): "
        + ", ".join(f"`{k}={v}`" for k, v in BELIEFS_BASE.items()) + ".",
        "",
        "| Cartera (`Base_10x`) | `Sh vivo` | `% meses +` | Racha no `+` | `FTMO 100K` mejor `EV/m` (`sd`) | `P(cobro)` / `Q_DLL` | `Lucid 50K sd_400 EV/m` (`p_ganar`) | `Lucid 150K sd_600 EV/m` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for pname in ("A_Solo_Carril2", "B_Swing_4F_Limpio", "C_Swing_5F_Eventos", "D_Hibrida_70_30"):
        d = simulaciones["Base_10x"][pname]
        st = d["stats"]
        ft_best_k, ft_best = max(d["props"]["ftmo_100k"].items(), key=lambda kv: kv[1]["ev_mes"])
        lu50 = d["props"]["lucid"]["50K"]["sd_400"]
        lu150 = d["props"]["lucid"]["150K"]["sd_600"]
        md.append(
            f"| **`{pname}`** | **`{st['sharpe']}`** | **`{st['pct_meses_pos']}%`** | `{st['max_racha_no_pos']}m` | "
            f"**`${ft_best['ev_mes']:.0f}/m`** (`{ft_best_k}`) | `{ft_best['p_cobro']:.3f}` / `{ft_best['q_dll']:.3f}` | "
            f"`${lu50['ev_por_mes']:.0f}/m` (`{lu50['p_ganar']:.3f}`) | `${lu150['ev_por_mes']:.0f}/m` |"
        )

    md.extend([
        "",
        "### Detalle FTMO Swing 100K por tamaño diario (`sd_USD`) en `Base_10x` vs `Pesimista_07x` vs `Nulo_00x`",
        "",
        "| Cartera | `sd` diario | `Base EV/m` (`P(cobro)` / `Q_DLL`) | `Pesimista 0.7x EV/m` (`P(cobro)`) | `Nulo 0.0x EV/m` |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ])
    for pname in ("A_Solo_Carril2", "B_Swing_4F_Limpio", "C_Swing_5F_Eventos", "D_Hibrida_70_30"):
        for sd_k in ("sd_750", "sd_1000", "sd_1250", "sd_1500"):
            fb = simulaciones["Base_10x"][pname]["props"]["ftmo_100k"][sd_k]
            fp = simulaciones["Pesimista_07x"][pname]["props"]["ftmo_100k"][sd_k]
            fn = simulaciones["Nulo_00x"][pname]["props"]["ftmo_100k"][sd_k]
            md.append(
                f"| `{pname}` | `{sd_k}` | `${fb['ev_mes']:.0f}/m` (`{fb['p_cobro']:.3f}` / `{fb['q_dll']:.3f}`) | "
                f"`${fp['ev_mes']:.0f}/m` (`{fp['p_cobro']:.3f}`) | `${fn['ev_mes']:.0f}/m` |"
            )

    md.extend([
        "",
        "**Aporte al referente:** cuantifica el efecto real de combinar los bloques Swing + Macro + Intradía existentes de EdgeLab bajo creencias conservadoras en vivo, mostrando la ganancia en Sharpe, `%` de meses positivos, acortamiento de rachas y `EV/mes` en FTMO Swing y Lucid.",
    ])
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"Listo censo_prop_swing_intradia en {time.time() - t0:.1f}s")
    for pname in ("A_Solo_Carril2", "B_Swing_4F_Limpio", "C_Swing_5F_Eventos", "D_Hibrida_70_30"):
        d = simulaciones["Base_10x"][pname]
        st = d["stats"]
        ft_best_k, ft_best = max(d["props"]["ftmo_100k"].items(), key=lambda kv: kv[1]["ev_mes"])
        lu50 = d["props"]["lucid"]["50K"]["sd_400"]
        print(f"  {pname:20s}: Sh={st['sharpe']:.3f} meses+={st['pct_meses_pos']:.1f}% racha={st['max_racha_no_pos']}m | FTMO_best({ft_best_k})=${ft_best['ev_mes']:.0f}/m (P={ft_best['p_cobro']:.3f}, DLL={ft_best['q_dll']:.3f}) | Lucid50K=${lu50['ev_por_mes']:.0f}/m")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
