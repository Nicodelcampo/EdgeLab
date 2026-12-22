#!/usr/bin/env python3
"""S2I_NEON_CARRIL2: Massive Structured Swing-to-Intraday Prop Sweep for Non-IBS Carril2 Legs.

STRICT ANTI-LEAKAGE: A5 DESC ONLY (< 2026-10-01). Zero REP, HOLDOUT, EMBARGO, or TERMINAL data read.
All strategies 100% flat < 16:40 ET, K68 roll-excluded, evaluated under both canonical micro friction
and real hourly-spread-adjusted friction (18:05 vs 18:30 vs RTH vs 16:00-16:35).
"""
from __future__ import annotations

import datetime as dt
import gc
import hashlib
import json
import math
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from numba import njit

# ================================================================================================
# CONSTANTS & EXACT A5 HOLDOUT GUARD (copied verbatim from edgelab/holdout.py)
# ================================================================================================
FAMILIA = "S2I_NEON_CARRIL2"
HOLDOUT_PRIMERA_SESION = 20261001
HOLDOUT_PRIMERA_SESION_INT = 20261001
HOLDOUT_APERTURA_UTC_NS = 1_790_805_600_000_000_000
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
SEED = 20261221

def _discover_data_dir() -> Path:
    candidates = [
        Path("/kaggle/input/edgelab-nt8-m1-futuros"),
        Path("/kaggle/input/datasets/nicolasbuttaro/edgelab-nt8-m1-futuros"),
    ]
    for c in candidates:
        if (c / "cboe_volatility_daily.parquet").exists():
            return c
    ki = Path("/kaggle/input")
    if ki.exists():
        found = list(ki.rglob("cboe_volatility_daily.parquet"))
        if found:
            return found[0].parent
    return Path("data/m1nt8")


DATA_DIR = _discover_data_dir()
OUT_DIR = Path("/kaggle/working") if Path("/kaggle/working").exists() else Path(".")

M0 = -360           # 18:00 ET previous evening
COL_MIN = 1380      # 18:00 ET -> 16:59 ET
HUECO_MAX_DIAS = 5
MERCADOS_ALL = ("ES", "NQ", "YM", "RTY", "GC")
INDICES_4 = ("ES", "NQ", "YM", "RTY")
IV_COL = {"ES": "vix_close", "NQ": "vxn_close", "YM": "vxd_close", "RTY": "rvx_close", "GC": "gvz_close"}

# Roll calendar (verbatim from edgelab/metasimu/roll_nt8.py)
TRIMESTRAL = (3, 6, 9, 12)
ROLL_CAL = {
    "ES": (TRIMESTRAL, (4, 18)),
    "NQ": (TRIMESTRAL, (4, 18)),
    "YM": (TRIMESTRAL, (4, 18)),
    "RTY": (TRIMESTRAL, (4, 18)),
    "GC": ((1, 3, 5, 7, 9, 11), (18, 31)),
}
K_MEDIANA = 4.0

# Canonical micro friction (edgelab/costos.py) + empirical hourly spread buckets (MEDICION.md)
# Buckets: [18:00-18:05, 18:05-18:15, 18:15-18:30, 18:30-20:00, 20:00-03:00, 03:00-08:20, 08:20-09:30, 09:30-16:00, 16:00-17:00]
COST_SPEC = {
    "ES": dict(
        tick_size=0.25, comm_ticks=1.52, base_rt_pts=1.155,
        sp_buckets=np.array([1.897, 1.331, 1.266, 1.182, 1.182, 1.140, 1.140, 1.086, 1.242], dtype=np.float64),
    ),
    "NQ": dict(
        tick_size=0.25, comm_ticks=3.80, base_rt_pts=1.9775,
        sp_buckets=np.array([10.646, 8.450, 7.729, 6.695, 6.695, 5.281, 5.281, 3.560, 5.528], dtype=np.float64),
    ),
    "YM": dict(
        tick_size=1.00, comm_ticks=3.80, base_rt_pts=7.49,
        sp_buckets=np.array([10.248, 6.403, 4.010, 3.269, 3.269, 2.667, 2.667, 1.727, 2.384], dtype=np.float64),
    ),
    "RTY": dict(
        tick_size=0.10, comm_ticks=2.00, base_rt_pts=0.5761,
        sp_buckets=np.array([6.000, 4.400, 3.600, 3.260, 3.260, 2.600, 2.600, 1.761, 2.550], dtype=np.float64),
    ),
    "GC": dict(
        tick_size=0.10, comm_ticks=2.20, base_rt_pts=0.692,
        sp_buckets=np.array([7.500, 6.820, 5.200, 3.970, 3.970, 3.170, 3.170, 3.020, 3.500], dtype=np.float64),
    ),
}


def a5_meses(anio: int) -> dict[int, str]:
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


def minuto(hhmm: str) -> int:
    m = int(hhmm[:2]) * 60 + int(hhmm[3:])
    return m - 1440 if m >= 1080 else m


def col_of(hhmm: str) -> int:
    return minuto(hhmm) - M0


# ================================================================================================
# DATA LOADING & K68 ROLL EXCLUSION (STRICTLY A5 DESC ONLY)
# ================================================================================================
def fecha_operativa(idx: pd.DatetimeIndex) -> np.ndarray:
    t = pd.DatetimeIndex(idx) + pd.Timedelta(hours=6)
    return (t.year * 10000 + t.month * 100 + t.day).to_numpy(np.int64)


def _fecha_date(f: int) -> dt.date:
    return dt.date(f // 10000, f // 100 % 100, f % 100)


def _reaperturas(D: pd.DataFrame, pausa_min: int = 30) -> pd.DataFrame:
    t = D.index
    dt_arr = np.diff(t.values)
    i = np.flatnonzero(dt_arr >= np.timedelta64(pausa_min, "m")) + 1
    horas = dt_arr[i - 1] / np.timedelta64(1, "h")
    salto = D["o"].to_numpy()[i] - D["c"].to_numpy()[i - 1]
    ti = pd.DatetimeIndex(t[i])
    min_arr = ti.hour * 60 + ti.minute
    mask_corta = horas < 3
    habitual = pd.Series(min_arr[mask_corta]).groupby(ti.year[mask_corta]).agg(lambda x: x.mode().iloc[0])
    hab = habitual.reindex(ti.year).ffill().bfill().to_numpy()
    fuera = np.abs(((min_arr - hab + 720) % 1440) - 720) >= 120
    tipo = np.where(horas < 3, "corta", np.where(fuera & (horas >= 4), "anomala", np.where(horas >= 22, "larga", "otra")))
    return pd.DataFrame({"i": i, "salto": salto, "horas": horas, "tipo": tipo}, index=t[i])


def _saltos_por_empalme(M: pd.DataFrame, sym: str) -> dict[int, float]:
    meses, (d0, d1) = ROLL_CAL[sym]
    r = _reaperturas(M)
    r = r[r["horas"] < 96]
    larga = r["tipo"] == "larga"
    med = float(np.median(np.abs(r.loc[larga, "salto"]))) if larga.any() else 0.0
    v = r[r.index.month.isin(meses) & (r.index.day >= d0) & (r.index.day <= d1)]
    sosp = v[(v["tipo"] == "anomala") | ((v["tipo"] == "larga") & (v["salto"].abs() >= K_MEDIANA * (med or 1e-12)))]
    out: dict[int, float] = {}
    for t_val, s_val in zip(pd.DatetimeIndex(sosp.index), sosp["salto"].to_numpy(float)):
        fe = int(fecha_operativa(pd.DatetimeIndex([t_val]))[0])
        if abs(s_val) > abs(out.get(fe, 0.0)):
            out[fe] = s_val
    return out


def cargar_cboe_desc() -> pd.DataFrame:
    v = pd.read_parquet(DATA_DIR / "cboe_volatility_daily.parquet")
    v.index = pd.to_datetime(v.index).tz_localize(None)
    v = v[v.index < pd.Timestamp("2026-10-01")].sort_index()
    fe = (v.index.year * 10000 + v.index.month * 100 + v.index.day).to_numpy(np.int64)
    blq = np.array([a5_bloque(int(f)) for f in fe])
    v = v[blq == "DESC"].copy()
    assert len(v) > 1000
    assert (v.index < pd.Timestamp("2026-10-01")).all()
    v["fecha"] = (v.index.year * 10000 + v.index.month * 100 + v.index.day).to_numpy(np.int64)
    return v


def cargar_mercado_desc(sym: str) -> dict[str, Any]:
    path = DATA_DIR / f"{sym}_M1_nonadj_utc.parquet"
    raw = pd.read_parquet(path)
    t = pd.DatetimeIndex(raw.index if "datetime" not in raw else raw["datetime"]).astype("datetime64[ns]")
    ok_cut = t.asi8 < HOLDOUT_APERTURA_UTC_NS
    raw, t = raw.iloc[ok_cut], t[ok_cut]
    ny = t.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    fe_all = fecha_operativa(ny)
    u_fe = np.unique(fe_all)
    bmap = {int(f): a5_bloque(int(f)) for f in u_fe}
    keep = np.array([bmap[int(f)] == "DESC" for f in fe_all], dtype=bool)
    ny = ny[keep]
    fe_k = fe_all[keep]
    assert (fe_k < HOLDOUT_PRIMERA_SESION_INT).all()
    assert all(a5_bloque(int(f)) == "DESC" for f in np.unique(fe_k))

    M = pd.DataFrame(
        dict(
            o=raw["open"].to_numpy(np.float64)[keep],
            h=raw["high"].to_numpy(np.float64)[keep],
            l=raw["low"].to_numpy(np.float64)[keep],
            c=raw["close"].to_numpy(np.float64)[keep],
            v=raw["volume"].to_numpy(np.float64)[keep],
        ),
        index=ny,
    ).sort_index()
    del raw
    gc.collect()

    saltos = _saltos_por_empalme(M, sym)
    idx = pd.DatetimeIndex(M.index)
    f = fecha_operativa(idx)
    m_ny = (idx.hour * 60 + idx.minute).to_numpy(np.int64)

    D = pd.DataFrame(dict(f=f, o=M["o"].to_numpy(), h=M["h"].to_numpy(), l=M["l"].to_numpy(), c=M["c"].to_numpy(), m=m_ny))
    g = D.groupby("f", sort=True)
    S = pd.DataFrame(dict(o=g["o"].first(), h=g["h"].max(), l=g["l"].min(), c=g["c"].last()))
    hasta16 = (D["m"] >= 18 * 60) | (D["m"] <= 16 * 60)
    S["c16"] = D[hasta16].groupby("f")["c"].last()
    rth_cnt = D[(D["m"] > 9 * 60 + 30) & (D["m"] <= 16 * 60)].groupby("f").size()
    S.loc[~S.index.isin(rth_cnt.index), "c16"] = np.nan
    S["c_crudo"] = S["c"]
    S["empalme"] = False
    offs = np.zeros(len(S), dtype=np.float64)
    ses_arr = S.index.to_numpy(np.int64)
    for fe, salto in saltos.items():
        j = int(np.searchsorted(ses_arr, int(fe)))
        if j < len(ses_arr) and ses_arr[j] == int(fe):
            offs[:j] += float(salto)
            S.iloc[j, S.columns.get_loc("empalme")] = True
    for col in ("o", "h", "l", "c", "c16"):
        S[col] = S[col].to_numpy(np.float64) + offs
    dias_diff = np.array([(_fecha_date(int(b)) - _fecha_date(int(a))).days for a, b in zip(ses_arr[:-1], ses_arr[1:])])
    contigua = np.r_[False, dias_diff <= HUECO_MAX_DIAS]
    empalme = S["empalme"].to_numpy(bool)
    limpia = contigua & ~empalme & ~np.r_[False, empalme[:-1]]
    bid = np.cumsum(~contigua)

    # Session x minute matrices (raw intraday prices, exact EdgeLab convention)
    n_ses = len(ses_arr)
    m_rel = np.where(m_ny >= 1080, m_ny - 1440, m_ny)
    ok_m = (m_rel - M0 >= 0) & (m_rel - M0 < COL_MIN)
    ii = np.searchsorted(ses_arr, f[ok_m])
    jj = (m_rel - M0)[ok_m]
    O = np.full((n_ses, COL_MIN), np.nan, dtype=np.float64)
    H = np.full((n_ses, COL_MIN), np.nan, dtype=np.float64)
    L = np.full((n_ses, COL_MIN), np.nan, dtype=np.float64)
    C = np.full((n_ses, COL_MIN), np.nan, dtype=np.float64)
    V = np.full((n_ses, COL_MIN), np.nan, dtype=np.float64)
    O[ii, jj] = M["o"].to_numpy()[ok_m]
    H[ii, jj] = M["h"].to_numpy()[ok_m]
    L[ii, jj] = M["l"].to_numpy()[ok_m]
    C[ii, jj] = M["c"].to_numpy()[ok_m]
    V[ii, jj] = M["v"].to_numpy()[ok_m]
    del M, D
    gc.collect()

    # Exact EdgeLab ATR20 unit u: rolling 20-day mean of RTH (09:30-15:56) range, shifted by 1
    c_rth0, c_rth1 = 570 - M0, 956 - M0
    h_rth_m = H[:, c_rth0:c_rth1]
    l_rth_m = L[:, c_rth0:c_rth1]
    hay_rth = np.isfinite(h_rth_m).any(axis=1)
    h_rth = np.where(hay_rth, np.nanmax(np.where(np.isfinite(h_rth_m), h_rth_m, -np.inf), axis=1), np.nan)
    l_rth = np.where(hay_rth, np.nanmin(np.where(np.isfinite(l_rth_m), l_rth_m, np.inf), axis=1), np.nan)
    rng_rth = np.where(h_rth > l_rth, h_rth - l_rth, np.nan)
    u = pd.Series(rng_rth).rolling(20, min_periods=10).mean().shift(1).to_numpy(np.float64)

    # Exact IBS (09:30-15:55 open_1555)
    c_1555 = 955 - M0
    W_1555 = O[:, c_1555:c_1555 + 6]
    ok_1555 = np.isfinite(W_1555)
    o_1555 = np.where(ok_1555.any(axis=1), W_1555[np.arange(n_ses), ok_1555.argmax(axis=1)], np.nan)
    h_ibs_m = H[:, c_rth0:c_1555]
    l_ibs_m = L[:, c_rth0:c_1555]
    hay_ibs = np.isfinite(h_ibs_m).any(axis=1)
    h_ibs = np.where(hay_ibs, np.nanmax(np.where(np.isfinite(h_ibs_m), h_ibs_m, -np.inf), axis=1), np.nan)
    l_ibs = np.where(hay_ibs, np.nanmin(np.where(np.isfinite(l_ibs_m), l_ibs_m, np.inf), axis=1), np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        ibs_today = np.where(h_ibs > l_ibs, (o_1555 - l_ibs) / (h_ibs - l_ibs), np.nan)

    return dict(
        sym=sym, ses=ses_arr, S=S, contigua=contigua, empalme=empalme, limpia=limpia, bid=bid,
        O=O, H=H, L=L, C=C, V=V, u=u, ibs_today=ibs_today,
    )


# ================================================================================================
# NUMBA EXECUTION ENGINES & CAUSAL TRIGGERS (exact parity with edgelab/sdk/disparadores.py)
# ================================================================================================
@njit(cache=False)
def _spread_bucket(col: int) -> int:
    m = col - 360
    if m < -355:
        return 0
    if m < -345:
        return 1
    if m < -330:
        return 2
    if m < -240:
        return 3
    if m < 180:
        return 4
    if m < 500:
        return 5
    if m < 570:
        return 6
    if m < 960:
        return 7
    return 8


@njit(cache=False)
def _hourly_cost_pts(col_e: int, col_x: int, sp_buckets: np.ndarray, comm_ticks: float, tick_size: float) -> float:
    b_e = _spread_bucket(col_e)
    b_x = _spread_bucket(col_x)
    return (0.5 * sp_buckets[b_e] + 0.5 * sp_buckets[b_x] + comm_ticks + 2.0) * tick_size


@njit(cache=False)
def _extremo(X: np.ndarray, n: int, signo: float) -> np.ndarray:
    f, c = X.shape
    Y = np.full((f, c), np.nan)
    cola = np.empty(c, np.int64)
    for i in range(f):
        a = 0
        b = 0
        for j in range(c):
            while a < b and cola[a] <= j - n:
                a += 1
            if np.isfinite(X[i, j]):
                while a < b and signo * X[i, cola[b - 1]] <= signo * X[i, j]:
                    b -= 1
                cola[b] = j
                b += 1
            if a < b:
                Y[i, j] = X[i, cola[a]]
    return Y


@njit(cache=False)
def _llenar(X: np.ndarray) -> np.ndarray:
    Y = X.copy()
    for i in range(X.shape[0]):
        for j in range(1, X.shape[1]):
            if not np.isfinite(Y[i, j]):
                Y[i, j] = Y[i, j - 1]
    return Y


def _atras(X: np.ndarray, k: int) -> np.ndarray:
    Y = np.full(X.shape, np.nan)
    Y[:, k:] = X[:, :-k]
    return Y


def _nuevo(x: np.ndarray) -> np.ndarray:
    y = x.copy()
    y[:, 1:] &= ~x[:, :-1]
    return y


def _vwap(H: np.ndarray, L: np.ndarray, C: np.ndarray, V: np.ndarray) -> np.ndarray:
    v = np.nan_to_num(V)
    t = np.nan_to_num((H + L + C) / 3.0)
    a = np.cumsum(v, axis=1)
    return np.where(a > 0, np.cumsum(v * t, axis=1) / np.where(a > 0, a, 1.0), np.nan)


def build_trigger_mask(name: str, O: np.ndarray, H: np.ndarray, L: np.ndarray, C: np.ndarray, V: np.ndarray, u: np.ndarray, i0: int) -> np.ndarray:
    """Exact causal intraday triggers from edgelab/sdk/disparadores.py (long side)."""
    Cf = _llenar(C)
    u2 = u[:, None]
    if name == "giro":
        # atr=0.25, velas=5, memoria=60
        cayo = _extremo(H, 60, 1.0) - _extremo(L, 10, -1.0) >= 0.25 * u2
        return _nuevo(cayo & (Cf > _atras(_extremo(H, 5, 1.0), 1)))
    if name == "barrida":
        # memoria=120, espera=15, atr_min=0.0
        nivel = _atras(_extremo(L, 120, -1.0), 15)
        piso = _extremo(L, 15, -1.0)
        return _nuevo((piso < nivel) & (Cf > nivel))
    if name == "falla_de_rango":
        # rango=30, espera=60
        b = L[:, i0:i0 + 30]
        ok = np.isfinite(b).any(axis=1)
        base = np.where(ok, np.min(np.where(np.isfinite(b), b, np.inf), axis=1), np.nan)[:, None]
        piso = _extremo(L, 60, -1.0)
        d = (piso < base) & (Cf > base)
        d[:, :i0 + 30] = False
        return _nuevo(d)
    if name == "vwap_reclamo":
        # minutos_abajo=30, atr=0.0
        w = _vwap(H, L, C, V)
        diff = np.where(np.isfinite(C), Cf - w, np.nan)
        abajo = _extremo(diff, 30, 1.0)
        lejos = _extremo(diff, 30, -1.0)
        return _nuevo((Cf > w) & (_atras(abajo, 1) < 0) & (_atras(lejos, 1) <= 0.0))
    if name == "climax":
        # veces=4.0, memoria=60, atr=0.10
        v = np.nan_to_num(V)
        a = np.cumsum(v, axis=1)
        media = np.full(v.shape, np.nan)
        media[:, 60:] = (a[:, 60:] - a[:, :-60]) / 60.0
        d = (V > 4.0 * _atras(media, 1)) & (_atras(Cf, 5) - _extremo(L, 5, -1.0) >= 0.10 * u2) & (C >= (H + L) / 2.0)
        return _nuevo(d)
    raise ValueError(name)


@njit(cache=False)
def sim_fixed_or_reent(
    O: np.ndarray, L: np.ndarray, u: np.ndarray, limpia: np.ndarray,
    i0: int, i1: int, tol: int, stop_atr: float, max_shots: int, cooldown: int,
    base_rt_pts: float, sp_buckets: np.ndarray, comm_ticks: float, tick_size: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Fixed entry at i0 (and optional blind re-entry after stop up to max_shots). Long only."""
    n = O.shape[0]
    n_cols = O.shape[1]
    bruto_r = np.full(n, np.nan)
    cost_b_r = np.full(n, np.nan)
    cost_h_r = np.full(n, np.nan)
    net_b_r = np.full(n, np.nan)
    net_h_r = np.full(n, np.nan)
    net_h_atr = np.full(n, np.nan)
    shots_arr = np.zeros(n, np.int64)

    unit_mult = stop_atr if stop_atr > 0.0 else 1.0
    hay_stop = stop_atr > 0.0

    for i in range(n):
        if (not limpia[i]) or (not np.isfinite(u[i])) or (u[i] <= 0.0):
            continue
        # Find entry bar in [i0, min(i0+tol, i1)]
        e0 = -1
        lim_e = min(i0 + tol, i1)
        for c in range(i0, lim_e + 1):
            if np.isfinite(O[i, c]):
                e0 = c
                break
        if e0 < 0:
            continue
        # Find exit bar in [i1, min(i1+tol, n_cols-1)]
        fin = -1
        lim_x = min(i1 + tol, n_cols - 1)
        for c in range(i1, lim_x + 1):
            if np.isfinite(O[i, c]):
                fin = c
                break
        if fin < 0 or fin <= e0:
            continue

        px_fin = O[i, fin]
        riesgo = u[i] * unit_mult
        tot_b = 0.0
        tot_cb = 0.0
        tot_ch = 0.0
        k = 0
        cur_j = e0

        while cur_j < fin and k < max_shots:
            # Find first valid bar >= cur_j
            e = cur_j
            while e < fin and (not np.isfinite(O[i, e])):
                e += 1
            if e >= fin:
                break
            pe = O[i, e]
            sp = pe - riesgo
            sale = px_fin
            x = fin
            toca = False
            if hay_stop:
                for m in range(e, fin):
                    if not np.isfinite(L[i, m]):
                        continue
                    if L[i, m] <= sp:
                        sale = min(sp, O[i, m]) if m > e else sp
                        x = m
                        toca = True
                        break
            tot_b += (sale - pe) / riesgo
            tot_cb += base_rt_pts / riesgo
            tot_ch += _hourly_cost_pts(e, x, sp_buckets, comm_ticks, tick_size) / riesgo
            k += 1
            if not toca:
                break
            cur_j = x + cooldown + 1

        if k > 0:
            bruto_r[i] = tot_b
            cost_b_r[i] = tot_cb
            cost_h_r[i] = tot_ch
            net_b_r[i] = tot_b - tot_cb
            net_h_r[i] = tot_b - tot_ch
            net_h_atr[i] = (tot_b - tot_ch) * unit_mult
            shots_arr[i] = k

    return bruto_r, cost_b_r, cost_h_r, net_b_r, net_h_r, net_h_atr, shots_arr


@njit(cache=False)
def sim_trigger(
    D: np.ndarray, O: np.ndarray, L: np.ndarray, u: np.ndarray, limpia: np.ndarray,
    i0: int, hasta: int, i1: int, tol: int, stop_atr: float, max_shots: int,
    base_rt_pts: float, sp_buckets: np.ndarray, comm_ticks: float, tick_size: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Causal trigger execution (exact parity with disparadores.ejecutar, long side, hourly spreads)."""
    n = O.shape[0]
    n_cols = O.shape[1]
    bruto_r = np.full(n, np.nan)
    cost_b_r = np.full(n, np.nan)
    cost_h_r = np.full(n, np.nan)
    net_b_r = np.full(n, np.nan)
    net_h_r = np.full(n, np.nan)
    net_h_atr = np.full(n, np.nan)
    shots_arr = np.zeros(n, np.int64)

    unit_mult = stop_atr if stop_atr > 0.0 else 1.0
    hay_stop = stop_atr > 0.0

    for i in range(n):
        if (not limpia[i]) or (not np.isfinite(u[i])) or (u[i] <= 0.0):
            continue
        fin = -1
        lim_x = min(i1 + tol, n_cols - 1)
        for c in range(i1, lim_x + 1):
            if np.isfinite(O[i, c]):
                fin = c
                break
        if fin < 0 or fin <= i0:
            continue
        px_fin = O[i, fin]
        riesgo = u[i] * unit_mult

        # Valid session even if trigger doesn't fire (0 return, 0 shots)
        tot_b = 0.0
        tot_cb = 0.0
        tot_ch = 0.0
        k = 0
        j = i0
        lim_h = min(hasta, fin)

        while j < lim_h and k < max_shots:
            if not D[i, j]:
                j += 1
                continue
            e = j + 1
            while e < fin and (not np.isfinite(O[i, e])):
                e += 1
            if e >= fin or e > j + 15:
                j += 1
                continue
            pe = O[i, e]
            sp = pe - riesgo
            sale = px_fin
            x = fin
            if hay_stop:
                for m in range(e, fin):
                    if not np.isfinite(L[i, m]):
                        continue
                    if L[i, m] <= sp:
                        sale = min(sp, O[i, m]) if m > e else sp
                        x = m
                        break
            tot_b += (sale - pe) / riesgo
            tot_cb += base_rt_pts / riesgo
            tot_ch += _hourly_cost_pts(e, x, sp_buckets, comm_ticks, tick_size) / riesgo
            k += 1
            j = max(x, j + 1)

        bruto_r[i] = tot_b
        cost_b_r[i] = tot_cb
        cost_h_r[i] = tot_ch
        net_b_r[i] = tot_b - tot_cb
        net_h_r[i] = tot_b - tot_ch
        net_h_atr[i] = (tot_b - tot_ch) * unit_mult
        shots_arr[i] = k

    return bruto_r, cost_b_r, cost_h_r, net_b_r, net_h_r, net_h_atr, shots_arr


# ================================================================================================
# SIGNAL CONSTRUCTION (STRICTLY CAUSAL D-1 ON DESC-ONLY DATA)
# ================================================================================================
def _map_vispera(ses: np.ndarray, cboe_idx: np.ndarray, vals: np.ndarray, max_days: int = 4) -> np.ndarray:
    """Last strictly prior CBOE close within max_days calendar days."""
    ok_v = np.isfinite(vals)
    ci = cboe_idx[ok_v]
    cv = vals[ok_v]
    t = pd.to_datetime(ses.astype(str), format="%Y%m%d").to_numpy()
    k = np.searchsorted(ci, t, side="left") - 1
    idx = np.maximum(k, 0)
    d = (t - ci[idx]) / np.timedelta64(1, "D")
    return np.where((k >= 0) & (d <= max_days), cv[idx], np.nan)


def _z6(s: pd.Series) -> pd.Series:
    return (s - s.rolling(6, min_periods=6).mean()) / s.rolling(6, min_periods=6).std()


def build_signals_for_market(M: dict[str, Any], cboe: pd.DataFrame, rot_es_map: dict[int, float]) -> dict[str, np.ndarray]:
    """Return dict[sig_name] -> bool array of len(ses), strictly causal at 18:00 ET of session D."""
    sym = M["sym"]
    ses = M["ses"]
    S = M["S"]
    cont = M["contigua"]
    bid = M["bid"]
    n = len(ses)
    c_adj = S["c"].to_numpy(np.float64)

    def previo(arr: np.ndarray) -> np.ndarray:
        y = np.full(n, np.nan, dtype=np.float64)
        y[1:] = arr[:-1]
        y[~cont] = np.nan
        return y

    def previo_bool(arr: np.ndarray) -> np.ndarray:
        y = np.zeros(n, dtype=bool)
        y[1:] = arr[:-1]
        y[~cont] = False
        return y

    # 1) IBS10 benchmark (for explicit NO_IBS10 control!)
    ibs_prev = previo(M["ibs_today"])
    sig_ibs10 = np.isfinite(ibs_prev) & (ibs_prev < 0.10)

    # 2) Double Seven (C2_D7): c > SMA200 (120 DESC sessions ~ 200 cal days) & c <= roll_min(7) contiguous
    sma200 = pd.Series(c_adj).rolling(120, min_periods=80).mean().to_numpy(np.float64)
    mn7 = np.full(n, np.nan)
    mx7 = np.full(n, np.nan)
    for i in range(6, n):
        if bid[i] == bid[i - 6]:
            w = c_adj[i - 6:i + 1]
            mn7[i] = np.min(w)
            mx7[i] = np.max(w)
    d7_today = np.isfinite(sma200) & np.isfinite(mn7) & (c_adj > sma200) & (c_adj <= mn7)
    sig_d7_all = previo_bool(d7_today)
    sig_d7_d1 = sig_d7_all & ~previo_bool(sig_d7_all)

    # Control: full swing hold of D7 (enter on d7_today, exit when c >= mx7)
    d7_hold_today = np.zeros(n, dtype=bool)
    in_pos = False
    for i in range(n):
        if not cont[i]:
            in_pos = False
        if in_pos:
            if np.isfinite(mx7[i]) and c_adj[i] >= mx7[i]:
                in_pos = False
        if (not in_pos) and d7_today[i]:
            in_pos = True
        d7_hold_today[i] = in_pos
    sig_d7_hold = previo_bool(d7_hold_today)

    # 3) Turnaround Tuesday (C2_TT): Monday (dow==0) red & IBS < 0.50 -> trade Tuesday
    d_dt = pd.to_datetime(ses.astype(str), format="%Y%m%d")
    dow = d_dt.dayofweek.to_numpy(np.int64)
    c_prev1 = previo(c_adj)
    tt_today = (dow == 0) & np.isfinite(c_prev1) & (c_adj < c_prev1) & np.isfinite(M["ibs_today"]) & (M["ibs_today"] < 0.50)
    tt_deep_today = (dow == 0) & np.isfinite(c_prev1) & (c_adj < c_prev1) & np.isfinite(M["ibs_today"]) & (M["ibs_today"] < 0.35)
    sig_tt_std = previo_bool(tt_today)
    sig_tt_deep = previo_bool(tt_deep_today)

    # 4) CBOE-based signals (DESC-only CBOE!)
    cboe_idx = cboe.index.to_numpy()
    cboe_gaps = np.r_[999, np.diff(cboe_idx) / np.timedelta64(1, "D")]
    cboe_cont = cboe_gaps <= 5.0

    iv_series = cboe[IV_COL[sym]].astype(float)
    vix_series = cboe["vix_close"].astype(float)
    v9_series = cboe["vix9d_close"].astype(float)

    # VIX level (for causal crash guard VIX < 35)
    vix_prev = _map_vispera(ses, cboe_idx, vix_series.to_numpy(float))
    no_crash = np.isfinite(vix_prev) & (vix_prev < 35.0)

    # C2_VBB: IV > SMA20 + 2*STD20
    m20 = iv_series.rolling(20, min_periods=15).mean()
    s20 = iv_series.rolling(20, min_periods=15).std()
    vbb_cboe = (iv_series > (m20 + 2.0 * s20)).to_numpy(bool)
    vbb_d1_cboe = vbb_cboe & ~(np.r_[False, vbb_cboe[:-1]] & cboe_cont)
    vbb_d12_cboe = vbb_d1_cboe | (np.r_[False, vbb_d1_cboe[:-1]] & cboe_cont)
    sig_vbb_all = np.nan_to_num(_map_vispera(ses, cboe_idx, vbb_cboe.astype(float)), nan=0.0) > 0.5
    sig_vbb_d1 = np.nan_to_num(_map_vispera(ses, cboe_idx, vbb_d1_cboe.astype(float)), nan=0.0) > 0.5
    sig_vbb_d12 = np.nan_to_num(_map_vispera(ses, cboe_idx, vbb_d12_cboe.astype(float)), nan=0.0) > 0.5

    # C2_VZ: 0.5*(z6(iv) + z6(vix9d)) < -1.0 (contiguous 6-day check)
    ok_vz = iv_series.notna() & v9_series.notna()
    cz = pd.Series(np.nan, index=cboe.index)
    cz.loc[ok_vz] = 0.5 * (_z6(iv_series[ok_vz]) + _z6(v9_series[ok_vz]))
    cz_arr = cz.to_numpy(float)
    # Require contiguous 6 days (no jump across REP/HOLDOUT months)
    cboe_bid = np.cumsum(~cboe_cont)
    c_ok6 = np.zeros(len(cboe), dtype=bool)
    for i in range(5, len(cboe)):
        if cboe_bid[i] == cboe_bid[i - 5]:
            c_ok6[i] = True
    vz_cboe = c_ok6 & np.isfinite(cz_arr) & (cz_arr < -1.0)
    vz_deep_cboe = c_ok6 & np.isfinite(cz_arr) & (cz_arr < -1.25)
    vz_d1_cboe = vz_cboe & ~(np.r_[False, vz_cboe[:-1]] & cboe_cont)
    sig_vz_all = np.nan_to_num(_map_vispera(ses, cboe_idx, vz_cboe.astype(float)), nan=0.0) > 0.5
    sig_vz_d1 = np.nan_to_num(_map_vispera(ses, cboe_idx, vz_d1_cboe.astype(float)), nan=0.0) > 0.5
    sig_vz_deep = np.nan_to_num(_map_vispera(ses, cboe_idx, vz_deep_cboe.astype(float)), nan=0.0) > 0.5

    # ID08: VIX9D/VIX crosses below 1.0 after >= 1.10 in prior 10 sessions (contiguous)
    ratio = (v9_series / vix_series).to_numpy(float)
    r_prev = np.r_[np.nan, ratio[:-1]]
    r_prev[~cboe_cont] = np.nan
    rmax10 = pd.Series(ratio).rolling(10, min_periods=5).max().to_numpy(float)
    id08_cross = np.isfinite(ratio) & np.isfinite(r_prev) & (ratio < 1.0) & (r_prev >= 1.0) & (rmax10 >= 1.10)
    # Forward persistence strictly within contiguous DESC runs (1, 3, 4 sessions)
    id08_d1 = id08_cross.copy()
    id08_d3 = id08_cross.copy()
    id08_d4 = id08_cross.copy()
    rem3 = 0
    rem4 = 0
    for i in range(len(cboe)):
        if not cboe_cont[i]:
            rem3 = 0
            rem4 = 0
        if id08_cross[i]:
            rem3 = 3
            rem4 = 4
        if rem3 > 0:
            id08_d3[i] = True
            rem3 -= 1
        if rem4 > 0:
            id08_d4[i] = True
            rem4 -= 1
    sig_id08_d1 = np.nan_to_num(_map_vispera(ses, cboe_idx, id08_d1.astype(float)), nan=0.0) > 0.5
    sig_id08_d3 = np.nan_to_num(_map_vispera(ses, cboe_idx, id08_d3.astype(float)), nan=0.0) > 0.5
    sig_id08_d4 = np.nan_to_num(_map_vispera(ses, cboe_idx, id08_d4.astype(float)), nan=0.0) > 0.5

    # 5) ROT ES/GC (causal: using PRIOR DESC month's ratio vs SMA12_DESC ~ 20 cal months)
    mes_arr = ses // 100
    rot_flag = np.array([rot_es_map.get(int(m), np.nan) for m in mes_arr], dtype=np.float64)
    if sym == "GC":
        sig_rot_all = np.isfinite(rot_flag) & (rot_flag < 0.5)
    else:
        sig_rot_all = np.isfinite(rot_flag) & (rot_flag > 0.5)
    # First 3 business days of each month
    pos_ini = np.zeros(n, dtype=np.int64)
    for m_u in np.unique(mes_arr):
        ix = np.flatnonzero(mes_arr == m_u)
        pos_ini[ix] = np.arange(1, len(ix) + 1)
    sig_rot_m13 = sig_rot_all & (pos_ini <= 3)

    # 6) Composed / Confluence Non-IBS Signals
    cnt_all = (
        sig_d7_all.astype(int) + sig_tt_std.astype(int) + sig_vbb_all.astype(int)
        + sig_vz_all.astype(int) + sig_id08_d3.astype(int)
    )
    cnt_d1 = (
        sig_d7_d1.astype(int) + sig_tt_std.astype(int) + sig_vbb_d12.astype(int)
        + sig_vz_all.astype(int) + sig_id08_d3.astype(int)
    )

    sig_conf_ge2_all = cnt_all >= 2
    sig_conf_ge2_d1 = cnt_d1 >= 2
    sig_conf_ge2_noibs = sig_conf_ge2_all & (~sig_ibs10)
    sig_conf_rev_vol = (sig_d7_all | sig_tt_std) & (sig_vbb_all | sig_vz_all | sig_id08_d3)
    sig_vbb_or_id08 = sig_vbb_d1 | sig_id08_d3
    sig_vz_or_id08 = sig_vz_all | sig_id08_d3
    sig_vz_or_id08_or_tt = sig_vz_all | sig_id08_d3 | sig_tt_std
    sig_union_d1 = sig_d7_d1 | sig_tt_std | sig_vbb_d1 | sig_vz_d1 | sig_id08_d1
    sig_union_d1_nc = sig_union_d1 & no_crash
    sig_d7_d1_nc = sig_d7_d1 & no_crash
    sig_d7_tt_rot = (sig_d7_d1 | sig_tt_std) & sig_rot_all
    sig_vz_rot = sig_vz_all & sig_rot_all
    sig_vz_id08_rot = sig_vz_or_id08 & sig_rot_all
    sig_tt_rot = sig_tt_std & sig_rot_all
    sig_vbb_rot = sig_vbb_d1 & sig_rot_all

    return {
        "BENCH_IBS10": sig_ibs10,
        "D7_D1": sig_d7_d1,
        "D7_ALL": sig_d7_all,
        "D7_SWING_HOLD": sig_d7_hold,
        "D7_D1_NOCRASH": sig_d7_d1_nc,
        "TT_STD": sig_tt_std,
        "TT_DEEP": sig_tt_deep,
        "VBB_D1": sig_vbb_d1,
        "VBB_D1_2": sig_vbb_d12,
        "VBB_ALL": sig_vbb_all,
        "C2_VZ_D1": sig_vz_d1,
        "C2_VZ_ALL": sig_vz_all,
        "C2_VZ_DEEP": sig_vz_deep,
        "ID08_D1": sig_id08_d1,
        "ID08_D1_3": sig_id08_d3,
        "ID08_D1_4": sig_id08_d4,
        "ROT_ALL": sig_rot_all,
        "ROT_M1_3": sig_rot_m13,
        "VBB_OR_ID08": sig_vbb_or_id08,
        "CONF_GE2_ALL": sig_conf_ge2_all,
        "CONF_GE2_D1": sig_conf_ge2_d1,
        "CONF_GE2_NOIBS": sig_conf_ge2_noibs,
        "CONF_REV_VOL": sig_conf_rev_vol,
        "VZ_OR_ID08": sig_vz_or_id08,
        "VZ_ID08_TT": sig_vz_or_id08_or_tt,
        "UNION_D1": sig_union_d1,
        "UNION_D1_NC": sig_union_d1_nc,
        "D7_TT_ROT": sig_d7_tt_rot,
        "VZ_ROT": sig_vz_rot,
        "VZ_ID08_ROT": sig_vz_id08_rot,
        "TT_ROT": sig_tt_rot,
        "VBB_ROT": sig_vbb_rot,
    }


# ================================================================================================
# STATISTICAL EVALUATION (BRUTAL PROP & NO_IBS10 FILTERING)
# ================================================================================================
def _sharpe_m(m: np.ndarray) -> float:
    if len(m) < 3:
        return 0.0
    sd = float(np.std(m, ddof=1))
    return 0.0 if sd <= 1e-12 else float(np.mean(m) / sd * math.sqrt(12.0))


def _boot_p(m: np.ndarray, reps: int = 2000, seed: int = SEED) -> float:
    if len(m) < 3:
        return 1.0
    sd = float(np.std(m, ddof=1))
    if sd <= 1e-12:
        return 1.0
    rng = np.random.default_rng(seed)
    mu = float(np.mean(m))
    b = rng.choice(m - mu, size=(reps, len(m))).mean(axis=1)
    return float((b >= mu).mean())


def _mdd(m: np.ndarray) -> float:
    if len(m) == 0:
        return 0.0
    eq = np.cumsum(m)
    pk = np.maximum.accumulate(np.r_[0.0, eq])[1:]
    return float(np.max(pk - eq))


def bh_fdr(ps: list[float], q: float = 0.10) -> tuple[list[bool], list[float]]:
    k = len(ps)
    if k == 0:
        return [], []
    p = np.clip(np.asarray(ps, dtype=float), 0.0, 1.0)
    ord_i = np.argsort(p, kind="mergesort")
    p_ord = p[ord_i]
    ranks = np.arange(1, k + 1, dtype=float)
    q_ord = np.minimum.accumulate(np.clip((k * p_ord) / ranks, 0.0, 1.0)[::-1])[::-1]
    qv = np.empty_like(q_ord)
    qv[ord_i] = q_ord
    return (qv <= q).tolist(), qv.tolist()


def evaluate_combo(
    combo_id: str,
    block: str,
    sig_name: str,
    eng_name: str,
    univ_name: str,
    fechas: np.ndarray,
    meses_u: np.ndarray,
    mes_idx: np.ndarray,
    year_u: np.ndarray,
    year_idx: np.ndarray,
    ibs10_any_day: np.ndarray,
    ibs10_m_ref: np.ndarray,
    ibs10_d_ref: np.ndarray,
    # Matrices of shape (n_dates, n_mkts)
    W_base: np.ndarray,         # market weights (sum to 1.0)
    sig_mat: np.ndarray,        # bool (n_dates, n_mkts)
    bruto_mat: np.ndarray,
    cb_mat: np.ndarray,
    ch_mat: np.ndarray,
    nb_mat: np.ndarray,
    nh_mat: np.ndarray,
    nh_atr_mat: np.ndarray,
    shots_mat: np.ndarray,
    mkts: tuple[str, ...],
    is_trigger: bool,
    reps_pl: int = 400,
) -> dict[str, Any]:
    hay = np.isfinite(nh_mat)
    act = sig_mat & hay
    exec_m = act & (shots_mat > 0)
    n_m = len(meses_u)

    # 1R daily cap across active markets using universe weights
    peso = act.astype(np.float64) * W_base[None, :]
    d_nh = (np.nan_to_num(nh_mat) * peso).sum(axis=1)
    d_nb = (np.nan_to_num(nb_mat) * peso).sum(axis=1)
    d_atr = (np.nan_to_num(nh_atr_mat) * peso).sum(axis=1)

    dias_sig = act.any(axis=1)
    dias_exec = exec_m.any(axis=1)
    n_dias_sig = int(dias_sig.sum())
    n_dias_exec = int(dias_exec.sum())
    ops_exec = int(exec_m.sum())

    if n_dias_exec < 15 or ops_exec < 15:
        return dict(
            id=combo_id, block=block, sig=sig_name, eng=eng_name, univ=univ_name,
            ops=ops_exec, dias=n_dias_exec, dias_sig=n_dias_sig, status="POCAS",
        )

    # Monthly series (all DESC months in universe)
    m_nh = np.bincount(mes_idx, weights=d_nh, minlength=n_m)
    m_nb = np.bincount(mes_idx, weights=d_nb, minlength=n_m)
    m_atr = np.bincount(mes_idx, weights=d_atr, minlength=n_m)

    sh_h = _sharpe_m(m_nh)
    sh_b = _sharpe_m(m_nb)
    p_boot = _boot_p(m_nh, reps=2000, seed=SEED)

    # Sharpe excluding top 3 best days (brutal outlier check!)
    d_nh_no3 = d_nh.copy()
    if n_dias_exec > 10:
        top3 = np.argsort(d_nh_no3)[-3:]
        d_nh_no3[top3] = 0.0
    m_nh_no3 = np.bincount(mes_idx, weights=d_nh_no3, minlength=n_m)
    sh_no3 = _sharpe_m(m_nh_no3)

    # Circular calendar shift placebo (on hourly net R, preserving exact clustering & multi-mkt)
    rng = np.random.default_rng(SEED)
    nh0 = np.nan_to_num(nh_mat)
    obs_den = float(peso.sum())
    obs_mean = float(d_nh.sum() / max(obs_den, 1e-12))
    shifts = rng.integers(10, max(len(fechas) - 10, 11), size=reps_pl)
    pl_ge = 0
    for k in shifts:
        w_sh = np.roll(peso, int(k), axis=0) * hay
        den = float(w_sh.sum())
        if den > 0.0:
            if float((nh0 * w_sh).sum() / den) >= obs_mean:
                pl_ge += 1
    p_placebo = float((1 + pl_ge) / (reps_pl + 1))

    # Subperiods: 2018+ and 2022-2026 DESC
    def _sub(f0: int) -> dict[str, Any]:
        msk = fechas >= f0
        if not msk.any():
            return dict(dias=0, R_mes=0.0, sh=0.0, neto_op=0.0)
        m_sub_mask = meses_u >= (f0 // 100)
        mm = m_nh[m_sub_mask]
        ex_s = exec_m[msk]
        return dict(
            dias=int(dias_exec[msk].sum()),
            R_mes=round(float(mm.mean()), 4) if len(mm) else 0.0,
            sh=round(_sharpe_m(mm), 2),
            neto_op=round(float(np.nanmean(nh_mat[msk][ex_s])), 4) if ex_s.any() else 0.0,
        )

    sub18 = _sub(20180101)
    sub22 = _sub(20220101)

    # Explicit NO_IBS10 Control!
    no_ibs_mask = ~ibs10_any_day
    act_ni = act & no_ibs_mask[:, None]
    exec_ni = exec_m & no_ibs_mask[:, None]
    d_nh_ni = np.where(no_ibs_mask, d_nh, 0.0)
    m_nh_ni = np.bincount(mes_idx, weights=d_nh_ni, minlength=n_m)
    ni_dias = int(exec_ni.any(axis=1).sum())
    ni_sh = _sharpe_m(m_nh_ni)

    d_nh_ni_no3 = d_nh_ni.copy()
    if ni_dias > 10:
        d_nh_ni_no3[np.argsort(d_nh_ni_no3)[-3:]] = 0.0
    ni_sh_no3 = _sharpe_m(np.bincount(mes_idx, weights=d_nh_ni_no3, minlength=n_m))

    m22_mask = meses_u >= 202201
    ni_22_sh = _sharpe_m(m_nh_ni[m22_mask]) if m22_mask.any() else 0.0
    ni_22_rm = float(m_nh_ni[m22_mask].mean()) if m22_mask.any() else 0.0

    # Overlap & Correlation & Incremental Sharpe vs IBS10
    overlap_days = int((dias_sig & ibs10_any_day).sum())
    pct_overlap = float(overlap_days / max(n_dias_sig, 1))
    corr_ibs = float(np.corrcoef(m_nh, ibs10_m_ref)[0, 1]) if (np.std(m_nh) > 1e-12 and np.std(ibs10_m_ref) > 1e-12) else 0.0

    # Portfolio: IBS10 on IBS10 days + Candidate on non-IBS10 days (1R daily cap, zero double-betting!)
    d_comb = np.where(ibs10_any_day, ibs10_d_ref, d_nh)
    m_comb = np.bincount(mes_idx, weights=d_comb, minlength=n_m)
    sh_ibs_only = _sharpe_m(ibs10_m_ref)
    delta_sh_ibs = _sharpe_m(m_comb) - sh_ibs_only

    # Per-market & per-year breakdown
    por_mkt = {}
    mkt_pos = 0
    for j, sym in enumerate(mkts):
        ej = exec_m[:, j]
        if ej.any():
            v = float(np.nanmean(nh_mat[ej, j]))
            por_mkt[sym] = round(v, 4)
            if v > 0:
                mkt_pos += 1

    yr_sums = np.bincount(year_idx, weights=d_nh, minlength=len(year_u))
    anios_pos = f"{int((yr_sums > 0).sum())}/{len(year_u)}"

    return dict(
        id=combo_id, block=block, sig=sig_name, eng=eng_name, univ=univ_name, status="OK",
        ops=ops_exec, dias=n_dias_exec, dias_sig=n_dias_sig,
        dias_mes=round(float(n_dias_exec / n_m), 2),
        fill_rate=round(float(n_dias_exec / max(n_dias_sig, 1)), 3),
        avg_shots=round(float(shots_mat[exec_m].mean()), 2),
        bruto_op=round(float(np.nanmean(bruto_mat[exec_m])), 4),
        costo_base_op=round(float(np.nanmean(cb_mat[exec_m])), 4),
        costo_hourly_op=round(float(np.nanmean(ch_mat[exec_m])), 4),
        neto_base_op=round(float(np.nanmean(nb_mat[exec_m])), 4),
        neto_hourly_op=round(float(np.nanmean(nh_mat[exec_m])), 4),
        R_mes_base=round(float(m_nb.mean()), 4),
        R_mes_hourly=round(float(m_nh.mean()), 4),
        ATR_mes_hourly=round(float(m_atr.mean()), 4),
        sh_base=round(sh_b, 3),
        sh_hourly=round(sh_h, 3),
        sh_no3=round(sh_no3, 3),
        p_boot=round(p_boot, 4),
        p_placebo=round(p_placebo, 4),
        worst_day_r=round(float(d_nh.min()), 4),
        worst_day_atr=round(float(d_atr.min()), 4),
        worst_month_r=round(float(m_nh.min()), 4),
        mdd_m_r=round(_mdd(m_nh), 4),
        anios_pos=anios_pos,
        mkts_pos=f"{mkt_pos}/{len(mkts)}",
        por_mkt=por_mkt,
        s2018=sub18,
        s2022=sub22,
        # Explicit NO_IBS10 metrics
        pct_ov_ibs10=round(pct_overlap, 3),
        corr_ibs10=round(corr_ibs, 3),
        delta_sh_ibs=round(delta_sh_ibs, 3),
        ni_dias=ni_dias,
        ni_dias_mes=round(float(ni_dias / n_m), 2),
        ni_neto_op=round(float(np.nanmean(nh_mat[exec_ni])), 4) if exec_ni.any() else 0.0,
        ni_R_mes=round(float(m_nh_ni.mean()), 4),
        ni_sh=round(ni_sh, 3),
        ni_sh_no3=round(ni_sh_no3, 3),
        ni_2022_sh=round(ni_22_sh, 3),
        ni_2022_R_mes=round(ni_22_rm, 4),
    )


# ================================================================================================
# MAIN SWEEP ORCHESTRATION
# ================================================================================================
def main() -> None:
    t0 = time.time()
    print(f"[{FAMILIA}] Starting strict A5 DESC sweep (< {HOLDOUT_PRIMERA_SESION})...", flush=True)

    cboe = cargar_cboe_desc()
    print(f"CBOE DESC loaded: {len(cboe)} days ({cboe['fecha'].min()}..{cboe['fecha'].max()})", flush=True)

    # Load all 5 markets strictly in A5 DESC
    mkts_data: dict[str, dict[str, Any]] = {}
    for sym in MERCADOS_ALL:
        mkts_data[sym] = cargar_mercado_desc(sym)
        m = mkts_data[sym]
        print(f"  {sym}: {len(m['ses'])} DESC sessions ({m['ses'][0]}..{m['ses'][-1]}), clean={int(m['limpia'].sum())}", flush=True)

    # Compute causal ROT ES/GC monthly ratio strictly on DESC months (lagged by 1 DESC month)
    es_m = pd.Series(mkts_data["ES"]["S"]["c"].to_numpy(), index=mkts_data["ES"]["ses"] // 100).groupby(level=0).last()
    gc_m = pd.Series(mkts_data["GC"]["S"]["c"].to_numpy(), index=mkts_data["GC"]["ses"] // 100).groupby(level=0).last()
    ratio_m = (es_m / gc_m).dropna().sort_index()
    sma_m = ratio_m.rolling(12, min_periods=8).mean()  # 12 DESC months ~ 20.5 calendar months
    es_up_m = (ratio_m > sma_m).astype(float).where(sma_m.notna()).shift(1)  # strictly causal prior month
    rot_es_map = {int(k): float(v) for k, v in es_up_m.dropna().items()}

    # Build all signals per market
    sigs_by_mkt: dict[str, dict[str, np.ndarray]] = {}
    for sym in MERCADOS_ALL:
        sigs_by_mkt[sym] = build_signals_for_market(mkts_data[sym], cboe, rot_es_map)
    print(f"Signals built in {time.time() - t0:.1f}s", flush=True)

    # Define execution engines to precompute once per market
    # Fixed & Re-entry engines: (eng_id, win_start, win_end, stop_atr, max_shots, cooldown)
    fixed_specs = [
        ("W1805_1635__NOSTOP", "18:05", "16:35", 0.0, 1, 0),
        ("W1805_1635__ST10",   "18:05", "16:35", 1.0, 1, 0),
        ("W1805_1635__ST15",   "18:05", "16:35", 1.5, 1, 0),
        ("W1830_1635__NOSTOP", "18:30", "16:35", 0.0, 1, 0),
        ("W1830_1635__ST075",  "18:30", "16:35", 0.75, 1, 0),
        ("W1830_1635__ST10",   "18:30", "16:35", 1.0, 1, 0),
        ("W1830_1635__ST125",  "18:30", "16:35", 1.25, 1, 0),
        ("W1830_1635__ST15",   "18:30", "16:35", 1.5, 1, 0),
        ("W1830_1555__NOSTOP", "18:30", "15:55", 0.0, 1, 0),
        ("W1830_1555__ST10",   "18:30", "15:55", 1.0, 1, 0),
        ("W1830_1555__ST125",  "18:30", "15:55", 1.25, 1, 0),
        ("W1830_1555__ST15",   "18:30", "15:55", 1.5, 1, 0),
        ("W0930_1555__NOSTOP", "09:30", "15:55", 0.0, 1, 0),
        ("W0930_1555__ST075",  "09:30", "15:55", 0.75, 1, 0),
        ("W0930_1555__ST10",   "09:30", "15:55", 1.0, 1, 0),
        ("W0930_1555__ST125",  "09:30", "15:55", 1.25, 1, 0),
        # Blind re-entry engines (Block B)
        ("W1830_1635__RE0m_3S_ST075",  "18:30", "16:35", 0.75, 3, 0),
        ("W1830_1635__RE30m_3S_ST075", "18:30", "16:35", 0.75, 3, 30),
        ("W1830_1635__RE0m_2S_ST10",   "18:30", "16:35", 1.00, 2, 0),
        ("W1830_1635__RE0m_3S_ST10",   "18:30", "16:35", 1.00, 3, 0),
        ("W1830_1635__RE30m_3S_ST10",  "18:30", "16:35", 1.00, 3, 30),
        ("W1830_1635__RE0m_2S_ST125",  "18:30", "16:35", 1.25, 2, 0),
        ("W1830_1635__RE30m_2S_ST125", "18:30", "16:35", 1.25, 2, 30),
        ("W1830_1555__RE0m_3S_ST10",   "18:30", "15:55", 1.00, 3, 0),
        ("W1830_1555__RE30m_3S_ST10",  "18:30", "15:55", 1.00, 3, 30),
        ("W0930_1555__RE0m_3S_ST075",  "09:30", "15:55", 0.75, 3, 0),
        ("W0930_1555__RE30m_3S_ST075", "09:30", "15:55", 0.75, 3, 30),
        ("W0930_1555__RE0m_3S_ST10",   "09:30", "15:55", 1.00, 3, 0),
    ]

    # Causal intraday trigger engines (Block C): (eng_id, trig_name, win_start, hasta, win_end, stop_atr, max_shots)
    trig_specs = []
    for trig in ("barrida", "falla_de_rango", "vwap_reclamo", "giro", "climax"):
        trig_specs.extend([
            (f"W1830_1635__T_{trig}_1S_ST10",  trig, "18:30", "15:00", "16:35", 1.00, 1),
            (f"W1830_1635__T_{trig}_3S_ST10",  trig, "18:30", "15:00", "16:35", 1.00, 3),
            (f"W1830_1635__T_{trig}_3S_ST075", trig, "18:30", "15:00", "16:35", 0.75, 3),
            (f"W0930_1555__T_{trig}_3S_ST10",  trig, "09:30", "15:00", "15:55", 1.00, 3),
        ])

    # Precompute all engines per market
    exec_cache: dict[str, dict[str, tuple[np.ndarray, ...]]] = {sym: {} for sym in MERCADOS_ALL}
    for sym in MERCADOS_ALL:
        M = mkts_data[sym]
        cs = COST_SPEC[sym]
        t_m = time.time()
        for eng_id, w0, w1, st, ms, cd in fixed_specs:
            exec_cache[sym][eng_id] = sim_fixed_or_reent(
                M["O"], M["L"], M["u"], M["limpia"],
                col_of(w0), col_of(w1), 15, st, ms, cd,
                cs["base_rt_pts"], cs["sp_buckets"], cs["comm_ticks"], cs["tick_size"],
            )
        # Precompute trigger masks per window start (only for 4 equity indices — GC isn't used in Block C)
        if sym in INDICES_4:
            trig_masks: dict[tuple[str, str], np.ndarray] = {}
            for w0 in ("18:30", "09:30"):
                i0 = col_of(w0)
                for trig in ("barrida", "falla_de_rango", "vwap_reclamo", "giro", "climax"):
                    trig_masks[(trig, w0)] = build_trigger_mask(trig, M["O"], M["H"], M["L"], M["C"], M["V"], M["u"], i0)
            for eng_id, trig, w0, h_s, w1, st, ms in trig_specs:
                D = trig_masks[(trig, w0)]
                exec_cache[sym][eng_id] = sim_trigger(
                    D, M["O"], M["L"], M["u"], M["limpia"],
                    col_of(w0), col_of(h_s), col_of(w1), 15, st, ms,
                    cs["base_rt_pts"], cs["sp_buckets"], cs["comm_ticks"], cs["tick_size"],
                )
            del trig_masks
        # Free raw M1 matrices after precomputing all execution arrays!
        for k in ("O", "H", "L", "C", "V"):
            M[k] = None
        gc.collect()
        print(f"  Precomputed {len(exec_cache[sym])} engines for {sym} in {time.time() - t_m:.1f}s", flush=True)

    # Align common DESC calendar across all 5 markets
    all_fechas = np.sort(np.unique(np.concatenate([mkts_data[s]["ses"] for s in MERCADOS_ALL])))
    n_f = len(all_fechas)
    meses_arr = all_fechas // 100
    meses_u, mes_idx = np.unique(meses_arr, return_inverse=True)
    year_u, year_idx = np.unique(all_fechas // 10000, return_inverse=True)

    # Index mapping per market -> common dates
    pos_map = {sym: np.searchsorted(all_fechas, mkts_data[sym]["ses"]) for sym in MERCADOS_ALL}

    # Build aligned signal matrices for all 5 markets
    def align_bool(sig_name: str, mkts: tuple[str, ...]) -> np.ndarray:
        mat = np.zeros((n_f, len(mkts)), dtype=bool)
        for j, sym in enumerate(mkts):
            mat[pos_map[sym], j] = sigs_by_mkt[sym][sig_name]
        return mat

    def align_exec(eng_name: str, mkts: tuple[str, ...]) -> tuple[np.ndarray, ...]:
        out = [np.full((n_f, len(mkts)), np.nan, dtype=np.float64) for _ in range(6)]
        shots = np.zeros((n_f, len(mkts)), dtype=np.int64)
        for j, sym in enumerate(mkts):
            res = exec_cache[sym][eng_name]
            idx = pos_map[sym]
            for k in range(6):
                out[k][idx, j] = res[k]
            shots[idx, j] = res[6]
        return (*out, shots)

    # Global IBS10 reference (4 indices, 18:30-16:35 NOSTOP & ST10 for incremental benchmark)
    ibs_mat_4 = align_bool("BENCH_IBS10", INDICES_4)
    ibs10_any_day = ibs_mat_4.any(axis=1)
    _, _, _, _, nh_ibs_ref, _, _ = align_exec("W1830_1635__NOSTOP", INDICES_4)
    ibs_w = (ibs_mat_4 & np.isfinite(nh_ibs_ref)).astype(np.float64) * 0.25
    ibs10_d_ref = (np.nan_to_num(nh_ibs_ref) * ibs_w).sum(axis=1)
    ibs10_m_ref = np.bincount(mes_idx, weights=ibs10_d_ref, minlength=len(meses_u))
    print(
        f"IBS10 ref (18:30-16:35 NOSTOP, 4IDX): dias={int(ibs10_any_day.sum())}, "
        f"Sh_h={_sharpe_m(ibs10_m_ref):.2f}, R/m={ibs10_m_ref.mean():+.4f}",
        flush=True,
    )

    # Universe definitions
    UNIVERSES = {
        "4IDX_EQ": (INDICES_4, np.array([0.25, 0.25, 0.25, 0.25], dtype=np.float64)),
        "ES_WGT":  (INDICES_4, np.array([0.50, 0.20, 0.15, 0.15], dtype=np.float64)),
        "ES_ONLY": (("ES",),   np.array([1.00], dtype=np.float64)),
        "5M_EQ":   (MERCADOS_ALL, np.array([0.20, 0.20, 0.20, 0.20, 0.20], dtype=np.float64)),
        "GC_ONLY": (("GC",),   np.array([1.00], dtype=np.float64)),
    }

    # ============================================================================================
    # BUILD STRUCTURED COMBINATION GRID (~500 COMBOS ACROSS 4 BLOCKS)
    # ============================================================================================
    jobs: list[tuple[str, str, str, str, bool]] = []  # (block, sig, eng, univ, is_trigger)

    # --- Block A: Core Signal x Window x Stop x Universe (~290 combos) ---
    core_sigs = [
        "BENCH_IBS10",
        "D7_D1", "D7_ALL", "D7_SWING_HOLD", "D7_D1_NOCRASH",
        "TT_STD", "TT_DEEP",
        "VBB_D1", "VBB_D1_2", "VBB_ALL",
        "C2_VZ_D1", "C2_VZ_ALL", "C2_VZ_DEEP",
        "ID08_D1", "ID08_D1_3", "ID08_D1_4",
        "VBB_OR_ID08",
        "CONF_GE2_ALL", "CONF_GE2_D1", "CONF_GE2_NOIBS", "CONF_REV_VOL",
        "VZ_OR_ID08", "VZ_ID08_TT",
        "UNION_D1", "UNION_D1_NC",
    ]
    engs_a_main = [
        "W1805_1635__NOSTOP", "W1805_1635__ST10",
        "W1830_1635__NOSTOP", "W1830_1635__ST10", "W1830_1635__ST125", "W1830_1635__ST15",
        "W1830_1555__NOSTOP", "W1830_1555__ST10",
        "W0930_1555__NOSTOP", "W0930_1555__ST10",
    ]
    for s in core_sigs:
        for e in engs_a_main:
            jobs.append(("A_CORE", s, e, "4IDX_EQ", False))
        # ES-weighted & ES-only on spread-cut windows (18:30-16:35 & 18:30-15:55 & 09:30-15:55)
        for e in ("W1830_1635__NOSTOP", "W1830_1635__ST10", "W1830_1555__ST10", "W0930_1555__ST10"):
            jobs.append(("A_ESWGT", s, e, "ES_WGT", False))
            jobs.append(("A_ESONLY", s, e, "ES_ONLY", False))

    # 5-market (with GC) control on D7 & UNION_D1
    for s in ("D7_D1", "D7_ALL", "D7_SWING_HOLD", "UNION_D1"):
        for e in ("W1830_1635__NOSTOP", "W1830_1635__ST10"):
            jobs.append(("A_5M_GC", s, e, "5M_EQ", False))
            jobs.append(("A_5M_GC", s, e, "GC_ONLY", False))

    # --- Block B: Blind Re-Entry Prop Lever (REENT_0m / REENT_30m vs FIXED) (~110 combos) ---
    reent_sigs = [
        "BENCH_IBS10", "C2_VZ_ALL", "C2_VZ_D1", "VBB_D1", "VBB_D1_2",
        "D7_D1", "TT_STD", "ID08_D1_3", "CONF_GE2_ALL", "VZ_OR_ID08", "UNION_D1",
    ]
    reent_engs = [
        "W1830_1635__ST075",
        "W1830_1635__RE0m_3S_ST075", "W1830_1635__RE30m_3S_ST075",
        "W1830_1635__RE0m_2S_ST10", "W1830_1635__RE0m_3S_ST10", "W1830_1635__RE30m_3S_ST10",
        "W1830_1635__RE0m_2S_ST125", "W1830_1635__RE30m_2S_ST125",
        "W1830_1555__RE0m_3S_ST10", "W1830_1555__RE30m_3S_ST10",
        "W0930_1555__RE0m_3S_ST075", "W0930_1555__RE0m_3S_ST10",
    ]
    for s in reent_sigs:
        for e in reent_engs:
            jobs.append(("B_REENT", s, e, "4IDX_EQ", False))
        for e in ("W1830_1635__RE0m_3S_ST10", "W1830_1635__RE30m_3S_ST10", "W1830_1635__RE0m_3S_ST075"):
            jobs.append(("B_REENT_ES", s, e, "ES_ONLY", False))

    # --- Block C: Causal Intraday Triggers on Day-1 Entry (~120 combos) ---
    trig_sigs = ["C2_VZ_D1", "C2_VZ_ALL", "VBB_D1", "D7_D1", "TT_STD", "ID08_D1", "CONF_GE2_ALL", "VZ_OR_ID08"]
    for s in trig_sigs:
        for eng_id, *_ in trig_specs:
            jobs.append(("C_TRIG", s, eng_id, "4IDX_EQ", True))
        # ES_ONLY on top 3-shot 1.0 ATR triggers
        for trig in ("barrida", "falla_de_rango", "vwap_reclamo", "giro", "climax"):
            jobs.append(("C_TRIG_ES", s, f"W1830_1635__T_{trig}_3S_ST10", "ES_ONLY", True))

    # --- Block D: ROT ES/GC Standalone & Cross-Asset Regime Gate (~28 combos) ---
    for s in ("ROT_ALL", "ROT_M1_3"):
        for u_nm in ("ES_ONLY", "GC_ONLY", "4IDX_EQ"):
            for e in ("W1830_1635__NOSTOP", "W1830_1635__ST10", "W0930_1555__ST10"):
                jobs.append(("D_ROT", s, e, u_nm, False))
    for s in ("D7_TT_ROT", "VZ_ROT", "VZ_ID08_ROT", "TT_ROT", "VBB_ROT"):
        for e in ("W1830_1635__NOSTOP", "W1830_1635__ST10", "W1830_1555__ST10"):
            jobs.append(("D_ROT_GATE", s, e, "4IDX_EQ", False))
            jobs.append(("D_ROT_GATE", s, e, "ES_ONLY", False))

    # Deduplicate jobs cleanly
    seen = set()
    uniq_jobs = []
    for j in jobs:
        key = (j[1], j[2], j[3])
        if key not in seen:
            seen.add(key)
            uniq_jobs.append(j)
    print(f"Total unique structured combinations to evaluate: {len(uniq_jobs)}", flush=True)

    # Cache aligned matrices by (eng, univ) and (sig, univ) for maximum speed
    aligned_exec_cache: dict[tuple[str, str], tuple[np.ndarray, ...]] = {}
    aligned_sig_cache: dict[tuple[str, str], np.ndarray] = {}

    results: list[dict[str, Any]] = []
    t_eval = time.time()
    for idx_j, (blk, sig_nm, eng_nm, univ_nm, is_trig) in enumerate(uniq_jobs):
        mkts, w_vec = UNIVERSES[univ_nm]
        ek = (eng_nm, univ_nm)
        if ek not in aligned_exec_cache:
            aligned_exec_cache[ek] = align_exec(eng_nm, mkts)
        sk = (sig_nm, univ_nm)
        if sk not in aligned_sig_cache:
            aligned_sig_cache[sk] = align_bool(sig_nm, mkts)

        br, cb, ch, nb, nh, nh_atr, shots = aligned_exec_cache[ek]
        smat = aligned_sig_cache[sk]
        cid = f"{sig_nm}__{eng_nm}__{univ_nm}"
        r = evaluate_combo(
            cid, blk, sig_nm, eng_nm, univ_nm,
            all_fechas, meses_u, mes_idx, year_u, year_idx,
            ibs10_any_day, ibs10_m_ref, ibs10_d_ref,
            w_vec, smat, br, cb, ch, nb, nh, nh_atr, shots, mkts, is_trig, reps_pl=400,
        )
        results.append(r)
        if (idx_j + 1) % 100 == 0 or (idx_j + 1) == len(uniq_jobs):
            print(f"  Evaluated {idx_j + 1}/{len(uniq_jobs)} combos ({time.time() - t_eval:.1f}s)", flush=True)

    # BH FDR over ALL non-benchmark OK trials!
    ok_nonbench = [i for i, r in enumerate(results) if r.get("status") == "OK" and r["sig"] != "BENCH_IBS10"]
    n_trials = len(ok_nonbench)
    if n_trials > 0:
        _, q_boot = bh_fdr([results[i]["p_boot"] for i in ok_nonbench], 0.10)
        _, q_pl = bh_fdr([results[i]["p_placebo"] for i in ok_nonbench], 0.10)
        for idx_r, qb, qp in zip(ok_nonbench, q_boot, q_pl):
            results[idx_r]["q_bh_boot"] = round(float(qb), 4)
            results[idx_r]["q_bh_placebo"] = round(float(qp), 4)
    for r in results:
        if "q_bh_boot" not in r:
            r["q_bh_boot"] = None
            r["q_bh_placebo"] = None

    # Plateau consistency per signal family (fraction of non-trigger variants with Sh_h > 0 and ni_sh > 0)
    plateau_by_sig: dict[str, dict[str, Any]] = {}
    for s_nm in sorted({r["sig"] for r in results}):
        sub = [r for r in results if r["sig"] == s_nm and r.get("status") == "OK"]
        if not sub:
            continue
        sh_arr = np.array([r["sh_hourly"] for r in sub], dtype=float)
        ni_arr = np.array([r["ni_sh"] for r in sub], dtype=float)
        s22_arr = np.array([r["s2022"]["sh"] for r in sub], dtype=float)
        ni22_arr = np.array([r["ni_2022_sh"] for r in sub], dtype=float)
        plateau_by_sig[s_nm] = dict(
            n_ok=len(sub),
            frac_pos_sh=round(float((sh_arr > 0).mean()), 3),
            frac_sh_ge_03=round(float((sh_arr >= 0.30).mean()), 3),
            frac_pos_ni_sh=round(float((ni_arr > 0).mean()), 3),
            frac_ni_sh_ge_03=round(float((ni_arr >= 0.30).mean()), 3),
            frac_pos_2022=round(float((s22_arr > 0).mean()), 3),
            frac_pos_ni_2022=round(float((ni22_arr > 0).mean()), 3),
            med_sh=round(float(np.median(sh_arr)), 3),
            med_ni_sh=round(float(np.median(ni_arr)), 3),
            max_sh=round(float(np.max(sh_arr)), 3),
            max_ni_sh=round(float(np.max(ni_arr)), 3),
        )

    # Strict survivor count under brutal prop + NO_IBS10 criteria
    survivors_strict = [
        r for r in results
        if r.get("status") == "OK"
        and r["sig"] != "BENCH_IBS10"
        and r["sh_hourly"] >= 0.45
        and r["sh_no3"] >= 0.30
        and r["s2022"]["sh"] > 0.0
        and r["ni_sh"] >= 0.35
        and r["ni_sh_no3"] >= 0.20
        and r["ni_2022_sh"] > 0.0
        and r["p_placebo"] <= 0.05
    ]
    survivors_moderate = [
        r for r in results
        if r.get("status") == "OK"
        and r["sig"] != "BENCH_IBS10"
        and r["sh_hourly"] >= 0.30
        and r["sh_no3"] >= 0.15
        and r["ni_sh"] >= 0.25
        and r["ni_2022_sh"] > 0.0
        and r["p_placebo"] <= 0.10
    ]

    summary = dict(
        familia=FAMILIA,
        bloque="A5_DESC_ONLY",
        holdout_primera_sesion=HOLDOUT_PRIMERA_SESION,
        n_desc_months=int(len(meses_u)),
        fecha_min=int(all_fechas[0]),
        fecha_max=int(all_fechas[-1]),
        total_combos=len(results),
        n_trials_nonbench_ok=n_trials,
        n_q_bh_boot_le_010=sum(1 for i in ok_nonbench if results[i]["q_bh_boot"] <= 0.10),
        n_q_bh_placebo_le_010=sum(1 for i in ok_nonbench if results[i]["q_bh_placebo"] <= 0.10),
        n_survivors_strict=len(survivors_strict),
        n_survivors_moderate=len(survivors_moderate),
        ibs10_benchmark=dict(
            dias=int(ibs10_any_day.sum()),
            R_mes_hourly=round(float(ibs10_m_ref.mean()), 4),
            sh_hourly=round(_sharpe_m(ibs10_m_ref), 3),
        ),
        elapsed_sec=round(time.time() - t0, 1),
    )

    out_payload = dict(
        summary=summary,
        plateau_by_sig=plateau_by_sig,
        survivors_strict=sorted(survivors_strict, key=lambda x: x["ni_sh"], reverse=True),
        survivors_moderate=sorted(survivors_moderate, key=lambda x: x["ni_sh"], reverse=True),
        benchmarks=[r for r in results if r["sig"] == "BENCH_IBS10"],
        results=results,
    )

    out_json = OUT_DIR / "RESULTADOS_KAGGLE.json"
    out_json.write_text(json.dumps(out_payload, indent=1), encoding="utf-8")

    # Also write compact CSV for quick inspection
    rows_csv = []
    for r in results:
        if r.get("status") != "OK":
            continue
        rows_csv.append({
            "id": r["id"], "block": r["block"], "sig": r["sig"], "eng": r["eng"], "univ": r["univ"],
            "ops": r["ops"], "dias": r["dias"], "dias_mes": r["dias_mes"], "fill_rate": r["fill_rate"],
            "avg_shots": r["avg_shots"], "bruto_op": r["bruto_op"], "costo_b": r["costo_base_op"],
            "costo_h": r["costo_hourly_op"], "neto_b": r["neto_base_op"], "neto_h": r["neto_hourly_op"],
            "R_mes_b": r["R_mes_base"], "R_mes_h": r["R_mes_hourly"], "ATR_mes_h": r["ATR_mes_hourly"],
            "sh_b": r["sh_base"], "sh_h": r["sh_hourly"], "sh_no3": r["sh_no3"],
            "p_boot": r["p_boot"], "p_pl": r["p_placebo"], "q_boot": r["q_bh_boot"], "q_pl": r["q_bh_placebo"],
            "sh_2018": r["s2018"]["sh"], "sh_2022": r["s2022"]["sh"], "Rm_2022": r["s2022"]["R_mes"],
            "pct_ov_ibs": r["pct_ov_ibs10"], "corr_ibs": r["corr_ibs10"], "dSh_ibs": r["delta_sh_ibs"],
            "ni_dias": r["ni_dias"], "ni_neto": r["ni_neto_op"], "ni_Rm": r["ni_R_mes"],
            "ni_sh": r["ni_sh"], "ni_sh_no3": r["ni_sh_no3"], "ni_22_sh": r["ni_2022_sh"],
            "worst_d": r["worst_day_r"], "worst_m": r["worst_month_r"], "mdd_m": r["mdd_m_r"],
            "mkts_pos": r["mkts_pos"], "anios_pos": r["anios_pos"],
        })
    pd.DataFrame(rows_csv).to_csv(OUT_DIR / "RESULTADOS_KAGGLE.csv", index=False)

    print("\n=== SUMMARY ===", flush=True)
    print(json.dumps(summary, indent=2), flush=True)

    # Print top 15 by ni_sh (NO_IBS10 Sharpe) among non-benchmark
    top_ni = sorted([r for r in results if r.get("status") == "OK" and r["sig"] != "BENCH_IBS10"], key=lambda x: x["ni_sh"], reverse=True)[:15]
    print("\n=== TOP 15 BY NO_IBS10 SHARPE (HOURLY SPREAD) ===", flush=True)
    for r in top_ni:
        print(
            f"{r['id']:52s} | d/m={r['dias_mes']:4.1f} | netH={r['neto_hourly_op']:+.3f} | "
            f"Sh={r['sh_hourly']:+.2f} (no3={r['sh_no3']:+.2f}) | 22+={r['s2022']['sh']:+.2f} | "
            f"NI_Sh={r['ni_sh']:+.2f} (NI22={r['ni_2022_sh']:+.2f}) | pPl={r['p_placebo']:.3f} qPl={r['q_bh_placebo']}",
            flush=True,
        )


if __name__ == "__main__":
    main()
