#!/usr/bin/env python3
"""Local DESC-only companion sweep for TEMPORADA_INTL4 (DEUIDXEUR, FRAIDXEUR, JPNIDXJPY, AUSIDXAUD) + NKD.

STRICTLY A5 DESC ONLY (< 2026-10-01). Single-process (procesos=1).
All strategies are 100% flat daily (ZERO overnight carry), using exact real ask/bid execution on Dukascopy M1
and canonical EdgeLab friction on NKD (22.079 base / 32.079 adverse pts).
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from numba import njit

ROOT = Path(r"E:\EdgeLab-wt-s2i-neon-kaggle-20261221")
sys.path.insert(0, str(ROOT))

from edgelab import holdout  # noqa: E402
from edgelab.sdk.datos import cargar_vix_dtb3_causal, cargar_calendario_eventos, sesiones_y_velas_nt8  # noqa: E402

FAMILIA = "S2I_NEON_TEMPORADA"
HOLDOUT_PRIMERA_SESION = holdout.HOLDOUT_PRIMERA_SESION_INT
DK_ROOT = Path(r"E:\dukascopy_parquet_dev")
OUT_JSON = ROOT / "docs" / "research" / "s2i_neon_temporada" / "RESULTADOS_LOCAL_INTL.json"
NKD_COSTS = (22.079, 32.079)


def dias_post_trimestre(d: dt.date) -> int:
    lunes = d - dt.timedelta(days=d.weekday())
    qm = (lunes.month - 1) // 3 * 3
    fin_q = dt.date(lunes.year - 1, 12, 31) if qm == 0 else dt.date(lunes.year, qm + 1, 1) - dt.timedelta(days=1)
    return int((lunes - fin_q).days)


def season_mask_dates(fechas: np.ndarray, d_min: int = 10, d_max: int = 45, shift_days: int = 0) -> np.ndarray:
    out = np.zeros(len(fechas), dtype=bool)
    for i, f in enumerate(fechas):
        d = dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100)
        if d.weekday() >= 5:
            continue
        dq = dias_post_trimestre(d - dt.timedelta(days=shift_days))
        out[i] = (d_min <= dq <= d_max)
    return out


@njit(cache=False)
def sim_window_dk(
    AO: np.ndarray, BO: np.ndarray, BH: np.ndarray, BL: np.ndarray, BC: np.ndarray,
    MO: np.ndarray, MC: np.ndarray,
    u: np.ndarray, valid: np.ndarray, i0: int, i1: int, tol: int, stop_atr: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    n = AO.shape[0]
    ncols = AO.shape[1]
    gross = np.full(n, np.nan)
    net = np.full(n, np.nan)
    net_adv = np.full(n, np.nan)
    cost_r = np.full(n, np.nan)
    stopped = np.zeros(n, np.bool_)
    for i in range(n):
        if not valid[i] or not np.isfinite(u[i]) or u[i] <= 0.0:
            continue
        e = -1
        for j in range(i0, min(i0 + tol + 1, i1)):
            if np.isfinite(AO[i, j]) and np.isfinite(BO[i, j]):
                e = j
                break
        if e < 0:
            continue
        x = -1
        for j in range(i1, min(i1 + tol + 1, ncols)):
            if np.isfinite(BO[i, j]) and np.isfinite(AO[i, j]):
                x = j
                break
        if x < 0:
            for j in range(min(i1, ncols) - 1, max(e, i1 - tol - 1) - 1, -1):
                if np.isfinite(BC[i, j]) and np.isfinite(MC[i, j]):
                    x = j
                    break
            if x < 0:
                continue
            px_bid = BC[i, x]
            px_mid = MC[i, x]
            x_end = x + 1
            sp_exit = 2.0 * (px_mid - px_bid)
        else:
            px_bid = BO[i, x]
            px_mid = MO[i, x]
            x_end = x
            sp_exit = AO[i, x] - BO[i, x]
        pe_ask = AO[i, e]
        pe_mid = MO[i, e]
        sp_entry = AO[i, e] - BO[i, e]
        risk = u[i] * (stop_atr if stop_atr > 0.0 else 1.0)
        sale_bid = px_bid
        sale_mid = px_mid
        toca = False
        if stop_atr > 0.0:
            sp_lvl = pe_ask - risk
            for m in range(e, x_end):
                if not np.isfinite(BL[i, m]):
                    continue
                if BL[i, m] <= sp_lvl:
                    sale_bid = min(sp_lvl, BO[i, m]) if m > e else sp_lvl
                    sp_exit = AO[i, m] - BO[i, m]
                    sale_mid = sale_bid + 0.5 * sp_exit
                    toca = True
                    break
        g_r = (sale_mid - pe_mid) / risk
        n_r = (sale_bid - pe_ask) / risk
        c_real = g_r - n_r
        extra_sp = max(0.5 * (sp_entry + sp_exit), 0.0) / risk
        gross[i] = g_r
        cost_r[i] = c_real
        net[i] = n_r
        net_adv[i] = n_r - extra_sp
        stopped[i] = toca
    return gross, net, net_adv, cost_r, stopped


@njit(cache=False)
def sim_window_fut(
    O: np.ndarray, H: np.ndarray, L: np.ndarray, C: np.ndarray,
    u: np.ndarray, valid: np.ndarray, i0: int, i1: int, tol: int,
    stop_atr: float, cb: float, ca: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    n = O.shape[0]
    ncols = O.shape[1]
    gross = np.full(n, np.nan)
    net = np.full(n, np.nan)
    net_adv = np.full(n, np.nan)
    cost_r = np.full(n, np.nan)
    stopped = np.zeros(n, np.bool_)
    for i in range(n):
        if not valid[i] or not np.isfinite(u[i]) or u[i] <= 0.0:
            continue
        e = -1
        for j in range(i0, min(i0 + tol + 1, i1)):
            if np.isfinite(O[i, j]):
                e = j
                break
        if e < 0:
            continue
        x = -1
        for j in range(i1, min(i1 + tol + 1, ncols)):
            if np.isfinite(O[i, j]):
                x = j
                break
        if x < 0:
            for j in range(min(i1, ncols) - 1, max(e, i1 - tol - 1) - 1, -1):
                if np.isfinite(C[i, j]):
                    x = j
                    break
            if x < 0:
                continue
            px = C[i, x]
            x_end = x + 1
        else:
            px = O[i, x]
            x_end = x
        pe = O[i, e]
        risk = u[i] * (stop_atr if stop_atr > 0.0 else 1.0)
        sale = px
        toca = False
        if stop_atr > 0.0:
            sp = pe - risk
            for m in range(e, x_end):
                if not np.isfinite(L[i, m]):
                    continue
                if L[i, m] <= sp:
                    sale = min(sp, O[i, m]) if m > e else sp
                    toca = True
                    break
        g_r = (sale - pe) / risk
        gross[i] = g_r
        cost_r[i] = cb / risk
        net[i] = g_r - cb / risk
        net_adv[i] = g_r - ca / risk
        stopped[i] = toca
    return gross, net, net_adv, cost_r, stopped


def bh_fdr(ps: list[float]) -> list[float]:
    k = len(ps)
    if k == 0:
        return []
    p = np.clip(np.asarray(ps, dtype=float), 0.0, 1.0)
    ord_i = np.argsort(p, kind="mergesort")
    p_ord = p[ord_i]
    ranks = np.arange(1, k + 1, dtype=float)
    q_ord = np.minimum.accumulate(np.clip((k * p_ord) / ranks, 0.0, 1.0)[::-1])[::-1]
    qv = np.empty_like(q_ord)
    qv[ord_i] = q_ord
    return qv.tolist()


def eval_series(
    cid: str, fam: str, mkt: str, meta: dict[str, Any],
    fe: np.ndarray, g_all: np.ndarray, n_all: np.ndarray, a_all: np.ndarray, c_all: np.ndarray, st_all: np.ndarray,
    state_mask: np.ndarray, season_mask: np.ndarray, pl3_mask: np.ndarray, all_months: np.ndarray,
    seed: int = 20261221,
) -> dict[str, Any]:
    ok_val = np.isfinite(n_all)
    act = ok_val & state_mask & season_mask
    n_ops = int(act.sum())
    if n_ops < 20:
        return {"id": cid, "family": fam, "market": mkt, "meta": meta, "ops": n_ops, "status": "FEW_OPS"}
    rn, rg, ra, rc = n_all[act], g_all[act], a_all[act], c_all[act]
    fa = fe[act]
    ma = fa // 100
    m_s = pd.Series(rn).groupby(ma).sum().reindex(all_months).fillna(0.0).to_numpy(float)
    n_m = len(all_months)
    sd = float(m_s.std(ddof=1))
    sh = float(m_s.mean() / sd * math.sqrt(12.0)) if sd > 0 else 0.0
    m_no3 = np.sort(m_s)[:-3] if n_m > 6 else m_s
    sd3 = float(m_no3.std(ddof=1))
    sh_no3 = float(m_no3.mean() / sd3 * math.sqrt(12.0)) if sd3 > 0 else 0.0

    rec = fa >= 20220101
    net_rec = float(rn[rec].mean()) if int(rec.sum()) >= 5 else float("nan")
    m_rec_m = all_months[all_months >= 202201]
    if len(m_rec_m) >= 6 and int(rec.sum()) >= 5:
        m_r = pd.Series(rn[rec]).groupby(ma[rec]).sum().reindex(m_rec_m).fillna(0.0).to_numpy(float)
        sd_r = float(m_r.std(ddof=1))
        sh_rec = float(m_r.mean() / sd_r * math.sqrt(12.0)) if sd_r > 0 else 0.0
    else:
        sh_rec = float("nan")

    rng = np.random.default_rng(seed)
    p_boot = float((rng.choice(m_s - m_s.mean(), size=(5000, n_m)).mean(1) >= m_s.mean()).mean()) if sd > 0 else 1.0

    obs_mean = float(rn.mean())
    pl3_act = ok_val & state_mask & pl3_mask
    n_pl3 = int(pl3_act.sum())
    pl3_net = float(n_all[pl3_act].mean()) if n_pl3 >= 10 else float("nan")
    if n_pl3 >= 10:
        r_pl3 = n_all[pl3_act]
        se_d = math.sqrt(float(rn.var(ddof=1)) / n_ops + float(r_pl3.var(ddof=1)) / n_pl3)
        p_pl3 = float(0.5 * math.erfc((obs_mean - float(r_pl3.mean())) / se_d / math.sqrt(2.0))) if se_d > 0 else 1.0
    else:
        p_pl3 = 1.0

    # Weekday-preserving circular placebo (shifts in multiples of 5 trading days)
    max_w = max((len(fe) - 20) // 5, 2)
    shifts = rng.integers(3, max_w, size=400) * 5
    base_ok = ok_val & state_mask
    nz = np.where(base_ok, n_all, 0.0)
    ge = 0
    for sh_k in shifts:
        rot = np.roll(season_mask, int(sh_k)) & base_ok
        cs = int(rot.sum())
        if cs >= 10 and float(nz[rot].sum() / cs) >= obs_mean:
            ge += 1
    p_pl_circ = float((1 + ge) / (len(shifts) + 1))

    eq = np.cumsum(rn)
    peak = np.maximum.accumulate(np.r_[0.0, eq])[1:]
    mdd = float(np.max(peak - eq))
    yr_s = pd.Series(rn).groupby(fa // 10000).sum()

    return {
        "id": cid, "family": fam, "market": mkt, "meta": meta, "status": "OK",
        "ops": n_ops, "n_months": n_m, "ops_mes": round(n_ops / n_m, 2),
        "gross_R": round(float(rg.mean()), 4), "cost_R": round(float(rc.mean()), 4),
        "net_R": round(obs_mean, 4), "net_adv_R": round(float(ra.mean()), 4),
        "R_mes": round(float(m_s.mean()), 4), "sharpe": round(sh, 3), "sharpe_no3": round(sh_no3, 3),
        "n_2022_2026": int(rec.sum()),
        "net_2022_2026": None if not np.isfinite(net_rec) else round(net_rec, 4),
        "sharpe_2022_2026": None if not np.isfinite(sh_rec) else round(sh_rec, 3),
        "pl3w_R": None if not np.isfinite(pl3_net) else round(pl3_net, 4),
        "p_boot": round(p_boot, 4), "p_placebo_3w": round(p_pl3, 4), "p_placebo_circ": round(p_pl_circ, 4),
        "worst_day_R": round(float(np.min(rn)), 3), "worst_month_R": round(float(np.min(m_s)), 3),
        "mdd_R": round(mdd, 3), "win_rate": round(float((rn > 0).mean()), 3),
        "pos_years": f"{int((yr_s > 0).sum())}/{len(yr_s)}",
    }


def load_dk_cme_aligned(inst: str, tz_mode: str, vdf: pd.DataFrame) -> dict[str, Any]:
    """Load Dukascopy M1 strictly DESC.
    tz_mode='LOCAL': uses local market tz day (Europe/Berlin, Europe/Paris, Asia/Tokyo, Australia/Sydney).
    tz_mode='CME_NY': aligns to CME daily session (18:00 NY -> 16:59 NY next day, flat daily before 17:00 ET!).
    """
    d = pd.read_parquet(DK_ROOT / inst / f"{inst}_m1.parquet")
    d = d[d["time_utc_ns"] < holdout.HOLDOUT_APERTURA_UTC_NS].copy()
    t_utc = pd.to_datetime(d["time_utc_ns"].to_numpy(np.int64), unit="ns", utc=True)

    if tz_mode == "CME_NY":
        t = t_utc.tz_convert("America/New_York").tz_localize(None)
        t_op = t + pd.Timedelta(hours=6)
        f_all = (t_op.year * 10000 + t_op.month * 100 + t_op.day).to_numpy(np.int64)
        ny_m = (t.hour * 60 + t.minute).to_numpy(np.int64)
        col_m = np.where(ny_m >= 1080, ny_m - 1080, ny_m + 360)
        ncols = 1380
        min_bars = 200
    else:
        t = t_utc.tz_convert(tz_mode).tz_localize(None)
        f_all = (t.year * 10000 + t.month * 100 + t.day).to_numpy(np.int64)
        col_m = (t.hour * 60 + t.minute).to_numpy(np.int64)
        ncols = 1440
        min_bars = 200

    u_f = np.unique(f_all)
    desc_dates = sorted(int(x) for x in u_f if holdout.a5_bloque(int(x)) == "DESC")
    assert all(x < HOLDOUT_PRIMERA_SESION for x in desc_dates)
    keep = np.isin(f_all, desc_dates)
    d = d.loc[keep].reset_index(drop=True)
    f = f_all[keep]
    cm = col_m[keep]

    bo = d["bid_open"].to_numpy(float)
    bh = d["bid_high"].to_numpy(float)
    bl = d["bid_low"].to_numpy(float)
    bc = d["bid_close"].to_numpy(float)
    ao = d["ask_open"].to_numpy(float)
    ah = d["ask_high"].to_numpy(float)
    al = d["ask_low"].to_numpy(float)
    ac = d["ask_close"].to_numpy(float)
    mo, mh, ml, mc = 0.5 * (bo + ao), 0.5 * (bh + ah), 0.5 * (bl + al), 0.5 * (bc + ac)

    df_s = pd.DataFrame({"f": f, "o": mo, "h": mh, "l": ml, "c": mc})
    g = df_s.groupby("f", sort=True)
    S = pd.DataFrame({"o": g["o"].first(), "h": g["h"].max(), "l": g["l"].min(), "c": g["c"].last(), "n": g["c"].count()})
    S = S[S["n"] >= min_bars].sort_index()
    S["fecha"] = S.index.to_numpy(np.int64)
    S = S.reset_index(drop=True)

    fe = S["fecha"].to_numpy(np.int64)
    dts = [dt.date(int(x) // 10000, int(x) // 100 % 100, int(x) % 100) for x in fe]
    gaps = np.array([99] + [(dts[i] - dts[i - 1]).days for i in range(1, len(dts))])
    contig = gaps <= 5
    S["contig"] = contig
    S["dow"] = np.array([x.weekday() for x in dts], dtype=np.int64)
    h, l, c, o = S["h"].to_numpy(float), S["l"].to_numpy(float), S["c"].to_numpy(float), S["o"].to_numpy(float)
    cp = np.r_[np.nan, c[:-1]]
    tr = np.where(contig & np.isfinite(cp), np.maximum(h, cp) - np.minimum(l, cp), h - l)
    S["atr"] = pd.Series(tr).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
    S["prev_red"] = contig & np.isfinite(cp) & (cp < np.r_[np.nan, o[:-1]])
    S["prev_ibs"] = np.where(contig, np.r_[np.nan, (c[:-1] - l[:-1]) / np.maximum(h[:-1] - l[:-1], 1e-9)], np.nan)
    sma20 = pd.Series(c).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
    S["above_sma20"] = contig & np.isfinite(cp) & np.isfinite(sma20) & (cp > sma20)

    vf = vdf["fecha"].to_numpy(np.int64)
    pos = np.searchsorted(vf, fe, side="left") - 1
    ok = pos >= 0
    idx = np.maximum(pos, 0)
    S["vix"] = np.where(ok, vdf["vc"].to_numpy(float)[idx], np.nan)
    S["vix_sma20"] = np.where(ok, vdf["sma20"].to_numpy(float)[idx], np.nan)
    v_chg = np.r_[np.nan, np.diff(vdf["vc"].to_numpy(float))]
    S["vix_chg"] = np.where(ok, v_chg[idx], np.nan)

    f_map = {int(fv): i for i, fv in enumerate(fe)}
    rows = np.array([f_map.get(int(fv), -1) for fv in f], dtype=np.int64)
    ok_r = (rows >= 0) & (cm >= 0) & (cm < ncols)
    rows, cols = rows[ok_r], cm[ok_r]
    sh = (len(fe), ncols)
    AO, BO, BH, BL, BC, MO, MC = (np.full(sh, np.nan) for _ in range(7))
    AO[rows, cols] = ao[ok_r]
    BO[rows, cols] = bo[ok_r]
    BH[rows, cols] = bh[ok_r]
    BL[rows, cols] = bl[ok_r]
    BC[rows, cols] = bc[ok_r]
    MO[rows, cols] = mo[ok_r]
    MC[rows, cols] = mc[ok_r]
    return dict(sym=inst, tz_mode=tz_mode, S=S, AO=AO, BO=BO, BH=BH, BL=BL, BC=BC, MO=MO, MC=MC)


def make_mask(S: pd.DataFrame, dow_k: str, st_k: str) -> np.ndarray:
    dow = S["dow"].to_numpy(np.int64)
    if dow_k == "ALL":
        dm = np.ones(len(dow), bool)
    elif dow_k == "MonTue":
        dm = (dow == 0) | (dow == 1)
    elif dow_k == "Tue":
        dm = dow == 1
    elif dow_k == "TueFri":
        dm = (dow == 1) | (dow == 4)
    elif dow_k == "MonTueFri":
        dm = (dow == 0) | (dow == 1) | (dow == 4)
    elif dow_k == "Fri":
        dm = dow == 4
    elif dow_k == "exWed":
        dm = dow != 2
    elif dow_k == "exWedThu":
        dm = (dow != 2) & (dow != 3)
    else:
        raise ValueError(dow_k)
    if st_k == "NONE":
        sm = np.ones(len(S), bool)
    elif st_k == "prev_red":
        sm = S["prev_red"].to_numpy(bool)
    elif st_k == "prev_ibs_30":
        v = S["prev_ibs"].to_numpy(float)
        sm = np.isfinite(v) & (v < 0.30)
    elif st_k == "vix_calm":
        sm = np.isfinite(S["vix"]) & np.isfinite(S["vix_sma20"]) & (S["vix"] < S["vix_sma20"])
    elif st_k == "vix_down":
        sm = np.isfinite(S["vix_chg"]) & (S["vix_chg"] < 0.0)
    elif st_k == "above_sma20":
        sm = S["above_sma20"].to_numpy(bool)
    else:
        raise ValueError(st_k)
    return dm & sm


def basket_eval(cid: str, fam: str, lbl: str, meta: dict[str, Any], items: list[tuple]) -> dict[str, Any]:
    all_fe = np.array(sorted({int(f) for it in items for f in it[0]}), dtype=np.int64)
    f_map = {int(f): i for i, f in enumerate(all_fe)}
    nd, nm = len(all_fe), len(items)
    G, N, A, C = (np.full((nd, nm), np.nan) for _ in range(4))
    ST, SM, SE, PL = (np.zeros((nd, nm), bool) for _ in range(4))
    for j, (fi, gi, ni, ai, ci, sti, smi, sei, pli) in enumerate(items):
        idx = np.array([f_map[int(fv)] for fv in fi], dtype=np.int64)
        G[idx, j], N[idx, j], A[idx, j], C[idx, j] = gi, ni, ai, ci
        ST[idx, j], SM[idx, j], SE[idx, j], PL[idx, j] = sti, smi, sei, pli
    vm = np.isfinite(N) & SM
    cnt = vm.sum(1)
    has = cnt > 0
    gb = np.where(has, np.nansum(np.where(vm, G, 0.0), 1) / np.maximum(cnt, 1), np.nan)
    nb = np.where(has, np.nansum(np.where(vm, N, 0.0), 1) / np.maximum(cnt, 1), np.nan)
    ab = np.where(has, np.nansum(np.where(vm, A, 0.0), 1) / np.maximum(cnt, 1), np.nan)
    cb = np.where(has, np.nansum(np.where(vm, C, 0.0), 1) / np.maximum(cnt, 1), np.nan)
    res = eval_series(cid, fam, lbl, meta, all_fe, gb, nb, ab, cb, (ST & vm).any(1), has, SE.any(1), PL.any(1), np.unique(all_fe // 100))
    m_pos = 0
    per_m = {}
    for j in range(nm):
        aj = np.isfinite(N[:, j]) & SM[:, j] & SE[:, j]
        if aj.sum() >= 10:
            v = float(N[aj, j].mean())
            per_m[f"m{j}"] = round(v, 4)
            if v > 0:
                m_pos += 1
    res["markets_pos"] = f"{m_pos}/{nm}"
    res["per_market_net"] = per_m
    return res


def main() -> None:
    t0 = time.perf_counter()
    vdf = cargar_vix_dtb3_causal()
    results: list[dict[str, Any]] = []

    # 1. Load INTL4 (EU local extended + JPN/AUS both local & CME_NY aligned!)
    deu = load_dk_cme_aligned("DEUIDXEUR", "Europe/Berlin", vdf)
    fra = load_dk_cme_aligned("FRAIDXEUR", "Europe/Paris", vdf)
    jpn_cme = load_dk_cme_aligned("JPNIDXJPY", "CME_NY", vdf)
    aus_cme = load_dk_cme_aligned("AUSIDXAUD", "CME_NY", vdf)
    aus_loc = load_dk_cme_aligned("AUSIDXAUD", "Australia/Sydney", vdf)
    jpn_loc = load_dk_cme_aligned("JPNIDXJPY", "Asia/Tokyo", vdf)

    # Precompute base window runs per instrument (all 100% flat daily!)
    # EU: 08:00-21:55 (480..1315), 09:00-21:55 (540..1315), 15:30-21:55 (930..1315), 09:00-17:25 (540..1045)
    # JPN CME_NY: FULL 18:05-16:35 (5..1355), EU+US 03:00-15:55 (540..1315), US_RTH 09:30-15:55 (930..1315), TOKYO_CME 19:00-01:00 (60..420)
    # AUS: Local cash 10:00-15:55 (600..955), CME_NY FULL 18:05-16:35 (5..1355), US_RTH 09:30-15:55 (930..1315)
    def run_dk(obj, i0, i1, st):
        S = obj["S"]
        u = S["atr"].to_numpy(float)
        val = np.isfinite(u) & (u > 0)
        return sim_window_dk(obj["AO"], obj["BO"], obj["BH"], obj["BL"], obj["BC"], obj["MO"], obj["MC"], u, val, i0, i1, 15, st)

    runs: dict[str, tuple[dict, tuple]] = {}
    for name, obj, i0, i1, st in [
        ("DEU_EXT_S15", deu, 480, 1315, 1.5),
        ("DEU_US_S15", deu, 930, 1315, 1.5),
        ("DEU_US_S10", deu, 930, 1315, 1.0),
        ("DEU_CASH_S15", deu, 540, 1045, 1.5),
        ("FRA_EXT_S15", fra, 480, 1315, 1.5),
        ("FRA_US_S15", fra, 930, 1315, 1.5),
        ("FRA_US_S10", fra, 930, 1315, 1.0),
        ("FRA_CASH_S15", fra, 540, 1045, 1.5),
        ("JPN_CME_FULL_S15", jpn_cme, 5, 1355, 1.5),
        ("JPN_CME_EUUS_S15", jpn_cme, 540, 1315, 1.5),
        ("JPN_CME_USRTH_S15", jpn_cme, 930, 1315, 1.5),
        ("JPN_CME_USRTH_S10", jpn_cme, 930, 1315, 1.0),
        ("JPN_TOKYO_S15", jpn_loc, 540, 895, 1.5),
        ("AUS_SYD_S15", aus_loc, 600, 955, 1.5),
        ("AUS_CME_FULL_S15", aus_cme, 5, 1355, 1.5),
        ("AUS_CME_USRTH_S15", aus_cme, 930, 1315, 1.5),
    ]:
        runs[name] = (obj, run_dk(obj, i0, i1, st))

    # Evaluate individual INTL4 markets across core hypotheses (ALL, MonTue, Tue, TueFri, MonTueFri, exWed, exWedThu, prev_red, prev_ibs_30, vix_calm, vix_down, above_sma20)
    for rname, (obj, sim) in runs.items():
        S = obj["S"]
        fe = S["fecha"].to_numpy(np.int64)
        u = S["atr"].to_numpy(float)
        months = np.unique(fe[np.isfinite(u) & (u > 0)] // 100)
        se = season_mask_dates(fe, 10, 45, 0)
        pl = season_mask_dates(fe, 10, 45, 21)
        g, n, a, c, stp = sim
        for dk, stk in [
            ("ALL", "NONE"), ("MonTue", "NONE"), ("Tue", "NONE"), ("TueFri", "NONE"),
            ("MonTueFri", "NONE"), ("Fri", "NONE"), ("exWed", "NONE"), ("exWedThu", "NONE"),
            ("ALL", "prev_red"), ("ALL", "prev_ibs_30"), ("ALL", "vix_calm"), ("ALL", "vix_down"), ("ALL", "above_sma20"),
        ]:
            # Keep grid focused
            if rname.endswith("_S10") and (dk not in ("ALL", "MonTue", "TueFri", "exWed") or stk != "NONE"):
                continue
            cid = f"{rname}_{dk}_{stk}"
            results.append(eval_series(
                cid, "INTL_LOCAL", obj["sym"], {"run": rname, "dow": dk, "state": stk},
                fe, g, n, a, c, stp, make_mask(S, dk, stk), se, pl, months
            ))

    # Evaluate multi-market INTL4 / INTL3 / EU2 equal-risk intraday baskets!
    basket_defs = [
        ("EU2_EXT_S15", ["DEU_EXT_S15", "FRA_EXT_S15"]),
        ("EU2_US_S15", ["DEU_US_S15", "FRA_US_S15"]),
        ("INTL3_EXT_CME_S15", ["DEU_EXT_S15", "FRA_EXT_S15", "JPN_CME_FULL_S15"]),
        ("INTL3_US_HOURS_S15", ["DEU_US_S15", "FRA_US_S15", "JPN_CME_USRTH_S15"]),
        ("INTL3_EUUS_S15", ["DEU_EXT_S15", "FRA_EXT_S15", "JPN_CME_EUUS_S15"]),
        ("INTL4_EXT_CME_S15", ["DEU_EXT_S15", "FRA_EXT_S15", "JPN_CME_FULL_S15", "AUS_SYD_S15"]),
        ("INTL4_US_HOURS_S15", ["DEU_US_S15", "FRA_US_S15", "JPN_CME_USRTH_S15", "AUS_CME_USRTH_S15"]),
        ("INTL4_CASH_S15", ["DEU_CASH_S15", "FRA_CASH_S15", "JPN_TOKYO_S15", "AUS_SYD_S15"]),
    ]
    for bname, members in basket_defs:
        for dk, stk in [
            ("ALL", "NONE"), ("MonTue", "NONE"), ("Tue", "NONE"), ("TueFri", "NONE"),
            ("MonTueFri", "NONE"), ("exWed", "NONE"), ("exWedThu", "NONE"),
            ("ALL", "prev_red"), ("ALL", "prev_ibs_30"), ("ALL", "vix_calm"), ("ALL", "vix_down"),
        ]:
            items = []
            for m in members:
                obj, (g, n, a, c, stp) = runs[m]
                S = obj["S"]
                fe = S["fecha"].to_numpy(np.int64)
                se = season_mask_dates(fe, 10, 45, 0)
                pl = season_mask_dates(fe, 10, 45, 21)
                items.append((fe, g, n, a, c, stp, make_mask(S, dk, stk), se, pl))
            results.append(basket_eval(f"BASKET_{bname}_{dk}_{stk}", "INTL_BASKET", bname, {"members": members, "dow": dk, "state": stk}, items))

    # 2. NKD (CME Nikkei Futures, DESC only, canonical 22.079 / 32.079 pts!)
    S_n, D_n = sesiones_y_velas_nt8("NKD", bloques=("DESC",))
    S_n = S_n.copy()
    S_n["fecha"] = S_n.index.to_numpy(np.int64)
    S_n = S_n.reset_index(drop=True)
    fe_n = S_n["fecha"].to_numpy(np.int64)
    assert all(x < HOLDOUT_PRIMERA_SESION for x in fe_n)
    dts_n = [dt.date(int(x) // 10000, int(x) // 100 % 100, int(x) % 100) for x in fe_n]
    S_n["dow"] = np.array([x.weekday() for x in dts_n], dtype=np.int64)
    emp = S_n["empalme"].to_numpy(bool)
    clean_n = S_n["contigua"].to_numpy(bool) & (~emp) & (~np.r_[False, emp[:-1]])
    u_n = S_n["atr"].to_numpy(float)
    val_n = clean_n & np.isfinite(u_n) & (u_n > 0)
    c_n, o_n, h_n, l_n = S_n["c"].to_numpy(float), S_n["o"].to_numpy(float), S_n["h"].to_numpy(float), S_n["l"].to_numpy(float)
    cp_n = np.r_[np.nan, c_n[:-1]]
    S_n["prev_red"] = S_n["contigua"].to_numpy(bool) & np.isfinite(cp_n) & (cp_n < np.r_[np.nan, o_n[:-1]])
    S_n["prev_ibs"] = np.where(S_n["contigua"].to_numpy(bool), np.r_[np.nan, (c_n[:-1] - l_n[:-1]) / np.maximum(h_n[:-1] - l_n[:-1], 1e-9)], np.nan)
    sma20_n = pd.Series(c_n).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
    S_n["above_sma20"] = S_n["contigua"].to_numpy(bool) & np.isfinite(cp_n) & np.isfinite(sma20_n) & (cp_n > sma20_n)
    vf = vdf["fecha"].to_numpy(np.int64)
    pos = np.searchsorted(vf, fe_n, side="left") - 1
    ok = pos >= 0
    idx = np.maximum(pos, 0)
    S_n["vix"] = np.where(ok, vdf["vc"].to_numpy(float)[idx], np.nan)
    S_n["vix_sma20"] = np.where(ok, vdf["sma20"].to_numpy(float)[idx], np.nan)
    v_chg = np.r_[np.nan, np.diff(vdf["vc"].to_numpy(float))]
    S_n["vix_chg"] = np.where(ok, v_chg[idx], np.nan)

    f_map_n = {int(fv): i for i, fv in enumerate(fe_n)}
    rows_n = np.array([f_map_n.get(int(fv), -1) for fv in D_n["f"].to_numpy(np.int64)], dtype=np.int64)
    ny_m_n = D_n["m"].to_numpy(np.int64)
    sm_n = np.where(ny_m_n >= 1080, ny_m_n - 1080, ny_m_n + 360)
    ok_rn = (rows_n >= 0) & (sm_n >= 0) & (sm_n < 1380)
    sh_n = (len(fe_n), 1380)
    On, Hn, Ln, Cn = (np.full(sh_n, np.nan) for _ in range(4))
    On[rows_n[ok_rn], sm_n[ok_rn]] = D_n["o"].to_numpy(float)[ok_rn]
    Hn[rows_n[ok_rn], sm_n[ok_rn]] = D_n["h"].to_numpy(float)[ok_rn]
    Ln[rows_n[ok_rn], sm_n[ok_rn]] = D_n["l"].to_numpy(float)[ok_rn]
    Cn[rows_n[ok_rn], sm_n[ok_rn]] = D_n["c"].to_numpy(float)[ok_rn]

    se_n = season_mask_dates(fe_n, 10, 45, 0)
    pl_n = season_mask_dates(fe_n, 10, 45, 21)
    months_n = np.unique(fe_n[val_n] // 100)
    for wname, i0, i1 in [("FULL_1805_1635", 5, 1355), ("ASIA_1805_0300", 5, 540), ("OV_1805_0925", 5, 925), ("RTH_0930_1555", 930, 1315)]:
        g, n, a, c, stp = sim_window_fut(On, Hn, Ln, Cn, u_n, val_n, i0, i1, 15, 1.5, NKD_COSTS[0], NKD_COSTS[1])
        for dk, stk in [("ALL", "NONE"), ("Tue", "NONE"), ("MonTue", "NONE"), ("ALL", "prev_red"), ("ALL", "vix_calm")]:
            results.append(eval_series(
                f"NKD_{wname}_{dk}_{stk}", "NKD_LOCAL", "NKD", {"win": wname, "dow": dk, "state": stk},
                fe_n, g, n, a, c, stp, make_mask(S_n, dk, stk), se_n, pl_n, months_n
            ))

    ok_idx = [i for i, r in enumerate(results) if r.get("status") == "OK"]
    qb = bh_fdr([results[i]["p_boot"] for i in ok_idx])
    qpc = bh_fdr([results[i]["p_placebo_circ"] for i in ok_idx])
    qp3 = bh_fdr([results[i]["p_placebo_3w"] for i in ok_idx])
    for i, a_, b_, c_ in zip(ok_idx, qb, qpc, qp3):
        results[i]["q_bh_boot"] = round(float(a_), 4)
        results[i]["q_bh_placebo_circ"] = round(float(b_), 4)
        results[i]["q_bh_placebo_3w"] = round(float(c_), 4)

    ok_res = sorted([results[i] for i in ok_idx], key=lambda x: (x["sharpe"], x["net_R"]), reverse=True)
    survivors = [
        r for r in ok_res
        if r["net_R"] > 0 and r["net_adv_R"] > 0 and r["sharpe"] >= 0.60 and r["sharpe_no3"] >= 0.35
        and (r["net_2022_2026"] is not None and r["net_2022_2026"] > 0)
        and (r["p_placebo_circ"] < 0.05 or r["p_placebo_3w"] < 0.05)
    ]
    out = {
        "familia": FAMILIA,
        "particion": "A5_DESC_ONLY",
        "elapsed_sec": round(time.perf_counter() - t0, 1),
        "total_trials": len(results),
        "valid_trials": len(ok_idx),
        "n_survivors_strict": len(survivors),
        "top25": ok_res[:25],
        "survivors_strict": survivors,
        "all_results": results,
    }
    OUT_JSON.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"LOCAL INTL DONE in {out['elapsed_sec']}s | total={len(results)} | valid={len(ok_idx)} | strict_survivors={len(survivors)}")
    print("\n--- TOP 20 LOCAL INTL4 + NKD (DESC ONLY) ---")
    for r in ok_res[:20]:
        mp = r.get("markets_pos", "-")
        print(
            f"{r['id']:44s} | ops={r['ops']:4d}({r['ops_mes']:4.1f}/m) | net={r['net_R']:+.4f} adv={r['net_adv_R']:+.4f} "
            f"| Sh={r['sharpe']:+.2f} no3={r['sharpe_no3']:+.2f} | 22+={str(r['net_2022_2026']):>7s} "
            f"| p={r['p_boot']:.3f} pPlC={r['p_placebo_circ']:.3f} pPl3w={r['p_placebo_3w']:.3f} q={r['q_bh_boot']:.3f} mk={mp}"
        )


if __name__ == "__main__":
    main()
