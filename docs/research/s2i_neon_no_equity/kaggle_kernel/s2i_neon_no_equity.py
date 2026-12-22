"""S2I_NEON_NO_EQUITY — Massive Structured Swing-to-Intraday Prop Sweep (Non-Equity CME Futures).

STRICT ANTI-LEAKAGE CONTRACT:
- Partition: A5 DESC ONLY (< 2026-10-01).
- NEVER reads REP, HOLDOUT, EMBARGO, or TERMINAL >= 2026-10-01.
- K68 roll-jump detection & exclusion strictly on DESC bars.
- All entries flat < 16:40 ET (latest exit 15:55 ET).
- Computes base, hourly-spread, and current-era relative friction + circular-shift placebo + BH FDR over ALL N_trials.
"""
from __future__ import annotations

import datetime as dt
import gc
import hashlib
import json
import math
import os
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from numba import njit

# ---------------------------------------------------------------------------
# Governance & Hard Holdout Guard (copied verbatim from edgelab/holdout.py)
# ---------------------------------------------------------------------------
FAMILIA = "S2I_NEON_NO_EQUITY"
HOLDOUT_PRIMERA_SESION = 20261001
HOLDOUT_PRIMERA_SESION_INT = 20261001
HOLDOUT_APERTURA_UTC_NS = 1_790_805_600_000_000_000
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))


def a5_meses(anio: int) -> dict[int, str]:
    sem = int.from_bytes(hashlib.sha256(f"{A5_SEMILLA}:{int(anio)}".encode()).digest()[:8], "little")
    perm = np.random.default_rng(sem).permutation(np.arange(1, 13))
    out, i = {}, 0
    for nombre, k in A5_REPARTO:
        for m in perm[i : i + k]:
            out[int(m)] = nombre
        i += k
    return out


def _dia_habil(td: int, paso: int) -> int:
    d = dt.date(td // 10000, td // 100 % 100, td % 100) + dt.timedelta(days=paso)
    while d.weekday() >= 5:
        d += dt.timedelta(days=paso)
    return int(d.strftime("%Y%m%d"))


def a5_bloque(trade_date: int) -> str:
    td = int(str(trade_date).replace("-", "")[:8])
    if td >= HOLDOUT_PRIMERA_SESION_INT:
        return "TERMINAL"
    b = a5_meses(td // 10000)[td // 100 % 100]
    if b != "HOLDOUT":
        for v in (_dia_habil(td, 1), _dia_habil(td, -1)):
            if v < HOLDOUT_PRIMERA_SESION_INT and a5_meses(v // 10000)[v // 100 % 100] == "HOLDOUT":
                return "EMBARGO"
    return b


# ---------------------------------------------------------------------------
# Constants, Canonical Costs (config/costos/costos_canonicos.json + MEDICION.md)
# ---------------------------------------------------------------------------
def _resolve_data_dir() -> Path:
    env_p = os.environ.get("S2I_DATA_DIR")
    if env_p and Path(env_p).exists():
        return Path(env_p)
    for cand in (
        Path("/kaggle/input/edgelab-nt8-m1-futuros"),
        Path("/kaggle/input/datasets/nicolasbuttaro/edgelab-nt8-m1-futuros"),
    ):
        if (cand / "cboe_volatility_daily.parquet").exists():
            return cand
    k_in = Path("/kaggle/input")
    if k_in.exists():
        found = list(k_in.rglob("cboe_volatility_daily.parquet"))
        if found:
            return found[0].parent
    return Path("/kaggle/input/edgelab-nt8-m1-futuros")


DATA_DIR = _resolve_data_dir()
OUT_DIR = Path(os.environ.get("S2I_OUT_DIR", "/kaggle/working"))
OUT_DIR.mkdir(parents=True, exist_ok=True)

NON_EQ = ("ZN", "ZB", "GC", "SI", "HG", "CL", "NG", "6E", "6B")
M0 = -360           # 18:00 ET previous evening -> col 0
COL_N = 1380        # up to 16:59 ET -> col 1379

# Windows: (name, start_hhmm, end_hhmm) - ALL strictly flat <= 15:55 ET (< 16:40 ET)
WINDOWS = {
    "FULL":    (-330, 955),   # 18:30 -> 15:55 ET
    "LON_NY":  (180,  870),   # 03:00 -> 14:30 ET
    "NY_CORE": (480,  870),   # 08:00 -> 14:30 ET
    "US_SES":  (500,  955),   # 08:20 -> 15:55 ET
}

EXEC_MODES = ("FIJA_S15", "FIJA_S10", "REENT_S10", "RUPTURA_OR30", "GIRO_PB", "VWAP_RECL")

# Canonical RTH spread (ticks), max algo-prop commission RT ($), tick_size, tick_value ($),
# and hourly spread (ticks) per window from MEDICION.md (MGC 18:30 ratio 1.315x, 03:00 ratio 1.05x)
COST_SPEC: dict[str, dict[str, Any]] = {
    "ZN": dict(tick=0.015625, tv=15.625, sp_rth=1.00, com=2.62,
               sp_w={"FULL": 1.01, "LON_NY": 1.00, "NY_CORE": 1.00, "US_SES": 1.00}),
    "ZB": dict(tick=0.03125,  tv=31.25,  sp_rth=1.00, com=2.76,
               sp_w={"FULL": 1.01, "LON_NY": 1.00, "NY_CORE": 1.00, "US_SES": 1.00}),
    "GC": dict(tick=0.10,     tv=10.0,   sp_rth=3.43, com=6.20,
               sp_w={"FULL": 4.51, "LON_NY": 3.60, "NY_CORE": 3.43, "US_SES": 3.43}),
    "SI": dict(tick=0.005,    tv=25.0,   sp_rth=2.37, com=4.60,
               sp_w={"FULL": 3.12, "LON_NY": 2.49, "NY_CORE": 2.37, "US_SES": 2.37}),
    "HG": dict(tick=0.0005,   tv=12.5,   sp_rth=1.97, com=4.60,
               sp_w={"FULL": 2.59, "LON_NY": 2.07, "NY_CORE": 1.97, "US_SES": 1.97}),
    "CL": dict(tick=0.01,     tv=10.0,   sp_rth=1.46, com=4.02,
               sp_w={"FULL": 1.92, "LON_NY": 1.53, "NY_CORE": 1.46, "US_SES": 1.46}),
    "NG": dict(tick=0.001,    tv=10.0,   sp_rth=1.07, com=4.00,
               sp_w={"FULL": 1.41, "LON_NY": 1.12, "NY_CORE": 1.07, "US_SES": 1.07}),
    "6E": dict(tick=0.00005,  tv=6.25,   sp_rth=1.34, com=5.12,
               sp_w={"FULL": 1.15, "LON_NY": 1.12, "NY_CORE": 1.11, "US_SES": 1.11}),
    "6B": dict(tick=0.0001,   tv=6.25,   sp_rth=1.06, com=5.12,
               sp_w={"FULL": 1.13, "LON_NY": 1.10, "NY_CORE": 1.06, "US_SES": 1.06}),
}

# K68 roll calendar copied from edgelab/metasimu/roll_nt8.py
TRIMESTRAL = (3, 6, 9, 12)
ROLL_CALENDAR = {
    "ES": (TRIMESTRAL, (4, 18)),
    "6E": (TRIMESTRAL, (4, 18)),
    "6B": (TRIMESTRAL, (4, 18)),
    "ZB": ((2, 5, 8, 11), (18, 31)),
    "ZN": ((2, 5, 8, 11), (18, 31)),
    "GC": ((1, 3, 5, 7, 9, 11), (18, 31)),
    "SI": ((2, 4, 6, 8, 11), (18, 31)),
    "HG": ((2, 4, 6, 8, 11), (18, 31)),
    "CL": (tuple(range(1, 13)), (5, 25)),
    "NG": (tuple(range(1, 13)), (18, 31)),
}
K_MEDIANA = 4.0


def fric_pts(sym: str, win: str, kind: str = "base") -> float:
    sp = COST_SPEC[sym]
    com_t = sp["com"] / sp["tv"]
    spread_t = sp["sp_rth"] if kind == "base" else sp["sp_w"][win]
    return float((spread_t + com_t + 2.0) * sp["tick"])


# ---------------------------------------------------------------------------
# K68 Roll Detection & Strict DESC Loader
# ---------------------------------------------------------------------------
def fecha_operativa_ny(idx: pd.DatetimeIndex) -> np.ndarray:
    t = idx + pd.Timedelta(hours=6)
    return (t.year * 10000 + t.month * 100 + t.day).to_numpy(dtype=np.int64)


def detectar_saltos_k68(df_ny: pd.DataFrame, sym: str) -> dict[int, float]:
    """Exact replica of catalogo_condiciones.saltos_por_empalme (pauses < 96h only)."""
    t = df_ny.index
    if len(t) < 100:
        return {}
    dt_ns = np.diff(t.asi8)
    i = np.flatnonzero(dt_ns >= 30 * 60 * 1_000_000_000) + 1
    if len(i) == 0:
        return {}
    horas = dt_ns[i - 1] / 3_600_000_000_000.0
    o_arr = df_ny["o"].to_numpy(np.float64)
    c_arr = df_ny["c"].to_numpy(np.float64)
    salto = o_arr[i] - c_arr[i - 1]
    ti = t[i]
    minuto = (ti.hour * 60 + ti.minute).to_numpy(np.int64)
    mask_corta = horas < 3.0
    if mask_corta.any():
        hab_s = pd.Series(minuto[mask_corta]).groupby(ti.year[mask_corta]).agg(lambda x: x.mode().iloc[0])
        hab = hab_s.reindex(ti.year).ffill().bfill().to_numpy(np.float64)
    else:
        hab = np.full(len(ti), 1080.0)
    fuera = np.abs(((minuto - hab + 720) % 1440) - 720) >= 120
    tipo = np.where(horas < 3.0, "corta", np.where(fuera & (horas >= 4.0), "anomala", np.where(horas >= 22.0, "larga", "otra")))
    r = pd.DataFrame({"salto": salto, "horas": horas, "tipo": tipo}, index=ti)
    r = r[r["horas"] < 96.0]
    larga = r["tipo"] == "larga"
    med = float(np.median(np.abs(r.loc[larga, "salto"]))) if larga.any() else 0.0
    meses, (d0, d1) = ROLL_CALENDAR[sym]
    v = r[r.index.month.isin(meses) & (r.index.day >= d0) & (r.index.day <= d1)]
    sosp = v[(v["tipo"] == "anomala") | ((v["tipo"] == "larga") & (v["salto"].abs() >= K_MEDIANA * (med or 1e-12)))]
    out: dict[int, float] = {}
    if len(sosp):
        fes = fecha_operativa_ny(pd.DatetimeIndex(sosp.index))
        for fe, s in zip(fes, sosp["salto"].to_numpy(np.float64)):
            fe_i = int(fe)
            if abs(s) > abs(out.get(fe_i, 0.0)):
                out[fe_i] = float(s)
    return out


def cargar_m1_desc(sym: str) -> dict[str, Any]:
    """Load M1 parquet, HARD-FILTER < 2026-10-01 and A5 DESC ONLY, build session matrices + K68 daily summary."""
    fp = DATA_DIR / f"{sym}_M1_nonadj_utc.parquet"
    df = pd.read_parquet(fp)
    t_utc = pd.DatetimeIndex(df["datetime"] if "datetime" in df.columns else df.index).astype("datetime64[ns]")
    # HARD ANTI-LEAKAGE GATE 1: physical cutoff < 2026-10-01 (17:00 CT 2026-09-30 = 22:00 UTC)
    ok_pre = t_utc.asi8 < HOLDOUT_APERTURA_UTC_NS
    df = df.loc[ok_pre]
    t_utc = t_utc[ok_pre]
    ny = t_utc.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)

    fe_all = fecha_operativa_ny(ny)
    u_fe = np.unique(fe_all)
    # Verify zero TERMINAL dates
    if np.any(u_fe >= HOLDOUT_PRIMERA_SESION_INT):
        raise ValueError(f"{sym}: TERMINAL date leaked into loader!")
    bmap = {int(f): a5_bloque(int(f)) for f in u_fe}
    desc_set = {f for f, b in bmap.items() if b == "DESC"}
    keep_desc = np.isin(fe_all, list(desc_set))

    M = pd.DataFrame(
        {
            "o": df["open"].to_numpy(np.float64)[keep_desc],
            "h": df["high"].to_numpy(np.float64)[keep_desc],
            "l": df["low"].to_numpy(np.float64)[keep_desc],
            "c": df["close"].to_numpy(np.float64)[keep_desc],
            "v": df["volume"].to_numpy(np.float64)[keep_desc],
        },
        index=ny[keep_desc],
    ).sort_index()
    del df, t_utc, ny
    gc.collect()

    saltos = detectar_saltos_k68(M, sym)
    idx = pd.DatetimeIndex(M.index)
    fe = fecha_operativa_ny(idx)
    mins = (idx.hour * 60 + idx.minute).to_numpy(np.int64)
    m_rel = np.where(mins >= 1080, mins - 1440, mins)

    # Session summary
    D = pd.DataFrame({"f": fe, "o": M["o"].to_numpy(), "h": M["h"].to_numpy(), "l": M["l"].to_numpy(), "c": M["c"].to_numpy(), "m": mins})
    g = D.groupby("f", sort=True)
    S = pd.DataFrame({"o": g["o"].first(), "h": g["h"].max(), "l": g["l"].min(), "c": g["c"].last()})
    hasta16 = (D["m"] >= 1080) | (D["m"] <= 960)
    S["c16"] = D.loc[hasta16].groupby("f")["c"].last()
    rth_cnt = D.loc[(D["m"] > 570) & (D["m"] <= 960)].groupby("f").size()
    S.loc[~S.index.isin(rth_cnt.index), "c16"] = np.nan

    fechas = S.index.to_numpy(np.int64)
    n_ses = len(fechas)
    empalme = np.zeros(n_ses, dtype=bool)
    offs_sum = np.zeros(n_ses, dtype=np.float64)
    fac_rat = np.ones(n_ses, dtype=np.float64)
    c_raw = S["c"].to_numpy(np.float64).copy()
    for fe_r, slt in saltos.items():
        j = int(np.searchsorted(fechas, fe_r))
        if j < n_ses and fechas[j] == fe_r:
            empalme[j] = True
            offs_sum[:j] += slt
            if j > 0 and c_raw[j - 1] > 0 and (c_raw[j - 1] + slt) > 0:
                fac_rat[:j] *= (c_raw[j - 1] + slt) / c_raw[j - 1]

    S["c_raw"] = c_raw
    S["c_sum"] = c_raw + offs_sum
    S["c_rat"] = np.where(c_raw > 0, c_raw * fac_rat, np.nan)
    S["h_sum"] = S["h"].to_numpy(np.float64) + offs_sum
    S["l_sum"] = S["l"].to_numpy(np.float64) + offs_sum
    S["empalme"] = empalme

    # Contiguous session check (gap <= 5 calendar days)
    d_objs = [dt.date(int(x) // 10000, int(x) // 100 % 100, int(x) % 100) for x in fechas]
    gaps = np.array([(b - a).days for a, b in zip(d_objs[:-1], d_objs[1:])], dtype=np.int64)
    contigua = np.r_[False, gaps <= 5]
    S["contigua"] = contigua
    # Clean tradeable day (K68: contiguous, not roll day, not day after roll)
    limpia = contigua & (~empalme) & (~np.r_[False, empalme[:-1]])
    S["limpia"] = limpia

    # Build session x minute float32 matrices
    ok_col = (m_rel - M0 >= 0) & (m_rel - M0 < COL_N)
    row_i = np.searchsorted(fechas, fe[ok_col])
    col_j = (m_rel[ok_col] - M0).astype(np.int64)
    O = np.full((n_ses, COL_N), np.nan, dtype=np.float32)
    H = np.full((n_ses, COL_N), np.nan, dtype=np.float32)
    L = np.full((n_ses, COL_N), np.nan, dtype=np.float32)
    C = np.full((n_ses, COL_N), np.nan, dtype=np.float32)
    V = np.full((n_ses, COL_N), np.nan, dtype=np.float32)
    O[row_i, col_j] = M["o"].to_numpy(np.float32)[ok_col]
    H[row_i, col_j] = M["h"].to_numpy(np.float32)[ok_col]
    L[row_i, col_j] = M["l"].to_numpy(np.float32)[ok_col]
    C[row_i, col_j] = M["c"].to_numpy(np.float32)[ok_col]
    V[row_i, col_j] = M["v"].to_numpy(np.float32)[ok_col]

    # Causal ATR20 and ATR5 (full session true range on K68-adjusted prices, strictly shifted by 1)
    h_s = S["h_sum"].to_numpy(np.float64)
    l_s = S["l_sum"].to_numpy(np.float64)
    c_s = S["c_sum"].to_numpy(np.float64)
    cp = np.r_[np.nan, c_s[:-1]]
    tr = np.where(contigua & np.isfinite(cp), np.maximum(h_s, cp) - np.minimum(l_s, cp), h_s - l_s)
    # Exclude roll days from TR calculation
    tr_clean = np.where(empalme, np.nan, tr)
    atr20 = pd.Series(tr_clean).rolling(20, min_periods=12).mean().shift(1).to_numpy(np.float64)
    atr5 = pd.Series(tr_clean).rolling(5, min_periods=4).mean().shift(1).to_numpy(np.float64)
    S["atr20"] = atr20
    S["atr5"] = atr5

    # Causal normalized vol & its 250d rolling percentile
    c_prev_raw = np.r_[np.nan, c_raw[:-1]]
    voln = np.where(c_prev_raw > 0, atr20 / c_prev_raw, np.nan)
    S["voln"] = voln
    S["voln_p50"] = pd.Series(voln).rolling(250, min_periods=80).median().shift(1).to_numpy(np.float64)

    del M, D
    gc.collect()
    return dict(sym=sym, fechas=fechas, S=S, O=O, H=H, L=L, C=C, V=V)


# ---------------------------------------------------------------------------
# Numba Execution Engine (6 Modes x 4 Windows x 2 Sides, Exact & Fast)
# ---------------------------------------------------------------------------
@njit(cache=False)
def _sim_window_fija(
    O: np.ndarray, H: np.ndarray, L: np.ndarray, C: np.ndarray,
    atr: np.ndarray, limpia: np.ndarray,
    i0: int, i1: int, lado: int, stop_mult: float, max_shots: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """FIJA_S15 (max_shots=1, stop=1.5), FIJA_S10 (1, 1.0), REENT_S10 (2, 1.0, cool=0)."""
    n = O.shape[0]
    bruto = np.full(n, np.nan, dtype=np.float64)
    riesgo_out = np.full(n, np.nan, dtype=np.float64)
    shots = np.zeros(n, dtype=np.int32)
    stops = np.zeros(n, dtype=np.int32)
    entry_px = np.full(n, np.nan, dtype=np.float64)
    tol = 15

    for i in range(n):
        if not limpia[i]:
            continue
        u = atr[i]
        if not np.isfinite(u) or u <= 1e-12:
            continue
        # Find entry bar in [i0, i0+tol]
        e0 = -1
        for j in range(i0, min(i0 + tol + 1, i1)):
            if np.isfinite(O[i, j]):
                e0 = j
                break
        if e0 < 0:
            continue
        # Find exit bar in [i1, i1+tol]
        ex = -1
        for j in range(i1, min(i1 + tol + 1, O.shape[1])):
            if np.isfinite(O[i, j]):
                ex = j
                break
        if ex < 0 or ex <= e0:
            continue
        px_end = float(O[i, ex])
        rk = stop_mult * u
        tot_r = 0.0
        n_sh = 0
        n_st = 0
        j_cur = e0
        first_pe = np.nan

        while n_sh < max_shots and j_cur < ex:
            # Find next finite open
            while j_cur < ex and not np.isfinite(O[i, j_cur]):
                j_cur += 1
            if j_cur >= ex:
                break
            pe = float(O[i, j_cur])
            if n_sh == 0:
                first_pe = pe
            sp = pe - rk if lado == 1 else pe + rk
            sale = px_end
            exit_bar = ex
            hit = 0
            for m in range(j_cur, ex):
                lo_m = L[i, m]
                hi_m = H[i, m]
                op_m = O[i, m]
                if not np.isfinite(lo_m) or not np.isfinite(hi_m):
                    continue
                if lado == 1:
                    if m > j_cur and np.isfinite(op_m) and op_m <= sp:
                        sale = float(op_m); exit_bar = m; hit = 1; break
                    if lo_m <= sp:
                        sale = sp; exit_bar = m; hit = 1; break
                else:
                    if m > j_cur and np.isfinite(op_m) and op_m >= sp:
                        sale = float(op_m); exit_bar = m; hit = 1; break
                    if hi_m >= sp:
                        sale = sp; exit_bar = m; hit = 1; break
            tot_r += (lado * (sale - pe)) / rk
            n_sh += 1
            n_st += hit
            if hit == 0:
                break
            # Blind immediate re-entry on next bar after stop
            j_cur = exit_bar + 1

        if n_sh > 0:
            bruto[i] = tot_r
            riesgo_out[i] = rk
            shots[i] = n_sh
            stops[i] = n_st
            entry_px[i] = first_pe
    return bruto, riesgo_out, shots, stops, entry_px


@njit(cache=False)
def _sim_window_trigger(
    O: np.ndarray, H: np.ndarray, L: np.ndarray, C: np.ndarray, V: np.ndarray,
    atr: np.ndarray, limpia: np.ndarray,
    i0: int, i1: int, lado: int, trig_code: int, max_shots: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Intraday causal triggers ONLY in swing bias direction (stop=1.0 ATR20, entry cutoff i1-60).
    trig_code:
      1 = RUPTURA_OR30 (close breaks 30m opening range in bias direction)
      2 = GIRO_PB (pullback >= 0.25 ATR from 60m extreme, then close breaks 5m high in bias dir)
      3 = VWAP_RECL (below session VWAP for 20m and >= 0.10 ATR away, then closes back above VWAP)
    """
    n = O.shape[0]
    bruto = np.full(n, np.nan, dtype=np.float64)
    riesgo_out = np.full(n, np.nan, dtype=np.float64)
    shots = np.zeros(n, dtype=np.int32)
    stops = np.zeros(n, dtype=np.int32)
    entry_px = np.full(n, np.nan, dtype=np.float64)
    tol = 15
    hasta = i1 - 60

    for i in range(n):
        if not limpia[i]:
            continue
        u = atr[i]
        if not np.isfinite(u) or u <= 1e-12:
            continue
        ex = -1
        for j in range(i1, min(i1 + tol + 1, O.shape[1])):
            if np.isfinite(O[i, j]):
                ex = j
                break
        if ex < 0 or hasta <= i0 + 30:
            continue
        px_end = float(O[i, ex])
        rk = 1.0 * u

        # Precompute oriented session arrays in [0..ex]
        # Orient to long: p_or = lado * p; hi_or = H if lado>0 else -L; lo_or = L if lado>0 else -H
        # For VWAP we need cumulative from session col 0
        vwap = np.full(ex, np.nan, dtype=np.float64)
        if trig_code == 3:
            cv = 0.0
            cvt = 0.0
            for j in range(ex):
                vj = V[i, j]
                cj = C[i, j]
                hj = H[i, j]
                lj = L[i, j]
                if np.isfinite(cj) and np.isfinite(hj) and np.isfinite(lj):
                    vv = float(vj) if (np.isfinite(vj) and vj > 0.0) else 1.0
                    tp = (float(hj) + float(lj) + float(cj)) / 3.0
                    cv += vv
                    cvt += vv * tp
                if cv > 0.0:
                    vwap[j] = cvt / cv

        # Opening range for trig_code == 1
        or_hi = -1e18
        or_ok = False
        if trig_code == 1:
            for j in range(i0, min(i0 + 30, hasta)):
                val_h = float(H[i, j]) if lado == 1 else -float(L[i, j])
                if np.isfinite(val_h):
                    if val_h > or_hi:
                        or_hi = val_h
                    or_ok = True
            if not or_ok:
                continue

        tot_r = 0.0
        n_sh = 0
        n_st = 0
        first_pe = np.nan
        j = i0 + (30 if trig_code == 1 else 10)
        prev_cond = False

        while j < hasta and n_sh < max_shots:
            cj_raw = C[i, j]
            if not np.isfinite(cj_raw):
                j += 1
                continue
            cj = float(cj_raw) if lado == 1 else -float(cj_raw)
            cond = False

            if trig_code == 1:
                cond = cj > or_hi
            elif trig_code == 2:
                # 60m max oriented high, 10m min oriented low, 5m prev max oriented high
                j_mem = max(0, j - 59)
                max60 = -1e18
                for k in range(j_mem, j + 1):
                    v_h = float(H[i, k]) if lado == 1 else -float(L[i, k])
                    if np.isfinite(v_h) and v_h > max60:
                        max60 = v_h
                min10 = 1e18
                for k in range(max(0, j - 9), j + 1):
                    v_l = float(L[i, k]) if lado == 1 else -float(H[i, k])
                    if np.isfinite(v_l) and v_l < min10:
                        min10 = v_l
                max5p = -1e18
                for k in range(max(0, j - 5), j):
                    v_h = float(H[i, k]) if lado == 1 else -float(L[i, k])
                    if np.isfinite(v_h) and v_h > max5p:
                        max5p = v_h
                if max60 > -1e17 and min10 < 1e17 and max5p > -1e17:
                    if (max60 - min10 >= 0.25 * u) and (cj > max5p):
                        cond = True
            elif trig_code == 3:
                vw_j = vwap[j]
                if np.isfinite(vw_j) and j >= 21:
                    vw_or = vw_j if lado == 1 else -vw_j
                    if cj > vw_or:
                        # Check previous 20 bars all below VWAP and min diff <= -0.10*u
                        all_below = True
                        min_diff = 1e18
                        cnt_ok = 0
                        for k in range(j - 20, j):
                            ck_r = C[i, k]
                            vw_k = vwap[k]
                            if np.isfinite(ck_r) and np.isfinite(vw_k):
                                ck_or = float(ck_r) if lado == 1 else -float(ck_r)
                                vwk_or = vw_k if lado == 1 else -vw_k
                                diff = ck_or - vwk_or
                                cnt_ok += 1
                                if diff >= 0.0:
                                    all_below = False
                                    break
                                if diff < min_diff:
                                    min_diff = diff
                        if all_below and cnt_ok >= 10 and min_diff <= -0.10 * u:
                            cond = True

            fired = cond and (not prev_cond)
            prev_cond = cond
            if not fired:
                j += 1
                continue

            # Enter on next finite bar within 15m
            e = j + 1
            while e < ex and e <= j + 15 and not np.isfinite(O[i, e]):
                e += 1
            if e >= ex or e > j + 15:
                j += 1
                continue
            pe = float(O[i, e])
            if n_sh == 0:
                first_pe = pe
            sp = pe - rk if lado == 1 else pe + rk
            sale = px_end
            exit_bar = ex
            hit = 0
            for m in range(e, ex):
                lo_m = L[i, m]
                hi_m = H[i, m]
                op_m = O[i, m]
                if not np.isfinite(lo_m) or not np.isfinite(hi_m):
                    continue
                if lado == 1:
                    if m > e and np.isfinite(op_m) and op_m <= sp:
                        sale = float(op_m); exit_bar = m; hit = 1; break
                    if lo_m <= sp:
                        sale = sp; exit_bar = m; hit = 1; break
                else:
                    if m > e and np.isfinite(op_m) and op_m >= sp:
                        sale = float(op_m); exit_bar = m; hit = 1; break
                    if hi_m >= sp:
                        sale = sp; exit_bar = m; hit = 1; break
            tot_r += (lado * (sale - pe)) / rk
            n_sh += 1
            n_st += hit
            if hit == 0:
                break
            j = max(exit_bar + 5, j + 1)
            prev_cond = False

        if n_sh > 0:
            bruto[i] = tot_r
            riesgo_out[i] = rk
            shots[i] = n_sh
            stops[i] = n_st
            entry_px[i] = first_pe
    return bruto, riesgo_out, shots, stops, entry_px


# ---------------------------------------------------------------------------
# Fast Statistical Evaluator (Exact Placebo + Block Bootstrap + ES Corr)
# ---------------------------------------------------------------------------
def bh_fdr(pvals: np.ndarray) -> np.ndarray:
    m = len(pvals)
    if m == 0:
        return np.array([], dtype=np.float64)
    order = np.argsort(pvals)
    ranked = pvals[order]
    q = ranked * m / np.arange(1, m + 1, dtype=np.float64)
    q = np.minimum.accumulate(q[::-1])[::-1]
    q = np.clip(q, 0.0, 1.0)
    out = np.empty(m, dtype=np.float64)
    out[order] = q
    return out


def bootstrap_p_mensual(m_rets: np.ndarray, n_boot: int = 1000, seed: int = 20261221) -> float:
    n = len(m_rets)
    if n < 6:
        return 1.0
    obs = float(np.mean(m_rets))
    if obs <= 0.0:
        return 1.0
    centered = m_rets - obs
    rng = np.random.default_rng(seed)
    blk = 3
    n_blk = (n + blk - 1) // blk
    idx0 = rng.integers(0, n, size=(n_boot, n_blk))
    # Circular block bootstrap
    offs = np.arange(blk)[None, None, :]
    idx = (idx0[:, :, None] + offs) % n
    idx = idx.reshape(n_boot, -1)[:, :n]
    means = centered[idx].mean(axis=1)
    return float((1 + np.sum(means >= obs)) / (n_boot + 1))


def sharpe_ann(m_rets: np.ndarray) -> float:
    if len(m_rets) < 6:
        return 0.0
    sd = float(np.std(m_rets, ddof=1))
    if sd <= 1e-12:
        return 0.0
    return float(np.mean(m_rets) / sd * math.sqrt(12.0))


@njit(cache=False)
def _placebo_circular_njit(
    s_sub: np.ndarray,
    net_p: np.ndarray,
    net_n: np.ndarray,
    ok_p: np.ndarray,
    ok_n: np.ndarray,
    shifts: np.ndarray,
    obs_val: float,
) -> float:
    T_sub, K = s_sub.shape
    n_reps = len(shifts)
    ge_cnt = 0
    for r in range(n_reps):
        shf = shifts[r]
        tot = 0.0
        cnt = 0
        for i in range(T_sub):
            src = i - shf
            if src < 0:
                src += T_sub
            for k in range(K):
                sv = s_sub[src, k]
                if sv == 1 and ok_p[i, k]:
                    tot += net_p[i, k]
                    cnt += 1
                elif sv == -1 and ok_n[i, k]:
                    tot += net_n[i, k]
                    cnt += 1
        if cnt >= 10 and (tot / cnt) >= obs_val:
            ge_cnt += 1
    return (1.0 + ge_cnt) / (n_reps + 1.0)


def evaluate_combo(
    combo_id: str,
    familia: str,
    meta: dict[str, Any],
    dates: np.ndarray,         # [T] int64 YYYYMMDD
    syms: list[str],
    side_mat: np.ndarray,      # [T, K] int8 in {-1, 0, +1}
    precomp: dict[tuple[str, str, str, int], dict[str, np.ndarray]],
    win: str,
    emode: str,
    es_daily: np.ndarray,      # [T] float64 ES daily return
    rng_seed: int,
) -> dict[str, Any] | None:
    T, K = side_mat.shape
    br_m = np.zeros((T, K), dtype=np.float64)
    cb_m = np.zeros((T, K), dtype=np.float64)
    ch_m = np.zeros((T, K), dtype=np.float64)
    cc_m = np.zeros((T, K), dtype=np.float64)
    ok_m = np.zeros((T, K), dtype=bool)
    sh_m = np.zeros((T, K), dtype=np.float64)
    st_m = np.zeros((T, K), dtype=np.float64)

    # Also store +1 and -1 gross/cost matrices for EXACT circular-shift placebo
    br_p = np.zeros((T, K), dtype=np.float64)
    br_n = np.zeros((T, K), dtype=np.float64)
    ch_p = np.zeros((T, K), dtype=np.float64)
    ch_n = np.zeros((T, K), dtype=np.float64)
    ok_p = np.zeros((T, K), dtype=bool)
    ok_n = np.zeros((T, K), dtype=bool)

    for k, sym in enumerate(syms):
        dp = precomp[(sym, win, emode, 1)]
        dn = precomp[(sym, win, emode, -1)]
        ok_p[:, k] = dp["ok"]
        ok_n[:, k] = dn["ok"]
        br_p[:, k] = np.where(dp["ok"], dp["br"], 0.0)
        br_n[:, k] = np.where(dn["ok"], dn["br"], 0.0)
        ch_p[:, k] = np.where(dp["ok"], dp["ch"], 0.0)
        ch_n[:, k] = np.where(dn["ok"], dn["ch"], 0.0)

        s = side_mat[:, k]
        ml = (s == 1) & dp["ok"]
        ms = (s == -1) & dn["ok"]
        ok_m[:, k] = ml | ms
        br_m[ml, k] = dp["br"][ml]; br_m[ms, k] = dn["br"][ms]
        cb_m[ml, k] = dp["cb"][ml]; cb_m[ms, k] = dn["cb"][ms]
        ch_m[ml, k] = dp["ch"][ml]; ch_m[ms, k] = dn["ch"][ms]
        cc_m[ml, k] = dp["cc"][ml]; cc_m[ms, k] = dn["cc"][ms]
        sh_m[ml, k] = dp["sh"][ml]; sh_m[ms, k] = dn["sh"][ms]
        st_m[ml, k] = dp["st"][ml]; st_m[ms, k] = dn["st"][ms]

    n_ops = int(ok_m.sum())
    if n_ops < 40:
        return None

    # Trade-level net R under 3 cost models
    nb_m = br_m - cb_m
    nh_m = br_m - ch_m
    nc_m = br_m - cc_m

    br_ops = br_m[ok_m]
    nb_ops = nb_m[ok_m]
    nh_ops = nh_m[ok_m]
    nc_ops = nc_m[ok_m]
    sides_ops = side_mat[ok_m]

    # Long vs Short breakdown (hourly cost)
    ml_ops = sides_ops == 1
    ms_ops = sides_ops == -1
    n_long = int(ml_ops.sum())
    n_short = int(ms_ops.sum())
    r_long = float(nh_ops[ml_ops].mean()) if n_long > 0 else np.nan
    r_short = float(nh_ops[ms_ops].mean()) if n_short > 0 else np.nan

    # Daily portfolio series (1 R/day split equally across K instruments in basket, matching EdgeLab medir_canasta)
    active_days = ok_m.any(axis=1)
    n_days = int(active_days.sum())
    day_nh = np.where(ok_m, nh_m, 0.0).sum(axis=1) / float(K)
    day_nb = np.where(ok_m, nb_m, 0.0).sum(axis=1) / float(K)
    day_nc = np.where(ok_m, nc_m, 0.0).sum(axis=1) / float(K)

    # Monthly aggregation over ALL DESC months where basket has valid calendar coverage
    # Restrict calendar window to first valid trade date..last date
    first_i = int(np.argmax(ok_p.any(axis=1) | ok_n.any(axis=1)))
    d_sub = dates[first_i:]
    ym = d_sub // 100
    u_ym, inv_ym = np.unique(ym, return_inverse=True)
    n_months = len(u_ym)
    if n_months < 24:
        return None

    m_nh = np.bincount(inv_ym, weights=day_nh[first_i:], minlength=n_months)
    m_nb = np.bincount(inv_ym, weights=day_nb[first_i:], minlength=n_months)
    m_nc = np.bincount(inv_ym, weights=day_nc[first_i:], minlength=n_months)

    sh_h = sharpe_ann(m_nh)
    sh_b = sharpe_ann(m_nb)
    sh_c = sharpe_ann(m_nc)

    # Sharpe ex-top-3 months (no3)
    if n_months > 12:
        order_m = np.argsort(m_nh)
        m_no3 = m_nh[order_m[:-3]]
        sh_no3 = sharpe_ann(m_no3)
    else:
        sh_no3 = 0.0

    # 2022-2026 regime
    m_22 = u_ym >= 202201
    r_2022_m = float(m_nh[m_22].mean()) if m_22.sum() >= 6 else np.nan
    sh_2022 = sharpe_ann(m_nh[m_22]) if m_22.sum() >= 6 else np.nan
    op_22_mask = ok_m & (dates[:, None] >= 20220101)
    r_2022_op = float(nh_m[op_22_mask].mean()) if op_22_mask.sum() >= 10 else np.nan

    # Per-asset positive count
    per_sym = {}
    pos_cnt = 0
    for k, sym in enumerate(syms):
        mk = ok_m[:, k]
        if mk.sum() >= 5:
            val = float(nh_m[mk, k].mean())
            per_sym[sym] = round(val, 4)
            if val > 0:
                pos_cnt += 1
        else:
            per_sym[sym] = None

    # Years positive
    yrs = d_sub // 10000
    u_yr, inv_yr = np.unique(yrs, return_inverse=True)
    y_nh = np.bincount(inv_yr, weights=day_nh[first_i:], minlength=len(u_yr))
    yrs_pos = int((y_nh > 0).sum())

    # Risk metrics (prop)
    cum = np.cumsum(day_nh[first_i:])
    peak = np.maximum(0.0, np.maximum.accumulate(cum)) if len(cum) else np.array([0.0])
    mdd = float(np.min(cum - peak)) if len(cum) else 0.0
    worst_day = float(np.min(day_nh[first_i:]))
    worst_month = float(np.min(m_nh))
    pct_months_pos = float((m_nh > 0).mean())

    # ES correlation (daily, monthly, and ES left-tail 5% days!)
    es_sub = es_daily[first_i:]
    fin_es = np.isfinite(es_sub)
    d_nh_sub = day_nh[first_i:]
    if fin_es.sum() > 60 and np.std(d_nh_sub[fin_es]) > 1e-12:
        corr_es_d = float(np.corrcoef(d_nh_sub[fin_es], es_sub[fin_es])[0, 1])
        q05 = np.percentile(es_sub[fin_es], 5.0)
        tail_m = fin_es & (es_sub <= q05)
        if tail_m.sum() >= 20 and np.std(d_nh_sub[tail_m]) > 1e-12:
            corr_es_t5 = float(np.corrcoef(d_nh_sub[tail_m], es_sub[tail_m])[0, 1])
        else:
            corr_es_t5 = 0.0
        m_es = np.bincount(inv_ym, weights=np.where(fin_es, es_sub, 0.0), minlength=n_months)
        corr_es_m = float(np.corrcoef(m_nh, m_es)[0, 1]) if np.std(m_nh) > 1e-12 and np.std(m_es) > 1e-12 else 0.0
    else:
        corr_es_d = corr_es_m = corr_es_t5 = np.nan

    # Exact circular-shift calendar/direction placebo (400 shifts on [first_i:T], Numba-accelerated)
    obs_nh = float(nh_ops.mean())
    T_sub = T - first_i
    s_sub = np.ascontiguousarray(side_mat[first_i:])
    net_p_s = np.ascontiguousarray(br_p[first_i:] - ch_p[first_i:])
    net_n_s = np.ascontiguousarray(br_n[first_i:] - ch_n[first_i:])
    op_s = np.ascontiguousarray(ok_p[first_i:])
    on_s = np.ascontiguousarray(ok_n[first_i:])
    rng = np.random.default_rng(rng_seed)
    shifts = rng.integers(15, max(16, T_sub - 15), size=400).astype(np.int64)
    p_placebo = float(_placebo_circular_njit(s_sub, net_p_s, net_n_s, op_s, on_s, shifts, obs_nh))

    # Block bootstrap monthly p-value (hourly net)
    p_mes = bootstrap_p_mensual(m_nh, n_boot=1000, seed=rng_seed + 17)

    return {
        "id": combo_id,
        "familia": familia,
        **meta,
        "win": win,
        "exec": emode,
        "n_syms": K,
        "ops": n_ops,
        "days": n_days,
        "days_mes": round(n_days / n_months, 2),
        "n_months": n_months,
        "bruto_op": round(float(br_ops.mean()), 4),
        "cost_base_op": round(float(cb_m[ok_m].mean()), 4),
        "cost_hourly_op": round(float(ch_m[ok_m].mean()), 4),
        "cost_curr_op": round(float(cc_m[ok_m].mean()), 4),
        "net_base_op": round(float(nb_ops.mean()), 4),
        "net_hourly_op": round(obs_nh, 4),
        "net_curr_op": round(float(nc_ops.mean()), 4),
        "R_mes_hourly": round(float(m_nh.mean()), 4),
        "R_mes_base": round(float(m_nb.mean()), 4),
        "R_mes_curr": round(float(m_nc.mean()), 4),
        "sh_hourly": round(sh_h, 3),
        "sh_base": round(sh_b, 3),
        "sh_curr": round(sh_c, 3),
        "sh_no3": round(sh_no3, 3),
        "r_2022_op": None if np.isnan(r_2022_op) else round(r_2022_op, 4),
        "r_2022_mes": None if np.isnan(r_2022_m) else round(r_2022_m, 4),
        "sh_2022": None if np.isnan(sh_2022) else round(sh_2022, 3),
        "n_long": n_long,
        "r_long": None if np.isnan(r_long) else round(r_long, 4),
        "n_short": n_short,
        "r_short": None if np.isnan(r_short) else round(r_short, 4),
        "frac_long": round(n_long / max(n_ops, 1), 3),
        "p_mes": round(p_mes, 4),
        "p_placebo": round(p_placebo, 4),
        "corr_es_d": None if np.isnan(corr_es_d) else round(corr_es_d, 3),
        "corr_es_m": None if np.isnan(corr_es_m) else round(corr_es_m, 3),
        "corr_es_tail5": None if np.isnan(corr_es_t5) else round(corr_es_t5, 3),
        "worst_day_R": round(worst_day, 3),
        "worst_month_R": round(worst_month, 3),
        "mdd_R": round(mdd, 3),
        "pct_months_pos": round(pct_months_pos, 3),
        "syms_pos": f"{pos_cnt}/{K}",
        "yrs_pos": f"{yrs_pos}/{len(u_yr)}",
        "avg_shots": round(float(sh_m[ok_m].mean()), 2),
        "stop_rate": round(float((st_m[ok_m] > 0).mean()), 3),
        "per_sym": per_sym,
    }


# ---------------------------------------------------------------------------
# Main Pipeline
# ---------------------------------------------------------------------------
def main() -> None:
    t0 = time.time()
    print(f"[{FAMILIA}] Starting DESC-only sweep (HOLDOUT_PRIMERA_SESION={HOLDOUT_PRIMERA_SESION})...")
    print(f"Resolved DATA_DIR = {DATA_DIR} (exists={DATA_DIR.exists()})")

    # 1. Load CBOE & Calendar (strictly < 2026-10-01)
    cboe = pd.read_parquet(DATA_DIR / "cboe_volatility_daily.parquet")
    cboe.index = pd.to_datetime(cboe["date"] if "date" in cboe.columns else cboe.index).tz_localize(None)
    cboe = cboe[cboe.index < pd.Timestamp("2026-10-01")].sort_index()
    # Keep only DESC dates for CBOE too (zero REP/HOLDOUT read)
    cboe_fe = (cboe.index.year * 10000 + cboe.index.month * 100 + cboe.index.day).to_numpy(np.int64)
    cboe = cboe.loc[[a5_bloque(int(f)) == "DESC" for f in cboe_fe]].copy()

    # 2. Load ES strictly DESC for benchmark correlation ONLY
    print("Loading ES benchmark (DESC only)...")
    es_data = cargar_m1_desc("ES")
    es_s = es_data["S"]
    es_ret_s = pd.Series(
        np.where(es_s["limpia"].to_numpy(bool), es_s["c_rat"].pct_change().to_numpy(np.float64), np.nan),
        index=es_data["fechas"],
    )
    del es_data
    gc.collect()

    # 3. Load all 9 non-equity symbols & precompute 4 windows x 6 exec modes x 2 sides
    sym_meta: dict[str, dict[str, Any]] = {}
    raw_precomp: dict[tuple[str, str, str, int], dict[str, Any]] = {}
    all_dates_set: set[int] = set()

    for sym in NON_EQ:
        ts = time.time()
        dat = cargar_m1_desc(sym)
        fechas = dat["fechas"]
        S = dat["S"]
        all_dates_set.update(int(x) for x in fechas)
        O, H, L, C, V = dat["O"], dat["H"], dat["L"], dat["C"], dat["V"]
        atr20 = S["atr20"].to_numpy(np.float64)
        limpia = S["limpia"].to_numpy(bool)

        # Compute current-era (2024-2026 DESC) median relative bps & fric/atr per window
        m_cur = (fechas >= 20240101) & limpia & np.isfinite(atr20) & (atr20 > 0) & (S["c_raw"].to_numpy(np.float64) > 0)
        c_raw_arr = S["c_raw"].to_numpy(np.float64)

        for wname, (w_a, w_b) in WINDOWS.items():
            i0 = w_a - M0
            i1 = w_b - M0
            fb_pts = fric_pts(sym, wname, "base")
            fh_pts = fric_pts(sym, wname, "hourly")
            cur_bps = float(np.median(fh_pts / c_raw_arr[m_cur])) if m_cur.any() else 0.0
            cur_fatr = float(np.median(fh_pts / atr20[m_cur])) if m_cur.any() else 0.0

            for emode in EXEC_MODES:
                for lado in (1, -1):
                    if emode == "FIJA_S15":
                        br, rk, sh, st, pe = _sim_window_fija(O, H, L, C, atr20, limpia, i0, i1, lado, 1.5, 1)
                    elif emode == "FIJA_S10":
                        br, rk, sh, st, pe = _sim_window_fija(O, H, L, C, atr20, limpia, i0, i1, lado, 1.0, 1)
                    elif emode == "REENT_S10":
                        br, rk, sh, st, pe = _sim_window_fija(O, H, L, C, atr20, limpia, i0, i1, lado, 1.0, 2)
                    elif emode == "RUPTURA_OR30":
                        br, rk, sh, st, pe = _sim_window_trigger(O, H, L, C, V, atr20, limpia, i0, i1, lado, 1, 1)
                    elif emode == "GIRO_PB":
                        br, rk, sh, st, pe = _sim_window_trigger(O, H, L, C, V, atr20, limpia, i0, i1, lado, 2, 2)
                    else:
                        br, rk, sh, st, pe = _sim_window_trigger(O, H, L, C, V, atr20, limpia, i0, i1, lado, 3, 2)

                    ok = np.isfinite(br) & np.isfinite(rk) & (rk > 0) & (sh > 0)
                    cb = np.where(ok, (sh * fb_pts) / np.where(ok, rk, 1.0), 0.0)
                    ch = np.where(ok, (sh * fh_pts) / np.where(ok, rk, 1.0), 0.0)
                    # Conservative current-era friction: max(actual hourly pts, cur_bps * entry_px, cur_fatr * atr20)
                    fc_pts = np.maximum(fh_pts, np.maximum(cur_bps * np.where(np.isfinite(pe), pe, 0.0), cur_fatr * np.where(np.isfinite(atr20), atr20, 0.0)))
                    cc = np.where(ok, (sh * fc_pts) / np.where(ok, rk, 1.0), 0.0)
                    raw_precomp[(sym, wname, emode, lado)] = dict(
                        fechas=fechas, ok=ok, br=br, cb=cb, ch=ch, cc=cc, sh=sh.astype(np.float64), st=st.astype(np.float64)
                    )

        sym_meta[sym] = dict(fechas=fechas, S=S)
        del dat, O, H, L, C, V
        gc.collect()
        print(f"  {sym}: {len(fechas)} DESC sessions precomputed in {time.time() - ts:.1f}s")

    # 4. Build unified DESC date grid (2008-01-01 to 2026-09-30 DESC)
    master_dates = np.array(sorted(d for d in all_dates_set if d >= 20080101), dtype=np.int64)
    T = len(master_dates)
    es_daily = es_ret_s.reindex(master_dates).to_numpy(np.float64)
    print(f"Master DESC grid: {T} dates ({master_dates[0]} .. {master_dates[-1]})")

    # Reindex precomputed execution arrays onto master_dates
    precomp: dict[tuple[str, str, str, int], dict[str, np.ndarray]] = {}
    for key, val in raw_precomp.items():
        pos = np.searchsorted(master_dates, val["fechas"])
        in_grid = (pos < T) & (master_dates[np.minimum(pos, T - 1)] == val["fechas"])
        p_ok = pos[in_grid]
        out_d = {
            "ok": np.zeros(T, dtype=bool),
            "br": np.zeros(T, dtype=np.float64),
            "cb": np.zeros(T, dtype=np.float64),
            "ch": np.zeros(T, dtype=np.float64),
            "cc": np.zeros(T, dtype=np.float64),
            "sh": np.zeros(T, dtype=np.float64),
            "st": np.zeros(T, dtype=np.float64),
        }
        for k2 in out_d:
            out_d[k2][p_ok] = val[k2][in_grid]
        precomp[key] = out_d
    del raw_precomp
    gc.collect()

    # 5. Build Strictly Causal Daily Feature Matrices [T, 9] (all shifted by >= 1 session)
    dt_idx = pd.to_datetime(master_dates.astype(str), format="%Y%m%d")
    months = dt_idx.month.to_numpy(np.int32)

    # Exact business-day position from start/end of month using real weekdays (deterministic calendar)
    pos_ini = np.zeros(T, dtype=np.int32)
    pos_fin = np.zeros(T, dtype=np.int32)
    cal_memo: dict[tuple[int, int], list[int]] = {}
    for i, f in enumerate(master_dates):
        y, m = int(f) // 10000, int(f) // 100 % 100
        if (y, m) not in cal_memo:
            d0 = dt.date(y, m, 1)
            d1 = dt.date(y + (m == 12), (m % 12) + 1, 1) - dt.timedelta(days=1)
            hs = []
            cur = d0
            while cur <= d1:
                if cur.weekday() < 5:
                    hs.append(cur.year * 10000 + cur.month * 100 + cur.day)
                cur += dt.timedelta(days=1)
            cal_memo[(y, m)] = hs
        hs = cal_memo[(y, m)]
        k = int(np.searchsorted(hs, int(f)))
        pos_ini[i] = k + 1
        pos_fin[i] = len(hs) - k

    # Align CBOE strictly causally (last close strictly < trade_date, within <= 7 calendar days)
    cboe_dates = cboe.index.to_numpy()
    t_master = dt_idx.to_numpy()
    k_cb = np.searchsorted(cboe_dates, t_master, side="left") - 1
    cb_gap = (t_master - cboe_dates[np.maximum(k_cb, 0)]) / np.timedelta64(1, "D")
    cb_ok = (k_cb >= 0) & (cb_gap <= 7.0)

    def get_cboe_prev(col: str) -> np.ndarray:
        arr = pd.to_numeric(cboe[col], errors="coerce").ffill().to_numpy(np.float64)
        return np.where(cb_ok, arr[np.maximum(k_cb, 0)], np.nan)

    vix_prev = get_cboe_prev("vix_close")
    vix9d_prev = get_cboe_prev("vix9d_close")
    gvz_prev = get_cboe_prev("gvz_close")
    gvz_ivr_prev = get_cboe_prev("gvz_ivr_252_prev_close")
    dtb3_prev = get_cboe_prev("risk_free_dtb3_prev")
    # CBOE derived causal states (computed on cboe DESC series, then lagged to trade_date)
    cboe_vix = pd.to_numeric(cboe["vix_close"], errors="coerce")
    cboe_vix_sma20 = cboe_vix.rolling(20, min_periods=10).mean()
    cboe_gvz = pd.to_numeric(cboe["gvz_close"], errors="coerce")
    cboe_gvz_sma20 = cboe_gvz.rolling(20, min_periods=10).mean()
    cboe_dtb3 = pd.to_numeric(cboe["risk_free_dtb3_prev"], errors="coerce").ffill()
    cboe_dtb3_d20 = cboe_dtb3 - cboe_dtb3.shift(20)
    cboe_dtb3_d63 = cboe_dtb3 - cboe_dtb3.shift(63)

    def map_cboe_ser(ser: pd.Series) -> np.ndarray:
        arr = ser.to_numpy(np.float64)
        return np.where(cb_ok, arr[np.maximum(k_cb, 0)], np.nan)

    vix_sma20_p = map_cboe_ser(cboe_vix_sma20)
    gvz_sma20_p = map_cboe_ser(cboe_gvz_sma20)
    dtb3_d20_p = map_cboe_ser(cboe_dtb3_d20)
    dtb3_d63_p = map_cboe_ser(cboe_dtb3_d63)
    rf_daily_p = np.clip(np.nan_to_num(dtb3_prev, nan=0.0) / 252.0, 0.0, 0.001)

    # Per-symbol causal daily matrices [T, 9]
    K_ALL = len(NON_EQ)
    sym_idx = {s: i for i, s in enumerate(NON_EQ)}
    feats: dict[str, np.ndarray] = {
        k: np.full((T, K_ALL), np.nan, dtype=np.float64)
        for k in ("r5", "r10", "r21", "r63", "r126", "vol20", "atr20", "atr5", "voln", "voln_p50", "c_rat_prev", "fric_atr_full", "fric_atr_ny")
    }

    for k, sym in enumerate(NON_EQ):
        S = sym_meta[sym]["S"]
        fe = sym_meta[sym]["fechas"]
        c_rat = pd.Series(S["c_rat"].to_numpy(np.float64), index=fe)
        ret1 = c_rat.pct_change().clip(-0.20, 0.20)
        # All shifted by 1 so date t sees ONLY up to t-1 close!
        r5 = (c_rat / c_rat.shift(5) - 1.0).shift(1)
        r10 = (c_rat / c_rat.shift(10) - 1.0).shift(1)
        r21 = (c_rat / c_rat.shift(21) - 1.0).shift(1)
        r63 = (c_rat / c_rat.shift(63) - 1.0).shift(1)
        r126 = (c_rat / c_rat.shift(126) - 1.0).shift(1)
        vol20 = ret1.rolling(20, min_periods=10).std().shift(1)

        pos = np.searchsorted(master_dates, fe)
        in_g = (pos < T) & (master_dates[np.minimum(pos, T - 1)] == fe)
        p_ok = pos[in_g]

        feats["r5"][p_ok, k] = r5.to_numpy(np.float64)[in_g]
        feats["r10"][p_ok, k] = r10.to_numpy(np.float64)[in_g]
        feats["r21"][p_ok, k] = r21.to_numpy(np.float64)[in_g]
        feats["r63"][p_ok, k] = r63.to_numpy(np.float64)[in_g]
        feats["r126"][p_ok, k] = r126.to_numpy(np.float64)[in_g]
        feats["vol20"][p_ok, k] = vol20.to_numpy(np.float64)[in_g]
        feats["atr20"][p_ok, k] = S["atr20"].to_numpy(np.float64)[in_g]
        feats["atr5"][p_ok, k] = S["atr5"].to_numpy(np.float64)[in_g]
        feats["voln"][p_ok, k] = S["voln"].to_numpy(np.float64)[in_g]
        feats["voln_p50"][p_ok, k] = S["voln_p50"].to_numpy(np.float64)[in_g]
        feats["c_rat_prev"][p_ok, k] = c_rat.shift(1).to_numpy(np.float64)[in_g]

        a20 = feats["atr20"][:, k]
        feats["fric_atr_full"][:, k] = np.where(a20 > 1e-12, fric_pts(sym, "FULL", "hourly") / a20, np.nan)
        feats["fric_atr_ny"][:, k] = np.where(a20 > 1e-12, fric_pts(sym, "NY_CORE", "hourly") / a20, np.nan)

    # Copper / Gold (ID11) causal series on master_dates (strictly D-1!)
    hg_p = feats["c_rat_prev"][:, sym_idx["HG"]]
    gc_p = feats["c_rat_prev"][:, sym_idx["GC"]]
    log_hggc = pd.Series(np.where((hg_p > 0) & (gc_p > 0), np.log(hg_p / gc_p), np.nan))
    hggc_z10 = ((log_hggc - log_hggc.rolling(10, min_periods=7).mean()) / log_hggc.rolling(10, min_periods=7).std()).to_numpy(np.float64)
    hggc_z20 = ((log_hggc - log_hggc.rolling(20, min_periods=12).mean()) / log_hggc.rolling(20, min_periods=12).std()).to_numpy(np.float64)
    hggc_r20 = (log_hggc - log_hggc.shift(20)).to_numpy(np.float64)
    hggc_r63 = (log_hggc - log_hggc.shift(63)).to_numpy(np.float64)

    # Common filter masks [T, 9]
    flt_all = np.ones((T, K_ALL), dtype=bool)
    flt_volexp = (feats["atr5"] > feats["atr20"]) & np.isfinite(feats["atr5"]) & np.isfinite(feats["atr20"])
    flt_volhigh = (feats["voln"] >= feats["voln_p50"]) & np.isfinite(feats["voln"]) & np.isfinite(feats["voln_p50"])
    flt_cost_ok = (feats["fric_atr_full"] <= 0.06) & np.isfinite(feats["fric_atr_full"])

    FILTERS = {
        "ALL": flt_all,
        "VOL_EXP": flt_volexp,
        "VOL_HIGH": flt_volhigh,
        "COST_OK": flt_cost_ok,
    }

    BASKETS = {
        "ALL9":      ["ZN", "ZB", "GC", "SI", "HG", "CL", "NG", "6E", "6B"],
        "BONOS_MET": ["ZN", "ZB", "GC", "SI", "HG"],
        "COMMOD5":   ["GC", "SI", "HG", "CL", "NG"],
        "MET3":      ["GC", "SI", "HG"],
        "MET2":      ["GC", "SI"],
        "ENE2":      ["CL", "NG"],
        "BONOS2":    ["ZN", "ZB"],
        "BONOS_GC":  ["ZN", "ZB", "GC"],
        "FX2":       ["6E", "6B"],
        "ID11_4":    ["ZN", "ZB", "6E", "6B"],
        "MACRO6":    ["ZN", "ZB", "6E", "6B", "CL", "HG"],
        "ESTAC_V2":  ["GC", "SI", "CL"],
    }

    # Pre-build base signal matrices [T, 9] in {-1, 0, +1}
    mom_med = 0.5 * feats["r21"] + 0.5 * feats["r63"]
    mom_fast = 0.5 * feats["r10"] + 0.5 * feats["r21"]
    rf_42 = rf_daily_p[:, None] * 42.0
    mom_v4 = mom_med - rf_42
    mom_z = mom_med / np.clip(feats["vol20"] * math.sqrt(42.0), 1e-4, None)
    mom_unam = np.sign(feats["r21"]) + np.sign(feats["r63"]) + np.sign(feats["r126"])

    # Cross-sectional rank momentum (top-2 long / bottom-2 short across ALL9 or COMMOD5)
    def make_xs_mom(sub_syms: list[str], k_pick: int = 2) -> np.ndarray:
        out = np.zeros((T, K_ALL), dtype=np.int8)
        cols = [sym_idx[s] for s in sub_syms]
        sc = mom_med[:, cols] / np.clip(feats["vol20"][:, cols], 1e-4, None)
        for i in range(T):
            row = sc[i]
            ok = np.flatnonzero(np.isfinite(row))
            if len(ok) >= 2 * k_pick:
                ord_i = ok[np.argsort(row[ok])]
                for lo_j in ord_i[:k_pick]:
                    out[i, cols[lo_j]] = -1
                for hi_j in ord_i[-k_pick:]:
                    out[i, cols[hi_j]] = 1
        return out

    sig_xs_all9 = make_xs_mom(BASKETS["ALL9"], 2)
    sig_xs_comm = make_xs_mom(BASKETS["COMMOD5"], 2)

    # Physical seasonality matrices
    sig_estac_l = np.zeros((T, K_ALL), dtype=np.int8)
    sig_estac_ls = np.zeros((T, K_ALL), dtype=np.int8)
    for s, m_on, m_off in [
        ("GC", (8, 12, 1), (3, 9)),
        ("SI", (8, 12, 1), (3, 9)),
        ("HG", (12, 1, 2, 3, 4), (6, 9)),
        ("CL", (2, 3, 4, 5), (9, 10, 11)),
        ("NG", (9, 10, 11), (1, 2)),
    ]:
        k = sym_idx[s]
        on = np.isin(months, m_on)
        off = np.isin(months, m_off)
        sig_estac_l[on, k] = 1
        sig_estac_ls[on, k] = 1
        sig_estac_ls[off, k] = -1

    # ID11 HG/GC macro direction matrix [T, 9]
    # HG/GC rising (+1 reflation) -> Short ZN/ZB, Long 6E/6B/CL/HG
    hggc_sens = np.zeros(K_ALL, dtype=np.int8)
    for s in ("ZN", "ZB"): hggc_sens[sym_idx[s]] = -1
    for s in ("6E", "6B", "CL", "HG"): hggc_sens[sym_idx[s]] = 1

    def make_hggc_sig(arr: np.ndarray, thr: float) -> np.ndarray:
        sgn = np.where(np.isfinite(arr) & (np.abs(arr) > thr), np.sign(arr), 0.0).astype(np.int8)
        return (sgn[:, None] * hggc_sens[None, :]).astype(np.int8)

    sig_hggc_z20_05 = make_hggc_sig(hggc_z20, 0.5)
    sig_hggc_z20_10 = make_hggc_sig(hggc_z20, 1.0)
    sig_hggc_z10_05 = make_hggc_sig(hggc_z10, 0.5)
    sig_hggc_r20 = make_hggc_sig(hggc_r20, 0.0)
    sig_hggc_r63 = make_hggc_sig(hggc_r63, 0.0)

    # DTB3 rate-cycle matrix: rising short rates -> Short bonds/gold/silver/FX, Long oil; falling -> Long bonds/gold/silver/FX
    dtb3_sens = np.zeros(K_ALL, dtype=np.int8)
    for s in ("ZN", "ZB", "GC", "SI", "6E", "6B"): dtb3_sens[sym_idx[s]] = -1
    for s in ("CL", "HG"): dtb3_sens[sym_idx[s]] = 1

    def make_dtb3_sig(arr: np.ndarray, thr: float) -> np.ndarray:
        sgn = np.where(np.isfinite(arr) & (np.abs(arr) > thr), np.sign(arr), 0.0).astype(np.int8)
        return (sgn[:, None] * dtb3_sens[None, :]).astype(np.int8)

    # risk_free_dtb3_prev is stored in decimal units (0.04 = 4%): 5 bps = 0.0005, 10 bps = 0.0010
    sig_dtb3_20 = make_dtb3_sig(dtb3_d20_p, 0.0005)
    sig_dtb3_63 = make_dtb3_sig(dtb3_d63_p, 0.0010)

    # Equity vol stress -> Safe haven (Long ZN, ZB, GC; Short CL, HG, 6E, 6B)
    vix_ratio = np.where((vix_prev > 0) & np.isfinite(vix9d_prev), vix9d_prev / vix_prev, np.nan)
    stress_on = (vix_ratio > 1.0) | ((vix_prev > vix_sma20_p) & np.isfinite(vix_sma20_p))
    calm_on = (vix_ratio < 0.95) & np.isfinite(vix_ratio)
    sig_vix_safe = np.zeros((T, K_ALL), dtype=np.int8)
    for s in ("ZN", "ZB", "GC"): sig_vix_safe[stress_on, sym_idx[s]] = 1
    for s in ("CL", "HG", "6E", "6B"): sig_vix_safe[stress_on, sym_idx[s]] = -1
    sig_vix_calm = np.zeros((T, K_ALL), dtype=np.int8)
    for s in ("CL", "HG", "SI", "6E", "6B"): sig_vix_calm[calm_on, sym_idx[s]] = 1

    # GVZ gold-vol expansion in trend (positive spot-vol correlation in precious metals!)
    gvz_exp = (gvz_prev > gvz_sma20_p) & np.isfinite(gvz_prev) & np.isfinite(gvz_sma20_p)
    sig_gvz_met = np.zeros((T, K_ALL), dtype=np.int8)
    for s in ("GC", "SI"):
        k = sym_idx[s]
        sig_gvz_met[:, k] = np.where(gvz_exp & np.isfinite(mom_med[:, k]), np.sign(mom_med[:, k]), 0).astype(np.int8)

    # Helper to apply direction restriction & filter
    def apply_dir_flt(raw_sig: np.ndarray, direction: str, flt_name: str, basket_syms: list[str]) -> np.ndarray:
        cols = [sym_idx[s] for s in basket_syms]
        sub = raw_sig[:, cols].copy()
        if direction == "L":
            sub[sub < 0] = 0
        elif direction == "S":
            sub[sub > 0] = 0
        f_sub = FILTERS[flt_name][:, cols]
        sub[~f_sub] = 0
        return sub

    # -----------------------------------------------------------------------
    # 6. Build Structured Sweep Catalog (~450-500 Combinations)
    # -----------------------------------------------------------------------
    tasks: list[tuple[str, str, dict[str, Any], list[str], np.ndarray, str, str]] = []

    def add_task(familia: str, sig_name: str, basket: str, direction: str, flt: str, win: str, emode: str, raw_sig: np.ndarray) -> None:
        cid = f"{familia}__{sig_name}__{basket}__{direction}__{flt}__{win}__{emode}"
        syms = BASKETS[basket]
        smat = apply_dir_flt(raw_sig, direction, flt, syms)
        tasks.append((cid, familia, dict(signal=sig_name, basket=basket, dir=direction, flt=flt), syms, smat, win, emode))

    # --- F1: MOM_ACTIVO (FAM_BONOS_METALES_MOM_ACTIVO & Multi-Horizon CME Translation) ---
    sig_mom_med = np.where(np.isfinite(mom_med), np.sign(mom_med), 0).astype(np.int8)
    sig_mom_v4 = np.where(np.isfinite(mom_v4), np.sign(mom_v4), 0).astype(np.int8)
    sig_mom_fast = np.where(np.isfinite(mom_fast), np.sign(mom_fast), 0).astype(np.int8)
    sig_mom_z05 = np.where(np.isfinite(mom_z) & (np.abs(mom_z) > 0.5), np.sign(mom_z), 0).astype(np.int8)
    sig_mom_unam = np.where(np.isfinite(mom_unam) & (np.abs(mom_unam) == 3), np.sign(mom_unam), 0).astype(np.int8)

    # Core grid across windows, baskets, directions (LS/L/S)
    for sname, sarr in [("MOM_MED", sig_mom_med), ("MOM_V4", sig_mom_v4), ("MOM_Z05", sig_mom_z05), ("MOM_UNAM", sig_mom_unam)]:
        for bsk in ("ALL9", "BONOS_MET", "COMMOD5"):
            for direc in ("LS", "L", "S"):
                for win in ("FULL", "LON_NY", "NY_CORE"):
                    add_task("F1_MOM_ACTIVO", sname, bsk, direc, "ALL", win, "FIJA_S15", sarr)

    # Sub-baskets & US_SES & FAST momentum
    for bsk in ("MET3", "ENE2", "BONOS2", "FX2"):
        for direc in ("LS", "L", "S"):
            for win in ("FULL", "NY_CORE"):
                add_task("F1_MOM_ACTIVO", "MOM_MED", bsk, direc, "ALL", win, "FIJA_S15", sig_mom_med)

    for bsk in ("ALL9", "BONOS_MET", "COMMOD5"):
        for win in ("FULL", "NY_CORE", "US_SES"):
            add_task("F1_MOM_ACTIVO", "MOM_FAST", bsk, "LS", "ALL", win, "FIJA_S15", sig_mom_fast)

    # Volatility / Cost filters on F1
    for bsk in ("ALL9", "BONOS_MET", "BONOS2", "COMMOD5"):
        for flt in ("VOL_EXP", "VOL_HIGH", "COST_OK"):
            for win in ("FULL", "NY_CORE"):
                add_task("F1_MOM_ACTIVO", "MOM_MED", bsk, "LS", flt, win, "FIJA_S15", sig_mom_med)
                add_task("F1_MOM_ACTIVO", "MOM_MED", bsk, "L", flt, win, "FIJA_S15", sig_mom_med)

    # Intraday Triggers + REENT on F1
    for bsk in ("ALL9", "BONOS_MET", "COMMOD5"):
        for emode in ("FIJA_S10", "REENT_S10", "RUPTURA_OR30", "GIRO_PB", "VWAP_RECL"):
            for win in ("FULL", "LON_NY", "NY_CORE"):
                add_task("F1_MOM_ACTIVO", "MOM_MED", bsk, "LS", "ALL", win, emode, sig_mom_med)
                if bsk in ("ALL9", "BONOS_MET") and win in ("FULL", "NY_CORE"):
                    add_task("F1_MOM_ACTIVO", "MOM_MED", bsk, "L", "ALL", win, emode, sig_mom_med)

    # Cross-sectional neutral momentum (L2/S2)
    for sname, sarr, bsk in [("XS_ALL9", sig_xs_all9, "ALL9"), ("XS_COMM5", sig_xs_comm, "COMMOD5")]:
        for win in ("FULL", "LON_NY", "NY_CORE", "US_SES"):
            for emode in ("FIJA_S15", "REENT_S10", "RUPTURA_OR30", "GIRO_PB"):
                add_task("F1_MOM_ACTIVO", sname, bsk, "LS", "ALL", win, emode, sarr)

    # --- F2: ESTAC_COMMOD (FAM_ESTAC_METALES_ENERGIA) ---
    sig_estac_l_tr = np.where((sig_estac_l == 1) & (sig_mom_med == 1), 1, 0).astype(np.int8)
    sig_estac_ls_tr = np.where((sig_estac_ls != 0) & (sig_estac_ls == sig_mom_med), sig_estac_ls, 0).astype(np.int8)

    for sname, sarr, bsk, direc in [
        ("ESTAC_V2", sig_estac_l, "ESTAC_V2", "L"),
        ("ESTAC_5L", sig_estac_l, "COMMOD5", "L"),
        ("ESTAC_5LS", sig_estac_ls, "COMMOD5", "LS"),
        ("ESTAC_V2_TR", sig_estac_l_tr, "ESTAC_V2", "L"),
        ("ESTAC_5LS_TR", sig_estac_ls_tr, "COMMOD5", "LS"),
        ("ESTAC_MET2", sig_estac_l, "MET2", "L"),
        ("ESTAC_ENE2", sig_estac_ls, "ENE2", "LS"),
    ]:
        for win in ("FULL", "LON_NY", "NY_CORE", "US_SES"):
            for emode in ("FIJA_S15", "FIJA_S10", "REENT_S10", "RUPTURA_OR30", "GIRO_PB", "VWAP_RECL"):
                if sname in ("ESTAC_MET2", "ESTAC_ENE2") and emode not in ("FIJA_S15", "REENT_S10", "RUPTURA_OR30"):
                    continue
                add_task("F2_ESTAC_COMMOD", sname, bsk, direc, "ALL", win, emode, sarr)

    for flt in ("VOL_EXP", "VOL_HIGH"):
        for win in ("FULL", "NY_CORE"):
            add_task("F2_ESTAC_COMMOD", "ESTAC_V2", "ESTAC_V2", "L", flt, win, "FIJA_S15", sig_estac_l)
            add_task("F2_ESTAC_COMMOD", "ESTAC_5LS", "COMMOD5", "LS", flt, win, "FIJA_S15", sig_estac_ls)

    # --- F3: ID11_HGGC (Copper/Gold Macro Barometer) ---
    for sname, sarr in [
        ("HGGC_Z20_05", sig_hggc_z20_05),
        ("HGGC_Z20_10", sig_hggc_z20_10),
        ("HGGC_Z10_05", sig_hggc_z10_05),
        ("HGGC_R20", sig_hggc_r20),
        ("HGGC_R63", sig_hggc_r63),
    ]:
        for bsk in ("ID11_4", "BONOS2", "FX2", "MACRO6"):
            for win in ("FULL", "LON_NY", "NY_CORE"):
                add_task("F3_ID11_HGGC", sname, bsk, "LS", "ALL", win, "FIJA_S15", sarr)

    for bsk in ("ID11_4", "BONOS2", "MACRO6"):
        for direc in ("L", "S"):
            for win in ("FULL", "NY_CORE"):
                add_task("F3_ID11_HGGC", "HGGC_Z20_05", bsk, direc, "ALL", win, "FIJA_S15", sig_hggc_z20_05)
                add_task("F3_ID11_HGGC", "HGGC_R20", bsk, direc, "ALL", win, "FIJA_S15", sig_hggc_r20)

    for flt in ("VOL_HIGH", "COST_OK"):
        for bsk in ("ID11_4", "BONOS2"):
            for win in ("FULL", "NY_CORE"):
                add_task("F3_ID11_HGGC", "HGGC_Z20_05", bsk, "LS", flt, win, "FIJA_S15", sig_hggc_z20_05)
                add_task("F3_ID11_HGGC", "HGGC_R20", bsk, "LS", flt, win, "FIJA_S15", sig_hggc_r20)

    for emode in ("FIJA_S10", "REENT_S10", "RUPTURA_OR30", "GIRO_PB"):
        for win in ("FULL", "NY_CORE"):
            add_task("F3_ID11_HGGC", "HGGC_Z20_05", "ID11_4", "LS", "ALL", win, emode, sig_hggc_z20_05)
            add_task("F3_ID11_HGGC", "HGGC_R20", "ID11_4", "LS", "ALL", win, emode, sig_hggc_r20)

    # --- F4: TESOROS_EOM (Month-End Duration Extension & Spillover) ---
    sig_eom2 = np.broadcast_to((pos_fin <= 2).astype(np.int8)[:, None], (T, K_ALL)).copy()
    sig_eom3 = np.broadcast_to((pos_fin <= 3).astype(np.int8)[:, None], (T, K_ALL)).copy()
    sig_eom_t2 = np.broadcast_to((pos_fin == 2).astype(np.int8)[:, None], (T, K_ALL)).copy()
    sig_eom2_ls = np.broadcast_to(np.where(pos_fin <= 2, 1, np.where(pos_ini <= 2, -1, 0)).astype(np.int8)[:, None], (T, K_ALL)).copy()
    sig_eom2_dip = np.where((sig_eom2 == 1) & (feats["r5"] < 0) & np.isfinite(feats["r5"]), 1, 0).astype(np.int8)
    sig_eom2_tr = np.where((sig_eom2 == 1) & (sig_mom_med == 1), 1, 0).astype(np.int8)

    for sname, sarr, direc in [
        ("EOM_2D", sig_eom2, "L"),
        ("EOM_3D", sig_eom3, "L"),
        ("EOM_T2", sig_eom_t2, "L"),
        ("EOM_2D_LS", sig_eom2_ls, "LS"),
        ("EOM_2D_DIP", sig_eom2_dip, "L"),
        ("EOM_2D_TR", sig_eom2_tr, "L"),
    ]:
        for bsk in ("BONOS2", "BONOS_GC", "FX2"):
            if sname in ("EOM_T2", "EOM_2D_DIP", "EOM_2D_TR") and bsk == "FX2":
                continue
            for win in ("FULL", "LON_NY", "NY_CORE", "US_SES"):
                add_task("F4_TESOROS_EOM", sname, bsk, direc, "ALL", win, "FIJA_S15", sarr)

    for flt in ("COST_OK", "VOL_HIGH", "VOL_EXP"):
        for sname, sarr in [("EOM_2D", sig_eom2), ("EOM_3D", sig_eom3), ("EOM_T2", sig_eom_t2)]:
            for win in ("FULL", "NY_CORE"):
                add_task("F4_TESOROS_EOM", sname, "BONOS2", "L", flt, win, "FIJA_S15", sarr)

    for emode in ("FIJA_S10", "REENT_S10", "RUPTURA_OR30", "GIRO_PB", "VWAP_RECL"):
        for win in ("FULL", "NY_CORE"):
            add_task("F4_TESOROS_EOM", "EOM_2D", "BONOS2", "L", "ALL", win, emode, sig_eom2)
            add_task("F4_TESOROS_EOM", "EOM_2D", "BONOS2", "L", "COST_OK", win, emode, sig_eom2)

    # --- F5: MACRO_TASAS_VOL (DTB3 Cycle + VIX Stress/Carry + GVZ Expansion) ---
    for sname, sarr, bsks, dirs in [
        ("DTB3_20", sig_dtb3_20, ("BONOS2", "BONOS_GC", "FX2", "ALL9"), ("LS", "L", "S")),
        ("DTB3_63", sig_dtb3_63, ("BONOS2", "BONOS_GC", "FX2", "ALL9"), ("LS", "L", "S")),
        ("VIX_SAFE", sig_vix_safe, ("BONOS_GC", "ALL9", "BONOS2"), ("LS", "L")),
        ("VIX_CALM", sig_vix_calm, ("COMMOD5", "FX2"), ("L",)),
        ("GVZ_MET", sig_gvz_met, ("MET2",), ("LS", "L")),
    ]:
        for bsk in bsks:
            for direc in dirs:
                for win in ("FULL", "LON_NY", "NY_CORE"):
                    if sname in ("DTB3_20", "DTB3_63") and direc in ("L", "S") and win == "LON_NY":
                        continue
                    add_task("F5_MACRO_TASAS_VOL", sname, bsk, direc, "ALL", win, "FIJA_S15", sarr)

    for emode in ("REENT_S10", "RUPTURA_OR30", "GIRO_PB"):
        for win in ("FULL", "NY_CORE"):
            add_task("F5_MACRO_TASAS_VOL", "DTB3_63", "BONOS_GC", "LS", "ALL", win, emode, sig_dtb3_63)
            add_task("F5_MACRO_TASAS_VOL", "DTB3_63", "ALL9", "LS", "COST_OK", win, emode, sig_dtb3_63)
            add_task("F5_MACRO_TASAS_VOL", "GVZ_MET", "MET2", "LS", "ALL", win, emode, sig_gvz_met)

    # --- F6: COMBO_SINERGIA (Multi-Factor Alignment & Voting across Validated Swings) ---
    sig_mom_hggc = np.where((sig_mom_med != 0) & (sig_mom_med == sig_hggc_r20), sig_mom_med, 0).astype(np.int8)
    sig_mom_dtb3 = np.where((sig_mom_med != 0) & (sig_mom_med == sig_dtb3_63), sig_mom_med, 0).astype(np.int8)
    vote_sum = sig_mom_med.astype(np.int16) + sig_estac_ls.astype(np.int16) + sig_hggc_z20_05.astype(np.int16) + sig_dtb3_63.astype(np.int16)
    sig_vote1 = np.where(vote_sum >= 1, 1, np.where(vote_sum <= -1, -1, 0)).astype(np.int8)
    sig_vote2 = np.where(vote_sum >= 2, 1, np.where(vote_sum <= -2, -1, 0)).astype(np.int8)

    for sname, sarr, bsks in [
        ("MOM_AND_HGGC", sig_mom_hggc, ("ID11_4", "BONOS2", "MACRO6")),
        ("MOM_AND_DTB3", sig_mom_dtb3, ("BONOS_GC", "ALL9", "BONOS2")),
        ("VOTE_GE1", sig_vote1, ("ALL9", "BONOS_MET", "COMMOD5")),
        ("VOTE_GE2", sig_vote2, ("ALL9", "BONOS_MET", "COMMOD5", "ID11_4")),
    ]:
        for bsk in bsks:
            for win in ("FULL", "LON_NY", "NY_CORE"):
                for emode in ("FIJA_S15", "REENT_S10", "RUPTURA_OR30", "GIRO_PB"):
                    if sname in ("MOM_AND_HGGC", "MOM_AND_DTB3", "VOTE_GE1") and emode in ("RUPTURA_OR30", "GIRO_PB") and win == "LON_NY":
                        continue
                    add_task("F6_COMBO_SINERGIA", sname, bsk, "LS", "ALL", win, emode, sarr)
            add_task("F6_COMBO_SINERGIA", sname, bsk, "L", "ALL", "FULL", "FIJA_S15", sarr)
            add_task("F6_COMBO_SINERGIA", sname, bsk, "LS", "COST_OK", "FULL", "FIJA_S15", sarr)

    print(f"Total structured combinations scheduled: {len(tasks)}")

    # 7. Evaluate ALL Combinations
    results: list[dict[str, Any]] = []
    t_eval = time.time()
    for idx_t, (cid, fam, meta, syms, smat, win, emode) in enumerate(tasks):
        res = evaluate_combo(
            cid, fam, meta, master_dates, syms, smat, precomp, win, emode, es_daily, rng_seed=20261221 + idx_t * 31
        )
        if res is not None:
            results.append(res)
        if (idx_t + 1) % 100 == 0:
            print(f"  Evaluated {idx_t + 1}/{len(tasks)} ({len(results)} valid) in {time.time() - t_eval:.1f}s")

    n_valid = len(results)
    print(f"Finished evaluation: {n_valid}/{len(tasks)} valid combos in {time.time() - t_eval:.1f}s")

    # 8. Unified BH FDR across ALL evaluated combinations (both p_mes and p_placebo!)
    if n_valid > 0:
        p_mes_arr = np.array([r["p_mes"] for r in results], dtype=np.float64)
        p_pl_arr = np.array([r["p_placebo"] for r in results], dtype=np.float64)
        q_mes = bh_fdr(p_mes_arr)
        q_pl = bh_fdr(p_pl_arr)
        for r, qm, qp in zip(results, q_mes, q_pl):
            r["q_bh_mes"] = round(float(qm), 4)
            r["q_bh_placebo"] = round(float(qp), 4)
            r["passes_strict"] = bool(
                r["net_base_op"] > 0
                and r["net_hourly_op"] > 0
                and r["net_curr_op"] > 0
                and r["sh_hourly"] >= 0.50
                and r["sh_no3"] >= 0.30
                and (r["r_2022_op"] is not None and r["r_2022_op"] > 0)
                and r["p_placebo"] <= 0.05
                and r["q_bh_mes"] <= 0.10
                and (r["corr_es_m"] is not None and abs(r["corr_es_m"]) <= 0.25)
                and (r["corr_es_tail5"] is not None and abs(r["corr_es_tail5"]) <= 0.25)
            )
            r["passes_nominal"] = bool(
                r["net_base_op"] > 0
                and r["net_hourly_op"] > 0
                and r["net_curr_op"] > 0
                and r["sh_hourly"] >= 0.45
                and r["sh_no3"] >= 0.25
                and (r["r_2022_op"] is not None and r["r_2022_op"] > 0)
                and r["p_placebo"] <= 0.05
                and r["p_mes"] <= 0.05
            )

    # Sort by sh_hourly descending
    results.sort(key=lambda x: (x["sh_hourly"], x["net_hourly_op"]), reverse=True)

    # Family summaries + Plateau stability diagnostics
    fam_summary: dict[str, Any] = {}
    for fam in sorted({r["familia"] for r in results}):
        sub = [r for r in results if r["familia"] == fam]
        shs = [r["sh_hourly"] for r in sub]
        fam_summary[fam] = {
            "n_combos": len(sub),
            "n_pos_hourly": sum(1 for r in sub if r["net_hourly_op"] > 0),
            "n_pos_curr": sum(1 for r in sub if r["net_curr_op"] > 0),
            "n_pass_nominal": sum(1 for r in sub if r["passes_nominal"]),
            "n_pass_strict_fdr": sum(1 for r in sub if r["passes_strict"]),
            "median_sh_hourly": round(float(np.median(shs)), 3),
            "p90_sh_hourly": round(float(np.percentile(shs, 90)), 3),
            "best_id": sub[0]["id"],
            "best_sh_hourly": sub[0]["sh_hourly"],
            "best_sh_no3": sub[0]["sh_no3"],
            "best_net_hourly": sub[0]["net_hourly_op"],
            "best_p_mes": sub[0]["p_mes"],
            "best_q_bh_mes": sub[0]["q_bh_mes"],
            "best_p_placebo": sub[0]["p_placebo"],
        }

    # Execution-mode ablation summary across all signals
    exec_summary: dict[str, Any] = {}
    for em in EXEC_MODES:
        sub = [r for r in results if r["exec"] == em]
        if sub:
            exec_summary[em] = {
                "n": len(sub),
                "median_net_hourly": round(float(np.median([r["net_hourly_op"] for r in sub])), 4),
                "median_sh_hourly": round(float(np.median([r["sh_hourly"] for r in sub])), 3),
                "pct_pos": round(100.0 * sum(1 for r in sub if r["net_hourly_op"] > 0) / len(sub), 1),
            }

    # Window ablation summary across all signals
    win_summary: dict[str, Any] = {}
    for wn in WINDOWS:
        sub = [r for r in results if r["win"] == wn]
        if sub:
            win_summary[wn] = {
                "n": len(sub),
                "median_net_hourly": round(float(np.median([r["net_hourly_op"] for r in sub])), 4),
                "median_sh_hourly": round(float(np.median([r["sh_hourly"] for r in sub])), 3),
                "pct_pos": round(100.0 * sum(1 for r in sub if r["net_hourly_op"] > 0) / len(sub), 1),
            }

    # Filter ablation summary
    flt_summary: dict[str, Any] = {}
    for fn in FILTERS:
        sub = [r for r in results if r["flt"] == fn]
        if sub:
            flt_summary[fn] = {
                "n": len(sub),
                "median_net_hourly": round(float(np.median([r["net_hourly_op"] for r in sub])), 4),
                "median_sh_hourly": round(float(np.median([r["sh_hourly"] for r in sub])), 3),
                "pct_pos": round(100.0 * sum(1 for r in sub if r["net_hourly_op"] > 0) / len(sub), 1),
            }

    payload = {
        "familia": FAMILIA,
        "holdout_primera_sesion": HOLDOUT_PRIMERA_SESION,
        "bloque": "A5_DESC_ONLY",
        "elapsed_sec": round(time.time() - t0, 1),
        "n_scheduled": len(tasks),
        "n_evaluated": n_valid,
        "n_pass_strict_fdr": sum(1 for r in results if r["passes_strict"]),
        "n_pass_nominal": sum(1 for r in results if r["passes_nominal"]),
        "family_summary": fam_summary,
        "window_summary": win_summary,
        "exec_summary": exec_summary,
        "filter_summary": flt_summary,
        "top_30": results[:30],
        "all_results": results,
    }

    out_json = OUT_DIR / "RESULTADOS_KAGGLE.json"
    out_json.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")

    # Also save compact CSV for quick inspection
    csv_cols = [
        "id", "familia", "signal", "basket", "dir", "flt", "win", "exec", "ops", "days_mes",
        "bruto_op", "cost_hourly_op", "net_base_op", "net_hourly_op", "net_curr_op",
        "R_mes_hourly", "sh_hourly", "sh_curr", "sh_no3", "r_2022_op", "sh_2022",
        "r_long", "r_short", "p_mes", "q_bh_mes", "p_placebo", "q_bh_placebo",
        "corr_es_m", "corr_es_tail5", "worst_day_R", "worst_month_R", "mdd_R", "syms_pos",
        "passes_nominal", "passes_strict",
    ]
    pd.DataFrame(results)[csv_cols].to_csv(OUT_DIR / "RESUMEN_TABLA.csv", index=False)

    print(f"\n=== DONE in {time.time() - t0:.1f}s ===")
    print(f"Evaluated: {n_valid} | Strict FDR pass: {payload['n_pass_strict_fdr']} | Nominal pass: {payload['n_pass_nominal']}")
    print("Family summary:")
    for k, v in fam_summary.items():
        print(f"  {k}: n={v['n_combos']} pos_h={v['n_pos_hourly']} nom={v['n_pass_nominal']} fdr={v['n_pass_strict_fdr']} medSh={v['median_sh_hourly']} best={v['best_sh_hourly']} (no3={v['best_sh_no3']}, q={v['best_q_bh_mes']}, pl={v['best_p_placebo']})")
    print("Top 10 by Sharpe (hourly):")
    for r in results[:10]:
        print(f"  {r['id']} | ops={r['ops']} netH={r['net_hourly_op']:+.4f} netC={r['net_curr_op']:+.4f} Sh={r['sh_hourly']:.2f} no3={r['sh_no3']:.2f} 22+={r['r_2022_op']} p={r['p_mes']} q={r['q_bh_mes']} pl={r['p_placebo']} corrES={r['corr_es_m']} syms={r['syms_pos']}")


if __name__ == "__main__":
    main()
