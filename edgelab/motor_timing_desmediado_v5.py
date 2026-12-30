"""Tanda 5 de FABRICA_PRIMAS_PROP: Motor Multi-Activo Frecuente con Senal de Timing Desmediada (V5).

Prueba la hipotesis abierta de MOTOR_V3 (`F-MOTOR-V3-TOPES-Y-TIMING-PERSISTENTE`):
desmediar causalmente la posicion (`pos_desm = pos - media_expansiva_causal(pos)`) para
eliminar el sesgo pasivo de exposicion, operando ~100% de los dias habiles sobre 42 series D1
(14 futuros CME + 21 ETFs + 7 pares FX G10) bajo seleccion walk-forward anual Top-10
(`K=10`, `<=2` por activo, `<=4` por arquetipo), costos 1x/2x K34/K33 y exceso de caja K66.
HOLDOUT A5 y TERMINAL >= 2026-10-01 permanecen estrictamente sellados (`NaN`).
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab import costos  # noqa: E402
from edgelab.fabrica_primas_prop import (  # noqa: E402
    FRIC_ETF_BPS,
    FRIC_FX_BPS,
    FX_PARES,
    _sellar_a5,
    cargar_cme_d1_limpio,
)
from edgelab.fabrica_primas_prop_v2 import SECTORES_SPDR, _cargar_yahoo_v2  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.metasimu.fechas_publicacion import habilitada  # noqa: E402
from edgelab.metasimu.generador_v2 import _rules_d1_ohlc_v2, _rules_etf_d1_v2  # noqa: E402
from edgelab.metasimu.maquina_tiempo import compute_col_stats  # noqa: E402
from edgelab.metasimu.motor_v2 import backtest_single_v2  # noqa: E402

CME_V5_INSTS: tuple[str, ...] = ("ES", "NQ", "YM", "RTY", "EMD", "GC", "SI", "HG", "CL", "NG", "ZB", "ZN", "6E", "6B")
ETFS_V5: tuple[str, ...] = (
    "SHY", "IEI", "IEF", "TLT", "GLD", "DBC", "SPY", "QQQ", "EFA", "EEM", *SECTORES_SPDR, "HYG", "LQD",
)
US_EQUITY_KEYS: frozenset[str] = frozenset({
    "ES", "NQ", "YM", "RTY", "EMD", "SPY", "QQQ", *SECTORES_SPDR,
})
EQUITY_KEYS: frozenset[str] = US_EQUITY_KEYS | frozenset({"EFA", "EEM"})
CARRIL2_BASES: frozenset[str] = frozenset({"D7", "TOM", "TURN_TUE", "IBS"})

CLASE_ACTIVO_V5: dict[str, str] = {
    **{k: "Equity" for k in EQUITY_KEYS},
    "GC": "Metals", "SI": "Metals", "HG": "Metals", "GLD": "Metals",
    "CL": "Energy", "NG": "Energy",
    "DBC": "Commodities",
    "ZB": "Bonds", "ZN": "Bonds", "SHY": "Bonds", "IEI": "Bonds", "IEF": "Bonds", "TLT": "Bonds",
    "HYG": "Credit", "LQD": "Credit",
    "6E": "FX", "6B": "FX", **{k: "FX" for k in FX_PARES},
}


def _regla_base(rule_name: str) -> str:
    if rule_name.endswith("_LS"):
        return rule_name[:-3]
    if rule_name.endswith(("_L", "_S")):
        return rule_name[:-2]
    return rule_name


def desmediar_posicion_causal(pos: pd.Series | np.ndarray, min_periods: int = 60) -> pd.Series:
    """Resta la exposicion media expansiva causal previa (shift(1)): pos_desm = pos - E_causal[pos]."""
    p = pd.Series(pos, dtype=np.float64).fillna(0.0).clip(-1.0, 1.0)
    p_bar = p.expanding(min_periods=max(int(min_periods), 1)).mean().shift(1)
    return (p - p_bar).fillna(0.0).clip(-1.0, 1.0)


def _rf_vec(cboe_df: pd.DataFrame | None, cal_dt: pd.DatetimeIndex) -> np.ndarray:
    if cboe_df is None or "risk_free_dtb3_prev" not in cboe_df.columns:
        return np.zeros(len(cal_dt), dtype=np.float64)
    cb = cboe_df["risk_free_dtb3_prev"].copy()
    cb.index = pd.to_datetime(cb.index).tz_localize(None).normalize()
    cb = cb[~cb.index.duplicated(keep="last")].sort_index()
    return (cb.reindex(cal_dt).ffill().fillna(0.0).to_numpy(dtype=np.float64) / 25200.0).clip(min=0.0)


def construir_universo_desmediado_v5(
    cme_dir: Path | None = None,
    primas_dir: Path | None = None,
    fecha_fin: str = "2026-09-30",
    min_periods_desm: int = 60,
) -> dict[str, Any]:
    """Construye matriz causal de retornos 1x/2x (exceso de caja K66) de reglas desmediadas en 42 series D1."""
    ffecha = int(fecha_fin.replace("-", ""))
    if ffecha >= 20261001:
        raise ValueError(f"Violacion TERMINAL en fecha_fin={fecha_fin}")

    base_cme = cme_dir or (ROOT / "data/m1nt8")
    cme_all = cargar_cme_d1_limpio(CME_V5_INSTS, m1_dir=base_cme, fecha_fin=ffecha)
    yahoo_all = _cargar_yahoo_v2(primas_dir=primas_dir, fecha_fin=ffecha, simbolos=tuple(dict.fromkeys((*FX_PARES, *ETFS_V5))))     # K77: con la lista de la tanda 2 faltaban DBC e IEI
    cboe_p = base_cme / "cboe_volatility_daily.parquet"
    cboe_df = pd.read_parquet(cboe_p) if cboe_p.exists() else None

    if "SPY" in yahoo_all and not yahoo_all["SPY"].empty:
        cal_dt = pd.DatetimeIndex(yahoo_all["SPY"].index)
    else:
        cal_dt = pd.DatetimeIndex(sorted({d for df in (*cme_all.values(), *yahoo_all.values()) for d in df.index}))
    cal_dt = cal_dt[cal_dt <= pd.Timestamp(fecha_fin)].sort_values()

    f_int = (
        cal_dt.year.to_numpy(dtype=np.int64) * 10000
        + cal_dt.month.to_numpy(dtype=np.int64) * 100
        + cal_dt.day.to_numpy(dtype=np.int64)
    )
    blq = pd.Series([a5_bloque(int(d)) for d in f_int], index=cal_dt)
    dr = blq.isin(["DESC", "REP"]).to_numpy(dtype=bool)
    rf_vec = _rf_vec(cboe_df, cal_dt)

    series_specs: list[tuple[str, pd.DataFrame, bool, bool]] = []
    with costos.estimados_permitidos("MOTOR_TIMING_DESMEDIADO_V5: K33 CME estimados declarados"):
        for inst in CME_V5_INSTS:
            df = cme_all.get(inst)
            if df is None or df.empty:
                continue
            d = df.copy()
            d["dow"] = pd.DatetimeIndex(d.index).dayofweek
            fr_pts = float(costos.friccion_rt_puntos(inst, "base"))
            d["fric_rt_pct"] = fr_pts / d["c"].clip(lower=1e-6)
            series_specs.append((inst, d, True, False))

    for sym in FX_PARES:
        df = yahoo_all.get(sym)
        if df is None or df.empty:
            continue
        d = df.copy()
        d["dow"] = pd.DatetimeIndex(d.index).dayofweek
        d["fric_rt_pct"] = FRIC_FX_BPS / 1e4
        series_specs.append((sym, d, True, False))

    for sym in ETFS_V5:
        df = yahoo_all.get(sym)
        if df is None or df.empty:
            continue
        d = df.copy()
        d["dow"] = pd.DatetimeIndex(d.index).dayofweek
        d["fric_rt_pct"] = FRIC_ETF_BPS / 1e4
        series_specs.append((sym, d, False, True))

    r1_cols, r2_cols, p_cols, tr_cols, cat_rows = [], [], [], [], []
    for asset_key, df_a, has_ohlc, cobra_rf in series_specs:
        reglas = _rules_d1_ohlc_v2(df_a) if has_ohlc else _rules_etf_d1_v2(df_a)
        acl = CLASE_ACTIVO_V5.get(asset_key, "Other")
        for rn, arq, dtype, hold_b, p1, psym, pos in reglas:
            if not psym:
                continue
            if asset_key in US_EQUITY_KEYS and _regla_base(rn) in CARRIL2_BASES:
                continue
            pos_desm = desmediar_posicion_causal(pos, min_periods=min_periods_desm)
            res = backtest_single_v2(df_a, pos_desm, cal_dt, has_ohlc=has_ohlc, compute_timing_100=False)
            r1 = res["r1"].astype(np.float64)
            r2 = res["r2"].astype(np.float64)
            p_day = res["p_daily"].astype(np.float64)
            tr_day = res["tr"].astype(np.float64)
            if cobra_rf:
                carry = np.nan_to_num(p_day) * rf_vec
                r1 = r1 - carry
                r2 = r2 - carry
            r1[~dr] = np.nan
            r2[~dr] = np.nan
            p_day[~dr] = np.nan
            tr_day[~dr] = np.nan

            r1_cols.append(r1)
            r2_cols.append(r2)
            p_cols.append(p_day)
            tr_cols.append(tr_day)
            cat_rows.append({
                "strat_id": f"{rn}__{asset_key}",
                "rule_name": rn,
                "archetype": arq,
                "asset_key": asset_key,
                "asset_class": acl,
                "direction_type": dtype,
                "expected_hold_bars": hold_b,
                "is_edgelab_prior": p1,
                "is_prior_sym": psym,
                "cobra_rf": cobra_rf,
            })

    return {
        "cat": pd.DataFrame(cat_rows),
        "r1": np.column_stack(r1_cols),
        "r2": np.column_stack(r2_cols),
        "p_daily": np.column_stack(p_cols),
        "tr": np.column_stack(tr_cols),
        "fechas_int": f_int,
        "cal_dt": cal_dt,
        "blq": blq,
        "dr": dr,
    }


def correr_wf_timing_desmediado_v5(
    uni: dict[str, Any],
    solo_no_equity: bool = False,
    origenes: tuple[int, ...] = tuple(range(2011, 2027)),
    k: int = 10,
    tope_activo: int = 2,
    tope_arq: int = 4,
    min_days: int = 160,
) -> dict[str, Any]:
    """Walk-forward anual Top-K por t causal (solo DESC+REP < origen) con topes por activo y arquetipo."""
    cat: pd.DataFrame = uni["cat"]
    R1: np.ndarray = uni["r1"]
    R2: np.ndarray = uni["r2"]
    P: np.ndarray = uni["p_daily"]
    TR: np.ndarray = uni["tr"]
    f: np.ndarray = uni["fechas_int"]
    cal_dt: pd.DatetimeIndex = uni["cal_dt"]
    dr: np.ndarray = uni["dr"]

    net1 = np.full(len(f), np.nan, dtype=np.float64)
    net2 = np.full(len(f), np.nan, dtype=np.float64)
    ops_dia = np.zeros(len(f), dtype=np.float64)
    act_dia = np.zeros(len(f), dtype=np.float64)

    act_arr = cat["asset_key"].to_numpy()
    arq_arr = cat["archetype"].to_numpy()
    acl_arr = cat["asset_class"].to_numpy()
    rn_arr = cat["rule_name"].to_numpy()
    sid_arr = cat["strat_id"].to_numpy()
    base_ok = np.ones(len(cat), dtype=bool)
    if solo_no_equity:
        base_ok &= (acl_arr != "Equity")

    selecciones: dict[int, list[dict]] = {}
    for y in origenes:
        org = int(y) * 10000 + 101
        hab = np.asarray([habilitada(rn, org) for rn in rn_arr], dtype=bool)
        row_is = (f < org) & dr
        st = compute_col_stats(R1, TR, row_is, f, min_days=min_days)
        cands = np.flatnonzero(base_ok & hab & st["ok"].to_numpy())
        if not len(cands):
            continue
        t_vals = st["t"].to_numpy()
        orden = cands[np.argsort(-t_vals[cands], kind="stable")]

        sel: list[int] = []
        por_act: dict[str, int] = {}
        por_arq: dict[str, int] = {}
        for j in orden:
            ak = str(act_arr[j])
            ar = str(arq_arr[j])
            if por_act.get(ak, 0) >= tope_activo or por_arq.get(ar, 0) >= tope_arq:
                continue
            sel.append(int(j))
            por_act[ak] = por_act.get(ak, 0) + 1
            por_arq[ar] = por_arq.get(ar, 0) + 1
            if len(sel) >= k:
                break

        if not sel:
            continue
        selecciones[int(y)] = [
            {
                "strat_id": str(sid_arr[j]),
                "rule_name": str(rn_arr[j]),
                "asset_key": str(act_arr[j]),
                "asset_class": str(acl_arr[j]),
                "archetype": str(arq_arr[j]),
                "t_is": round(float(t_vals[j]), 2),
            }
            for j in sel
        ]

        filas = (f // 10000 == int(y)) & dr
        if not filas.any():
            continue
        sub1 = R1[np.ix_(filas, sel)]
        sub2 = R2[np.ix_(filas, sel)]
        net1[filas] = np.nanmean(np.where(np.isfinite(sub1), sub1, 0.0), axis=1)
        net2[filas] = np.nanmean(np.where(np.isfinite(sub2), sub2, 0.0), axis=1)
        tr_sub = np.nan_to_num(TR[np.ix_(filas, sel)], nan=0.0)
        p_sub = np.nan_to_num(P[np.ix_(filas, sel)], nan=0.0)
        ops_dia[filas] = np.sum(tr_sub > 1e-6, axis=1).astype(np.float64)
        act_dia[filas] = (np.sum(np.abs(p_sub) > 1e-6, axis=1) > 0).astype(np.float64)

    return {
        "net_1x": pd.Series(net1, index=cal_dt),
        "net_2x": pd.Series(net2, index=cal_dt),
        "ops_por_dia": pd.Series(ops_dia, index=cal_dt),
        "dias_activos": pd.Series(act_dia, index=cal_dt),
        "selecciones": selecciones,
    }


def _frec_stats_v5(wf_res: dict[str, Any], idx_dr: pd.DatetimeIndex) -> dict[str, float]:
    ops_s = wf_res["ops_por_dia"].reindex(idx_dr, fill_value=0.0)
    act_s = wf_res["dias_activos"].reindex(idx_dr, fill_value=0.0)
    n_meses = max(int(idx_dr.to_period("M").nunique()), 1)
    return {
        "pct_dias_activos": round(float((act_s > 0.0).mean()) * 100.0, 1) if len(act_s) else 0.0,
        "ops_mes": round(float(ops_s.sum()) / n_meses, 1),
    }


def generar_familias_v5_dr(
    cme_dir: Path | None = None,
    primas_dir: Path | None = None,
    fecha_ini: str = "2011-01-01",
    fecha_fin: str = "2026-09-30",
) -> dict[str, Any]:
    """Construye las 2 variantes walk-forward V5 con sellado estricto A5 (HOLDOUT -> NaN)."""
    uni = construir_universo_desmediado_v5(cme_dir=cme_dir, primas_dir=primas_dir, fecha_fin=fecha_fin)
    wf_all = correr_wf_timing_desmediado_v5(uni, solo_no_equity=False)
    wf_no_eq = correr_wf_timing_desmediado_v5(uni, solo_no_equity=True)

    raw = {
        "FAM_MOTOR_TIMING_DESM_ALL": wf_all,
        "FAM_MOTOR_TIMING_DESM_NO_EQ": wf_no_eq,
    }
    s1 = {k: _sellar_a5(v["net_1x"], fecha_ini, fecha_fin) for k, v in raw.items()}
    s2 = {k: _sellar_a5(v["net_2x"], fecha_ini, fecha_fin) for k, v in raw.items()}
    df_1x = pd.DataFrame(s1).sort_index()
    df_2x = pd.DataFrame(s2).sort_index()
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in df_1x.index], index=df_1x.index)
    mask_dr = blq.isin(["DESC", "REP"])
    idx_dr = df_1x.index[mask_dr]
    frec = {k: _frec_stats_v5(v, idx_dr) for k, v in raw.items()}

    return {
        "df_1x": df_1x.where(mask_dr, np.nan),
        "df_2x": df_2x.where(mask_dr, np.nan),
        "blq": blq,
        "frecuencia": frec,
        "n_estrategias": int(len(uni["cat"])),
        "selecciones_2026": {
            "FAM_MOTOR_TIMING_DESM_ALL": wf_all["selecciones"].get(2026, []),
            "FAM_MOTOR_TIMING_DESM_NO_EQ": wf_no_eq["selecciones"].get(2026, []),
        },
    }
