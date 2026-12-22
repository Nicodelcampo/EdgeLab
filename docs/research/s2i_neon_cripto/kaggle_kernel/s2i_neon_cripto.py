#!/usr/bin/env python3
"""S2I_NEON_CRIPTO — Massive Structured Swing-to-Intraday & HyroTrader Sweep (DESC A5 ONLY).

PREREGISTRO / CAMPANA: S2I_NEON_CRIPTO
HARD ANTI-LEAKAGE GATE: STRICTLY A5 DESC ONLY (< 2026-10-01).
NEVER reads REP, HOLDOUT, EMBARGO, or TERMINAL >= 2026-10-01.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as sp_stats

try:
    from numba import njit
except ImportError:  # pragma: no cover
    def njit(*args, **kwargs):
        def deco(fn):
            return fn
        return deco

# ---------------------------------------------------------------------------
# HARD ANTI-LEAKAGE CONTRACT (exact copy of edgelab/holdout.py)
# ---------------------------------------------------------------------------
FAMILIA = "S2I_NEON_CRIPTO"
HOLDOUT_PRIMERA_SESION = 20261001
HOLDOUT_PRIMERA_SESION_INT = 20261001
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))


def a5_meses(anio: int) -> dict:
    """{mes: 'DESC'|'REP'|'HOLDOUT'} del ano (determinista: sha256 de semilla y ano)."""
    sem = int.from_bytes(hashlib.sha256(f"{A5_SEMILLA}:{int(anio)}".encode()).digest()[:8], "little")
    perm = np.random.default_rng(sem).permutation(np.arange(1, 13))
    out, i = {}, 0
    for nombre, k in A5_REPARTO:
        for m in perm[i:i + k]:
            out[int(m)] = nombre
        i += k
    return out


def _dia_habil(td: int, paso: int) -> int:
    d = dt.date(td // 10000, td // 100 % 100, td % 100) + dt.timedelta(days=paso)
    while d.weekday() >= 5:
        d += dt.timedelta(days=paso)
    return int(d.strftime("%Y%m%d"))


def a5_bloque(trade_date) -> str:
    """'DESC' | 'REP' | 'HOLDOUT' | 'EMBARGO' | 'TERMINAL' de una sesion (YYYYMMDD) en A5."""
    td = int(str(trade_date).replace("-", "")[:8])
    if td >= HOLDOUT_PRIMERA_SESION_INT:
        return "TERMINAL"
    b = a5_meses(td // 10000)[td // 100 % 100]
    if b != "HOLDOUT":
        for v in (_dia_habil(td, 1), _dia_habil(td, -1)):
            if v < HOLDOUT_PRIMERA_SESION_INT and a5_meses(v // 10000)[v // 100 % 100] == "HOLDOUT":
                return "EMBARGO"
    return b


TRADFI_EXCLUDE = {
    "AAPLUSDT", "AMZNUSDT", "BUSDUSDT", "BZUSDT", "CLUSDT", "COINUSDT", "DRAMUSDT",
    "EURUSDT", "EWYUSDT", "FDUSDUSDT", "GBPUSDT", "GLDUSDT", "GOOGLUSDT", "HOODUSDT",
    "INTCUSDT", "JPYUSDT", "KORUUSDT", "METAUSDT", "MSFTUSDT", "MSTRUSDT", "MUUSDT",
    "NVDAUSDT", "PAXGUSDT", "PLTRUSDT", "QQQUSDT", "SKHYNIXUSDT", "SLVUSDT", "SNDKUSDT",
    "SOXLUSDT", "SPCXUSDT", "SPXUSDT", "TSLAUSDT", "TUSDUSDT", "USDCUSDT", "USDPUSDT",
    "USOUSDT", "XAGUSDT", "XAUUSDT", "BTCDOMUSDT", "DEFIUSDT",
}

BYBIT_PRE_CUTOFF = {"1000BONKUSDT":["2023-01-06",""],"1000FLOKIUSDT":["2023-02-24",""],"1000LUNCUSDT":["2022-09-09",""],"1000PEPEUSDT":["2023-05-03",""],"1000RATSUSDT":["2023-11-22",""],"1000SATSUSDT":["2023-11-16",""],"1000SHIBUSDT":["2021-10-20",""],"1INCHUSDT":["2021-12-06",""],"1MBABYDOGEUSDT":["2024-06-11",""],"AAVEUSDT":["2021-05-13",""],"ACEUSDT":["2023-12-18",""],"ACTUSDT":["2024-11-11",""],"ADAUSDT":["2021-01-15",""],"AERGOUSDT":["2023-11-16","2026-07-25"],"AIAUSDT":["2025-09-18","2025-12-13"],"AKEUSDT":["2025-09-26",""],"ALCHUSDT":["2025-01-07",""],"ALGOUSDT":["2021-09-23",""],"ALICEUSDT":["2021-10-25",""],"ALPACAUSDT":["2023-08-02","2025-04-30"],"ANKRUSDT":["2021-11-24",""],"APEUSDT":["2022-03-18",""],"API3USDT":["2022-02-28",""],"APTUSDT":["2022-10-18",""],"ARBUSDT":["2023-03-23",""],"ARIAUSDT":["2025-09-03",""],"ARKUSDT":["2023-08-01",""],"ARPAUSDT":["2022-04-19",""],"ASTERUSDT":["2025-09-19",""],"ATOMUSDT":["2021-10-11",""],"AUCTIONUSDT":["2023-07-28",""],"AVAXUSDT":["2021-09-15",""],"AXSUSDT":["2021-08-12",""],"BAKEUSDT":["2022-04-01","2025-10-06"],"BANDUSDT":["2022-02-18",""],"BANKUSDT":["2025-05-08",""],"BATUSDT":["2021-11-24",""],"BCHUSDT":["2018-01-01",""],"BEATUSDT":["2025-11-21",""],"BELUSDT":["2022-06-17",""],"BERAUSDT":["2025-02-06",""],"BIGTIMEUSDT":["2023-10-12",""],"BIOUSDT":["2024-12-24",""],"BLURUSDT":["2023-02-15",""],"BLZUSDT":["2022-06-06","2024-12-24"],"BNBUSDT":["2021-06-29",""],"BNTUSDT":["2023-08-07",""],"BNXUSDT":["2023-02-28","2025-03-17"],"BOMEUSDT":["2024-03-15",""],"BSBUSDT":["2026-03-26",""],"BTCUSDT":["2020-03-15",""],"CAKEUSDT":["2023-11-03",""],"CELRUSDT":["2021-10-25","2025-11-21"],"CFXUSDT":["2023-02-20",""],"CHRUSDT":["2021-11-18",""],"CHZUSDT":["2021-10-12",""],"CKBUSDT":["2022-02-15",""],"COMPUSDT":["2021-08-12",""],"COTIUSDT":["2021-12-02",""],"CRVUSDT":["2021-10-25",""],"CTSIUSDT":["2022-03-23","2026-03-19"],"DASHUSDT":["2021-10-12",""],"DENTUSDT":["2022-01-13","2026-02-06"],"DEXEUSDT":["2024-07-25",""],"DOGEUSDT":["2021-06-02",""],"DOTUSDT":["2021-03-18",""],"DYDXUSDT":["2021-10-11",""],"EGLDUSDT":["2021-11-22",""],"ENAUSDT":["2024-04-02",""],"ENJUSDT":["2021-10-31",""],"ENSOUSDT":["2025-10-14",""],"ENSUSDT":["2021-11-12",""],"EOSUSDT":["2021-06-29","2025-05-21"],"ETCUSDT":["2021-06-29",""],"ETHFIUSDT":["2024-03-18",""],"ETHUSDT":["2021-03-15",""],"EVAAUSDT":["2025-10-17",""],"FARTCOINUSDT":["2024-12-20",""],"FILUSDT":["2021-06-29",""],"FLMUSDT":["2022-05-02","2025-11-01"],"FLOWUSDT":["2021-11-25",""],"FRONTUSDT":["2023-09-18","2024-08-27"],"FTMUSDT":["2021-09-23","2025-01-10"],"FTTUSDT":["2021-10-12","2022-11-13"],"FUNUSDT":["2023-12-14","2024-11-15"],"GALAUSDT":["2021-11-09",""],"GMTUSDT":["2022-03-19",""],"GRTUSDT":["2021-12-06",""],"HBARUSDT":["2021-10-25",""],"HIFIUSDT":["2023-08-28","2025-10-30"],"HIGHUSDT":["2023-02-07","2026-07-20"],"HNTUSDT":["2022-01-24",""],"HUSDT":["2025-06-25",""],"HYPERUSDT":["2025-04-22",""],"HYPEUSDT":["2024-12-04",""],"ICPUSDT":["2021-09-15",""],"ICXUSDT":["2022-04-13","2026-09-18"],"IDUSDT":["2023-03-24",""],"INJUSDT":["2022-08-17",""],"IOSTUSDT":["2021-10-12",""],"IOTXUSDT":["2021-11-12",""],"IPUSDT":["2025-02-07","2026-06-26"],"JASMYUSDT":["2022-01-19",""],"JTOUSDT":["2023-12-07",""],"JUPUSDT":["2024-01-31",""],"KAITOUSDT":["2025-02-20",""],"KAVAUSDT":["2022-01-10",""],"KLAYUSDT":["2021-12-10","2024-10-28"],"KNCUSDT":["2022-01-10",""],"KSMUSDT":["2021-10-12",""],"LABUSDT":["2025-10-27",""],"LAYERUSDT":["2025-01-24","2025-01-24"],"LDOUSDT":["2022-07-20",""],"LIGHTUSDT":["2025-09-27",""],"LINAUSDT":["2022-04-20","2025-03-27"],"LINKUSDT":["2018-01-01",""],"LITUSDT":["2025-12-30",""],"LPTUSDT":["2021-12-13",""],"LQTYUSDT":["2023-03-13",""],"LRCUSDT":["2021-11-11",""],"LTCUSDT":["2018-01-01",""],"LUNA2USDT":["2022-05-31",""],"LUNAUSDT":["2021-10-11","2022-05-12"],"LYNUSDT":["2025-10-06",""],"MAGICUSDT":["2022-12-13",""],"MANAUSDT":["2021-11-08",""],"MASKUSDT":["2021-12-02",""],"MATICUSDT":["2021-01-15","2024-09-06"],"MEWUSDT":["2024-04-23",""],"MINAUSDT":["2022-04-06",""],"MKRUSDT":["2022-02-15","2025-08-18"],"MOODENGUSDT":["2024-10-01",""],"MTLUSDT":["2022-04-13",""],"MUSDT":["2025-07-08",""],"MYXUSDT":["2025-08-05",""],"NEARUSDT":["2021-10-11",""],"NEIROUSDT":["2024-09-16",""],"NEOUSDT":["2022-01-30",""],"NMRUSDT":["2023-09-04",""],"NOTUSDT":["2024-05-16",""],"OCEANUSDT":["2022-02-23","2024-06-07"],"OGNUSDT":["2022-03-19",""],"OMGUSDT":["2021-10-12","2025-06-03"],"OMUSDT":["2024-03-18","2026-02-20"],"ONDOUSDT":["2024-01-22",""],"ONEUSDT":["2021-10-25","2026-04-09"],"ONGUSDT":["2023-11-28",""],"ONTUSDT":["2022-06-06",""],"OPUSDT":["2022-06-01",""],"ORDIUSDT":["2023-05-22",""],"PENGUUSDT":["2024-12-17",""],"PEOPLEUSDT":["2021-12-29",""],"PERPUSDT":["2023-09-06","2025-11-26"],"PIPPINUSDT":["2025-01-17",""],"PIXELUSDT":["2024-02-20",""],"PNUTUSDT":["2024-11-11",""],"POPCATUSDT":["2024-03-28",""],"POWERUSDT":["2025-12-29",""],"PUMPUSDT":["2025-04-11","2025-06-03"],"QTUMUSDT":["2021-12-13",""],"RAREUSDT":["2023-11-27",""],"RAVEUSDT":["2025-12-15",""],"REEFUSDT":["2022-02-15","2025-01-22"],"RIVERUSDT":["2025-10-22",""],"RLCUSDT":["2023-03-22",""],"RNDRUSDT":["2021-11-30","2024-07-22"],"RSRUSDT":["2021-11-30",""],"RUNEUSDT":["2021-11-29",""],"RVNUSDT":["2022-01-06",""],"SAGAUSDT":["2024-04-09",""],"SANDUSDT":["2021-11-01",""],"SEIUSDT":["2023-08-16",""],"SFPUSDT":["2021-11-26","2026-04-09"],"SIRENUSDT":["2025-03-22",""],"SKHYNIXUSDT":["2026-06-04",""],"SKYAIUSDT":["2025-05-13","2026-03-06"],"SNDKUSDT":["2026-04-28",""],"SOLUSDT":["2021-10-15",""],"SRMUSDT":["2021-10-11","2022-11-15"],"STMXUSDT":["2022-03-28","2025-02-23"],"STORJUSDT":["2021-11-22",""],"STOUSDT":["2025-04-16",""],"STXUSDT":["2021-11-30",""],"SUIUSDT":["2023-05-02",""],"SUSHIUSDT":["2021-11-30",""],"SXPUSDT":["2021-12-08","2026-04-03"],"TAOUSDT":["2024-01-30",""],"TAUSDT":["2025-07-21",""],"THETAUSDT":["2021-08-12",""],"TIAUSDT":["2023-10-31",""],"TLMUSDT":["2021-11-22",""],"TNSRUSDT":["2024-04-09",""],"TOMOUSDT":["2022-04-27","2023-11-14"],"TONUSDT":["2023-08-31","2026-06-15"],"TRBUSDT":["2022-06-10",""],"TRUMPUSDT":["2025-01-18",""],"TRXUSDT":["2021-08-12",""],"TURBOUSDT":["2024-02-29",""],"TUTUSDT":["2025-03-19",""],"UMAUSDT":["2023-06-08",""],"UNFIUSDT":["2022-05-30","2024-11-04"],"UNIUSDT":["2021-11-30",""],"UXLINKUSDT":["2024-07-19","2025-09-26"],"VELVETUSDT":["2025-07-15",""],"VETUSDT":["2021-10-25",""],"VIRTUALUSDT":["2024-11-01",""],"VOXELUSDT":["2024-08-21","2025-10-30"],"WAVESUSDT":["2022-01-05",""],"WIFUSDT":["2024-01-11",""],"WLDUSDT":["2023-07-24",""],"WLFIUSDT":["2025-08-23",""],"XLMUSDT":["2021-08-12",""],"XMRUSDT":["2021-12-22",""],"XPLUSDT":["2025-08-22",""],"XRPUSDT":["2021-05-13",""],"XTZUSDT":["2018-01-01",""],"YFIIUSDT":["2023-08-16","2024-04-03"],"YFIUSDT":["2021-12-08",""],"ZBTUSDT":["2025-10-17",""],"ZECUSDT":["2021-11-24",""],"ZENUSDT":["2021-11-26",""],"ZILUSDT":["2022-01-29",""],"ZRXUSDT":["2022-03-28",""]}

def _resolve_data_dir() -> Path:
    root = Path("/kaggle/input")
    for cand in (
        root / "edgelab-cripto-pit-desarrollo",
        root / "datasets" / "nicolasbuttaro" / "edgelab-cripto-pit-desarrollo",
    ):
        if (cand / "UNIVERSO_PIT.csv").exists():
            return cand
    hits = list(root.rglob("UNIVERSO_PIT.csv"))
    if hits:
        return hits[0].parent
    raise FileNotFoundError(f"UNIVERSO_PIT.csv not found under /kaggle/input; top entries={list(root.iterdir())}")


DATA_DIR = _resolve_data_dir()
OUT_DIR = Path("/kaggle/working")

# HyroTrader official plans (exact match to config/propfirms/cuentas_saldo_fijo.json)
HYRO_PLANS = {
    "HYRO_UN_PASO": dict(obj1=0.10, obj2=0.0, dia=0.04, total=0.08, min_dias=3, precio=749.0, devuelve=True, tope_dia=0.40, r_min=0.05, r_max=0.05, reparto=0.80, saldo=100_000.0),
    "HYRO_DOS_PASOS": dict(obj1=0.10, obj2=0.05, dia=0.05, total=0.10, min_dias=4, precio=579.0, devuelve=True, tope_dia=0.40, r_min=0.05, r_max=0.05, reparto=0.80, saldo=100_000.0),
}


# ---------------------------------------------------------------------------
# NUMBA ACCELERATED PORTFOLIO, RISK & HYROTRADER ENGINES
# ---------------------------------------------------------------------------
@njit(cache=False)
def _build_weights_staggered(score, elig, inv_vol, k_side, step_bars, step_offset, n_tranches, max_short_w, long_share):
    """Causal cross-sectional top-K / bot-K portfolio with staggered tranches and inv-vol weights."""
    T, N = score.shape
    W_raw = np.zeros((T, N), dtype=np.float64)
    W_out = np.zeros((T, N), dtype=np.float64)
    short_share = 1.0 - long_share

    idx_buf = np.empty(N, dtype=np.int64)
    val_buf = np.empty(N, dtype=np.float64)

    for t in range(T):
        if (t - step_offset) % step_bars == 0:
            cnt = 0
            for j in range(N):
                if elig[t, j] and np.isfinite(score[t, j]) and np.isfinite(inv_vol[t, j]) and inv_vol[t, j] > 0.0:
                    idx_buf[cnt] = j
                    val_buf[cnt] = score[t, j]
                    cnt += 1
            if cnt >= max(10, 2 * k_side):
                # Argsort ascending via simple insertion/sort on small cnt (<=30)
                order = np.argsort(val_buf[:cnt])
                # Bottom k_side -> Short
                sw = 0.0
                for m in range(k_side):
                    j = idx_buf[order[m]]
                    sw += inv_vol[t, j]
                if sw > 0.0:
                    for m in range(k_side):
                        j = idx_buf[order[m]]
                        w = -short_share * (inv_vol[t, j] / sw)
                        if w < -max_short_w:
                            w = -max_short_w
                        W_raw[t, j] = w
                    # Re-normalize short side to -short_share if cap hit and possible
                    s_sum = 0.0
                    for m in range(k_side):
                        s_sum += -W_raw[t, idx_buf[order[m]]]
                    if s_sum > 1e-9 and s_sum < short_share * 0.999:
                        pass  # keep capped to genuinely bound squeeze tail
                # Top k_side -> Long
                lw = 0.0
                for m in range(cnt - k_side, cnt):
                    j = idx_buf[order[m]]
                    lw += inv_vol[t, j]
                if lw > 0.0:
                    for m in range(cnt - k_side, cnt):
                        j = idx_buf[order[m]]
                        W_raw[t, j] = long_share * (inv_vol[t, j] / lw)
        else:
            if t > 0:
                for j in range(N):
                    W_raw[t, j] = W_raw[t - 1, j]

    # Staggering average across n_tranches rebalance steps
    if n_tranches <= 1:
        return W_raw
    win = n_tranches * step_bars
    for j in range(N):
        acc = 0.0
        for t in range(T):
            acc += W_raw[t, j]
            if t >= win:
                acc -= W_raw[t - win, j]
            denom = float(t + 1) if t + 1 < win else float(win)
            W_out[t, j] = acc / denom
    return W_out


@njit(cache=False)
def _build_weights_deadband(score, elig, inv_vol, k_side, hold_rank, step_bars, step_offset, max_short_w, long_share):
    """Causal rank-hysteresis deadband portfolio: enter top-K, hold while rank <= hold_rank. Exact +long/-short."""
    T, N = score.shape
    W = np.zeros((T, N), dtype=np.float64)
    short_share = 1.0 - long_share
    prev_long = np.zeros(N, dtype=np.int8)
    prev_short = np.zeros(N, dtype=np.int8)

    idx_buf = np.empty(N, dtype=np.int64)
    val_buf = np.empty(N, dtype=np.float64)
    rank_desc = np.empty(N, dtype=np.int64)
    rank_asc = np.empty(N, dtype=np.int64)

    for t in range(T):
        if (t - step_offset) % step_bars != 0:
            if t > 0:
                for j in range(N):
                    W[t, j] = W[t - 1, j]
            continue

        cnt = 0
        for j in range(N):
            rank_desc[j] = 9999
            rank_asc[j] = 9999
            if elig[t, j] and np.isfinite(score[t, j]) and np.isfinite(inv_vol[t, j]) and inv_vol[t, j] > 0.0:
                idx_buf[cnt] = j
                val_buf[cnt] = score[t, j]
                cnt += 1

        if cnt < max(10, 2 * k_side):
            for j in range(N):
                prev_long[j] = 0
                prev_short[j] = 0
            continue

        order = np.argsort(val_buf[:cnt])
        for pos in range(cnt):
            j = idx_buf[order[pos]]
            rank_asc[j] = pos + 1
            rank_desc[j] = cnt - pos

        new_long = np.zeros(N, dtype=np.int8)
        new_short = np.zeros(N, dtype=np.int8)
        n_l = 0
        n_s = 0

        # Keep incumbents within hold_rank
        for pos in range(cnt - 1, -1, -1):
            j = idx_buf[order[pos]]
            if prev_long[j] == 1 and rank_desc[j] <= hold_rank and n_l < k_side:
                new_long[j] = 1
                n_l += 1
        # Fill remaining long slots from top ranks
        for pos in range(cnt - 1, -1, -1):
            if n_l >= k_side:
                break
            j = idx_buf[order[pos]]
            if new_long[j] == 0:
                new_long[j] = 1
                n_l += 1

        # Keep short incumbents within hold_rank
        for pos in range(cnt):
            j = idx_buf[order[pos]]
            if prev_short[j] == 1 and rank_asc[j] <= hold_rank and new_long[j] == 0 and n_s < k_side:
                new_short[j] = 1
                n_s += 1
        # Fill remaining short slots from bottom ranks
        for pos in range(cnt):
            if n_s >= k_side:
                break
            j = idx_buf[order[pos]]
            if new_short[j] == 0 and new_long[j] == 0:
                new_short[j] = 1
                n_s += 1

        lw = 0.0
        sw = 0.0
        for j in range(N):
            if new_long[j] == 1:
                lw += inv_vol[t, j]
            elif new_short[j] == 1:
                sw += inv_vol[t, j]

        if lw > 0.0 and sw > 0.0:
            for j in range(N):
                if new_long[j] == 1:
                    W[t, j] = long_share * (inv_vol[t, j] / lw)
                elif new_short[j] == 1:
                    w = -short_share * (inv_vol[t, j] / sw)
                    if w < -max_short_w:
                        w = -max_short_w
                    W[t, j] = w

        for j in range(N):
            prev_long[j] = new_long[j]
            prev_short[j] = new_short[j]
    return W


@njit(cache=False)
def _apply_beta_neutral(W, R, btc_col, win):
    """Causal rolling BTC-beta neutralization of portfolio weights."""
    T, N = W.shape
    W_out = W.copy()
    if btc_col < 0:
        return W_out
    for t in range(win, T):
        # Compute BTC variance over [t-win+1 .. t]
        mb = 0.0
        for k in range(t - win + 1, t + 1):
            mb += R[k, btc_col]
        mb /= win
        vb = 0.0
        for k in range(t - win + 1, t + 1):
            d = R[k, btc_col] - mb
            vb += d * d
        if vb < 1e-10:
            continue
        port_beta = 0.0
        for j in range(N):
            wj = W[t, j]
            if wj == 0.0:
                continue
            mj = 0.0
            for k in range(t - win + 1, t + 1):
                mj += R[k, j]
            mj /= win
            cov = 0.0
            for k in range(t - win + 1, t + 1):
                cov += (R[k, j] - mj) * (R[k, btc_col] - mb)
            port_beta += wj * (cov / vb)
        # Clip hedge to avoid leverage explosion
        if port_beta > 0.5:
            port_beta = 0.5
        elif port_beta < -0.5:
            port_beta = -0.5
        W_out[t, btc_col] -= port_beta
    return W_out


@njit(cache=False)
def _simulate_4h_to_daily(W_in, R, R_valid, F_bar, bar_day_idx, n_days,
                          vol_win, target_vol_ann, min_gross, max_gross,
                          daily_dd_stop, stop_scale, regime_scale, active_bar_mask):
    """Causal 4H simulation with optional dynamic vol-targeting, intraday UTC kill-switch, and regime scaling.

    Returns daily arrays:
      pnl_gross[D] (incl funding & delist), to_day[D], min4h_0/10/20[D], gross_day[D], delist_hits
    """
    T, N = W_in.shape
    bpd_ann = math.sqrt(365.0 * 6.0)

    pnl_bar_gross = np.zeros(T, dtype=np.float64)
    to_bar = np.zeros(T, dtype=np.float64)
    gross_bar = np.zeros(T, dtype=np.float64)
    delist_hits = 0

    w_prev = np.zeros(N, dtype=np.float64)
    w_curr = np.zeros(N, dtype=np.float64)

    # Ring buffer for causal portfolio bar returns (at 1x base) for vol targeting
    base_ret_buf = np.zeros(T, dtype=np.float64)

    cur_day = -1
    day_cum_10 = 0.0
    stopped_today = False

    for t in range(1, T):
        d = bar_day_idx[t]
        if d != cur_day:
            cur_day = d
            day_cum_10 = 0.0
            stopped_today = False

        # Determine causal scale at end of bar t-1 (strictly causal!)
        scale = regime_scale[t - 1]
        if active_bar_mask[t] == 0:
            scale = 0.0
        elif stopped_today:
            scale *= stop_scale
        elif vol_win > 0 and target_vol_ann > 0.0 and t > vol_win + 2:
            # Causal realized vol of base portfolio returns up to bar t-1
            m = 0.0
            for k in range(t - vol_win, t):
                m += base_ret_buf[k]
            m /= vol_win
            v = 0.0
            for k in range(t - vol_win, t):
                diff = base_ret_buf[k] - m
                v += diff * diff
            sd = math.sqrt(v / max(1, vol_win - 1)) * bpd_ann
            if sd > 0.03:
                vs = target_vol_ann / sd
                if vs < min_gross:
                    vs = min_gross
                elif vs > max_gross:
                    vs = max_gross
                scale *= vs

        # Compute held weights for bar t (decided at t-1)
        to = 0.0
        gr = 0.0
        pr = 0.0
        pf = 0.0
        pd_pen = 0.0
        base_r = 0.0

        for j in range(N):
            w_raw_prev = W_in[t - 1, j]
            wc = w_raw_prev * scale
            w_curr[j] = wc
            dw = wc - w_prev[j]
            to += abs(dw)
            gr += abs(wc)
            if wc != 0.0:
                if R_valid[t, j] == 1:
                    pr += wc * R[t, j]
                else:
                    delist_hits += 1
                    pd_pen -= 0.30 * abs(wc)
                pf -= wc * F_bar[t, j]
            if w_raw_prev != 0.0 and R_valid[t, j] == 1:
                base_r += w_raw_prev * R[t, j]
            w_prev[j] = wc

        base_ret_buf[t] = base_r
        gross_bar[t] = gr
        to_bar[t] = to
        g_pnl = pr + pf + pd_pen
        pnl_bar_gross[t] = g_pnl

        # Track intraday UTC PnL (at 10 bps RT = 5 bps per side) for kill-switch
        day_cum_10 += g_pnl - 0.0005 * to
        if daily_dd_stop < 0.0 and day_cum_10 <= daily_dd_stop:
            stopped_today = True

    # Aggregate 4H bars to daily arrays + exact 4H intraday minimum
    pnl_d_gross = np.zeros(n_days, dtype=np.float64)
    to_d = np.zeros(n_days, dtype=np.float64)
    gross_d = np.zeros(n_days, dtype=np.float64)
    cnt_d = np.zeros(n_days, dtype=np.float64)
    min4h_0 = np.zeros(n_days, dtype=np.float64)
    min4h_10 = np.zeros(n_days, dtype=np.float64)
    min4h_20 = np.zeros(n_days, dtype=np.float64)

    cur_day = -1
    c0 = 0.0
    c10 = 0.0
    c20 = 0.0
    m0 = 0.0
    m10 = 0.0
    m20 = 0.0

    for t in range(1, T):
        d = bar_day_idx[t]
        if d != cur_day:
            if cur_day >= 0:
                min4h_0[cur_day] = m0
                min4h_10[cur_day] = m10
                min4h_20[cur_day] = m20
            cur_day = d
            c0 = 0.0
            c10 = 0.0
            c20 = 0.0
            m0 = 0.0
            m10 = 0.0
            m20 = 0.0
        g = pnl_bar_gross[t]
        to = to_bar[t]
        pnl_d_gross[d] += g
        to_d[d] += to
        gross_d[d] += gross_bar[t]
        cnt_d[d] += 1.0
        c0 += g
        c10 += g - 0.0005 * to
        c20 += g - 0.0010 * to
        if c0 < m0:
            m0 = c0
        if c10 < m10:
            m10 = c10
        if c20 < m20:
            m20 = c20
    if cur_day >= 0:
        min4h_0[cur_day] = m0
        min4h_10[cur_day] = m10
        min4h_20[cur_day] = m20

    for d in range(n_days):
        if cnt_d[d] > 0.0:
            gross_d[d] /= cnt_d[d]

    return pnl_d_gross, to_d, min4h_0, min4h_10, min4h_20, gross_d, delist_hits


@njit(cache=False)
def _sim_hyro_cuenta(p, lo, N, H, B, obj1, obj2, dia, total, min_dias, precio, devuelve,
                     tope_dia, plano, r_min, r_max, reparto, saldo, seed):
    """Exact replica of edgelab/propfirm/cuenta.py _sim_cuenta for fixed-limit HyroTrader plans."""
    np.random.seed(seed)
    L = len(p)
    out = np.zeros((N, 6), dtype=np.float64)
    for k in range(N):
        c = -precio
        fase = 0
        e = 0.0
        cuenta = 0.0
        nd = 0
        primero = True
        j = 0
        out[k, 2] = 1.0
        out[k, 5] = -1.0
        for d in range(H):
            if d % B == 0:
                j = np.random.randint(L)
            i = (j + d % B) % L
            if p[i] != 0.0 or lo[i] != 0.0:
                nd += 1
            if lo[i] <= -dia or e + lo[i] <= -total:
                c -= precio
                out[k, 2] += 1.0
                fase = 0
                e = 0.0
                cuenta = 0.0
                nd = 0
                primero = True
            else:
                e += p[i]
                if fase < 2:
                    o = obj1 if fase == 0 else obj2
                    cap_add = tope_dia * o
                    cuenta += p[i] if p[i] < cap_add else cap_add
                    if cuenta >= o + plano and e >= o + plano and nd >= min_dias:
                        fase = 1 if (fase == 0 and obj2 > 0.0) else 2
                        if fase == 2:
                            out[k, 3] += 1.0
                        e = 0.0
                        cuenta = 0.0
                        nd = 0
                elif e >= r_min + plano:
                    pay = e - plano
                    if pay > r_max:
                        pay = r_max
                    c += reparto * pay * saldo + (precio if (devuelve and primero) else 0.0)
                    primero = False
                    out[k, 4] += 1.0
                    e = 0.0
                    if out[k, 5] < 0.0:
                        out[k, 5] = float(d + 1)
            if d == H // 2 - 1:
                out[k, 0] = c
        out[k, 1] = c
    return out


def eval_hyro_suite(p_desc: np.ndarray, lo_desc: np.ndarray, avg_gross: float,
                    vols=(0.10, 0.12, 0.15, 0.18, 0.20), caminos=4000) -> dict:
    """Evaluates HYRO_UN_PASO and HYRO_DOS_PASOS at f=0.5 (shrunk), f=0.0 (zero control), f=1.0 (raw)."""
    sd = float(np.std(p_desc, ddof=1) * math.sqrt(365.0))
    if not np.isfinite(sd) or sd < 1e-6 or len(p_desc) < 200:
        return {}
    mu = float(np.mean(p_desc))
    lo_clean = np.minimum(np.minimum(lo_desc, p_desc), 0.0)
    res = {}
    for pname, pl in HYRO_PLANS.items():
        best_key = None
        best_net12 = -1e18
        best_entry = None
        for v in vols:
            k = v / sd
            plano = 0.0020 * k * max(avg_gross, 0.5)
            # Shrunk f=0.5
            p5 = (p_desc - 0.5 * mu) * k
            lo5 = np.minimum((lo_clean - 0.5 * mu) * k, 0.0)
            x5 = _sim_hyro_cuenta(p5, np.minimum(lo5, p5), caminos, 730, 10,
                                  pl["obj1"], pl["obj2"], pl["dia"], pl["total"], pl["min_dias"],
                                  pl["precio"], pl["devuelve"], pl["tope_dia"], plano,
                                  pl["r_min"], pl["r_max"], pl["reparto"], pl["saldo"], 11)
            # Zero control f=0.0
            p0 = (p_desc - 1.0 * mu) * k
            lo0 = np.minimum((lo_clean - 1.0 * mu) * k, 0.0)
            x0 = _sim_hyro_cuenta(p0, np.minimum(lo0, p0), caminos, 730, 10,
                                  pl["obj1"], pl["obj2"], pl["dia"], pl["total"], pl["min_dias"],
                                  pl["precio"], pl["devuelve"], pl["tope_dia"], plano,
                                  pl["r_min"], pl["r_max"], pl["reparto"], pl["saldo"], 11)
            c5 = x5[:, 5] > 0
            c0 = x0[:, 5] > 0
            n12_5 = float(x5[:, 0].mean())
            n12_0 = float(x0[:, 0].mean())
            pr12_5 = float((c5 & (x5[:, 5] <= 365)).mean())
            pr12_0 = float((c0 & (x0[:, 5] <= 365)).mean())
            med_m5 = round(float(np.median(x5[c5, 5]) / 30.4), 1) if c5.any() else None
            entry = {
                "vol_pct": int(round(v * 100)),
                "scale_k": round(k, 3),
                "neto12_f05": round(n12_5, 1),
                "neto24_f05": round(float(x5[:, 1].mean()), 1),
                "p_retiro12_f05": round(pr12_5, 3),
                "p_pos24_f05": round(float((x5[:, 1] > 0).mean()), 3),
                "evals24_f05": round(float(x5[:, 2].mean()), 2),
                "retiros24_f05": round(float(x5[:, 4].mean()), 2),
                "meses_1er_ret_f05": med_m5,
                "neto12_f00": round(n12_0, 1),
                "neto24_f00": round(float(x0[:, 1].mean()), 1),
                "p_retiro12_f00": round(pr12_0, 3),
                "edge_neto12": round(n12_5 - n12_0, 1),
                "edge_p12": round(pr12_5 - pr12_0, 3),
                "apta_f05": bool(pr12_5 >= 0.50 and n12_5 > max(0.0, n12_0)),
            }
            if n12_5 > best_net12:
                best_net12 = n12_5
                best_key = f"vol{int(round(v * 100))}"
                best_entry = entry
        # Also run raw f=1.0 at the best vol
        if best_entry is not None:
            k = best_entry["vol_pct"] / 100.0 / sd
            plano = 0.0020 * k * max(avg_gross, 0.5)
            p1 = p_desc * k
            lo1 = np.minimum(lo_clean * k, 0.0)
            x1 = _sim_hyro_cuenta(p1, np.minimum(lo1, p1), caminos, 730, 10,
                                  pl["obj1"], pl["obj2"], pl["dia"], pl["total"], pl["min_dias"],
                                  pl["precio"], pl["devuelve"], pl["tope_dia"], plano,
                                  pl["r_min"], pl["r_max"], pl["reparto"], pl["saldo"], 11)
            c1 = x1[:, 5] > 0
            best_entry["neto12_f10"] = round(float(x1[:, 0].mean()), 1)
            best_entry["p_retiro12_f10"] = round(float((c1 & (x1[:, 5] <= 365)).mean()), 3)
            res[pname] = best_entry
    return res


# ---------------------------------------------------------------------------
# STATS & BH FDR HELPERS (STRICTLY ON DESC DAYS)
# ---------------------------------------------------------------------------
def compute_desc_metrics(pnl_d: np.ndarray, dates_d: pd.DatetimeIndex, years_d: np.ndarray,
                         months_d: np.ndarray) -> dict:
    """Computes Sharpe, t-stats, ex-2024, ex-top-3 months, MDD on strictly DESC daily series."""
    n = len(pnl_d)
    if n < 60:
        return {"sh": np.nan, "t_d": np.nan, "t_m": np.nan, "p1": 1.0, "sh_ex24": np.nan, "sh_extop3": np.nan,
                "ann_ret": np.nan, "ann_vol": np.nan, "mdd": np.nan, "pct_m_pos": np.nan}
    mu = float(np.mean(pnl_d))
    sd = float(np.std(pnl_d, ddof=1))
    if sd <= 1e-12:
        return {"sh": 0.0, "t_d": 0.0, "t_m": 0.0, "p1": 1.0, "sh_ex24": 0.0, "sh_extop3": 0.0,
                "ann_ret": 0.0, "ann_vol": 0.0, "mdd": 0.0, "pct_m_pos": 0.0}
    sh = math.sqrt(365.0) * mu / sd
    t_d = math.sqrt(n) * mu / sd
    # Monthly sums over DESC months
    s = pd.Series(pnl_d, index=dates_d)
    m_sums = s.groupby(months_d).sum().to_numpy()
    nm = len(m_sums)
    if nm >= 6 and np.std(m_sums, ddof=1) > 1e-12:
        t_m = math.sqrt(nm) * float(np.mean(m_sums)) / float(np.std(m_sums, ddof=1))
        p1 = float(1.0 - sp_stats.t.cdf(t_m, df=nm - 1))
    else:
        t_m = 0.0
        p1 = 1.0
    # Ex-2024 Sharpe
    m_ex24 = years_d != 2024
    if m_ex24.sum() >= 60 and np.std(pnl_d[m_ex24], ddof=1) > 1e-12:
        sh_ex24 = math.sqrt(365.0) * float(np.mean(pnl_d[m_ex24])) / float(np.std(pnl_d[m_ex24], ddof=1))
    else:
        sh_ex24 = np.nan
    # Ex-top-3 months Sharpe (daily series excluding top 3 DESC months by sum)
    if nm > 6:
        m_series = s.groupby(months_d).sum()
        top3 = set(m_series.nlargest(3).index)
        m_ext3 = np.array([m not in top3 for m in months_d], dtype=bool)
        if m_ext3.sum() >= 60 and np.std(pnl_d[m_ext3], ddof=1) > 1e-12:
            sh_extop3 = math.sqrt(365.0) * float(np.mean(pnl_d[m_ext3])) / float(np.std(pnl_d[m_ext3], ddof=1))
        else:
            sh_extop3 = np.nan
    else:
        sh_extop3 = np.nan
    eq = np.cumsum(pnl_d)
    peak = np.maximum.accumulate(np.concatenate(([0.0], eq)))[1:]
    mdd = float(np.min(eq - peak))
    return {
        "sh": round(sh, 3),
        "t_d": round(t_d, 2),
        "t_m": round(t_m, 2),
        "p1": round(p1, 5),
        "sh_ex24": round(float(sh_ex24), 3) if np.isfinite(sh_ex24) else None,
        "sh_extop3": round(float(sh_extop3), 3) if np.isfinite(sh_extop3) else None,
        "ann_ret": round(mu * 365.0 * 100.0, 2),
        "ann_vol": round(sd * math.sqrt(365.0) * 100.0, 2),
        "mdd": round(mdd * 100.0, 2),
        "pct_m_pos": round(float((m_sums > 0).mean()), 3) if nm > 0 else 0.0,
    }


def bh_fdr(pvals: np.ndarray, m_total: float | None = None) -> np.ndarray:
    """Benjamini-Hochberg adjusted q-values across m_total trials."""
    p = np.asarray(pvals, dtype=float)
    n = len(p)
    m = float(n) if m_total is None else float(m_total)
    order = np.argsort(p)
    ranked = p[order]
    q = np.empty(n, dtype=float)
    prev = 1.0
    for i in range(n - 1, -1, -1):
        val = ranked[i] * m / float(i + 1)
        prev = min(prev, val)
        q[i] = prev
    out = np.empty(n, dtype=float)
    out[order] = np.clip(q, 0.0, 1.0)
    return out


def effective_n_trials(daily_mat: np.ndarray) -> float:
    """Effective independent trials via eigenvalues of daily return correlation matrix (Meff)."""
    if daily_mat.shape[1] < 2:
        return float(daily_mat.shape[1])
    # Drop zero-variance columns
    stds = np.std(daily_mat, axis=0)
    ok = stds > 1e-10
    X = daily_mat[:, ok]
    if X.shape[1] < 2:
        return float(X.shape[1])
    C = np.corrcoef(X, rowvar=False)
    C = np.nan_to_num(C, nan=0.0)
    eigs = np.linalg.eigvalsh(C)
    eigs = np.clip(eigs, 0.0, None)
    # Nyholt / Galwey / Participation ratio: (sum eig)^2 / sum(eig^2)
    s1 = float(np.sum(eigs))
    s2 = float(np.sum(eigs * eigs))
    return round(s1 * s1 / max(s2, 1e-12), 2)


def zscore_cs(df: pd.DataFrame, mask: pd.DataFrame) -> np.ndarray:
    """Causal cross-sectional z-score winsorized [-3, 3] over eligible universe."""
    x = df.where(mask)
    mu = x.mean(axis=1)
    sd = x.std(axis=1).replace(0.0, np.nan)
    z = x.sub(mu, axis=0).div(sd, axis=0).clip(-3.0, 3.0)
    return z.to_numpy(dtype=np.float64)


# ---------------------------------------------------------------------------
# DATA LOADING (STRICTLY < 2026-10-01)
# ---------------------------------------------------------------------------
def load_kaggle_pit_4h():
    t0 = time.time()
    u = pd.read_csv(DATA_DIR / "UNIVERSO_PIT.csv")
    f4_list = sorted(DATA_DIR.glob("crypto_binance_pit_4h__*_4h.parquet"))
    print(f"Found {len(f4_list)} 4H parquets in {DATA_DIR}", flush=True)

    c_d, qv_d, cnt_d, tqv_d = {}, {}, {}, {}
    for fp in f4_list:
        sym = fp.name.replace("crypto_binance_pit_4h__", "").replace("_4h.parquet", "")
        if sym in TRADFI_EXCLUDE or not sym.isascii():
            continue
        df = pd.read_parquet(fp, columns=["close", "qvol", "count", "taker_qvol"])
        if not isinstance(df.index, pd.DatetimeIndex):
            df.index = pd.to_datetime(df.index)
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
    C = C[C.index < pd.Timestamp("2026-10-01")]
    assert int(C.index.max().strftime("%Y%m%d")) < HOLDOUT_PRIMERA_SESION, "LEAKAGE GUARD TRIGGERED"
    QV = pd.DataFrame(qv_d).reindex(C.index)
    CNT = pd.DataFrame(cnt_d).reindex(C.index)
    TQV = pd.DataFrame(tqv_d).reindex(C.index)

    # Daily funding -> 1) bar PnL funding (F_bar = F_1d / 6), 2) strictly lagged 1d funding for causal signal
    days_4h = C.index.normalize()
    f_bar_cols, f_lag_cols = {}, {}
    for sym in C.columns:
        fp1 = DATA_DIR / f"crypto_binance_pit_1d__{sym}_1d_funding.parquet"
        if fp1.exists():
            d1 = pd.read_parquet(fp1, columns=["funding"])
            if not isinstance(d1.index, pd.DatetimeIndex):
                d1.index = pd.to_datetime(d1.index)
            if d1.index.tz is not None:
                d1.index = d1.index.tz_localize(None)
            d1 = d1[d1.index < pd.Timestamp("2026-10-01")]
            s_day = d1["funding"].groupby(d1.index.normalize()).last().sort_index()
            f_bar_cols[sym] = s_day.reindex(days_4h).fillna(0.0).to_numpy() / 6.0
            # Strictly causal signal: yesterday's daily funding only!
            f_lag_cols[sym] = s_day.shift(1).reindex(days_4h).to_numpy()

    F_bar = pd.DataFrame(f_bar_cols, index=C.index).reindex(columns=C.columns, fill_value=0.0)
    F_lag = pd.DataFrame(f_lag_cols, index=C.index).reindex(columns=C.columns)

    # Safe returns (no look-ahead, detect delistings / large gaps)
    # Gap > 18 bars (3d) or missing close -> R_valid = 0
    C_prev = C.shift(1)
    R_raw = C / C_prev - 1.0
    R_valid = C.notna() & C_prev.notna() & (R_raw.abs() <= 1.5)
    R_clean = R_raw.where(R_valid, 0.0).clip(-0.95, 1.5)

    bpd_ann = math.sqrt(365.0 * 6.0)
    vol360 = R_clean.rolling(360, min_periods=120).std() * bpd_ann
    vol180 = R_clean.rolling(180, min_periods=60).std() * bpd_ann
    inv_vol = (1.0 / vol180.clip(lower=0.15)).replace([np.inf, -np.inf], np.nan)

    # PIT monthly top-25 eligibility with volume hysteresis (exact EdgeLab logic)
    mkey = C.index.to_period("M").astype(str)
    top_map = {m: set(g["simbolo"]) for m, g in u.groupby("mes")}
    pit_m = np.zeros(C.shape, dtype=bool)
    col_pos = {c: i for i, c in enumerate(C.columns)}
    for i, m in enumerate(mkey):
        syms_m = top_map.get(m)
        if syms_m:
            for s in syms_m:
                j = col_pos.get(s)
                if j is not None:
                    pit_m[i, j] = True

    rk_vol = QV.rolling(180, min_periods=60).mean().rank(axis=1, ascending=False, method="first").to_numpy()
    cand = pit_m & (vol360.to_numpy() >= 0.25) & C.notna().to_numpy()
    E_pit = np.zeros(C.shape, dtype=bool)
    prev = np.zeros(C.shape[1], dtype=bool)
    for i in range(C.shape[0]):
        rc = cand[i]
        rr = rk_vol[i]
        cur = (rc & (rr <= 20)) | (prev & rc & (rr <= 25))
        E_pit[i] = cur
        prev = cur

    # Bybit eligible universe (causal >=180d listed, >=2d before delist, 30d median daily QV >= $50M)
    byb_mask = np.zeros(C.shape, dtype=bool)
    idx_ns = C.index.to_numpy()
    for j, sym in enumerate(C.columns):
        info = BYBIT_PRE_CUTOFF.get(sym)
        if not info:
            continue
        alta, baja = info
        t_start = np.datetime64(pd.Timestamp(alta) + pd.Timedelta(days=180))
        ok = idx_ns >= t_start
        if baja:
            t_end = np.datetime64(pd.Timestamp(baja) - pd.Timedelta(days=2))
            ok = ok & (idx_ns < t_end)
        byb_mask[:, j] = ok
    med_qv_day = (QV.rolling(180, min_periods=90).median() * 6.0).to_numpy()
    E_byb = E_pit & byb_mask & (med_qv_day >= 5e7)

    print(f"Loaded {C.shape[1]} coins x {C.shape[0]} 4H bars in {time.time()-t0:.1f}s | "
          f"median PIT elig={np.median(E_pit.sum(axis=1)):.0f}, Bybit22+ elig={np.median(E_byb[C.index >= '2022-01-01'].sum(axis=1)):.0f}",
          flush=True)

    return {
        "C": C, "QV": QV, "CNT": CNT, "TQV": TQV,
        "F_bar": F_bar, "F_lag": F_lag,
        "R_clean": R_clean, "R_valid": R_valid,
        "inv_vol": inv_vol,
        "E_pit": pd.DataFrame(E_pit, index=C.index, columns=C.columns),
        "E_byb": pd.DataFrame(E_byb, index=C.index, columns=C.columns),
    }


def compute_feature_bank(pan: dict) -> dict[str, dict[str, np.ndarray]]:
    """Precomputes causal 4H feature bank (CM4, XSMOM, OFI, SIGNED_VOL, FUNDING, COMBOS) for PIT & BYBIT."""
    C, QV, CNT, TQV, F_lag = pan["C"], pan["QV"], pan["CNT"], pan["TQV"], pan["F_lag"]
    R_c = pan["R_clean"]

    qv_pos = QV.clip(lower=1e-6)
    cnt_pos = CNT.clip(lower=1.0)
    vol90 = R_c.rolling(90, min_periods=45).std().clip(lower=0.002)
    cnt_long = cnt_pos.rolling(180, min_periods=60).mean().clip(lower=1.0)
    qv_long = qv_pos.rolling(180, min_periods=60).mean().clip(lower=1.0)

    ofi = ((2.0 * TQV - QV) / qv_pos).clip(-1.0, 1.0)
    sv_raw = ofi * np.log1p((qv_pos / qv_long).clip(lower=0.0))

    raw = {}
    for L in (6, 12, 24, 42, 84):
        mp = max(3, L // 2)
        eff = (C - C.shift(L)) / C.diff().abs().rolling(L, min_periods=mp).sum().clip(lower=1e-9)
        cnt_r = np.log1p((cnt_pos.rolling(L, min_periods=mp).mean() / cnt_long).clip(lower=0.0))
        cm4 = eff * cnt_r
        xsm = C.pct_change(L, fill_method=None).clip(-0.95, 3.0) / vol90
        xsm_cnt = xsm * cnt_r
        xsm_skip = (C.shift(2) / C.shift(L) - 1.0).clip(-0.95, 3.0) / vol90 if L >= 12 else xsm
        ofi_z = ofi.rolling(L, min_periods=mp).mean() / ofi.rolling(L, min_periods=mp).std().clip(lower=1e-4)
        sv = sv_raw.rolling(L, min_periods=mp).mean()
        raw[f"CM4_{L}"] = cm4
        raw[f"XSM_{L}"] = xsm
        raw[f"XSM_CNT_{L}"] = xsm_cnt
        raw[f"XSM_SKIP_{L}"] = xsm_skip
        raw[f"OFI_Z_{L}"] = ofi_z
        raw[f"SV_{L}"] = sv

    # OFI acceleration & 1D-equivalent slow signals (14d=84b, 21d=126b)
    raw["OFI_ACCEL"] = ofi.rolling(12, min_periods=6).mean() - ofi.rolling(48, min_periods=24).mean()
    raw["FUND_NEG"] = -F_lag  # carry tilt (positive = favorable carry / avoid crowded longs)
    raw["FUND_POS"] = F_lag   # crowding momentum control
    raw["FUND_SHOCK"] = -(F_lag - F_lag.rolling(42, min_periods=18).mean())  # funding mean-reversion / squeeze relief

    # Build z-scored arrays per universe
    bank = {}
    for uname, E_df in (("PIT", pan["E_pit"]), ("BYB", pan["E_byb"])):
        zb = {}
        for k, df in raw.items():
            zb[k] = zscore_cs(df, E_df)
        # Composite multi-factor scores at each horizon L
        for L in (6, 12, 24, 42, 84):
            zb[f"COMBO_CX_{L}"] = 0.50 * zb[f"CM4_{L}"] + 0.50 * zb[f"XSM_CNT_{L}"]
            zb[f"COMBO_TRIPLE_{L}"] = 0.35 * zb[f"CM4_{L}"] + 0.35 * zb[f"XSM_CNT_{L}"] + 0.30 * zb[f"OFI_Z_{L}"]
            zb[f"COMBO_QUAD_{L}"] = 0.30 * zb[f"CM4_{L}"] + 0.30 * zb[f"XSM_CNT_{L}"] + 0.20 * zb[f"OFI_Z_{L}"] + 0.20 * zb[f"SV_{L}"]
            zb[f"COMBO_FCARRY_{L}"] = zb[f"COMBO_TRIPLE_{L}"] + 0.25 * np.nan_to_num(zb["FUND_NEG"], nan=0.0)
            zb[f"COMBO_FSHOCK_{L}"] = zb[f"COMBO_TRIPLE_{L}"] + 0.25 * np.nan_to_num(zb["FUND_SHOCK"], nan=0.0)
            zb[f"COMBO_FMOM_{L}"] = zb[f"COMBO_TRIPLE_{L}"] + 0.25 * np.nan_to_num(zb["FUND_POS"], nan=0.0)
            # Anti-squeeze version: penalize deeply negative funding (squeeze risk) ONLY on bottom half
            f_z = np.nan_to_num(zb["FUND_POS"], nan=0.0)
            anti_sq = np.where(f_z < -1.2, 1.5, 0.0)  # pushes extreme negative funding OUT of short bucket
            zb[f"COMBO_ANTISQ_{L}"] = zb[f"COMBO_TRIPLE_{L}"] + anti_sq
        # Multi-horizon blends
        zb["COMBO_FS_12_42"] = 0.50 * zb["COMBO_TRIPLE_12"] + 0.50 * zb["COMBO_TRIPLE_42"]
        zb["COMBO_FS_24_84"] = 0.50 * zb["COMBO_TRIPLE_24"] + 0.50 * zb["COMBO_TRIPLE_84"]
        zb["COMBO_QUAD_FS"] = 0.50 * zb["COMBO_QUAD_24"] + 0.50 * zb["COMBO_QUAD_84"]
        zb["COMBO_CX_HIB"] = 0.50 * zb["COMBO_CX_42"] + 0.50 * zb["COMBO_CX_84"]
        zb["COMBO_ALL_HIB"] = 0.35 * zb["COMBO_CX_84"] + 0.35 * zb["COMBO_CX_42"] + 0.30 * (0.5 * zb["OFI_Z_42"] + 0.5 * zb["SV_24"])
        bank[uname] = zb
    return bank


def build_id44_regimes(pan: dict) -> dict[str, np.ndarray]:
    """Causal ID44 cross-sectional funding dispersion regimes across top-30 PIT coins."""
    F_lag = pan["F_lag"]
    E_pit = pan["E_pit"]
    f_elig = F_lag.where(E_pit)
    disp_std = f_elig.std(axis=1)
    disp_iqr = f_elig.quantile(0.75, axis=1) - f_elig.quantile(0.25, axis=1)

    # Causal rolling percentiles (60d = 360 bars, 90d = 540 bars)
    out = {}
    for name, s in (("STD", disp_std), ("IQR", disp_iqr)):
        for win in (360, 540):
            rk = s.rolling(win, min_periods=120).rank(pct=True).fillna(0.5).to_numpy()
            out[f"DISP_{name}_{win}_PCT"] = rk
    return out


def build_btc_eth_leg(pan: dict) -> dict[str, np.ndarray]:
    """Causal 4H directional BTC+ETH weight matrices for ID44 switch / overlay & standalone majors."""
    C, QV, CNT, TQV, F_lag = pan["C"], pan["QV"], pan["CNT"], pan["TQV"], pan["F_lag"]
    R_c = pan["R_clean"]
    T, N = C.shape
    cols = list(C.columns)
    i_btc = cols.index("BTCUSDT") if "BTCUSDT" in cols else -1
    i_eth = cols.index("ETHUSDT") if "ETHUSDT" in cols else -1
    out = {}
    if i_btc < 0 or i_eth < 0:
        return out

    qv_pos = QV.clip(lower=1e-6)
    ofi = ((2.0 * TQV - QV) / qv_pos).clip(-1.0, 1.0)
    bpd_ann = math.sqrt(365.0 * 6.0)

    for tag, L, mode in (
        ("MAJ_TREND_24", 24, "trend_long"),
        ("MAJ_TREND_42", 42, "trend_long"),
        ("MAJ_TREND_84", 84, "trend_long"),
        ("MAJ_LS_24", 24, "trend_ls"),
        ("MAJ_LS_42", 42, "trend_ls"),
        ("MAJ_OFI_24", 24, "trend_ofi_long"),
        ("MAJ_OFI_42", 42, "trend_ofi_long"),
        ("MAJ_OFI_LS_24", 24, "trend_ofi_ls"),
        ("MAJ_FUND_TREND_42", 42, "trend_fund_long"),
        ("MAJ_CM4_24", 24, "cm4_ls"),
        ("MAJ_CM4_42", 42, "cm4_ls"),
    ):
        W = np.zeros((T, N), dtype=np.float64)
        for idx_c in (i_btc, i_eth):
            sym = cols[idx_c]
            px = C[sym]
            ret_L = px.pct_change(L, fill_method=None)
            eff_L = (px - px.shift(L)) / px.diff().abs().rolling(L, min_periods=L // 2).sum().clip(lower=1e-9)
            ofi_m = ofi[sym].rolling(L, min_periods=L // 2).mean()
            f_m = F_lag[sym].fillna(0.0)
            vol = (R_c[sym].rolling(90, min_periods=45).std() * bpd_ann).clip(lower=0.20)
            # Volatility-normalized position (target ~0.25 ann vol per major -> 0.5x sum at ~50% vol)
            sz = (0.20 / vol).clip(0.10, 0.50).to_numpy()
            if mode == "trend_long":
                sig = np.where(ret_L > 0, 1.0, 0.0)
            elif mode == "trend_ls":
                sig = np.where(ret_L > 0, 1.0, np.where(ret_L < 0, -1.0, 0.0))
            elif mode == "trend_ofi_long":
                sig = np.where((ret_L > 0) & (ofi_m > 0), 1.0, 0.0)
            elif mode == "trend_ofi_ls":
                sig = np.where((ret_L > 0) & (ofi_m > 0), 1.0, np.where((ret_L < 0) & (ofi_m < 0), -1.0, 0.0))
            elif mode == "trend_fund_long":
                # Avoid extreme crowded positive funding (>5 bps/day)
                sig = np.where((ret_L > 0) & (f_m < 0.0005), 1.0, 0.0)
            elif mode == "cm4_ls":
                sig = np.where(eff_L > 0.15, 1.0, np.where(eff_L < -0.15, -1.0, 0.0))
            W[:, idx_c] = np.nan_to_num(sig * sz, nan=0.0)
        out[tag] = W
    return out


# ---------------------------------------------------------------------------
# MAIN SWEEP ORCHESTRATOR
# ---------------------------------------------------------------------------
def main():
    t_start = time.time()
    print(f"=== {FAMILIA} | HOLDOUT_PRIMERA_SESION={HOLDOUT_PRIMERA_SESION} | STRICTLY A5 DESC ONLY ===", flush=True)

    pan = load_kaggle_pit_4h()
    C = pan["C"]
    T, N = C.shape
    R_arr = pan["R_clean"].to_numpy(dtype=np.float64)
    Rv_arr = pan["R_valid"].to_numpy(dtype=np.int8)
    Fb_arr = pan["F_bar"].to_numpy(dtype=np.float64)
    iv_arr = pan["inv_vol"].to_numpy(dtype=np.float64)
    E_pit_arr = pan["E_pit"].to_numpy(dtype=np.bool_)
    E_byb_arr = pan["E_byb"].to_numpy(dtype=np.bool_)
    btc_col = list(C.columns).index("BTCUSDT") if "BTCUSDT" in C.columns else -1

    # Daily index mapping & STRICT A5 DESC MASK
    bar_days = C.index.normalize()
    uniq_days = pd.DatetimeIndex(sorted(bar_days.unique()))
    n_days = len(uniq_days)
    day_to_i = {d: i for i, d in enumerate(uniq_days)}
    bar_day_idx = np.array([day_to_i[d] for d in bar_days], dtype=np.int64)

    day_blocks = np.array([a5_bloque(int(d.strftime("%Y%m%d"))) for d in uniq_days])
    assert "TERMINAL" not in set(day_blocks), "TERMINAL leaked into uniq_days!"
    # Strictly DESC masks: PIT from 2021-01-01, BYB from 2022-01-01
    mask_desc_pit = (day_blocks == "DESC") & (uniq_days >= pd.Timestamp("2021-01-01"))
    mask_desc_byb = (day_blocks == "DESC") & (uniq_days >= pd.Timestamp("2022-01-01"))
    years_d = uniq_days.year.to_numpy()
    months_d = uniq_days.to_period("M").astype(str).to_numpy()
    print(f"DESC days: PIT (2021-2026) = {mask_desc_pit.sum()}, BYB (2022-2026) = {mask_desc_byb.sum()} | "
          f"REP/HOLDOUT/EMBARGO excluded={int((day_blocks != 'DESC').sum())}", flush=True)

    bank = compute_feature_bank(pan)
    regimes = build_id44_regimes(pan)
    maj_legs = build_btc_eth_leg(pan)

    # Active bar UTC hour masks for Family E
    hours = C.index.hour.to_numpy()
    ones_t = np.ones(T, dtype=np.float64)
    ones_mask = np.ones(T, dtype=np.int8)
    win_masks = {
        "ALL": ones_mask,
        "W_00_08": np.isin(hours, [0, 4]).astype(np.int8),
        "W_08_16": np.isin(hours, [8, 12]).astype(np.int8),
        "W_16_24": np.isin(hours, [16, 20]).astype(np.int8),
        "W_08_20": np.isin(hours, [8, 12, 16]).astype(np.int8),
        "W_12_24": np.isin(hours, [12, 16, 20]).astype(np.int8),
        "W_00_12": np.isin(hours, [0, 4, 8]).astype(np.int8),
        "POST_FUND_4H": np.isin(hours, [0, 8, 16]).astype(np.int8),
        "PRE_FUND_4H": np.isin(hours, [4, 12, 20]).astype(np.int8),
    }

    # Weight cache to avoid rebuilding identical base matrices
    w_cache: dict[tuple, np.ndarray] = {}

    def get_w_stag(uname, score_key, k_side, step_bars, n_tranches, max_short_w=0.125, long_share=0.50, beta_neut=False):
        key = ("S", uname, score_key, k_side, step_bars, n_tranches, max_short_w, long_share, beta_neut)
        if key not in w_cache:
            elig = E_pit_arr if uname == "PIT" else E_byb_arr
            sc = bank[uname][score_key]
            W = _build_weights_staggered(sc, elig, iv_arr, k_side, step_bars, 0, n_tranches, max_short_w, long_share)
            if beta_neut:
                W = _apply_beta_neutral(W, R_arr, btc_col, 42)
            w_cache[key] = W
        return w_cache[key]

    def get_w_db(uname, score_key, k_side, hold_rank, step_bars, max_short_w=0.125, long_share=0.50):
        key = ("D", uname, score_key, k_side, hold_rank, step_bars, max_short_w, long_share)
        if key not in w_cache:
            elig = E_pit_arr if uname == "PIT" else E_byb_arr
            sc = bank[uname][score_key]
            W = _build_weights_deadband(sc, elig, iv_arr, k_side, hold_rank, step_bars, 0, max_short_w, long_share)
            w_cache[key] = W
        return w_cache[key]

    # Store all evaluated variants
    records = []
    daily_10_store = {}
    daily_20_store = {}
    min4h_10_store = {}
    w_meta_for_placebo = {}

    def eval_variant(cid: str, family: str, uname: str, W: np.ndarray,
                     vol_win=0, tv=0.0, min_g=0.35, max_g=1.50, dd_stop=0.0, stop_sc=0.0,
                     reg_scale=None, act_mask=None, placebo_info=None):
        rs = ones_t if reg_scale is None else reg_scale
        am = ones_mask if act_mask is None else act_mask
        pnl_g, to_d, m4_0, m4_10, m4_20, gr_d, dhits = _simulate_4h_to_daily(
            W, R_arr, Rv_arr, Fb_arr, bar_day_idx, n_days,
            vol_win, tv, min_g, max_g, dd_stop, stop_sc, rs, am
        )
        # Cost tiers: 0 / 10 / 20 / 40 bps RT -> 0 / 5 / 10 / 20 bps per unit |dw|
        p0 = pnl_g
        p10 = pnl_g - 0.0005 * to_d
        p20 = pnl_g - 0.0010 * to_d
        p40 = pnl_g - 0.0020 * to_d

        m_desc = mask_desc_pit if uname == "PIT" else mask_desc_byb
        d_idx = uniq_days[m_desc]
        y_m = years_d[m_desc]
        mo_m = months_d[m_desc]

        st0 = compute_desc_metrics(p0[m_desc], d_idx, y_m, mo_m)
        st10 = compute_desc_metrics(p10[m_desc], d_idx, y_m, mo_m)
        st20 = compute_desc_metrics(p20[m_desc], d_idx, y_m, mo_m)
        st40 = compute_desc_metrics(p40[m_desc], d_idx, y_m, mo_m)

        # Also evaluate PIT variants strictly on 2022+ DESC for apples-to-apples Bybit comparison
        st10_22 = compute_desc_metrics(p10[mask_desc_byb], uniq_days[mask_desc_byb], years_d[mask_desc_byb], months_d[mask_desc_byb])

        to_day_m = float(np.mean(to_d[m_desc]))
        avg_gr = float(np.mean(gr_d[m_desc]))
        worst_c10 = float(np.min(p10[m_desc]))
        worst_4h10 = float(np.min(m4_10[m_desc]))
        sd_d10 = float(np.std(p10[m_desc], ddof=1))
        tail_ratio = round(abs(worst_4h10) / sd_d10, 2) if sd_d10 > 1e-9 else None

        rec = {
            "id": cid,
            "family": family,
            "universe": uname,
            "n_desc_days": int(m_desc.sum()),
            "sh_0": st0["sh"],
            "sh_10": st10["sh"],
            "sh_20": st20["sh"],
            "sh_40": st40["sh"],
            "sh_10_2022p": st10_22["sh"],
            "t_d_10": st10["t_d"],
            "t_m_10": st10["t_m"],
            "p1_10": st10["p1"],
            "p1_20": st20["p1"],
            "sh_ex24_10": st10["sh_ex24"],
            "sh_ex24_20": st20["sh_ex24"],
            "sh_extop3_10": st10["sh_extop3"],
            "sh_extop3_20": st20["sh_extop3"],
            "ann_ret_10": st10["ann_ret"],
            "ann_vol_10": st10["ann_vol"],
            "mdd_10": st10["mdd"],
            "pct_m_pos_10": st10["pct_m_pos"],
            "worst_day_10_pct": round(worst_c10 * 100.0, 2),
            "worst_4h_10_pct": round(worst_4h10 * 100.0, 2),
            "tail_4h_sigma": tail_ratio,
            "to_day": round(to_day_m, 4),
            "to_month": round(to_day_m * 30.4, 2),
            "avg_gross": round(avg_gr, 3),
            "delist_hits": int(dhits),
        }
        records.append(rec)
        daily_10_store[cid] = p10[mask_desc_byb]  # common 2022+ DESC alignment for Neff
        daily_20_store[cid] = p20[m_desc]
        min4h_10_store[cid] = (p10[m_desc], m4_10[m_desc], avg_gr, p20[m_desc], m4_20[m_desc])
        if placebo_info is not None:
            w_meta_for_placebo[cid] = placebo_info

    # -----------------------------------------------------------------------
    # FAMILY A: Horizon & Rebalance Cadence Grid (~96 combos)
    # -----------------------------------------------------------------------
    print("Running Family A (Horizon & Cadence)...", flush=True)
    # 8 signals x 3 horizons x 2 cadences on PIT, plus top signals on BYB
    sig_bases_A = ["CM4", "XSM_CNT", "OFI_Z", "SV", "COMBO_CX", "COMBO_TRIPLE", "COMBO_QUAD", "COMBO_FCARRY", "COMBO_ANTISQ"]
    cadences_A = [
        ("4H_S1", 1, 1),
        ("4H_S6", 1, 6),
        ("4H_S12", 1, 12),
        ("8H_S1", 2, 1),
        ("8H_S6", 2, 6),
        ("12H_S4", 3, 4),
        ("24H_S3", 6, 3),
    ]
    for uname in ("PIT", "BYB"):
        sigs = sig_bases_A if uname == "PIT" else ["CM4", "XSM_CNT", "OFI_Z", "COMBO_CX", "COMBO_TRIPLE", "COMBO_QUAD", "COMBO_FCARRY", "COMBO_ANTISQ"]
        for sb in sigs:
            horizons = (12, 24, 42) if sb in ("COMBO_TRIPLE", "COMBO_QUAD", "COMBO_FCARRY", "COMBO_CX") else (24, 42)
            for L in horizons:
                sk = f"{sb}_{L}"
                cads = cadences_A if (uname == "PIT" and sb in ("COMBO_TRIPLE", "COMBO_CX") and L == 42) else [("4H_S12", 1, 12), ("8H_S6", 2, 6)]
                if L == 12:
                    cads = [("4H_S6", 1, 6), ("8H_S3", 2, 3)]
                for cname, step, ntr in cads:
                    W = get_w_stag(uname, sk, 4, step, ntr)
                    cid = f"A_{uname}_{sk}_{cname}"
                    eval_variant(cid, "A_HORIZON_CADENCE", uname, W,
                                 placebo_info=("STAG", uname, sk, 4, step, ntr, 0.125, 0.50, False, 0, 0.0, 0.0, 0.0))

    # Multi-horizon blends in Family A
    for uname in ("PIT", "BYB"):
        for sk in ("COMBO_FS_12_42", "COMBO_FS_24_84", "COMBO_QUAD_FS", "COMBO_ALL_HIB", "COMBO_FMOM_42", "COMBO_FSHOCK_42"):
            for cname, step, ntr in (("4H_S12", 1, 12), ("8H_S6", 2, 6), ("12H_S4", 3, 4)):
                W = get_w_stag(uname, sk, 4, step, ntr)
                cid = f"A_{uname}_{sk}_{cname}"
                eval_variant(cid, "A_HORIZON_CADENCE", uname, W,
                             placebo_info=("STAG", uname, sk, 4, step, ntr, 0.125, 0.50, False, 0, 0.0, 0.0, 0.0))

    # -----------------------------------------------------------------------
    # FAMILY B: Rank-Hysteresis Deadband & Portfolio Width (~48 combos)
    # -----------------------------------------------------------------------
    print("Running Family B (Rank-Hysteresis Deadband)...", flush=True)
    for uname in ("PIT", "BYB"):
        for sk in ("COMBO_TRIPLE_24", "COMBO_TRIPLE_42", "COMBO_QUAD_42", "COMBO_FCARRY_42", "COMBO_ALL_HIB", "OFI_Z_42"):
            for k_side, hold_r in ((4, 8), (4, 10), (5, 10), (6, 12)):
                for cname, step in (("4H", 1), ("8H", 2)):
                    if sk in ("COMBO_TRIPLE_24", "OFI_Z_42") and (k_side, hold_r) not in ((4, 10), (6, 12)):
                        continue
                    W = get_w_db(uname, sk, k_side, hold_r, step)
                    cid = f"B_{uname}_{sk}_K{k_side}H{hold_r}_{cname}"
                    eval_variant(cid, "B_RANK_DEADBAND", uname, W,
                                 placebo_info=("DB", uname, sk, k_side, hold_r, step, 0.125, 0.50))

    # -----------------------------------------------------------------------
    # FAMILY C: Intraday Tail-Compression & Hyro Risk Controls (~60 combos)
    # -----------------------------------------------------------------------
    print("Running Family C (Tail Compression & Risk Controls)...", flush=True)
    core_C = [
        ("COMBO_CX_42", 1, 12),
        ("COMBO_TRIPLE_42", 1, 12),
        ("COMBO_TRIPLE_42", 2, 6),
        ("COMBO_QUAD_42", 2, 6),
        ("COMBO_FCARRY_42", 2, 6),
        ("COMBO_ALL_HIB", 2, 6),
    ]
    for uname in ("PIT", "BYB"):
        for sk, step, ntr in core_C:
            W_base = get_w_stag(uname, sk, 4, step, ntr)
            tag = f"{sk}_{'4H' if step==1 else '8H'}"
            # 1) Dynamic 4H realized-vol targeting
            for vw, tv in ((18, 0.25), (30, 0.25), (30, 0.35), (42, 0.30)):
                if sk in ("COMBO_CX_42", "COMBO_QUAD_42") and (vw, tv) not in ((30, 0.25), (30, 0.35)):
                    continue
                eval_variant(f"C_{uname}_{tag}_VT{vw}_{int(tv*100)}", "C_RISK_TAIL", uname, W_base,
                             vol_win=vw, tv=tv, min_g=0.35, max_g=1.60,
                             placebo_info=("STAG", uname, sk, 4, step, ntr, 0.125, 0.50, False, vw, tv, 0.0, 0.0))
            # 2) Intraday UTC daily DD kill-switch + Vol-Targeting
            for dd_st, sc_st in ((-0.015, 0.0), (-0.020, 0.0), (-0.025, 0.25)):
                if sk not in ("COMBO_TRIPLE_42", "COMBO_FCARRY_42", "COMBO_ALL_HIB"):
                    continue
                eval_variant(f"C_{uname}_{tag}_VT30_DD{int(abs(dd_st)*1000)}", "C_RISK_TAIL", uname, W_base,
                             vol_win=30, tv=0.30, min_g=0.35, max_g=1.50, dd_stop=dd_st, stop_sc=sc_st,
                             placebo_info=("STAG", uname, sk, 4, step, ntr, 0.125, 0.50, False, 30, 0.30, dd_st, sc_st))
            # 3) Beta-to-BTC Neutralization
            if sk in ("COMBO_TRIPLE_42", "COMBO_FCARRY_42", "COMBO_ALL_HIB") and step == 2:
                W_bn = get_w_stag(uname, sk, 4, step, ntr, beta_neut=True)
                eval_variant(f"C_{uname}_{tag}_BETANEUT", "C_RISK_TAIL", uname, W_bn,
                             placebo_info=("STAG", uname, sk, 4, step, ntr, 0.125, 0.50, True, 0, 0.0, 0.0, 0.0))
                eval_variant(f"C_{uname}_{tag}_BETANEUT_VT30", "C_RISK_TAIL", uname, W_bn,
                             vol_win=30, tv=0.30, min_g=0.35, max_g=1.50,
                             placebo_info=("STAG", uname, sk, 4, step, ntr, 0.125, 0.50, True, 30, 0.30, 0.0, 0.0))
            # 4) Asymmetric Long/Short + Tight Short Cap (0.08 max per short)
            if sk in ("COMBO_TRIPLE_42", "COMBO_FCARRY_42") and step == 2:
                W_as = get_w_stag(uname, sk, 4, step, ntr, max_short_w=0.08, long_share=0.55)
                eval_variant(f"C_{uname}_{tag}_ASYM55_SCAP8", "C_RISK_TAIL", uname, W_as,
                             vol_win=30, tv=0.30, min_g=0.35, max_g=1.50)

    # -----------------------------------------------------------------------
    # FAMILY D: ID44 Funding-Dispersion Regime Switching & Scaling (~48 combos)
    # -----------------------------------------------------------------------
    print("Running Family D (ID44 Funding Dispersion Regimes)...", flush=True)
    for uname in ("PIT", "BYB"):
        W_xs_t = get_w_stag(uname, "COMBO_TRIPLE_42", 4, 2, 6)
        W_xs_f = get_w_stag(uname, "COMBO_FCARRY_42", 4, 2, 6)
        W_xs_h = get_w_stag(uname, "COMBO_ALL_HIB", 4, 2, 6)
        for dkey in ("DISP_STD_360_PCT", "DISP_IQR_360_PCT", "DISP_STD_540_PCT"):
            pct = regimes[dkey]
            # D1: Gross scaling of pure XS by dispersion (High disp -> 1.35x, Low -> 0.65x) + INVERTED control
            for thr in (0.40, 0.50, 0.60):
                sc_hi = np.where(pct >= thr, 1.35, 0.65)
                eval_variant(f"D1_{uname}_TRIPLE_{dkey}_T{int(thr*100)}", "D_ID44_FUND_DISP", uname, W_xs_t,
                             vol_win=30, tv=0.30, min_g=0.40, max_g=1.50, reg_scale=sc_hi)
                if dkey == "DISP_STD_360_PCT" and thr == 0.50:
                    sc_inv = np.where(pct < thr, 1.35, 0.65)
                    eval_variant(f"D1_{uname}_TRIPLE_{dkey}_T50_INVERTED", "D_ID44_FUND_DISP", uname, W_xs_t,
                                 vol_win=30, tv=0.30, min_g=0.40, max_g=1.50, reg_scale=sc_inv)
            # D2: ID44 Switch (High disp -> XS, Low disp -> Majors Trend/OFI) + INVERTED control
            if dkey in ("DISP_STD_360_PCT", "DISP_IQR_360_PCT") and maj_legs:
                for mtag in ("MAJ_TREND_42", "MAJ_OFI_42", "MAJ_FUND_TREND_42"):
                    W_m = maj_legs[mtag]
                    hi = (pct >= 0.50)[:, None]
                    W_sw = np.where(hi, W_xs_h, W_m)
                    eval_variant(f"D2_{uname}_SW_HIB_{mtag}_{dkey}", "D_ID44_FUND_DISP", uname, W_sw,
                                 vol_win=30, tv=0.30, min_g=0.40, max_g=1.50)
                    # D3: Blend Overlay (always >=70% XS, +30% Majors in low disp)
                    W_bl = np.where(hi, W_xs_h, 0.70 * W_xs_h + 0.30 * W_m)
                    eval_variant(f"D3_{uname}_BL_HIB_{mtag}_{dkey}", "D_ID44_FUND_DISP", uname, W_bl,
                                 vol_win=30, tv=0.30, min_g=0.40, max_g=1.50)
                    if mtag == "MAJ_OFI_42" and dkey == "DISP_STD_360_PCT":
                        W_sw_inv = np.where(~hi, W_xs_h, W_m)
                        eval_variant(f"D2_{uname}_SW_HIB_{mtag}_{dkey}_INVERTED", "D_ID44_FUND_DISP", uname, W_sw_inv,
                                     vol_win=30, tv=0.30, min_g=0.40, max_g=1.50)
                # Also FCARRY + MAJ_OFI_42 blend
                hi = (pct >= 0.50)[:, None]
                W_bl_f = np.where(hi, W_xs_f, 0.70 * W_xs_f + 0.30 * maj_legs["MAJ_OFI_42"])
                eval_variant(f"D3_{uname}_BL_FCARRY_MAJOFI_{dkey}", "D_ID44_FUND_DISP", uname, W_bl_f,
                             vol_win=30, tv=0.30, min_g=0.40, max_g=1.50)

    # -----------------------------------------------------------------------
    # FAMILY E: Session-Specific & Funding-Window Flat-Intraday (~36 combos)
    # -----------------------------------------------------------------------
    print("Running Family E (Session & 8H Funding Windows)...", flush=True)
    for uname in ("PIT", "BYB"):
        for sk in ("COMBO_TRIPLE_42", "COMBO_FCARRY_42", "OFI_Z_24"):
            W = get_w_stag(uname, sk, 4, 2, 6)
            for wname in ("W_00_08", "W_08_16", "W_16_24", "W_08_20", "W_12_24", "POST_FUND_4H", "PRE_FUND_4H"):
                if sk == "OFI_Z_24" and wname not in ("W_08_16", "W_16_24", "POST_FUND_4H", "PRE_FUND_4H"):
                    continue
                if uname == "BYB" and sk == "OFI_Z_24":
                    continue
                eval_variant(f"E_{uname}_{sk}_{wname}", "E_SESSION_WINDOWS", uname, W,
                             act_mask=win_masks[wname])

    # -----------------------------------------------------------------------
    # FAMILY F: Multi-Timeframe Hybrids (1D-equiv + 4H/8H + OFI + Risk, ~36 combos)
    # -----------------------------------------------------------------------
    print("Running Family F (Multi-Timeframe Hybrids)...", flush=True)
    for uname in ("PIT", "BYB"):
        W_1d_cx = get_w_stag(uname, "COMBO_CX_84", 4, 6, 5)          # 14d CM4+XSMOM, daily rebalance S5
        W_1d_ofi = get_w_stag(uname, "OFI_Z_84", 4, 6, 5)           # 14d OFI, daily rebalance S5
        W_4h_cx = get_w_stag(uname, "COMBO_CX_42", 4, 1, 12)        # 7d CM4+XSMOM, 4H rebalance S12
        W_4h_ofi = get_w_stag(uname, "OFI_Z_42", 4, 2, 6)           # 7d OFI, 8H rebalance S6
        W_4h_sv = get_w_stag(uname, "SV_24", 4, 2, 6)               # 4d SignedVol, 8H rebalance S6
        W_8h_fc = get_w_stag(uname, "COMBO_FCARRY_42", 4, 2, 6)     # 7d Triple+FundCarry, 8H S6
        W_8h_db = get_w_db(uname, "COMBO_TRIPLE_42", 4, 10, 2)      # 7d Triple, 8H Deadband

        hybrids = [
            ("HIB_ORIG_50_50", 0.50 * W_1d_cx + 0.50 * W_4h_cx),
            ("HIB_TRIPLE_EQ", (W_1d_cx + W_4h_cx + W_4h_ofi) / 3.0),
            ("HIB_QUAD_EQ", 0.30 * W_1d_cx + 0.30 * W_4h_cx + 0.20 * W_4h_ofi + 0.20 * W_4h_sv),
            ("HIB_1D_OFI_8H_FC", 0.35 * W_1d_cx + 0.20 * W_1d_ofi + 0.45 * W_8h_fc),
            ("HIB_1D_8H_DB", 0.40 * W_1d_cx + 0.60 * W_8h_db),
            ("HIB_FAST_OFI_FC", 0.50 * W_8h_fc + 0.50 * W_4h_sv),
        ]
        for hname, Wh in hybrids:
            eval_variant(f"F_{uname}_{hname}_RAW", "F_MTF_HYBRID", uname, Wh)
            eval_variant(f"F_{uname}_{hname}_VT30", "F_MTF_HYBRID", uname, Wh,
                         vol_win=30, tv=0.30, min_g=0.35, max_g=1.60)
            eval_variant(f"F_{uname}_{hname}_VT30_DD20", "F_MTF_HYBRID", uname, Wh,
                         vol_win=30, tv=0.30, min_g=0.35, max_g=1.60, dd_stop=-0.020, stop_sc=0.0)

    # -----------------------------------------------------------------------
    # FAMILY G: Standalone BTC/ETH Directional Majors (~22 combos)
    # -----------------------------------------------------------------------
    print("Running Family G (BTC/ETH Majors)...", flush=True)
    for mtag, Wm in maj_legs.items():
        eval_variant(f"G_BYB_{mtag}_RAW", "G_MAJORS_BTC_ETH", "BYB", Wm)
        eval_variant(f"G_BYB_{mtag}_DD20", "G_MAJORS_BTC_ETH", "BYB", Wm, dd_stop=-0.020, stop_sc=0.0)

    n_trials = len(records)
    print(f"\nTotal structured trials evaluated: {n_trials} in {time.time()-t_start:.1f}s", flush=True)

    # -----------------------------------------------------------------------
    # BH FDR OVER ALL N_TRIALS AND N_EFF
    # -----------------------------------------------------------------------
    p10_all = np.array([r["p1_10"] for r in records], dtype=float)
    p20_all = np.array([r["p1_20"] for r in records], dtype=float)
    dmat = np.column_stack([daily_10_store[r["id"]] for r in records])
    n_eff = effective_n_trials(dmat)
    q10_all = bh_fdr(p10_all, m_total=n_trials)
    q20_all = bh_fdr(p20_all, m_total=n_trials)
    q10_neff = bh_fdr(p10_all, m_total=n_eff)

    for i, r in enumerate(records):
        r["q_bh_all_10"] = round(float(q10_all[i]), 5)
        r["q_bh_all_20"] = round(float(q20_all[i]), 5)
        r["q_bh_neff_10"] = round(float(q10_neff[i]), 5)

    # -----------------------------------------------------------------------
    # HYROTRADER SIMULATION ON TOP 70 CANDIDATES + BASELINES (10 bps & 20 bps)
    # -----------------------------------------------------------------------
    print("Running HyroTrader Monte Carlo (4,000 paths, f=0.5 vs f=0.0) on top candidates + baselines...", flush=True)
    # Pick top 40 BYB + top 20 PIT by sh_10, plus key baselines
    byb_recs = sorted([r for r in records if r["universe"] == "BYB"], key=lambda x: x["sh_10"], reverse=True)
    pit_recs = sorted([r for r in records if r["universe"] == "PIT"], key=lambda x: x["sh_10"], reverse=True)
    must_ids = {
        "F_BYB_HIB_ORIG_50_50_RAW", "F_PIT_HIB_ORIG_50_50_RAW",
        "A_BYB_COMBO_CX_42_4H_S12", "A_BYB_COMBO_TRIPLE_42_8H_S6",
        "A_BYB_OFI_Z_42_8H_S6", "G_BYB_MAJ_TREND_42_RAW",
    }
    hyro_ids = list(dict.fromkeys(
        [r["id"] for r in byb_recs[:40]] + [r["id"] for r in pit_recs[:20]] + [x for x in must_ids if x in min4h_10_store]
    ))

    rec_map = {r["id"]: r for r in records}
    for cid in hyro_ids:
        p10_d, m4_10_d, avg_gr, p20_d, m4_20_d = min4h_10_store[cid]
        h10 = eval_hyro_suite(p10_d, m4_10_d, avg_gr, caminos=4000)
        h20 = eval_hyro_suite(p20_d, m4_20_d, avg_gr, caminos=4000)
        rec_map[cid]["hyro_10bps"] = h10
        rec_map[cid]["hyro_20bps"] = h20
        # Flat summary columns for CSV sorting
        u10 = h10.get("HYRO_UN_PASO", {})
        u20 = h20.get("HYRO_UN_PASO", {})
        rec_map[cid]["hyro10_p12_f05"] = u10.get("p_retiro12_f05")
        rec_map[cid]["hyro10_net12_f05"] = u10.get("neto12_f05")
        rec_map[cid]["hyro10_edge_net12"] = u10.get("edge_neto12")
        rec_map[cid]["hyro10_apta"] = u10.get("apta_f05")
        rec_map[cid]["hyro20_p12_f05"] = u20.get("p_retiro12_f05")
        rec_map[cid]["hyro20_net12_f05"] = u20.get("neto12_f05")
        rec_map[cid]["hyro20_edge_net12"] = u20.get("edge_neto12")
        rec_map[cid]["hyro20_apta"] = u20.get("apta_f05")

    # -----------------------------------------------------------------------
    # PLACEBO VALIDATION (100 CROSS-SECTIONAL PERMUTATIONS + INVERTED SIGNAL)
    # -----------------------------------------------------------------------
    print("Running 100x cross-sectional placebo + inverted signal on Top 15 candidates...", flush=True)
    rng = np.random.default_rng(20261221)
    top_placebo_cands = [r["id"] for r in byb_recs if r["id"] in w_meta_for_placebo][:10] + \
                        [r["id"] for r in pit_recs if r["id"] in w_meta_for_placebo][:5]
    top_placebo_cands = list(dict.fromkeys(top_placebo_cands))
    placebo_results = {}

    for cid in top_placebo_cands:
        info = w_meta_for_placebo[cid]
        obs_sh10 = rec_map[cid]["sh_10"]
        kind = info[0]
        uname = info[1]
        sk = info[2]
        elig = E_pit_arr if uname == "PIT" else E_byb_arr
        sc = bank[uname][sk]
        m_desc = mask_desc_pit if uname == "PIT" else mask_desc_byb

        # 1) Inverted signal (-score)
        if kind == "STAG":
            _, _, _, ks, stp, ntr, msw, ls, bn, vw, tv, dds, scs = info
            W_inv = _build_weights_staggered(-sc, elig, iv_arr, ks, stp, 0, ntr, msw, ls)
            if bn:
                W_inv = _apply_beta_neutral(W_inv, R_arr, btc_col, 42)
        else:
            _, _, _, ks, hr, stp, msw, ls = info
            vw, tv, dds, scs = 0, 0.0, 0.0, 0.0
            W_inv = _build_weights_deadband(-sc, elig, iv_arr, ks, hr, stp, 0, msw, ls)

        pg_i, to_i, _, _, _, _, _ = _simulate_4h_to_daily(
            W_inv, R_arr, Rv_arr, Fb_arr, bar_day_idx, n_days, vw, tv, 0.35, 1.60, dds, scs, ones_t, ones_mask
        )
        p10_i = (pg_i - 0.0005 * to_i)[m_desc]
        sh_inv = round(math.sqrt(365.0) * float(np.mean(p10_i)) / max(float(np.std(p10_i, ddof=1)), 1e-12), 3)

        # 2) 100 random cross-sectional shuffles (preserving autocorrelation & turnover structure via column permutation!)
        plac_sh = []
        for _ in range(100):
            perm = rng.permutation(N)
            sc_p = sc[:, perm]
            if kind == "STAG":
                W_p = _build_weights_staggered(sc_p, elig, iv_arr, ks, stp, 0, ntr, msw, ls)
            else:
                W_p = _build_weights_deadband(sc_p, elig, iv_arr, ks, hr, stp, 0, msw, ls)
            pg_p, to_p, _, _, _, _, _ = _simulate_4h_to_daily(
                W_p, R_arr, Rv_arr, Fb_arr, bar_day_idx, n_days, vw, tv, 0.35, 1.60, dds, scs, ones_t, ones_mask
            )
            p10_p = (pg_p - 0.0005 * to_p)[m_desc]
            sd_p = float(np.std(p10_p, ddof=1))
            plac_sh.append(math.sqrt(365.0) * float(np.mean(p10_p)) / max(sd_p, 1e-12))

        plac_arr = np.array(plac_sh)
        p_plac = float((np.sum(plac_arr >= obs_sh10) + 1) / (len(plac_arr) + 1))
        placebo_results[cid] = {
            "obs_sh_10": obs_sh10,
            "inv_sh_10": sh_inv,
            "placebo_median_sh_10": round(float(np.median(plac_arr)), 3),
            "placebo_p95_sh_10": round(float(np.percentile(plac_arr, 95)), 3),
            "p_placebo": round(p_plac, 4),
        }
        rec_map[cid]["inv_sh_10"] = sh_inv
        rec_map[cid]["p_placebo"] = round(p_plac, 4)

    # -----------------------------------------------------------------------
    # SAVE OUTPUTS
    # -----------------------------------------------------------------------
    df_all = pd.DataFrame([
        {k: v for k, v in r.items() if k not in ("hyro_10bps", "hyro_20bps")}
        for r in records
    ]).sort_values("sh_10", ascending=False)
    df_all.to_csv(OUT_DIR / "SWEEP_ALL.csv", index=False)

    # Save top daily DESC series for local audit & verification
    top_ids_save = [r["id"] for r in byb_recs[:15]] + [r["id"] for r in pit_recs[:10]]
    top_ids_save = list(dict.fromkeys(top_ids_save))
    ser_df = pd.DataFrame(index=uniq_days[mask_desc_byb])
    for cid in top_ids_save:
        ser_df[cid] = daily_10_store[cid]
    ser_df.round(6).to_csv(OUT_DIR / "TOP_DAILY_DESC_2022P.csv.gz")

    # Family summaries
    fam_summary = {}
    for fam, grp in df_all.groupby("family"):
        best_r = grp.iloc[0].to_dict()
        fam_summary[fam] = {
            "n_trials": int(len(grp)),
            "n_qbh_le_010_10bps": int((grp["q_bh_all_10"] <= 0.10).sum()),
            "n_qbh_le_010_20bps": int((grp["q_bh_all_20"] <= 0.10).sum()),
            "median_sh_10": round(float(grp["sh_10"].median()), 3),
            "max_sh_10": round(float(grp["sh_10"].max()), 3),
            "best_id": best_r["id"],
            "best_sh_20": best_r["sh_20"],
            "best_sh_40": best_r["sh_40"],
            "best_ex24_10": best_r["sh_ex24_10"],
            "best_extop3_10": best_r["sh_extop3_10"],
        }

    # Hyro viable check across ALL evaluated BYB strategies
    byb_hyro_10_apta = [r for r in records if r["universe"] == "BYB" and r.get("hyro10_apta") is True]
    byb_hyro_20_apta = [r for r in records if r["universe"] == "BYB" and r.get("hyro20_apta") is True]

    out_json = {
        "familia": FAMILIA,
        "holdout_primera_sesion": HOLDOUT_PRIMERA_SESION,
        "particion": "A5_DESC_ONLY",
        "elapsed_sec": round(time.time() - t_start, 1),
        "n_trials": n_trials,
        "n_eff_trials": n_eff,
        "n_desc_days_pit": int(mask_desc_pit.sum()),
        "n_desc_days_byb": int(mask_desc_byb.sum()),
        "n_byb_hyro10_apta": len(byb_hyro_10_apta),
        "n_byb_hyro20_apta": len(byb_hyro_20_apta),
        "family_summary": fam_summary,
        "placebo_top15": placebo_results,
        "top25_byb": sorted([r for r in records if r["universe"] == "BYB"], key=lambda x: x["sh_10"], reverse=True)[:25],
        "top25_pit": sorted([r for r in records if r["universe"] == "PIT"], key=lambda x: x["sh_10"], reverse=True)[:25],
        "hyro_candidates_byb": sorted(
            [r for r in records if r["universe"] == "BYB" and r.get("hyro10_net12_f05") is not None],
            key=lambda x: (x.get("hyro10_edge_net12") or -1e9),
            reverse=True,
        )[:20],
        "all_records": [
            {k: v for k, v in r.items() if k not in ("hyro_10bps", "hyro_20bps")}
            for r in records
        ],
    }
    (OUT_DIR / "RESULTADOS_KAGGLE.json").write_text(
        json.dumps(out_json, indent=2, ensure_ascii=False, default=float), encoding="utf-8"
    )
    print(f"DONE in {time.time()-t_start:.1f}s | N_trials={n_trials} | N_eff={n_eff} | "
          f"BYB Hyro10 APTA={len(byb_hyro_10_apta)} | BYB Hyro20 APTA={len(byb_hyro_20_apta)}", flush=True)
    print("Top 10 BYB by sh_10:")
    cols_show = ["id", "sh_0", "sh_10", "sh_20", "sh_40", "sh_ex24_10", "sh_extop3_10", "q_bh_all_10", "to_month", "worst_4h_10_pct", "hyro10_p12_f05", "hyro10_edge_net12", "hyro10_apta"]
    print(df_all[df_all["universe"] == "BYB"][cols_show].head(10).to_string(index=False), flush=True)


if __name__ == "__main__":
    main()
