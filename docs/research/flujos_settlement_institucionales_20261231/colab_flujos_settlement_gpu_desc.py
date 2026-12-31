#!/usr/bin/env python3
"""Colab GPU (G4 -> L4 -> T4) — Stage 2 (Prioridad 2): 4 genuinely untested
institutional settlement/fixing clocks on 20y CME M1 (DESC A5 ONLY) vs 100k-perm
GPU max_null.

Clocks:
  S1_CL_NYMEX_SETTLE_1430  : CL pre (14:00->14:30 NY) & post (14:31->15:55 / 16:45 NY)
  S2_GC_COMEX_SETTLE_1330  : GC pre (13:00->13:30 NY) & post (13:31->15:55 / 16:45 NY)
  S3_CBOT_BONDS_SETTLE_1500: ZN & ZB pre (14:30->15:00 NY) & post (15:01->16:45 NY), EOM vs NON_EOM
  S4_CME_FX_WMR1600UK_20Y  : 6B & 6E at 16:00 UK (DST exact, 16:01->16:31 UK), 2006-2017 pre-Dukascopy vs 2018-2026!

STRICTLY DESC A5 (2006-2026-09, < 2026-09-30T22:00:00Z, no K76). ZERO REP, ZERO HOLDOUT.
"""
from __future__ import annotations

import gc
import hashlib
import json
import math
import subprocess
import time
import zipfile
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

OUT_JSON = Path("/content/flujos_settlement_institucionales_20261231.json")
BUNDLE_ZIP = Path("/content/bundle_p1ab_20261231.zip")
WORK_DIR = Path("/content/settle_work")
WORK_DIR.mkdir(parents=True, exist_ok=True)
BUNDLE_DIR = WORK_DIR / "bundle"

HOLDOUT_UTC = pd.Timestamp("2026-09-30T22:00:00Z")
NY_TZ = ZoneInfo("America/New_York")
LDN_TZ = ZoneInfo("Europe/London")
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

M1_SLUG = "nicolasbuttaro/edgelab-nt8-m1-futuros"


def a5_meses(anio: int) -> dict[int, str]:
    if anio not in _A5_CACHE:
        sem = int.from_bytes(hashlib.sha256(f"{A5_SEMILLA}:{int(anio)}".encode()).digest()[:8], "little")
        perm = np.random.default_rng(sem).permutation(np.arange(1, 13))
        out, i = {}, 0
        for nombre, k in A5_REPARTO:
            for m in perm[i:i + k]:
                out[int(m)] = nombre
            i += k
        _A5_CACHE[anio] = out
    return _A5_CACHE[anio]


def is_desc_ymd(ymd: int) -> bool:
    y, m = ymd // 10000, (ymd // 100) % 100
    if ymd >= 20261001 or y < 2006:
        return False
    return a5_meses(y)[m] == "DESC"


def eom_rank_bday(ymd: int) -> int:
    y, m, d = ymd // 10000, (ymd // 100) % 100, ymd % 100
    dt_cur = pd.Timestamp(y, m, d)
    last_dom = dt_cur + pd.offsets.MonthEnd(0)
    bdays = pd.bdate_range(dt_cur.replace(day=1), last_dom)
    if dt_cur == bdays[-1]:
        return 0
    if len(bdays) >= 2 and dt_cur == bdays[-2]:
        return 1
    return 2


def canon_rt_pts(cost_cfg: dict, sym: str) -> float:
    inst = cost_cfg["instrumentos"].get(sym)
    if not inst:
        return 0.0
    ts = float(inst["tick_size"])
    tv = float(inst["tick_value_usd"])
    spr = float(inst.get("spread_ticks", 1.0))
    algos = cost_cfg.get("firmas_que_admiten_algoritmos", ["Topstep", "Lucid", "MFFU", "Tradeify"])
    comms = [float(v) for k, v in inst.get("comision_rt_usd", {}).items() if k in algos]
    comm_usd = max(comms) if comms else 5.0
    comm_ticks = comm_usd / tv if tv > 0 else 0.0
    return (spr + comm_ticks + 2.0) * ts


def dl_m1(sym: str) -> Path:
    fn = f"{sym}_M1_nonadj_utc.parquet"
    target = WORK_DIR / fn
    if target.exists():
        return target
    print(f"  DL {M1_SLUG} :: {fn}", flush=True)
    subprocess.run(["kaggle", "datasets", "download", "-d", M1_SLUG, "-f", fn, "-p", str(WORK_DIR), "--force"], check=True)
    zf = WORK_DIR / f"{fn}.zip"
    if zf.exists():
        with zipfile.ZipFile(zf, "r") as z:
            z.extractall(WORK_DIR)
        zf.unlink()
    if not target.exists():
        matches = list(WORK_DIR.rglob(f"*{sym}*.parquet"))
        if matches:
            return matches[0]
        raise FileNotFoundError(f"Missing {target}")
    return target


def load_ny_matrix(sym: str) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Returns (u_days, O, H, L, C) for 08:00..16:59 NY (540 cols)."""
    fp = dl_m1(sym)
    df = pd.read_parquet(fp)
    cols = {c.lower(): c for c in df.columns}
    tcol = next((cols[k] for k in ("time_utc_ns", "ts_utc_ns", "time_utc", "datetime", "timestamp", "time") if k in cols), None)
    idx = pd.DatetimeIndex(pd.to_datetime(df[tcol], unit="ns" if (tcol and "ns" in tcol) else None, utc=True)) if tcol else pd.DatetimeIndex(df.index)
    idx = idx.tz_localize("UTC") if idx.tz is None else idx.tz_convert("UTC")
    m = (idx < HOLDOUT_UTC) & ~((idx >= pd.Timestamp("2020-10-19T00:00:00Z")) & (idx < pd.Timestamp("2020-10-24T00:00:00Z")))
    idx = idx[m].tz_convert(NY_TZ)
    op = df[cols["open"]].to_numpy(np.float64)[m]
    hi = df[cols["high"]].to_numpy(np.float64)[m]
    lo = df[cols["low"]].to_numpy(np.float64)[m]
    cl = df[cols["close"]].to_numpy(np.float64)[m]
    del df
    fp.unlink(missing_ok=True)
    gc.collect()

    sod_m = idx.hour * 60 + idx.minute
    wk = (idx.dayofweek < 5) & (sod_m >= 480) & (sod_m < 1020)
    idx, sod_m, op, hi, lo, cl = idx[wk], sod_m[wk], op[wk], hi[wk], lo[wk], cl[wk]
    ymd = (idx.year * 10000 + idx.month * 100 + idx.day).to_numpy(np.int64)
    u_days, inv = np.unique(ymd, return_inverse=True)
    n_d = len(u_days)
    O = np.full((n_d, 540), np.nan, dtype=np.float64)
    H = np.full((n_d, 540), np.nan, dtype=np.float64)
    L = np.full((n_d, 540), np.nan, dtype=np.float64)
    C = np.full((n_d, 540), np.nan, dtype=np.float64)
    col_i = (sod_m - 480).to_numpy(np.int32)
    O[inv, col_i] = op
    H[inv, col_i] = hi
    L[inv, col_i] = lo
    C[inv, col_i] = cl
    return u_days, O, H, L, C


def compute_atr20_prev(H: np.ndarray, L: np.ndarray, C: np.ndarray) -> np.ndarray:
    with np.errstate(all="ignore"):
        rng = np.nanmax(H, axis=1) - np.nanmin(L, axis=1)
        rng[~np.isfinite(rng) | (rng <= 0)] = np.nan
    s = pd.Series(rng).rolling(20, min_periods=10).mean().shift(1)
    return s.to_numpy(np.float64)


def run_max_null(Ms: np.ndarray, n_sims: int = 100000, seed: int = 42, use_gpu: bool = True) -> tuple[np.ndarray, float, dict]:
    """Ms: (D, K) normalized returns (zero-filled on inactive days). Sign-flip max_null across K cols."""
    t0 = time.time()
    D, K = Ms.shape
    if use_gpu:
        import torch
        dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        X = torch.tensor(Ms, dtype=torch.float32, device=dev)
        # Precompute col stds on GPU (or L2 norms -> t = sum(s*x)/sqrt(sum(x^2))!)
        denom = torch.sqrt(torch.sum(X * X, dim=0).clamp_min(1e-12))
        Xn = X / denom
        gen = torch.Generator(device=dev)
        gen.manual_seed(seed)
        max_vals = np.empty(n_sims, dtype=np.float32)
        bs = 4000
        for i in range(0, n_sims, bs):
            b = min(bs, n_sims - i)
            S = (torch.randint(0, 2, (b, D), generator=gen, device=dev, dtype=torch.float32) * 2.0 - 1.0)
            T = S @ Xn
            mx, _ = torch.max(torch.abs(T), dim=1)
            max_vals[i:i + b] = mx.cpu().numpy()
        el = time.time() - t0
        info = {"backend": str(dev), "cuda": torch.cuda.is_available(), "gpu_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None}
        return max_vals, el, info
    else:
        rng = np.random.default_rng(seed)
        denom = np.sqrt(np.maximum(np.sum(Ms * Ms, axis=0), 1e-12))
        Xn = (Ms / denom).astype(np.float32)
        max_vals = np.empty(n_sims, dtype=np.float32)
        bs = 2000
        for i in range(0, n_sims, bs):
            b = min(bs, n_sims - i)
            S = (rng.integers(0, 2, (b, D)).astype(np.float32) * 2.0 - 1.0)
            T = S @ Xn
            max_vals[i:i + b] = np.max(np.abs(T), axis=1)
        return max_vals, time.time() - t0, {"backend": "cpu", "cuda": False}


def px_at(arr: np.ndarray, col: int, lookback: int = 5) -> np.ndarray:
    """Latest finite value in [col-lookback+1 .. col]."""
    c0 = max(0, col - lookback + 1)
    sub = arr[:, c0:col + 1]
    out = np.full(arr.shape[0], np.nan, dtype=np.float64)
    for k in range(sub.shape[1]):
        m = np.isfinite(sub[:, k])
        out[m] = sub[m, k]
    return out


def load_strat_daily_map(name: str) -> dict[int, float]:
    fp = BUNDLE_DIR / "docs/estrategias" / f"{name}.csv.gz"
    if not fp.exists():
        return {}
    df = pd.read_csv(fp)
    df = df[df["sesion"].apply(lambda x: is_desc_ymd(int(x)) and not (20201019 <= int(x) <= 20201023))].copy()
    df["rn"] = df["R_bruto"].astype(float) - df["costo"].astype(float)
    return {int(k): float(v) for k, v in df.groupby("sesion")["rn"].sum().items()}


def eval_clock_cell(
    name: str, fam: str, u_days: np.ndarray, d_mask: np.ndarray,
    p_in: np.ndarray, p_out: np.ndarray, side_vec: np.ndarray,
    atr: np.ndarray, rt_pts: float,
    cal_idx: dict[int, int], D_tot: int,
    orb_map: dict[int, float], rup_map: dict[int, float],
    meta: dict,
) -> tuple[dict | None, np.ndarray]:
    ok = (
        d_mask & np.isfinite(p_in) & np.isfinite(p_out) & np.isfinite(atr)
        & (atr > 0) & (p_in > 0) & (side_vec != 0)
    )
    n = int(ok.sum())
    vec_full = np.zeros(D_tot, dtype=np.float64)
    if n < 25:
        return None, vec_full

    days_ok = u_days[ok]
    gr_atr = side_vec[ok] * (p_out[ok] - p_in[ok]) / atr[ok]
    cost_atr = rt_pts / atr[ok]
    n1 = gr_atr - cost_atr
    n2 = gr_atr - 2.0 * cost_atr
    gr_bps = side_vec[ok] * (p_out[ok] / p_in[ok] - 1.0) * 1e4
    cost_bps = (rt_pts / p_in[ok]) * 1e4
    n1_bps = gr_bps - cost_bps
    n2_bps = gr_bps - 2.0 * cost_bps

    for di, val in zip(days_ok, n1):
        ci = cal_idx.get(int(di))
        if ci is not None:
            vec_full[ci] = float(val)

    mu1 = float(n1.mean())
    sd1 = float(n1.std(ddof=1)) if n > 1 else 0.0
    t1 = mu1 / (sd1 / math.sqrt(n)) if sd1 > 0 else 0.0
    mu2 = float(n2.mean())
    yrs = days_ok // 10000
    m_ea = yrs <= 2017
    m_ev = (yrs % 2) == 0
    ex5 = float(np.sort(n1)[:-5].mean()) if n > 5 else mu1
    wr = float((n1 > 0).mean() * 100.0)

    def sm(arr: np.ndarray, m: np.ndarray) -> float | None:
        return round(float(arr[m].mean()), 4) if m.any() else None

    # Correlations vs ORB_NQ and RUPTURA_PREVIA
    c_orb_x, c_orb_y = [], []
    c_rup_x, c_rup_y = [], []
    for di, val in zip(days_ok, n1):
        if int(di) in orb_map:
            c_orb_x.append(float(val)); c_orb_y.append(orb_map[int(di)])
        if int(di) in rup_map:
            c_rup_x.append(float(val)); c_rup_y.append(rup_map[int(di)])
    corr_orb = round(float(np.corrcoef(c_orb_x, c_orb_y)[0, 1]), 3) if len(c_orb_x) >= 20 else None
    corr_rup = round(float(np.corrcoef(c_rup_x, c_rup_y)[0, 1]), 3) if len(c_rup_x) >= 20 else None

    rec = {
        "name": name, "family": fam, **meta,
        "n": n, "wr_pct": round(wr, 2),
        "gross_atr": round(float(gr_atr.mean()), 4),
        "cost_atr": round(float(cost_atr.mean()), 4),
        "net1_atr": round(mu1, 4),
        "net2_atr": round(mu2, 4),
        "gross_bps": round(float(gr_bps.mean()), 2),
        "net1_bps": round(float(n1_bps.mean()), 2),
        "net2_bps": round(float(n2_bps.mean()), 2),
        "t_net1": round(t1, 3),
        "ex5_atr": round(ex5, 4),
        "pre2018_net1": sm(n1, m_ea),
        "post2018_net1": sm(n1, ~m_ea),
        "ev_net1": sm(n1, m_ev),
        "od_net1": sm(n1, ~m_ev),
        "corr_orb": corr_orb,
        "corr_rup": corr_rup,
    }
    return rec, vec_full


def main() -> None:
    t0 = time.time()
    print("=== STAGE 2: INSTITUTIONAL SETTLEMENT CLOCKS (DESC A5, GPU MAX_NULL) ===", flush=True)
    with zipfile.ZipFile(BUNDLE_ZIP, "r") as z:
        z.extractall(BUNDLE_DIR)
    cost_cfg = json.loads((BUNDLE_DIR / "config/costos/costos_canonicos.json").read_text(encoding="utf-8"))
    orb_map = load_strat_daily_map("ORB_NQ")
    rup_map = load_strat_daily_map("RUPTURA_PREVIA")

    # Global DESC calendar
    cal = pd.bdate_range("2006-05-01", "2026-09-30")
    cal_ymd = [int(d.strftime("%Y%m%d")) for d in cal if is_desc_ymd(int(d.strftime("%Y%m%d"))) and not (20201019 <= int(d.strftime("%Y%m%d")) <= 20201023)]
    cal_idx = {d: i for i, d in enumerate(cal_ymd)}
    D_tot = len(cal_ymd)

    records: list[dict] = []
    vecs: list[np.ndarray] = []

    def add_cell(name, fam, u_days, d_mask, p_in, p_out, side_vec, atr, rt_pts, meta):
        rec, v = eval_clock_cell(name, fam, u_days, d_mask, p_in, p_out, side_vec, atr, rt_pts, cal_idx, D_tot, orb_map, rup_map, meta)
        if rec is not None:
            records.append(rec)
            vecs.append(v)

    # S1: CL NYMEX settlement 14:30 NY (col 390 = 14:30) — STRICTLY CAUSAL signal timestamps!
    u_days, O, H, L, C = load_ny_matrix("CL")
    rt_cl = canon_rt_pts(cost_cfg, "CL")
    atr = compute_atr20_prev(H, L, C)
    desc_m = np.array([is_desc_ymd(int(d)) for d in u_days])
    dow = np.array([pd.Timestamp(int(d)//10000, (int(d)//100)%100, int(d)%100).dayofweek for d in u_days])
    p_0900 = px_at(O, 60)
    p_1359 = px_at(C, 359)   # strictly BEFORE 14:00 entry!
    p_1400 = px_at(O, 360)
    p_1425 = px_at(C, 385)   # strictly BEFORE 14:31 entry!
    p_1430 = px_at(C, 390)
    p_1431 = px_at(O, 391)
    p_1555 = px_at(C, 475)
    p_1645 = px_at(C, 525)
    ret_pre = np.where((atr > 0) & np.isfinite(p_0900) & np.isfinite(p_1359), (p_1359 - p_0900) / atr, np.nan)
    big_pre = np.abs(ret_pre) >= 0.5
    s_cont_pre = np.sign(ret_pre)
    s_fade_pre = -s_cont_pre
    ret_am = np.where((atr > 0) & np.isfinite(p_0900) & np.isfinite(p_1425), (p_1425 - p_0900) / atr, np.nan)
    big_m = np.abs(ret_am) >= 0.5
    s_cont = np.sign(ret_am)
    s_fade = -s_cont
    for dlabel, dm in (("ALL", desc_m), ("MON_THU", desc_m & (dow < 4)), ("FRI", desc_m & (dow == 4))):
        add_cell(f"CL_PRE_1400_1430_CONT_{dlabel}", "S1_CL_1430", u_days, dm & big_pre, p_1400, p_1430, s_cont_pre, atr, rt_cl, {"sym": "CL", "day_grp": dlabel})
        add_cell(f"CL_PRE_1400_1430_FADE_{dlabel}", "S1_CL_1430", u_days, dm & big_pre, p_1400, p_1430, s_fade_pre, atr, rt_cl, {"sym": "CL", "day_grp": dlabel})
        add_cell(f"CL_POST_1431_1555_CONT_{dlabel}", "S1_CL_1430", u_days, dm & big_m, p_1431, p_1555, s_cont, atr, rt_cl, {"sym": "CL", "day_grp": dlabel})
        add_cell(f"CL_POST_1431_1555_FADE_{dlabel}", "S1_CL_1430", u_days, dm & big_m, p_1431, p_1555, s_fade, atr, rt_cl, {"sym": "CL", "day_grp": dlabel})
        add_cell(f"CL_POST_1431_1645_FADE_{dlabel}", "S1_CL_1430", u_days, dm & big_m, p_1431, p_1645, s_fade, atr, rt_cl, {"sym": "CL", "day_grp": dlabel})
    # Also unconditional long/short post-settlement
    add_cell("CL_POST_1431_1555_LONG_ALL", "S1_CL_1430", u_days, desc_m, p_1431, p_1555, np.ones(len(u_days)), atr, rt_cl, {"sym": "CL", "day_grp": "ALL"})
    add_cell("CL_POST_1431_1645_LONG_ALL", "S1_CL_1430", u_days, desc_m, p_1431, p_1645, np.ones(len(u_days)), atr, rt_cl, {"sym": "CL", "day_grp": "ALL"})

    # S2: GC COMEX settlement 13:30 NY (col 330 = 13:30) — STRICTLY CAUSAL signal timestamps!
    u_days, O, H, L, C = load_ny_matrix("GC")
    rt_gc = canon_rt_pts(cost_cfg, "GC")
    atr = compute_atr20_prev(H, L, C)
    desc_m = np.array([is_desc_ymd(int(d)) for d in u_days])
    rk = np.array([eom_rank_bday(int(d)) for d in u_days])
    p_0820 = px_at(O, 20)
    p_1259 = px_at(C, 299)   # strictly BEFORE 13:00 entry!
    p_1300 = px_at(O, 300)
    p_1325 = px_at(C, 325)   # strictly BEFORE 13:31 entry!
    p_1330 = px_at(C, 330)
    p_1331 = px_at(O, 331)
    p_1555 = px_at(C, 475)
    p_1645 = px_at(C, 525)
    ret_pre = np.where((atr > 0) & np.isfinite(p_0820) & np.isfinite(p_1259), (p_1259 - p_0820) / atr, np.nan)
    big_pre = np.abs(ret_pre) >= 0.5
    s_cont_pre = np.sign(ret_pre)
    s_fade_pre = -s_cont_pre
    ret_am = np.where((atr > 0) & np.isfinite(p_0820) & np.isfinite(p_1325), (p_1325 - p_0820) / atr, np.nan)
    big_m = np.abs(ret_am) >= 0.5
    s_cont = np.sign(ret_am)
    s_fade = -s_cont
    for dlabel, dm in (("ALL", desc_m), ("NON_EOM", desc_m & (rk == 2)), ("EOM", desc_m & (rk == 0))):
        add_cell(f"GC_PRE_1300_1330_CONT_{dlabel}", "S2_GC_1330", u_days, dm & big_pre, p_1300, p_1330, s_cont_pre, atr, rt_gc, {"sym": "GC", "day_grp": dlabel})
        add_cell(f"GC_PRE_1300_1330_FADE_{dlabel}", "S2_GC_1330", u_days, dm & big_pre, p_1300, p_1330, s_fade_pre, atr, rt_gc, {"sym": "GC", "day_grp": dlabel})
        add_cell(f"GC_POST_1331_1555_CONT_{dlabel}", "S2_GC_1330", u_days, dm & big_m, p_1331, p_1555, s_cont, atr, rt_gc, {"sym": "GC", "day_grp": dlabel})
        add_cell(f"GC_POST_1331_1555_FADE_{dlabel}", "S2_GC_1330", u_days, dm & big_m, p_1331, p_1555, s_fade, atr, rt_gc, {"sym": "GC", "day_grp": dlabel})
        add_cell(f"GC_POST_1331_1645_FADE_{dlabel}", "S2_GC_1330", u_days, dm & big_m, p_1331, p_1645, s_fade, atr, rt_gc, {"sym": "GC", "day_grp": dlabel})
    add_cell("GC_POST_1331_1555_LONG_ALL", "S2_GC_1330", u_days, desc_m, p_1331, p_1555, np.ones(len(u_days)), atr, rt_gc, {"sym": "GC", "day_grp": "ALL"})
    add_cell("GC_POST_1331_1645_LONG_ALL", "S2_GC_1330", u_days, desc_m, p_1331, p_1645, np.ones(len(u_days)), atr, rt_gc, {"sym": "GC", "day_grp": "ALL"})

    # S3: CBOT bonds settlement 15:00 NY (col 420 = 15:00), EOM vs NON_EOM separated
    for sym in ("ZN", "ZB"):
        u_days, O, H, L, C = load_ny_matrix(sym)
        rt_b = canon_rt_pts(cost_cfg, sym)
        atr = compute_atr20_prev(H, L, C)
        desc_m = np.array([is_desc_ymd(int(d)) for d in u_days])
        rk = np.array([eom_rank_bday(int(d)) for d in u_days])
        p_0820 = px_at(O, 20)
        p_1429 = px_at(C, 389)   # strictly BEFORE 14:30 entry!
        p_1430 = px_at(O, 390)
        p_1455 = px_at(C, 415)   # strictly BEFORE 15:01 entry!
        p_1500 = px_at(C, 420)
        p_1501 = px_at(O, 421)
        p_1645 = px_at(C, 525)
        ret_pre = np.where((atr > 0) & np.isfinite(p_0820) & np.isfinite(p_1429), (p_1429 - p_0820) / atr, np.nan)
        big_pre = np.abs(ret_pre) >= 0.5
        s_fade_pre = -np.sign(ret_pre)
        ret_am = np.where((atr > 0) & np.isfinite(p_0820) & np.isfinite(p_1455), (p_1455 - p_0820) / atr, np.nan)
        big_m = np.abs(ret_am) >= 0.5
        s_cont = np.sign(ret_am)
        s_fade = -s_cont
        for dlabel, dm in (("NON_EOM", desc_m & (rk == 2)), ("EOM", desc_m & (rk == 0))):
            add_cell(f"{sym}_PRE_1430_1500_LONG_{dlabel}", "S3_CBOT_1500", u_days, dm, p_1430, p_1500, np.ones(len(u_days)), atr, rt_b, {"sym": sym, "day_grp": dlabel})
            add_cell(f"{sym}_POST_1501_1645_LONG_{dlabel}", "S3_CBOT_1500", u_days, dm, p_1501, p_1645, np.ones(len(u_days)), atr, rt_b, {"sym": sym, "day_grp": dlabel})
            add_cell(f"{sym}_PRE_1430_1500_FADE_{dlabel}", "S3_CBOT_1500", u_days, dm & big_pre, p_1430, p_1500, s_fade_pre, atr, rt_b, {"sym": sym, "day_grp": dlabel})
            add_cell(f"{sym}_POST_1501_1645_FADE_{dlabel}", "S3_CBOT_1500", u_days, dm & big_m, p_1501, p_1645, s_fade, atr, rt_b, {"sym": sym, "day_grp": dlabel})
            add_cell(f"{sym}_POST_1501_1645_CONT_{dlabel}", "S3_CBOT_1500", u_days, dm & big_m, p_1501, p_1645, s_cont, atr, rt_b, {"sym": sym, "day_grp": dlabel})

    # S4: CME FX WMR 16:00 UK (6B & 6E, 2006-2026-09 DESC, independent 2006-2017 vs 2018-2026!)
    s4_detail: list[dict] = []
    for sym in ("6B", "6E"):
        u_days, O, H, L, C = load_ny_matrix(sym)
        rt_fx = canon_rt_pts(cost_cfg, sym)
        atr = compute_atr20_prev(H, L, C)
        desc_m = np.array([is_desc_ymd(int(d)) for d in u_days])
        rk = np.array([eom_rank_bday(int(d)) for d in u_days])
        yrs = u_days // 10000
        # Exact DST mapping: 16:00 Europe/London -> NY minute offset (usually 11:00 NY = col 180, except US/UK DST gap weeks!)
        p_1545_uk = np.full(len(u_days), np.nan)
        p_1600_uk = np.full(len(u_days), np.nan)
        p_1601_uk = np.full(len(u_days), np.nan)
        p_1631_uk = np.full(len(u_days), np.nan)
        for i, d_i in enumerate(u_days):
            if not desc_m[i]:
                continue
            y, m, d = int(d_i) // 10000, (int(d_i) // 100) % 100, int(d_i) % 100
            t_ldn = pd.Timestamp(year=y, month=m, day=d, hour=16, minute=0, tz=LDN_TZ).tz_convert(NY_TZ)
            col0 = int(t_ldn.hour * 60 + t_ldn.minute - 480)
            if 20 <= col0 < 500:
                for off, arr_dst, src in ((-15, p_1545_uk, C), (0, p_1600_uk, C), (1, p_1601_uk, O), (31, p_1631_uk, C)):
                    c_idx = col0 + off
                    sub = src[i, max(0, c_idx - 4):c_idx + 1]
                    fin = sub[np.isfinite(sub)]
                    if len(fin):
                        arr_dst[i] = float(fin[-1])

        s_short = -np.ones(len(u_days))
        s_fade_pre = np.where(np.isfinite(p_1545_uk) & np.isfinite(p_1600_uk) & (p_1600_uk != p_1545_uk), -np.sign(p_1600_uk - p_1545_uk), 0.0)
        for glbl, gm in (("EOM", rk == 0), ("T1_EOM", rk == 1), ("NON_EOM", rk == 2)):
            for plbl, pm in (("ALL_DESC", desc_m), ("PRE2018_INDEP", desc_m & (yrs <= 2017)), ("POST2018", desc_m & (yrs >= 2018))):
                rec, v = eval_clock_cell(
                    f"{sym}_WMR1601_1631_SHORT_{glbl}_{plbl}", "S4_CME_WMR1600",
                    u_days, pm & gm, p_1601_uk, p_1631_uk, s_short, atr, rt_fx,
                    cal_idx, D_tot, orb_map, rup_map, {"sym": sym, "day_grp": glbl, "period": plbl},
                )
                if rec is not None:
                    s4_detail.append(rec)
                    if plbl == "ALL_DESC":
                        records.append(rec); vecs.append(v)
            add_cell(f"{sym}_WMR1601_1631_FADE15_{glbl}_ALL", "S4_CME_WMR1600", u_days, desc_m & gm, p_1601_uk, p_1631_uk, s_fade_pre, atr, rt_fx, {"sym": sym, "day_grp": glbl, "period": "ALL_DESC"})

    # Run 100,000-perm GPU max_null across ALL collected records
    Ms = np.column_stack(vecs).astype(np.float64)
    print(f"\n=== MATRIX: D={Ms.shape[0]} x K={Ms.shape[1]} ===", flush=True)
    # Parity check CPU vs GPU on 2,000 sims
    try:
        import torch
        use_gpu = torch.cuda.is_available()
    except Exception:
        use_gpu = False
    max_cpu, t_cpu, _ = run_max_null(Ms, n_sims=2000, seed=7, use_gpu=False)
    max_gpu, t_gpu, hw_info = run_max_null(Ms, n_sims=2000, seed=7, use_gpu=use_gpu)
    parity = {"use_gpu": use_gpu, "hw": hw_info, "cpu_q95": round(float(np.quantile(max_cpu, 0.95)), 4), "gpu_q95": round(float(np.quantile(max_gpu, 0.95)), 4)}
    print(f"  Parity: {parity} (cpu_s={t_cpu:.2f}, gpu_s={t_gpu:.2f})", flush=True)

    max_null, t_null, _ = run_max_null(Ms, n_sims=100000, seed=42, use_gpu=use_gpu)
    q95 = float(np.quantile(max_null, 0.95))
    q99 = float(np.quantile(max_null, 0.99))
    print(f"  100k max_null ({hw_info['backend']}): {t_null:.2f}s | mean={max_null.mean():.3f} q95={q95:.3f} q99={q99:.3f}", flush=True)

    survivors = []
    for rec in records:
        p_fw = float((max_null >= rec["t_net1"]).mean()) if rec["t_net1"] > 0 else 1.0
        rec["p_maxnull_100k"] = round(p_fw, 5)
        min_n = 60 if "EOM" in rec.get("day_grp", "") and "NON_EOM" not in rec.get("day_grp", "") else 100
        ok = bool(
            rec["n"] >= min_n
            and rec["net1_atr"] > 0 and rec["net2_atr"] > 0
            and p_fw <= 0.05
            and (rec["pre2018_net1"] is not None and rec["pre2018_net1"] > 0)
            and (rec["post2018_net1"] is not None and rec["post2018_net1"] > 0)
            and (rec["ev_net1"] is not None and rec["ev_net1"] > 0)
            and (rec["od_net1"] is not None and rec["od_net1"] > 0)
            and rec["ex5_atr"] > 0
        )
        rec["passes_gate"] = ok
        if ok:
            survivors.append(rec)

    records_sorted = sorted(records, key=lambda r: -r["t_net1"])
    payload = {
        "generado_utc": pd.Timestamp.utcnow().isoformat(),
        "particion": "SOLO DESC A5 (2006-2026-09, < 2026-09-30T22:00:00Z, sin K76); CERO REP, CERO HOLDOUT",
        "elapsed_s": round(time.time() - t0, 1),
        "n_cells": len(records),
        "max_null_100k": {"seconds": round(t_null, 2), "mean": round(float(max_null.mean()), 3), "q95": round(q95, 3), "q99": round(q99, 3), **hw_info},
        "parity": parity,
        "n_survivors": len(survivors),
        "survivors": survivors,
        "top_20_pos": records_sorted[:20],
        "s4_wmr_1600uk_detail": s4_detail,
        "all_cells": records_sorted,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\n[SAVED] {OUT_JSON} ({OUT_JSON.stat().st_size} B) in {payload['elapsed_s']}s | SURVIVORS={len(survivors)}", flush=True)
    print("\n=== TOP 15 POSITIVE SETTLEMENT CELLS ===")
    for r in records_sorted[:15]:
        print(f"  {r['name']:42s} n={r['n']:4d} net1={r['net1_atr']:+.4f} net2={r['net2_atr']:+.4f} ({r['net1_bps']:+.2f}bp) t={r['t_net1']:+.2f} p_mx={r['p_maxnull_100k']:.4f} pre/post={r['pre2018_net1']}/{r['post2018_net1']} PASS={r['passes_gate']}")
    print("\n=== S4 WMR 16:00 UK (20Y CME 6B & 6E: PRE2018 INDEP vs POST2018) ===")
    for r in s4_detail:
        print(f"  {r['name']:42s} n={r['n']:4d} WR={r['wr_pct']:5.1f}% gr={r['gross_bps']:+.2f}bp n1={r['net1_bps']:+.2f}bp t={r['t_net1']:+.2f}")


if __name__ == "__main__":
    main()
