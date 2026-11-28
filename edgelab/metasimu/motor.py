"""Motor vectorizado estrictamente causal para estrategias unitarias, intradía H1 y multi-activo D1."""
from __future__ import annotations

import numpy as np
import pandas as pd

TARGET_VOL_ANUAL = 0.10
MAX_LEV = 3.0


def backtest_single_series(
    df: pd.DataFrame,
    pos: pd.Series,
    calendar_dates: pd.DatetimeIndex,
    is_h1: bool = False,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Evalúa `pos` (calculada al cierre de barra i, ejecutada en barra i+1) y agrega al calendario diario.

    Devuelve `(r1x, r2x, n_trades)` alineados a `calendar_dates` (float32, 0.0 cuando plano y NaN solo fuera del historial).
    Toda normalización de riesgo usa `vol60` desplazada 1 día al pasado (100% causal).
    """
    c = df["c"].to_numpy(np.float64)
    fecha = df["fecha"].to_numpy(np.int64)
    fric = df["fric_rt_pct"].to_numpy(np.float64)
    p = pd.Series(pos, index=df.index).fillna(0.0).clip(-1.0, 1.0).to_numpy(np.float64)

    # Retorno barra a barra estrictamente causal: posición de barra i-1 sobre retorno close[i]/close[i-1]-1
    ret_bar = np.zeros(len(c), dtype=np.float64)
    ret_bar[1:] = c[1:] / np.maximum(c[:-1], 1e-9) - 1.0
    ret_bar = np.clip(ret_bar, -0.25, 0.25)

    p_prev = np.r_[0.0, p[:-1]]
    dp = np.abs(p_prev - np.r_[0.0, p_prev[:-1]])
    # Entradas de trade cuando |p_prev| sube respecto al estado previo o cambia de signo
    entered = ((np.r_[0.0, p_prev[:-1]] == 0.0) & (p_prev != 0.0)) | (np.r_[0.0, p_prev[:-1]] * p_prev < 0.0)

    gross = p_prev * ret_bar
    cost1 = 0.5 * dp * fric
    net1_bar = gross - cost1
    net2_bar = gross - 2.0 * cost1

    # Volatilidad causal diaria del subyacente (20..60 sesiones previas) para igualar presupuesto de riesgo ~10% anual
    tmp = pd.DataFrame({"fecha": fecha, "c": c, "net1": net1_bar, "net2": net2_bar, "tr": entered.astype(np.float64)})
    g = tmp.groupby("fecha", sort=True)
    d_close = g["c"].last()
    d_ret = d_close.pct_change().fillna(0.0).clip(-0.25, 0.25)
    vol_d = (d_ret.rolling(60, min_periods=20).std() * np.sqrt(252.0)).shift(1).clip(lower=0.04, upper=0.80)
    lev = (TARGET_VOL_ANUAL / vol_d).clip(upper=MAX_LEV).fillna(0.0)

    d_net1 = g["net1"].sum() * lev
    d_net2 = g["net2"].sum() * lev
    d_tr = g["tr"].sum()

    # Mapeo estricto a calendar_dates (DatetimeIndex YYYY-MM-DD)
    d_idx = pd.to_datetime(d_net1.index.astype(str), format="%Y%m%d")
    first_dt = d_idx.min()

    s1 = pd.Series(d_net1.to_numpy(np.float64), index=d_idx).reindex(calendar_dates)
    s2 = pd.Series(d_net2.to_numpy(np.float64), index=d_idx).reindex(calendar_dates)
    st = pd.Series(d_tr.to_numpy(np.float64), index=d_idx).reindex(calendar_dates).fillna(0.0)

    # Antes de la primera barra disponible del activo -> NaN; luego 0.0 en feriados locales sin sesión
    s1 = s1.where(calendar_dates >= first_dt, np.nan).fillna(0.0).where(calendar_dates >= first_dt, np.nan)
    s2 = s2.where(calendar_dates >= first_dt, np.nan).fillna(0.0).where(calendar_dates >= first_dt, np.nan)
    return s1.to_numpy(np.float32), s2.to_numpy(np.float32), st.to_numpy(np.float32)


def backtest_weights_matrix(
    C_df: pd.DataFrame,
    W_df: pd.DataFrame,
    fric_df: pd.DataFrame,
    calendar_dates: pd.DatetimeIndex,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Evalúa matriz de pesos multi-activo `W_df` (calculados al cierre t, ejecutados en t+1) con escalado causal a 10% vol."""
    R = C_df.pct_change().clip(-0.25, 0.25).fillna(0.0)
    W_prev = W_df.shift(1).fillna(0.0)
    dW = (W_prev - W_prev.shift(1).fillna(0.0)).abs()

    gross = (W_prev * R).sum(axis=1)
    cost1 = 0.5 * (dW * fric_df).sum(axis=1)
    net1 = gross - cost1
    net2 = gross - 2.0 * cost1

    # Escala causal a 10% vol usando únicamente historial <= t-1
    rp_vol = (net1.rolling(60, min_periods=20).std() * np.sqrt(252.0)).shift(1).clip(lower=0.03, upper=0.60)
    lev = (TARGET_VOL_ANUAL / rp_vol).clip(upper=MAX_LEV).fillna(0.0)

    # Conteo proxy de rebalances/entradas significativas por día
    tr = ((dW.sum(axis=1) > 0.02).astype(np.float64)) * (W_prev.abs().sum(axis=1) > 0.0).astype(np.float64)

    n1 = (net1 * lev).reindex(calendar_dates).astype(np.float32)
    n2 = (net2 * lev).reindex(calendar_dates).astype(np.float32)
    tr_s = tr.reindex(calendar_dates).fillna(0.0).astype(np.float32)
    return n1.to_numpy(), n2.to_numpy(), tr_s.to_numpy()
