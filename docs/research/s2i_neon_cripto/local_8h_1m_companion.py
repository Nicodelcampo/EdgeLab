#!/usr/bin/env python3
"""Local Companion Study (STRICTLY A5 DESC ONLY, < 2026-10-01):
Part 1: BTC/ETH 1-minute (taker_quote) around 8H funding settlements (00:00/08:00/16:00 UTC)
        + exact 8H funding panel (`funding_8h_panel_pre20261001.parquet`).
Part 2: Exact 8H funding panel cross-sectional & ID44 dispersion test on local 4H PIT (221 coins).

Writes ONLY inside `docs/research/s2i_neon_cripto/`.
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
sys.path.insert(0, str(ROOT))

from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque  # noqa: E402

OUT_DIR = ROOT / "docs/research/s2i_neon_cripto"
DATA_1M = Path(r"E:\EdgeLab-rev1206\data\crypto_binance_um_1m")
DATA_F8H = Path(r"E:\DatosNuevos_EdgeLab\crypto_funding_8h\funding_8h_panel_pre20261001.parquet")
DATA_4H = Path(r"E:\EdgeLab-rev1206\data\crypto_binance_pit_4h")
UNIV_PIT = ROOT / "docs/research/cripto_pit_20261127/UNIVERSO_PIT.csv"
BYBIT_CSV = ROOT / "docs/research/cripto_prop_hyro_20261215/BYBIT_LISTADO.csv"

TRADFI_EXCLUDE = {
    "AAPLUSDT", "AMZNUSDT", "BUSDUSDT", "BZUSDT", "CLUSDT", "COINUSDT", "DRAMUSDT",
    "EURUSDT", "EWYUSDT", "FDUSDUSDT", "GBPUSDT", "GLDUSDT", "GOOGLUSDT", "HOODUSDT",
    "INTCUSDT", "JPYUSDT", "KORUUSDT", "METAUSDT", "MSFTUSDT", "MSTRUSDT", "MUUSDT",
    "NVDAUSDT", "PAXGUSDT", "PLTRUSDT", "QQQUSDT", "SKHYNIXUSDT", "SLVUSDT", "SNDKUSDT",
    "SOXLUSDT", "SPCXUSDT", "SPXUSDT", "TSLAUSDT", "TUSDUSDT", "USDCUSDT", "USDPUSDT",
    "USOUSDT", "XAGUSDT", "XAUUSDT", "BTCDOMUSDT", "DEFIUSDT",
}


def bh_fdr(pvals: np.ndarray) -> np.ndarray:
    p = np.asarray(pvals, dtype=float)
    n = len(p)
    order = np.argsort(p)
    ranked = p[order]
    q = np.empty(n, dtype=float)
    prev = 1.0
    for i in range(n - 1, -1, -1):
        prev = min(prev, ranked[i] * n / float(i + 1))
        q[i] = prev
    out = np.empty(n, dtype=float)
    out[order] = np.clip(q, 0.0, 1.0)
    return out


def daily_stats_desc(pnl_d: pd.Series) -> dict:
    s = pnl_d.dropna()
    n = len(s)
    if n < 60 or s.std(ddof=1) <= 1e-12:
        return {"sh": 0.0, "t_m": 0.0, "p1": 1.0, "sh_ex24": 0.0, "sh_extop3": 0.0, "ann_ret": 0.0, "ann_vol": 0.0, "mdd": 0.0}
    sh = float(math.sqrt(365.0) * s.mean() / s.std(ddof=1))
    m_ser = s.groupby(s.index.to_period("M")).sum()
    nm = len(m_ser)
    if nm >= 6 and m_ser.std(ddof=1) > 1e-12:
        t_m = float(math.sqrt(nm) * m_ser.mean() / m_ser.std(ddof=1))
        p1 = float(1.0 - sp_stats.t.cdf(t_m, df=nm - 1))
    else:
        t_m, p1 = 0.0, 1.0
    s_ex24 = s[s.index.year != 2024]
    sh_ex24 = float(math.sqrt(365.0) * s_ex24.mean() / s_ex24.std(ddof=1)) if len(s_ex24) >= 60 and s_ex24.std(ddof=1) > 1e-12 else 0.0
    top3 = set(m_ser.nlargest(3).index)
    s_et3 = s[~s.index.to_period("M").isin(top3)]
    sh_et3 = float(math.sqrt(365.0) * s_et3.mean() / s_et3.std(ddof=1)) if len(s_et3) >= 60 and s_et3.std(ddof=1) > 1e-12 else 0.0
    eq = s.cumsum()
    mdd = float((eq - eq.cummax().clip(lower=0.0)).min())
    return {
        "sh": round(sh, 3),
        "t_m": round(t_m, 2),
        "p1": round(p1, 5),
        "sh_ex24": round(sh_ex24, 3),
        "sh_extop3": round(sh_et3, 3),
        "ann_ret": round(float(s.mean() * 365.0 * 100.0), 2),
        "ann_vol": round(float(s.std(ddof=1) * math.sqrt(365.0) * 100.0), 2),
        "mdd": round(mdd * 100.0, 2),
    }


def run_part1_1m_funding_events() -> list[dict]:
    """BTC & ETH 1-minute event windows around 00:00/08:00/16:00 UTC funding settlements (DESC ONLY)."""
    print("=== PART 1: BTC/ETH 1m + Exact 8H Funding Settlements (DESC ONLY) ===", flush=True)
    f8 = pd.read_parquet(DATA_F8H)
    f8.index = pd.to_datetime(f8.index)
    if f8.index.tz is not None:
        f8.index = f8.index.tz_localize(None)
    f8 = f8[f8.index < pd.Timestamp("2026-10-01")]
    f8_slots = f8[f8.index.hour.isin([0, 8, 16])].sort_index()

    # Cross-sectional 8H funding dispersion (top coins non-null, excl TradFi)
    valid_cols = [c for c in f8_slots.columns if c not in TRADFI_EXCLUDE]
    disp_8h_std = f8_slots[valid_cols].std(axis=1)
    disp_8h_pct = disp_8h_std.rolling(180, min_periods=60).rank(pct=True)  # 60d causal rank

    all_res = []
    rng = np.random.default_rng(42)

    for sym in ("BTCUSDT", "ETHUSDT"):
        t0 = time.time()
        df = pd.read_parquet(DATA_1M / f"{sym}_1m.parquet", columns=["close", "quote_volume", "taker_quote"])
        if not isinstance(df.index, pd.DatetimeIndex):
            df.index = pd.to_datetime(df.index)
        if df.index.tz is not None:
            df.index = df.index.tz_localize(None)
        df = df[(df.index >= pd.Timestamp("2020-10-01")) & (df.index < pd.Timestamp("2026-10-01"))]
        assert int(df.index.max().strftime("%Y%m%d")) < HOLDOUT_PRIMERA_SESION_INT

        # Resample 1m to 30m bars (exact, fast, captures -60m, -120m, -240m, +30m, +60m, +120m, +240m, +480m!)
        # Note: open of 30m bar [t, t+30m) is first close before? Wait: use exact 1m close at t!
        # Using exact 1m timestamps via reindex on 30m grid gives exact 1m prices at T_s - 60m, T_s, T_s + 30m, etc.!
        qv = df["quote_volume"].clip(lower=1.0)
        ofi_1m = (2.0 * df["taker_quote"] - qv) / qv
        # Rolling causal sums on 1m: 60m, 240m, 480m
        q60 = qv.rolling(60, min_periods=30).sum()
        tq60 = df["taker_quote"].rolling(60, min_periods=30).sum()
        ofi60 = (2.0 * tq60 - q60) / q60.clip(lower=1.0)

        q240 = qv.rolling(240, min_periods=120).sum()
        tq240 = df["taker_quote"].rolling(240, min_periods=120).sum()
        ofi240 = (2.0 * tq240 - q240) / q240.clip(lower=1.0)

        # Efficiency & momentum on 1h resampled (fast & exact)
        c_1h = df["close"].resample("1h").last()
        ret_24h = c_1h.pct_change(24)
        ret_7d = c_1h.pct_change(168)
        eff_24h = (c_1h - c_1h.shift(24)) / c_1h.diff().abs().rolling(24, min_periods=12).sum().clip(lower=1e-9)

        # Extract exact 8H settlement timestamps in DESC (2021-01-01 to 2026-09-30)
        slots = f8_slots.index[(f8_slots.index >= pd.Timestamp("2021-01-01")) & (f8_slots.index < pd.Timestamp("2026-09-30"))]
        slot_blocks = np.array([a5_bloque(int(ts.strftime("%Y%m%d"))) for ts in slots])
        slots_desc = slots[slot_blocks == "DESC"]

        c_ser = df["close"]
        # Exact price lookup at offsets from T_s (minute T_s - 1 is last minute BEFORE settlement at T_s!)
        # At T_s:00, funding settles at T_s:00:00. We enter at T_s:00 close (1m after settlement) or T_s - 1m close.
        def px_at(delta_min: int) -> pd.Series:
            return c_ser.reindex(slots_desc + pd.Timedelta(minutes=delta_min)).to_numpy(dtype=float)

        p_m240 = px_at(-240)
        p_m120 = px_at(-120)
        p_m60 = px_at(-60)
        p_m1 = px_at(-1)      # right before settlement
        p_0 = px_at(0)        # right after settlement minute (no funding paid if entering at T_s+1m!)
        p_p30 = px_at(30)
        p_p60 = px_at(60)
        p_p120 = px_at(120)
        p_p240 = px_at(240)
        p_p479 = px_at(479)   # right before NEXT 8H settlement (avoids paying next funding!)

        # Causal features strictly before entry
        f_curr = f8_slots[sym].reindex(slots_desc).to_numpy(dtype=float)          # settled at T_s
        f_prev = f8_slots[sym].shift(1).reindex(slots_desc).to_numpy(dtype=float) # settled at T_s - 8h
        f_z_curr = ((f8_slots[sym] - f8_slots[sym].rolling(90, min_periods=30).mean()) /
                    f8_slots[sym].rolling(90, min_periods=30).std().clip(lower=1e-6)).reindex(slots_desc).to_numpy(dtype=float)
        f_z_prev = ((f8_slots[sym] - f8_slots[sym].rolling(90, min_periods=30).mean()) /
                    f8_slots[sym].rolling(90, min_periods=30).std().clip(lower=1e-6)).shift(1).reindex(slots_desc).to_numpy(dtype=float)
        disp_pct = disp_8h_pct.shift(1).reindex(slots_desc).to_numpy(dtype=float)

        # OFI strictly before entry (at least 1 min prior to entry timestamp!)
        ofi60_at_m61 = ofi60.reindex(slots_desc - pd.Timedelta(minutes=61)).to_numpy(dtype=float)
        ofi240_at_m121 = ofi240.reindex(slots_desc - pd.Timedelta(minutes=121)).to_numpy(dtype=float)
        ofi60_at_m1 = ofi60.reindex(slots_desc - pd.Timedelta(minutes=1)).to_numpy(dtype=float)
        ofi240_at_m1 = ofi240.reindex(slots_desc - pd.Timedelta(minutes=1)).to_numpy(dtype=float)

        # 1h trend/CM4 strictly before entry:
        # resample("1h") is left-labeled -> bar `t` covers [t, t+59m].
        # For entry at T_s (POST*), bar `T_s - 1h` finishes at `T_s - 1m` -> shift(1) is strictly causal.
        # For entry at T_s - 120m (PRE120), we MUST use bar `T_s - 3h` (finishes at `T_s - 121m`) -> shift(3)!
        tr24_pre120 = ret_24h.shift(3).reindex(slots_desc).to_numpy(dtype=float)
        tr24_pre = ret_24h.shift(1).reindex(slots_desc).to_numpy(dtype=float)
        tr7d_pre = ret_7d.shift(1).reindex(slots_desc).to_numpy(dtype=float)
        eff24_pre = eff_24h.shift(1).reindex(slots_desc).to_numpy(dtype=float)

        # Forward returns of each flat intraday window
        r_pre60 = p_m1 / p_m60 - 1.0
        r_pre120 = p_m1 / p_m120 - 1.0
        r_post30 = p_p30 / p_0 - 1.0
        r_post60 = p_p60 / p_0 - 1.0
        r_post120 = p_p120 / p_0 - 1.0
        r_post240 = p_p240 / p_0 - 1.0
        r_post480 = p_p479 / p_0 - 1.0
        # Carry-capture window: enter -60m, exit +60m (includes funding -pos * f_curr!)
        r_across_settle = p_p60 / p_m60 - 1.0

        # Define structured event strategies: (name, signal_array in {-1, 0, +1}, ret_array, pays_funding_flag)
        strats = [
            # Pre-settlement windows (-60m -> -1m, causal f_prev & ofi at -61m)
            ("PRE60_OFI60_MOM", np.where(ofi60_at_m61 > 0.05, 1.0, np.where(ofi60_at_m61 < -0.05, -1.0, 0.0)), r_pre60, False),
            ("PRE60_FUND_CARRY", np.where(f_z_prev > 1.0, -1.0, np.where(f_z_prev < -1.0, 1.0, 0.0)), r_pre60, False),
            ("PRE60_FUND_MOM", np.where(f_z_prev > 1.0, 1.0, np.where(f_z_prev < -1.0, -1.0, 0.0)), r_pre60, False),
            ("PRE120_TREND_OFI", np.where((tr24_pre120 > 0) & (ofi240_at_m121 > 0), 1.0, np.where((tr24_pre120 < 0) & (ofi240_at_m121 < 0), -1.0, 0.0)), r_pre120, False),
            # Across settlement (-60m -> +60m): collect funding (-pos * f_curr)
            ("ACROSS60_CARRY_EXT", np.where(f_z_prev > 1.2, -1.0, np.where(f_z_prev < -1.2, 1.0, 0.0)), r_across_settle, True),
            # Post-settlement windows (0m -> +30m/+60m/+240m/+480m, causal f_curr & ofi at -1m)
            ("POST30_FUND_FADE", np.where(f_z_curr > 1.0, -1.0, np.where(f_z_curr < -1.0, 1.0, 0.0)), r_post30, False),
            ("POST60_FUND_FADE", np.where(f_z_curr > 1.0, -1.0, np.where(f_z_curr < -1.0, 1.0, 0.0)), r_post60, False),
            ("POST60_FUND_CONT", np.where(f_z_curr > 1.0, 1.0, np.where(f_z_curr < -1.0, -1.0, 0.0)), r_post60, False),
            ("POST60_OFI60_MOM", np.where(ofi60_at_m1 > 0.05, 1.0, np.where(ofi60_at_m1 < -0.05, -1.0, 0.0)), r_post60, False),
            ("POST60_OFI_FUND_DIV", np.where((f_z_curr > 1.0) & (ofi60_at_m1 < 0), -1.0, np.where((f_z_curr < -1.0) & (ofi60_at_m1 > 0), 1.0, 0.0)), r_post60, False),
            ("POST240_CM4_OFI", np.where((eff24_pre > 0.15) & (ofi240_at_m1 > 0), 1.0, np.where((eff24_pre < -0.15) & (ofi240_at_m1 < 0), -1.0, 0.0)), r_post240, False),
            ("POST240_TR7D_OFI_F", np.where((tr7d_pre > 0) & (ofi240_at_m1 > 0) & (f_curr < 0.0005), 1.0, np.where((tr7d_pre < 0) & (ofi240_at_m1 < 0) & (f_curr > -0.0002), -1.0, 0.0)), r_post240, False),
            ("POST480_TR7D_OFI", np.where((tr7d_pre > 0) & (ofi240_at_m1 > 0), 1.0, np.where((tr7d_pre < 0) & (ofi240_at_m1 < 0), -1.0, 0.0)), r_post480, False),
            ("POST480_TR7D_LONG_LOWDISP", np.where((tr7d_pre > 0) & (ofi240_at_m1 > 0) & (disp_pct < 0.50), 1.0, 0.0), r_post480, False),
            ("POST480_FUND_FADE_EXT", np.where(f_z_curr > 1.5, -1.0, np.where(f_z_curr < -1.5, 1.0, 0.0)), r_post480, False),
        ]

        # Build complete DESC daily calendar (including 0-trade days!)
        desc_days = pd.DatetimeIndex(sorted(slots_desc.normalize().unique()))

        for sname, pos, ret_w, pays_f in strats:
            ok = np.isfinite(pos) & np.isfinite(ret_w)
            p_clean = np.where(ok, pos, 0.0)
            r_clean = np.where(ok, ret_w, 0.0)
            f_add = np.where(ok & np.isfinite(f_curr), -p_clean * f_curr, 0.0) if pays_f else 0.0
            gross_ev = p_clean * r_clean + f_add
            active = np.abs(p_clean) > 0
            n_tr = int(active.sum())
            gross_bps = float(np.mean(gross_ev[active]) * 1e4) if n_tr > 0 else 0.0

            # Aggregate to daily series at 0 / 4 (maker) / 10 / 20 bps RT
            ser_ev_0 = pd.Series(gross_ev, index=slots_desc).groupby(slots_desc.normalize()).sum().reindex(desc_days, fill_value=0.0)
            tr_cnt_d = pd.Series(np.abs(p_clean), index=slots_desc).groupby(slots_desc.normalize()).sum().reindex(desc_days, fill_value=0.0)

            st0 = daily_stats_desc(ser_ev_0)
            st4 = daily_stats_desc(ser_ev_0 - 0.0004 * tr_cnt_d)
            st10 = daily_stats_desc(ser_ev_0 - 0.0010 * tr_cnt_d)
            st20 = daily_stats_desc(ser_ev_0 - 0.0020 * tr_cnt_d)

            # Fast sign-flip placebo on active events (200 draws) at 0 bps
            if n_tr >= 20:
                ev_act = gross_ev[active]
                obs_m = float(np.mean(ev_act))
                flips = rng.choice([-1.0, 1.0], size=(200, n_tr))
                p_means = (flips * ev_act[None, :]).mean(axis=1)
                p_plac = float((np.sum(p_means >= obs_m) + 1) / 201.0)
            else:
                p_plac = 1.0

            all_res.append({
                "id": f"M1_{sym}_{sname}",
                "symbol": sym,
                "strategy": sname,
                "n_trades": n_tr,
                "trades_per_month": round(n_tr / max(len(desc_days) / 30.4, 1.0), 1),
                "gross_bps_per_trade": round(gross_bps, 2),
                "net_bps_4": round(gross_bps - 4.0, 2),
                "net_bps_10": round(gross_bps - 10.0, 2),
                "sh_0": st0["sh"],
                "sh_4": st4["sh"],
                "sh_10": st10["sh"],
                "sh_20": st20["sh"],
                "sh_ex24_0": st0["sh_ex24"],
                "sh_ex24_4": st4["sh_ex24"],
                "sh_extop3_4": st4["sh_extop3"],
                "p1_0": st0["p1"],
                "p1_4": st4["p1"],
                "p1_10": st10["p1"],
                "p_placebo_0": round(p_plac, 4),
            })
        print(f"  {sym} done in {time.time()-t0:.1f}s ({len(slots_desc)} DESC 8H slots)", flush=True)

    # BH FDR across all Part 1 trials
    q0 = bh_fdr(np.array([r["p1_0"] for r in all_res]))
    q4 = bh_fdr(np.array([r["p1_4"] for r in all_res]))
    q10 = bh_fdr(np.array([r["p1_10"] for r in all_res]))
    for i, r in enumerate(all_res):
        r["q_bh_0"] = round(float(q0[i]), 5)
        r["q_bh_4"] = round(float(q4[i]), 5)
        r["q_bh_10"] = round(float(q10[i]), 5)
    return sorted(all_res, key=lambda x: x["sh_4"], reverse=True)


def run_part2_exact_8h_xs_panel() -> list[dict]:
    """Tests exact 8H funding panel (vs daily avg) on local 4H PIT universe at 00/08/16 UTC (DESC ONLY)."""
    print("\n=== PART 2: Exact 8H Funding Panel Cross-Sectional & ID44_8H on 221 PIT Coins (DESC ONLY) ===", flush=True)
    t0 = time.time()
    f8 = pd.read_parquet(DATA_F8H)
    f8.index = pd.to_datetime(f8.index)
    if f8.index.tz is not None:
        f8.index = f8.index.tz_localize(None)
    f8 = f8[f8.index < pd.Timestamp("2026-10-01")]

    # Load 4H PIT parquets and aggregate to exact 8H settlement boundaries (00, 08, 16 UTC)
    u = pd.read_csv(UNIV_PIT)
    byb_df = pd.read_csv(BYBIT_CSV)
    byb_map = {}
    for _, row in byb_df.iterrows():
        s = str(row["binance"]).strip()
        a = "" if pd.isna(row["alta"]) else str(row["alta"]).strip()
        b = "" if pd.isna(row["baja"]) else str(row["baja"]).strip()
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

    C4 = pd.DataFrame(c_d).sort_index()
    QV4 = pd.DataFrame(qv_d).reindex(C4.index)
    CNT4 = pd.DataFrame(cnt_d).reindex(C4.index)
    TQV4 = pd.DataFrame(tqv_d).reindex(C4.index)

    # Resample 4H -> 8H aligned to 00:00, 08:00, 16:00 UTC!
    # Bar labeled 00:00 covers [00:00, 08:00) -> close at 04:00 bar close (which is 08:00 UTC!)
    C8 = C4.resample("8h", origin="epoch").last()
    QV8 = QV4.resample("8h", origin="epoch").sum()
    CNT8 = CNT4.resample("8h", origin="epoch").sum()
    TQV8 = TQV4.resample("8h", origin="epoch").sum()
    # Exact 8H funding paid during bar [t, t+8h) settles at t+8h -> shift(-1) aligns settlement at end of bar t?
    # Let's be strictly causal:
    # At close of bar t (timestamp t + 8h), funding F_settle(t+8h) settles.
    # For signal decided at close of bar t, we know F_settle(t+8h) = f8 at (t + 8h).
    # For PnL during bar t (from open t to close t+8h), funding paid at t+8h is f8 at (t + 8h).
    # Let's check: f8 index has 00:00, 08:00, 16:00.
    # Bar labeled `t` has open at `t`, close at `t+8h`. So funding paid while holding bar `t` is at `t+8h`.
    F8_pnl = f8.reindex(index=C8.index + pd.Timedelta(hours=8), columns=C8.columns).fillna(0.0)
    F8_pnl.index = C8.index
    # Causal funding known at close of bar `t` is F8_pnl at `t` (settled right at close of bar `t`!),
    # which we shift(1) when applying weights to bar `t+1`!
    F8_sig = F8_pnl.copy()

    R8_raw = C8 / C8.shift(1) - 1.0
    R8_valid = C8.notna() & C8.shift(1).notna() & (R8_raw.abs() <= 1.5)
    R8 = R8_raw.where(R8_valid, 0.0).clip(-0.95, 1.5)

    vol180 = R8.rolling(180, min_periods=60).std() * math.sqrt(365.0 * 3.0)
    vol90 = R8.rolling(90, min_periods=30).std() * math.sqrt(365.0 * 3.0)
    inv_vol = (1.0 / vol90.clip(lower=0.15)).replace([np.inf, -np.inf], np.nan)

    # Eligibility PIT & BYB on 8H grid
    mkey = C8.index.to_period("M").astype(str)
    top_map = {m: set(g["simbolo"]) for m, g in u.groupby("mes")}
    pit_m = pd.DataFrame(False, index=C8.index, columns=C8.columns)
    col_pos = {c: i for i, c in enumerate(C8.columns)}
    for i, m in enumerate(mkey):
        for s in top_map.get(m, ()):
            j = col_pos.get(s)
            if j is not None:
                pit_m.iat[i, j] = True
    rk_vol = QV8.rolling(90, min_periods=30).mean().rank(axis=1, ascending=False, method="first")
    E_pit = pit_m & (vol180 >= 0.25) & C8.notna() & (rk_vol <= 25)

    byb_m = pd.DataFrame(False, index=C8.index, columns=C8.columns)
    for c in C8.columns:
        info = byb_map.get(c)
        if not info:
            continue
        a, b = info
        ok = C8.index >= pd.Timestamp(a) + pd.Timedelta(days=180)
        if b:
            ok &= C8.index < pd.Timestamp(b) - pd.Timedelta(days=2)
        byb_m[c] = ok
    med_qv_day = QV8.rolling(90, min_periods=45).median() * 3.0
    E_byb = E_pit & byb_m & (med_qv_day >= 5e7)

    # 8H causal features (L=21 bars = 7 days, L=12 = 4 days, L=6 = 2 days)
    qv_pos = QV8.clip(lower=1e-6)
    cnt_pos = CNT8.clip(lower=1.0)
    ofi8 = ((2.0 * TQV8 - QV8) / qv_pos).clip(-1.0, 1.0)
    cnt_long = cnt_pos.rolling(90, min_periods=30).mean().clip(lower=1.0)
    vol45 = R8.rolling(45, min_periods=20).std().clip(lower=0.003)

    def zcs(df, E):
        x = df.where(E)
        return x.sub(x.mean(axis=1), axis=0).div(x.std(axis=1).replace(0.0, np.nan), axis=0).clip(-3.0, 3.0)

    def build_w_8h(score_df, E_df, k_side=4, stag=6):
        W_raw = pd.DataFrame(0.0, index=score_df.index, columns=score_df.columns)
        sc_a = score_df.to_numpy()
        el_a = E_df.to_numpy()
        iv_a = inv_vol.to_numpy()
        w_a = np.zeros_like(sc_a)
        for t in range(len(sc_a)):
            ok = el_a[t] & np.isfinite(sc_a[t]) & np.isfinite(iv_a[t]) & (iv_a[t] > 0)
            idx = np.flatnonzero(ok)
            if len(idx) < max(10, 2 * k_side):
                continue
            ord_i = idx[np.argsort(sc_a[t, idx])]
            sh_i = ord_i[:k_side]
            lo_i = ord_i[-k_side:]
            sw = iv_a[t, sh_i].sum()
            lw = iv_a[t, lo_i].sum()
            if sw > 0 and lw > 0:
                w_a[t, sh_i] = np.maximum(-0.5 * iv_a[t, sh_i] / sw, -0.125)
                w_a[t, lo_i] = 0.5 * iv_a[t, lo_i] / lw
        W_raw[:] = w_a
        return W_raw.rolling(stag, min_periods=1).mean()

    res_p2 = []
    for uname, E_df, start_dt in (("PIT", E_pit, "2021-01-01"), ("BYB", E_byb, "2022-01-01")):
        eff21 = (C8 - C8.shift(21)) / C8.diff().abs().rolling(21, min_periods=10).sum().clip(lower=1e-9)
        cnt21 = np.log1p((cnt_pos.rolling(21, min_periods=10).mean() / cnt_long).clip(lower=0.0))
        cm4_21 = zcs(eff21 * cnt21, E_df)
        xsm_21 = zcs((C8.pct_change(21, fill_method=None).clip(-0.95, 3.0) / vol45) * cnt21, E_df)
        ofi_21 = zcs(ofi8.rolling(21, min_periods=10).mean() / ofi8.rolling(21, min_periods=10).std().clip(lower=1e-4), E_df)
        triple = 0.35 * cm4_21 + 0.35 * xsm_21 + 0.30 * ofi_21

        # Exact 8H funding signals: 1) instantaneous 8H carry (-F8), 2) 3-bar (24h) 8H carry, 3) funding shock (F8 - F8_ma21), 4) anti-squeeze
        f8_1 = zcs(-F8_sig, E_df).fillna(0.0)
        f8_3 = zcs(-F8_sig.rolling(3, min_periods=1).mean(), E_df).fillna(0.0)
        f8_shock = zcs(-(F8_sig - F8_sig.rolling(21, min_periods=7).mean()), E_df).fillna(0.0)
        f8_zpos = zcs(F8_sig, E_df).fillna(0.0)
        anti_sq = pd.DataFrame(np.where(f8_zpos < -1.2, 1.5, 0.0), index=C8.index, columns=C8.columns)

        # Exact 8H funding dispersion (ID44_8H)
        disp8 = F8_sig.where(E_pit).std(axis=1)
        disp8_pct = disp8.rolling(180, min_periods=60).rank(pct=True).fillna(0.5)

        tests = [
            ("XS8H_TRIPLE_BASE", triple, 6, None),
            ("XS8H_PURE_F8_CARRY", f8_1, 3, None),
            ("XS8H_PURE_F8_CARRY_S6", f8_3, 6, None),
            ("XS8H_PURE_F8_SHOCK", f8_shock, 3, None),
            ("XS8H_TRIPLE_PLUS_F8CARRY25", triple + 0.25 * f8_1, 6, None),
            ("XS8H_TRIPLE_PLUS_F8CARRY50", triple + 0.50 * f8_3, 6, None),
            ("XS8H_TRIPLE_PLUS_F8SHOCK", triple + 0.25 * f8_shock, 6, None),
            ("XS8H_TRIPLE_ANTISQ_8H", triple + anti_sq, 6, None),
            ("XS8H_TRIPLE_ID44_8H_SCALE", triple, 6, np.where(disp8_pct >= 0.50, 1.35, 0.65)),
            ("XS8H_TRIPLE_ID44_8H_INVERTED", triple, 6, np.where(disp8_pct < 0.50, 1.35, 0.65)),
        ]

        for tname, sc_df, stag, rscale in tests:
            W = build_w_8h(sc_df, E_df, k_side=4, stag=stag)
            if rscale is not None:
                W = W.mul(rscale, axis=0)
            w_h = W.shift(1).fillna(0.0)
            dw = (w_h - w_h.shift(1).fillna(0.0)).abs().sum(axis=1)
            delist_pen = ((w_h != 0.0) & (~R8_valid)).mul(w_h.abs()).sum(axis=1) * (-0.30)
            pnl_g = (w_h * R8).sum(axis=1) + (-w_h * F8_pnl).sum(axis=1) + delist_pen

            # Aggregate to daily & filter strictly to DESC
            pg_d = pnl_g.resample("D").sum()
            to_d = dw.resample("D").sum()
            blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in pg_d.index], index=pg_d.index)
            m = (blq == "DESC") & (pg_d.index >= pd.Timestamp(start_dt))

            st0 = daily_stats_desc(pg_d[m])
            st10 = daily_stats_desc((pg_d - 0.0005 * to_d)[m])
            st20 = daily_stats_desc((pg_d - 0.0010 * to_d)[m])
            st40 = daily_stats_desc((pg_d - 0.0020 * to_d)[m])

            res_p2.append({
                "id": f"P2_{uname}_{tname}",
                "universe": uname,
                "n_desc_days": int(m.sum()),
                "sh_0": st0["sh"],
                "sh_10": st10["sh"],
                "sh_20": st20["sh"],
                "sh_40": st40["sh"],
                "sh_ex24_10": st10["sh_ex24"],
                "sh_extop3_10": st10["sh_extop3"],
                "p1_10": st10["p1"],
                "to_month": round(float(to_d[m].mean() * 30.4), 2),
                "ann_ret_10": st10["ann_ret"],
                "ann_vol_10": st10["ann_vol"],
                "mdd_10": st10["mdd"],
            })

    q10 = bh_fdr(np.array([r["p1_10"] for r in res_p2]))
    for i, r in enumerate(res_p2):
        r["q_bh_10"] = round(float(q10[i]), 5)
    print(f"  Part 2 done in {time.time()-t0:.1f}s ({len(res_p2)} tests)", flush=True)
    return sorted(res_p2, key=lambda x: x["sh_10"], reverse=True)


def main() -> None:
    p1 = run_part1_1m_funding_events()
    p2 = run_part2_exact_8h_xs_panel()
    out = {
        "familia": "S2I_NEON_CRIPTO_LOCAL_COMPANION",
        "particion": "A5_DESC_ONLY",
        "holdout_primera_sesion": HOLDOUT_PRIMERA_SESION_INT,
        "part1_1m_btc_eth_8h_events": p1,
        "part2_exact_8h_funding_xs": p2,
    }
    out_path = OUT_DIR / "LOCAL_8H_1M_COMPANION.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved {out_path}")
    print("\n--- TOP 10 PART 1 (BTC/ETH 1m around 8H funding) ---")
    print(pd.DataFrame(p1[:10])[["id", "n_trades", "gross_bps_per_trade", "sh_0", "sh_4", "sh_10", "sh_ex24_4", "q_bh_4", "p_placebo_0"]].to_string(index=False))
    print("\n--- TOP 10 PART 2 (Exact 8H Funding Panel XS) ---")
    print(pd.DataFrame(p2[:10])[["id", "sh_0", "sh_10", "sh_20", "sh_40", "sh_ex24_10", "sh_extop3_10", "q_bh_10", "to_month"]].to_string(index=False))


if __name__ == "__main__":
    main()
