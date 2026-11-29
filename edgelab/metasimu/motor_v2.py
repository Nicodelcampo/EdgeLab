"""Motor realista V2 (`META_SIMULADOR_EDGELAB_V2`):

Mejoras críticas sobre V1:
1. Ejecución estricta en `open[i+1]` para series OHLC (descomposición causal gap[i+1]*pos[i-1] + rth[i+1]*pos[i]).
2. Retraso adicional `+1` barra (`R_delay1`) para medir sensibilidad a latencia.
3. Slippage dinámico por régimen de volatilidad (`1x_DynVol` = `fric_base * clip(vol5/med_vol252, 0.85, 3.50)` causal).
4. Separación exacta `Total` vs `Alpha puro` (`R_alpha_1x = R_tot_1x - pos_mean_causal * r_asset_scaled`).
5. Exporta serie de posiciones diarias escaladas `P_daily` y retornos/fricciones por activo para cálculo exacto de `Signal_Netting`.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from edgelab.metasimu import nulo_timing as NT

TARGET_VOL_ANUAL = 0.10
MAX_LEV = 3.0


def asset_daily_profile(df: pd.DataFrame, has_ohlc: bool, calendar_dates: pd.DatetimeIndex) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Calcula perfil diario del subyacente a 10% vol causal para Signal_Netting exacto:
    Devuelve `(r_asset_10v, fric1_10v, fric_dyn_10v, fric2_10v, lev_daily)` alineados a `calendar_dates`.
    """
    c = df["c"].to_numpy(np.float64)
    fecha = df["fecha"].to_numpy(np.int64)
    fric = df["fric_rt_pct"].to_numpy(np.float64)
    tmp = pd.DataFrame({"fecha": fecha, "c": c, "fric": fric})
    if has_ohlc:
        tmp["o"] = df["o"].to_numpy(np.float64)
    g = tmp.groupby("fecha", sort=True)
    d_close = g["c"].last()
    d_fric = g["fric"].last()
    d_ret = d_close.pct_change().fillna(0.0).clip(-0.25, 0.25)

    vol60 = (d_ret.rolling(60, min_periods=20).std() * np.sqrt(252.0)).shift(1).clip(lower=0.04, upper=0.80)
    vol5 = (d_ret.rolling(5, min_periods=3).std() * np.sqrt(252.0)).shift(1)
    med252 = (d_ret.rolling(252, min_periods=40).std() * np.sqrt(252.0)).shift(1).clip(lower=0.04)
    dyn_mult = (vol5 / med252).clip(lower=0.85, upper=3.50).fillna(1.0)

    lev = (TARGET_VOL_ANUAL / vol60).clip(upper=MAX_LEV).fillna(0.0)
    d_idx = pd.to_datetime(d_close.index.astype(str), format="%Y%m%d")
    first_dt = d_idx.min()

    def _align(ser: pd.Series, fill_val: float = 0.0) -> np.ndarray:
        s = pd.Series(ser.to_numpy(np.float64), index=d_idx).reindex(calendar_dates)
        s = s.where(calendar_dates >= first_dt, np.nan).fillna(fill_val).where(calendar_dates >= first_dt, np.nan)
        return s.to_numpy(np.float32)

    return (
        _align(d_ret * lev),
        _align(d_fric * lev),
        _align(d_fric * dyn_mult * lev),
        _align(2.0 * d_fric * lev),
        _align(lev),
    )


def backtest_single_v2(
    df: pd.DataFrame,
    pos: pd.Series | np.ndarray,
    calendar_dates: pd.DatetimeIndex,
    has_ohlc: bool,
    compute_timing_100: bool = False,
) -> dict[str, np.ndarray]:
    """Evalúa `pos` (decidida al cierre de barra i, entrada en open[i+1] si hay OHLC o close[i+1] en ETFs).

    Devuelve dict con `r1`, `r_dyn`, `r2`, `r_delay1`, `r_alpha`, `p_daily`, `tr` (y `r_timing`, `r_expo` si `compute_timing_100=True`).
    """
    c = df["c"].to_numpy(np.float64)
    fecha = df["fecha"].to_numpy(np.int64)
    fric = df["fric_rt_pct"].to_numpy(np.float64)
    p = np.asarray(pd.Series(pos, index=df.index).fillna(0.0).clip(-1.0, 1.0), dtype=np.float64)
    n = len(c)

    # Retorno causal al nivel de barra:
    # Si has_ohlc: pos[i-1] entra en open[i] -> cierre[i]; mientras el hueco close[i-1]->open[i] lo soporta pos[i-2].
    p_m1 = np.r_[0.0, p[:-1]]        # posición tomada al cierre de i-1 (entra en open[i] si has_ohlc)
    p_m2 = np.r_[0.0, p_m1[:-1]]     # posición tomada al cierre de i-2

    if has_ohlc:
        o = df["o"].to_numpy(np.float64)
        ret_gap = np.zeros(n, dtype=np.float64)
        ret_gap[1:] = np.clip(o[1:] / np.maximum(c[:-1], 1e-9) - 1.0, -0.25, 0.25)
        ret_rth = np.clip(c / np.maximum(o, 1e-9) - 1.0, -0.25, 0.25)

        gross = p_m2 * ret_gap + p_m1 * ret_rth
        p_m3 = np.r_[0.0, p_m2[:-1]]
        gross_delay = p_m3 * ret_gap + p_m2 * ret_rth
        dp = np.abs(p_m1 - p_m2)
        dp_delay = np.abs(p_m2 - p_m3)
        entered = ((p_m2 == 0.0) & (p_m1 != 0.0)) | (p_m2 * p_m1 < 0.0)
    else:
        ret_c2c = np.zeros(n, dtype=np.float64)
        ret_c2c[1:] = np.clip(c[1:] / np.maximum(c[:-1], 1e-9) - 1.0, -0.25, 0.25)
        gross = p_m1 * ret_c2c
        gross_delay = p_m2 * ret_c2c
        dp = np.abs(p_m1 - p_m2)
        p_m3 = np.r_[0.0, p_m2[:-1]]
        dp_delay = np.abs(p_m2 - p_m3)
        entered = ((p_m2 == 0.0) & (p_m1 != 0.0)) | (p_m2 * p_m1 < 0.0)

    cost1 = 0.5 * dp * fric
    cost_delay = 0.5 * dp_delay * fric

    # Descomposición exacta 100 desplazamientos circulares de `nulo_timing.py` (media lineal en barras -> suma diaria * lev)
    expo_bar = np.zeros(n, dtype=np.float64)
    has_tim = compute_timing_100 and n > 2 * NT.DESPL_MIN
    if has_tim:
        ls = NT.desfases(n, k=NT.N_DESPL, minimo=NT.DESPL_MIN, semilla=NT.SEMILLA)
        rows_ar = np.arange(n, dtype=np.int64)[:, None]
        acc = np.zeros(n, dtype=np.float64)
        for s0 in range(0, len(ls), 50):
            lc = ls[s0 : s0 + 50]
            Q = p[(rows_ar - lc[None, :]) % n]
            Q_m1 = np.vstack([np.zeros((1, len(lc)), dtype=np.float64), Q[:-1]])
            Q_m2 = np.vstack([np.zeros((1, len(lc)), dtype=np.float64), Q_m1[:-1]])
            if has_ohlc:
                g_k = Q_m2 * ret_gap[:, None] + Q_m1 * ret_rth[:, None]
            else:
                g_k = Q_m1 * ret_c2c[:, None]
            c_k = 0.5 * np.abs(Q_m1 - Q_m2) * fric[:, None]
            acc += (g_k - c_k).sum(axis=1)
        expo_bar = acc / float(len(ls))

    # Agrupación diaria + escalado causal 10% vol + slippage vol-dinámico + exposición media causal
    tmp = pd.DataFrame({
        "fecha": fecha, "c": c,
        "g": gross, "gd": gross_delay,
        "c1": cost1, "cd": cost_delay,
        "eb": expo_bar,
        "p_end": p_m1, "tr": entered.astype(np.float64),
    })
    g = tmp.groupby("fecha", sort=True)
    d_close = g["c"].last()
    d_ret = d_close.pct_change().fillna(0.0).clip(-0.25, 0.25)

    vol60 = (d_ret.rolling(60, min_periods=20).std() * np.sqrt(252.0)).shift(1).clip(lower=0.04, upper=0.80)
    vol5 = (d_ret.rolling(5, min_periods=3).std() * np.sqrt(252.0)).shift(1)
    med252 = (d_ret.rolling(252, min_periods=40).std() * np.sqrt(252.0)).shift(1).clip(lower=0.04)
    dyn_mult = (vol5 / med252).clip(lower=0.85, upper=3.50).fillna(1.0)
    lev = (TARGET_VOL_ANUAL / vol60).clip(upper=MAX_LEV).fillna(0.0)

    d_g = g["g"].sum()
    d_gd = g["gd"].sum()
    d_c1 = g["c1"].sum()
    d_cd = g["cd"].sum()
    d_eb = g["eb"].sum()
    d_pmean = g["p_end"].mean()
    d_tr = g["tr"].sum()

    exp_pos_causal = d_pmean.expanding(min_periods=20).mean().shift(1).fillna(0.0)

    r1 = (d_g - d_c1) * lev
    r_dyn = (d_g - d_c1 * dyn_mult) * lev
    r2 = (d_g - 2.0 * d_c1) * lev
    r_delay1 = (d_gd - d_cd) * lev
    r_alpha = r1 - (exp_pos_causal * d_ret * lev)
    r_expo = d_eb * lev
    r_timing = (r1 - r_expo) if has_tim else pd.Series(0.0, index=r1.index)
    p_scaled = d_pmean * lev

    d_idx = pd.to_datetime(d_close.index.astype(str), format="%Y%m%d")
    first_dt = d_idx.min()

    def _align(ser: pd.Series, fill_val: float = 0.0) -> np.ndarray:
        s = pd.Series(ser.to_numpy(np.float64), index=d_idx).reindex(calendar_dates)
        s = s.where(calendar_dates >= first_dt, np.nan).fillna(fill_val).where(calendar_dates >= first_dt, np.nan)
        return s.to_numpy(np.float32)

    r1_al = _align(r1)
    r_expo_al = _align(r_expo) if has_tim else np.zeros(len(calendar_dates), dtype=np.float32)
    r_tim_al = (r1_al - r_expo_al).astype(np.float32) if has_tim else np.zeros(len(calendar_dates), dtype=np.float32)

    return {
        "r1": r1_al,
        "r_dyn": _align(r_dyn),
        "r2": _align(r2),
        "r_delay1": _align(r_delay1),
        "r_alpha": _align(r_alpha),
        "r_timing": r_tim_al,
        "r_expo": r_expo_al,
        "p_daily": _align(p_scaled),
        "tr": pd.Series(d_tr.to_numpy(np.float64), index=d_idx).reindex(calendar_dates).fillna(0.0).to_numpy(np.float32),
    }


def backtest_weights_matrix_v2(
    C_df: pd.DataFrame,
    W_df: pd.DataFrame,
    fric_df: pd.DataFrame,
    calendar_dates: pd.DatetimeIndex,
    compute_timing_100: bool = False,
) -> dict[str, np.ndarray]:
    """Evalúa matriz multi-activo D1 con delay, slippage vol-dinámico, alpha puro y opcionalmente timing 100 despl."""
    R = C_df.pct_change().clip(-0.25, 0.25).fillna(0.0)
    W1 = W_df.shift(1).fillna(0.0)
    W2 = W_df.shift(2).fillna(0.0)
    dW1 = (W1 - W1.shift(1).fillna(0.0)).abs()
    dW2 = (W2 - W2.shift(1).fillna(0.0)).abs()

    gross1 = (W1 * R).sum(axis=1)
    gross2 = (W2 * R).sum(axis=1)
    cost1 = 0.5 * (dW1 * fric_df).sum(axis=1)
    cost2 = 0.5 * (dW2 * fric_df).sum(axis=1)

    net1_raw = gross1 - cost1
    rp_vol = (net1_raw.rolling(60, min_periods=20).std() * np.sqrt(252.0)).shift(1).clip(lower=0.03, upper=0.60)
    vol5 = (net1_raw.rolling(5, min_periods=3).std() * np.sqrt(252.0)).shift(1)
    med252 = (net1_raw.rolling(252, min_periods=40).std() * np.sqrt(252.0)).shift(1).clip(lower=0.03)
    dyn_mult = (vol5 / med252).clip(lower=0.85, upper=3.50).fillna(1.0)
    lev = (TARGET_VOL_ANUAL / rp_vol).clip(upper=MAX_LEV).fillna(0.0)

    W_mean_causal = W1.expanding(min_periods=20).mean().shift(1).fillna(0.0)
    passive_ret = (W_mean_causal * R).sum(axis=1) * lev

    r1 = net1_raw * lev
    r_dyn = (gross1 - cost1 * dyn_mult) * lev
    r2 = (gross1 - 2.0 * cost1) * lev
    r_delay1 = (gross2 - cost2) * lev
    r_alpha = r1 - passive_ret
    tr = ((dW1.sum(axis=1) > 0.02).astype(np.float64)) * (W1.abs().sum(axis=1) > 0.0).astype(np.float64)

    def _al(ser: pd.Series) -> np.ndarray:
        return ser.reindex(calendar_dates).astype(np.float32).to_numpy()

    r1_al = _al(r1)
    if compute_timing_100 and len(W_df) > 2 * NT.DESPL_MIN:
        _, tim_nt, exp_nt = NT.descomponer_pesos(
            lambda W: backtest_weights_matrix_v2(C_df, W, fric_df, calendar_dates, compute_timing_100=False)["r1"],
            W_df.fillna(0.0),
            k=NT.N_DESPL,
            semilla=NT.SEMILLA,
        )
        r_tim_al = tim_nt.astype(np.float32)
        r_exp_al = exp_nt.astype(np.float32)
    else:
        r_tim_al = np.zeros(len(calendar_dates), dtype=np.float32)
        r_exp_al = np.zeros(len(calendar_dates), dtype=np.float32)

    return {
        "r1": r1_al,
        "r_dyn": _al(r_dyn),
        "r2": _al(r2),
        "r_delay1": _al(r_delay1),
        "r_alpha": _al(r_alpha),
        "r_timing": r_tim_al,
        "r_expo": r_exp_al,
        "p_daily": np.zeros(len(calendar_dates), dtype=np.float32),
        "tr": tr.reindex(calendar_dates).fillna(0.0).to_numpy(np.float32),
    }
