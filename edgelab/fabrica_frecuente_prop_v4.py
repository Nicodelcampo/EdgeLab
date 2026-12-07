"""Tanda 4 de FABRICA_PRIMAS_PROP: 5 familias frecuentes (>=50-100% dias activos) ortogonales para props.

Familias:
  1. FAM_INTRA_ON_FADE_RRNEG   : M1 sin_overnight (GC, ZB, ZN, 6E, 6B) fade >= 0.30*ATR a las 08:20 ET,
                                 RR negativo (SL 1.50*ATR, TP 0.75*ATR), salida 15:00 ET vía K40.
  2. FAM_INTRA_LONDON_FIX_FX   : M1 sin_overnight (6E, 6B) fade mov Londres-NY 03:00->08:30 ET >= 0.25*ATR,
                                 RR negativo (SL 1.50*ATR, TP 0.75*ATR), salida 15:55 ET vía K40.
  3. FAM_INTRA_NOISE_BAND_NO_EQ: M1 sin_overnight (GC, CL, ZB, 6E) banda de ruido Zarattini causal 14s
                                 (CL open 09:00 ET; resto 08:30 ET; SL 1.0*ATR sin TP, salida 15:55 ET).
  4. FAM_BONOS_METALES_MOM_ACTIVO: rotacion 3d en exceso de caja sobre {TLT, IEF, GLD, DBC, HYG, LQD}.
  5. FAM_FX_G10_TREND_ACTIVO   : tendencia multi-horizonte 3d (10/21/63d) en los 7 pares FX G10.

Todas estrictamente causales, exceso de caja K66, costos canonicos K34/K33, tamiz |corr_normal_DESC| <= 0.30
y HOLDOUT A5 / TERMINAL >= 2026-10-01 -> NaN.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from numba import njit

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab import costos  # noqa: E402
from edgelab.fabrica_primas_prop import (  # noqa: E402
    FRIC_ETF_BPS,
    FRIC_FX_BPS,
    FX_PARES,
    _sellar_a5,
    aplicar_posiciones_y_costos_d1,
)
from edgelab.fabrica_primas_prop_v2 import _rf_diaria  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.motor_prop_retiros import _ejecutar_salida_k40  # noqa: E402
from edgelab.research.m1_intradia import leer_m1nt8  # noqa: E402

M1_V4_INSTS: tuple[str, ...] = ("GC", "CL", "ZB", "ZN", "6E", "6B")
ON_FADE_INSTS: tuple[str, ...] = ("GC", "ZB", "ZN", "6E", "6B")
LONDON_FX_INSTS: tuple[str, ...] = ("6E", "6B")
NOISE_BAND_INSTS: tuple[str, ...] = ("GC", "CL", "ZB", "6E")
BONOS_METALES_ETFS: tuple[str, ...] = ("TLT", "IEF", "GLD", "DBC", "HYG", "LQD")
TODOS_YAHOO_V4: tuple[str, ...] = tuple(dict.fromkeys((*FX_PARES, "SHY", *BONOS_METALES_ETFS)))


def _cargar_yahoo_v4(primas_dir: Path | None = None, fecha_fin: int = 20260930) -> dict[str, pd.DataFrame]:
    if fecha_fin >= 20261001:
        raise ValueError(f"Violacion TERMINAL en fecha_fin={fecha_fin}")
    base = primas_dir or (ROOT / "data/fabrica_primas_prop")
    out: dict[str, pd.DataFrame] = {}
    for sym in TODOS_YAHOO_V4:
        fp = base / f"{sym}.parquet"
        if not fp.exists():
            continue
        df = pd.read_parquet(fp)
        df.index = pd.to_datetime(df.index).tz_localize(None).normalize()
        if "fecha" not in df.columns:
            df["fecha"] = df.index.strftime("%Y%m%d").astype(np.int64)
        out[sym] = df.loc[df["fecha"] <= fecha_fin, ["o", "h", "l", "c", "v", "fecha"]].sort_index()
    return out


def _prep_sesiones_m1(df_m1: pd.DataFrame) -> dict[str, Any]:
    """Prepara arrays M1 por sesion CME (< 2026-10-01) y variables causales previas (ATR20, cierre RTH)."""
    ny = pd.DatetimeIndex(df_m1.index).tz_localize(None)
    ses_dt = (ny + pd.Timedelta(hours=6)).normalize()
    keep = (ny < pd.Timestamp("2026-10-01")) & (ses_dt < pd.Timestamp("2026-10-01"))
    sub = df_m1.loc[keep]
    ny_s = ny[keep]
    ses_dt_s = ses_dt[keep]
    ses_int = (
        ses_dt_s.year.to_numpy(dtype=np.int64) * 10000
        + ses_dt_s.month.to_numpy(dtype=np.int64) * 100
        + ses_dt_s.day.to_numpy(dtype=np.int64)
    )
    min_ses = (
        ((ny_s.hour.to_numpy(dtype=np.int64) - 18) % 24) * 60
        + ny_s.minute.to_numpy(dtype=np.int64)
    )

    o = sub["o"].to_numpy(dtype=np.float64)
    h = sub["h"].to_numpy(dtype=np.float64)
    l = sub["l"].to_numpy(dtype=np.float64)
    c = sub["c"].to_numpy(dtype=np.float64)

    changes = np.flatnonzero(np.diff(ses_int) != 0) + 1
    ses_start = np.r_[0, changes].astype(np.int64)
    ses_end = np.r_[changes, len(ses_int)].astype(np.int64)
    ses_ids = ses_int[ses_start]
    ses_dates = pd.to_datetime(ses_ids.astype(str), format="%Y%m%d")
    n_ses = len(ses_ids)

    ses_rng = np.empty(n_ses, dtype=np.float64)
    rth_cl = np.full(n_ses, np.nan, dtype=np.float64)
    for s in range(n_ses):
        b0, b1 = int(ses_start[s]), int(ses_end[s])
        ses_rng[s] = float(np.max(h[b0:b1]) - np.min(l[b0:b1]))
        idx_rth = np.flatnonzero((min_ses[b0:b1] >= 930) & (min_ses[b0:b1] <= 1320))
        if len(idx_rth):
            rth_cl[s] = c[b0 + int(idx_rth[-1])]

    s_rng_pd = pd.Series(ses_rng)
    atr20_prev = s_rng_pd.rolling(20, min_periods=20).mean().shift(1).to_numpy(dtype=np.float64)
    prev_rth_close = pd.Series(rth_cl).ffill().shift(1).to_numpy(dtype=np.float64)
    return {
        "o": o,
        "h": h,
        "l": l,
        "c": c,
        "min_ses": min_ses,
        "ses_start": ses_start,
        "ses_end": ses_end,
        "ses_dates": ses_dates,
        "atr20_prev": atr20_prev,
        "prev_rth_close": prev_rth_close,
    }


@njit(cache=False)
def _eval_on_fade_rrneg_inst(
    o: np.ndarray,
    h: np.ndarray,
    l: np.ndarray,
    c: np.ndarray,
    min_ses: np.ndarray,
    ses_start: np.ndarray,
    ses_end: np.ndarray,
    atr20_prev: np.ndarray,
    prev_rth_close: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    n_ses = len(ses_start)
    tr_flag = np.zeros(n_ses, dtype=np.int8)
    r_br = np.zeros(n_ses, dtype=np.float64)
    sl_out = np.zeros(n_ses, dtype=np.float64)

    for s in range(n_ses):
        atr = atr20_prev[s]
        prth = prev_rth_close[s]
        if not np.isfinite(atr) or atr <= 1e-9 or not np.isfinite(prth):
            continue
        b0 = ses_start[s]
        b1 = ses_end[s]
        b_820 = -1
        for i in range(b0, b1):
            if 860 <= min_ses[i] < 1200:
                b_820 = i
                break
        if b_820 == -1:
            continue

        p_en = o[b_820]
        move = p_en - prth
        if abs(move) >= 0.30 * atr:
            lado = -1 if move > 0.0 else 1
            sl_pts = 1.50 * atr
            tp_px = p_en + lado * (0.75 * atr)
            rb, _ = _ejecutar_salida_k40(o, h, l, c, min_ses, b_820, b1, lado, p_en, sl_pts, tp_px, True, 1260, False)
            tr_flag[s] = 1
            r_br[s] = rb
            sl_out[s] = sl_pts

    return tr_flag, r_br, sl_out


@njit(cache=False)
def _eval_london_fix_fx_inst(
    o: np.ndarray,
    h: np.ndarray,
    l: np.ndarray,
    c: np.ndarray,
    min_ses: np.ndarray,
    ses_start: np.ndarray,
    ses_end: np.ndarray,
    atr20_prev: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    n_ses = len(ses_start)
    tr_flag = np.zeros(n_ses, dtype=np.int8)
    r_br = np.zeros(n_ses, dtype=np.float64)
    sl_out = np.zeros(n_ses, dtype=np.float64)

    for s in range(n_ses):
        atr = atr20_prev[s]
        if not np.isfinite(atr) or atr <= 1e-9:
            continue
        b0 = ses_start[s]
        b1 = ses_end[s]
        b_300 = -1
        b_830 = -1
        for i in range(b0, b1):
            ms = min_ses[i]
            if b_300 == -1 and 540 <= ms < 870:
                b_300 = i
            if 870 <= ms < 1260:
                b_830 = i
                break
        if b_300 == -1 or b_830 == -1 or b_300 >= b_830:
            continue

        p_en = o[b_830]
        r_eu = p_en - o[b_300]
        if abs(r_eu) >= 0.25 * atr:
            lado = -1 if r_eu > 0.0 else 1
            sl_pts = 1.50 * atr
            tp_px = p_en + lado * (0.75 * atr)
            rb, _ = _ejecutar_salida_k40(o, h, l, c, min_ses, b_830, b1, lado, p_en, sl_pts, tp_px, True, 1315, False)
            tr_flag[s] = 1
            r_br[s] = rb
            sl_out[s] = sl_pts

    return tr_flag, r_br, sl_out


@njit(cache=False)
def _eval_noise_band_inst(
    o: np.ndarray,
    h: np.ndarray,
    l: np.ndarray,
    c: np.ndarray,
    min_ses: np.ndarray,
    ses_start: np.ndarray,
    ses_end: np.ndarray,
    atr20_prev: np.ndarray,
    open_min: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    n_ses = len(ses_start)
    tr_flag = np.zeros(n_ses, dtype=np.int8)
    r_br = np.zeros(n_ses, dtype=np.float64)
    sl_out = np.zeros(n_ses, dtype=np.float64)

    cp_mins = np.array(
        [open_min + 60, open_min + 90, open_min + 120, open_min + 150, open_min + 180, open_min + 210],
        dtype=np.int64,
    )
    abs_ret_cp = np.full((n_ses, 6), np.nan, dtype=np.float64)
    b_open_arr = np.full(n_ses, -1, dtype=np.int64)
    b_cp_arr = np.full((n_ses, 6), -1, dtype=np.int64)

    for s in range(n_ses):
        b0 = ses_start[s]
        b1 = ses_end[s]
        b_op = -1
        for i in range(b0, b1):
            ms = min_ses[i]
            if open_min <= ms < open_min + 30:
                b_op = i
                break
        if b_op == -1 or o[b_op] <= 1e-12:
            continue
        b_open_arr[s] = b_op
        op_px = o[b_op]
        k = 0
        for i in range(b_op, b1):
            ms = min_ses[i]
            while k < 6 and ms >= cp_mins[k]:
                b_cp_arr[s, k] = i
                abs_ret_cp[s, k] = abs(c[i] - op_px) / op_px
                k += 1
            if k >= 6:
                break

    for s in range(10, n_ses):
        atr = atr20_prev[s]
        b_op = b_open_arr[s]
        if not np.isfinite(atr) or atr <= 1e-9 or b_op == -1:
            continue
        op_px = o[b_op]
        b1 = ses_end[s]
        s0 = max(0, s - 14)

        for k in range(6):
            b_cp = b_cp_arr[s, k]
            if b_cp == -1 or b_cp + 1 >= b1:
                continue
            # Umbral estrictamente causal usando sesiones s0..s-1
            vals = abs_ret_cp[s0:s, k]
            fin = vals[np.isfinite(vals)]
            if len(fin) < 10:
                continue
            sig = np.median(fin)
            if not np.isfinite(sig) or sig <= 1e-12:
                continue
            cur = abs_ret_cp[s, k]
            if np.isfinite(cur) and cur > sig:
                lado = 1 if c[b_cp] > op_px else -1
                b_en = b_cp + 1
                p_en = o[b_en]
                sl_pts = 1.0 * atr
                rb, _ = _ejecutar_salida_k40(o, h, l, c, min_ses, b_en, b1, lado, p_en, sl_pts, 0.0, False, 1315, False)
                tr_flag[s] = 1
                r_br[s] = rb
                sl_out[s] = sl_pts
                break

    return tr_flag, r_br, sl_out


def _combinar_m1_insts(
    per_inst: dict[str, tuple[pd.Series, pd.Series, pd.Series]],
) -> dict[str, Any]:
    idx_all = pd.DatetimeIndex(sorted({d for s1, _, _ in per_inst.values() for d in s1.index}))
    m1 = pd.DataFrame({k: v[0].reindex(idx_all, fill_value=0.0) for k, v in per_inst.items()}, index=idx_all)
    m2 = pd.DataFrame({k: v[1].reindex(idx_all, fill_value=0.0) for k, v in per_inst.items()}, index=idx_all)
    ma = pd.DataFrame({k: v[2].reindex(idx_all, fill_value=0.0) for k, v in per_inst.items()}, index=idx_all)
    return {
        "net_1x": m1.mean(axis=1),
        "net_2x": m2.mean(axis=1),
        "ops_por_dia": ma.sum(axis=1),
    }


def _correr_m1_por_inst(
    m1_dict: dict[str, pd.DataFrame | dict[str, Any]],
    insts: tuple[str, ...],
    modo: str,
) -> dict[str, Any]:
    per_inst: dict[str, tuple[pd.Series, pd.Series, pd.Series]] = {}
    with costos.estimados_permitidos("FABRICA_FRECUENTE_PROP_V4: K33 CME estimados declarados"):
        for inst in insts:
            item = m1_dict.get(inst)
            if item is None:
                continue
            if isinstance(item, dict):
                p = item
            else:
                if item.empty:
                    continue
                p = _prep_sesiones_m1(item)
            if modo == "on_fade":
                tr, rb, sl = _eval_on_fade_rrneg_inst(
                    p["o"], p["h"], p["l"], p["c"], p["min_ses"], p["ses_start"], p["ses_end"], p["atr20_prev"], p["prev_rth_close"]
                )
            elif modo == "london_fx":
                tr, rb, sl = _eval_london_fix_fx_inst(
                    p["o"], p["h"], p["l"], p["c"], p["min_ses"], p["ses_start"], p["ses_end"], p["atr20_prev"]
                )
            else:
                opm = 900 if inst == "CL" else 870
                tr, rb, sl = _eval_noise_band_inst(
                    p["o"], p["h"], p["l"], p["c"], p["min_ses"], p["ses_start"], p["ses_end"], p["atr20_prev"], opm
                )

            fric_pts = float(costos.friccion_rt_puntos(inst, "base"))
            msk = tr == 1
            net1 = np.zeros(len(tr), dtype=np.float64)
            net2 = np.zeros(len(tr), dtype=np.float64)
            if msk.any():
                fr_r = fric_pts / np.clip(sl[msk], 1e-9, None)
                net1[msk] = rb[msk] - fr_r
                net2[msk] = rb[msk] - 2.0 * fr_r
            idx = p["ses_dates"]
            per_inst[inst] = (
                pd.Series(net1, index=idx),
                pd.Series(net2, index=idx),
                pd.Series(msk.astype(np.float64), index=idx),
            )
    return _combinar_m1_insts(per_inst)


def generar_intra_on_fade_rrneg(m1_dict: dict[str, pd.DataFrame]) -> dict[str, Any]:
    """Familia 1 V4: Fade overnight >=0.30*ATR a las 08:20 ET con RR negativo 1.50/0.75 ATR."""
    return _correr_m1_por_inst(m1_dict, ON_FADE_INSTS, "on_fade")


def generar_intra_london_fix_fx(m1_dict: dict[str, pd.DataFrame]) -> dict[str, Any]:
    """Familia 2 V4: Fade sesion Londres->NY 03:00->08:30 ET en 6E/6B con RR negativo 1.50/0.75 ATR."""
    return _correr_m1_por_inst(m1_dict, LONDON_FX_INSTS, "london_fx")


def generar_intra_noise_band_no_eq(m1_dict: dict[str, pd.DataFrame]) -> dict[str, Any]:
    """Familia 3 V4: Banda de ruido causal Zarattini en futuros no-equity (GC, CL, ZB, 6E)."""
    return _correr_m1_por_inst(m1_dict, NOISE_BAND_INSTS, "noise_band")


def generar_bonos_metales_mom_activo(
    yahoo_bars: dict[str, pd.DataFrame],
    cboe_df: pd.DataFrame | None = None,
    reb_cada: int = 3,
) -> dict[str, Any]:
    """Familia 4 V4: Momentum activo 3d en exceso de caja sobre {TLT, IEF, GLD, DBC, HYG, LQD}."""
    keys = [k for k in BONOS_METALES_ETFS if k in yahoo_bars]
    idx = yahoo_bars["SHY"].index
    rf = _rf_diaria(cboe_df, idx)
    C_df = pd.DataFrame({k: yahoo_bars[k]["c"].reindex(idx).ffill() for k in keys}, index=idx)
    shy_c = yahoo_bars["SHY"]["c"].reindex(idx).ffill()
    R_ex = C_df.pct_change().clip(-0.20, 0.20).sub(rf, axis=0)
    vol20 = R_ex.rolling(20, min_periods=10).std().clip(lower=1e-4)

    e21 = (C_df / C_df.shift(21) - 1.0).sub(shy_c / shy_c.shift(21) - 1.0, axis=0)
    e63 = (C_df / C_df.shift(63) - 1.0).sub(shy_c / shy_c.shift(63) - 1.0, axis=0)
    score = 0.5 * e21 + 0.5 * e63

    inv_vol = 1.0 / vol20
    tot_iv = inv_vol.sum(axis=1).replace(0.0, np.nan)
    w_calc = inv_vol.where(score > 0.0, 0.0).div(tot_iv, axis=0).fillna(0.0)
    W = w_calc.iloc[:: max(int(reb_cada), 1)].reindex(idx).ffill().fillna(0.0)
    pos_eff = W.shift(1).fillna(0.0)
    activos_hoy = (pos_eff.abs() > 1e-12).sum(axis=1).astype(np.float64)
    return {
        "net_1x": aplicar_posiciones_y_costos_d1(R_ex, W, FRIC_ETF_BPS / 1e4, 1.0),
        "net_2x": aplicar_posiciones_y_costos_d1(R_ex, W, FRIC_ETF_BPS / 1e4, 2.0),
        "ops_por_dia": (pos_eff.diff().abs().sum(axis=1).fillna(0.0) > 1e-12).astype(np.float64).where(
            activos_hoy > 0.0, 0.0
        ),
        "dias_activos": (activos_hoy > 0.0).astype(np.float64),
    }


def generar_fx_g10_trend_activo(
    fx_bars: dict[str, pd.DataFrame],
    reb_cada: int = 3,
) -> dict[str, Any]:
    """Familia 5 V4: Tendencia rapida multi-horizonte 3d (10/21/63d) en 7 pares FX G10."""
    keys = sorted(fx_bars.keys())
    idx = pd.DatetimeIndex(sorted({d for df in fx_bars.values() for d in df.index}))
    C_df = pd.DataFrame({k: fx_bars[k]["c"].reindex(idx).ffill() for k in keys}, index=idx)
    R_df = C_df.pct_change().clip(-0.15, 0.15)
    vol20 = R_df.rolling(20, min_periods=10).std().clip(lower=1e-4)

    sig = (
        np.sign(C_df / C_df.shift(10) - 1.0)
        + np.sign(C_df / C_df.shift(21) - 1.0)
        + np.sign(C_df / C_df.shift(63) - 1.0)
    ) / 3.0
    inv_vol = 1.0 / vol20
    tot_iv = inv_vol.abs().sum(axis=1).replace(0.0, np.nan)
    w_calc = (sig * inv_vol).div(tot_iv, axis=0).fillna(0.0)
    W = w_calc.iloc[:: max(int(reb_cada), 1)].reindex(idx).ffill().fillna(0.0)
    pos_eff = W.shift(1).fillna(0.0)
    activos_hoy = (pos_eff.abs() > 1e-12).sum(axis=1).astype(np.float64)
    return {
        "net_1x": aplicar_posiciones_y_costos_d1(R_df, W, FRIC_FX_BPS / 1e4, 1.0),
        "net_2x": aplicar_posiciones_y_costos_d1(R_df, W, FRIC_FX_BPS / 1e4, 2.0),
        "ops_por_dia": (pos_eff.diff().abs().sum(axis=1).fillna(0.0) > 1e-12).astype(np.float64),
        "dias_activos": (activos_hoy > 0.0).astype(np.float64),
    }


def _frec_stats(raw_res: dict[str, Any], idx_dr: pd.DatetimeIndex) -> dict[str, float]:
    ops_s = raw_res["ops_por_dia"].reindex(idx_dr, fill_value=0.0)
    act_s = raw_res.get("dias_activos", (ops_s > 0.0).astype(np.float64)).reindex(idx_dr, fill_value=0.0)
    n_meses = max(int(idx_dr.to_period("M").nunique()), 1)
    return {
        "pct_dias_activos": round(float((act_s > 0.0).mean()) * 100.0, 1) if len(act_s) else 0.0,
        "ops_mes": round(float(ops_s.sum()) / n_meses, 1),
    }


def generar_familias_v4_dr(
    cme_dir: Path | None = None,
    primas_dir: Path | None = None,
    fecha_ini: str = "2011-01-01",
    fecha_fin: str = "2026-09-30",
) -> dict[str, Any]:
    """Construye las 5 familias V4 frecuentes con sellado estricto A5 (HOLDOUT -> NaN)."""
    ffecha = int(fecha_fin.replace("-", ""))
    if ffecha >= 20261001:
        raise ValueError(f"Violacion TERMINAL en fecha_fin={fecha_fin}")

    base_cme = cme_dir or (ROOT / "data/m1nt8")
    prep_dict: dict[str, dict[str, Any]] = {}
    for inst in M1_V4_INSTS:
        df_m1 = leer_m1nt8(base_cme / f"{inst}_M1_nonadj_utc.parquet")
        if not df_m1.empty:
            prep_dict[inst] = _prep_sesiones_m1(df_m1)
        del df_m1
    yahoo_all = _cargar_yahoo_v4(primas_dir=primas_dir, fecha_fin=ffecha)
    cboe_p = base_cme / "cboe_volatility_daily.parquet"
    cboe_df = pd.read_parquet(cboe_p) if cboe_p.exists() else None
    fx_bars = {k: yahoo_all[k] for k in FX_PARES if k in yahoo_all}

    raw = {
        "FAM_INTRA_ON_FADE_RRNEG": generar_intra_on_fade_rrneg(prep_dict),
        "FAM_INTRA_LONDON_FIX_FX": generar_intra_london_fix_fx(prep_dict),
        "FAM_INTRA_NOISE_BAND_NO_EQ": generar_intra_noise_band_no_eq(prep_dict),
        "FAM_BONOS_METALES_MOM_ACTIVO": generar_bonos_metales_mom_activo(yahoo_all, cboe_df),
        "FAM_FX_G10_TREND_ACTIVO": generar_fx_g10_trend_activo(fx_bars),
    }

    s1 = {k: _sellar_a5(v["net_1x"], fecha_ini, fecha_fin) for k, v in raw.items()}
    s2 = {k: _sellar_a5(v["net_2x"], fecha_ini, fecha_fin) for k, v in raw.items()}
    df_1x = pd.DataFrame(s1).sort_index()
    df_2x = pd.DataFrame(s2).sort_index()
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in df_1x.index], index=df_1x.index)
    mask_dr = blq.isin(["DESC", "REP"])
    idx_dr = df_1x.index[mask_dr]
    frec = {k: _frec_stats(v, idx_dr) for k, v in raw.items()}
    return {"df_1x": df_1x.where(mask_dr, np.nan), "df_2x": df_2x.where(mask_dr, np.nan), "blq": blq, "frecuencia": frec}
