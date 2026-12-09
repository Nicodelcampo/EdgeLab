"""Capa 2 de FABRICA_PRIMAS_PROP: generador modular de primas economicas ortogonales para props.

Reutiliza bloques extraidos de SQX/AlgoCloud/EdgeLab (`bloques_transferidos.py`), datos CME reales
(`data/m1nt8`), FX G10 y ETFs macro (`data/fabrica_primas_prop`).
Estrictamente causal (`shift(1)`), costos canonicos K34/K33 y sellado A5/TERMINAL (`HOLDOUT` -> `NaN`).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.metasimu.bloques_transferidos import (  # noqa: E402
    _linreg_slope_norm,
    _xsec_pesos_normalizados,
    reglas_d1_transferidas,
)
from edgelab.research import sqx_catalogo as Q  # noqa: E402
from m1_largo import cargar as cargar_m1  # noqa: E402

FX_PARES: tuple[str, ...] = ("EURUSD", "GBPUSD", "JPYUSD", "AUDUSD", "CADUSD", "CHFUSD", "NZDUSD")
ETFS_MACRO: tuple[str, ...] = ("SHY", "IEI", "IEF", "TLT", "GLD", "DBC", "SPY", "QQQ", "EFA", "EEM")
CME_NO_EQ: tuple[str, ...] = ("GC", "SI", "HG", "CL", "NG", "ZB", "ZN", "6E", "6B")
CME_EQ: tuple[str, ...] = ("ES", "NQ")
SQX_MEC_IDS: tuple[str, ...] = (
    "SQX_STOP_BB_HL_LS",
    "SQX_STOP_KC_ATR_LS",
    "SQX_STOP_NR7_BO_LS",
    "SQX_STOP_RANGE_BO_LS",
)

FRIC_FX_BPS = 4.0     # K33 declarado en PREREGISTRO: 4 bps RT base FX G10
FRIC_ETF_BPS = 3.0    # K33 declarado en PREREGISTRO: 3 bps RT base ETFs


def cargar_cme_d1_limpio(insts: tuple[str, ...], m1_dir: Path | None = None, fecha_fin: int = 20260930,
                         ajuste: str | None = None) -> dict[str, pd.DataFrame]:
    """Carga M1NT8 y arma barras diarias D1 de sesion CME cortadas <= fecha_fin (< 2026-10-01).

    K68 (corregido el 2026-12-09, K71): las familias tienen posiciones de varios días, así que el continuo se ajusta por roll
    (`roll_nt8.ajustar`, modo `ajuste`, por defecto «razon»). `ajuste="ninguno"` reproduce las cifras viejas (sólo para sensibilidad)."""
    from edgelab.metasimu.roll_nt8 import ajustar, detectar_rolls
    ajuste = "razon" if ajuste is None else ajuste
    if fecha_fin >= 20261001:
        raise ValueError(f"Violacion TERMINAL en fecha_fin={fecha_fin}")
    base = str(m1_dir or (ROOT / "data/m1nt8"))
    out: dict[str, pd.DataFrame] = {}
    for inst in insts:
        D = cargar_m1(inst, base)
        if ajuste != "ninguno":
            D = ajustar(D, detectar_rolls(D, inst), modo=ajuste)
        B = Q.barras_desde_m1(D, "D1")
        del D
        B = B[B["fecha"] <= fecha_fin].copy()
        B.index = pd.to_datetime(B["fecha"].astype(str), format="%Y%m%d")
        out[inst] = B[["o", "h", "l", "c", "v", "fecha"]]
    return out


def cargar_primas_yahoo_limpio(primas_dir: Path | None = None, fecha_fin: int = 20260930) -> dict[str, pd.DataFrame]:
    """Carga los 17 activos FX G10 + ETFs macro cortados <= fecha_fin (< 2026-10-01)."""
    if fecha_fin >= 20261001:
        raise ValueError(f"Violacion TERMINAL en fecha_fin={fecha_fin}")
    base = primas_dir or (ROOT / "data/fabrica_primas_prop")
    out: dict[str, pd.DataFrame] = {}
    for sym in (*FX_PARES, *ETFS_MACRO):
        fp = base / f"{sym}.parquet"
        if not fp.exists():
            continue
        df = pd.read_parquet(fp)
        df.index = pd.to_datetime(df.index).tz_localize(None).normalize()
        if "fecha" not in df.columns:
            df["fecha"] = df.index.strftime("%Y%m%d").astype(np.int64)
        df = df.loc[df["fecha"] <= fecha_fin, ["o", "h", "l", "c", "v", "fecha"]].sort_index()
        out[sym] = df
    return out


def aplicar_posiciones_y_costos_d1(
    ret_df: pd.DataFrame,
    pos_df: pd.DataFrame,
    fric_rt_df: pd.DataFrame | float,
    mult_costo: float = 1.0,
) -> pd.Series:
    """Evalua pesos causales decididos al cierre t-1 sobre retornos del dia t (sin look-ahead)."""
    pos_eff = pos_df.shift(1).fillna(0.0)
    turn = pos_eff.diff().abs().fillna(pos_eff.abs())
    pnl_br = (pos_eff * ret_df.fillna(0.0)).sum(axis=1)
    if isinstance(fric_rt_df, (int, float)):
        cost = (0.5 * float(fric_rt_df) * mult_costo * turn).sum(axis=1)
    else:
        cost = (0.5 * mult_costo * turn * fric_rt_df.reindex_like(turn).ffill().fillna(0.0)).sum(axis=1)
    return pnl_br - cost


def _cme_fric_pct_df(cme_bars: dict[str, pd.DataFrame], idx: pd.DatetimeIndex) -> pd.DataFrame:
    cols = {}
    with costos.estimados_permitidos("FABRICA_PRIMAS_PROP: K33 CME estimados declarados"):
        for inst, df in cme_bars.items():
            fr_pts = float(costos.friccion_rt_puntos(inst, "base"))
            c_ser = df["c"].reindex(idx).ffill().clip(lower=1e-6)
            cols[inst] = fr_pts / c_ser
    return pd.DataFrame(cols, index=idx)


def _calendario_pos_desde_fin(idx: pd.DatetimeIndex) -> np.ndarray:
    ym = idx.to_period("M")
    out = np.zeros(len(idx), dtype=np.int32)
    for m in ym.unique():
        ix = np.flatnonzero(ym == m)
        out[ix] = np.arange(len(ix), 0, -1)
    return out


def _es_pre_feriado_us(idx_equity: pd.DatetimeIndex) -> pd.Series:
    """Detecta dias habiles previos a feriado bursatil US sobre el calendario real de SPY/ES."""
    fechas = idx_equity.sort_values()
    d = pd.Series(fechas)
    gap = (d.shift(-1) - d).dt.days.fillna(1).astype(int)
    dow = d.dt.dayofweek
    # Dia normal: Lun-Jue gap=1, Vie gap=3. Si gap > esperado => dia siguiente es feriado US
    pre_hol = ((dow < 4) & (gap > 1)) | ((dow == 4) & (gap > 3))
    return pd.Series(pre_hol.to_numpy(dtype=bool), index=fechas)


def generar_familia_calendario(
    cme_bars: dict[str, pd.DataFrame],
    yahoo_bars: dict[str, pd.DataFrame],
    cboe_df: pd.DataFrame | None = None,
) -> dict[str, pd.Series]:
    """Familia 1: Canasta 1/vol de 3 flujos institucionales de calendario (Tesoros fin de mes, Pre-Feriado, Fin de Trimestre)."""
    cal_etf = yahoo_bars["SPY"].index
    # Tasa libre de riesgo diaria para medir ETFs en exceso de caja (K66)
    rf_day = pd.Series(0.0, index=cal_etf)
    if cboe_df is not None and "risk_free_dtb3_prev" in cboe_df.columns:
        cb = cboe_df["risk_free_dtb3_prev"].copy()
        cb.index = pd.to_datetime(cb.index).tz_localize(None).normalize()
        rf_day = (cb.reindex(cal_etf).ffill().fillna(0.0) / 25200.0).clip(lower=0.0)

    # Retornos diarios simples de Tesoros (CME exceso puro + ETFs menos rf_day K66)
    bond_etfs = [s for s in ("SHY", "IEI", "IEF", "TLT") if s in yahoo_bars]
    bond_fut = [s for s in ("ZB", "ZN") if s in cme_bars]
    eq_etfs = [s for s in ("SPY", "QQQ") if s in yahoo_bars]
    eq_fut = [s for s in ("ES", "NQ") if s in cme_bars]

    # Construir retornos y fricciones alineados por clase
    def _prep(syms_y: list[str], syms_c: list[str], idx_target: pd.DatetimeIndex) -> tuple[pd.DataFrame, pd.DataFrame]:
        rets, frics = {}, {}
        for s in syms_y:
            c = yahoo_bars[s]["c"].reindex(idx_target).ffill()
            rets[s] = c.pct_change().clip(-0.20, 0.20) - rf_day.reindex(idx_target).fillna(0.0)
            frics[s] = pd.Series(FRIC_ETF_BPS / 1e4, index=idx_target)
        f_cme = _cme_fric_pct_df({k: cme_bars[k] for k in syms_c}, idx_target)
        for s in syms_c:
            c = cme_bars[s]["c"].reindex(idx_target).ffill()
            rets[s] = c.pct_change().clip(-0.20, 0.20)
            frics[s] = f_cme[s]
        return pd.DataFrame(rets, index=idx_target), pd.DataFrame(frics, index=idx_target)

    # Sub-flujo A: Tesoros Fin de Mes (ultimos 3 dias habiles)
    ret_b, fr_b = _prep(bond_etfs, bond_fut, cal_etf)
    vol_b = ret_b.rolling(63, min_periods=20).std().clip(lower=1e-4)
    pos_fin = _calendario_pos_desde_fin(cal_etf)
    # Condicion al cierre t-1: quedan 4, 3 o 2 dias -> al dia siguiente t quedan 3, 2 o 1 dias
    sig_tom_b = pd.DataFrame(0.0, index=cal_etf, columns=ret_b.columns)
    w_b_inv = (1.0 / vol_b).div((1.0 / vol_b).sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0)
    mask_tom = np.isin(pos_fin, (4, 3, 2))
    sig_tom_b.loc[mask_tom] = w_b_inv.loc[mask_tom]
    s_tom_1x = aplicar_posiciones_y_costos_d1(ret_b, sig_tom_b, fr_b, 1.0)
    s_tom_2x = aplicar_posiciones_y_costos_d1(ret_b, sig_tom_b, fr_b, 2.0)

    # Sub-flujo B: Pre-Feriado EE.UU. en Equity (SPY, QQQ, ES, NQ)
    ret_e, fr_e = _prep(eq_etfs, eq_fut, cal_etf)
    vol_e = ret_e.rolling(63, min_periods=20).std().clip(lower=1e-4)
    w_e_inv = (1.0 / vol_e).div((1.0 / vol_e).sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0)
    pre_hol = _es_pre_feriado_us(cal_etf)
    # Al cierre de t-1 sabemos si manana (t) es pre-feriado US
    cond_pre_hol_t_minus_1 = pre_hol.shift(-1, fill_value=False).to_numpy(dtype=bool)
    sig_hol = pd.DataFrame(0.0, index=cal_etf, columns=ret_e.columns)
    sig_hol.loc[cond_pre_hol_t_minus_1] = w_e_inv.loc[cond_pre_hol_t_minus_1]
    s_hol_1x = aplicar_posiciones_y_costos_d1(ret_e, sig_hol, fr_e, 1.0)
    s_hol_2x = aplicar_posiciones_y_costos_d1(ret_e, sig_hol, fr_e, 2.0)

    # Sub-flujo C: Rebalanceo Fin de Trimestre en Bonos (Mar, Jun, Sep, Dic ultimos 3 dias habiles)
    mes_cal = cal_etf.month.to_numpy()
    mask_qtr = np.isin(mes_cal, (3, 6, 9, 12)) & np.isin(pos_fin, (4, 3, 2))
    sig_qtr = pd.DataFrame(0.0, index=cal_etf, columns=ret_b.columns)
    sig_qtr.loc[mask_qtr] = w_b_inv.loc[mask_qtr]
    s_qtr_1x = aplicar_posiciones_y_costos_d1(ret_b, sig_qtr, fr_b, 1.0)
    s_qtr_2x = aplicar_posiciones_y_costos_d1(ret_b, sig_qtr, fr_b, 2.0)

    # Ensamble causal 1/vol de los 3 sub-flujos (volatilidad realizada rolling 126d en dias previos)
    df1 = pd.concat([s_tom_1x, s_hol_1x, s_qtr_1x], axis=1)
    df2 = pd.concat([s_tom_2x, s_hol_2x, s_qtr_2x], axis=1)
    v_sub = df1.rolling(126, min_periods=30).std().shift(1).clip(lower=1e-5)
    w_sub = (1.0 / v_sub).div((1.0 / v_sub).sum(axis=1).replace(0, np.nan), axis=0).fillna(1.0 / 3.0)
    return {
        "net_1x": (df1 * w_sub).sum(axis=1),
        "net_2x": (df2 * w_sub).sum(axis=1),
    }


def _generar_xsec_algocloud_df(
    bars_dict: dict[str, pd.DataFrame],
    fric_df_or_const: pd.DataFrame | float,
    k_legs: int = 2,
    reb_cada: int = 5,
) -> dict[str, pd.Series]:
    """Familia XSEC reutilizando exactamente _xsec_pesos_normalizados y los 3 scores de AlgoCloud."""
    keys = sorted(bars_dict.keys())
    idx = pd.DatetimeIndex(sorted({d for df in bars_dict.values() for d in df.index}))
    C_df = pd.DataFrame({k: bars_dict[k]["c"].reindex(idx).ffill() for k in keys}, index=idx)
    R_df = C_df.pct_change().clip(-0.25, 0.25)
    vol30 = (R_df.rolling(30, min_periods=15).std() * np.sqrt(252.0)).clip(lower=0.05)
    inv_vol = 1.0 / vol30

    sc_roc = 0.5 * (C_df / C_df.shift(21) - 1.0) + 0.5 * (C_df / C_df.shift(63) - 1.0)
    sc_lin = _linreg_slope_norm(C_df, w=20)
    sc_rel = C_df / C_df.rolling(63, min_periods=40).mean() - 1.0

    p1x, p2x = [], []
    for sc in (sc_roc, sc_lin, sc_rel):
        W = _xsec_pesos_normalizados(sc, inv_vol, k=k_legs, reb_cada=reb_cada)
        p1x.append(aplicar_posiciones_y_costos_d1(R_df, W, fric_df_or_const, 1.0))
        p2x.append(aplicar_posiciones_y_costos_d1(R_df, W, fric_df_or_const, 2.0))

    return {
        "net_1x": pd.concat(p1x, axis=1).mean(axis=1),
        "net_2x": pd.concat(p2x, axis=1).mean(axis=1),
    }


def generar_familia_sqx_bloques(cme_no_eq: dict[str, pd.DataFrame]) -> dict[str, pd.Series]:
    """Familia 4: Canasta 1/vol de los 4 bloques SQX STOP D1 extraidos sobre los 9 futuros CME no-equity."""
    idx = pd.DatetimeIndex(sorted({d for df in cme_no_eq.values() for d in df.index}))
    fric_cme = _cme_fric_pct_df(cme_no_eq, idx)
    streams_1x, streams_2x = [], []

    for inst, df_inst in sorted(cme_no_eq.items()):
        ret_s = df_inst["c"].reindex(idx).ffill().pct_change().clip(-0.25, 0.25)
        vol20 = ret_s.rolling(20, min_periods=15).std().clip(lower=1e-4)
        fr_s = fric_cme[inst]
        reglas = reglas_d1_transferidas(df_inst, inst, solo_habilitados=False)
        for rname, _, _, _, _, _, pos in reglas:
            if rname not in SQX_MEC_IDS:
                continue
            pos_al = pos.reindex(idx).fillna(0.0) / vol20
            pos_df = pd.DataFrame({inst: pos_al})
            r_df = pd.DataFrame({inst: ret_s})
            f_df = pd.DataFrame({inst: fr_s})
            streams_1x.append(aplicar_posiciones_y_costos_d1(r_df, pos_df, f_df, 1.0))
            streams_2x.append(aplicar_posiciones_y_costos_d1(r_df, pos_df, f_df, 2.0))

    m1 = pd.concat(streams_1x, axis=1)
    m2 = pd.concat(streams_2x, axis=1)
    return {"net_1x": m1.mean(axis=1), "net_2x": m2.mean(axis=1)}


def generar_familia_cta_no_eq_fx(
    cme_no_eq: dict[str, pd.DataFrame],
    fx_bars: dict[str, pd.DataFrame],
) -> dict[str, pd.Series]:
    """Familia 5: Tendencia CTA multi-horizonte (21/63/126/252d, reb 5d, 1/vol) en CME no-equity + FX G10."""
    todos = {**cme_no_eq, **fx_bars}
    idx = pd.DatetimeIndex(sorted({d for df in todos.values() for d in df.index}))
    C_df = pd.DataFrame({k: todos[k]["c"].reindex(idx).ffill() for k in sorted(todos)}, index=idx)
    R_df = C_df.pct_change().clip(-0.25, 0.25)
    vol30 = R_df.rolling(30, min_periods=15).std().clip(lower=1e-4)

    sig_sum = sum(np.sign(C_df / C_df.shift(lb) - 1.0) for lb in (21, 63, 126, 252)) / 4.0
    pos_raw = sig_sum.iloc[::5].reindex(idx).ffill().fillna(0.0)
    pos_scaled = pos_raw / vol30
    # Normalizar exposicion bruta a unidad comparable
    n_act = pos_scaled.notna().sum(axis=1).clip(lower=1)
    pos_norm = pos_scaled.div(n_act, axis=0)

    fric_cme = _cme_fric_pct_df(cme_no_eq, idx)
    fric_all = pd.DataFrame(FRIC_FX_BPS / 1e4, index=idx, columns=C_df.columns)
    for col in fric_cme.columns:
        fric_all[col] = fric_cme[col]

    return {
        "net_1x": aplicar_posiciones_y_costos_d1(R_df, pos_norm, fric_all, 1.0),
        "net_2x": aplicar_posiciones_y_costos_d1(R_df, pos_norm, fric_all, 2.0),
    }


def _sellar_a5(s: pd.Series, fecha_ini: str = "2011-01-01", fecha_fin: str = "2026-09-30") -> pd.Series:
    sub = s.loc[(s.index >= pd.Timestamp(fecha_ini)) & (s.index <= pd.Timestamp(fecha_fin))].copy()
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in sub.index], index=sub.index)
    return sub.where(blq.isin(["DESC", "REP"]), np.nan)


def generar_todas_familias_dr(
    cme_dir: Path | None = None,
    primas_dir: Path | None = None,
    fecha_ini: str = "2011-01-01",
    fecha_fin: str = "2026-09-30",
) -> dict[str, Any]:
    """Construye las 5 familias ortogonales y entrega series selladas A5 (HOLDOUT -> NaN)."""
    cme_all = cargar_cme_d1_limpio((*CME_NO_EQ, *CME_EQ), m1_dir=cme_dir, fecha_fin=int(fecha_fin.replace("-", "")))
    yahoo_all = cargar_primas_yahoo_limpio(primas_dir=primas_dir, fecha_fin=int(fecha_fin.replace("-", "")))
    cboe_p = (cme_dir or (ROOT / "data/m1nt8")) / "cboe_volatility_daily.parquet"
    cboe_df = pd.read_parquet(cboe_p) if cboe_p.exists() else None

    cme_no_eq = {k: cme_all[k] for k in CME_NO_EQ if k in cme_all}
    fx_bars = {k: yahoo_all[k] for k in FX_PARES if k in yahoo_all}
    idx_cme = pd.DatetimeIndex(sorted({d for df in cme_no_eq.values() for d in df.index}))
    fric_cme = _cme_fric_pct_df(cme_no_eq, idx_cme)

    fams_raw = {
        "FAM_CALENDARIO_FLUJOS": generar_familia_calendario(cme_all, yahoo_all, cboe_df),
        "FAM_XSEC_FX_G10": _generar_xsec_algocloud_df(fx_bars, FRIC_FX_BPS / 1e4, k_legs=2, reb_cada=5),
        "FAM_XSEC_CME_NO_EQ": _generar_xsec_algocloud_df(cme_no_eq, fric_cme, k_legs=2, reb_cada=5),
        "FAM_SQX_BLOQUES_NO_EQ": generar_familia_sqx_bloques(cme_no_eq),
        "FAM_CTA_TREND_NO_EQ_FX": generar_familia_cta_no_eq_fx(cme_no_eq, fx_bars),
    }

    series_1x = {k: _sellar_a5(v["net_1x"], fecha_ini, fecha_fin) for k, v in fams_raw.items()}
    series_2x = {k: _sellar_a5(v["net_2x"], fecha_ini, fecha_fin) for k, v in fams_raw.items()}
    df_1x = pd.DataFrame(series_1x).sort_index()
    df_2x = pd.DataFrame(series_2x).sort_index()
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in df_1x.index], index=df_1x.index)
    # Garantizar NaN en cualquier dia fuera de DESC/REP
    mask_dr = blq.isin(["DESC", "REP"])
    df_1x = df_1x.where(mask_dr, np.nan)
    df_2x = df_2x.where(mask_dr, np.nan)

    return {"df_1x": df_1x, "df_2x": df_2x, "blq": blq}


def corr_cola_izquierda_5pct(s_cand: pd.Series, s_anchor: pd.Series) -> float:
    """Correlacion condicionada al 5% de peores dias del ancla (proteccion DLL prop)."""
    df = pd.concat([s_cand, s_anchor], axis=1).dropna()
    if len(df) < 40:
        return 0.0
    a = df.iloc[:, 1]
    q05 = float(a.quantile(0.05))
    tail = df[a <= q05]
    if len(tail) < 5 or float(tail.iloc[:, 0].std(ddof=1)) <= 1e-12 or float(tail.iloc[:, 1].std(ddof=1)) <= 1e-12:
        return 0.0
    return round(float(tail.iloc[:, 0].corr(tail.iloc[:, 1])), 4)


def _metricas_tamiz(s1: pd.Series, s2: pd.Series, anchor: pd.Series, n_placebos: int = 50, seed: int = 20261206) -> dict[str, Any]:
    a1 = s1.dropna()
    a2 = s2.reindex(a1.index).fillna(0.0)
    n = len(a1)
    if n < 30:
        return {"dias": n, "sh": 0.0, "sh_2x": 0.0, "t": 0.0, "pct_meses_pos": 0.0, "racha": 0, "p_placebo": 1.0, "corr_norm": 0.0, "corr_cola_izq": 0.0}
    arr1 = a1.to_numpy(dtype=np.float64)
    arr2 = a2.to_numpy(dtype=np.float64)
    sd1 = max(float(np.std(arr1, ddof=1)), 1e-12)
    sd2 = max(float(np.std(arr2, ddof=1)), 1e-12)
    sh1 = (float(np.mean(arr1)) / sd1) * math.sqrt(252.0)
    sh2 = (float(np.mean(arr2)) / sd2) * math.sqrt(252.0)
    t_st = float(np.mean(arr1)) / (sd1 / math.sqrt(n))

    mens = a1.groupby(a1.index.to_period("M")).sum()
    pct_m = float((mens > 0).mean() * 100.0) if len(mens) else 0.0
    racha, max_r = 0, 0
    for v in mens:
        if v <= 0:
            racha += 1
            max_r = max(max_r, racha)
        else:
            racha = 0

    rng = np.random.default_rng(seed)
    blk = 10
    nb = max(1, (n + blk - 1) // blk)
    nulls = []
    for _ in range(n_placebos):
        perm = arr1 * np.repeat(rng.choice(np.array([-1.0, 1.0]), size=nb), blk)[:n]
        sdp = max(float(np.std(perm, ddof=1)), 1e-12)
        nulls.append((float(np.mean(perm)) / sdp) * math.sqrt(252.0))
    p_plac = (sum(1 for x in nulls if x >= sh1) + 1.0) / (n_placebos + 1.0)

    al = pd.concat([a1, anchor], axis=1).dropna()
    c_norm = round(float(al.iloc[:, 0].corr(al.iloc[:, 1])), 4) if len(al) >= 30 and float(al.iloc[:, 0].std()) > 0 else 0.0
    c_tail = corr_cola_izquierda_5pct(a1, anchor)
    return {
        "dias": int(n),
        "sh": round(sh1, 3),
        "sh_2x": round(sh2, 3),
        "t": round(t_st, 2),
        "pct_meses_pos": round(pct_m, 1),
        "racha": int(max_r),
        "p_placebo": round(float(p_plac), 4),
        "corr_norm": c_norm,
        "corr_cola_izq": c_tail,
    }


def tamizar_y_empaquetar_prop(
    df_1x: pd.DataFrame,
    df_2x: pd.DataFrame,
    blq: pd.Series,
    anchor: pd.Series,
) -> dict[str, Any]:
    """Tamiza causalmente sobre DESC (Sh>0.15, Sh_2x>0, |corr_cola|<=0.25) y asigna banda C1-C4."""
    m_desc = blq == "DESC"
    m_rep = blq == "REP"
    m_dr = blq.isin(["DESC", "REP"])

    diagnostico: dict[str, dict] = {}
    sobreviven: list[str] = []
    pesos_conf: dict[str, float] = {}

    for col in df_1x.columns:
        st_desc = _metricas_tamiz(df_1x.loc[m_desc, col], df_2x.loc[m_desc, col], anchor.reindex(df_1x.index).loc[m_desc])
        st_rep = _metricas_tamiz(df_1x.loc[m_rep, col], df_2x.loc[m_rep, col], anchor.reindex(df_1x.index).loc[m_rep])
        st_dr = _metricas_tamiz(df_1x.loc[m_dr, col], df_2x.loc[m_dr, col], anchor.reindex(df_1x.index).loc[m_dr])
        pasa = bool(st_desc["sh"] > 0.15 and st_desc["sh_2x"] > 0.0 and abs(st_desc["corr_cola_izq"]) <= 0.25)
        banda = "C4_DESCARTE"
        mult_c = 0.0
        if pasa:
            sobreviven.append(col)
            if st_desc["sh"] >= 0.45 and st_desc["p_placebo"] <= 0.10:
                banda, mult_c = "C1_ALTA", 1.0
            elif st_desc["sh"] >= 0.25:
                banda, mult_c = "C2_MEDIA", 0.60
            else:
                banda, mult_c = "C3_ACTIVA", 0.35
            pesos_conf[col] = mult_c

        diagnostico[col] = {
            "pasa_tamiz_desc": pasa,
            "banda_confianza": banda,
            "mult_confianza": mult_c,
            "DESC": st_desc,
            "REP": st_rep,
            "DR": st_dr,
        }

    return {"diagnostico": diagnostico, "sobreviven": sobreviven, "pesos_conf": pesos_conf}


def _evaluar_sl_tp_d1_k40(
    o: np.ndarray,
    h: np.ndarray,
    l: np.ndarray,
    c: np.ndarray,
    sig_prev: np.ndarray,
    atr20_prev: np.ndarray,
    fric_pts: float,
    sl_mult: float = 2.0,
    tp_mult: float = 1.0,
    max_hold: int = 15,
) -> tuple[np.ndarray, np.ndarray]:
    """Ejecuta entradas D1 en Open[t] segun sig_prev[t] con K40 SL > TP y MTM diario en R."""
    n = len(o)
    mtm = np.zeros(n, dtype=np.float64)
    low = np.zeros(n, dtype=np.float64)
    side = 0
    i0 = -1
    ent = 0.0
    rg = 0.0
    sl_px = 0.0
    tp_px = 0.0
    fric_r = 0.0

    for t in range(1, n):
        if side == 0:
            s_dir = int(np.sign(sig_prev[t])) if np.isfinite(sig_prev[t]) else 0
            a20 = atr20_prev[t]
            if s_dir != 0 and np.isfinite(a20) and a20 > 0.0:
                side = s_dir
                i0 = t
                ent = o[t]
                rg = sl_mult * a20
                fric_r = fric_pts / rg
                sl_px = ent - side * rg
                tp_px = ent + side * (tp_mult * a20)
                # Misma barra de entrada (K40: SL antes que TP)
                ex_px = np.nan
                if (side == 1 and l[t] <= sl_px) or (side == -1 and h[t] >= sl_px):
                    ex_px = sl_px
                elif (side == 1 and h[t] >= tp_px) or (side == -1 and l[t] <= tp_px):
                    ex_px = tp_px
                if np.isfinite(ex_px):
                    r_tr = side * (ex_px - ent) / rg - fric_r
                    adv = side * ((l[t] if side == 1 else h[t]) - ent) / rg - fric_r
                    mtm[t] += r_tr
                    low[t] += min(r_tr, adv)
                    side = 0
                else:
                    mtm[t] += side * (c[t] - ent) / rg - fric_r
                    adv = side * ((l[t] if side == 1 else h[t]) - ent) / rg - fric_r
                    low[t] += min(mtm[t], adv)
            continue

        # Posicion abierta desde i0 (< t): calcular MTM desde cierre t-1 (v_prev = side*(c[t-1]-ent)/rg - fric_r)
        v_prev = side * (c[t - 1] - ent) / rg - fric_r
        ex_px = np.nan
        # K40 gap-open SL primero, luego gap TP, luego SL intrabarra, luego TP intrabarra, luego max_hold
        if (side == 1 and o[t] <= sl_px) or (side == -1 and o[t] >= sl_px):
            ex_px = o[t]
        elif (side == 1 and o[t] >= tp_px) or (side == -1 and o[t] <= tp_px):
            ex_px = o[t]
        elif (side == 1 and l[t] <= sl_px) or (side == -1 and h[t] >= sl_px):
            ex_px = sl_px
        elif (side == 1 and h[t] >= tp_px) or (side == -1 and l[t] <= tp_px):
            ex_px = tp_px
        elif (t - i0 + 1) >= max_hold:
            ex_px = c[t]

        if np.isfinite(ex_px):
            v_curr = side * (ex_px - ent) / rg - fric_r
            dv = v_curr - v_prev
            adv = side * ((l[t] if side == 1 else h[t]) - c[t - 1]) / rg
            mtm[t] += dv
            low[t] += min(dv, adv)
            side = 0
        else:
            v_curr = side * (c[t] - ent) / rg - fric_r
            dv = v_curr - v_prev
            adv = side * ((l[t] if side == 1 else h[t]) - c[t - 1]) / rg
            mtm[t] += dv
            low[t] += min(dv, adv)

    return mtm, low


def diagnostico_rr_prop_sqx(
    cme_no_eq: dict[str, pd.DataFrame],
    fecha_ini: str = "2011-01-01",
    fecha_fin: str = "2026-09-30",
) -> dict[str, dict[str, pd.Series]]:
    """Diagnostico exploratorio en DESC: compara RR negativo (0.5:1), 1:1 y 2:1 en bloques SQX D1."""
    idx = pd.DatetimeIndex(sorted({d for df in cme_no_eq.values() for d in df.index}))
    idx = idx[(idx >= pd.Timestamp(fecha_ini)) & (idx <= pd.Timestamp(fecha_fin))]
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in idx], index=idx)
    m_desc = blq == "DESC"

    perfiles = (("RR_05_1", 2.0, 1.0), ("RR_10_1", 2.0, 2.0), ("RR_20_1", 2.0, 4.0))
    out: dict[str, dict[str, pd.Series]] = {}

    with costos.estimados_permitidos("FABRICA_PRIMAS_PROP: K33 diag RR"):
        fr_map = {inst: float(costos.friccion_rt_puntos(inst, "base")) for inst in cme_no_eq}

    for pname, sl_m, tp_m in perfiles:
        mtm_list, low_list = [], []
        for inst, df_inst in sorted(cme_no_eq.items()):
            o = df_inst["o"].to_numpy(dtype=np.float64)
            h = df_inst["h"].to_numpy(dtype=np.float64)
            l = df_inst["l"].to_numpy(dtype=np.float64)
            c = df_inst["c"].to_numpy(dtype=np.float64)
            prev_c = np.r_[c[0], c[:-1]]
            tr = np.maximum(h - l, np.maximum(np.abs(h - prev_c), np.abs(l - prev_c)))
            atr20_prev = pd.Series(tr, index=df_inst.index).rolling(20, min_periods=20).mean().shift(1).to_numpy(dtype=np.float64)

            reglas = reglas_d1_transferidas(df_inst, inst, solo_habilitados=False)
            for rname, _, _, _, _, _, pos in reglas:
                if rname not in SQX_MEC_IDS:
                    continue
                sig_prev = pos.shift(1).fillna(0.0).to_numpy(dtype=np.float64)
                mtm, low = _evaluar_sl_tp_d1_k40(o, h, l, c, sig_prev, atr20_prev, fr_map[inst], sl_m, tp_m, 15)
                s_m = pd.Series(mtm, index=df_inst.index).reindex(idx).fillna(0.0)
                s_l = pd.Series(low, index=df_inst.index).reindex(idx).fillna(0.0)
                mtm_list.append(s_m)
                low_list.append(s_l)

        p_m = pd.concat(mtm_list, axis=1).mean(axis=1).loc[m_desc]
        p_l = pd.concat(low_list, axis=1).mean(axis=1).loc[m_desc]
        out[pname] = {"mtm": p_m, "low": p_l}
    return out

# K68: ajusta — cargar_cme_d1_limpio ajusta por razón con edgelab.metasimu.roll_nt8 (K71)
