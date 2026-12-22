#!/usr/bin/env python3
"""Forensic Audit Kernel v2 for S2I_NEON_IBS (STRICTLY A5 DESC ONLY).

PREREGISTRO: S2I_NEON_IBS_AUDITORIA_V2_DESC_20261221
FAMILIA = "S2I_NEON_IBS"
HOLDOUT_PRIMERA_SESION = 20261001

Tests:
A) Upper/lower GIRO plateau (atr 0.20..0.70) across S075/S100, T2/T3, IBS10/IBS15, 4EW/ES_HEAVY
B) Exact paired monthly t-tests vs blind re-entry (REENT) and unstopped baseline (FIJA_SIN_STOP)
C) Weekday Mon-Fri decomposition by epoch (2006-13, 2014-21, 2022-26) to audit EX_FRI
D) Entry-hour anatomy & cross-trigger blend (GIRO + VWAP + FALLA_0930, 1 R/day cap)
E) Prop LucidFlex drawdown & rolling-loss survival metrics (all hourly-spread adjusted!)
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

FAMILIA = "S2I_NEON_IBS"
PREREGISTRO = "S2I_NEON_IBS_AUDITORIA_V2_DESC_20261221"
HOLDOUT_PRIMERA_SESION = 20261001
HOLDOUT_PRIMERA_SESION_INT = 20261001
HOLDOUT_APERTURA_UTC_NS = 1_790_805_600_000_000_000
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))

_A5_CACHE: dict[int, dict[int, str]] = {}


def a5_meses(anio: int) -> dict[int, str]:
    y = int(anio)
    if y in _A5_CACHE:
        return _A5_CACHE[y]
    sem = int.from_bytes(hashlib.sha256(f"{A5_SEMILLA}:{y}".encode()).digest()[:8], "little")
    perm = np.random.default_rng(sem).permutation(np.arange(1, 13))
    out: dict[int, str] = {}
    i = 0
    for nombre, k in A5_REPARTO:
        for m in perm[i : i + k]:
            out[int(m)] = nombre
        i += k
    _A5_CACHE[y] = out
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


INDICES_4 = ("ES", "NQ", "YM", "RTY")
M0 = -360
COLUMNAS_MIN = 1380
HUECO_MAX_DIAS = 5
TICK_SIZE = {"ES": 0.25, "NQ": 0.25, "YM": 1.0, "RTY": 0.1}
FRIC_BASE_PT = {"ES": 1.1550, "NQ": 1.9775, "YM": 7.4900, "RTY": 0.5761}
FRIC_ADV_PT = {"ES": 1.6550, "NQ": 2.4775, "YM": 9.4900, "RTY": 0.7761}


def build_hourly_extra_pts(sym: str) -> tuple[np.ndarray, np.ndarray]:
    ts = TICK_SIZE[sym]
    tables = {
        "ES": [(-360, -355, 0.80, 1.00), (-355, -345, 0.23, 0.36), (-345, -330, 0.17, 0.28), (-330, -240, 0.09, 0.15),
               (-240, 180, 0.07, 0.10), (180, 500, 0.04, 0.04), (500, 570, 0.02, 0.02), (570, 960, 0.00, 0.00), (960, 1020, 0.14, 0.14)],
        "NQ": [(-360, -355, 7.62, 8.80), (-355, -345, 4.33, 6.62), (-345, -330, 4.70, 5.80), (-330, -240, 3.665, 4.50),
               (-240, 180, 2.97, 3.30), (180, 500, 2.25, 2.25), (500, 570, 1.37, 1.37), (570, 960, 0.53, 0.53), (960, 1020, 2.50, 2.50)],
        "YM": [(-360, -355, 8.56, 9.50), (-355, -345, 2.53, 5.39), (-345, -330, 2.32, 3.50), (-330, -240, 1.579, 2.20),
               (-240, 180, 1.28, 1.50), (180, 500, 0.98, 0.98), (500, 570, 0.51, 0.51), (570, 960, 0.04, 0.04), (960, 1020, 0.69, 0.69)],
        "RTY": [(-360, -355, 4.50, 5.50), (-355, -345, 3.20, 4.20), (-345, -330, 2.50, 3.20), (-330, -240, 1.80, 2.30),
                (-240, 180, 1.40, 1.60), (180, 500, 1.00, 1.00), (500, 570, 0.50, 0.50), (570, 960, 0.00, 0.00), (960, 1020, 0.80, 0.80)],
    }
    norm = np.zeros(COLUMNAS_MIN, dtype=np.float64)
    sun = np.zeros(COLUMNAS_MIN, dtype=np.float64)
    for m0, m1, tn, ts_ in tables[sym]:
        norm[max(0, m0 - M0) : min(COLUMNAS_MIN, m1 - M0)] = tn * ts
        sun[max(0, m0 - M0) : min(COLUMNAS_MIN, m1 - M0)] = ts_ * ts
    return norm, sun


def find_data_dir() -> Path:
    for p in (Path("/kaggle/input/edgelab-nt8-m1-futuros"), Path("/kaggle/input/datasets/nicolasbuttaro/edgelab-nt8-m1-futuros")):
        if (p / "ES_M1_nonadj_utc.parquet").exists():
            return p
    for fp in Path("/kaggle/input").rglob("ES_M1_nonadj_utc.parquet"):
        return fp.parent
    raise FileNotFoundError("Dataset not found")


def fecha_operativa(idx: pd.DatetimeIndex) -> np.ndarray:
    t = idx + pd.Timedelta(hours=6)
    return (t.year * 10000 + t.month * 100 + t.day).to_numpy(dtype=np.int64)


def detectar_empalmes_k68(df: pd.DataFrame) -> dict[int, float]:
    t = df.index
    dt_ns = np.diff(t.values)
    idx_r = np.flatnonzero(dt_ns >= np.timedelta64(30, "m")) + 1
    if not len(idx_r):
        return {}
    horas = dt_ns[idx_r - 1] / np.timedelta64(1, "h")
    salto = df["o"].to_numpy(float)[idx_r] - df["c"].to_numpy(float)[idx_r - 1]
    ti = pd.DatetimeIndex(t[idx_r])
    minuto = ti.hour * 60 + ti.minute
    sm = horas < 3
    hab = pd.Series(minuto[sm]).groupby(ti.year[sm]).agg(lambda x: x.mode().iloc[0]).reindex(ti.year).ffill().bfill().to_numpy() if sm.any() else np.full(len(ti), 1080)
    fuera = np.abs(((minuto - hab + 720) % 1440) - 720) >= 120
    tipo = np.where(horas < 3, "corta", np.where(fuera & (horas >= 4), "anomala", np.where(horas >= 22, "larga", "otra")))
    r = pd.DataFrame({"salto": salto, "horas": horas, "tipo": tipo}, index=ti)
    r = r[r["horas"] < 96]
    larga = r["tipo"] == "larga"
    med = float(np.median(np.abs(r.loc[larga, "salto"]))) if larga.any() else 0.0
    v = r[r.index.month.isin((3, 6, 9, 12)) & (r.index.day >= 4) & (r.index.day <= 18)]
    sosp = v[(v["tipo"] == "anomala") | ((v["tipo"] == "larga") & (v["salto"].abs() >= 4.0 * (med or 1e-12)))]
    out: dict[int, float] = {}
    for ts_i, sv in zip(pd.DatetimeIndex(sosp.index), sosp["salto"].to_numpy(float)):
        fe = int(fecha_operativa(pd.DatetimeIndex([ts_i]))[0])
        if abs(sv) > abs(out.get(fe, 0.0)):
            out[fe] = float(sv)
    return out


def minuto_col(hhmm: str) -> int:
    m = int(hhmm[:2]) * 60 + int(hhmm[3:])
    return (m - 1440 if m >= 1080 else m) - M0


def load_market_desc(sym: str, data_dir: Path) -> dict[str, Any]:
    raw = pd.read_parquet(data_dir / f"{sym}_M1_nonadj_utc.parquet")
    t_utc = pd.DatetimeIndex(raw.index if "datetime" not in raw else raw["datetime"]).astype("datetime64[ns]")
    ok = t_utc.asi8 < HOLDOUT_APERTURA_UTC_NS
    raw, t_utc = raw.loc[ok], t_utc[ok]
    ny = t_utc.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    df = pd.DataFrame({k: raw[c].to_numpy(float) for k, c in (("o", "open"), ("h", "high"), ("l", "low"), ("c", "close"), ("v", "volume"))}, index=ny)
    del raw
    fe_all = fecha_operativa(df.index)
    u_fe = np.unique(fe_all)
    assert int(u_fe.max()) < HOLDOUT_PRIMERA_SESION_INT
    bmap = {int(f): a5_bloque(int(f)) for f in u_fe}
    df = df.loc[np.array([bmap[int(f)] == "DESC" for f in fe_all], dtype=bool)].sort_index()
    saltos = detectar_empalmes_k68(df)
    idx = pd.DatetimeIndex(df.index)
    f = fecha_operativa(idx)
    hm = idx.hour.to_numpy() * 60 + idx.minute.to_numpy()
    m_rel = np.where(hm >= 1080, hm - 1440, hm)
    ses = np.unique(f)
    n_ses = len(ses)
    dts = [dt.date(int(x) // 10000, int(x) // 100 % 100, int(x) % 100) for x in ses]
    contigua = np.r_[False, np.array([(b - a).days for a, b in zip(dts[:-1], dts[1:])]) <= HUECO_MAX_DIAS]
    empalme = np.isin(ses, list(saltos.keys()))
    limpia = contigua & (~empalme) & (~np.r_[False, empalme[:-1]])
    dow = np.array([d.weekday() for d in dts], dtype=np.int64)
    ok_c = (m_rel - M0 >= 0) & (m_rel - M0 < COLUMNAS_MIN)
    ri, ci = np.searchsorted(ses, f[ok_c]), (m_rel[ok_c] - M0).astype(np.int64)
    mats = {}
    for k in ("o", "h", "l", "c", "v"):
        arr = np.full((n_ses, COLUMNAS_MIN), np.nan, dtype=np.float64)
        arr[ri, ci] = df[k].to_numpy(float)[ok_c]
        mats[k.upper()] = arr
    del df
    gc.collect()
    c930, c1555, c1556 = minuto_col("09:30"), minuto_col("15:55"), minuto_col("15:56")
    Hs, Ls = mats["H"][:, c930:c1555], mats["L"][:, c930:c1555]
    hay = np.isfinite(Hs).any(1)
    h55 = np.where(hay, np.max(np.where(np.isfinite(Hs), Hs, -np.inf), 1), np.nan)
    l55 = np.where(hay, np.min(np.where(np.isfinite(Ls), Ls, np.inf), 1), np.nan)
    W = mats["O"][:, c1555 : c1555 + 6]
    okw = np.isfinite(W)
    c_open = np.where(okw.any(1), W[np.arange(n_ses), okw.argmax(1)], np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        ibs_t = np.where(h55 > l55, (c_open - l55) / (h55 - l55), np.nan)
    ibs_prev = np.full(n_ses, np.nan)
    ibs_prev[1:] = ibs_t[:-1]
    ibs_prev[~contigua] = np.nan
    H6, L6 = mats["H"][:, c930:c1556], mats["L"][:, c930:c1556]
    hay6 = np.isfinite(H6).any(1)
    h56 = np.where(hay6, np.max(np.where(np.isfinite(H6), H6, -np.inf), 1), np.nan)
    l56 = np.where(hay6, np.min(np.where(np.isfinite(L6), L6, np.inf), 1), np.nan)
    atr20 = pd.Series(np.where(h56 > l56, h56 - l56, np.nan)).rolling(20, min_periods=10).mean().shift(1).to_numpy(float)
    ex_norm, ex_sun = build_hourly_extra_pts(sym)
    return dict(sym=sym, ses=ses, dow=dow, limpia=limpia, ibs_prev=ibs_prev, atr20=atr20, ex_norm=ex_norm, ex_sun=ex_sun, **mats)


@njit(cache=False)
def _extremo(X: np.ndarray, n: int, signo: float) -> np.ndarray:
    f, c = X.shape
    Y = np.full((f, c), np.nan)
    cola = np.empty(c, np.int64)
    for i in range(f):
        a = b = 0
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


@njit(cache=False)
def _nuevo_nb(x: np.ndarray) -> np.ndarray:
    f, c = x.shape
    y = np.zeros((f, c), dtype=np.bool_)
    for i in range(f):
        y[i, 0] = x[i, 0]
        for j in range(1, c):
            y[i, j] = x[i, j] and (not x[i, j - 1])
    return y


@njit(cache=False)
def _vwap_nb(H: np.ndarray, L: np.ndarray, C: np.ndarray, V: np.ndarray) -> np.ndarray:
    f, c = C.shape
    out = np.full((f, c), np.nan)
    for i in range(f):
        av = apv = 0.0
        for j in range(c):
            v = V[i, j]
            if np.isfinite(v) and v > 0.0 and np.isfinite(H[i, j]) and np.isfinite(L[i, j]) and np.isfinite(C[i, j]):
                av += v
                apv += v * (H[i, j] + L[i, j] + C[i, j]) / 3.0
            if av > 0.0:
                out[i, j] = apv / av
    return out


def trig_giro(H, L, Cf, u, atr, velas=5, mem=60):
    max_m = _extremo(H, mem, 1.0)
    min_v2 = _extremo(L, velas * 2, -1.0)
    max_v = _extremo(H, velas, 1.0)
    pmv = np.full_like(max_v, np.nan)
    pmv[:, 1:] = max_v[:, :-1]
    return _nuevo_nb(((max_m - min_v2) >= (atr * u[:, None])) & (Cf > pmv))


def trig_vwap(C, Cf, W, u, min_ab, atr):
    diff = np.where(np.isfinite(C), Cf - W, np.nan)
    ab = _extremo(diff, min_ab, 1.0)
    le = _extremo(diff, min_ab, -1.0)
    pab, ple = np.full_like(ab, np.nan), np.full_like(le, np.nan)
    pab[:, 1:], ple[:, 1:] = ab[:, :-1], le[:, :-1]
    return _nuevo_nb((Cf > W) & (pab < 0.0) & (ple <= -atr * u[:, None]))


def trig_falla(L, Cf, i0, rango, esp):
    b = L[:, i0 : i0 + rango]
    ok = np.isfinite(b).any(1)
    base = np.where(ok, np.min(np.where(np.isfinite(b), b, np.inf), 1), np.nan)[:, None]
    d = (_extremo(L, esp, -1.0) < base) & (Cf > base)
    d[:, : i0 + rango] = False
    return _nuevo_nb(d)


@njit(cache=False)
def sim_trig_full_nb(D, O, H, L, u, dow, valid, i0, hasta, i1, stop_atr, tope, fric_base, fric_adv, ex_norm, ex_sun):
    """Returns (bruto_atr, c_base_atr, c_hor_atr, c_adv_hor_atr, shots, first_entry_col)."""
    n, cols = O.shape
    br = np.full(n, np.nan)
    cb = np.full(n, np.nan)
    ch = np.full(n, np.nan)
    cah = np.full(n, np.nan)
    sh = np.zeros(n, dtype=np.int64)
    fe = np.full(n, -1, dtype=np.int64)
    for i in range(n):
        if not valid[i] or not np.isfinite(u[i]) or u[i] <= 0.0:
            continue
        ui = u[i]
        fin = -1
        for q in range(i1, min(i1 + 16, cols)):
            if np.isfinite(O[i, q]):
                fin = q
                break
        if fin < 0 or fin <= i0:
            continue
        px = O[i, fin]
        risk = ui * (stop_atr if stop_atr > 0.0 else 1.0)
        hay_stop = stop_atr > 0.0
        j, k = i0, 0
        sb = scb = sch = scah = 0.0
        lim_j = min(hasta, fin)
        while j < lim_j and k < tope:
            if not D[i, j]:
                j += 1
                continue
            e = j + 1
            while e < fin and not np.isfinite(O[i, e]):
                e += 1
            if e >= fin or e > j + 15:
                j += 1
                continue
            if k == 0:
                fe[i] = e
            pe = O[i, e]
            sp = pe - risk if hay_stop else -1e18
            sale, x = px, fin
            for m in range(e, fin):
                if not np.isfinite(L[i, m]):
                    continue
                if hay_stop and L[i, m] <= sp:
                    sale = min(sp, O[i, m]) if (m > e and np.isfinite(O[i, m])) else sp
                    x = m
                    break
            ex_pt = ex_sun[e] if dow[i] == 0 else ex_norm[e]
            sb += (sale - pe) / ui
            scb += fric_base / ui
            sch += (fric_base + ex_pt) / ui
            scah += (fric_adv + ex_pt) / ui
            k += 1
            j = max(x, j + 1)
        if k > 0:
            br[i], cb[i], ch[i], cah[i], sh[i] = sb, scb, sch, scah, k
    return br, cb, ch, cah, sh, fe


def sharpe_m(m: np.ndarray) -> float:
    sd = float(np.std(m, ddof=1)) if len(m) >= 6 else 0.0
    return 0.0 if sd <= 1e-12 else float(m.mean() / sd * math.sqrt(12.0))


def paired_ttest(m_a: np.ndarray, m_b: np.ndarray) -> dict[str, float]:
    diff = m_a - m_b
    n = len(diff)
    mu = float(diff.mean())
    sd = float(diff.std(ddof=1))
    t = 0.0 if sd <= 1e-12 else mu / (sd / math.sqrt(n))
    # One-sided normal/bootstrap p-value for H1: A > B
    rng = np.random.default_rng(20261221)
    boot = rng.choice(diff - mu, size=(5000, n)).mean(axis=1)
    p = float((boot >= mu).mean())
    return dict(delta_R_mes=round(mu, 4), t_stat=round(t, 2), p_one_sided=round(p, 4))


def prop_survival(day_pnl: np.ndarray) -> dict[str, Any]:
    eq = np.cumsum(day_pnl)
    pk = np.maximum.accumulate(np.r_[0.0, eq])[1:]
    dd = pk - eq
    # Rolling 5-day and 20-day worst windows
    s = pd.Series(day_pnl)
    w5 = float(s.rolling(5).sum().min())
    w20 = float(s.rolling(20).sum().min())
    # Max consecutive losing active days
    act = day_pnl[day_pnl != 0.0]
    max_consec = cur = 0
    for v in act:
        if v < 0:
            cur += 1
            max_consec = max(max_consec, cur)
        else:
            cur = 0
    # LucidFlex 50K ($2,000 EOD DD): if 1 R = $250 (0.5% of 50K) -> bust at -8.0 R; if 1 R = $400 -> bust at -5.0 R
    return dict(
        worst_1d_R=round(float(day_pnl.min()), 3),
        worst_5d_R=round(w5, 3),
        worst_20d_R=round(w20, 3),
        mdd_R=round(float(dd.max()), 3),
        max_consec_loss_days=int(max_consec),
        survives_5R_dd=bool(float(dd.max()) < 5.0),
        survives_8R_dd=bool(float(dd.max()) < 8.0),
    )


def main() -> None:
    t0 = time.time()
    data_dir = find_data_dir()
    mkts = {s: load_market_desc(s, data_dir) for s in INDICES_4}
    for s, M in mkts.items():
        M["Cf"] = _llenar(M["C"])
        M["VWAP"] = _vwap_nb(M["H"], M["L"], M["C"], M["V"])

    master_dates = np.unique(np.concatenate([mkts[s]["ses"] for s in INDICES_4]))
    u_months, m_idx = np.unique(master_dates // 100, return_inverse=True)
    n_master, n_m = len(master_dates), len(u_months)
    m22 = u_months >= 202201
    pos_map = {s: np.searchsorted(master_dates, mkts[s]["ses"]) for s in INDICES_4}

    EW4 = np.array([0.25, 0.25, 0.25, 0.25])
    ES_HEAVY = np.array([0.50, 0.20, 0.15, 0.15])

    def run_strategy(name: str, trig_fn, start_h: str, end_h: str, hasta_h: str, stop_atr: float, tope: int,
                     th: float = 0.10, weights: np.ndarray = EW4, ex_fri: bool = False):
        i0, i1, ha = minuto_col(start_h), minuto_col(end_h), minuto_col(hasta_h)
        Rh = np.zeros((n_master, 4))
        Rah = np.zeros((n_master, 4))
        E = np.zeros((n_master, 4), dtype=bool)
        V = np.zeros((n_master, 4), dtype=bool)
        FE_list = []
        Sh_list = []
        for ci, s in enumerate(INDICES_4):
            M = mkts[s]
            pm = pos_map[s]
            D = trig_fn(M, i0)
            br, cb, ch, cah, sh, fe = sim_trig_full_nb(
                D, M["O"], M["H"], M["L"], M["atr20"], M["dow"], M["limpia"],
                i0, ha, i1, stop_atr, tope, FRIC_BASE_PT[s], FRIC_ADV_PT[s], M["ex_norm"], M["ex_sun"],
            )
            cond = (M["ibs_prev"] < th) & np.isfinite(M["ibs_prev"])
            if ex_fri:
                cond &= (M["dow"] != 4)
            ok = (sh > 0) & np.isfinite(M["ibs_prev"])
            act = cond & ok
            Rh[pm, ci] = np.where(ok, br - ch, 0.0)
            Rah[pm, ci] = np.where(ok, br - cah, 0.0)
            E[pm, ci] = act
            V[pm, ci] = ok
            FE_list.extend(fe[act].tolist())
            Sh_list.extend(sh[act].tolist())

        day_h = np.where(E, Rh, 0.0) @ weights
        day_ah = np.where(E, Rah, 0.0) @ weights
        mh = np.bincount(m_idx, weights=day_h, minlength=n_m)
        mah = np.bincount(m_idx, weights=day_ah, minlength=n_m)

        # Entry hour anatomy (ET hour)
        fe_arr = np.array([c for c in FE_list if c >= 0])
        if len(fe_arr):
            m_rel = fe_arr + M0
            pct_globex = round(float((m_rel < 180).mean()), 3)       # 18:00-02:59
            pct_london = round(float(((m_rel >= 180) & (m_rel < 570)).mean()), 3)  # 03:00-09:29
            pct_rth = round(float((m_rel >= 570).mean()), 3)         # 09:30+
        else:
            pct_globex = pct_london = pct_rth = 0.0

        # Bootstrap p & circular placebo
        rng = np.random.default_rng(20261221)
        mu = float(mh.mean())
        p_boot = float((rng.choice(mh - mu, size=(4000, n_m)).mean(1) >= mu).mean())
        obs = float(Rh[E].mean()) if E.any() else 0.0
        ge = 0
        for shf in rng.integers(15, n_master - 15, size=400):
            wk = np.roll(E, int(shf), axis=0) & V
            if wk.any() and float(Rh[wk].mean()) >= obs:
                ge += 1
        p_pl = float((1 + ge) / 401.0)

        return dict(
            id=name,
            ops=int(E.sum()),
            dias=int(E.any(1).sum()),
            dias_mes=round(float(E.any(1).sum() / n_m), 2),
            shots=round(float(np.mean(Sh_list)), 2) if Sh_list else 0.0,
            netH_op=round(obs, 4),
            netAdvH_op=round(float(Rah[E].mean()), 4) if E.any() else 0.0,
            RmH=round(float(mh.mean()), 4),
            RmAdvH=round(float(mah.mean()), 4),
            ShH=round(sharpe_m(mh), 3),
            ShAdvH=round(sharpe_m(mah), 3),
            no3=round(sharpe_m(np.sort(mh)[:-3]), 3),
            Rm22=round(float(mh[m22].mean()), 4),
            Sh22=round(sharpe_m(mh[m22]), 3),
            p_boot=round(p_boot, 4),
            p_placebo=round(p_pl, 4),
            worst_month=round(float(mh.min()), 3),
            prop=prop_survival(day_h),
            entry_timing=dict(globex_1800_0300=pct_globex, london_0300_0930=pct_london, rth_0930_plus=pct_rth),
            _mh=mh,
            _day=day_h,
        )

    # Trigger factories
    f_imm = lambda M, i0: np.assign if False else (lambda D: (D.__setitem__((slice(None), slice(i0, None)), True) or D))(np.zeros(M["C"].shape, dtype=np.bool_))
    def make_imm():
        def fn(M, i0):
            D = np.zeros(M["C"].shape, dtype=np.bool_)
            D[:, i0:] = True
            return D
        return fn
    def make_giro(atr, v=5, mem=60):
        return lambda M, i0: trig_giro(M["H"], M["L"], M["Cf"], M["atr20"], atr, v, mem)
    def make_vwap(ma, atr):
        return lambda M, i0: trig_vwap(M["C"], M["Cf"], M["VWAP"], M["atr20"], ma, atr)
    def make_falla(r, e):
        return lambda M, i0: trig_falla(M["L"], M["Cf"], i0, r, e)

    # --- A) BASELINES + FULL GIRO PLATEAU (atr 0.20..0.70) + VWAP + FALLA ---
    runs = {}
    configs = [
        ("BASE_FIJA_1830_S00", make_imm(), "18:30", "16:35", "18:35", 0.0, 1, 0.10, EW4, False),
        ("BASE_FIJA_1830_S15", make_imm(), "18:30", "16:35", "18:35", 1.5, 1, 0.10, EW4, False),
        ("BASE_FIJA_0930_S10", make_imm(), "09:30", "16:35", "09:35", 1.0, 1, 0.10, EW4, False),
        ("CTRL_REENT_1830_S100_T3", make_imm(), "18:30", "16:35", "15:00", 1.0, 3, 0.10, EW4, False),
        ("CTRL_REENT_1830_S075_T3", make_imm(), "18:30", "16:35", "15:00", 0.75, 3, 0.10, EW4, False),
        ("EXFRI_FIJA_1830_S15", make_imm(), "18:30", "16:35", "18:35", 1.5, 1, 0.10, EW4, True),
    ]
    for atr in (0.20, 0.30, 0.40, 0.45, 0.50, 0.55, 0.60, 0.70):
        configs.append((f"GIRO_A{int(round(atr*100)):02d}_S100_T3_IBS10", make_giro(atr), "18:30", "16:35", "15:00", 1.0, 3, 0.10, EW4, False))
        configs.append((f"GIRO_A{int(round(atr*100)):02d}_S075_T3_IBS10", make_giro(atr), "18:30", "16:35", "15:00", 0.75, 3, 0.10, EW4, False))
    for atr in (0.40, 0.45, 0.50, 0.55, 0.60):
        configs.append((f"GIRO_A{int(round(atr*100)):02d}_S100_T3_ESHEAVY", make_giro(atr), "18:30", "16:35", "15:00", 1.0, 3, 0.10, ES_HEAVY, False))
        configs.append((f"GIRO_A{int(round(atr*100)):02d}_S100_T3_IBS15", make_giro(atr), "18:30", "16:35", "15:00", 1.0, 3, 0.15, EW4, False))
        configs.append((f"GIRO_A{int(round(atr*100)):02d}_S100_T3_EXFRI", make_giro(atr), "18:30", "16:35", "15:00", 1.0, 3, 0.10, EW4, True))
    for ma, atr in ((20, 0.15), (20, 0.25), (30, 0.20), (30, 0.25), (45, 0.25)):
        configs.append((f"VWAP_M{ma}_A{int(round(atr*100)):02d}_S100_T2", make_vwap(ma, atr), "18:30", "16:35", "15:00", 1.0, 2, 0.10, EW4, False))
        configs.append((f"VWAP_M{ma}_A{int(round(atr*100)):02d}_S100_T2_ESHEAVY", make_vwap(ma, atr), "18:30", "16:35", "15:00", 1.0, 2, 0.10, ES_HEAVY, False))
    configs.append(("FALLA_0930_R60_E120_S100_T2", make_falla(60, 120), "09:30", "16:35", "15:00", 1.0, 2, 0.10, EW4, False))
    configs.append(("FALLA_0930_R60_E120_S075_T2", make_falla(60, 120), "09:30", "16:35", "15:00", 0.75, 2, 0.10, EW4, False))

    for cfg in configs:
        r = run_strategy(*cfg)
        runs[r["id"]] = r

    # --- B) PAIRED MONTHLY CONTRASTS ---
    contrasts = {
        "GIRO_A50_S100_vs_REENT_S100_FULL": paired_ttest(runs["GIRO_A50_S100_T3_IBS10"]["_mh"], runs["CTRL_REENT_1830_S100_T3"]["_mh"]),
        "GIRO_A50_S100_vs_REENT_S100_2022": paired_ttest(runs["GIRO_A50_S100_T3_IBS10"]["_mh"][m22], runs["CTRL_REENT_1830_S100_T3"]["_mh"][m22]),
        "GIRO_A50_S100_vs_FIJA_S00_FULL": paired_ttest(runs["GIRO_A50_S100_T3_IBS10"]["_mh"], runs["BASE_FIJA_1830_S00"]["_mh"]),
        "GIRO_A50_S100_vs_FIJA_S00_2022": paired_ttest(runs["GIRO_A50_S100_T3_IBS10"]["_mh"][m22], runs["BASE_FIJA_1830_S00"]["_mh"][m22]),
        "GIRO_A50_S100_vs_FIJA_S15_FULL": paired_ttest(runs["GIRO_A50_S100_T3_IBS10"]["_mh"], runs["BASE_FIJA_1830_S15"]["_mh"]),
        "GIRO_A50_ESHEAVY_vs_REENT_S100_FULL": paired_ttest(runs["GIRO_A50_S100_T3_ESHEAVY"]["_mh"], runs["CTRL_REENT_1830_S100_T3"]["_mh"]),
        "VWAP_M20_A15_vs_REENT_S100_2022": paired_ttest(runs["VWAP_M20_A15_S100_T2"]["_mh"][m22], runs["CTRL_REENT_1830_S100_T3"]["_mh"][m22]),
        "FALLA_0930_vs_FIJA_0930_S10_FULL": paired_ttest(runs["FALLA_0930_R60_E120_S100_T2"]["_mh"], runs["BASE_FIJA_0930_S10"]["_mh"]),
        "EXFRI_S15_vs_FIJA_S15_FULL": paired_ttest(runs["EXFRI_FIJA_1830_S15"]["_mh"], runs["BASE_FIJA_1830_S15"]["_mh"]),
    }

    # --- C) WEEKDAY DECOMPOSITION BY EPOCH (AUDITING EX_FRI) ---
    weekday_audit = {}
    i0_1830, i1_1635 = minuto_col("18:30"), minuto_col("16:35")
    dow_names = ["Mon", "Tue", "Wed", "Thu", "Fri"]
    for stop_lbl, st_v in (("S00", 0.0), ("S15", 1.5)):
        rows_w = []
        for s in INDICES_4:
            M = mkts[s]
            D = np.zeros(M["C"].shape, dtype=np.bool_)
            D[:, i0_1830:] = True
            br, cb, ch, cah, sh, _ = sim_trig_full_nb(
                D, M["O"], M["H"], M["L"], M["atr20"], M["dow"], M["limpia"],
                i0_1830, i0_1830 + 16, i1_1635, st_v, 1, FRIC_BASE_PT[s], FRIC_ADV_PT[s], M["ex_norm"], M["ex_sun"],
            )
            act = (M["ibs_prev"] < 0.10) & (sh > 0)
            for idx_i in np.flatnonzero(act):
                rows_w.append((int(M["ses"][idx_i]), int(M["dow"][idx_i]), float(br[idx_i] - ch[idx_i])))
        dfw = pd.DataFrame(rows_w, columns=["ses", "dow", "R"])
        out_d = {}
        for d_i, d_nm in enumerate(dow_names):
            sub = dfw[dfw["dow"] == d_i]
            e1 = sub[sub["ses"] <= 20131231]["R"]
            e2 = sub[(sub["ses"] >= 20140101) & (sub["ses"] <= 20211231)]["R"]
            e3 = sub[sub["ses"] >= 20220101]["R"]
            out_d[d_nm] = dict(
                n=len(sub),
                all_mean=round(float(sub["R"].mean()), 4),
                ep_0613=round(float(e1.mean()), 4) if len(e1) else 0.0,
                ep_1421=round(float(e2.mean()), 4) if len(e2) else 0.0,
                ep_2226=round(float(e3.mean()), 4) if len(e3) else 0.0,
                n_2226=len(e3),
            )
        weekday_audit[stop_lbl] = out_d

    # --- D) CROSS-TRIGGER CORRELATION & PROP BLENDS (1 R/day BUDGET) ---
    blend_keys = ["GIRO_A50_S100_T3_IBS10", "GIRO_A50_S100_T3_ESHEAVY", "VWAP_M20_A15_S100_T2", "VWAP_M30_A25_S100_T2", "FALLA_0930_R60_E120_S100_T2", "BASE_FIJA_1830_S00"]
    corr_mat = {}
    for k1 in blend_keys:
        corr_mat[k1] = {k2: round(float(np.corrcoef(runs[k1]["_mh"], runs[k2]["_mh"])[0, 1]), 3) for k2 in blend_keys}

    blends = {}
    for bname, parts in (
        ("BLEND_50GIRO50_50VWAP", [("GIRO_A50_S100_T3_IBS10", 0.50), ("VWAP_M20_A15_S100_T2", 0.50)]),
        ("BLEND_50GIRO50_50FALLA", [("GIRO_A50_S100_T3_IBS10", 0.50), ("FALLA_0930_R60_E120_S100_T2", 0.50)]),
        ("BLEND_3WAY_GIRO_VWAP_FALLA", [("GIRO_A50_S100_T3_IBS10", 0.40), ("VWAP_M20_A15_S100_T2", 0.30), ("FALLA_0930_R60_E120_S100_T2", 0.30)]),
        ("BLEND_ESHEAVY_GIRO50_VWAP20", [("GIRO_A50_S100_T3_ESHEAVY", 0.50), ("VWAP_M20_A15_S100_T2_ESHEAVY", 0.50)]),
    ):
        day_b = sum(w * runs[k]["_day"] for k, w in parts)
        mh_b = sum(w * runs[k]["_mh"] for k, w in parts)
        rng = np.random.default_rng(20261221)
        mu = float(mh_b.mean())
        pb = float((rng.choice(mh_b - mu, size=(4000, n_m)).mean(1) >= mu).mean())
        blends[bname] = dict(
            RmH=round(mu, 4),
            ShH=round(sharpe_m(mh_b), 3),
            no3=round(sharpe_m(np.sort(mh_b)[:-3]), 3),
            Rm22=round(float(mh_b[m22].mean()), 4),
            Sh22=round(sharpe_m(mh_b[m22]), 3),
            p_boot=round(pb, 4),
            worst_month=round(float(mh_b.min()), 3),
            prop=prop_survival(day_b),
        )

    # Strip internal arrays before JSON serialization
    clean_runs = {k: {fk: fv for fk, fv in v.items() if not fk.startswith("_")} for k, v in runs.items()}

    print(f"=== AUDIT V2 COMPLETE in {time.time() - t0:.1f}s ===")
    print("\n--- GIRO DOSE-RESPONSE PLATEAU (S100 T3 IBS10) ---")
    for atr in (20, 30, 40, 45, 50, 55, 60, 70):
        x = clean_runs[f"GIRO_A{atr:02d}_S100_T3_IBS10"]
        et = x["entry_timing"]
        print(f"{x['id']:28s} d/m={x['dias_mes']:4.2f} netH={x['netH_op']:+.3f} advH={x['netAdvH_op']:+.3f} RmH={x['RmH']:+.3f} ShH={x['ShH']:+.2f} advSh={x['ShAdvH']:+.2f} no3={x['no3']:+.2f} 22Sh={x['Sh22']:+.2f} wm={x['worst_month']:+.2f} mdd={x['prop']['mdd_R']:4.2f} RTH%={et['rth_0930_plus']*100:4.1f}%")

    print("\n--- PAIRED CONTRASTS ---")
    for k, v in contrasts.items():
        print(f"{k:38s}: delta={v['delta_R_mes']:+.4f} R/m, t={v['t_stat']:+.2f}, p={v['p_one_sided']:.4f}")

    print("\n--- WEEKDAY AUDIT (S15) ---")
    for d_nm, dv in weekday_audit["S15"].items():
        print(f"{d_nm}: n={dv['n']:3d} all={dv['all_mean']:+.4f} | 06-13={dv['ep_0613']:+.4f} 14-21={dv['ep_1421']:+.4f} 22-26={dv['ep_2226']:+.4f} (n22={dv['n_2226']})")

    print("\n--- PROP BLENDS (1 R/day BUDGET) ---")
    for k, v in blends.items():
        print(f"{k:30s}: RmH={v['RmH']:+.3f} ShH={v['ShH']:+.2f} no3={v['no3']:+.2f} 22Sh={v['Sh22']:+.2f} wm={v['worst_month']:+.2f} mdd={v['prop']['mdd_R']:4.2f} wd={v['prop']['worst_1d_R']:+.2f} p={v['p_boot']:.4f}")

    out = dict(
        familia=FAMILIA,
        preregistro=PREREGISTRO,
        bloque="DESC_ONLY_A5",
        elapsed_sec=round(time.time() - t0, 1),
        runs=clean_runs,
        contrasts=contrasts,
        weekday_audit=weekday_audit,
        corr_matrix=corr_mat,
        blends=blends,
    )
    Path("AUDITORIA_V2_KAGGLE.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print("Saved AUDITORIA_V2_KAGGLE.json")


if __name__ == "__main__":
    main()
