"""Generador V2 ciego al futuro (`GEN_PRIOR_SIMETRICO`, `GEN_EDGELAB_PRIOR`, `GEN_NEUTRO`, `GEN_NULO_DIR`, `GEN_NULO_SIM`).

Incluye simetría estricta L/S en `GEN_PRIOR_SIMETRICO`, 56 series reales 20y y guarda `h1_pos` int8 para Signal Netting bar-a-bar exacto.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass

import numpy as np
import pandas as pd

from edgelab.metasimu import CACHE_DIR
from edgelab.metasimu.datos_v2 import ETFS_D1_V2, ETF_FRIC_RT_BPS_V2, SerieActivaV2
from edgelab.metasimu.generador import _atr, _ema, _hold_signal, _rsi, _sma
from edgelab.metasimu.motor_v2 import asset_daily_profile, backtest_single_v2, backtest_weights_matrix_v2


@dataclass(frozen=True)
class MetaEstrategiaV2:
    strat_id: str
    rule_name: str
    archetype: str
    timeframe: str
    asset_key: str
    asset_class: str
    direction_type: str      # L | S | LS | XSEC
    expected_hold_bars: int
    is_edgelab_prior: bool   # V1 prior
    is_prior_sym: bool       # V2 simétrico sin sesgo alcista
    is_multi_asset: bool
    n_assets_used: int
    null_kind: str = "REAL"  # REAL | NULO_SIM | NULO_DIR
    parent_id: str = ""


def _null_signal_v2(
    pos: pd.Series | np.ndarray,
    strat_id: str,
    df: pd.DataFrame,
    hold_b: int,
    preserve_direction: bool,
    dtype: str,
) -> pd.Series:
    """Placebo causal sin mirar futuros precios:
    - NULO_SIM: 50/50 L/S en las mismas ventanas activas que `pos`.
    - NULO_DIR: preserva exactamente la dirección estructural del padre (`L`=+1, `S`=-1) desplazando entradas al azar con el mismo duty-cycle/hold.
    """
    p = np.asarray(pd.Series(pos, index=df.index).fillna(0.0), dtype=np.float64)
    fechas = df["fecha"].to_numpy(np.int64)
    n = len(p)
    out = np.zeros(n, dtype=np.float64)
    seed_prefix = f"{strat_id}:{'DIR' if preserve_direction else 'SIM'}".encode("utf-8")

    if not preserve_direction:
        cur_sign = 0.0
        prev_p = 0.0
        run_b = 0
        max_h = max(hold_b * 2, 20)
        for i in range(n):
            if p[i] == 0.0:
                prev_p = 0.0
                cur_sign = 0.0
                run_b = 0
                continue
            run_b += 1
            if (p[i] != prev_p) or (run_b > max_h):
                h = hashlib.sha256(seed_prefix + f":{int(fechas[i])}:{i}".encode("ascii")).digest()
                cur_sign = 1.0 if (h[0] & 1) == 0 else -1.0
                run_b = 1
            prev_p = p[i]
            out[i] = cur_sign * abs(p[i])
        return pd.Series(out, index=df.index)

    # NULO_DIR: calcula tasa de entrada causal y duración media por bloque para generar entradas puramente aleatorias con el mismo sesgo L/S
    active = p != 0.0
    # Usar ventana expansiva estrictamente causal (>= 40 barras) de probabilidad activa y probabilidad L vs S
    duty = pd.Series(active.astype(float)).expanding(min_periods=40).mean().shift(1).fillna(0.25).to_numpy()
    h_len = max(hold_b, 2)
    p_enter = np.clip(duty / float(h_len), 0.005, 0.50)

    in_pos = False
    rem = 0
    side = 0.0
    for i in range(n):
        if in_pos:
            out[i] = side
            rem -= 1
            if rem <= 0:
                in_pos = False
            continue
        hb = hashlib.sha256(seed_prefix + f":{int(fechas[i])}:{i}".encode("ascii")).digest()
        u = int.from_bytes(hb[:4], "little") / 4294967296.0
        if u < p_enter[i]:
            if dtype == "L":
                side = 1.0
            elif dtype == "S":
                side = -1.0
            else:
                side = 1.0 if (hb[4] & 1) == 0 else -1.0
            in_pos = True
            rem = h_len
            out[i] = side
    return pd.Series(out, index=df.index)


# Tuple: (rule_name, archetype, dtype, expected_hold, is_v1_prior, is_sym_prior, pos)
def _rules_d1_ohlc_v2(df: pd.DataFrame) -> list[tuple[str, str, str, int, bool, bool, pd.Series]]:
    o, h, l, c = df["o"], df["h"], df["l"], df["c"]
    ret = c.pct_change()
    ibs = (c - l) / (h - l).clip(lower=1e-9)
    a20, a5 = _atr(df, 20, True), _atr(df, 5, True)
    rsi2, rsi5 = _rsi(c, 2), _rsi(c, 5)
    sma200 = _sma(c, 200)
    ema10, ema20, ema40, ema100 = _ema(c, 10), _ema(c, 20), _ema(c, 40), _ema(c, 100)
    vol20 = ret.rolling(20, min_periods=15).std()
    vol60_med = vol20.rolling(60, min_periods=30).median()
    z3 = (c - _sma(c, 3)) / c.diff().rolling(20, min_periods=15).std().clip(lower=1e-9)
    mn7, mx7 = c.rolling(7).min(), c.rolling(7).max()
    dt = pd.to_datetime(df["fecha"].astype(str), format="%Y%m%d")
    dom, dow = dt.dt.day, df["dow"]

    return [
        # MEAN_REV simétrica
        ("IBS_L", "MEAN_REV", "L", 2, True, True, _hold_signal(ibs < 0.20, ibs > 0.80, 1, 3)),
        ("IBS_S", "MEAN_REV", "S", 2, True, True, _hold_signal(ibs > 0.80, ibs < 0.20, -1, 3)),
        ("RSI2_L", "MEAN_REV", "L", 3, True, True, _hold_signal(rsi2 < 15.0, rsi2 > 70.0, 1, 5)),
        ("RSI2_S", "MEAN_REV", "S", 3, False, True, _hold_signal(rsi2 > 85.0, rsi2 < 30.0, -1, 5)),
        ("D7_L", "MEAN_REV", "L", 4, True, True, _hold_signal((c > sma200) & (c <= mn7), c >= mx7, 1, 10)),
        ("D7_S", "MEAN_REV", "S", 4, False, True, _hold_signal((c < sma200) & (c >= mx7), c <= mn7, -1, 10)),
        ("Z3_MR_L", "MEAN_REV", "L", 3, True, True, _hold_signal(z3 < -1.5, z3 > 0.5, 1, 5)),
        ("Z3_MR_S", "MEAN_REV", "S", 3, False, True, _hold_signal(z3 > 1.5, z3 < -0.5, -1, 5)),
        ("FADE_ATR_L", "MEAN_REV", "L", 2, False, False, _hold_signal((o - c) > 1.5 * a20, pd.Series(False, index=c.index), 1, 2)),
        ("FADE_ATR_S", "MEAN_REV", "S", 2, False, False, _hold_signal((c - o) > 1.5 * a20, pd.Series(False, index=c.index), -1, 2)),
        # TREND_BO simétrica LS + L/S pareados
        ("DONCH20_LS", "TREND_BO", "LS", 15, True, True, pd.Series(np.where(c > h.rolling(20).max().shift(1), 1.0, np.where(c < l.rolling(20).min().shift(1), -1.0, np.nan)), index=c.index).ffill().fillna(0.0)),
        ("DONCH50_LS", "TREND_BO", "LS", 30, True, True, pd.Series(np.where(c > h.rolling(50).max().shift(1), 1.0, np.where(c < l.rolling(50).min().shift(1), -1.0, np.nan)), index=c.index).ffill().fillna(0.0)),
        ("DONCH20_L", "TREND_BO", "L", 15, True, True, _hold_signal(c > h.rolling(20).max().shift(1), c < l.rolling(10).min().shift(1), 1, 40)),
        ("DONCH20_S", "TREND_BO", "S", 15, False, True, _hold_signal(c < l.rolling(20).min().shift(1), c > h.rolling(10).max().shift(1), -1, 40)),
        ("TSMOM21_LS", "TREND_BO", "LS", 21, True, True, np.sign(c / c.shift(21) - 1.0).fillna(0.0)),
        ("TSMOM63_LS", "TREND_BO", "LS", 45, True, True, np.sign(c / c.shift(63) - 1.0).fillna(0.0)),
        ("TSMOM126_LS", "TREND_BO", "LS", 65, True, True, np.sign(c / c.shift(126) - 1.0).fillna(0.0)),
        ("EMA10_40_LS", "TREND_BO", "LS", 20, True, True, pd.Series(np.where(ema10 > ema40, 1.0, np.where(ema10 < ema40, -1.0, 0.0)), index=c.index)),
        ("EMA20_100_LS", "TREND_BO", "LS", 40, True, True, pd.Series(np.where(ema20 > ema100, 1.0, np.where(ema20 < ema100, -1.0, 0.0)), index=c.index)),
        ("KELT20_LS", "TREND_BO", "LS", 12, True, True, pd.Series(np.where(c > ema20 + 1.5 * a20, 1.0, np.where(c < ema20 - 1.5 * a20, -1.0, 0.0)), index=c.index)),
        # VOL_REGIME simétrica
        ("NR_BO_LS", "VOL_REGIME", "LS", 8, True, True, _hold_signal((a5 / a20.clip(lower=1e-9) < 0.70) & (c > h.rolling(10).max().shift(1)), pd.Series(False, index=c.index), 1, 8) + _hold_signal((a5 / a20.clip(lower=1e-9) < 0.70) & (c < l.rolling(10).min().shift(1)), pd.Series(False, index=c.index), -1, 8)),
        ("VOL_PANIC_L", "VOL_REGIME", "L", 3, True, True, _hold_signal(ret < -2.0 * vol20.shift(1), pd.Series(False, index=c.index), 1, 3)),
        ("VOL_SPIKE_S", "VOL_REGIME", "S", 3, False, True, _hold_signal(ret > 2.0 * vol20.shift(1), pd.Series(False, index=c.index), -1, 3)),
        ("LOWVOL_MOM_LS", "VOL_REGIME", "LS", 20, True, True, (np.sign(c / c.shift(63) - 1.0).fillna(0.0) * (vol20 < vol60_med).astype(float))),
        ("HIGHVOL_MR_L", "VOL_REGIME", "L", 4, True, True, _hold_signal((rsi5 < 30.0) & (vol20 > vol60_med), rsi5 > 60.0, 1, 6)),
        ("HIGHVOL_MR_S", "VOL_REGIME", "S", 4, False, True, _hold_signal((rsi5 > 70.0) & (vol20 > vol60_med), rsi5 < 40.0, -1, 6)),
        # CALENDAR_SESS simétrica
        ("TOM_L", "CALENDAR_SESS", "L", 5, True, True, ((dom >= 25) | (dom <= 3)).astype(float)),
        ("TOM_S", "CALENDAR_SESS", "S", 5, False, True, -((dom >= 25) | (dom <= 3)).astype(float)),
        ("MIDMO_S_PLAC", "CALENDAR_SESS", "S", 5, False, False, -((dom >= 10) & (dom <= 15)).astype(float)),
        ("TURN_TUE_L", "CALENDAR_SESS", "L", 2, True, True, _hold_signal((dow == 0) & (ret < 0) & (ibs < 0.50), c > h.shift(1), 1, 3)),
        ("TURN_TUE_S", "CALENDAR_SESS", "S", 2, False, True, _hold_signal((dow == 0) & (ret > 0) & (ibs > 0.50), c < l.shift(1), -1, 3)),
        ("MON_EFF_L", "CALENDAR_SESS", "L", 1, False, False, (dow == 4).astype(float)),
    ]


def _rules_etf_d1_v2(df: pd.DataFrame) -> list[tuple[str, str, str, int, bool, bool, pd.Series]]:
    c = df["c"]
    ret = c.pct_change()
    rsi2, rsi5 = _rsi(c, 2), _rsi(c, 5)
    sma200 = _sma(c, 200)
    ema10, ema20, ema40, ema100 = _ema(c, 10), _ema(c, 20), _ema(c, 40), _ema(c, 100)
    vol20 = ret.rolling(20, min_periods=15).std()
    vol60_med = vol20.rolling(60, min_periods=30).median()
    z3 = (c - _sma(c, 3)) / c.diff().rolling(20, min_periods=15).std().clip(lower=1e-9)
    mn7, mx7 = c.rolling(7).min(), c.rolling(7).max()
    dt = pd.to_datetime(df["fecha"].astype(str), format="%Y%m%d")
    dom, dow = dt.dt.day, df["dow"]

    return [
        ("RSI2_L", "MEAN_REV", "L", 3, True, True, _hold_signal(rsi2 < 15.0, rsi2 > 70.0, 1, 5)),
        ("RSI2_S", "MEAN_REV", "S", 3, False, True, _hold_signal(rsi2 > 85.0, rsi2 < 30.0, -1, 5)),
        ("RSI5_L", "MEAN_REV", "L", 5, True, True, _hold_signal(rsi5 < 30.0, rsi5 > 65.0, 1, 8)),
        ("RSI5_S", "MEAN_REV", "S", 5, False, True, _hold_signal(rsi5 > 70.0, rsi5 < 35.0, -1, 8)),
        ("Z3_MR_L", "MEAN_REV", "L", 3, True, True, _hold_signal(z3 < -1.5, z3 > 0.5, 1, 5)),
        ("Z3_MR_S", "MEAN_REV", "S", 3, False, True, _hold_signal(z3 > 1.5, z3 < -0.5, -1, 5)),
        ("D7_L", "MEAN_REV", "L", 4, True, True, _hold_signal((c > sma200) & (c <= mn7), c >= mx7, 1, 10)),
        ("D7_S", "MEAN_REV", "S", 4, False, True, _hold_signal((c < sma200) & (c >= mx7), c <= mn7, -1, 10)),
        ("PB_SMA20_L", "MEAN_REV", "L", 5, True, True, _hold_signal((c > sma200) & (c < ema10), c > ema20, 1, 8)),
        ("PB_SMA20_S", "MEAN_REV", "S", 5, False, True, _hold_signal((c < sma200) & (c > ema10), c < ema20, -1, 8)),
        # TREND_BO
        ("TSMOM21_LS", "TREND_BO", "LS", 21, True, True, np.sign(c / c.shift(21) - 1.0).fillna(0.0)),
        ("TSMOM63_LS", "TREND_BO", "LS", 45, True, True, np.sign(c / c.shift(63) - 1.0).fillna(0.0)),
        ("TSMOM126_LS", "TREND_BO", "LS", 65, True, True, np.sign(c / c.shift(126) - 1.0).fillna(0.0)),
        ("EMA10_40_LS", "TREND_BO", "LS", 20, True, True, pd.Series(np.where(ema10 > ema40, 1.0, np.where(ema10 < ema40, -1.0, 0.0)), index=c.index)),
        ("EMA20_100_LS", "TREND_BO", "LS", 40, True, True, pd.Series(np.where(ema20 > ema100, 1.0, np.where(ema20 < ema100, -1.0, 0.0)), index=c.index)),
        ("DONCH20_C_L", "TREND_BO", "L", 15, True, True, _hold_signal(c > c.rolling(20).max().shift(1), c < c.rolling(10).min().shift(1), 1, 40)),
        ("DONCH20_C_S", "TREND_BO", "S", 15, False, True, _hold_signal(c < c.rolling(20).min().shift(1), c > c.rolling(10).max().shift(1), -1, 40)),
        ("DONCH50_C_LS", "TREND_BO", "LS", 30, True, True, pd.Series(np.where(c > c.rolling(50).max().shift(1), 1.0, np.where(c < c.rolling(50).min().shift(1), -1.0, np.nan)), index=c.index).ffill().fillna(0.0)),
        # VOL_REGIME
        ("VOL_PANIC_L", "VOL_REGIME", "L", 3, True, True, _hold_signal(ret < -2.0 * vol20.shift(1), pd.Series(False, index=c.index), 1, 3)),
        ("VOL_SPIKE_S", "VOL_REGIME", "S", 3, False, True, _hold_signal(ret > 2.0 * vol20.shift(1), pd.Series(False, index=c.index), -1, 3)),
        ("LOWVOL_MOM_LS", "VOL_REGIME", "LS", 20, True, True, (np.sign(c / c.shift(63) - 1.0).fillna(0.0) * (vol20 < vol60_med).astype(float))),
        ("HIGHVOL_MR_L", "VOL_REGIME", "L", 4, True, True, _hold_signal((rsi5 < 30.0) & (vol20 > vol60_med), rsi5 > 60.0, 1, 6)),
        ("HIGHVOL_MR_S", "VOL_REGIME", "S", 4, False, True, _hold_signal((rsi5 > 70.0) & (vol20 > vol60_med), rsi5 < 40.0, -1, 6)),
        # CALENDAR_SESS
        ("TOM_L", "CALENDAR_SESS", "L", 5, True, True, ((dom >= 25) | (dom <= 3)).astype(float)),
        ("TOM_S", "CALENDAR_SESS", "S", 5, False, True, -((dom >= 25) | (dom <= 3)).astype(float)),
        ("MIDMO_L_PLAC", "CALENDAR_SESS", "L", 5, False, False, ((dom >= 10) & (dom <= 15)).astype(float)),
        ("TURN_TUE_L", "CALENDAR_SESS", "L", 2, True, True, _hold_signal((dow == 0) & (ret < 0), c > c.shift(1), 1, 3)),
        ("TURN_TUE_S", "CALENDAR_SESS", "S", 2, False, True, _hold_signal((dow == 0) & (ret > 0), c < c.shift(1), -1, 3)),
    ]


def _rules_h1_v2(df: pd.DataFrame) -> list[tuple[str, str, str, int, bool, bool, pd.Series]]:
    o, h, l, c = df["o"], df["h"], df["l"], df["c"]
    ret = c.pct_change()
    ibs = (c - l) / (h - l).clip(lower=1e-9)
    a6, a24 = _atr(df, 6, True), _atr(df, 24, True)
    rsi3, rsi6 = _rsi(c, 3), _rsi(c, 6)
    ema8, ema32 = _ema(c, 8), _ema(c, 32)
    ema24, ema96 = _ema(c, 24), _ema(c, 96)
    vol48 = ret.rolling(48, min_periods=24).std()
    z6 = (c - _sma(c, 6)) / c.diff().rolling(48, min_periods=24).std().clip(lower=1e-9)
    hr = df.index.hour

    return [
        ("H1_IBS_L", "MEAN_REV", "L", 2, False, False, _hold_signal(ibs < 0.20, ibs > 0.75, 1, 2)),
        ("H1_IBS_S", "MEAN_REV", "S", 2, False, False, _hold_signal(ibs > 0.80, ibs < 0.25, -1, 2)),
        ("H1_RSI3_L", "MEAN_REV", "L", 2, False, False, _hold_signal(rsi3 < 15.0, rsi3 > 65.0, 1, 2)),
        ("H1_RSI3_S", "MEAN_REV", "S", 2, False, False, _hold_signal(rsi3 > 85.0, rsi3 < 35.0, -1, 2)),
        ("H1_RSI6_L", "MEAN_REV", "L", 5, True, True, _hold_signal(rsi6 < 25.0, rsi6 > 65.0, 1, 6)),
        ("H1_RSI6_S", "MEAN_REV", "S", 5, False, True, _hold_signal(rsi6 > 75.0, rsi6 < 35.0, -1, 6)),
        ("H1_Z6_L", "MEAN_REV", "L", 4, True, True, _hold_signal(z6 < -1.8, z6 > 0.2, 1, 6)),
        ("H1_Z6_S", "MEAN_REV", "S", 4, False, True, _hold_signal(z6 > 1.8, z6 < -0.2, -1, 6)),
        ("H1_FADE_2ATR_L", "MEAN_REV", "L", 2, False, False, _hold_signal((o - c) > 2.0 * a24, pd.Series(False, index=c.index), 1, 2)),
        ("H1_FADE_2ATR_S", "MEAN_REV", "S", 2, False, False, _hold_signal((c - o) > 2.0 * a24, pd.Series(False, index=c.index), -1, 2)),
        # TREND_BO H1
        ("H1_DONCH12_LS", "TREND_BO", "LS", 8, True, True, pd.Series(np.where(c > h.rolling(12).max().shift(1), 1.0, np.where(c < l.rolling(12).min().shift(1), -1.0, np.nan)), index=c.index).ffill().fillna(0.0)),
        ("H1_DONCH24_LS", "TREND_BO", "LS", 14, True, True, pd.Series(np.where(c > h.rolling(24).max().shift(1), 1.0, np.where(c < l.rolling(24).min().shift(1), -1.0, np.nan)), index=c.index).ffill().fillna(0.0)),
        ("H1_DONCH48_LS", "TREND_BO", "LS", 24, True, True, pd.Series(np.where(c > h.rolling(48).max().shift(1), 1.0, np.where(c < l.rolling(48).min().shift(1), -1.0, np.nan)), index=c.index).ffill().fillna(0.0)),
        ("H1_EMA8_32_LS", "TREND_BO", "LS", 12, True, True, pd.Series(np.where(ema8 > ema32, 1.0, np.where(ema8 < ema32, -1.0, 0.0)), index=c.index)),
        ("H1_EMA24_96_LS", "TREND_BO", "LS", 24, True, True, pd.Series(np.where(ema24 > ema96, 1.0, np.where(ema24 < ema96, -1.0, 0.0)), index=c.index)),
        ("H1_TSMOM24_LS", "TREND_BO", "LS", 18, True, True, np.sign(c / c.shift(24) - 1.0).fillna(0.0)),
        ("H1_ORB_NY_LS", "TREND_BO", "LS", 5, True, True, _hold_signal((hr == 10) & (c > h.rolling(2).max().shift(1)), hr >= 15, 1, 6) + _hold_signal((hr == 10) & (c < l.rolling(2).min().shift(1)), hr >= 15, -1, 6)),
        ("H1_ORB_LON_LS", "TREND_BO", "LS", 5, True, True, _hold_signal((hr == 4) & (c > h.rolling(2).max().shift(1)), hr >= 9, 1, 6) + _hold_signal((hr == 4) & (c < l.rolling(2).min().shift(1)), hr >= 9, -1, 6)),
        # VOL_REGIME H1
        ("H1_NR_BO_LS", "VOL_REGIME", "LS", 8, True, True, _hold_signal((a6 / a24.clip(lower=1e-9) < 0.70) & (c > h.rolling(8).max().shift(1)), pd.Series(False, index=c.index), 1, 8) + _hold_signal((a6 / a24.clip(lower=1e-9) < 0.70) & (c < l.rolling(8).min().shift(1)), pd.Series(False, index=c.index), -1, 8)),
        ("H1_PANIC_REV_L", "VOL_REGIME", "L", 4, True, True, _hold_signal((c / c.shift(2) - 1.0) < -2.2 * vol48.shift(1), pd.Series(False, index=c.index), 1, 4)),
        ("H1_HIGHVOL_REV_S", "VOL_REGIME", "S", 4, False, True, _hold_signal((c / c.shift(2) - 1.0) > 2.2 * vol48.shift(1), pd.Series(False, index=c.index), -1, 4)),
        # CALENDAR_SESS H1 simétrica
        ("H1_RTH_NY_L", "CALENDAR_SESS", "L", 6, True, True, ((hr >= 9) & (hr <= 15)).astype(float)),
        ("H1_RTH_NY_S", "CALENDAR_SESS", "S", 6, False, True, -((hr >= 9) & (hr <= 15)).astype(float)),
        ("H1_OVN_L", "CALENDAR_SESS", "L", 12, True, True, ((hr >= 18) | (hr <= 7)).astype(float)),
        ("H1_OVN_S", "CALENDAR_SESS", "S", 12, False, True, -((hr >= 18) | (hr <= 7)).astype(float)),
    ]


def _weights_cross_asset_v2(bars: dict[str, SerieActivaV2], cal: pd.DatetimeIndex) -> list[tuple[MetaEstrategiaV2, pd.DataFrame, pd.DataFrame, pd.DataFrame]]:
    etf_cols = [s for s in ETFS_D1_V2 if s in bars]
    C_etf = pd.DataFrame({s: bars[s].df["c"] for s in etf_cols}).reindex(cal).ffill()
    F_etf = pd.DataFrame({s: float(ETF_FRIC_RT_BPS_V2[s]) / 10_000.0 for s in etf_cols}, index=cal)
    R_etf = C_etf.pct_change().clip(-0.25, 0.25)
    vol30 = (R_etf.rolling(30, min_periods=15).std() * np.sqrt(252.0)).clip(lower=0.05)
    inv_vol = 1.0 / vol30

    def _xsec(score: pd.DataFrame, k: int) -> pd.DataFrame:
        rk_hi = score.rank(axis=1, ascending=False, method="first")
        rk_lo = score.rank(axis=1, ascending=True, method="first")
        n_ok = score.notna().sum(axis=1).to_numpy()[:, None]
        raw = pd.DataFrame(0.0, index=score.index, columns=score.columns)
        raw[(rk_hi <= k) & (n_ok >= 2 * k)] = 1.0
        raw[(rk_lo <= k) & (n_ok >= 2 * k)] = -1.0
        wl = (raw.clip(lower=0.0) * inv_vol)
        ws = ((-raw).clip(lower=0.0) * inv_vol)
        wl = wl.div(wl.sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0) * 0.5
        ws = ws.div(ws.sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0) * 0.5
        return (wl - ws).fillna(0.0)

    sect_cols = [s for s in ("XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY") if s in C_etf]
    intl_cols = [s for s in ("EWA", "EWC", "EWG", "EWH", "EWJ", "EWP", "EWS", "EWT", "EWU", "EWW", "EWY", "EWZ") if s in C_etf]
    fx_cols = [s for s in ("FXE", "FXY", "FXA", "FXB", "UUP") if s in C_etf]
    rp_cols = [s for s in ("SPY", "TLT", "GLD", "DBC", "HYG") if s in C_etf]

    dom = pd.Series(cal.day, index=cal)
    w_bond_tom = pd.DataFrame(0.0, index=cal, columns=["TLT", "IEF"])
    w_bond_tom.loc[dom >= 25, ["TLT", "IEF"]] = 0.5
    w_bond_tom.loc[dom <= 3, ["TLT", "IEF"]] = -0.5

    w_eq_bond = pd.DataFrame(0.0, index=cal, columns=["SPY", "TLT"])
    m63 = C_etf[["SPY", "TLT"]] / C_etf[["SPY", "TLT"]].shift(63) - 1.0
    w_eq_bond.loc[m63["SPY"] > m63["TLT"], ["SPY", "TLT"]] = [0.5, -0.5]
    w_eq_bond.loc[m63["SPY"] <= m63["TLT"], ["SPY", "TLT"]] = [-0.5, 0.5]

    C_esgc = pd.DataFrame({
        "ES": bars["ES"].df.set_index(pd.to_datetime(bars["ES"].df["fecha"].astype(str)))["c"],
        "GC": bars["GC"].df.set_index(pd.to_datetime(bars["GC"].df["fecha"].astype(str)))["c"],
    }).reindex(cal).ffill()
    F_esgc = pd.DataFrame({
        "ES": bars["ES"].df.set_index(pd.to_datetime(bars["ES"].df["fecha"].astype(str)))["fric_rt_pct"],
        "GC": bars["GC"].df.set_index(pd.to_datetime(bars["GC"].df["fecha"].astype(str)))["fric_rt_pct"],
    }).reindex(cal).ffill().fillna(0.0002)
    w_esgc = pd.DataFrame(0.0, index=cal, columns=["ES", "GC"])
    m63_eg = C_esgc / C_esgc.shift(63) - 1.0
    w_esgc.loc[m63_eg["ES"] > m63_eg["GC"], ["ES", "GC"]] = [0.5, -0.5]
    w_esgc.loc[m63_eg["ES"] <= m63_eg["GC"], ["ES", "GC"]] = [-0.5, 0.5]

    w_rp = inv_vol[rp_cols].div(inv_vol[rp_cols].sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0)

    specs = [
        ("XASSET_ALL_XSMOM_21d", "CROSS_ASSET", "XSEC", 15, True, True, len(etf_cols), C_etf, _xsec(C_etf / C_etf.shift(21) - 1.0, 6), F_etf),
        ("XASSET_ALL_XSMOM_63d", "CROSS_ASSET", "XSEC", 30, True, True, len(etf_cols), C_etf, _xsec(C_etf / C_etf.shift(63) - 1.0, 6), F_etf),
        ("XASSET_ALL_XSMOM_126d", "CROSS_ASSET", "XSEC", 45, True, True, len(etf_cols), C_etf, _xsec(C_etf / C_etf.shift(126) - 1.0, 6), F_etf),
        ("XASSET_ALL_XSREV_5d", "CROSS_ASSET", "XSEC", 4, True, True, len(etf_cols), C_etf, _xsec(-(C_etf / C_etf.shift(5) - 1.0), 6), F_etf),
        ("XASSET_ALL_XSREV_10d", "CROSS_ASSET", "XSEC", 7, True, True, len(etf_cols), C_etf, _xsec(-(C_etf / C_etf.shift(10) - 1.0), 6), F_etf),
        ("XASSET_LOWVOL_BETA", "CROSS_ASSET", "XSEC", 20, True, True, len(etf_cols), C_etf, _xsec(-vol30, 6), F_etf),
        ("XASSET_INTL_MOM_63d", "CROSS_ASSET", "XSEC", 30, True, True, len(intl_cols), C_etf[intl_cols], _xsec(C_etf[intl_cols] / C_etf[intl_cols].shift(63) - 1.0, 3), F_etf[intl_cols]),
        ("XASSET_INTL_REV_5d", "CROSS_ASSET", "XSEC", 4, True, True, len(intl_cols), C_etf[intl_cols], _xsec(-(C_etf[intl_cols] / C_etf[intl_cols].shift(5) - 1.0), 3), F_etf[intl_cols]),
        ("XASSET_SECT_MOM_21d", "CROSS_ASSET", "XSEC", 15, True, True, len(sect_cols), C_etf[sect_cols], _xsec(C_etf[sect_cols] / C_etf[sect_cols].shift(21) - 1.0, 3), F_etf[sect_cols]),
        ("XASSET_SECT_REV_5d", "CROSS_ASSET", "XSEC", 4, True, True, len(sect_cols), C_etf[sect_cols], _xsec(-(C_etf[sect_cols] / C_etf[sect_cols].shift(5) - 1.0), 3), F_etf[sect_cols]),
        ("XASSET_FX_MOM_21d", "CROSS_ASSET", "XSEC", 15, True, True, len(fx_cols), C_etf[fx_cols], _xsec(C_etf[fx_cols] / C_etf[fx_cols].shift(21) - 1.0, 2), F_etf[fx_cols]),
        ("XASSET_EQ_BOND_ROT_63d", "CROSS_ASSET", "LS", 30, True, True, 2, C_etf[["SPY", "TLT"]], w_eq_bond, F_etf[["SPY", "TLT"]]),
        ("XASSET_EQ_GOLD_ROT_63d", "CROSS_ASSET", "LS", 30, True, True, 2, C_esgc, w_esgc, F_esgc),
        ("XASSET_RISK_PARITY_5", "CROSS_ASSET", "L", 21, True, False, len(rp_cols), C_etf[rp_cols], w_rp, F_etf[rp_cols]),
        ("XASSET_BOND_TOM", "CROSS_ASSET", "LS", 4, True, True, 2, C_etf[["TLT", "IEF"]], w_bond_tom, F_etf[["TLT", "IEF"]]),
    ]
    out = []
    for rname, arch, dtype, hold_b, p1, psym, na, C_sub, W_sub, F_sub in specs:
        meta = MetaEstrategiaV2(
            strat_id=f"{rname}__XASSET",
            rule_name=rname,
            archetype=arch,
            timeframe="D1",
            asset_key="MULTI_ASSET",
            asset_class="MultiAsset",
            direction_type=dtype,
            expected_hold_bars=hold_b,
            is_edgelab_prior=p1,
            is_prior_sym=psym,
            is_multi_asset=True,
            n_assets_used=na,
        )
        out.append((meta, C_sub, W_sub, F_sub))
    return out


def generate_universe_v2(
    bars: dict[str, SerieActivaV2],
    calendar_dates: pd.DatetimeIndex,
    include_nulls: bool = True,
    save_h1_pos_dir: str | None = None,
    compute_timing_100: bool = True,
) -> dict:
    """Genera el universo V2 completo con Alpha, Timing 100 despl., Delay1, Slippage DynVol, P_daily y H1 int8."""
    metas: list[dict] = []
    buckets = {k: [] for k in ("r1", "r_dyn", "r2", "r_delay1", "r_alpha", "r_timing", "r_expo", "p_daily", "tr")}
    dates_int = np.asarray(calendar_dates.strftime("%Y%m%d"), dtype=np.int64)

    def _push(meta: MetaEstrategiaV2, res: dict[str, np.ndarray]) -> None:
        metas.append(meta.__dict__)
        for k in buckets:
            buckets[k].append(res[k])

    # Perfiles diarios por activo único para Signal Netting D1 exacto
    asset_keys_single = sorted(bars.keys())
    asset_ret10, asset_f1, asset_fdyn, asset_f2 = [], [], [], []
    for ak in asset_keys_single:
        sa = bars[ak]
        r_a, f1_a, fd_a, f2_a, _ = asset_daily_profile(sa.df, sa.has_ohlc, calendar_dates)
        asset_ret10.append(r_a)
        asset_f1.append(f1_a)
        asset_fdyn.append(fd_a)
        asset_f2.append(f2_a)

    h1_pos_root = (CACHE_DIR / "h1_pos_v2") if save_h1_pos_dir is None else None
    if h1_pos_root is not None and save_h1_pos_dir != "NONE":
        h1_pos_root.mkdir(parents=True, exist_ok=True)

    for key, sa in bars.items():
        df = sa.df
        if sa.timeframe == "H1":
            specs = _rules_h1_v2(df)
        elif sa.has_ohlc:
            specs = _rules_d1_ohlc_v2(df)
        else:
            specs = _rules_etf_d1_v2(df)

        h1_cols = {}
        for rname, arch, dtype, hold_b, p_v1, p_sym, pos in specs:
            sid = f"{rname}__{key}"
            meta = MetaEstrategiaV2(
                strat_id=sid, rule_name=rname, archetype=arch, timeframe=sa.timeframe,
                asset_key=key, asset_class=sa.asset_class, direction_type=dtype,
                expected_hold_bars=hold_b, is_edgelab_prior=p_v1, is_prior_sym=p_sym,
                is_multi_asset=False, n_assets_used=1,
            )
            res = backtest_single_v2(df, pos, calendar_dates, has_ohlc=sa.has_ohlc, compute_timing_100=compute_timing_100)
            _push(meta, res)
            if sa.timeframe == "H1" and save_h1_pos_dir != "NONE":
                h1_cols[sid] = np.asarray(pd.Series(pos, index=df.index).fillna(0.0).clip(-1.0, 1.0), dtype=np.int8)

            if include_nulls:
                for nkind, pres_dir in (("NULO_SIM", False), ("NULO_DIR", True)):
                    npos = _null_signal_v2(pos, sid, df, hold_b, preserve_direction=pres_dir, dtype=dtype)
                    nres = backtest_single_v2(df, npos, calendar_dates, has_ohlc=sa.has_ohlc, compute_timing_100=False)
                    nmeta = MetaEstrategiaV2(
                        strat_id=f"{nkind}__{sid}", rule_name=f"{nkind}_{rname}", archetype=arch,
                        timeframe=sa.timeframe, asset_key=key, asset_class=sa.asset_class,
                        direction_type=dtype, expected_hold_bars=hold_b,
                        is_edgelab_prior=False, is_prior_sym=False, is_multi_asset=False,
                        n_assets_used=1, null_kind=nkind, parent_id=sid,
                    )
                    _push(nmeta, nres)

        if sa.timeframe == "H1" and h1_pos_root is not None and save_h1_pos_dir != "NONE" and h1_cols:
            mat = np.column_stack(list(h1_cols.values())).astype(np.int8)
            np.savez_compressed(
                h1_pos_root / f"{key}.npz",
                strat_ids=np.asarray(list(h1_cols.keys())),
                pos_int8=mat,
            )

    # Cross-Asset D1
    for meta, C_sub, W_sub, F_sub in _weights_cross_asset_v2(bars, calendar_dates):
        res = backtest_weights_matrix_v2(C_sub, W_sub, F_sub, calendar_dates, compute_timing_100=compute_timing_100)
        _push(meta, res)
        if include_nulls:
            for nkind in ("NULO_SIM", "NULO_DIR"):
                W_n = W_sub.copy()
                prev_act = False
                cur_flip = 1.0
                for i in range(len(W_n)):
                    act = float(W_sub.iloc[i].abs().sum()) > 0.0
                    if not act:
                        prev_act = False
                        continue
                    if not prev_act or (i % max(meta.expected_hold_bars, 1) == 0):
                        if nkind == "NULO_DIR" and meta.direction_type == "L":
                            # Preserva largo neto desplazando ventana
                            cur_flip = 1.0
                        else:
                            hb = hashlib.sha256(f"{nkind}:{meta.strat_id}:{int(dates_int[i])}:{i}".encode("ascii")).digest()
                            cur_flip = 1.0 if (hb[0] & 1) == 0 else -1.0
                        prev_act = True
                    W_n.iloc[i] = W_sub.iloc[i] * cur_flip
                if nkind == "NULO_DIR" and meta.direction_type == "L":
                    # Permutar pesos entre columnas por bloque fijo causal sin depender de momento futuro
                    W_n = W_n.rolling(5).mean().shift(20).fillna(0.0)
                nres = backtest_weights_matrix_v2(C_sub, W_n, F_sub, calendar_dates, compute_timing_100=False)
                nmeta = MetaEstrategiaV2(
                    strat_id=f"{nkind}__{meta.strat_id}", rule_name=f"{nkind}_{meta.rule_name}",
                    archetype=meta.archetype, timeframe=meta.timeframe, asset_key=meta.asset_key,
                    asset_class=meta.asset_class, direction_type=meta.direction_type,
                    expected_hold_bars=meta.expected_hold_bars,
                    is_edgelab_prior=False, is_prior_sym=False, is_multi_asset=True,
                    n_assets_used=meta.n_assets_used, null_kind=nkind, parent_id=meta.strat_id,
                )
                _push(nmeta, nres)

    return {
        "cat": pd.DataFrame(metas),
        **{k: np.column_stack(v).astype(np.float32) for k, v in buckets.items()},
        "asset_keys": np.asarray(asset_keys_single),
        "asset_ret10": np.column_stack(asset_ret10).astype(np.float32),
        "asset_f1": np.column_stack(asset_f1).astype(np.float32),
        "asset_fdyn": np.column_stack(asset_fdyn).astype(np.float32),
        "asset_f2": np.column_stack(asset_f2).astype(np.float32),
    }
