#!/usr/bin/env python3
"""FLUJOS-INST-20Y: Rebalanceo Pension 60/40, Ciclo OpEx/VIX-Expiry, Oro Overnight vs BH y eVRP CBOE Neutral (2006 -> 2026-09).

Pre-registro: docs/research/flujos_inst_20y_20261128/PREREGISTRO.md (K32/K34/K51/K58/K61/K64).
Evalua ESTRICTAMENTE sobre DESC (144m) + REP (42m) = 186m; HOLDOUT A5 (63m) y >=2026-10-01 SELLADOS (NaN).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import macro_risk_premia_20261127 as MRP  # noqa: E402
from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque, exigir_sin_holdout_no_abierto  # noqa: E402
from edgelab.research.alineacion_horaria import exigir_alineada, exigir_cierre_causal_diario  # noqa: E402
from edgelab.research.m1_intradia import leer_m1nt8  # noqa: E402
from marco_sin_forward import stats_monthly_10vol  # noqa: E402
from registro_global import exigir_contada  # noqa: E402

PRE = "docs/research/flujos_inst_20y_20261128/PREREGISTRO.md"
OUT = ROOT / "docs/research/flujos_inst_20y_20261128"
OUT.mkdir(parents=True, exist_ok=True)
DK = ROOT / "data/m1dk"
CORTE_TS = pd.Timestamp("2026-10-01")


def _extract_cme_sessions(sym: str) -> pd.DataFrame:
    """Extrae RTH (08:30 -> 16:00 NY), Overnight (18:00 prev -> 08:30 NY) y D1 cierre 17:00 NY (< 2026-10-01)."""
    D = leer_m1nt8(ROOT / f"data/m1nt8/{sym}_M1_nonadj_utc.parquet")
    assert D.index.max() < CORTE_TS, f"TERMINAL breach in {sym}!"
    hhmm = D.index.hour * 100 + D.index.minute
    d_ny = D.index.normalize()

    # RTH 08:30 -> 16:00 NY (cubre COMEX oro desde 08:20/08:30 y equity 09:30 -> 16:00)
    rth_lo = 830 if sym == "GC" else 930
    rth = D[(hhmm >= rth_lo) & (hhmm <= 1600) & (d_ny.dayofweek < 5)].copy()
    rth["d"] = rth.index.normalize()
    g_rth = rth.groupby("d")
    px_open_rth = g_rth["o"].first()
    px_close_rth = g_rth["c"].last()

    # Sesion D1 CME (18:00 NY dia t-1 -> 17:00 NY dia t)
    d_cme = (D.index + pd.Timedelta(hours=6)).normalize()
    D_cme = D[d_cme.dayofweek < 5].copy()
    D_cme["ses"] = d_cme[d_cme.dayofweek < 5]
    px_close_d1 = D_cme.groupby("ses")["c"].last()

    out = pd.DataFrame({
        "open_rth": px_open_rth,
        "close_rth": px_close_rth,
        "close_d1": px_close_d1,
    }).dropna(subset=["open_rth", "close_rth"])
    out["r_rth"] = (out["close_rth"] / out["open_rth"] - 1.0).clip(-0.15, 0.15)
    out["r_ovn"] = (out["open_rth"] / out["close_rth"].shift(1) - 1.0).clip(-0.15, 0.15)
    out["r_c2c"] = (out["close_rth"] / out["close_rth"].shift(1) - 1.0).clip(-0.15, 0.15)
    out["r_d1"] = (out["close_d1"] / out["close_d1"].shift(1) - 1.0).clip(-0.15, 0.15)
    out["fric_pts_mini"] = float(costos.friccion_rt_puntos(sym))
    out["fric_pct_mini"] = out["fric_pts_mini"] / out["close_rth"]
    if sym == "GC":
        out["fric_pts_micro"] = float(costos.friccion_rt_puntos("MGC"))
        out["fric_pct_micro"] = out["fric_pts_micro"] / out["close_rth"]
    else:
        out["fric_pts_micro"] = np.nan
        out["fric_pct_micro"] = np.nan
    return out


def _verify_k58_wti(wti_s: pd.DataFrame) -> dict:
    """Verifica K58 en LIGHTCMDUSD (WTI Dukascopy) en precios diarios contra USO (rango 2024)."""
    _, uso, _ = MRP._fetch_one("USO")
    w16 = wti_s["wti_1600"].where(lambda s: s > 0).dropna()
    c0 = exigir_alineada(
        w16.loc["2024-01-01":"2024-12-31"],
        uso.loc["2024-01-01":"2024-12-31"],
        corr_min=0.75,
        desfases_min=[-1440, 0, 1440],
        etiqueta="WTI_DK_vs_USO",
    )
    return {"wti_dk_vs_uso_corr": round(float(c0), 4)}


def _extract_wti_sessions() -> pd.DataFrame:
    cache_wti = DK / "wti_sessions_v1.parquet"
    if cache_wti.exists():
        df_c = pd.read_parquet(cache_wti)
        if df_c.index.max() < CORTE_TS and len(df_c) > 4000:
            return df_c
    chunks = []
    valid_dk = set()
    for m_ny in (540, 960, 1020):  # 09:00, 16:00, 17:00 NY
        m_dk = (m_ny + 420) % 1440
        for d in range(-5, 1):
            valid_dk.add((m_dk + d) % 1440)
    for ch in pd.read_csv(DK / "LIGHTCMDUSD-M1-.csv", usecols=["Date", "Time", "Close"], dtype={"Date": str, "Time": str, "Close": float}, chunksize=800_000):
        ch = ch[(ch["Date"] <= "20260930") & (ch["Close"] > 0)]
        if not len(ch):
            continue
        hhmm = ch["Time"].str.slice(0, 2).astype(int) * 60 + ch["Time"].str.slice(3, 5).astype(int)
        sub = ch[hhmm.isin(valid_dk)].copy()
        if not len(sub):
            continue
        dt_ny = pd.to_datetime(sub["Date"] + " " + sub["Time"], format="%Y%m%d %H:%M:%S") - pd.Timedelta(hours=7)
        sub["ny_date"] = dt_ny.dt.normalize()
        sub["ny_min"] = dt_ny.dt.hour * 60 + dt_ny.dt.minute
        chunks.append(sub[["ny_date", "ny_min", "Close"]])
    raw = pd.concat(chunks, ignore_index=True).sort_values(["ny_date", "ny_min"])
    out = pd.DataFrame(index=pd.DatetimeIndex(sorted(raw["ny_date"].unique())))
    for col, tgt in (("wti_0900", 540), ("wti_1600", 960), ("wti_1700", 1020)):
        sub = raw[(raw["ny_min"] <= tgt) & (raw["ny_min"] >= tgt - 5)]
        out[col] = sub.groupby("ny_date")["Close"].last().reindex(out.index)
    out = out[(out.index >= "2006-01-01") & (out.index < "2026-10-01") & (out.index.dayofweek < 5)].copy()
    out["wti_1700_prev"] = out["wti_1700"].ffill().shift(1)
    out.to_parquet(cache_wti)
    return out


def _month_positions(idx: pd.DatetimeIndex) -> tuple[pd.Series, pd.Series, pd.Series]:
    ym = idx.to_period("M")
    pos_ini = pd.Series(0, index=idx)
    pos_fin = pd.Series(0, index=idx)
    for m in ym.unique():
        ix = np.flatnonzero(ym == m)
        pos_ini.iloc[ix] = np.arange(1, len(ix) + 1)
        pos_fin.iloc[ix] = np.arange(len(ix), 0, -1)
    return pos_ini, pos_fin, pd.Series(ym, index=idx)


def _stats_dr(daily_s: pd.Series, blq: pd.Series) -> dict:
    # Agrupacion mensual estricta SOLO dentro de meses DESC y REP completos (cero fuga A5 K64)
    m_all = daily_s.groupby(daily_s.index.to_period("M")).sum()
    mb = pd.Series([a5_bloque(int(f"{p.year:04d}{p.month:02d}15")) for p in m_all.index], index=m_all.index)
    m_desc = m_all[mb == "DESC"]
    m_rep = m_all[mb == "REP"]
    m_dr = m_all[mb.isin(["DESC", "REP"])]
    return {
        "DESC": stats_monthly_10vol(m_desc),
        "REP": stats_monthly_10vol(m_rep),
        "DESC_REP": stats_monthly_10vol(m_dr),
        "m_dr": m_dr,
    }


def _pension_60_40(PX: pd.DataFrame, R: pd.DataFrame, eq_sym: str, bd_sym: str, pos_fin: pd.Series, pos_ini: pd.Series, ym: pd.Series, placebo: bool = False) -> tuple[pd.Series, pd.Series]:
    px_eq = PX[eq_sym].ffill()
    px_bd = PX[bd_sym].ffill()
    m_start_eq = px_eq.groupby(ym).transform("first").shift(1)  # primer cierre del mes -> baseline estable
    # Usar ultimo cierre del mes anterior como referencia exacta del rendimiento MTD
    prev_end_eq = px_eq.groupby(ym).last().shift(1)
    prev_end_bd = px_bd.groupby(ym).last().shift(1)
    ref_eq = ym.map(prev_end_eq).astype(float)
    ref_bd = ym.map(prev_end_bd).astype(float)
    gap_mtd = (px_eq / ref_eq - 1.0) - (px_bd / ref_bd - 1.0)

    sig = pd.Series(0.0, index=PX.index)
    if not placebo:
        anchor = gap_mtd.where(pos_fin == 5).ffill()
        act = (pos_fin <= 4) & anchor.notna()
        # Si equity supero a bonos MTD (>0), vender equity (-1) y comprar bonos (+1)
        sig[act] = -np.sign(anchor[act])
    else:
        anchor = gap_mtd.where(pos_ini == 5).ffill()
        act = pos_ini.isin([6, 7, 8, 9]) & anchor.notna()
        sig[act] = -np.sign(anchor[act])

    v_eq = (R[eq_sym].rolling(60, min_periods=20).std() * np.sqrt(252.0)).clip(lower=0.04)
    v_bd = (R[bd_sym].rolling(60, min_periods=20).std() * np.sqrt(252.0)).clip(lower=0.04)
    W = pd.DataFrame(0.0, index=PX.index, columns=R.columns)
    w_eq = sig / v_eq
    w_bd = -sig / v_bd
    gs = (w_eq.abs() + w_bd.abs()).replace(0.0, np.nan).fillna(1.0)
    W[eq_sym] = (w_eq / gs).where(sig != 0.0, 0.0)
    W[bd_sym] = (w_bd / gs).where(sig != 0.0, 0.0)
    net1, net2, turn = MRP._eval_weights(R, W, tx_bps=5.0, eq_borrow_bps=100.0, noneq_borrow_bps=50.0)
    return net1, net2


def main() -> int:
    exigir_contada(PRE)
    t0 = time.time()

    # 1. Cargar ETFs Yahoo (< 2026-10-01)
    etf_syms = ["SPY", "TLT", "IEF", "EWG", "EWU", "EWJ", "GLD"]
    PX_etf = pd.DataFrame({s: MRP._fetch_one(s)[1] for s in etf_syms}).sort_index()
    PX_etf = PX_etf[(PX_etf.index >= "2006-01-01") & (PX_etf.index < CORTE_TS)]
    R_etf = PX_etf.pct_change()
    idx = PX_etf.index
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in idx], index=idx)
    mask_dr = blq.isin(["DESC", "REP"])
    exigir_sin_holdout_no_abierto(idx[mask_dr].strftime("%Y%m%d").astype(int).tolist(), "FLUJOS_INST_20Y")

    # 2. Cargar M1 NT8 (ES, NQ, YM, RTY, GC) + CBOE IV (< 2026-10-01)
    cme_feats = {s: _extract_cme_sessions(s) for s in ("ES", "NQ", "YM", "RTY", "GC")}
    cb = pd.read_parquet(ROOT / "data/m1nt8/cboe_volatility_daily.parquet")
    cb = cb[cb.index < CORTE_TS].copy()
    exigir_cierre_causal_diario(16.25, 17.00, "CBOE_1615_vs_CME_1700_NY")

    cal = pd.read_parquet(ROOT / "data/m1nt8/us_market_events_calendar_2006_2026.parquet")
    cal = cal[cal.index < CORTE_TS].copy()

    # ---- INST1: Pension 60/40 Rebalance ----
    pos_ini, pos_fin, ym = _month_positions(idx)
    i1_spy_1x, i1_spy_2x = _pension_60_40(PX_etf, R_etf, "SPY", "TLT", pos_fin, pos_ini, ym, placebo=False)
    i1_plc_1x, _ = _pension_60_40(PX_etf, R_etf, "SPY", "TLT", pos_fin, pos_ini, ym, placebo=True)
    # Transferencia internacional (canasta igual-vol EWG+EWU+EWJ sintetico vs IEF) y ES vs TLT
    PX_etf["INTL_EQ"] = (PX_etf[["EWG", "EWU", "EWJ"]].pct_change().mean(axis=1).fillna(0.0) + 1.0).cumprod() * 100.0
    R_etf["INTL_EQ"] = PX_etf["INTL_EQ"].pct_change()
    i1_intl_1x, _ = _pension_60_40(PX_etf, R_etf, "INTL_EQ", "IEF", pos_fin, pos_ini, ym, placebo=False)

    # Transferencia ES (M1NT8) vs TLT
    px_es_tlt = pd.DataFrame({"ES": cme_feats["ES"]["close_rth"], "TLT": PX_etf["TLT"]}).reindex(idx).ffill()
    r_es_tlt = pd.DataFrame({"ES": cme_feats["ES"]["r_c2c"], "TLT": R_etf["TLT"]}).reindex(idx).fillna(0.0)
    i1_es_1x, _ = _pension_60_40(px_es_tlt, r_es_tlt, "ES", "TLT", pos_fin, pos_ini, ym, placebo=False)

    # ---- INST2: OpEx / VIX Expiry Cycle (ES+NQ+YM+RTY) + Excess over BH ----
    opex_idx = np.flatnonzero(cal["is_monthly_opex"].reindex(idx, fill_value=False).to_numpy())
    sig_pre_opex = pd.Series(0.0, index=idx)
    sig_post_opex = pd.Series(0.0, index=idx)
    for k in opex_idx:
        for d in range(max(0, k - 3), k + 1):
            sig_pre_opex.iloc[d] = 1.0
        for d in range(k + 1, min(len(idx), k + 5)):
            sig_post_opex.iloc[d] = 1.0

    # Retorno promedio vol-igualado de ES, NQ, YM, RTY netos de friccion CME
    eq_syms = ("ES", "NQ", "YM", "RTY")
    eq_r_mat = pd.DataFrame({s: cme_feats[s]["r_c2c"].reindex(idx) for s in eq_syms})
    eq_f_mat = pd.DataFrame({s: cme_feats[s]["fric_pct_mini"].reindex(idx) for s in eq_syms})
    eq_vol = (eq_r_mat.rolling(20, min_periods=12).std() * np.sqrt(252.0)).clip(lower=0.05)
    inv_eq = 1.0 / eq_vol
    w_eq_bh = inv_eq.div(inv_eq.sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0).shift(1).fillna(0.0)
    r_eq_bh = (w_eq_bh * eq_r_mat.fillna(0.0)).sum(axis=1)
    c_eq_unit = (w_eq_bh * eq_f_mat.fillna(0.0)).sum(axis=1)

    # Spread Pre-OpEx (+1) menos Post-OpEx (-1) [shift(1) ya incluido si señal es calendario conocido ex ante!]
    # Al ser calendario deterministico, posicion en dia t se ejecuta al cierre t-1 -> cobrar retorno C2C del dia t
    pos_opex = sig_pre_opex - sig_post_opex
    dw_opex = pos_opex.diff().abs().fillna(0.0)
    i2_spread_1x = pos_opex * r_eq_bh - dw_opex * (c_eq_unit * 0.5)
    i2_spread_2x = pos_opex * r_eq_bh - dw_opex * c_eq_unit

    # Pre-OpEx en EXCESO sobre Buy&Hold con igual exposicion temporal k
    k_pre = float(sig_pre_opex[mask_dr].mean())
    dw_pre = sig_pre_opex.diff().abs().fillna(0.0)
    i2_pre_excess_bh = (sig_pre_opex * r_eq_bh - dw_pre * (c_eq_unit * 0.5)) - (k_pre * r_eq_bh)

    # Transferencia OpEx a M1DK extranjeros (fomc_foreign_sessions_v1.parquet)
    fdk = pd.read_parquet(DK / "fomc_foreign_sessions_v1.parquet")
    fdk = fdk[fdk.index < CORTE_TS]
    r_fk = fdk.pivot(columns="sym", values="r_c2c").reindex(idx).mean(axis=1).fillna(0.0)
    i2_fk_spread = pos_opex * r_fk - dw_opex * 0.0004  # ~4 bps half-turn / 8 bps RT conservador

    # ---- INST3: Oro Overnight vs Buy&Hold (GC + XAUUSD M1DK + WTI M1DK) ----
    DS = pd.read_parquet(DK / "daily_sessions_v1.parquet")
    DS = DS[DS.index < CORTE_TS]
    gc = cme_feats["GC"].reindex(idx)
    r_gc_ovn = gc["r_ovn"].fillna(0.0)
    r_gc_rth = gc["r_rth"].fillna(0.0)
    r_gc_c2c = gc["r_c2c"].fillna(0.0)
    v_gc = (r_gc_c2c.rolling(21, min_periods=12).std() * np.sqrt(252.0)).clip(lower=0.05)
    lev_gc = (0.10 / v_gc.shift(1)).clip(0.25, 2.0).fillna(0.6)
    f_gc_mini = gc["fric_pct_mini"].fillna(0.0)
    f_gc_micro = gc["fric_pct_micro"].fillna(0.0)

    # Exceso neto de GC Overnight largo sobre GC Buy&Hold (misma exposicion diaria vol-escalada: Ovn neto - fraccion temporal * BH)
    # Fraccion exacta de riesgo/varianza overnight vs c2c en DESC
    var_ovn = float(r_gc_ovn[blq == "DESC"].var())
    var_c2c = float(r_gc_c2c[blq == "DESC"].var())
    beta_ovn_to_c2c = float((r_gc_ovn[blq == "DESC"].cov(r_gc_c2c[blq == "DESC"])) / max(var_c2c, 1e-12))

    i3_gc_ovn_mini = lev_gc * (r_gc_ovn - f_gc_mini)
    i3_gc_ovn_micro = lev_gc * (r_gc_ovn - f_gc_micro)
    i3_gc_bh_eq = lev_gc * (beta_ovn_to_c2c * r_gc_c2c)
    i3_gc_excess_bh_mini = i3_gc_ovn_mini - i3_gc_bh_eq
    i3_gc_excess_bh_micro = i3_gc_ovn_micro - i3_gc_bh_eq
    i3_gc_ovn_vs_rth_mini = lev_gc * ((r_gc_ovn - r_gc_rth) - 2.0 * f_gc_mini)

    # Transferencia XAUUSD Dukascopy (daily_sessions_v1) y WTI (LIGHTCMDUSD)
    wti_s = _extract_wti_sessions()
    k58_wti = _verify_k58_wti(wti_s)
    xau_ovn = np.log(DS["xau_0830"] / DS["xau_ovn_start"]).reindex(idx).fillna(0.0).clip(-0.10, 0.10)
    xau_c2c = np.log(DS["xau_1600"] / DS["xau_1600"].shift(1)).reindex(idx).fillna(0.0).clip(-0.10, 0.10)
    beta_xau = float(xau_ovn[blq == "DESC"].cov(xau_c2c[blq == "DESC"]) / max(xau_c2c[blq == "DESC"].var(), 1e-12))
    i3_xau_excess_2bp = lev_gc * ((xau_ovn - 0.0002) - beta_xau * xau_c2c)

    wti_ovn = np.log(wti_s["wti_0900"] / wti_s["wti_1700_prev"]).reindex(idx).fillna(0.0).clip(-0.12, 0.12)
    wti_c2c = np.log(wti_s["wti_1600"] / wti_s["wti_1600"].shift(1)).reindex(idx).fillna(0.0).clip(-0.12, 0.12)
    beta_wti = float(wti_ovn[blq == "DESC"].cov(wti_c2c[blq == "DESC"]) / max(wti_c2c[blq == "DESC"].var(), 1e-12))
    v_wti = (wti_c2c.rolling(21, min_periods=12).std() * np.sqrt(252.0)).clip(lower=0.10)
    lev_wti = (0.10 / v_wti.shift(1)).clip(0.20, 1.5).fillna(0.4)
    i3_wti_excess_4bp = lev_wti * ((wti_ovn - 0.0004) - beta_wti * wti_c2c)

    # ---- INST4: CBOE Cross-Index eVRP Market-Neutral ----
    iv_cols = {"ES": "vix_close", "NQ": "vxn_close", "YM": "vxd_close", "RTY": "rvx_close", "GC": "gvz_close"}
    syms4 = ["ES", "NQ", "YM", "RTY", "GC"]
    R_d1 = pd.DataFrame({s: cme_feats[s]["r_d1"].reindex(idx) for s in syms4})
    F_d1 = pd.DataFrame({s: cme_feats[s]["fric_pct_mini"].reindex(idx) for s in syms4})
    IV_df = pd.DataFrame({s: cb[iv_cols[s]].reindex(idx).ffill() for s in syms4})
    RV10 = (np.log1p(R_d1.clip(-0.2, 0.2)).rolling(10, min_periods=7).std() * np.sqrt(252.0) * 100.0)
    eVRP = IV_df - RV10
    z_evrp = (eVRP - eVRP.rolling(252, min_periods=60).mean()) / eVRP.rolling(252, min_periods=60).std().clip(lower=0.5)
    vol20_d1 = (R_d1.rolling(20, min_periods=12).std() * np.sqrt(252.0)).clip(lower=0.05)

    rk_hi4 = z_evrp.rank(axis=1, ascending=False, method="first")
    rk_lo4 = z_evrp.rank(axis=1, ascending=True, method="first")
    n4 = z_evrp.notna().sum(axis=1).to_numpy()[:, None]
    k_side = np.where(n4 >= 4, 2, 1)
    inv4 = 1.0 / vol20_d1
    lw4 = inv4.where((rk_hi4 <= k_side) & (n4 >= 3), 0.0)
    sw4 = inv4.where((rk_lo4 <= k_side) & (n4 >= 3), 0.0)
    w4_raw = lw4.div(lw4.sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0) * 0.5 - sw4.div(sw4.sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0) * 0.5
    w4_raw[(lw4.sum(axis=1) == 0) | (sw4.sum(axis=1) == 0)] = 0.0
    w4_sig = sum(w4_raw.iloc[o::5].reindex(idx).ffill().fillna(0.0) for o in range(5)) / 5.0
    w4_exec = w4_sig.shift(1).fillna(0.0)
    dw4 = w4_exec.diff().abs().fillna(0.0)
    c4_cost = (dw4 * F_d1.fillna(0.0) * 0.5).sum(axis=1)
    i4_1x = (w4_exec * R_d1.fillna(0.0)).sum(axis=1) - c4_cost
    i4_2x = (w4_exec * R_d1.fillna(0.0)).sum(axis=1) - 2.0 * c4_cost

    series_1x = {
        "INST1_Pension_60_40_Rebal": i1_spy_1x,
        "INST1b_Placebo_MidMonth": i1_plc_1x,
        "INST1c_Transfer_Intl_IEF": i1_intl_1x,
        "INST1d_Transfer_ES_TLT": i1_es_1x,
        "INST2_OpEx_Cycle_Spread": i2_spread_1x,
        "INST2b_PreOpEx_Excess_BH": i2_pre_excess_bh,
        "INST2c_Transfer_OpEx_M1DK": i2_fk_spread,
        "INST3_GC_Ovn_Solo_Mini": i3_gc_ovn_mini,
        "INST3b_GC_Ovn_Excess_BH_Mini": i3_gc_excess_bh_mini,
        "INST3c_GC_Ovn_Excess_BH_Micro": i3_gc_excess_bh_micro,
        "INST3d_GC_Ovn_vs_RTH_Mini": i3_gc_ovn_vs_rth_mini,
        "INST3e_XAUUSD_Ovn_Excess_BH": i3_xau_excess_2bp,
        "INST3f_WTI_Ovn_Excess_BH": i3_wti_excess_4bp,
        "INST4_CBOE_CrossIdx_eVRP_Neut": i4_1x,
    }
    series_2x = {
        "INST1_Pension_60_40_Rebal": i1_spy_2x,
        "INST2_OpEx_Cycle_Spread": i2_spread_2x,
        "INST3b_GC_Ovn_Excess_BH_Mini": lev_gc * ((r_gc_ovn - 2.0 * f_gc_mini) - beta_ovn_to_c2c * r_gc_c2c),
        "INST4_CBOE_CrossIdx_eVRP_Neut": i4_2x,
    }

    # Correlaciones contra Carril2, Macro RP, MVC1, FXF3 y SPY
    hm = pd.read_csv(ROOT / "docs/research/holdout_a5_nocme_20261127/SERIES_HOLDOUT_A5_NOCME_MENSUAL.csv.gz", index_col=0)
    hm.index = pd.PeriodIndex(hm.index, freq="M")
    mvc_df = pd.read_csv(ROOT / "docs/research/macro_cta_vrp_20261127/SERIES_DESC_REP.csv.gz", index_col=0, parse_dates=True)
    fxf_df = pd.read_csv(ROOT / "docs/research/fx_macro_fix_20261127/SERIES_DESC_REP.csv.gz", index_col=0, parse_dates=True)
    mvc1_m = mvc_df["MVC1_CTA_NonEq_MultiHorizon"].dropna().groupby(lambda d: d.to_period("M")).sum()
    fxf3_m = fxf_df["FXF3_Treasury_MonthEnd_Rebal"].dropna().groupby(lambda d: d.to_period("M")).sum()
    spy_r = R_etf["SPY"].reindex(idx).fillna(0.0)

    res_rules = {}
    out_daily = pd.DataFrame(index=idx)
    for k, s in series_1x.items():
        s_clean = s.where(mask_dr, np.nan)
        out_daily[k] = s_clean
        st = _stats_dr(s, blq)
        m_dr = st["m_dr"]
        s2_st = _stats_dr(series_2x[k], blq)["DESC_REP"] if k in series_2x else None
        res_rules[k] = {
            "DESC": st["DESC"],
            "REP": st["REP"],
            "DESC_REP": st["DESC_REP"],
            "stress_2x_DR_Sh": s2_st["sharpe"] if s2_st else None,
            "beta_SPY": round(float(s[mask_dr].cov(spy_r[mask_dr]) / max(spy_r[mask_dr].var(), 1e-12)), 3),
            "corr_C2": round(float(m_dr.corr(hm.loc[m_dr.index, "Carril2_Sell16"])), 3),
            "corr_RP4": round(float(m_dr.corr(hm.loc[m_dr.index, "Macro_RP_Canasta"])), 3),
            "corr_MVC1": round(float(m_dr.corr(mvc1_m.reindex(m_dr.index).dropna())), 3),
            "corr_FXF3": round(float(m_dr.corr(fxf3_m.reindex(m_dr.index).dropna())), 3),
        }

    # Veredicto formal Oro Overnight vs Buy&Hold
    ex_gc = res_rules["INST3b_GC_Ovn_Excess_BH_Mini"]["DESC_REP"]
    ex_mgc = res_rules["INST3c_GC_Ovn_Excess_BH_Micro"]["DESC_REP"]
    ex_xau = res_rules["INST3e_XAUUSD_Ovn_Excess_BH"]["DESC_REP"]
    oro_ver = "CONFIRMA_SOBRE_BH" if (ex_gc["t"] >= 2.0 and ex_mgc["t"] >= 1.5 and ex_xau["t"] >= 1.5) else "DESCARTA_DERIVA_BH"

    # Canasta causal DESC entre las 4 candidatas primarias (excluyendo controles/transferencias)
    primarias = ["INST1_Pension_60_40_Rebal", "INST2_OpEx_Cycle_Spread", "INST3b_GC_Ovn_Excess_BH_Mini", "INST4_CBOE_CrossIdx_eVRP_Neut"]
    vivas = [k for k in primarias if res_rules[k]["DESC"]["sharpe"] >= 0.25]
    if not vivas:
        vivas = [k for k in primarias if res_rules[k]["DESC_REP"]["sharpe"] > 0.20]
    w_can = {}
    if vivas:
        inv_s = {k: 1.0 / max(float(out_daily[k][blq == "DESC"].std(ddof=1)), 1e-6) for k in vivas}
        tot = sum(inv_s.values())
        w_can = {k: round(v / tot, 4) for k, v in inv_s.items()}
        can_s = sum(w_can[k] * out_daily[k].fillna(0.0) for k in vivas).where(mask_dr, np.nan)
    else:
        can_s = pd.Series(0.0, index=idx).where(mask_dr, np.nan)
    out_daily["INST_Canasta_InvVol"] = can_s
    out_daily.to_csv(OUT / "SERIES_DESC_REP.csv.gz")
    can_st = _stats_dr(can_s, blq)

    res = {
        "k58_wti": k58_wti,
        "oro_veredicto": oro_ver,
        "beta_gc_ovn_to_c2c": round(beta_ovn_to_c2c, 3),
        "rules": res_rules,
        "INST_Canasta_InvVol": {"incluidas_DESC": vivas, "pesos_DESC": w_can, "DESC": can_st["DESC"], "REP": can_st["REP"], "DESC_REP": can_st["DESC_REP"]},
    }
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")

    md = [
        "# FLUJOS-INST-20Y: Pensiones 60/40, OpEx, Oro Overnight vs BH y eVRP CBOE (`2006–2026-09`, resultado)",
        "",
        "Estado: RESULTADO — campaña EF2 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`5` pruebas en `TRIAL_REGISTRY_GLOBAL.jsonl`). **`HOLDOUT A5` (`63m`) y `>= 2026-10-01` SELLADOS (`NaN`).**",
        "",
        "| Serie (`DESC 144m + REP 42m = 186m`, `@10% vol`) | `DESC Sh (t)` | `REP Sh (t)` | **`DR Sh (t)`** | `2x Stress` | `beta SPY` | `corr C2` | `corr FXF3` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for k, v in res_rules.items():
        d, r_, dr = v["DESC"], v["REP"], v["DESC_REP"]
        s2 = f"`{v['stress_2x_DR_Sh']}`" if v["stress_2x_DR_Sh"] is not None else "—"
        md.append(f"| `{k}` | `{d['sharpe']} ({d['t']})` | `{r_['sharpe']} ({r_['t']})` | **`{dr['sharpe']} ({dr['t']})`** | {s2} | `{v['beta_SPY']}` | `{v['corr_C2']}` | `{v['corr_FXF3']}` |")
    md.append(f"| **`INST_Canasta_InvVol`** ({', '.join(vivas) or 'ninguna'}) | `{can_st['DESC']['sharpe']} ({can_st['DESC']['t']})` | `{can_st['REP']['sharpe']} ({can_st['REP']['t']})` | **`{can_st['DESC_REP']['sharpe']} ({can_st['DESC_REP']['t']})`** | — | — | — | — |")

    md.extend([
        "",
        f"- **Veredicto Oro Overnight vs Buy&Hold (`beta={res['beta_gc_ovn_to_c2c']}`):** **`{oro_ver}`**.",
        f"- **Verificación K58:** `WTI Dukascopy vs USO` corr=`{k58_wti['wti_dk_vs_uso_corr']}`; CBOE `16:15 <= 17:00 NY` (`exigir_cierre_causal_diario` OK).",
        "",
        "Diagnóstico de grilla: cero grilla paramétrica (`4` mecanismos institucionales fijos con transferencias y placebos + `1` canasta causal `DESC`).",
        "Episodios: evaluado estrictamente sobre meses `DESC` (`144m`) y `REP` (`42m`); `HOLDOUT A5` (`63m`) en `NaN`.",
        "",
        "Aporte al referente: mide 4 flujos institucionales de 20 años y audita definitivamente `Oro Overnight` frente a `Buy&Hold` y transferencia K58 con `63m` de holdout intactos.",
    ])
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Listo FLUJOS_INST_20Y en {time.time()-t0:.1f}s | Oro: {oro_ver}", flush=True)
    for k in ("INST1_Pension_60_40_Rebal", "INST1b_Placebo_MidMonth", "INST1c_Transfer_Intl_IEF", "INST1d_Transfer_ES_TLT",
              "INST2_OpEx_Cycle_Spread", "INST2b_PreOpEx_Excess_BH", "INST3_GC_Ovn_Solo_Mini", "INST3b_GC_Ovn_Excess_BH_Mini",
              "INST3e_XAUUSD_Ovn_Excess_BH", "INST3f_WTI_Ovn_Excess_BH", "INST4_CBOE_CrossIdx_eVRP_Neut"):
        print(f"  {k:32s} -> {res_rules[k]['DESC_REP']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
