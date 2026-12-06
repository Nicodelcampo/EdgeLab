"""Reglas D1 y scores cross-sectional transferidos desde SQX, AlgoCloud SCORES y Mini-Builder hacia MetaSimu Futuros D1.

Todas las señales se calculan estrictamente con barras `<= t` (decisión al cierre `t` cobra `t+1`), son simétricas o
pareadas L/S, y omiten el pool H1 genérico (refutado por fricción en `METASIMU_FUTUROS`).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from edgelab.bloques_registro import bloques_habilitados
from edgelab.metasimu.datos_v2 import SerieActivaV2
from edgelab.metasimu.generador import _atr, _ema, _hold_signal, _rsi, _sma
from edgelab.metasimu.generador_v2 import MetaEstrategiaV2, _null_signal_v2, generate_universe_v2
from edgelab.metasimu.motor_v2 import backtest_single_v2, backtest_weights_matrix_v2


def _dias_habiles_restantes_d1(fechas: pd.DatetimeIndex) -> np.ndarray:
    out = np.empty(len(fechas), dtype=np.int32)
    cache: dict[tuple[int, int], pd.DatetimeIndex] = {}
    for i, ts in enumerate(fechas):
        key = (ts.year, ts.month)
        if key not in cache:
            ini = pd.Timestamp(year=ts.year, month=ts.month, day=1)
            cache[key] = pd.bdate_range(ini, ini + pd.offsets.MonthEnd(0))
        out[i] = int((cache[key] >= ts.normalize()).sum())
    return out


def reglas_d1_transferidas(
    df: pd.DataFrame,
    key: str,
    solo_habilitados: bool = True,
) -> list[tuple[str, str, str, int, bool, bool, pd.Series]]:
    """Genera reglas D1 transferidas desde SQX (2003-2011) y bloques nativos del Mini-Builder (todas causales `<= t`)."""
    hab = bloques_habilitados(motor="metasimu") if solo_habilitados else None
    o, h, low, c = df["o"], df["h"], df["l"], df["c"]
    a20 = _atr(df, 20, True)
    a5 = _atr(df, 5, True)
    sma20 = _sma(c, 20)
    sd20 = c.rolling(20, min_periods=20).std(ddof=1)
    bb_up, bb_lo = sma20 + 2.0 * sd20, sma20 - 2.0 * sd20

    ema20 = _ema(c, 20)
    kc_up, kc_lo = ema20 + 1.5 * a20, ema20 - 1.5 * a20
    macd = _ema(c, 12) - _ema(c, 26)
    sig_macd = _ema(macd, 9)

    h20_prev = h.rolling(20, min_periods=20).max().shift(1)
    l20_prev = low.rolling(20, min_periods=20).min().shift(1)
    h10_prev = h.rolling(10, min_periods=10).max().shift(1)
    l10_prev = low.rolling(10, min_periods=10).min().shift(1)

    rango = (h - low).abs()
    nr7_prev = (rango.shift(1) <= rango.rolling(7, min_periods=7).min().shift(1) + 1e-12) & (rango.shift(1) > 0.0)
    exp_rango = rango > 1.5 * a20

    # 1) SQX EURUSD top firma: ATR_exp + BB_BAND + BREAKOUT_HL
    ent_bb_hl_l = (a5 > a20) & (c > bb_up) & (c > h20_prev)
    ent_bb_hl_s = (a5 > a20) & (c < bb_lo) & (c < l20_prev)
    pos_bb_hl = _hold_signal(ent_bb_hl_l, c < l10_prev, 1, 15) + _hold_signal(ent_bb_hl_s, c > h10_prev, -1, 15)
    pos_bb_hl = pos_bb_hl.clip(-1.0, 1.0)

    # 2) SQX KC_CHANNEL + ATR + MACD
    ent_kc_l = (c > kc_up) & (macd > sig_macd) & (a5 > a20)
    ent_kc_s = (c < kc_lo) & (macd < sig_macd) & (a5 > a20)
    pos_kc = _hold_signal(ent_kc_l, c < ema20, 1, 15) + _hold_signal(ent_kc_s, c > ema20, -1, 15)
    pos_kc = pos_kc.clip(-1.0, 1.0)

    # 3) AlgoCloud NR7 Breakout simétrico D1
    pos_nr7 = _hold_signal(nr7_prev & (c > h.shift(1)), pd.Series(False, index=c.index), 1, 5) + _hold_signal(
        nr7_prev & (c < low.shift(1)), pd.Series(False, index=c.index), -1, 5
    )
    pos_nr7 = pos_nr7.clip(-1.0, 1.0)

    # 4) SQX USDJPY top firma: BREAKOUT_HL + RANGE_EXP
    pos_rbo = _hold_signal(exp_rango & (c > h10_prev), c < sma20, 1, 8) + _hold_signal(
        exp_rango & (c < l10_prev), c > sma20, -1, 8
    )
    pos_rbo = pos_rbo.clip(-1.0, 1.0)

    # 5) Mini-Builder IBS diario nativo (p=0.014) pareado L/S
    ibs = (c - low) / (h - low).clip(lower=1e-9)
    pos_ibs_l = _hold_signal(ibs < 0.20, ibs > 0.80, 1, 3)
    pos_ibs_s = _hold_signal(ibs > 0.80, ibs < 0.20, -1, 3)

    # 6) Mini-Builder TOM ventana corregida (penúltimo día hábil, hold 4 sesiones)
    fechas_dt = pd.to_datetime(df["fecha"].astype(str), format="%Y%m%d")
    rest = _dias_habiles_restantes_d1(pd.DatetimeIndex(fechas_dt))
    mes = pd.DatetimeIndex(fechas_dt).to_period("M").to_numpy()
    tom_cond = rest == 2
    tom_ini = pd.Series(tom_cond & ~pd.Series(tom_cond).groupby(mes).shift(1, fill_value=False).to_numpy(dtype=bool), index=c.index)
    pos_tom_l = _hold_signal(tom_ini, pd.Series(False, index=c.index), 1, 4)
    pos_tom_s = _hold_signal(tom_ini, pd.Series(False, index=c.index), -1, 4)

    candidatas = [
        ("SQX_STOP_BB_HL_LS", "TREND_BO", "LS", 15, True, True, pos_bb_hl, "SQX_STOP_BB_HL_LS"),
        ("SQX_STOP_KC_ATR_LS", "TREND_BO", "LS", 15, True, True, pos_kc, "SQX_STOP_KC_ATR_LS"),
        ("SQX_STOP_NR7_BO_LS", "VOL_REGIME", "LS", 5, True, True, pos_nr7, "SQX_STOP_NR7_BO_LS"),
        ("SQX_STOP_RANGE_BO_LS", "VOL_REGIME", "LS", 8, True, True, pos_rbo, "SQX_STOP_RANGE_BO_LS"),
        ("MB_IBS_NATIVO_L", "MEAN_REV", "L", 3, True, True, pos_ibs_l, "GAT_IBS_DIARIO_LONG"),
        ("MB_IBS_NATIVO_S", "MEAN_REV", "S", 3, False, True, pos_ibs_s, "GAT_IBS_DIARIO_LONG"),
        ("MB_TOM_VENTANA_L", "CALENDAR_SESS", "L", 4, True, True, pos_tom_l, "GAT_TOM_VENTANA_LONG"),
        ("MB_TOM_VENTANA_S", "CALENDAR_SESS", "S", 4, False, True, pos_tom_s, "GAT_TOM_VENTANA_LONG"),
    ]
    out: list[tuple[str, str, str, int, bool, bool, pd.Series]] = []
    for rname, arch, dtype, hold_b, p1, psym, pos, reg_id in candidatas:
        if hab is not None and reg_id not in hab:
            continue
        out.append((rname, arch, dtype, hold_b, p1, psym, pos))
    return out


def _xsec_pesos_normalizados(score_df: pd.DataFrame, inv_vol: pd.DataFrame, k: int = 3, reb_cada: int = 5) -> pd.DataFrame:
    """Construye matriz causal de pesos L/S por ranking cross-sectional con `sum(|w|) <= 1.0` y rebalanceo cada `reb_cada` días."""
    W = pd.DataFrame(0.0, index=score_df.index, columns=score_df.columns)
    vals = score_df.to_numpy(dtype=np.float64)
    iv = inv_vol.to_numpy(dtype=np.float64)
    n_rows, n_cols = vals.shape
    last_w = np.zeros(n_cols, dtype=np.float64)
    for i in range(n_rows):
        if i % max(int(reb_cada), 1) == 0:
            row = vals[i]
            ok = np.flatnonzero(np.isfinite(row) & np.isfinite(iv[i]) & (iv[i] > 0.0))
            if len(ok) >= 2 * k:
                orden = ok[np.argsort(row[ok])]
                shorts = orden[:k]
                longs = orden[-k:]
                w_new = np.zeros(n_cols, dtype=np.float64)
                w_new[longs] = iv[i, longs]
                w_new[shorts] = -iv[i, shorts]
                s_l = w_new[longs].sum()
                s_s = -w_new[shorts].sum()
                if s_l > 0:
                    w_new[longs] *= 0.5 / s_l
                if s_s > 0:
                    w_new[shorts] *= 0.5 / s_s
                last_w = w_new
            else:
                last_w = np.zeros(n_cols, dtype=np.float64)
        W.iloc[i] = last_w
    return W


def _linreg_slope_norm(C_df: pd.DataFrame, w: int = 20) -> pd.DataFrame:
    """Pendiente causal de regresión lineal de log-precio sobre `w` días normalizada por desvío."""
    log_c = np.log(C_df.clip(lower=1e-9))
    x = np.arange(w, dtype=np.float64)
    x_c = x - x.mean()
    denom = float(np.sum(x_c * x_c))
    out = pd.DataFrame(np.nan, index=C_df.index, columns=C_df.columns)
    for col in C_df.columns:
        arr = log_c[col].to_numpy(dtype=np.float64)
        res = np.full(len(arr), np.nan, dtype=np.float64)
        for i in range(w - 1, len(arr)):
            win = arr[i - w + 1: i + 1]
            if np.all(np.isfinite(win)):
                slope = float(np.dot(x_c, win - win.mean()) / denom)
                sd = float(np.std(np.diff(win), ddof=1)) if w > 2 else 1.0
                res[i] = slope / max(sd, 1e-6)
        out[col] = res
    return out


def reglas_xsec_algocloud(
    bars: dict[str, SerieActivaV2],
    calendar_dates: pd.DatetimeIndex | np.ndarray,
    solo_habilitados: bool = True,
) -> list[tuple[MetaEstrategiaV2, pd.DataFrame, pd.DataFrame, pd.DataFrame]]:
    """Adapta los 4 scores de AlgoCloud (`SCORES`) al universo D1 de futuros CME."""
    cal = pd.DatetimeIndex(calendar_dates)
    d1_keys = sorted(k for k, sa in bars.items() if sa.timeframe == "D1")
    if len(d1_keys) < 4:
        return []
    hab = bloques_habilitados(motor="metasimu") if solo_habilitados else None

    c_dict, f_dict = {}, {}
    for k in d1_keys:
        df_k = bars[k].df
        dt_k = pd.to_datetime(df_k["fecha"].astype(str), format="%Y%m%d")
        c_dict[k] = pd.Series(df_k["c"].to_numpy(dtype=np.float64), index=dt_k)
        f_ser = df_k["fric_rt_pct"] if "fric_rt_pct" in df_k else pd.Series(0.0002, index=df_k.index)
        f_dict[k] = pd.Series(f_ser.to_numpy(dtype=np.float64), index=dt_k)

    C_df = pd.DataFrame(c_dict).reindex(cal).ffill()
    F_df = pd.DataFrame(f_dict).reindex(cal).ffill().fillna(0.0002)
    R_df = C_df.pct_change().clip(-0.25, 0.25)
    vol30 = (R_df.rolling(30, min_periods=15).std() * np.sqrt(252.0)).clip(lower=0.05)
    inv_vol = 1.0 / vol30

    k_n = min(3, max(1, len(d1_keys) // 3))
    sc_roc = 0.5 * (C_df / C_df.shift(21) - 1.0) + 0.5 * (C_df / C_df.shift(63) - 1.0)
    sc_neg_rsi = pd.DataFrame({col: -_rsi(C_df[col], 5) for col in C_df.columns}, index=cal)
    sc_linreg = _linreg_slope_norm(C_df, w=20)
    sc_rel_str = C_df / C_df.rolling(63, min_periods=40).mean() - 1.0

    specs = [
        ("XSEC_AC_ROC", 10, 5, sc_roc),
        ("XSEC_AC_NEG_RSI", 3, 2, sc_neg_rsi),
        ("XSEC_AC_LINREG_SLOPE", 10, 5, sc_linreg),
        ("XSEC_AC_REL_STRENGTH", 15, 5, sc_rel_str),
    ]
    out = []
    for rname, hold_b, reb, sc in specs:
        if hab is not None and rname not in hab:
            continue
        W_df = _xsec_pesos_normalizados(sc, inv_vol, k=k_n, reb_cada=reb)
        meta = MetaEstrategiaV2(
            strat_id=f"{rname}__FUT_XSEC",
            rule_name=rname,
            archetype="CROSS_ASSET",
            timeframe="D1",
            asset_key="FUTUROS_D1",
            asset_class="MultiAsset",
            direction_type="XSEC",
            expected_hold_bars=hold_b,
            is_edgelab_prior=True,
            is_prior_sym=True,
            is_multi_asset=True,
            n_assets_used=len(d1_keys),
        )
        out.append((meta, C_df, W_df, F_df))
    return out


def construir_universo_futuros_d1_conectado(
    bars: dict[str, SerieActivaV2],
    calendar_dates: pd.DatetimeIndex | np.ndarray,
    include_nulls: bool = False,
    solo_habilitados: bool = True,
) -> dict:
    """Construye universo MetaSimu Futuros D1 puro (0 reglas H1) + reglas SQX STOP D1 + nativos MB + AlgoCloud SCORES."""
    d1_bars = {k: sa for k, sa in bars.items() if sa.timeframe == "D1"}
    if not d1_bars:
        raise ValueError("Se requiere al menos una serie D1")
    cal = pd.DatetimeIndex(calendar_dates)
    base = generate_universe_v2(
        d1_bars,
        cal,
        include_nulls=include_nulls,
        save_h1_pos_dir="NONE",
        compute_timing_100=True,
        cross_asset=False,
    )

    metas = base["cat"].to_dict("records")
    campos = ("r1", "r_dyn", "r2", "r_delay1", "r_alpha", "r_timing", "r_expo", "p_daily", "tr")
    buckets = {c: [base[c][:, j] for j in range(base[c].shape[1])] for c in campos}

    def _push(meta: MetaEstrategiaV2, res: dict[str, np.ndarray]) -> None:
        metas.append(meta.__dict__)
        for c in campos:
            buckets[c].append(res[c])

    existentes = set(base["cat"]["strat_id"].astype(str))
    for key, sa in d1_bars.items():
        for rname, arch, dtype, hold_b, p1, psym, pos in reglas_d1_transferidas(sa.df, key, solo_habilitados=solo_habilitados):
            if rname == "MB_IBS_NATIVO_L" and f"IBS_L__{key}" in existentes:
                continue
            if rname == "MB_IBS_NATIVO_S" and f"IBS_S__{key}" in existentes:
                continue
            sid = f"{rname}__{key}"
            meta = MetaEstrategiaV2(
                strat_id=sid, rule_name=rname, archetype=arch, timeframe="D1",
                asset_key=key, asset_class=sa.asset_class, direction_type=dtype,
                expected_hold_bars=hold_b, is_edgelab_prior=p1, is_prior_sym=psym,
                is_multi_asset=False, n_assets_used=1,
            )
            res = backtest_single_v2(sa.df, pos, cal, has_ohlc=sa.has_ohlc, compute_timing_100=True)
            _push(meta, res)
            if include_nulls:
                for nkind, pres_dir in (("NULO_SIM", False), ("NULO_DIR", True)):
                    npos = _null_signal_v2(pos, sid, sa.df, hold_b, preserve_direction=pres_dir, dtype=dtype)
                    nres = backtest_single_v2(sa.df, npos, cal, has_ohlc=sa.has_ohlc, compute_timing_100=False)
                    nmeta = MetaEstrategiaV2(
                        strat_id=f"{nkind}__{sid}", rule_name=f"{nkind}_{rname}", archetype=arch,
                        timeframe="D1", asset_key=key, asset_class=sa.asset_class,
                        direction_type=dtype, expected_hold_bars=hold_b,
                        is_edgelab_prior=False, is_prior_sym=False, is_multi_asset=False,
                        n_assets_used=1, null_kind=nkind, parent_id=sid,
                    )
                    _push(nmeta, nres)

    for meta, C_sub, W_sub, F_sub in reglas_xsec_algocloud(d1_bars, cal, solo_habilitados=solo_habilitados):
        res = backtest_weights_matrix_v2(C_sub, W_sub, F_sub, cal, compute_timing_100=True)
        _push(meta, res)

    return {
        "cat": pd.DataFrame(metas),
        **{c: np.column_stack(buckets[c]).astype(np.float32) for c in campos},
        "asset_keys": base["asset_keys"],
        "asset_ret10": base["asset_ret10"],
        "asset_f1": base["asset_f1"],
        "asset_fdyn": base["asset_fdyn"],
        "asset_f2": base["asset_f2"],
    }
