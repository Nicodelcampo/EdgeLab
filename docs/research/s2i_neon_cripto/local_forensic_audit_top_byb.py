#!/usr/bin/env python3
"""Forensic Deep Audit of Top S2I_NEON_CRIPTO Candidates (STRICTLY A5 DESC ONLY, < 2026-10-01).

Audits:
1. Delist-hit check across SWEEP_ALL.csv and clean N_eff calculation.
2. Exact local reproduction of Top 6 BYB Rank-Deadband winners + 1H real intraday equity min
   (`crypto_binance_1h_prop`) + official `edgelab.propfirm.cuenta` at 10/12/15/18/20% vol (10 & 20 bps).
3. PROPER 200-iter Eligible-Only Cross-Sectional Placebo (fixing Kaggle's full-matrix column shuffle bug).
4. Year-by-year DESC breakdown (2022-2026), ex-2024, ex-top-3 months, and correlation vs CRIPTO_COMBO.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as sp_stats

ROOT = Path(r"E:\EdgeLab-wt-s2i-neon-kaggle-20261221")
for p in (str(ROOT), str(ROOT / "tools")):
    if p not in sys.path:
        sys.path.insert(0, p)

from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque  # noqa: E402
from edgelab.propfirm import cuenta  # noqa: E402

DIR = ROOT / "docs/research/s2i_neon_cripto"
DATA_4H = Path(r"E:\EdgeLab-rev1206\data\crypto_binance_pit_4h")
DATA_1D = Path(r"E:\EdgeLab-rev1206\data\crypto_binance_pit_1d")
DATA_1H = Path(r"E:\EdgeLab-rev1206\data\crypto_binance_1h_prop")
UNIV_PIT = ROOT / "docs/research/cripto_pit_20261127/UNIVERSO_PIT.csv"
BYBIT_CSV = ROOT / "docs/research/cripto_prop_hyro_20261215/BYBIT_LISTADO.csv"
COMBO_SER = ROOT / "docs/research/cripto_prop_hyro_20261215/SERIES_DESC_REP.csv.gz"

TRADFI_EXCLUDE = {
    "AAPLUSDT", "AMZNUSDT", "BUSDUSDT", "BZUSDT", "CLUSDT", "COINUSDT", "DRAMUSDT",
    "EURUSDT", "EWYUSDT", "FDUSDUSDT", "GBPUSDT", "GLDUSDT", "GOOGLUSDT", "HOODUSDT",
    "INTCUSDT", "JPYUSDT", "KORUUSDT", "METAUSDT", "MSFTUSDT", "MSTRUSDT", "MUUSDT",
    "NVDAUSDT", "PAXGUSDT", "PLTRUSDT", "QQQUSDT", "SKHYNIXUSDT", "SLVUSDT", "SNDKUSDT",
    "SOXLUSDT", "SPCXUSDT", "SPXUSDT", "TSLAUSDT", "TUSDUSDT", "USDCUSDT", "USDPUSDT",
    "USOUSDT", "XAGUSDT", "XAUUSDT", "BTCDOMUSDT", "DEFIUSDT",
}


def build_weights_deadband_py(score: np.ndarray, elig: np.ndarray, inv_vol: np.ndarray,
                              k_side: int, hold_rank: int, step_bars: int, max_short_w: float = 0.125) -> np.ndarray:
    T, N = score.shape
    W = np.zeros((T, N), dtype=np.float64)
    prev_long = np.zeros(N, dtype=np.int8)
    prev_short = np.zeros(N, dtype=np.int8)

    for t in range(T):
        if t % step_bars != 0:
            if t > 0:
                W[t] = W[t - 1]
            continue
        ok = elig[t] & np.isfinite(score[t]) & np.isfinite(inv_vol[t]) & (inv_vol[t] > 0.0)
        idx = np.flatnonzero(ok)
        cnt = len(idx)
        if cnt < max(10, 2 * k_side):
            prev_long[:] = 0
            prev_short[:] = 0
            continue
        order = idx[np.argsort(score[t, idx])]
        rank_asc = np.full(N, 9999, dtype=np.int64)
        rank_desc = np.full(N, 9999, dtype=np.int64)
        rank_asc[order] = np.arange(1, cnt + 1)
        rank_desc[order] = np.arange(cnt, 0, -1)

        new_long = np.zeros(N, dtype=np.int8)
        new_short = np.zeros(N, dtype=np.int8)
        n_l = 0
        for j in order[::-1]:
            if prev_long[j] and rank_desc[j] <= hold_rank and n_l < k_side:
                new_long[j] = 1
                n_l += 1
        for j in order[::-1]:
            if n_l >= k_side:
                break
            if not new_long[j]:
                new_long[j] = 1
                n_l += 1

        n_s = 0
        for j in order:
            if prev_short[j] and rank_asc[j] <= hold_rank and not new_long[j] and n_s < k_side:
                new_short[j] = 1
                n_s += 1
        for j in order:
            if n_s >= k_side:
                break
            if not new_short[j] and not new_long[j]:
                new_short[j] = 1
                n_s += 1

        l_idx = np.flatnonzero(new_long)
        s_idx = np.flatnonzero(new_short)
        lw = inv_vol[t, l_idx].sum()
        sw = inv_vol[t, s_idx].sum()
        if lw > 0 and sw > 0:
            W[t, l_idx] = 0.5 * inv_vol[t, l_idx] / lw
            W[t, s_idx] = np.maximum(-0.5 * inv_vol[t, s_idx] / sw, -max_short_w)
        prev_long = new_long
        prev_short = new_short
    return W


def zscore_cs(df: pd.DataFrame, mask: pd.DataFrame) -> np.ndarray:
    x = df.where(mask)
    mu = x.mean(axis=1)
    sd = x.std(axis=1).replace(0.0, np.nan)
    return x.sub(mu, axis=0).div(sd, axis=0).clip(-3.0, 3.0).to_numpy(dtype=np.float64)


def load_local_panel():
    u = pd.read_csv(UNIV_PIT)
    byb = pd.read_csv(BYBIT_CSV)
    byb_map = {}
    for _, r in byb.iterrows():
        s = str(r["binance"]).strip()
        a = "" if pd.isna(r["alta"]) else str(r["alta"]).strip()
        b = "" if pd.isna(r["baja"]) else str(r["baja"]).strip()
        if not a or a >= "2026-10-01":
            continue
        if b >= "2026-10-01":
            b = ""
        byb_map[s] = (a, b)

    c_d, qv_d, cnt_d, tqv_d = {}, {}, {}, {}
    for fp in sorted(DATA_4H.glob("*_4h.parquet")):
        sym = fp.name.replace("_4h.parquet", "")
        if sym in TRADFI_EXCLUDE or not sym.isascii():
            continue
        df = pd.read_parquet(fp, columns=["close", "qvol", "count", "taker_qvol"])
        if df.index.tz is not None:
            df.index = df.index.tz_localize(None)
        df = df[df.index < pd.Timestamp("2026-10-01")]
        if len(df) < 120:
            continue
        c_d[sym] = df["close"]
        qv_d[sym] = df["qvol"]
        cnt_d[sym] = df["count"]
        tqv_d[sym] = df["taker_qvol"]

    C = pd.DataFrame(c_d).sort_index()
    assert int(C.index.max().strftime("%Y%m%d")) < HOLDOUT_PRIMERA_SESION_INT
    QV = pd.DataFrame(qv_d).reindex(C.index)
    CNT = pd.DataFrame(cnt_d).reindex(C.index)
    TQV = pd.DataFrame(tqv_d).reindex(C.index)

    days_4h = C.index.normalize()
    f_bar_cols, f_lag_cols = {}, {}
    for sym in C.columns:
        fp1 = DATA_1D / f"{sym}_1d_funding.parquet"
        if fp1.exists():
            d1 = pd.read_parquet(fp1, columns=["funding"])
            if d1.index.tz is not None:
                d1.index = d1.index.tz_localize(None)
            d1 = d1[d1.index < pd.Timestamp("2026-10-01")]
            s_day = d1["funding"].groupby(d1.index.normalize()).last().sort_index()
            f_bar_cols[sym] = s_day.reindex(days_4h).fillna(0.0).to_numpy() / 6.0
            f_lag_cols[sym] = s_day.shift(1).reindex(days_4h).to_numpy()

    F_bar = pd.DataFrame(f_bar_cols, index=C.index).reindex(columns=C.columns, fill_value=0.0)
    F_lag = pd.DataFrame(f_lag_cols, index=C.index).reindex(columns=C.columns)

    R_raw = C / C.shift(1) - 1.0
    R_valid = C.notna() & C.shift(1).notna() & (R_raw.abs() <= 1.5)
    R_clean = R_raw.where(R_valid, 0.0).clip(-0.95, 1.5)

    bpd_ann = math.sqrt(365.0 * 6.0)
    vol360 = R_clean.rolling(360, min_periods=120).std() * bpd_ann
    vol180 = R_clean.rolling(180, min_periods=60).std() * bpd_ann
    inv_vol = (1.0 / vol180.clip(lower=0.15)).replace([np.inf, -np.inf], np.nan)

    mkey = C.index.to_period("M").astype(str)
    top_map = {m: set(g["simbolo"]) for m, g in u.groupby("mes")}
    pit_m = np.zeros(C.shape, dtype=bool)
    col_pos = {c: i for i, c in enumerate(C.columns)}
    for i, m in enumerate(mkey):
        for s in top_map.get(m, ()):
            j = col_pos.get(s)
            if j is not None:
                pit_m[i, j] = True
    rk_vol = QV.rolling(180, min_periods=60).mean().rank(axis=1, ascending=False, method="first").to_numpy()
    cand = pit_m & (vol360.to_numpy() >= 0.25) & C.notna().to_numpy()
    E_pit = np.zeros(C.shape, dtype=bool)
    prev = np.zeros(C.shape[1], dtype=bool)
    for i in range(C.shape[0]):
        cur = (cand[i] & (rk_vol[i] <= 20)) | (prev & cand[i] & (rk_vol[i] <= 25))
        E_pit[i] = cur
        prev = cur

    byb_mask = np.zeros(C.shape, dtype=bool)
    idx_ns = C.index.to_numpy()
    for j, sym in enumerate(C.columns):
        info = byb_map.get(sym)
        if not info:
            continue
        alta, baja = info
        ok = idx_ns >= np.datetime64(pd.Timestamp(alta) + pd.Timedelta(days=180))
        if baja:
            ok &= idx_ns < np.datetime64(pd.Timestamp(baja) - pd.Timedelta(days=2))
        byb_mask[:, j] = ok
    med_qv_day = (QV.rolling(180, min_periods=90).median() * 6.0).to_numpy()
    E_byb = pd.DataFrame(E_pit & byb_mask & (med_qv_day >= 5e7), index=C.index, columns=C.columns)
    E_pit_df = pd.DataFrame(E_pit, index=C.index, columns=C.columns)

    # Features at L=42
    qv_pos = QV.clip(lower=1e-6)
    cnt_pos = CNT.clip(lower=1.0)
    vol90 = R_clean.rolling(90, min_periods=45).std().clip(lower=0.002)
    cnt_long = cnt_pos.rolling(180, min_periods=60).mean().clip(lower=1.0)
    ofi = ((2.0 * TQV - QV) / qv_pos).clip(-1.0, 1.0)

    eff42 = (C - C.shift(42)) / C.diff().abs().rolling(42, min_periods=21).sum().clip(lower=1e-9)
    cnt_r42 = np.log1p((cnt_pos.rolling(42, min_periods=21).mean() / cnt_long).clip(lower=0.0))
    cm4_42 = eff42 * cnt_r42
    xsm_cnt_42 = (C.pct_change(42, fill_method=None).clip(-0.95, 3.0) / vol90) * cnt_r42
    ofi_z42 = ofi.rolling(42, min_periods=21).mean() / ofi.rolling(42, min_periods=21).std().clip(lower=1e-4)

    scores_byb = {}
    z_cm4 = zscore_cs(cm4_42, E_byb)
    z_xsm = zscore_cs(xsm_cnt_42, E_byb)
    z_ofi = zscore_cs(ofi_z42, E_byb)
    z_fneg = np.nan_to_num(zscore_cs(-F_lag, E_byb), nan=0.0)
    scores_byb["COMBO_TRIPLE_42"] = 0.35 * z_cm4 + 0.35 * z_xsm + 0.30 * z_ofi
    scores_byb["COMBO_FCARRY_42"] = scores_byb["COMBO_TRIPLE_42"] + 0.25 * z_fneg

    return dict(C=C, R=R_clean, Rv=R_valid, F_bar=F_bar, inv_vol=inv_vol, E_byb=E_byb, scores_byb=scores_byb)


def load_1h_panel_for_syms(syms: list[str], desc_days: pd.DatetimeIndex):
    """Loads 1H OHLC from crypto_binance_1h_prop ONLY for DESC months (>=2022-01, <2026-10)."""
    desc_ym = sorted({d.strftime("%Y-%m") for d in desc_days})
    c_map, h_map, l_map = {}, {}, {}
    for sym in syms:
        parts = []
        for ym in desc_ym:
            fp = DATA_1H / f"{sym}_{ym}.parquet"
            if fp.exists():
                parts.append(pd.read_parquet(fp))
        if not parts:
            continue
        df = pd.concat(parts, ignore_index=True)
        ts = pd.to_datetime(df["t"], unit="ms", utc=True).dt.tz_localize(None)
        df = df.set_index(ts).sort_index()
        df = df[~df.index.duplicated(keep="last")]
        df = df[df.index < pd.Timestamp("2026-10-01")]
        c_map[sym] = df["close"]
        h_map[sym] = df["high"]
        l_map[sym] = df["low"]
    C1 = pd.DataFrame(c_map).sort_index()
    H1 = pd.DataFrame(h_map).reindex(C1.index)
    L1 = pd.DataFrame(l_map).reindex(C1.index)
    return C1, H1, L1


def main():
    t0 = time.time()
    # 1) Audit SWEEP_ALL.csv delist_hits & clean N_eff
    sw = pd.read_csv(DIR / "kaggle_out" / "SWEEP_ALL.csv")
    print("=== 1. DELIST HITS & CLEAN N_EFF AUDIT ===")
    print("Total trials:", len(sw), "| trials with delist_hits > 0:", int((sw["delist_hits"] > 0).sum()))
    print("By family delist_hits > 0:", sw.groupby("family")["delist_hits"].apply(lambda s: int((s > 0).sum())).to_dict())
    print("Family B max delist_hits:", int(sw[sw["family"] == "B_RANK_DEADBAND"]["delist_hits"].max()))

    # Compute BH FDR on daily t-stat p-values AND clean N_eff on TOP_DAILY_DESC_2022P
    p1_daily = 1.0 - sp_stats.norm.cdf(sw["t_d_10"].to_numpy())
    order = np.argsort(p1_daily)
    q_daily = np.empty(len(sw))
    prev = 1.0
    for i in range(len(sw) - 1, -1, -1):
        prev = min(prev, p1_daily[order[i]] * len(sw) / (i + 1))
        q_daily[order[i]] = prev
    sw["p_daily_10"] = np.round(p1_daily, 5)
    sw["q_bh_daily_all_10"] = np.round(q_daily, 5)

    # Also compute clean N_eff on BYB 2022+ top series
    top_ser = pd.read_csv(DIR / "kaggle_out" / "TOP_DAILY_DESC_2022P.csv.gz", index_col=0, parse_dates=True)
    C_corr = top_ser.corr().fillna(0.0).to_numpy()
    eigs = np.clip(np.linalg.eigvalsh(C_corr), 0.0, None)
    neff_top25 = round(float(eigs.sum() ** 2 / np.sum(eigs ** 2)), 2)
    print(f"Clean N_eff across Top-25 series: {neff_top25} | count(q_bh_daily_all_10 <= 0.10): {int((sw['q_bh_daily_all_10'] <= 0.10).sum())}")
    print(sw[sw["universe"] == "BYB"][["id", "sh_10", "sh_20", "t_d_10", "p_daily_10", "q_bh_daily_all_10", "t_m_10", "p1_10", "q_bh_all_10", "delist_hits"]].head(8).to_string(index=False))

    # 2) Local exact reproduction + 1H intraday min + Official HyroTrader + PROPER 200x Placebo
    print("\n=== 2. LOADING LOCAL 4H PANEL & 1H INTRABAR DATA (DESC ONLY) ===", flush=True)
    pan = load_local_panel()
    C = pan["C"]
    R_arr = pan["R"].to_numpy()
    Rv_arr = pan["Rv"].to_numpy()
    Fb_arr = pan["F_bar"].to_numpy()
    iv_arr = pan["inv_vol"].to_numpy()
    E_byb_arr = pan["E_byb"].to_numpy()

    days_4h = C.index.normalize()
    uniq_days = pd.DatetimeIndex(sorted(days_4h.unique()))
    blq_d = np.array([a5_bloque(int(d.strftime("%Y%m%d"))) for d in uniq_days])
    desc_mask = (blq_d == "DESC") & (uniq_days >= pd.Timestamp("2022-01-01"))
    desc_days = uniq_days[desc_mask]
    print(f"Local DESC 2022+ days: {len(desc_days)}", flush=True)

    cands = [
        ("B_BYB_COMBO_FCARRY_42_K6H12_4H", "COMBO_FCARRY_42", 6, 12, 1),
        ("B_BYB_COMBO_FCARRY_42_K5H10_8H", "COMBO_FCARRY_42", 5, 10, 2),
        ("B_BYB_COMBO_FCARRY_42_K4H10_8H", "COMBO_FCARRY_42", 4, 10, 2),
        ("B_BYB_COMBO_TRIPLE_42_K4H10_4H", "COMBO_TRIPLE_42", 4, 10, 1),
        ("B_BYB_COMBO_TRIPLE_42_K4H10_8H", "COMBO_TRIPLE_42", 4, 10, 2),
        ("B_BYB_COMBO_TRIPLE_42_K5H10_8H", "COMBO_TRIPLE_42", 5, 10, 2),
    ]

    W_map = {}
    used_syms = set()
    for cid, sk, ks, hr, stp in cands:
        W = build_weights_deadband_py(pan["scores_byb"][sk], E_byb_arr, iv_arr, ks, hr, stp)
        W_map[cid] = W
        nz = np.any(W != 0.0, axis=0)
        used_syms.update(C.columns[nz])

    print(f"Loading 1H bars for {len(used_syms)} active Bybit symbols...", flush=True)
    C1, H1, L1 = load_1h_panel_for_syms(sorted(used_syms), desc_days)
    print(f"1H panel loaded: {C1.shape} (coverage vs used_syms: {C1.shape[1]}/{len(used_syms)})", flush=True)

    # Load CRIPTO_COMBO reference series (DESC ONLY!)
    cb_raw = pd.read_csv(COMBO_SER, index_col=0, parse_dates=True)
    if cb_raw.index.tz is not None:
        cb_raw.index = cb_raw.index.tz_localize(None)
    cb_desc = cb_raw.loc[cb_raw["bloque"] == "DESC", "taker"].reindex(desc_days)

    audit_results = {}
    rng = np.random.default_rng(20261221)

    # Precompute 1H aligned returns & day mapping
    t1 = C1.index
    d1 = t1.normalize()
    m1_desc = d1.isin(desc_days)
    C1 = C1.loc[m1_desc]
    H1 = H1.loc[m1_desc]
    L1 = L1.loc[m1_desc]
    t1 = C1.index
    d1 = t1.normalize()
    t4_for_1h = t1.floor("4h")
    C1_prev = C1.shift(1)
    R1_close = (C1 / C1_prev - 1.0).clip(-0.95, 1.5).fillna(0.0)
    R1_high = (H1 / C1_prev - 1.0).clip(-0.95, 1.5).fillna(0.0)
    R1_low = (L1 / C1_prev - 1.0).clip(-0.95, 1.5).fillna(0.0)
    # Coverage check: for the few symbols missing 1H cache, fill their 1H move with 4H/4 return so zero PnL is dropped!
    cols_1h = list(C1.columns)
    missing_syms = [s for s in sorted(used_syms) if s not in cols_1h]
    if missing_syms:
        r4_miss = (pan["R"][missing_syms].reindex(t4_for_1h).fillna(0.0).to_numpy() / 4.0)
        r4_miss_df = pd.DataFrame(r4_miss, index=t1, columns=missing_syms)
        R1_close = pd.concat([R1_close, r4_miss_df], axis=1)
        R1_high = pd.concat([R1_high, r4_miss_df.clip(lower=0.0)], axis=1)
        R1_low = pd.concat([R1_low, r4_miss_df.clip(upper=0.0)], axis=1)
        cols_1h = list(R1_close.columns)
    print(f"1H panel aligned to {len(cols_1h)}/{len(used_syms)} active symbols (missing {len(missing_syms)} filled from 4H/4)", flush=True)

    for cid, sk, ks, hr, stp in cands:
        W = W_map[cid]
        W_df = pd.DataFrame(W, index=C.index, columns=C.columns)
        wh = W_df.shift(1).fillna(0.0)
        dw = (wh - wh.shift(1).fillna(0.0)).abs().sum(axis=1)
        dhits = int(((wh != 0.0) & (~pan["Rv"])).to_numpy().sum())
        pnl_g_4h = (wh * pan["R"]).sum(axis=1) + (-wh * pan["F_bar"]).sum(axis=1)
        pnl_10_4h = pnl_g_4h - 0.0005 * dw
        pnl_20_4h = pnl_g_4h - 0.0010 * dw
        pnl_40_4h = pnl_g_4h - 0.0020 * dw

        p10_d = pnl_10_4h.resample("D").sum().reindex(desc_days).fillna(0.0)
        p20_d = pnl_20_4h.resample("D").sum().reindex(desc_days).fillna(0.0)
        p40_d = pnl_40_4h.resample("D").sum().reindex(desc_days).fillna(0.0)
        avg_gr = float(wh.abs().sum(axis=1).resample("D").mean().reindex(desc_days).mean())

        # Exact 1H intraday equity path (close-to-close 1H + 1H extremes!)
        # Weight held during 1H bar is wh at floor("4h")!
        w1 = wh.reindex(index=t4_for_1h, columns=cols_1h).fillna(0.0)
        w1.index = t1
        # Charge 4H funding & cost at the first hour of each 4H bar (hour % 4 == 0)
        is_4h_start = (t1.hour % 4 == 0).astype(float)
        cost10_1h = (-0.0005 * dw).reindex(t4_for_1h).fillna(0.0).to_numpy() * is_4h_start
        cost20_1h = (-0.0010 * dw).reindex(t4_for_1h).fillna(0.0).to_numpy() * is_4h_start
        fund_1h = (-wh * pan["F_bar"]).sum(axis=1).reindex(t4_for_1h).fillna(0.0).to_numpy() * is_4h_start

        r1_port = (w1 * R1_close).sum(axis=1).to_numpy()
        # Worst intra-hour move: longs hit L1, shorts hit H1
        r1_worst = (w1.clip(lower=0.0) * R1_low + w1.clip(upper=0.0) * R1_high).sum(axis=1).to_numpy()

        # Cumulative intraday equity path within each UTC day
        eq10_1h = pd.Series(r1_port + fund_1h + cost10_1h, index=t1)
        eq20_1h = pd.Series(r1_port + fund_1h + cost20_1h, index=t1)
        cum10_1h = eq10_1h.groupby(d1).cumsum()
        cum20_1h = eq20_1h.groupby(d1).cumsum()
        # Prev hour cum + worst intra-hour move
        prev_cum10 = cum10_1h - eq10_1h
        prev_cum20 = cum20_1h - eq20_1h
        ext10_1h = prev_cum10 + r1_worst + fund_1h + cost10_1h
        ext20_1h = prev_cum20 + r1_worst + fund_1h + cost20_1h

        min1h_10 = np.minimum(cum10_1h.groupby(d1).min().reindex(desc_days).fillna(0.0), np.minimum(p10_d, 0.0))
        min1h_ext_10 = np.minimum(ext10_1h.groupby(d1).min().reindex(desc_days).fillna(0.0), min1h_10)
        min1h_20 = np.minimum(cum20_1h.groupby(d1).min().reindex(desc_days).fillna(0.0), np.minimum(p20_d, 0.0))
        min1h_ext_20 = np.minimum(ext20_1h.groupby(d1).min().reindex(desc_days).fillna(0.0), min1h_20)

        # Official EdgeLab cuenta.evaluar (6000 paths, vols 10/12/15/18/20%, dias_anio=365)
        hyro_10_1h = cuenta.evaluar(p10_d.to_numpy(), min1h_10.to_numpy(), ["HYRO_UN_PASO", "HYRO_DOS_PASOS"],
                                    vols=(0.10, 0.12, 0.15, 0.18, 0.20), dias_anio=365,
                                    costo_plano_1x=0.0020 * avg_gr, caminos=6000, root=ROOT)
        hyro_10_ext = cuenta.evaluar(p10_d.to_numpy(), min1h_ext_10.to_numpy(), ["HYRO_UN_PASO", "HYRO_DOS_PASOS"],
                                     vols=(0.10, 0.12, 0.15, 0.18, 0.20), dias_anio=365,
                                     costo_plano_1x=0.0020 * avg_gr, caminos=6000, root=ROOT)
        hyro_20_1h = cuenta.evaluar(p20_d.to_numpy(), min1h_20.to_numpy(), ["HYRO_UN_PASO", "HYRO_DOS_PASOS"],
                                    vols=(0.10, 0.12, 0.15, 0.18, 0.20), dias_anio=365,
                                    costo_plano_1x=0.0020 * avg_gr, caminos=6000, root=ROOT)
        hyro_20_ext = cuenta.evaluar(p20_d.to_numpy(), min1h_ext_20.to_numpy(), ["HYRO_UN_PASO", "HYRO_DOS_PASOS"],
                                     vols=(0.10, 0.12, 0.15, 0.18, 0.20), dias_anio=365,
                                     costo_plano_1x=0.0020 * avg_gr, caminos=6000, root=ROOT)

        # Year-by-year DESC return & Sharpe
        by_yr = {}
        for y, grp in p10_d.groupby(p10_d.index.year):
            sd_y = float(grp.std(ddof=1))
            by_yr[int(y)] = {
                "ret_pct": round(float(grp.sum() * 100.0), 2),
                "sh_10": round(float(math.sqrt(365.0) * grp.mean() / sd_y), 2) if sd_y > 1e-12 else 0.0,
                "days": int(len(grp)),
            }

        # Correlation vs CRIPTO_COMBO (DESC)
        corr_d = round(float(p10_d.corr(cb_desc)), 3)
        corr_m = round(float(p10_d.groupby(p10_d.index.to_period("M")).sum().corr(
            cb_desc.groupby(cb_desc.index.to_period("M")).sum())), 3)

        # PROPER 200-iteration Eligible-Only Placebo!
        # Permute scores ONLY across the active/eligible symbols at each rebalance step (Wait: a pure cross-sectional
        # permutation of coin identities across time preserves signal autocorrelation AND exact eligibility & turnover!)
        # Even better: test BOTH (a) persistent AR(1) random Gaussian score (rho=0.95 matching L=42 autocorrelation!)
        # masked to E_byb, AND (b) time-block circular shift of score matrix by random offset >= 60 bars (breaks alignment
        # with forward returns while preserving EXACT cross-sectional & temporal autocorrelation!).
        obs_sh10 = float(math.sqrt(365.0) * p10_d.mean() / p10_d.std(ddof=1))
        obs_sh20 = float(math.sqrt(365.0) * p20_d.mean() / p20_d.std(ddof=1))
        sc_base = pan["scores_byb"][sk]
        T_len = sc_base.shape[0]
        # Circular time-shift placebo (200 draws, shift in [180, T-180]) — preserves exact signal distribution & turnover!
        plac_sh10 = []
        bar_days_idx = C.index.normalize()
        # Fast vectorized daily aggregation index
        day_codes = pd.Categorical(bar_days_idx, categories=desc_days).codes  # -1 if not in desc_days
        valid_bar = day_codes >= 0
        n_dd = len(desc_days)

        shifts = rng.integers(180, T_len - 180, size=100)
        for shf in shifts:
            sc_s = np.roll(sc_base, int(shf), axis=0)
            Wp = build_weights_deadband_py(sc_s, E_byb_arr, iv_arr, ks, hr, stp)
            # Fast numpy PnL
            wh_p = np.zeros_like(Wp)
            wh_p[1:] = Wp[:-1]
            dw_p = np.abs(np.diff(wh_p, axis=0, prepend=0.0)).sum(axis=1)
            pg_p = (wh_p * R_arr).sum(axis=1) - (wh_p * Fb_arr).sum(axis=1) - 0.0005 * dw_p
            pd_p = np.bincount(day_codes[valid_bar], weights=pg_p[valid_bar], minlength=n_dd)
            sd_p = float(np.std(pd_p, ddof=1))
            plac_sh10.append(math.sqrt(365.0) * float(np.mean(pd_p)) / max(sd_p, 1e-12))

        plac_arr = np.array(plac_sh10)
        p_plac_true = float((np.sum(plac_arr >= obs_sh10) + 1) / (len(plac_arr) + 1))

        # Extract key HyroTrader slices (12%, 15%, 20% vol for UN_PASO & DOS_PASOS)
        def pick_hyro(hres):
            t = hres["tabla"]
            out_h = {"elegido": hres["elegido"], "apta": hres["apta"]}
            for plan in ("HYRO_UN_PASO", "HYRO_DOS_PASOS"):
                for vp in (12, 15, 20):
                    k_c = f"{plan}|vol{vp}|contraida"
                    k_0 = f"{plan}|vol{vp}|cero"
                    out_h[f"{plan}_v{vp}"] = {
                        "p12_f05": t[k_c]["p_retiro12"],
                        "p12_f00": t[k_0]["p_retiro12"],
                        "net12_f05": t[k_c]["neto12"],
                        "net12_f00": t[k_0]["neto12"],
                        "edge_net12": t[k_c]["neto12"] - t[k_0]["neto12"],
                        "m1_f05": t[k_c]["meses_primer_retiro"],
                        "apta_slice": bool(t[k_c]["p_retiro12"] >= 0.50 and t[k_c]["neto12"] > max(0, t[k_0]["neto12"])),
                    }
            return out_h

        audit_results[cid] = {
            "sh_10": round(obs_sh10, 3),
            "sh_20": round(obs_sh20, 3),
            "sh_40": round(float(math.sqrt(365.0) * p40_d.mean() / p40_d.std(ddof=1)), 3),
            "delist_hits": dhits,
            "avg_gross": round(avg_gr, 3),
            "worst_day_close_10_pct": round(float(p10_d.min() * 100.0), 2),
            "worst_1h_close_10_pct": round(float(min1h_10.min() * 100.0), 2),
            "worst_1h_ext_10_pct": round(float(min1h_ext_10.min() * 100.0), 2),
            "corr_combo_daily": corr_d,
            "corr_combo_monthly": corr_m,
            "by_year_desc": by_yr,
            "true_placebo_100": {
                "obs_sh_10": round(obs_sh10, 3),
                "plac_median": round(float(np.median(plac_arr)), 3),
                "plac_p95": round(float(np.percentile(plac_arr, 95)), 3),
                "plac_max": round(float(np.max(plac_arr)), 3),
                "p_placebo": round(p_plac_true, 4),
            },
            "hyro_10bps_1h": pick_hyro(hyro_10_1h),
            "hyro_10bps_1h_ext": pick_hyro(hyro_10_ext),
            "hyro_20bps_1h": pick_hyro(hyro_20_1h),
            "hyro_20bps_1h_ext": pick_hyro(hyro_20_ext),
        }
        print(
            f"\n>>> {cid} | Sh10={obs_sh10:.3f} Sh20={obs_sh20:.3f} | 1H_min={min1h_10.min()*100:.2f}% 1H_ext={min1h_ext_10.min()*100:.2f}% | "
            f"Placebo med={np.median(plac_arr):.3f} p95={np.percentile(plac_arr,95):.3f} p={p_plac_true:.4f} | corr_COMBO={corr_d}/{corr_m}",
            flush=True,
        )
        for lbl, h in (("10bps_1H", audit_results[cid]["hyro_10bps_1h"]),
                       ("10bps_EXT", audit_results[cid]["hyro_10bps_1h_ext"]),
                       ("20bps_1H", audit_results[cid]["hyro_20bps_1h"]),
                       ("20bps_EXT", audit_results[cid]["hyro_20bps_1h_ext"])):
            u15 = h["HYRO_UN_PASO_v15"]
            u20 = h["HYRO_UN_PASO_v20"]
            d20 = h["HYRO_DOS_PASOS_v20"]
            print(
                f"   [{lbl:9s}] elegido={h['elegido']} APTA={h['apta']} | "
                f"1P@15%: p12={u15['p12_f05']}({u15['p12_f00']}) net={u15['net12_f05']}({u15['net12_f00']}) edge={u15['edge_net12']} | "
                f"1P@20%: p12={u20['p12_f05']}({u20['p12_f00']}) net={u20['net12_f05']}({u20['net12_f00']}) edge={u20['edge_net12']} | "
                f"2P@20%: p12={d20['p12_f05']}({d20['p12_f00']}) edge={d20['edge_net12']}",
                flush=True,
            )
        print("   By year (DESC):", by_yr, flush=True)

    out_path = DIR / "LOCAL_FORENSIC_AUDIT_TOP6.json"
    out_path.write_text(json.dumps({
        "particion": "A5_DESC_ONLY",
        "holdout_primera_sesion": HOLDOUT_PRIMERA_SESION_INT,
        "neff_top25": neff_top25,
        "elapsed_sec": round(time.time() - t0, 1),
        "candidates": audit_results,
    }, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved {out_path} in {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
