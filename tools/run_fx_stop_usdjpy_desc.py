#!/usr/bin/env python3
"""Evaluacion EF2/EF3 de estructuras STOP en USDJPY DESC virgen (2012-01 -> 2026-09).

Pre-registro: docs/research/fx_stop_usdjpy_desc_20261206/PREREGISTRO.md (4 pruebas BH, q <= 0.10).
- Lee EXCLUSIVAMENTE bloque `DESC` de A5 en USDJPY (2012-01-01..2026-09-29); HOLDOUT A5 y >=2026-10-01 sellados.
- Friccion canonica K69 (`6J * openPrice^2 / 0.01`) + reporte bruto y neto + descomposicion Buy vs Sell.
- Separa filo de timing/direccion vs drift pasivo de USDJPY mediante OLS (`ret - beta * ret_USDJPY`) y
  200 placebos de flip de signo por operacion (`p_timing_flip`).
- Mide correlacion mensual y aporte de USDJPY STOP y EURUSD+USDJPY a `Cripto 1D+4H + Carril 2` (2021-2026).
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
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from builder_v2_validacion_20261203 import (  # noqa: E402
    DESFASE_H,
    IS_FIN,
    IS_INI,
    RHO,
    dias_habiles,
    nw_t,
)
from evaluar_motor_builder import (  # noqa: E402
    BASE,
    _sharpe_diario,
    contar_aperturas_sabado_ny,
    evaluar_corrida,
    friccion_pips_por_op,
)
from edgelab.holdout import a5_bloque, exigir_sin_holdout_no_abierto  # noqa: E402
from registro_global import exigir_contada  # noqa: E402
from run_cartera_multifrente_cripto_tradfi import _metricas_pct  # noqa: E402
from run_cripto_builder_flujo import _bh_qvalues  # noqa: E402
from sqx_extraer_mecanismos import parsear_firma_sqx  # noqa: E402

PRE = "docs/research/fx_stop_usdjpy_desc_20261206/PREREGISTRO.md"
OUT = ROOT / "docs/research/fx_stop_usdjpy_desc_20261206"
OUT.mkdir(parents=True, exist_ok=True)


def calendario_desc(ini: str = "2012-01-01", fin: str = "2026-09-29") -> pd.DatetimeIndex:
    """Devuelve exclusivamente dias habiles en bloque `DESC` de A5 dentro de [ini, fin]."""
    dv = dias_habiles(ini, fin)
    mask = [a5_bloque(int(d.strftime("%Y%m%d"))) == "DESC" for d in dv]
    return dv[mask]


def calcular_alfa_drift(y: np.ndarray, x_drift: np.ndarray) -> dict:
    """Regresion OLS `y = alpha + beta * x_drift + eps`; devuelve serie residual de alfa (`y - beta*x`)."""
    y_arr = np.asarray(y, dtype=float)
    x_arr = np.asarray(x_drift, dtype=float)
    vx = float(np.var(x_arr))
    if vx <= 1e-18 or len(y_arr) < 20:
        sh_a = _sharpe_diario(y_arr)
        _, t_a = nw_t(y_arr)
        p_a = 0.5 * math.erfc(t_a / math.sqrt(2.0)) if np.isfinite(t_a) else 1.0
        return {
            "beta": 0.0,
            "r2": 0.0,
            "alpha_sharpe": round(sh_a, 3),
            "t_nw_alpha": round(float(t_a), 2) if np.isfinite(t_a) else 0.0,
            "p_alpha": round(float(p_a), 6),
            "_alpha_series": y_arr.copy(),
        }
    xm = float(np.mean(x_arr))
    ym = float(np.mean(y_arr))
    cov = float(np.mean((x_arr - xm) * (y_arr - ym)))
    beta = cov / vx
    alpha_ts = y_arr - beta * x_arr
    vy = float(np.var(y_arr))
    r2 = (cov * cov / (vx * vy)) if vy > 1e-18 else 0.0
    sh_a = _sharpe_diario(alpha_ts)
    _, t_a = nw_t(alpha_ts)
    p_a = 0.5 * math.erfc(t_a / math.sqrt(2.0)) if np.isfinite(t_a) else 1.0
    return {
        "beta": round(float(beta), 4),
        "r2": round(float(r2), 5),
        "alpha_sharpe": round(sh_a, 3),
        "t_nw_alpha": round(float(t_a), 2) if np.isfinite(t_a) else 0.0,
        "p_alpha": round(float(p_a), 6),
        "_alpha_series": alpha_ts,
    }


def placebo_flip_operaciones(
    trades_por_rep: list[tuple[np.ndarray, np.ndarray, np.ndarray, float]],
    n_days: int,
    sharpe_obs: float,
    n_perm: int = 200,
    seed: int = 20261206,
) -> dict:
    """Nulo direccional/timing por operacion: invierte signo (+1/-1) con prob 0.5 preservando timestamps y K69."""
    rng = np.random.default_rng(seed)
    n_reps = len(trades_por_rep)
    if n_reps == 0 or n_days < 10:
        return {"p_timing_flip": 1.0, "med_sharpe_null": 0.0, "max_sharpe_null": 0.0}

    sh_null: list[float] = []
    for _ in range(n_perm):
        acc = np.zeros(n_days, dtype=float)
        for day_idx, bruto, fric, inv_sd in trades_por_rep:
            if len(day_idx) == 0:
                continue
            signs = rng.choice((-1.0, 1.0), size=len(day_idx))
            net_f = signs * bruto - fric
            acc += np.bincount(day_idx, weights=net_f, minlength=n_days) * inv_sd
        acc /= float(n_reps)
        sh_null.append(_sharpe_diario(acc))

    arr = np.asarray(sh_null, dtype=float)
    p_val = float((1.0 + np.sum(arr >= sharpe_obs)) / (1.0 + len(arr)))
    return {
        "p_timing_flip": round(p_val, 5),
        "med_sharpe_null": round(float(np.median(arr)), 3),
        "max_sharpe_null": round(float(np.max(arr)), 3),
    }


def _cargar_usdjpy_real(dis_is: pd.DatetimeIndex, dias_desc: pd.DatetimeIndex) -> tuple[dict, pd.Series]:
    sqx_dir = BASE / "sqx/USDJPY/BUILDER_V2_REAL"
    tr_dir = BASE / "trades/USDJPY/BUILDER_V2_REAL"
    csvs = sorted(tr_dir.glob("*.csv"))
    if not csvs:
        raise RuntimeError(f"Sin CSVs en {tr_dir}")

    day_to_pos = {d: i for i, d in enumerate(dias_desc)}
    set_desc = set(dias_desc)
    px_rows: list[pd.DataFrame] = []
    estrats: dict[str, dict] = {}
    sabados = 0

    for p_csv in csvs:
        stem = p_csv.stem
        t = pd.read_csv(p_csv, usecols=["openTime", "type", "openPrice", "plPips"])
        sabados += contar_aperturas_sabado_ny(t["openTime"], DESFASE_H)
        ap = pd.to_datetime(t["openTime"], format="%Y.%m.%d %H:%M:%S") - pd.Timedelta(hours=DESFASE_H)
        ap_day = ap.dt.normalize()
        bruto = t["plPips"].to_numpy(dtype=float)
        fric = friccion_pips_por_op("USDJPY", t["openPrice"])
        neto = bruto - fric
        is_buy = t["type"].astype(str).str.lower().str.startswith("buy").to_numpy()

        s_is = pd.Series(neto, index=ap_day).groupby(level=0).sum().reindex(dis_is, fill_value=0.0)
        s_desc_net = pd.Series(neto, index=ap_day).groupby(level=0).sum().reindex(dias_desc, fill_value=0.0)
        s_desc_br = pd.Series(bruto, index=ap_day).groupby(level=0).sum().reindex(dias_desc, fill_value=0.0)
        s_desc_buy = pd.Series(np.where(is_buy, neto, 0.0), index=ap_day).groupby(level=0).sum().reindex(dias_desc, fill_value=0.0)
        s_desc_sell = pd.Series(np.where(~is_buy, neto, 0.0), index=ap_day).groupby(level=0).sum().reindex(dias_desc, fill_value=0.0)

        m_desc = ap_day.isin(set_desc).to_numpy()
        d_idx = np.array([day_to_pos[d] for d in ap_day[m_desc]], dtype=np.int64)
        px_rows.append(pd.DataFrame({"day": ap_day[m_desc].to_numpy(), "px": t.loc[m_desc, "openPrice"].to_numpy(dtype=float)}))

        p_sqx = sqx_dir / f"{stem}.sqx"
        firma = parsear_firma_sqx(p_sqx).firma if p_sqx.exists() else "SIN_SQX"

        estrats[stem] = {
            "firma": firma,
            "s_is": s_is,
            "s_desc_net": s_desc_net,
            "s_desc_br": s_desc_br,
            "s_desc_buy": s_desc_buy,
            "s_desc_sell": s_desc_sell,
            "n_buy_desc": int(np.sum(is_buy & m_desc)),
            "n_sell_desc": int(np.sum((~is_buy) & m_desc)),
            "trades_desc": (d_idx, bruto[m_desc], fric[m_desc]),
        }

    if sabados > 0:
        raise RuntimeError(f"Falla K58 USDJPY REAL: {sabados} aperturas en sabado NY")

    all_px = pd.concat(px_rows, ignore_index=True)
    px_med = all_px.groupby("day")["px"].median().reindex(dias_desc).ffill().bfill()
    return estrats, px_med


def _evaluar_subcanasta(
    nombre: str,
    stems: list[str],
    estrats: dict[str, dict],
    dis_is: pd.DatetimeIndex,
    dias_desc: pd.DatetimeIndex,
    ret_usdjpy: np.ndarray,
    seed: int,
) -> tuple[dict, pd.Series]:
    series_is = {k: estrats[k]["s_is"] for k in stems}
    series_desc = {k: estrats[k]["s_desc_net"] for k in stems}

    M = pd.DataFrame({k: s.reindex(dis_is, fill_value=0.0) for k, s in series_is.items()})
    M = M.loc[:, M.std() > 0]
    sh_is = M.mean() / M.std() * math.sqrt(252.0)
    corr = M.corr()
    clus: list[list[str]] = []
    for k in sorted(M.columns):
        for c in clus:
            if corr.loc[k, c[0]] > RHO:
                c.append(k)
                break
        else:
            clus.append([k])
    reps = []
    for c in clus:
        orden = sh_is[c].sort_values()
        reps.append(orden.index[(len(orden) - 1) // 2])

    inv_sds = {k: 1.0 / float(M[k].std()) for k in reps}
    b_net = pd.DataFrame({k: estrats[k]["s_desc_net"] * inv_sds[k] for k in reps}).mean(axis=1)
    b_br = pd.DataFrame({k: estrats[k]["s_desc_br"] * inv_sds[k] for k in reps}).mean(axis=1)
    b_buy = pd.DataFrame({k: estrats[k]["s_desc_buy"] * inv_sds[k] for k in reps}).mean(axis=1)
    b_sell = pd.DataFrame({k: estrats[k]["s_desc_sell"] * inv_sds[k] for k in reps}).mean(axis=1)

    arr_net = b_net.to_numpy(dtype=float)
    sh_net = _sharpe_diario(arr_net)
    sh_br = _sharpe_diario(b_br.to_numpy(dtype=float))
    sh_buy = _sharpe_diario(b_buy.to_numpy(dtype=float))
    sh_sell = _sharpe_diario(b_sell.to_numpy(dtype=float))
    _, t_nw_net = nw_t(arr_net)
    p_raw = 0.5 * math.erfc(float(t_nw_net) / math.sqrt(2.0)) if np.isfinite(t_nw_net) else 1.0

    alfa_res = calcular_alfa_drift(arr_net, ret_usdjpy)
    trades_rep = [(*estrats[k]["trades_desc"], inv_sds[k]) for k in reps]
    flip_res = placebo_flip_operaciones(trades_rep, len(dias_desc), sh_net, n_perm=200, seed=seed)

    n_buy = sum(estrats[k]["n_buy_desc"] for k in reps)
    n_sell = sum(estrats[k]["n_sell_desc"] for k in reps)
    pct_buy = (100.0 * n_buy / max(1, n_buy + n_sell))

    out = {
        "nombre": nombre,
        "n_estrategias": len(stems),
        "n_clusteres": len(reps),
        "sharpe_neto_desc": round(sh_net, 3),
        "sharpe_bruto_desc": round(sh_br, 3),
        "t_nw": round(float(t_nw_net), 2) if np.isfinite(t_nw_net) else 0.0,
        "p_raw": round(float(p_raw), 6),
        "sharpe_buy_desc": round(sh_buy, 3),
        "sharpe_sell_desc": round(sh_sell, 3),
        "pct_ops_buy": round(pct_buy, 1),
        "alfa_drift": {k: v for k, v in alfa_res.items() if not k.startswith("_")},
        "placebo_timing_flip": flip_res,
    }
    return out, b_net


def _cruce_cartera_multifrente(b_uj_desc: pd.Series) -> dict:
    """Mide correlacion mensual y aporte de USDJPY STOP y EURUSD+USDJPY a Cripto 1D+4H + Carril 2 (2021-2026)."""
    df_cr = pd.read_csv(ROOT / "docs/research/cripto_combo_holdout_a5_20261205/SERIES_HOLDOUT_A5.csv.gz", index_col=0, parse_dates=True)
    r_cr_d = df_cr["combo_50_50_binance_taker"] / 10_000.0

    df_c2 = pd.read_csv(ROOT / "docs/research/canasta_amplia_20261127/SERIE_CANONICA_CARRIL2.csv.gz", index_col=0, parse_dates=True)
    r_c2_d = df_c2.loc[df_c2.index < "2026-10-01", "Carril2_Sell16_Canonica"]

    df_fx_rep = pd.read_csv(ROOT / "docs/research/motor_builder_20261204/SERIES_CANASTAS_REP.csv.gz", index_col=0, parse_dates=True)
    r_uj_rep = df_fx_rep["USDJPY_canasta_real_rep"]
    r_eu_rep = df_fx_rep["EURUSD_canasta_real_rep"]
    r_fx_rep = 0.5 * (r_eu_rep / max(float(r_eu_rep.std(ddof=1)), 1e-9)) + 0.5 * (r_uj_rep / max(float(r_uj_rep.std(ddof=1)), 1e-9))

    # Serie combinada DESC+REP para USDJPY (ambos normalizados por std_IS 2009-2011); HOLDOUT A5 queda NaN
    r_uj_dr = pd.concat([b_uj_desc, r_uj_rep]).sort_index()
    assert not r_uj_dr.index.duplicated().any(), "Solape inesperado entre DESC y REP en USDJPY"

    def _to_m(s: pd.Series) -> pd.Series:
        s_ok = s.dropna()
        return s_ok.groupby(s_ok.index.to_period("M")).sum()

    m_cr = _to_m(r_cr_d)
    m_c2 = _to_m(r_c2_d)
    m_uj = _to_m(r_uj_dr)
    m_fx_rep = _to_m(r_fx_rep)
    m_eu_rep = _to_m(r_eu_rep)

    meses_all = sorted(m_cr.index)
    blq_m = pd.Series([a5_bloque(int(f"{p.year:04d}{p.month:02d}15")) for p in meses_all], index=meses_all)
    m_df = pd.DataFrame({
        "Cripto_1D_4H": m_cr.reindex(meses_all),
        "Carril2": m_c2.reindex(meses_all),
        "USDJPY_STOP": m_uj.reindex(meses_all),
        "FX_50_50_REP": m_fx_rep.reindex(meses_all),
        "EURUSD_REP": m_eu_rep.reindex(meses_all),
    }, index=meses_all)

    desc_idx = blq_m == "DESC"
    rep_idx = blq_m == "REP"
    dr_idx = blq_m.isin(["DESC", "REP"])

    target_m_vol = 0.10 / math.sqrt(12.0)
    scales_desc = {
        col: target_m_vol / max(float(m_df.loc[desc_idx, col].dropna().std(ddof=1)), 1e-6)
        for col in ("Cripto_1D_4H", "Carril2", "USDJPY_STOP")
    }
    scales_rep = {
        col: target_m_vol / max(float(m_df.loc[rep_idx, col].dropna().std(ddof=1)), 1e-6)
        for col in ("FX_50_50_REP", "EURUSD_REP")
    }
    m_sc = pd.DataFrame({c: m_df[c] * scales_desc[c] for c in scales_desc}, index=meses_all)
    m_sc["Cartera_2F_Cripto_C2"] = 0.5 * m_sc["Cripto_1D_4H"] + 0.5 * m_sc["Carril2"]
    m_sc["Cartera_3F_Eq_USDJPY"] = (m_sc["Cripto_1D_4H"] + m_sc["Carril2"] + m_sc["USDJPY_STOP"]) / 3.0
    m_sc["Cartera_3F_40_40_20"] = 0.4 * m_sc["Cripto_1D_4H"] + 0.4 * m_sc["Carril2"] + 0.2 * m_sc["USDJPY_STOP"]

    # En REP (12m en 2021-2026) medimos tambien con FX_50_50_REP
    m_rep = pd.DataFrame({
        "Cripto_1D_4H": m_sc.loc[rep_idx, "Cripto_1D_4H"],
        "Carril2": m_sc.loc[rep_idx, "Carril2"],
        "USDJPY_STOP": m_sc.loc[rep_idx, "USDJPY_STOP"],
        "FX_50_50_REP": m_df.loc[rep_idx, "FX_50_50_REP"] * scales_rep["FX_50_50_REP"],
    })
    m_rep["Cartera_2F_REP"] = 0.5 * m_rep["Cripto_1D_4H"] + 0.5 * m_rep["Carril2"]
    m_rep["Cartera_3F_con_FX5050_REP"] = (m_rep["Cripto_1D_4H"] + m_rep["Carril2"] + m_rep["FX_50_50_REP"]) / 3.0

    return {
        "DESC_REP_51m": {c: _metricas_pct(m_sc.loc[dr_idx, c]) for c in m_sc.columns},
        "DESC_39m": {c: _metricas_pct(m_sc.loc[desc_idx, c]) for c in m_sc.columns},
        "REP_12m_2021_2026": {c: _metricas_pct(m_rep[c]) for c in m_rep.columns},
        "corr_mensual_DR_51m": m_df.loc[dr_idx, ["Cripto_1D_4H", "Carril2", "USDJPY_STOP"]].corr().round(3).to_dict(),
        "corr_mensual_REP_12m": m_df.loc[rep_idx, ["Cripto_1D_4H", "Carril2", "USDJPY_STOP", "EURUSD_REP", "FX_50_50_REP"]].corr().round(3).to_dict(),
    }


def main() -> int:
    exigir_contada(PRE)
    t0 = time.time()

    dis_is = dias_habiles(IS_INI, IS_FIN)
    dias_desc = calendario_desc("2012-01-01", "2026-09-29")
    exigir_sin_holdout_no_abierto(dias_desc.strftime("%Y%m%d").astype(int).tolist(), "FX_STOP_USDJPY_DESC")
    assert len(dias_desc) > 2000, f"Se esperaban >2000 dias DESC, hay {len(dias_desc)}"

    estrats, px_med = _cargar_usdjpy_real(dis_is, dias_desc)
    ret_usdjpy = px_med.pct_change().fillna(0.0).to_numpy(dtype=float)

    stems_all = sorted(estrats.keys())
    stems_hl_re = sorted(k for k, v in estrats.items() if "BREAKOUT_HL" in v["firma"] and "RANGE_EXP" in v["firma"])
    stems_bb_macd = sorted(k for k, v in estrats.items() if "BB_BAND" in v["firma"] and "MACD" in v["firma"])
    stems_atr_ma = sorted(k for k, v in estrats.items() if "ATR" in v["firma"] and "MA_TREND" in v["firma"])

    specs = [
        ("CANASTA_REAL_170", stems_all, 20261206),
        ("FAM_BREAKOUT_HL_RANGE_EXP", stems_hl_re, 20261207),
        ("FAM_BB_BAND_MACD", stems_bb_macd, 20261208),
        ("FAM_ATR_MA_TREND", stems_atr_ma, 20261209),
    ]

    resultados: list[dict] = []
    series_desc = pd.DataFrame({"USDJPY_px": px_med, "USDJPY_ret": ret_usdjpy}, index=dias_desc)
    for nombre, stems, sd in specs:
        res_b, s_b = _evaluar_subcanasta(nombre, stems, estrats, dis_is, dias_desc, ret_usdjpy, sd)
        resultados.append(res_b)
        series_desc[nombre] = s_b

    q_vals = _bh_qvalues([r["p_raw"] for r in resultados])
    for r, q in zip(resultados, q_vals):
        r["q_bh"] = round(float(q), 6)

    # Criterio de confirmacion pre-registrado:
    # >=1 con q_bh <= 0.10 y sh_net >= 0.70 Y alpha t_nw >= 1.96 y p_timing_flip <= 0.05
    pasa_list = []
    for r in resultados:
        ok = (
            r["q_bh"] <= 0.10
            and r["sharpe_neto_desc"] >= 0.70
            and r["alfa_drift"]["t_nw_alpha"] >= 1.96
            and r["placebo_timing_flip"]["p_timing_flip"] <= 0.05
        )
        r["confirma_individual"] = ok
        if ok:
            pasa_list.append(r["nombre"])

    veredicto = "CONFIRMA" if pasa_list else "NO_CONFIRMA"

    # Diagnostico secundario 1: 20 nulas sintéticas en USDJPY DESC
    man = json.loads((BASE / "manifest_USDJPY.json").read_text(encoding="utf-8"))
    nulas_nombres = sorted(c for c in man["corridas"].keys() if c != "BUILDER_V2_REAL")
    nulas_desc = [evaluar_corrida("USDJPY", c, dis_is, dias_desc) for c in nulas_nombres]
    sh_nulas_med = [r["mediana_sh_net"] for r in nulas_desc]
    sh_nulas_can = [r["canasta"].get("sharpe_rep", 0.0) for r in nulas_desc]
    sh_real_med_est = float(np.median([_sharpe_diario(estrats[k]["s_desc_net"].to_numpy()) for k in stems_all]))
    sh_real_med_br = float(np.median([_sharpe_diario(estrats[k]["s_desc_br"].to_numpy()) for k in stems_all]))
    diag_nulos_desc = {
        "real_mediana_sh_neto": round(sh_real_med_est, 4),
        "real_mediana_sh_bruto": round(sh_real_med_br, 4),
        "nulas_mediana_sh_neto": round(float(np.median(sh_nulas_med)), 4),
        "nulas_rango_sh_neto": [round(float(min(sh_nulas_med)), 4), round(float(max(sh_nulas_med)), 4)],
        "nulas_canasta_mediana_sh": round(float(np.median(sh_nulas_can)), 3),
        "p_mediana_vs_nulos_desc": round(float((1.0 + sum(1 for s in sh_nulas_med if s >= sh_real_med_est)) / (1.0 + len(sh_nulas_med))), 5),
        "p_canasta_vs_nulos_desc": round(float((1.0 + sum(1 for s in sh_nulas_can if s >= resultados[0]["sharpe_neto_desc"])) / (1.0 + len(sh_nulas_can))), 5),
    }

    # Diagnostico secundario 2: cruce cartera multifrente
    cartera_res = _cruce_cartera_multifrente(series_desc["CANASTA_REAL_170"])

    series_desc.to_csv(OUT / "SERIES_DESC.csv.gz")
    out_json = {
        "veredicto": veredicto,
        "confirmadas": pasa_list,
        "dias_desc": len(dias_desc),
        "usdjpy_px_ini_desc": round(float(px_med.iloc[0]), 2),
        "usdjpy_px_fin_desc": round(float(px_med.iloc[-1]), 2),
        "pruebas_bh": resultados,
        "diagnostico_nulos_desc": diag_nulos_desc,
        "cartera_multifrente": cartera_res,
    }
    (OUT / "RESULTADO.json").write_text(json.dumps(out_json, indent=2, ensure_ascii=False), encoding="utf-8")

    md = [
        "# FX_STOP_USDJPY_DESC: Estructuras `STOP` en `USDJPY` `DESC` Virgen vs Drift Pasivo y Timing (resultado, 2026-12-06)",
        "",
        f"Estado: RESULTADO — EF2/EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`4` pruebas BH `q <= 0,10`, veredicto **`{veredicto}`**, corrida `{time.time() - t0:.1f}s`). **`HOLDOUT A5` (`EURUSD` y `USDJPY`) y `>= 2026-10-01` SELLADOS (`0` aperturas sábado NY K58).**",
        "",
        f"- Días hábiles `DESC` evaluados: **`{len(dias_desc)}`** (`2012-01 → 2026-09`), spot `USDJPY` `{out_json['usdjpy_px_ini_desc']} → {out_json['usdjpy_px_fin_desc']}` (`+{100.0*(out_json['usdjpy_px_fin_desc']/out_json['usdjpy_px_ini_desc']-1):.1f}%` drift pasivo largo).",
        "",
        "## 1. Pruebas Pre-registradas en `USDJPY DESC` Virgen (Fricción K69 `6J` Recíproca)",
        "",
        "| Canasta | `N` est (`Clúster`) | Sh Neto (`t_nw`) | Sh Bruto | `q_BH` | Sh Buy | Sh Sell | `%Ops Buy` | β `USDJPY` | α Sharpe (`t_nw α`) | `p_timing_flip` (`med nulo`) | Pasa? |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for r in resultados:
        a = r["alfa_drift"]
        fl = r["placebo_timing_flip"]
        md.append(
            f"| **`{r['nombre']}`** | `{r['n_estrategias']} ({r['n_clusteres']})` | **`{r['sharpe_neto_desc']}` (`{r['t_nw']}`)** | "
            f"`{r['sharpe_bruto_desc']}` | `{r['q_bh']}` | `{r['sharpe_buy_desc']}` | `{r['sharpe_sell_desc']}` | "
            f"`{r['pct_ops_buy']}%` | `{a['beta']}` | **`{a['alpha_sharpe']}` (`{a['t_nw_alpha']}`)** | "
            f"**`{fl['p_timing_flip']}`** (`{fl['med_sharpe_null']}`) | `{'SI' if r['confirma_individual'] else 'NO'}` |"
        )

    md.extend([
        "",
        "## 2. Diagnóstico `Real vs 20 Nulos Sintéticos` en `USDJPY DESC` (`2.190` días)",
        "",
        f"- **Real (200 est.) mediana Sh neto / bruto:** `{diag_nulos_desc['real_mediana_sh_neto']}` / `{diag_nulos_desc['real_mediana_sh_bruto']}`.",
        f"- **20 Nulas sintéticas mediana Sh neto `[rango]`:** `{diag_nulos_desc['nulas_mediana_sh_neto']}` `{diag_nulos_desc['nulas_rango_sh_neto']}` (`p_mediana = {diag_nulos_desc['p_mediana_vs_nulos_desc']}`).",
        f"- **Canasta Nulas mediana Sh vs Real (`{resultados[0]['sharpe_neto_desc']}`):** `{diag_nulos_desc['nulas_canasta_mediana_sh']}` (`p_canasta = {diag_nulos_desc['p_canasta_vs_nulos_desc']}`).",
        "",
        "## 3. Cruce con Cartera Multi-Frente (`Cripto 1D+4H + Carril 2`, `2021–2026`, `10%` Vol Objetivo)",
        "",
        "| Cartera (`DESC+REP 51m`) | `Sharpe` | `t` | `Ret anual` | `MDD` | `Calmar` | `% meses +` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for col in ("Cripto_1D_4H", "Carril2", "USDJPY_STOP", "Cartera_2F_Cripto_C2", "Cartera_3F_Eq_USDJPY", "Cartera_3F_40_40_20"):
        d = cartera_res["DESC_REP_51m"][col]
        md.append(
            f"| **`{col}`** | **`{d['sh']}`** | `{d['t']}` | `{d['ret_anual_pct']}%` | `{d['mdd_pct']}%` | `{d['calmar']}` | `{d['pct_pos']}%` |"
        )

    c_dr = cartera_res["corr_mensual_DR_51m"]
    c_rep = cartera_res["corr_mensual_REP_12m"]
    md.extend([
        "",
        f"- **Correlación mensual `DESC+REP (51m)`:** `USDJPY_STOP` vs `Cripto_1D_4H` = **`{c_dr['USDJPY_STOP']['Cripto_1D_4H']}`**, `USDJPY_STOP` vs `Carril2` = **`{c_dr['USDJPY_STOP']['Carril2']}`**.",
        f"- **Correlación mensual `REP 2021–2026 (12m)`:** `FX_50_50_REP` vs `Cripto_1D_4H` = `{c_rep['FX_50_50_REP']['Cripto_1D_4H']}`, `FX_50_50_REP` vs `Carril2` = `{c_rep['FX_50_50_REP']['Carril2']}` (Cartera 2F REP `Sh {cartera_res['REP_12m_2021_2026']['Cartera_2F_REP']['sh']}` → 3F c/ FX `Sh {cartera_res['REP_12m_2021_2026']['Cartera_3F_con_FX5050_REP']['sh']}`).",
        "",
        f"**Aporte al referente:** separa con precisión estadística el drift largo de `USDJPY` frente al filo genuino de ruptura `STOP` en `{len(dias_desc)}` días `DESC` vírgenes (`veredicto={veredicto}`) y cuantifica su correlación y aporte a la cartera confirmada `Cripto 1D+4H + Carril 2`.",
    ])
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Listo FX_STOP_USDJPY_DESC [{veredicto}] en {time.time() - t0:.1f}s")
    for r in resultados:
        print(
            f"  {r['nombre']}: Sh={r['sharpe_neto_desc']} (Br={r['sharpe_bruto_desc']}) q={r['q_bh']} "
            f"| Buy={r['sharpe_buy_desc']} Sell={r['sharpe_sell_desc']} "
            f"| alphaSh={r['alfa_drift']['alpha_sharpe']} (t={r['alfa_drift']['t_nw_alpha']}) "
            f"| p_flip={r['placebo_timing_flip']['p_timing_flip']} [{r['confirma_individual']}]"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
