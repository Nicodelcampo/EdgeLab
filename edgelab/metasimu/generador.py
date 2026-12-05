"""Generador estructural ciego al futuro (`GEN_NEUTRO`, `GEN_EDGELAB_PRIOR`, `GEN_NULO`) para `META_SIMULADOR_EDGELAB`.

Todas las señales se calculan estrictamente con barras `<= t` (rolling / ewm / shift positivos),
sin mirar jamás retornos ni fechas futuras.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass

import numpy as np
import pandas as pd

from edgelab.metasimu.datos import ASSET_CLASS, ETFS_D1, ETF_FRIC_RT_BPS, SerieActiva
from edgelab.metasimu.motor import backtest_single_series, backtest_weights_matrix


@dataclass(frozen=True)
class MetaEstrategia:
    strat_id: str
    rule_name: str
    archetype: str        # MEAN_REV | TREND_BO | VOL_REGIME | CALENDAR_SESS | CROSS_ASSET
    timeframe: str        # D1 | H1
    asset_key: str
    asset_class: str
    direction_type: str   # L | S | LS | XSEC
    expected_hold_bars: int
    is_edgelab_prior: bool
    is_multi_asset: bool
    n_assets_used: int
    is_null: bool = False
    parent_id: str = ""


# ------------------------------------------------------------------------------------------------- Indicadores causales
def _sma(s: pd.Series, n: int) -> pd.Series:
    return s.rolling(n, min_periods=n).mean()


def _ema(s: pd.Series, n: int) -> pd.Series:
    return s.ewm(span=n, adjust=False, min_periods=n).mean()


def _rsi(c: pd.Series, n: int) -> pd.Series:
    d = c.diff()
    up = d.clip(lower=0.0).ewm(alpha=1.0 / n, adjust=False, min_periods=n).mean()
    dn = (-d).clip(lower=0.0).ewm(alpha=1.0 / n, adjust=False, min_periods=n).mean()
    rs = up / dn.replace(0.0, np.nan)
    return 100.0 - 100.0 / (1.0 + rs)


def _atr(df: pd.DataFrame, n: int, has_ohlc: bool) -> pd.Series:
    c = df["c"]
    pc = c.shift(1)
    if has_ohlc:
        tr = pd.concat([(df["h"] - df["l"]).abs(), (df["h"] - pc).abs(), (df["l"] - pc).abs()], axis=1).max(axis=1)
    else:
        tr = (c - pc).abs()
    return tr.rolling(n, min_periods=n).mean()


def _hold_signal(entry: pd.Series | np.ndarray, exit_cond: pd.Series | np.ndarray, side: int, max_hold: int) -> pd.Series:
    """Máquina de estados causal 1-posición por vez: entra al cierre si `entry`, sale por `exit_cond` o `max_hold`."""
    idx = entry.index if isinstance(entry, pd.Series) else None
    ent = np.asarray(pd.Series(entry).fillna(False), dtype=bool)
    ext = np.asarray(pd.Series(exit_cond).fillna(False), dtype=bool)
    n = len(ent)
    pos = np.zeros(n, dtype=np.float64)
    in_pos = False
    held = 0
    for i in range(n):
        if in_pos:
            held += 1
            if ext[i] or held >= max_hold:
                in_pos = False
                held = 0
            else:
                pos[i] = float(side)
        if (not in_pos) and ent[i]:
            in_pos = True
            held = 0
            pos[i] = float(side)
    return pd.Series(pos, index=idx)


def _null_position_like(pos: pd.Series | np.ndarray, strat_id: str, df: pd.DataFrame, max_hold_bars: int = 40) -> pd.Series:
    """Genera contraparte placebo con exactamente las mismas ventanas activas que `pos`, dirección ±1 ciega al precio."""
    p = np.asarray(pd.Series(pos, index=df.index).fillna(0.0), dtype=np.float64)
    fechas = df["fecha"].to_numpy(np.int64)
    out = np.zeros_like(p)
    cur_sign = 0.0
    prev_p = 0.0
    run_bars = 0
    seed_prefix = strat_id.encode("utf-8")
    for i in range(len(p)):
        if p[i] == 0.0:
            prev_p = 0.0
            cur_sign = 0.0
            run_bars = 0
            continue
        run_bars += 1
        if (p[i] != prev_p) or (run_bars > max_hold_bars):
            h = hashlib.sha256(seed_prefix + f":{int(fechas[i])}:{i}".encode("ascii")).digest()
            cur_sign = 1.0 if (h[0] & 1) == 0 else -1.0
            run_bars = 1
        prev_p = p[i]
        out[i] = cur_sign * abs(p[i])
    return pd.Series(out, index=df.index)


# ------------------------------------------------------------------------------------------------- Reglas D1 CME (OHLC)
def _rules_cme_d1(df: pd.DataFrame) -> list[tuple[str, str, str, int, bool, pd.Series]]:
    o, h, l, c = df["o"], df["h"], df["l"], df["c"]
    ret = c.pct_change()
    ibs = (c - l) / (h - l).clip(lower=1e-9)
    a20 = _atr(df, 20, True)
    a5 = _atr(df, 5, True)
    rsi2 = _rsi(c, 2)
    rsi5 = _rsi(c, 5)
    sma200 = _sma(c, 200)
    ema10, ema20, ema40, ema100 = _ema(c, 10), _ema(c, 20), _ema(c, 40), _ema(c, 100)
    vol20 = ret.rolling(20, min_periods=15).std()
    vol60_med = vol20.rolling(60, min_periods=30).median()
    z3 = (c - _sma(c, 3)) / c.diff().rolling(20, min_periods=15).std().clip(lower=1e-9)
    mn7, mx7 = c.rolling(7).min(), c.rolling(7).max()

    # Calendario causal (sin mirar futuro para fin de mes: días calendario hábiles estimados causales <=26/27 del mes)
    dt = pd.to_datetime(df["fecha"].astype(str), format="%Y%m%d")
    dom = dt.dt.day
    dow = df["dow"]

    out = [
        ("IBS_L", "MEAN_REV", "L", 2, True, _hold_signal(ibs < 0.20, ibs > 0.80, 1, 3)),
        ("IBS_S", "MEAN_REV", "S", 2, True, _hold_signal(ibs > 0.80, ibs < 0.20, -1, 3)),
        ("RSI2_L", "MEAN_REV", "L", 3, True, _hold_signal(rsi2 < 15.0, rsi2 > 70.0, 1, 5)),
        ("RSI2_S", "MEAN_REV", "S", 3, False, _hold_signal(rsi2 > 85.0, rsi2 < 30.0, -1, 5)),
        ("D7_L", "MEAN_REV", "L", 4, True, _hold_signal((c > sma200) & (c <= mn7), c >= mx7, 1, 10)),
        ("D7_S", "MEAN_REV", "S", 4, False, _hold_signal((c < sma200) & (c >= mx7), c <= mn7, -1, 10)),
        ("Z3_MR_L", "MEAN_REV", "L", 3, True, _hold_signal(z3 < -1.5, z3 > 0.5, 1, 5)),
        ("Z3_MR_S", "MEAN_REV", "S", 3, False, _hold_signal(z3 > 1.5, z3 < -0.5, -1, 5)),
        ("FADE_ATR_L", "MEAN_REV", "L", 2, False, _hold_signal((o - c) > 1.5 * a20, pd.Series(False, index=c.index), 1, 2)),
        ("FADE_ATR_S", "MEAN_REV", "S", 2, False, _hold_signal((c - o) > 1.5 * a20, pd.Series(False, index=c.index), -1, 2)),
        # TREND_BO
        ("DONCH20_LS", "TREND_BO", "LS", 15, True, pd.Series(np.where(c > h.rolling(20).max().shift(1), 1.0, np.where(c < l.rolling(20).min().shift(1), -1.0, np.nan)), index=c.index).ffill().fillna(0.0)),
        ("DONCH50_LS", "TREND_BO", "LS", 30, True, pd.Series(np.where(c > h.rolling(50).max().shift(1), 1.0, np.where(c < l.rolling(50).min().shift(1), -1.0, np.nan)), index=c.index).ffill().fillna(0.0)),
        ("DONCH20_L", "TREND_BO", "L", 15, True, _hold_signal(c > h.rolling(20).max().shift(1), c < l.rolling(10).min().shift(1), 1, 40)),
        ("TSMOM21_LS", "TREND_BO", "LS", 21, True, np.sign(c / c.shift(21) - 1.0).fillna(0.0)),
        ("TSMOM63_LS", "TREND_BO", "LS", 45, True, np.sign(c / c.shift(63) - 1.0).fillna(0.0)),
        ("TSMOM126_LS", "TREND_BO", "LS", 65, True, np.sign(c / c.shift(126) - 1.0).fillna(0.0)),
        ("EMA10_40_LS", "TREND_BO", "LS", 20, True, pd.Series(np.where(ema10 > ema40, 1.0, np.where(ema10 < ema40, -1.0, 0.0)), index=c.index)),
        ("EMA20_100_LS", "TREND_BO", "LS", 40, True, pd.Series(np.where(ema20 > ema100, 1.0, np.where(ema20 < ema100, -1.0, 0.0)), index=c.index)),
        ("KELT20_LS", "TREND_BO", "LS", 12, True, pd.Series(np.where(c > ema20 + 1.5 * a20, 1.0, np.where(c < ema20 - 1.5 * a20, -1.0, 0.0)), index=c.index)),
        # VOL_REGIME
        ("NR_BO_LS", "VOL_REGIME", "LS", 8, True, _hold_signal((a5 / a20.clip(lower=1e-9) < 0.70) & (c > h.rolling(10).max().shift(1)), pd.Series(False, index=c.index), 1, 8) + _hold_signal((a5 / a20.clip(lower=1e-9) < 0.70) & (c < l.rolling(10).min().shift(1)), pd.Series(False, index=c.index), -1, 8)),
        ("VOL_PANIC_L", "VOL_REGIME", "L", 3, True, _hold_signal(ret < -2.0 * vol20.shift(1), pd.Series(False, index=c.index), 1, 3)),
        ("VOL_SPIKE_S", "VOL_REGIME", "S", 3, False, _hold_signal(ret > 2.0 * vol20.shift(1), pd.Series(False, index=c.index), -1, 3)),
        ("LOWVOL_MOM_L", "VOL_REGIME", "L", 20, True, ((c / c.shift(63) - 1.0 > 0) & (vol20 < vol60_med)).astype(float)),
        ("HIGHVOL_MR_L", "VOL_REGIME", "L", 4, True, _hold_signal((rsi5 < 30.0) & (vol20 > vol60_med), rsi5 > 60.0, 1, 6)),
        # CALENDAR_SESS
        ("TOM_L", "CALENDAR_SESS", "L", 5, True, ((dom >= 25) | (dom <= 3)).astype(float)),
        ("MIDMO_S_PLAC", "CALENDAR_SESS", "S", 5, False, -((dom >= 10) & (dom <= 15)).astype(float)),
        ("TURN_TUE_L", "CALENDAR_SESS", "L", 2, True, _hold_signal((dow == 0) & (ret < 0) & (ibs < 0.50), c > h.shift(1), 1, 3)),
        ("TURN_TUE_S", "CALENDAR_SESS", "S", 2, False, _hold_signal((dow == 0) & (ibs > 0.80), c < l.shift(1), -1, 3)),
        ("MON_EFF_L", "CALENDAR_SESS", "L", 1, False, (dow == 4).astype(float)),
    ]
    return out


# ------------------------------------------------------------------------------------------------- Reglas D1 ETFs (Close-only)
def _rules_etf_d1(df: pd.DataFrame) -> list[tuple[str, str, str, int, bool, pd.Series]]:
    c = df["c"]
    ret = c.pct_change()
    rsi2 = _rsi(c, 2)
    rsi5 = _rsi(c, 5)
    sma200 = _sma(c, 200)
    ema10, ema20, ema40, ema100 = _ema(c, 10), _ema(c, 20), _ema(c, 40), _ema(c, 100)
    vol20 = ret.rolling(20, min_periods=15).std()
    vol60_med = vol20.rolling(60, min_periods=30).median()
    z3 = (c - _sma(c, 3)) / c.diff().rolling(20, min_periods=15).std().clip(lower=1e-9)
    mn7, mx7 = c.rolling(7).min(), c.rolling(7).max()
    dt = pd.to_datetime(df["fecha"].astype(str), format="%Y%m%d")
    dom = dt.dt.day
    dow = df["dow"]

    return [
        ("RSI2_L", "MEAN_REV", "L", 3, True, _hold_signal(rsi2 < 15.0, rsi2 > 70.0, 1, 5)),
        ("RSI2_S", "MEAN_REV", "S", 3, False, _hold_signal(rsi2 > 85.0, rsi2 < 30.0, -1, 5)),
        ("RSI5_L", "MEAN_REV", "L", 5, True, _hold_signal(rsi5 < 30.0, rsi5 > 65.0, 1, 8)),
        ("RSI5_S", "MEAN_REV", "S", 5, False, _hold_signal(rsi5 > 70.0, rsi5 < 35.0, -1, 8)),
        ("Z3_MR_L", "MEAN_REV", "L", 3, True, _hold_signal(z3 < -1.5, z3 > 0.5, 1, 5)),
        ("Z3_MR_S", "MEAN_REV", "S", 3, False, _hold_signal(z3 > 1.5, z3 < -0.5, -1, 5)),
        ("D7_L", "MEAN_REV", "L", 4, True, _hold_signal((c > sma200) & (c <= mn7), c >= mx7, 1, 10)),
        ("D7_S", "MEAN_REV", "S", 4, False, _hold_signal((c < sma200) & (c >= mx7), c <= mn7, -1, 10)),
        ("PB_SMA20_L", "MEAN_REV", "L", 5, True, _hold_signal((c > sma200) & (c < ema10), c > ema20, 1, 8)),
        # TREND_BO
        ("TSMOM21_LS", "TREND_BO", "LS", 21, True, np.sign(c / c.shift(21) - 1.0).fillna(0.0)),
        ("TSMOM63_LS", "TREND_BO", "LS", 45, True, np.sign(c / c.shift(63) - 1.0).fillna(0.0)),
        ("TSMOM126_LS", "TREND_BO", "LS", 65, True, np.sign(c / c.shift(126) - 1.0).fillna(0.0)),
        ("EMA10_40_LS", "TREND_BO", "LS", 20, True, pd.Series(np.where(ema10 > ema40, 1.0, np.where(ema10 < ema40, -1.0, 0.0)), index=c.index)),
        ("EMA20_100_LS", "TREND_BO", "LS", 40, True, pd.Series(np.where(ema20 > ema100, 1.0, np.where(ema20 < ema100, -1.0, 0.0)), index=c.index)),
        ("DONCH20_C_L", "TREND_BO", "L", 15, True, _hold_signal(c > c.rolling(20).max().shift(1), c < c.rolling(10).min().shift(1), 1, 40)),
        ("DONCH50_C_LS", "TREND_BO", "LS", 30, True, pd.Series(np.where(c > c.rolling(50).max().shift(1), 1.0, np.where(c < c.rolling(50).min().shift(1), -1.0, np.nan)), index=c.index).ffill().fillna(0.0)),
        # VOL_REGIME
        ("VOL_PANIC_L", "VOL_REGIME", "L", 3, True, _hold_signal(ret < -2.0 * vol20.shift(1), pd.Series(False, index=c.index), 1, 3)),
        ("VOL_SPIKE_S", "VOL_REGIME", "S", 3, False, _hold_signal(ret > 2.0 * vol20.shift(1), pd.Series(False, index=c.index), -1, 3)),
        ("LOWVOL_MOM_L", "VOL_REGIME", "L", 20, True, ((c / c.shift(63) - 1.0 > 0) & (vol20 < vol60_med)).astype(float)),
        ("HIGHVOL_MR_L", "VOL_REGIME", "L", 4, True, _hold_signal((rsi5 < 30.0) & (vol20 > vol60_med), rsi5 > 60.0, 1, 6)),
        # CALENDAR_SESS
        ("TOM_L", "CALENDAR_SESS", "L", 5, True, ((dom >= 25) | (dom <= 3)).astype(float)),
        ("MIDMO_L_PLAC", "CALENDAR_SESS", "L", 5, False, ((dom >= 10) & (dom <= 15)).astype(float)),
        ("TURN_TUE_L", "CALENDAR_SESS", "L", 2, True, _hold_signal((dow == 0) & (ret < 0), c > c.shift(1), 1, 3)),
        ("TURN_TUE_S", "CALENDAR_SESS", "S", 2, False, _hold_signal((dow == 0) & (ret > 0.005), c < c.shift(1), -1, 3)),
    ]


# ------------------------------------------------------------------------------------------------- Reglas Intradía H1
def _rules_h1(df: pd.DataFrame) -> list[tuple[str, str, str, int, bool, pd.Series]]:
    o, h, l, c = df["o"], df["h"], df["l"], df["c"]
    ret = c.pct_change()
    ibs = (c - l) / (h - l).clip(lower=1e-9)
    a6, a24 = _atr(df, 6, True), _atr(df, 24, True)
    rsi3 = _rsi(c, 3)
    rsi6 = _rsi(c, 6)
    ema8, ema32 = _ema(c, 8), _ema(c, 32)
    ema24, ema96 = _ema(c, 24), _ema(c, 96)
    vol48 = ret.rolling(48, min_periods=24).std()
    z6 = (c - _sma(c, 6)) / c.diff().rolling(48, min_periods=24).std().clip(lower=1e-9)
    hr = df.index.hour

    # Nota K33/prior ciego: reglas <= 2 barras en H1 pagan demasiada friccion respecto al rango horario -> is_edgelab_prior=False
    return [
        ("H1_IBS_L", "MEAN_REV", "L", 2, False, _hold_signal(ibs < 0.20, ibs > 0.75, 1, 2)),
        ("H1_IBS_S", "MEAN_REV", "S", 2, False, _hold_signal(ibs > 0.80, ibs < 0.25, -1, 2)),
        ("H1_RSI3_L", "MEAN_REV", "L", 2, False, _hold_signal(rsi3 < 15.0, rsi3 > 65.0, 1, 2)),
        ("H1_RSI3_S", "MEAN_REV", "S", 2, False, _hold_signal(rsi3 > 85.0, rsi3 < 35.0, -1, 2)),
        ("H1_RSI6_L", "MEAN_REV", "L", 5, True, _hold_signal(rsi6 < 25.0, rsi6 > 65.0, 1, 6)),
        ("H1_RSI6_S", "MEAN_REV", "S", 5, False, _hold_signal(rsi6 > 75.0, rsi6 < 35.0, -1, 6)),
        ("H1_Z6_L", "MEAN_REV", "L", 4, True, _hold_signal(z6 < -1.8, z6 > 0.2, 1, 6)),
        ("H1_Z6_S", "MEAN_REV", "S", 4, False, _hold_signal(z6 > 1.8, z6 < -0.2, -1, 6)),
        ("H1_FADE_2ATR_L", "MEAN_REV", "L", 2, False, _hold_signal((o - c) > 2.0 * a24, pd.Series(False, index=c.index), 1, 2)),
        ("H1_FADE_2ATR_S", "MEAN_REV", "S", 2, False, _hold_signal((c - o) > 2.0 * a24, pd.Series(False, index=c.index), -1, 2)),
        # TREND_BO H1
        ("H1_DONCH12_LS", "TREND_BO", "LS", 8, True, pd.Series(np.where(c > h.rolling(12).max().shift(1), 1.0, np.where(c < l.rolling(12).min().shift(1), -1.0, np.nan)), index=c.index).ffill().fillna(0.0)),
        ("H1_DONCH24_LS", "TREND_BO", "LS", 14, True, pd.Series(np.where(c > h.rolling(24).max().shift(1), 1.0, np.where(c < l.rolling(24).min().shift(1), -1.0, np.nan)), index=c.index).ffill().fillna(0.0)),
        ("H1_DONCH48_LS", "TREND_BO", "LS", 24, True, pd.Series(np.where(c > h.rolling(48).max().shift(1), 1.0, np.where(c < l.rolling(48).min().shift(1), -1.0, np.nan)), index=c.index).ffill().fillna(0.0)),
        ("H1_EMA8_32_LS", "TREND_BO", "LS", 12, True, pd.Series(np.where(ema8 > ema32, 1.0, np.where(ema8 < ema32, -1.0, 0.0)), index=c.index)),
        ("H1_EMA24_96_LS", "TREND_BO", "LS", 24, True, pd.Series(np.where(ema24 > ema96, 1.0, np.where(ema24 < ema96, -1.0, 0.0)), index=c.index)),
        ("H1_TSMOM24_LS", "TREND_BO", "LS", 18, True, np.sign(c / c.shift(24) - 1.0).fillna(0.0)),
        ("H1_ORB_NY_LS", "TREND_BO", "LS", 5, True, _hold_signal((hr == 10) & (c > h.rolling(2).max().shift(1)), (hr >= 15), 1, 6) + _hold_signal((hr == 10) & (c < l.rolling(2).min().shift(1)), (hr >= 15), -1, 6)),
        ("H1_ORB_LON_LS", "TREND_BO", "LS", 5, True, _hold_signal((hr == 4) & (c > h.rolling(2).max().shift(1)), (hr >= 9), 1, 6) + _hold_signal((hr == 4) & (c < l.rolling(2).min().shift(1)), (hr >= 9), -1, 6)),
        # VOL_REGIME H1
        ("H1_NR_BO_LS", "VOL_REGIME", "LS", 8, True, _hold_signal((a6 / a24.clip(lower=1e-9) < 0.70) & (c > h.rolling(8).max().shift(1)), pd.Series(False, index=c.index), 1, 8) + _hold_signal((a6 / a24.clip(lower=1e-9) < 0.70) & (c < l.rolling(8).min().shift(1)), pd.Series(False, index=c.index), -1, 8)),
        ("H1_PANIC_REV_L", "VOL_REGIME", "L", 4, True, _hold_signal((c / c.shift(2) - 1.0) < -2.2 * vol48.shift(1), pd.Series(False, index=c.index), 1, 4)),
        ("H1_HIGHVOL_REV_S", "VOL_REGIME", "S", 4, False, _hold_signal((c / c.shift(2) - 1.0) > 2.2 * vol48.shift(1), pd.Series(False, index=c.index), -1, 4)),
        # CALENDAR_SESS H1
        ("H1_RTH_NY_L", "CALENDAR_SESS", "L", 6, True, ((hr >= 9) & (hr <= 15)).astype(float)),
        ("H1_OVN_L", "CALENDAR_SESS", "L", 12, True, ((hr >= 18) | (hr <= 7)).astype(float)),
        ("H1_OVN_S", "CALENDAR_SESS", "S", 12, False, -((hr >= 18) | (hr <= 7)).astype(float)),
    ]


def xsec_top_bot(score: pd.DataFrame, k: int, inv_vol: pd.DataFrame) -> pd.DataFrame:
    """Pesos transversales: compra los k mejores y vende los k peores por `score`, ponderados por 1/vol, 50 % por lado (dólar-neutro)."""
    rk_hi = score.rank(axis=1, ascending=False, method="first")
    rk_lo = score.rank(axis=1, ascending=True, method="first")
    n_ok = score.notna().sum(axis=1).to_numpy()[:, None]
    raw = pd.DataFrame(0.0, index=score.index, columns=score.columns)
    raw[(rk_hi <= k) & (n_ok >= 2 * k)] = 1.0
    raw[(rk_lo <= k) & (n_ok >= 2 * k)] = -1.0
    w_l = (raw.clip(lower=0.0) * inv_vol)
    w_s = ((-raw).clip(lower=0.0) * inv_vol)
    w_l = w_l.div(w_l.sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0) * 0.5
    w_s = w_s.div(w_s.sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0) * 0.5
    return (w_l - w_s).fillna(0.0)


# ------------------------------------------------------------------------------------------------- Cross-Asset D1
def _weights_cross_asset(bars: dict[str, SerieActiva], cal: pd.DatetimeIndex) -> list[tuple[MetaEstrategia, pd.DataFrame, pd.DataFrame, pd.DataFrame]]:
    """Construye 12 estrategias multi-activo estrictamente causales sobre ETFs y CME D1."""
    etf_cols = [s for s in ETFS_D1 if s in bars]
    C_etf = pd.DataFrame({s: bars[s].df["c"] for s in etf_cols}).reindex(cal).ffill()
    F_etf = pd.DataFrame({s: float(ETF_FRIC_RT_BPS[s]) / 10_000.0 for s in etf_cols}, index=cal)
    R_etf = C_etf.pct_change().clip(-0.25, 0.25)
    vol30 = (R_etf.rolling(30, min_periods=15).std() * np.sqrt(252.0)).clip(lower=0.05)
    inv_vol = 1.0 / vol30

    def _xsec_top_bot(score: pd.DataFrame, k: int = 4) -> pd.DataFrame:
        return xsec_top_bot(score, k, inv_vol)

    sect_cols = [s for s in ("XLK", "XLF", "XLE", "XLU", "XLV", "XLI") if s in C_etf]
    rp_cols = [s for s in ("SPY", "TLT", "GLD", "DBC", "HYG") if s in C_etf]

    # Bond Turn-of-Month (TLT/IEF long fin de mes, short inicio)
    dom = pd.Series(cal.day, index=cal)
    w_bond_tom = pd.DataFrame(0.0, index=cal, columns=["TLT", "IEF"])
    w_bond_tom.loc[dom >= 25, ["TLT", "IEF"]] = 0.5
    w_bond_tom.loc[dom <= 3, ["TLT", "IEF"]] = -0.5

    # Rotaciones binarias SPY/TLT y ES/GC
    w_eq_bond = pd.DataFrame(0.0, index=cal, columns=["SPY", "TLT"])
    m63 = (C_etf[["SPY", "TLT"]] / C_etf[["SPY", "TLT"]].shift(63) - 1.0)
    win_spy = m63["SPY"] > m63["TLT"]
    w_eq_bond.loc[win_spy, "SPY"] = 0.5
    w_eq_bond.loc[win_spy, "TLT"] = -0.5
    w_eq_bond.loc[~win_spy, "SPY"] = -0.5
    w_eq_bond.loc[~win_spy, "TLT"] = 0.5

    C_esgc = pd.DataFrame({"ES": bars["ES"].df.set_index(pd.to_datetime(bars["ES"].df["fecha"].astype(str)))["c"],
                           "GC": bars["GC"].df.set_index(pd.to_datetime(bars["GC"].df["fecha"].astype(str)))["c"]}).reindex(cal).ffill()
    F_esgc = pd.DataFrame({
        "ES": bars["ES"].df.set_index(pd.to_datetime(bars["ES"].df["fecha"].astype(str)))["fric_rt_pct"],
        "GC": bars["GC"].df.set_index(pd.to_datetime(bars["GC"].df["fecha"].astype(str)))["fric_rt_pct"],
    }).reindex(cal).ffill().fillna(0.0002)
    w_esgc = pd.DataFrame(0.0, index=cal, columns=["ES", "GC"])
    m63_eg = (C_esgc / C_esgc.shift(63) - 1.0)
    win_es = m63_eg["ES"] > m63_eg["GC"]
    w_esgc.loc[win_es, "ES"] = 0.5
    w_esgc.loc[win_es, "GC"] = -0.5
    w_esgc.loc[~win_es, "ES"] = -0.5
    w_esgc.loc[~win_es, "GC"] = 0.5

    w_rp = inv_vol[rp_cols].div(inv_vol[rp_cols].sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0)

    items = [
        ("XASSET_XSMOM_21d", "CROSS_ASSET", "XSEC", 15, True, len(etf_cols), C_etf, _xsec_top_bot(C_etf / C_etf.shift(21) - 1.0, 4), F_etf),
        ("XASSET_XSMOM_63d", "CROSS_ASSET", "XSEC", 30, True, len(etf_cols), C_etf, _xsec_top_bot(C_etf / C_etf.shift(63) - 1.0, 4), F_etf),
        ("XASSET_XSMOM_126d", "CROSS_ASSET", "XSEC", 45, True, len(etf_cols), C_etf, _xsec_top_bot(C_etf / C_etf.shift(126) - 1.0, 4), F_etf),
        ("XASSET_XSREV_5d", "CROSS_ASSET", "XSEC", 4, True, len(etf_cols), C_etf, _xsec_top_bot(-(C_etf / C_etf.shift(5) - 1.0), 4), F_etf),
        ("XASSET_XSREV_10d", "CROSS_ASSET", "XSEC", 7, True, len(etf_cols), C_etf, _xsec_top_bot(-(C_etf / C_etf.shift(10) - 1.0), 4), F_etf),
        ("XASSET_LOWVOL_BETA", "CROSS_ASSET", "XSEC", 20, True, len(etf_cols), C_etf, _xsec_top_bot(-vol30, 4), F_etf),
        ("XASSET_EQ_BOND_ROT_63d", "CROSS_ASSET", "LS", 30, True, 2, C_etf[["SPY", "TLT"]], w_eq_bond, F_etf[["SPY", "TLT"]]),
        ("XASSET_EQ_GOLD_ROT_63d", "CROSS_ASSET", "LS", 30, True, 2, C_esgc, w_esgc, F_esgc),
        ("XASSET_SECT_MOM_21d", "CROSS_ASSET", "XSEC", 15, True, len(sect_cols), C_etf[sect_cols], _xsec_top_bot(C_etf[sect_cols] / C_etf[sect_cols].shift(21) - 1.0, 2), F_etf[sect_cols]),
        ("XASSET_SECT_REV_5d", "CROSS_ASSET", "XSEC", 4, True, len(sect_cols), C_etf[sect_cols], _xsec_top_bot(-(C_etf[sect_cols] / C_etf[sect_cols].shift(5) - 1.0), 2), F_etf[sect_cols]),
        ("XASSET_RISK_PARITY_5", "CROSS_ASSET", "L", 21, True, len(rp_cols), C_etf[rp_cols], w_rp, F_etf[rp_cols]),
        ("XASSET_BOND_TOM", "CROSS_ASSET", "LS", 4, True, 2, C_etf[["TLT", "IEF"]], w_bond_tom, F_etf[["TLT", "IEF"]]),
    ]
    out = []
    for rname, arch, dtype, hold_b, is_p, na, C_sub, W_sub, F_sub in items:
        meta = MetaEstrategia(
            strat_id=f"{rname}__XASSET",
            rule_name=rname,
            archetype=arch,
            timeframe="D1",
            asset_key="MULTI_ASSET",
            asset_class="MultiAsset",
            direction_type=dtype,
            expected_hold_bars=hold_b,
            is_edgelab_prior=is_p,
            is_multi_asset=True,
            n_assets_used=na,
        )
        out.append((meta, C_sub, W_sub, F_sub))
    return out


def generate_universe(
    bars: dict[str, SerieActiva],
    calendar_dates: pd.DatetimeIndex,
    include_null: bool = True,
) -> tuple[pd.DataFrame, np.ndarray, np.ndarray, np.ndarray]:
    """Genera el universo completo de estrategias + contrapartes GEN_NULO alineado a `calendar_dates`."""
    metas: list[dict] = []
    r1x_list: list[np.ndarray] = []
    r2x_list: list[np.ndarray] = []
    tr_list: list[np.ndarray] = []

    def _add(meta: MetaEstrategia, r1: np.ndarray, r2: np.ndarray, tr: np.ndarray) -> None:
        metas.append(meta.__dict__)
        r1x_list.append(r1)
        r2x_list.append(r2)
        tr_list.append(tr)

    for key, sa in bars.items():
        df = sa.df
        if sa.timeframe == "H1":
            specs = _rules_h1(df)
        elif sa.has_ohlc:
            specs = _rules_cme_d1(df)
        else:
            specs = _rules_etf_d1(df)

        for rname, arch, dtype, hold_b, is_prior, pos in specs:
            sid = f"{rname}__{key}"
            meta = MetaEstrategia(
                strat_id=sid,
                rule_name=rname,
                archetype=arch,
                timeframe=sa.timeframe,
                asset_key=key,
                asset_class=sa.asset_class,
                direction_type=dtype,
                expected_hold_bars=hold_b,
                is_edgelab_prior=is_prior,
                is_multi_asset=False,
                n_assets_used=1,
            )
            r1, r2, tr = backtest_single_series(df, pos, calendar_dates, is_h1=(sa.timeframe == "H1"))
            _add(meta, r1, r2, tr)

            if include_null:
                npos = _null_position_like(pos, sid, df, max_hold_bars=max(hold_b * 2, 20))
                nr1, nr2, ntr = backtest_single_series(df, npos, calendar_dates, is_h1=(sa.timeframe == "H1"))
                nmeta = MetaEstrategia(
                    strat_id=f"NULL__{sid}",
                    rule_name=f"NULL_{rname}",
                    archetype=arch,
                    timeframe=sa.timeframe,
                    asset_key=key,
                    asset_class=sa.asset_class,
                    direction_type=dtype,
                    expected_hold_bars=hold_b,
                    is_edgelab_prior=False,
                    is_multi_asset=False,
                    n_assets_used=1,
                    is_null=True,
                    parent_id=sid,
                )
                _add(nmeta, nr1, nr2, ntr)

    # Multi-Asset D1
    for meta, C_sub, W_sub, F_sub in _weights_cross_asset(bars, calendar_dates):
        r1, r2, tr = backtest_weights_matrix(C_sub, W_sub, F_sub, calendar_dates)
        _add(meta, r1, r2, tr)
        if include_null:
            # Permutación causal determinista de signos de fila sobre el mismo turnover/friccion
            dates_int = np.asarray(calendar_dates.strftime("%Y%m%d"), dtype=np.int64)
            W_null = W_sub.copy()
            prev_active = False
            cur_flip = 1.0
            for i in range(len(W_null)):
                act = float(W_sub.iloc[i].abs().sum()) > 0.0
                if not act:
                    prev_active = False
                    continue
                if not prev_active or (i % max(meta.expected_hold_bars, 1) == 0):
                    h = hashlib.sha256(f"{meta.strat_id}:{int(dates_int[i])}:{i}".encode("ascii")).digest()
                    cur_flip = 1.0 if (h[0] & 1) == 0 else -1.0
                    prev_active = True
                W_null.iloc[i] = W_sub.iloc[i] * cur_flip
            nr1, nr2, ntr = backtest_weights_matrix(C_sub, W_null, F_sub, calendar_dates)
            nmeta = MetaEstrategia(
                strat_id=f"NULL__{meta.strat_id}",
                rule_name=f"NULL_{meta.rule_name}",
                archetype=meta.archetype,
                timeframe=meta.timeframe,
                asset_key=meta.asset_key,
                asset_class=meta.asset_class,
                direction_type=meta.direction_type,
                expected_hold_bars=meta.expected_hold_bars,
                is_edgelab_prior=False,
                is_multi_asset=True,
                n_assets_used=meta.n_assets_used,
                is_null=True,
                parent_id=meta.strat_id,
            )
            _add(nmeta, nr1, nr2, ntr)

    cat = pd.DataFrame(metas)
    R1 = np.column_stack(r1x_list).astype(np.float32)
    R2 = np.column_stack(r2x_list).astype(np.float32)
    TR = np.column_stack(tr_list).astype(np.float32)
    return cat, R1, R2, TR
