#!/usr/bin/env python3
"""Runner EF3 de CRIPTO_HIBRIDO_V31D_V24H (50% V3_1D [1.00x re-neutralizado] + 50% V2_4H_SQZ + Re-Peg 15m).

Pre-registro: docs/research/cripto_hibrido_v31d_v24h_20261206/PREREGISTRO.md (1 prueba primaria).
Evalua estrictamente DESC+REP (2021-01..2026-09) y Spot virgen 2018-05..2020-12 (32m); HOLDOUT A5 sellado.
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

from cripto_pit_v2 import (  # noqa: E402
    CORTE,
    _safe_close_returns,
    _stagger_weights,
    stats_serie,
)
from edgelab.cripto_algocloud_scores import calcular_scores_algocloud  # noqa: E402
from edgelab.cripto_builder_4h import (  # noqa: E402
    aplicar_control_squeeze_4h,
    calcular_bloques_4h,
    cargar_paneles_4h_pit,
    generar_pesos_4h,
    load_spot_4h_pre2021,
)
from edgelab.cripto_builder_flujo import _z_cs  # noqa: E402
from edgelab.cripto_builder_v2 import (  # noqa: E402
    calcular_bloques_v2,
    cargar_paneles_ohlc_flujo,
)
from edgelab.cripto_builder_v3 import (  # noqa: E402
    _cargar_spot_1d_seguro,
    construir_pesos_v3_1d,
    reneutralizar_y_escalar_pesos,
)
from edgelab.cripto_ejecucion_intradia import (  # noqa: E402
    auditar_repeg_postonly_15m,
    cargar_klines_15m_calib,
)
from edgelab.cripto_simulador import simular_cartera_cripto  # noqa: E402
from edgelab.holdout import a5_bloque, exigir_sin_holdout_no_abierto  # noqa: E402
from edgelab.research import holdout_ventanas as HV  # noqa: E402
from registro_global import exigir_contada  # noqa: E402
from run_cartera_multifrente_cripto_tradfi import _metricas_pct  # noqa: E402
from run_cripto_v2_pre2021_y_15m import _long_only_weights, _ls_weights  # noqa: E402

PRE = "docs/research/cripto_hibrido_v31d_v24h_20261206/PREREGISTRO.md"
OUT = ROOT / "docs/research/cripto_hibrido_v31d_v24h_20261206"
OUT.mkdir(parents=True, exist_ok=True)


def _sh_calmar(s: pd.Series) -> dict:
    st = stats_serie(s)
    ann_usd = float(s.mean()) * 365.0
    mdd = abs(float(st.get("caida_max", 0.0)))
    calmar = (ann_usd / mdd) if mdd > 1e-6 else 0.0
    sh_d = float(s.mean() / s.std(ddof=1) * math.sqrt(365.0)) if float(s.std(ddof=1)) > 1e-12 else 0.0
    return {**st, "sharpe_diario": round(sh_d, 3), "calmar": round(calmar, 2)}


def _overrides_repeg(calib_25: dict, venue: str) -> dict:
    p_fill = float(calib_25["maker_fill_rate"])
    adv_m = max(0.0, float(calib_25["drift_maker_bps"]) + float(calib_25["adverse_bps_1h"]))
    chase_f = max(0.0, float(calib_25["chase_fallback_bps"]))
    if venue == "binance_bnb_repeg15m":
        return {
            "mode": "post_only_fallback",
            "maker_bps": 1.5,
            "taker_bps": 3.75,
            "base_spread_bps": 1.5,
            "k_impact": 0.15,
            "k_chase": 0.0,
            "adverse_bps": round(adv_m, 4),
            "p_fill_cap": round(p_fill, 4),
            "chase_bps_fijo": round(chase_f, 4),
        }
    if venue == "lighter_repeg15m":
        return {
            "mode": "post_only_fallback",
            "maker_bps": 0.0,
            "taker_bps": 0.0,
            "base_spread_bps": 2.0,
            "k_impact": 0.22,
            "k_chase": 0.0,
            "adverse_bps": round(adv_m, 4),
            "p_fill_cap": round(p_fill, 4),
            "chase_bps_fijo": round(chase_f, 4),
        }
    raise ValueError(venue)


def _evaluar_leg(
    paneles: dict,
    W: pd.DataFrame,
    idx_eval: pd.DatetimeIndex,
    blq: pd.Series,
    mask_dr: pd.Series,
    perfil: str,
    capital_usd: float,
    is_4h: bool,
    overrides: dict | None = None,
    zero_funding: bool = False,
    no_clip: bool = False,
) -> dict:
    F_use = paneles["F"] * 0.0 if zero_funding else paneles["F"]
    r_ovr = None if no_clip else paneles["r_safe"]
    s = simular_cartera_cripto(
        paneles["O"],
        paneles["H"],
        paneles["L"],
        paneles["C"],
        paneles["QV"],
        F_use,
        W,
        perfil=perfil,
        capital_usd=capital_usd,
        dinamico=True,
        r_override=r_ovr,
        overrides=overrides,
    )
    pnl = s["pnl_neto"].resample("D").sum() if is_4h else s["pnl_neto"]
    pnl_dr = pnl.reindex(idx_eval).where(mask_dr, np.nan)
    return {
        "pnl_dr": pnl_dr,
        "pnl_precio_sum": round(float(s["pnl_precio"].sum()), 1),
        "pnl_funding_sum": round(float(s["pnl_funding"].sum()), 1),
        "pnl_costos_sum": round(float(s["pnl_costos"].sum()), 1),
        "turnover_x_mes": s["turnover_x_mes"],
        "delist_hits": s["delist_hits"],
        "maker_fill_rate": s["maker_fill_rate"],
        "avg_cost_bps_rt": s["avg_cost_bps_rt"],
        "max_squeeze_usd": s["max_squeeze_usd"],
        "mdd_intradia_usd": s["mdd_intradia_usd"],
        "DESC": _sh_calmar(pnl_dr[blq == "DESC"]),
        "REP": _sh_calmar(pnl_dr[blq == "REP"]),
        "DESC_REP": _sh_calmar(pnl_dr[mask_dr]),
    }


def _evaluar_hibrido_spot_pre2021() -> dict:
    # 1D Spot
    bars_1d = _cargar_spot_1d_seguro()
    C1 = pd.DataFrame({s: df["close"] for s, df in bars_1d.items()}).sort_index()
    O1 = pd.DataFrame({s: df["open"] for s, df in bars_1d.items()}).reindex(C1.index)
    H1 = pd.DataFrame({s: df["high"] for s, df in bars_1d.items()}).reindex(C1.index)
    L1 = pd.DataFrame({s: df["low"] for s, df in bars_1d.items()}).reindex(C1.index)
    QV1 = pd.DataFrame({s: df["qvol"] for s, df in bars_1d.items()}).reindex(C1.index)
    CNT1 = pd.DataFrame({s: df["count"] for s, df in bars_1d.items()}).reindex(C1.index)
    TQV1 = pd.DataFrame({s: df["taker_qvol"] for s, df in bars_1d.items()}).reindex(C1.index)
    F1_z = pd.DataFrame(0.0, index=C1.index, columns=C1.columns)

    r1_safe = _safe_close_returns(C1).where(lambda x: x.abs() <= 2.5, 0.0)
    vol60 = r1_safe.rolling(60, min_periods=20).std() * np.sqrt(365.0)
    vol30 = r1_safe.rolling(30, min_periods=15).std() * np.sqrt(365.0)
    inv_vol1 = (1.0 / vol30.clip(lower=0.15)).replace([np.inf, -np.inf], np.nan)
    live25 = C1.notna().rolling(25, min_periods=25).sum() >= 25
    m_qv1 = QV1.resample("ME").sum().shift(1)
    top25_1 = m_qv1.where(m_qv1 > 0).rank(axis=1, ascending=False, method="first") <= 25
    p_idx1 = C1.index.to_period("M")
    tmap1 = {p: top25_1.loc[ts] for ts, p in zip(top25_1.index, top25_1.index.to_period("M"))}
    pit1 = pd.DataFrame(False, index=C1.index, columns=C1.columns)
    for i, p in enumerate(p_idx1):
        if p in tmap1:
            pit1.iloc[i] = tmap1[p].reindex(C1.columns, fill_value=False).to_numpy()
    E1 = pit1 & live25 & (vol60 >= 0.25) & C1.notna() & (TQV1 > 0) & (CNT1 > 0)
    start_1d = E1.sum(axis=1).groupby(p_idx1).median()[lambda s: s >= 8].index.min().start_time

    blk1 = calcular_bloques_v2(C1, QV1, CNT1, TQV1, E1)
    sc_ac1 = calcular_scores_algocloud(H1, L1, C1, QV1)
    sc_cm4_1 = _z_cs((blk1["eff14"] * blk1["cnt_ratio14"]).where(E1))
    sc_xsm_1 = _z_cs((blk1["xsmom14"] * blk1["cnt_ratio14"]).where(E1))

    w1_cm4 = _ls_weights(sc_cm4_1, E1, inv_vol1, k_stag=5, k_side=4, min_n=8)
    w1_xsm = _ls_weights(sc_xsm_1, E1, inv_vol1, k_stag=10, k_side=4, min_n=8)
    w1_aro = _ls_weights(sc_ac1["AC_S3_AROON_OSC25"], E1, inv_vol1, k_stag=5, k_side=4, min_n=8)
    w1_ntr = _ls_weights(sc_ac1["AC_S5_NEG_NATR20"], E1, inv_vol1, k_stag=5, k_side=4, min_n=8)

    w1_v3_unit = reneutralizar_y_escalar_pesos(0.30 * w1_cm4 + 0.30 * w1_xsm + 0.25 * w1_aro + 0.15 * w1_ntr, bruto_objetivo=1.0, max_w=0.20)
    w1_v2_unit = reneutralizar_y_escalar_pesos(0.501 * w1_cm4 + 0.499 * w1_xsm, bruto_objetivo=1.0, max_w=0.20)
    w1_v3_l = (
        0.30 * _long_only_weights(sc_cm4_1, E1, inv_vol1, k_stag=5, k_side=4, min_n=8)
        + 0.30 * _long_only_weights(sc_xsm_1, E1, inv_vol1, k_stag=10, k_side=4, min_n=8)
        + 0.25 * _long_only_weights(sc_ac1["AC_S3_AROON_OSC25"], E1, inv_vol1, k_stag=5, k_side=4, min_n=8)
        + 0.15 * _long_only_weights(sc_ac1["AC_S5_NEG_NATR20"], E1, inv_vol1, k_stag=5, k_side=4, min_n=8)
    )
    w_u1_raw = inv_vol1.where(E1, 0.0)
    w_u1 = _stagger_weights(w_u1_raw.div(w_u1_raw.sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0), E1, 5)
    s_u1 = simular_cartera_cripto(
        O1, H1, L1, C1, QV1, F1_z, w_u1, perfil="binance_taker", dinamico=False, r_override=r1_safe,
        overrides={"taker_bps": 10.0, "base_spread_bps": 0.0, "k_impact": 0.0},
    )

    # 4H Spot (V2_4H_SQZ_BASE limpio)
    bars_4h = load_spot_4h_pre2021()
    C4 = pd.DataFrame({s: df["close"] for s, df in bars_4h.items()}).sort_index()
    C4 = C4[C4.index < "2021-01-01"]
    O4 = pd.DataFrame({s: df["open"] for s, df in bars_4h.items()}).reindex(C4.index)
    H4 = pd.DataFrame({s: df["high"] for s, df in bars_4h.items()}).reindex(C4.index)
    L4 = pd.DataFrame({s: df["low"] for s, df in bars_4h.items()}).reindex(C4.index)
    QV4 = pd.DataFrame({s: df["qvol"] for s, df in bars_4h.items()}).reindex(C4.index)
    CNT4 = pd.DataFrame({s: df["count"] for s, df in bars_4h.items()}).reindex(C4.index)
    TQV4 = pd.DataFrame({s: df["taker_qvol"] for s, df in bars_4h.items()}).reindex(C4.index)
    F4_z = pd.DataFrame(0.0, index=C4.index, columns=C4.columns)

    r4_safe = _safe_close_returns(C4, max_gap=18).where(lambda x: x.abs() <= 1.5, 0.0)
    bpd_ann = np.sqrt(365.0 * 6.0)
    vol360 = r4_safe.rolling(360, min_periods=120).std() * bpd_ann
    vol180 = r4_safe.rolling(180, min_periods=60).std() * bpd_ann
    inv_vol4 = (1.0 / vol180.clip(lower=0.15)).replace([np.inf, -np.inf], np.nan)
    live150 = C4.notna().rolling(150, min_periods=150).sum() >= 150
    m_qv4 = QV4.resample("ME").sum().shift(1)
    top25_4 = m_qv4.where(m_qv4 > 0).rank(axis=1, ascending=False, method="first") <= 25
    p_idx4 = C4.index.to_period("M")
    tmap4 = {p: top25_4.loc[ts] for ts, p in zip(top25_4.index, top25_4.index.to_period("M"))}
    pit4 = pd.DataFrame(False, index=C4.index, columns=C4.columns)
    for i, p in enumerate(p_idx4):
        if p in tmap4:
            pit4.iloc[i] = tmap4[p].reindex(C4.columns, fill_value=False).to_numpy()
    E4 = pit4 & live150 & (vol360 >= 0.25) & C4.notna() & (TQV4 > 0) & (CNT4 > 0)
    start_4h = E4.sum(axis=1).groupby(p_idx4).median()[lambda s: s >= 8].index.min().start_time

    blk4 = calcular_bloques_4h(C4, QV4, CNT4, TQV4, E4)
    sc4_cm4 = _z_cs((blk4["eff42"] * blk4["cnt_ratio_42"]).where(E4))
    sc4_xsm = _z_cs((blk4["xsm42"] * blk4["cnt_ratio_42"]).where(E4))
    w4_cm4 = _ls_weights(sc4_cm4, E4, inv_vol4, k_stag=12, k_side=4, min_n=8)
    w4_xsm = _ls_weights(sc4_xsm, E4, inv_vol4, k_stag=12, k_side=4, min_n=8)
    w4_v2_unit = reneutralizar_y_escalar_pesos(0.4789 * w4_cm4 + 0.5211 * w4_xsm, bruto_objetivo=1.0, max_w=0.20)
    w4_v2_clean = reneutralizar_y_escalar_pesos(
        aplicar_control_squeeze_4h(w4_v2_unit, r4_safe, max_w_short=0.125, target_vol_ann=0.35),
        bruto_objetivo=None,
        max_w=0.20,
        max_w_short=0.125,
    )
    w4_v2_l = (
        0.4789 * _long_only_weights(sc4_cm4, E4, inv_vol4, k_stag=12, k_side=4, min_n=8)
        + 0.5211 * _long_only_weights(sc4_xsm, E4, inv_vol4, k_stag=12, k_side=4, min_n=8)
    )
    w_u4_raw = inv_vol4.where(E4, 0.0)
    w_u4 = _stagger_weights(w_u4_raw.div(w_u4_raw.sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0), E4, 12)
    s_u4 = simular_cartera_cripto(
        O4, H4, L4, C4, QV4, F4_z, w_u4, perfil="binance_taker", dinamico=False, r_override=r4_safe,
        overrides={"taker_bps": 10.0, "base_spread_bps": 0.0, "k_impact": 0.0},
    )

    start_ts = max(start_1d, start_4h)
    idx_32 = C1.index[C1.index >= start_ts]
    mask_mrg = idx_32 >= pd.Timestamp("2019-08-01")

    def _run_spot(O, H, L, C, QV, F, W, rs, taker_bps: float, is_4h: bool) -> pd.Series:
        s = simular_cartera_cripto(
            O, H, L, C, QV, F, W, perfil="binance_taker", dinamico=False, r_override=rs,
            overrides={"taker_bps": taker_bps, "base_spread_bps": 0.0, "k_impact": 0.0},
        )
        p = s["pnl_neto"].resample("D").sum() if is_4h else s["pnl_neto"]
        return p.reindex(idx_32).fillna(0.0)

    s3_1d_20 = _run_spot(O1, H1, L1, C1, QV1, F1_z, w1_v3_unit, r1_safe, 10.0, False)
    s3_1d_40 = _run_spot(O1, H1, L1, C1, QV1, F1_z, w1_v3_unit, r1_safe, 20.0, False)
    s3_1d_l = _run_spot(O1, H1, L1, C1, QV1, F1_z, w1_v3_l, r1_safe, 10.0, False)
    s2_1d_20 = _run_spot(O1, H1, L1, C1, QV1, F1_z, w1_v2_unit, r1_safe, 10.0, False)

    s2_4h_20 = _run_spot(O4, H4, L4, C4, QV4, F4_z, w4_v2_clean, r4_safe, 10.0, True)
    s2_4h_40 = _run_spot(O4, H4, L4, C4, QV4, F4_z, w4_v2_clean, r4_safe, 20.0, True)
    s2_4h_l = _run_spot(O4, H4, L4, C4, QV4, F4_z, w4_v2_l, r4_safe, 10.0, True)

    u1_d = s_u1["pnl_neto"].reindex(idx_32).fillna(0.0)
    u4_d = s_u4["pnl_neto"].resample("D").sum().reindex(idx_32).fillna(0.0)

    hib_20 = 0.5 * s3_1d_20 + 0.5 * s2_4h_20
    hib_40 = 0.5 * s3_1d_40 + 0.5 * s2_4h_40
    hib_ex_l = 0.5 * (s3_1d_l - u1_d) + 0.5 * (s2_4h_l - u4_d)
    v2u_20 = 0.5 * s2_1d_20 + 0.5 * s2_4h_20

    def _pack_sp(s: pd.Series) -> dict:
        st = _sh_calmar(s)
        ex5 = s.drop(s.nlargest(5).index)
        st_ex5 = _sh_calmar(ex5)
        by_y = {str(k): round(float(v), 1) for k, v in s.groupby(s.index.year).sum().items()}
        return {
            **st,
            "sh_diario_ex_top5": st_ex5["sharpe_diario"],
            "post_margen_17m": _sh_calmar(s[mask_mrg]),
            "por_anio_usd": by_y,
        }

    series_pre = pd.DataFrame({
        "V3_1D_UNIT_20": s3_1d_20,
        "V2_4H_CLEAN_20": s2_4h_20,
        "HIBRIDO_50_50_20": hib_20,
        "HIBRIDO_50_50_40": hib_40,
        "V2_COMBO_UNIT_20": v2u_20,
        "HIBRIDO_L_EXCESO_20": hib_ex_l,
    }, index=idx_32)

    return {
        "n_pares_1d": len(bars_1d),
        "n_pares_4h": len(bars_4h),
        "inicio": str(start_ts.date()),
        "V3_1D_UNIT_20": _pack_sp(s3_1d_20),
        "V2_4H_CLEAN_20": _pack_sp(s2_4h_20),
        "HIBRIDO_50_50_20": _pack_sp(hib_20),
        "HIBRIDO_50_50_40": _pack_sp(hib_40),
        "V2_COMBO_UNIT_20": _pack_sp(v2u_20),
        "HIBRIDO_L_EXCESO_20": _pack_sp(hib_ex_l),
        "series_pre": series_pre,
    }


def main() -> int:
    exigir_contada(PRE)
    t0 = time.time()

    # A. Calibracion empirica 15m (DESC+REP 2024-2025) para aperturas 1D y 4H
    bars_15m = cargar_klines_15m_calib()
    repeg_1d = auditar_repeg_postonly_15m(bars_15m, caps_bps=(15.0, 25.0), horas_inicio=(0,))
    repeg_4h = auditar_repeg_postonly_15m(bars_15m, caps_bps=(15.0, 25.0), horas_inicio=(0, 4, 8, 12, 16, 20))
    c25_1d = repeg_1d["repeg_60m_cap_25bps"]
    c25_4h = repeg_4h["repeg_60m_cap_25bps"]

    # B. Pesos limpios re-neutralizados en Perps PIT (< CORTE)
    p1d = cargar_paneles_ohlc_flujo()
    p4h = cargar_paneles_4h_pit()
    C = p1d["C"]
    idx_eval = C.index[(C.index >= "2021-01-01") & (C.index < CORTE)]
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in idx_eval], index=idx_eval)
    assert not blq.isin(["TERMINAL"]).any(), "Brecha TERMINAL detectada!"
    mask_dr = blq.isin(["DESC", "REP"])
    exigir_sin_holdout_no_abierto(idx_eval[mask_dr].strftime("%Y%m%d").astype(int).tolist(), "CRIPTO_HIBRIDO_V31D_V24H")

    p1d_w = construir_pesos_v3_1d(p1d)
    w1_v3 = reneutralizar_y_escalar_pesos(p1d_w["V3_1D_AROON_NATR_NET"], bruto_objetivo=1.0, max_w=0.20)
    w1_v2 = reneutralizar_y_escalar_pesos(p1d_w["V2_1D_BASE"], bruto_objetivo=1.0, max_w=0.20)

    w4_map = generar_pesos_4h(p4h["C"], p4h["QV"], p4h["CNT"], p4h["TQV"], p4h["E_hyst"], p4h["inv_vol"])
    w4_raw = reneutralizar_y_escalar_pesos(0.4789 * w4_map["H4_CM4_42b_S12"] + 0.5211 * w4_map["H4_XSMOM_CNT_42b_S12"], bruto_objetivo=1.0, max_w=0.20)
    w4_sqz = aplicar_control_squeeze_4h(w4_raw, p4h["r_safe"], max_w_short=0.125, target_vol_ann=0.35)
    w4_clean = reneutralizar_y_escalar_pesos(w4_sqz, bruto_objetivo=None, max_w=0.20, max_w_short=0.125)

    net_checks = {
        "max_abs_net_1d_v3": round(float(w1_v3.loc["2021-01-01":].sum(axis=1).abs().max()), 7),
        "max_abs_net_1d_v2": round(float(w1_v2.loc["2021-01-01":].sum(axis=1).abs().max()), 7),
        "max_abs_net_4h_v2": round(float(w4_clean.loc["2021-01-01":].sum(axis=1).abs().max()), 7),
        "mean_gross_1d_v3": round(float(w1_v3.loc["2021-01-01":].abs().sum(axis=1).mean()), 4),
        "mean_gross_1d_v2": round(float(w1_v2.loc["2021-01-01":].abs().sum(axis=1).mean()), 4),
        "mean_gross_4h_v2": round(float(w4_clean.loc["2021-01-01":].abs().sum(axis=1).mean()), 4),
    }
    assert net_checks["max_abs_net_1d_v3"] < 1e-5 and net_checks["max_abs_net_4h_v2"] < 1e-5, net_checks

    r_btc = C["BTCUSDT"].pct_change(fill_method=None).reindex(idx_eval).fillna(0.0)

    def _run_combo(perfil: str, cap: float, ovr1d: dict | None = None, ovr4h: dict | None = None, zero_f: bool = False, no_clip: bool = False) -> dict:
        e3_1 = _evaluar_leg(p1d, w1_v3, idx_eval, blq, mask_dr, perfil, cap, False, ovr1d, zero_f, no_clip)
        e2_1 = _evaluar_leg(p1d, w1_v2, idx_eval, blq, mask_dr, perfil, cap, False, ovr1d, zero_f, no_clip)
        e2_4 = _evaluar_leg(p4h, w4_clean, idx_eval, blq, mask_dr, perfil, cap, True, ovr4h, zero_f, no_clip)
        s_hib = (0.5 * e3_1["pnl_dr"] + 0.5 * e2_4["pnl_dr"]).where(mask_dr, np.nan)
        s_v2u = (0.5 * e2_1["pnl_dr"] + 0.5 * e2_4["pnl_dr"]).where(mask_dr, np.nan)

        def _pack(s: pd.Series, m_a: float, m_b: float, sq_a: float, sq_b: float, c_a: float, c_b: float) -> dict:
            return {
                "DESC": _sh_calmar(s[blq == "DESC"]),
                "REP": _sh_calmar(s[blq == "REP"]),
                "DESC_REP": _sh_calmar(s[mask_dr]),
                "corr_diaria_BTC": round(float(s[mask_dr].corr(r_btc[mask_dr])), 4),
                "avg_cost_bps_rt_1d": c_a,
                "avg_cost_bps_rt_4h": c_b,
                "max_squeeze_usd": round(0.5 * (sq_a + sq_b), 1),
                "mdd_intradia_usd": round(min(m_a, m_b), 1),
            }

        return {
            "HIBRIDO_50_50": _pack(s_hib, e3_1["mdd_intradia_usd"], e2_4["mdd_intradia_usd"], e3_1["max_squeeze_usd"], e2_4["max_squeeze_usd"], e3_1["avg_cost_bps_rt"], e2_4["avg_cost_bps_rt"]),
            "V2_COMBO_UNIT": _pack(s_v2u, e2_1["mdd_intradia_usd"], e2_4["mdd_intradia_usd"], e2_1["max_squeeze_usd"], e2_4["max_squeeze_usd"], e2_1["avg_cost_bps_rt"], e2_4["avg_cost_bps_rt"]),
            "V3_1D_UNIT": {k: v for k, v in e3_1.items() if k != "pnl_dr"},
            "V2_1D_UNIT": {k: v for k, v in e2_1.items() if k != "pnl_dr"},
            "V2_4H_CLEAN": {k: v for k, v in e2_4.items() if k != "pnl_dr"},
            "_s_hib": s_hib,
            "_s_v2u": s_v2u,
            "_s_v3_1d": e3_1["pnl_dr"],
            "_s_v2_4h": e2_4["pnl_dr"],
        }

    # Perfiles a $10k
    pf_taker = _run_combo("binance_taker", 10_000.0)
    pf_bnb_rp = _run_combo("binance_bnb_po_60m", 10_000.0, _overrides_repeg(c25_1d, "binance_bnb_repeg15m"), _overrides_repeg(c25_4h, "binance_bnb_repeg15m"))
    pf_lt_rp = _run_combo("lighter_po_60m", 10_000.0, _overrides_repeg(c25_1d, "lighter_repeg15m"), _overrides_repeg(c25_4h, "lighter_repeg15m"))
    pf_40bps = _run_combo("stress_40bps", 10_000.0)
    pf_f0 = _run_combo("binance_taker", 10_000.0, zero_f=True)
    pf_nc = _run_combo("binance_taker", 10_000.0, no_clip=True)

    capacidad = {}
    for cap in (10_000.0, 100_000.0, 500_000.0, 2_000_000.0):
        c_tk = _run_combo("binance_taker", cap)
        c_rp = _run_combo("binance_bnb_po_60m", cap, _overrides_repeg(c25_1d, "binance_bnb_repeg15m"), _overrides_repeg(c25_4h, "binance_bnb_repeg15m"))
        capacidad[str(int(cap))] = {
            "binance_taker_HIBRIDO": c_tk["HIBRIDO_50_50"]["DESC_REP"],
            "binance_taker_V2UNIT": c_tk["V2_COMBO_UNIT"]["DESC_REP"],
            "binance_bnb_repeg15m_HIBRIDO": c_rp["HIBRIDO_50_50"]["DESC_REP"],
        }

    # C. Muestra externa Spot 2018-2020
    spot_res = _evaluar_hibrido_spot_pre2021()

    # D. Cartera Multi-Frente 51m (DESC+REP) + K27 sobre 18m HOLDOUT (sin abrir)
    df_c2 = pd.read_csv(ROOT / "docs/research/canasta_amplia_20261127/SERIE_CANONICA_CARRIL2.csv.gz", index_col=0, parse_dates=True)
    df_c2 = df_c2.loc[df_c2.index < "2026-10-01"]
    df_mv = pd.read_csv(ROOT / "docs/research/macro_cta_vrp_20261127/SERIES_DESC_REP.csv.gz", index_col=0, parse_dates=True)
    blq_mv = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in df_mv.index], index=df_mv.index)
    r_mv_dr = df_mv.loc[blq_mv.isin(["DESC", "REP"]), "MVC_Canasta_InvVol"]

    def _to_m(s: pd.Series) -> pd.Series:
        ok = s.dropna()
        return ok.groupby(ok.index.to_period("M")).sum()

    m_hib_tk = _to_m(pf_taker["_s_hib"][mask_dr] / 10_000.0)
    m_hib_rp = _to_m(pf_bnb_rp["_s_hib"][mask_dr] / 10_000.0)
    m_v2u_tk = _to_m(pf_taker["_s_v2u"][mask_dr] / 10_000.0)
    m_c2 = _to_m(df_c2["Carril2_Sell16_Canonica"])
    m_mv = _to_m(r_mv_dr)
    m51 = sorted(m_hib_tk.index)
    desc51 = pd.Series([a5_bloque(int(f"{p.year:04d}{p.month:02d}15")) == "DESC" for p in m51], index=m51)
    mdf = pd.DataFrame({"Hib_Taker": m_hib_tk.reindex(m51), "Hib_RePeg": m_hib_rp.reindex(m51), "V2U_Taker": m_v2u_tk.reindex(m51), "Carril2": m_c2.reindex(m51), "Macro_MVC": m_mv.reindex(m51)}, index=m51)
    t_mv = 0.10 / math.sqrt(12.0)
    sc_m = {c: mdf[c] * (t_mv / max(float(mdf.loc[desc51, c].dropna().std(ddof=1)), 1e-6)) for c in mdf.columns}
    m_sc = pd.DataFrame(sc_m, index=m51)
    m_sc["C2_Hib_Taker"] = 0.5 * m_sc["Hib_Taker"] + 0.5 * m_sc["Carril2"]
    m_sc["C2_Hib_RePeg"] = 0.5 * m_sc["Hib_RePeg"] + 0.5 * m_sc["Carril2"]
    m_sc["C3_404020_Hib_Taker"] = 0.40 * m_sc["Hib_Taker"] + 0.40 * m_sc["Carril2"] + 0.20 * m_sc["Macro_MVC"]
    m_sc["C3_404020_Hib_RePeg"] = 0.40 * m_sc["Hib_RePeg"] + 0.40 * m_sc["Carril2"] + 0.20 * m_sc["Macro_MVC"]
    multifrente = {c: _metricas_pct(m_sc[c]) for c in m_sc.columns}
    pl_k27 = HV.plan_potencia("fijo", float(m_hib_tk.mean()), float(m_hib_tk.std(ddof=1)), n=18, fuente_efecto="HIBRIDO DESC+REP")
    pl_k27_half = HV.plan_potencia("fijo", 0.5 * float(m_hib_tk.mean()), float(m_hib_tk.std(ddof=1)), n=18, fuente_efecto="0.5x HIBRIDO")

    # E. Veredicto pre-registrado
    h_tk = pf_taker["HIBRIDO_50_50"]
    v2_tk = pf_taker["V2_COMBO_UNIT"]
    sp_h = spot_res["HIBRIDO_50_50_20"]
    años_pos = all(v > 0 for v in sp_h["por_anio_usd"].values())
    ok_dr = (
        float(h_tk["DESC_REP"]["p_una_cola"]) <= 0.01
        and (float(h_tk["DESC_REP"]["sharpe"]) >= float(v2_tk["DESC_REP"]["sharpe"]) or float(h_tk["DESC_REP"]["calmar"]) >= float(v2_tk["DESC_REP"]["calmar"]))
        and abs(float(h_tk["corr_diaria_BTC"])) < 0.10
    )
    ok_sp = float(sp_h["sharpe"]) >= 1.50 and float(sp_h["t_mes"]) >= 2.50 and años_pos
    veredicto = "CONFIRMA" if (ok_dr and ok_sp) else "NO_CONFIRMA"

    # Guardar series (HOLDOUT NaN) y resultados
    series_dr = pd.DataFrame({
        "HIBRIDO_taker": pf_taker["_s_hib"],
        "HIBRIDO_bnb_repeg15m": pf_bnb_rp["_s_hib"],
        "HIBRIDO_lighter_repeg15m": pf_lt_rp["_s_hib"],
        "V2_COMBO_UNIT_taker": pf_taker["_s_v2u"],
        "V3_1D_UNIT_taker": pf_taker["_s_v3_1d"],
        "V2_4H_CLEAN_taker": pf_taker["_s_v2_4h"],
    }, index=idx_eval)
    series_dr.to_csv(OUT / "SERIES_DESC_REP.csv.gz")
    spot_res["series_pre"].to_csv(OUT / "SERIES_PRE2021.csv.gz")

    def _strip(d: dict) -> dict:
        return {
            k: v
            for k, v in d.items()
            if not k.startswith("_") and not isinstance(v, (pd.DataFrame, pd.Series))
        }

    out_json = {
        "veredicto": veredicto,
        "calibracion_repeg_15m": {"h_1D": repeg_1d, "h_4H": repeg_4h},
        "net_checks": net_checks,
        "perfiles_10k": {
            "binance_taker": _strip(pf_taker),
            "binance_bnb_repeg15m": _strip(pf_bnb_rp),
            "lighter_repeg15m": _strip(pf_lt_rp),
            "stress_40bps": _strip(pf_40bps),
            "estres_F_cero": _strip(pf_f0),
            "estres_sin_clip": _strip(pf_nc),
        },
        "capacidad": capacidad,
        "spot_pre2021": _strip(spot_res),
        "multifrente_51m": multifrente,
        "k27_18m_holdout_check": {"eff_100": pl_k27, "eff_050": pl_k27_half},
    }
    (OUT / "RESULTADO.json").write_text(json.dumps(out_json, indent=2, ensure_ascii=False, default=float), encoding="utf-8")

    md = [
        "# CRIPTO_HIBRIDO_V31D_V24H: Híbrido `50% V3_1D + 50% V2_4H` Re-Neutralizado + Calibración `Re-Peg 15m` (resultado, 2026-12-06)",
        "",
        f"Estado: RESULTADO — EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`1` prueba, veredicto **`{veredicto}`**, corrida `{time.time() - t0:.1f}s`). **`HOLDOUT A5` (`18m`) y `>= 2026-10-01` SELLADOS.**",
        "",
        f"- **Control de ingeniería (`bruto 1,00x` y neutralidad estricta):** `max |net_w|`: `1D={net_checks['max_abs_net_1d_v3']}`, `4H={net_checks['max_abs_net_4h_v2']}` (`< 1e-5`); bruto medio `1D V3={net_checks['mean_gross_1d_v3']}`, `1D V2={net_checks['mean_gross_1d_v2']}`, `4H={net_checks['mean_gross_4h_v2']}`.",
        "",
        "## 1. Calibración Empírica `Re-Peg 15m` (`DESC+REP 2024–2025`, `cap=25 bps`, `60m`)",
        "",
        "| Frecuencia | Ventanas | `Fill Rate Maker` | `Cortes Early` | `Drift Maker` | `Adv 1h` | `Chase Fall` | `Binance BNB RT` | `Lighter RT` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        f"| **`1D (00:00 UTC)`** | `{repeg_1d['_meta']['n_ventanas']}` | `{c25_1d['maker_fill_rate']*100:.1f}%` | `{c25_1d['pct_cut_early']*100:.1f}%` | `{c25_1d['drift_maker_bps']}` bps | `{c25_1d['adverse_bps_1h']}` bps | `{c25_1d['chase_fallback_bps']}` bps | **`{c25_1d['rt_binance_bnb_bps']}` bps** | **`{c25_1d['rt_lighter_bps']}` bps** |",
        f"| **`4H (6 aperturas/día)`** | `{repeg_4h['_meta']['n_ventanas']}` | `{c25_4h['maker_fill_rate']*100:.1f}%` | `{c25_4h['pct_cut_early']*100:.1f}%` | `{c25_4h['drift_maker_bps']}` bps | `{c25_4h['adverse_bps_1h']}` bps | `{c25_4h['chase_fallback_bps']}` bps | **`{c25_4h['rt_binance_bnb_bps']}` bps** | **`{c25_4h['rt_lighter_bps']}` bps** |",
        "",
        "## 2. Perps PIT `DESC+REP` (`51m`, `$10k`): `HIBRIDO_50_50` vs `V2_COMBO_UNIT` y Costo Real",
        "",
        "| Escenario (`$10k`) | Modelo | Sh `DESC` | Sh `REP` | Sh `DR` (`t` / Sh diario) | `Calmar` | `MDD USD` (`Intra`) | Costo `1D / 4H bps` | `corr BTC` |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    rows_pf = [
        ("`binance_taker`", "`HIBRIDO_50_50`", pf_taker["HIBRIDO_50_50"]),
        ("`binance_taker`", "`V2_COMBO_UNIT`", pf_taker["V2_COMBO_UNIT"]),
        ("`binance_bnb_repeg15m`", "`HIBRIDO_50_50`", pf_bnb_rp["HIBRIDO_50_50"]),
        ("`lighter_repeg15m`", "`HIBRIDO_50_50`", pf_lt_rp["HIBRIDO_50_50"]),
        ("`stress_40bps`", "`HIBRIDO_50_50`", pf_40bps["HIBRIDO_50_50"]),
        ("`F = 0 (sin funding)`", "`HIBRIDO_50_50`", pf_f0["HIBRIDO_50_50"]),
        ("`sin clip |r|>2.5`", "`HIBRIDO_50_50`", pf_nc["HIBRIDO_50_50"]),
    ]
    for sc_lbl, mod_lbl, d in rows_pf:
        dr = d["DESC_REP"]
        md.append(
            f"| {sc_lbl} | **{mod_lbl}** | `{d['DESC']['sharpe']}` | `{d['REP']['sharpe']}` | "
            f"**`{dr['sharpe']}` (`{dr['t_mes']}` / `{dr['sharpe_diario']}`)** | `{dr['calmar']}` | "
            f"`{round(float(dr['caida_max']), 1)}` (`{d['mdd_intradia_usd']}`) | "
            f"`{d['avg_cost_bps_rt_1d']} / {d['avg_cost_bps_rt_4h']}` | `{d['corr_diaria_BTC']}` |"
        )

    md.extend([
        "",
        f"- **Patas individuales `taker` (`DR`):** `V3_1D_UNIT` = **`{pf_taker['V3_1D_UNIT']['DESC_REP']['sharpe']}`** (`t={pf_taker['V3_1D_UNIT']['DESC_REP']['t_mes']}`, `Turn={pf_taker['V3_1D_UNIT']['turnover_x_mes']}x/m`) vs `V2_1D_UNIT` = `{pf_taker['V2_1D_UNIT']['DESC_REP']['sharpe']}`; `V2_4H_CLEAN` = **`{pf_taker['V2_4H_CLEAN']['DESC_REP']['sharpe']}`** (`Turn={pf_taker['V2_4H_CLEAN']['turnover_x_mes']}x/m`).",
        f"- **Capacidad `HIBRIDO_50_50` (`taker` → `bnb_repeg15m`):** `$10k={capacidad['10000']['binance_taker_HIBRIDO']}→{capacidad['10000']['binance_bnb_repeg15m_HIBRIDO']}`, `$100k={capacidad['100000']['binance_taker_HIBRIDO']}→{capacidad['100000']['binance_bnb_repeg15m_HIBRIDO']}`, `$500k={capacidad['500000']['binance_taker_HIBRIDO']}→{capacidad['500000']['binance_bnb_repeg15m_HIBRIDO']}`, `$2M={capacidad['2000000']['binance_taker_HIBRIDO']}→{capacidad['2000000']['binance_bnb_repeg15m_HIBRIDO']}`.",
        "",
        "## 3. Muestra Externa Virgen Binance Spot `2018-05 → 2020-12` (`32m`) y Cartera Multi-Frente",
        "",
        f"- **`HIBRIDO_50_50` Spot `32m (20 bps)`:** Sharpe **`{sp_h['sharpe']}` (`t = {sp_h['t_mes']}`, Sh diario `{sp_h['sharpe_diario']}`, ex-top5 `{sp_h['sh_diario_ex_top5']}`)** | `40 bps`: **`{spot_res['HIBRIDO_50_50_40']['sharpe']}`** | `L_only exceso`: `{spot_res['HIBRIDO_L_EXCESO_20']['sharpe']}` | `Post-Margen 17m`: `{sp_h['post_margen_17m']['sharpe']}` | Por año USD: `{sp_h['por_anio_usd']}` (vs `V2_COMBO_UNIT = {spot_res['V2_COMBO_UNIT_20']['sharpe']}`).",
        f"- **Cartera Multi-Frente `51m` (`10%` vol DESC):** `C2 + Hib_RePeg` `Sh={multifrente['C2_Hib_RePeg']['sh']}` (`MDD={multifrente['C2_Hib_RePeg']['mdd_pct']}%`, `Calmar={multifrente['C2_Hib_RePeg']['calmar']}`); `3F 40/40/20 + Macro_MVC` (`Hib_RePeg`) **`Sh={multifrente['C3_404020_Hib_RePeg']['sh']}`, `MDD={multifrente['C3_404020_Hib_RePeg']['mdd_pct']}%`, `Calmar={multifrente['C3_404020_Hib_RePeg']['calmar']}`**.",
        "",
        f"**Aporte al referente:** consolida el híbrido limpio `50% V3_1D_AROON_NATR_NET (bruto 1,00x, |net|<1e-5) + 50% V2_4H_SQZ_BASE` y mide su ventaja operativa real tras calibrar `Re-Peg 15m` sobre aperturas `1D` y `4H` (`veredicto={veredicto}`).",
    ])
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"Listo CRIPTO_HIBRIDO_V31D_V24H [{veredicto}] en {time.time() - t0:.1f}s")
    print(f"  Re-Peg 15m cap25: 1D={c25_1d['rt_binance_bnb_bps']} bps BNB / {c25_1d['rt_lighter_bps']} Lighter | 4H={c25_4h['rt_binance_bnb_bps']} bps BNB / {c25_4h['rt_lighter_bps']} Lighter")
    print(f"  DR taker: HIBRIDO={h_tk['DESC_REP']['sharpe']} (Calmar={h_tk['DESC_REP']['calmar']}) vs V2U={v2_tk['DESC_REP']['sharpe']} (Calmar={v2_tk['DESC_REP']['calmar']})")
    print(f"  DR bnb_repeg15m={pf_bnb_rp['HIBRIDO_50_50']['DESC_REP']['sharpe']} | lighter_repeg15m={pf_lt_rp['HIBRIDO_50_50']['DESC_REP']['sharpe']}")
    print(f"  Spot 32m: HIBRIDO={sp_h['sharpe']} (t={sp_h['t_mes']}, anios={sp_h['por_anio_usd']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
