#!/usr/bin/env python3
"""Colab GPU (G4 -> L4 -> T4) — Opción B: 100,000-permutation `max_null` discovery scan
across 15 CME futures M1 (2006-2026-09, DESC A5 ONLY).

Mechanisms (strictly causal, zero roll-day contamination, excluding K76 Oct 19-23 2020):
  M1_COMP_BO : Intraday compression (30m/60m <= q15/q25 causal 250d) -> breakout (0.5/0.75/1.0 ATR stop)
  M2_MOC_IMB : Late-session volume/move imbalance (14:30-15:00 / 15:00-15:30 NY) -> CONT/FADE to 15:55 or OVN
  M3_PAIR_RS : Within-class dollar-neutral intraday relative-strength spread (REV/CONT to 15:55 NY)

Mandatory CPU vs GPU parity check (< 1e-3) before accepting 100k-perm GPU null.
STRICTLY DESC A5 (< 2026-09-30T22:00:00Z). Zero REP, zero HOLDOUT.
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

OUT_JSON = Path("/content/colab_gpu_maxnull_m1_20261231.json")
BUNDLE_ZIP = Path("/content/bundle_ab_20261231.zip")
WORK_DIR = Path("/content/gpu_b")
WORK_DIR.mkdir(parents=True, exist_ok=True)

HOLDOUT_UTC = pd.Timestamp("2026-09-30T22:00:00Z")
NY_TZ = ZoneInfo("America/New_York")
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

M1_SLUG = "nicolasbuttaro/edgelab-nt8-m1-futuros"
M1_6J_SLUG = "nicolasbuttaro/edgelab-nt8-m1-6j-nkd"
SYMS = ["ES", "NQ", "YM", "RTY", "EMD", "GC", "SI", "HG", "CL", "NG", "ZN", "ZB", "6E", "6B", "6J"]
PAIRS = [("NQ", "ES"), ("RTY", "ES"), ("YM", "ES"), ("GC", "SI"), ("CL", "NG"), ("ZB", "ZN"), ("6E", "6B"), ("6E", "6J")]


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
    # Base scenario: spread + max algo commission + 2 ticks RT slippage
    return (spr + comm_ticks + 2.0) * ts


def dl_m1(sym: str) -> Path | None:
    slug = M1_6J_SLUG if sym in ("6J", "NKD") else M1_SLUG
    fn = f"{sym}_M1_nonadj_utc.parquet"
    target = WORK_DIR / fn
    if target.exists():
        return target
    print(f"  DL {slug} :: {fn}", flush=True)
    r = subprocess.run(["kaggle", "datasets", "download", "-d", slug, "-f", fn, "-p", str(WORK_DIR), "--force"], capture_output=True, text=True)
    if r.returncode != 0:
        print(f"  [WARN] Missing {sym}: {r.stderr.strip()[:100]}", flush=True)
        return None
    zf = WORK_DIR / f"{fn}.zip"
    if zf.exists():
        with zipfile.ZipFile(zf, "r") as z:
            z.extractall(WORK_DIR)
        zf.unlink()
    if not target.exists():
        matches = list(WORK_DIR.rglob(f"*{sym}*.parquet"))
        return matches[0] if matches else None
    return target


def build_ny_rth_matrices(sym: str) -> dict | None:
    """Convert raw UTC M1 parquet into NY-timezone compact minute arrays (08:00..16:00 NY = 480 cols)."""
    fp = dl_m1(sym)
    if fp is None:
        return None
    df = pd.read_parquet(fp)
    cols = {c.lower(): c for c in df.columns}
    tcol = next((cols[k] for k in ("time_utc_ns", "ts_utc_ns", "time_utc", "datetime", "timestamp", "time") if k in cols), None)
    idx = pd.DatetimeIndex(pd.to_datetime(df[tcol], unit="ns" if (tcol and "ns" in tcol) else None, utc=True)) if tcol else pd.DatetimeIndex(df.index)
    idx = idx.tz_localize("UTC") if idx.tz is None else idx.tz_convert("UTC")
    keep_utc = idx < HOLDOUT_UTC
    bad_k76 = (idx >= pd.Timestamp("2020-10-19T00:00:00Z")) & (idx < pd.Timestamp("2020-10-24T00:00:00Z"))
    m = keep_utc & (~bad_k76)
    idx = idx[m].tz_convert(NY_TZ)
    op = df[cols["open"]].to_numpy(np.float64)[m]
    hi = df[cols["high"]].to_numpy(np.float64)[m]
    lo = df[cols["low"]].to_numpy(np.float64)[m]
    cl = df[cols["close"]].to_numpy(np.float64)[m]
    vol = df[cols["volume"]].to_numpy(np.float64)[m] if "volume" in cols else np.ones(len(op), dtype=np.float64)
    del df
    fp.unlink(missing_ok=True)

    # Filter 08:00..15:59 NY weekdays
    sod_m = idx.hour * 60 + idx.minute
    wk = (idx.dayofweek < 5) & (sod_m >= 480) & (sod_m < 960)
    idx, sod_m, op, hi, lo, cl, vol = idx[wk], sod_m[wk], op[wk], hi[wk], lo[wk], cl[wk], vol[wk]
    ymd = (idx.year * 10000 + idx.month * 100 + idx.day).to_numpy(np.int64)
    u_days, inv = np.unique(ymd, return_inverse=True)
    n_d = len(u_days)
    C_COLS = 480  # minute offset 0 = 08:00 NY, 90 = 09:30 NY, 475 = 15:55 NY

    O = np.full((n_d, C_COLS), np.nan, dtype=np.float32)
    H = np.full((n_d, C_COLS), np.nan, dtype=np.float32)
    L = np.full((n_d, C_COLS), np.nan, dtype=np.float32)
    C = np.full((n_d, C_COLS), np.nan, dtype=np.float32)
    V = np.zeros((n_d, C_COLS), dtype=np.float32)

    col_i = (sod_m - 480).to_numpy(np.int32)
    O[inv, col_i] = op
    H[inv, col_i] = hi
    L[inv, col_i] = lo
    C[inv, col_i] = cl
    V[inv, col_i] = vol

    # Keep days with >= 240 RTH bars
    ok_d = np.isfinite(C[:, 90:476]).sum(axis=1) >= 240
    u_days, O, H, L, C, V = u_days[ok_d], O[ok_d], H[ok_d], L[ok_d], C[ok_d], V[ok_d]

    # Causal ATR20 (using 09:30..15:55 RTH range, shifted 1 day -> strictly < t!)
    r_hi = np.nanmax(H[:, 90:476], axis=1)
    r_lo = np.nanmin(L[:, 90:476], axis=1)
    rth_rng = r_hi - r_lo
    atr20 = pd.Series(rth_rng).rolling(20, min_periods=10).mean().shift(1).to_numpy(np.float64)

    # Mark roll jump proxy days (gap > 5% vs prev close or > 4x ATR20)
    c_end = C[:, 475].astype(np.float64)
    o_beg = O[:, 90].astype(np.float64)
    prev_c = np.r_[np.nan, c_end[:-1]]
    gap_abs = np.abs(o_beg - prev_c)
    is_roll = (np.isfinite(gap_abs) & np.isfinite(atr20) & (atr20 > 0) & (gap_abs > 3.5 * atr20)) | (np.abs(o_beg / np.where(prev_c > 0, prev_c, np.nan) - 1.0) > 0.04)

    gc.collect()
    return {"days": u_days, "O": O, "H": H, "L": L, "C": C, "V": V, "atr20": atr20, "is_roll": is_roll}


def ffill_row_close(C: np.ndarray) -> np.ndarray:
    df = pd.DataFrame(C)
    return df.ffill(axis=1).to_numpy(np.float64)


def run_gpu_max_null(Ms: np.ndarray, n_sims: int, seed: int, use_gpu: bool, one_sided: bool = False) -> tuple[np.ndarray, float]:
    """Exact sign-flip max_null (`discovery.max_null.sign_flip.v2`). Uses PyTorch CUDA on GPU or NumPy on CPU."""
    t0 = time.time()
    D, nc = Ms.shape
    Ms32 = Ms.astype(np.float32)
    rng = np.random.default_rng(seed)
    max_bytes = 512 * 1024 * 1024
    if not use_gpu:
        out = np.full(n_sims, -np.inf, dtype=np.float32)
        chunk = max(1, min(n_sims, max_bytes // max(4 * nc, 1)))
        for a in range(0, n_sims, chunk):
            n = min(chunk, n_sims - a)
            e = (2 * rng.integers(0, 2, size=(n, D)) - 1).astype(np.float32)
            r = e @ Ms32
            out[a:a + n] = r.max(1) if one_sided else np.abs(r).max(1)
        return out, time.time() - t0

    import torch
    dev = torch.device("cuda")
    A = torch.from_numpy(Ms32).to(dev)
    out = np.full(n_sims, -np.inf, dtype=np.float32)
    # Chunk size fits comfortably in VRAM (even T4 16GB)
    chunk = max(1, min(n_sims, 4096))
    torch.cuda.synchronize()
    t0 = time.time()
    with torch.no_grad():
        for a in range(0, n_sims, chunk):
            n = min(chunk, n_sims - a)
            e_np = (2 * rng.integers(0, 2, size=(n, D)) - 1).astype(np.float32)
            e = torch.from_numpy(e_np).to(dev)
            r = e @ A
            v = r.max(dim=1).values if one_sided else r.abs().max(dim=1).values
            out[a:a + n] = v.cpu().numpy()
    torch.cuda.synchronize()
    return out, time.time() - t0


def normal_p(z: np.ndarray) -> np.ndarray:
    return np.array([math.erfc(abs(float(x)) / math.sqrt(2.0)) for x in z], dtype=np.float64)


def bh_q(p: np.ndarray) -> np.ndarray:
    m = len(p)
    if m == 0:
        return np.array([])
    o = np.argsort(p)
    q = np.empty(m, dtype=np.float64)
    run = 1.0
    for rk in range(m - 1, -1, -1):
        i = o[rk]
        run = min(run, p[i] * m / (rk + 1))
        q[i] = run
    return q


def main() -> None:
    t_all = time.time()
    import torch
    has_cuda = torch.cuda.is_available()
    gpu_name = torch.cuda.get_device_name(0) if has_cuda else "CPU_ONLY"
    gpu_vram_gb = round(torch.cuda.get_device_properties(0).total_memory / 1024**3, 1) if has_cuda else 0.0
    print(f"=== RUNTIME: CUDA={has_cuda} | {gpu_name} | VRAM={gpu_vram_gb} GB ===", flush=True)

    with zipfile.ZipFile(BUNDLE_ZIP, "r") as z:
        z.extractall(WORK_DIR / "bundle")
    cost_cfg = json.loads((WORK_DIR / "bundle" / "costos_canonicos.json").read_text(encoding="utf-8"))

    # Reference daily returns for ORB_NQ & RUPTURA_PREVIA (correlation check)
    ref_daily: dict[str, dict[int, float]] = {}
    for rn in ("ORB_NQ", "RUPTURA_PREVIA"):
        df_r = pd.read_csv(WORK_DIR / "bundle" / "estrategias" / f"{rn}.csv.gz")
        df_r = df_r[df_r["sesion"].apply(lambda x: is_desc_ymd(int(x)))]
        df_r["rn"] = df_r["R_bruto"].astype(float) - df_r["costo"].astype(float)
        ref_daily[rn] = df_r.groupby("sesion")["rn"].sum().to_dict()

    # Global DESC calendar (2006..2026-09)
    cal = pd.bdate_range("2006-05-01", "2026-09-30")
    cal_days = np.array([int(d.strftime("%Y%m%d")) for d in cal if is_desc_ymd(int(d.strftime("%Y%m%d")))], dtype=np.int64)
    day_to_idx = {int(d): i for i, d in enumerate(cal_days)}
    D = len(cal_days)
    years_cal = cal_days // 10000
    m_ea = years_cal <= 2016
    m_ev = (years_cal % 2) == 0
    orb_vec = np.array([ref_daily["ORB_NQ"].get(int(d), 0.0) for d in cal_days], dtype=np.float64)
    rup_vec = np.array([ref_daily["RUPTURA_PREVIA"].get(int(d), 0.0) for d in cal_days], dtype=np.float64)
    print(f"DESC calendar: D={D} sessions (2006..2026-09)", flush=True)

    # Load all 15 symbols one by one; retain compact intraday snapshots for M3 pairs!
    # We build cells directly into lists of (meta_dict, vec_net1x, vec_net2x, vec_gross, vec_n, vec_fric_ratio)
    cell_meta: list[dict] = []
    cols_net1: list[np.ndarray] = []
    cols_net2: list[np.ndarray] = []
    cols_gross: list[np.ndarray] = []
    cols_n: list[np.ndarray] = []
    cols_fric: list[float] = []

    pair_snaps: dict[str, dict[int, tuple[float, float, float, float, float]]] = {}  # sym -> ymd -> (c930, c1000, c1100, c1330, c1555, atr20, is_roll)

    def add_cell(meta: dict, v_gross: np.ndarray, v_n: np.ndarray, v_cost: np.ndarray, fric_med: float) -> None:
        if int(v_n.sum()) < 80:
            return
        v_n1 = v_gross - v_cost
        v_n2 = v_gross - 2.0 * v_cost
        cell_meta.append(meta)
        cols_gross.append(v_gross.astype(np.float32))
        cols_net1.append(v_n1.astype(np.float32))
        cols_net2.append(v_n2.astype(np.float32))
        cols_n.append(v_n.astype(np.int8))
        cols_fric.append(float(fric_med))

    for sym in SYMS:
        mat = build_ny_rth_matrices(sym)
        if mat is None:
            continue
        days, O, H, L, C, V = mat["days"], mat["O"], mat["H"], mat["L"], mat["C"], mat["V"]
        atr20, is_roll = mat["atr20"], mat["is_roll"]
        Cf = ffill_row_close(C)
        rt_pts = canon_rt_pts(cost_cfg, sym)
        n_sym = len(days)
        desc_mask = np.array([int(d) in day_to_idx for d in days], dtype=bool)
        g_idx = np.array([day_to_idx.get(int(d), -1) for d in days], dtype=np.int32)
        print(f"  [{sym:3s}] days={n_sym:4d} desc={int(desc_mask.sum()):4d} rt_pts={rt_pts:.6f}", flush=True)

        # Save M3 snapshots for pairs (09:30=90, 10:00=120, 11:00=180, 13:30=330, 15:55=475)
        if sym in {a for p in PAIRS for a in p}:
            ps = {}
            for k in range(n_sym):
                if is_roll[k] or not np.isfinite(atr20[k]) or atr20[k] <= 0:
                    continue
                vals = (Cf[k, 90], Cf[k, 120], Cf[k, 180], Cf[k, 330], Cf[k, 475], float(atr20[k]))
                if all(np.isfinite(x) and x > 0 for x in vals):
                    ps[int(days[k])] = vals
            pair_snaps[sym] = ps

        # === M1_COMP_BO ===
        # Windows: 08:30(30), 09:30(90), 10:00(120), 13:00(300)
        for w_name, c_t in (("0830", 30), ("0930", 90), ("1000", 120), ("1300", 300)):
            for p_len in (30, 60):
                if c_t - p_len < 0:
                    continue
                rng_prev = np.nanmax(H[:, c_t - p_len:c_t], axis=1) - np.nanmin(L[:, c_t - p_len:c_t], axis=1)
                band_hi = np.nanmax(H[:, c_t - p_len:c_t], axis=1)
                band_lo = np.nanmin(L[:, c_t - p_len:c_t], axis=1)
                ratio = rng_prev / np.where(atr20 > 0, atr20, np.nan)
                for q_val in (0.15, 0.25):
                    q_thr = pd.Series(ratio).rolling(250, min_periods=60).quantile(q_val).shift(1).to_numpy(np.float64)
                    sig_d = desc_mask & (~is_roll) & np.isfinite(ratio) & np.isfinite(q_thr) & (ratio <= q_thr) & np.isfinite(atr20) & (atr20 > 0)
                    cand_ks = np.flatnonzero(sig_d)
                    if len(cand_ks) < 80:
                        continue
                    # Pre-scan breakout bar in [c_t .. c_t+60)
                    end_scan = min(c_t + 60, 474)
                    br_side = np.zeros(len(cand_ks), dtype=np.int8)
                    br_bar = np.zeros(len(cand_ks), dtype=np.int32)
                    br_px = np.zeros(len(cand_ks), dtype=np.float64)
                    for idx_c, k in enumerate(cand_ks):
                        bh, bl = band_hi[k], band_lo[k]
                        for b in range(c_t, end_scan):
                            cb = Cf[k, b]
                            if not np.isfinite(cb):
                                continue
                            if cb > bh:
                                br_side[idx_c] = 1; br_bar[idx_c] = b; br_px[idx_c] = cb; break
                            if cb < bl:
                                br_side[idx_c] = -1; br_bar[idx_c] = b; br_px[idx_c] = cb; break
                    for stop_m in (0.50, 0.75, 1.00):
                        vg = np.zeros(D, dtype=np.float64)
                        vc = np.zeros(D, dtype=np.float64)
                        vn = np.zeros(D, dtype=np.int8)
                        fr_list = []
                        for idx_c, k in enumerate(cand_ks):
                            sd = int(br_side[idx_c])
                            if sd == 0:
                                continue
                            b0 = int(br_bar[idx_c])
                            p0 = br_px[idx_c]
                            stop_pts = stop_m * atr20[k]
                            if stop_pts <= 0:
                                continue
                            # Walk forward to 15:55 (col 475) or stop hit
                            p_exit = Cf[k, 475]
                            if not np.isfinite(p_exit):
                                continue
                            for b in range(b0 + 1, 476):
                                if sd > 0 and np.isfinite(L[k, b]) and L[k, b] <= p0 - stop_pts:
                                    p_exit = p0 - stop_pts; break
                                if sd < 0 and np.isfinite(H[k, b]) and H[k, b] >= p0 + stop_pts:
                                    p_exit = p0 + stop_pts; break
                            gi = int(g_idx[k])
                            vg[gi] = sd * (p_exit - p0) / stop_pts
                            c_r = rt_pts / stop_pts
                            vc[gi] = c_r
                            vn[gi] = 1
                            fr_list.append(c_r)
                        if fr_list:
                            add_cell(
                                {"mec": "M1_COMP_BO", "sym": sym, "win": w_name, "p_len": p_len, "q": q_val, "stop_atr": stop_m},
                                vg, vn, vc, float(np.median(fr_list)),
                            )

        # === M2_MOC_IMB ===
        # Windows: 14:30->15:00 (390->420) and 15:00->15:30 (420->450)
        for w_name, b_a, b_b in (("1430_1500", 390, 420), ("1500_1530", 420, 450)):
            vol_w = V[:, b_a:b_b].sum(axis=1)
            vol_med = pd.Series(vol_w).rolling(60, min_periods=20).median().shift(1).to_numpy(np.float64)
            mv = Cf[:, b_b] - Cf[:, b_a]
            mv_r = mv / np.where(atr20 > 0, atr20, np.nan)
            # Next-day open at 09:30 NY for OVN exit
            next_930 = np.r_[Cf[1:, 90], np.nan]
            next_ok = np.r_[~is_roll[1:], False]
            for thr in (0.25, 0.40):
                sig_d = desc_mask & (~is_roll) & np.isfinite(mv_r) & np.isfinite(vol_med) & (vol_med > 0) & (vol_w >= 1.5 * vol_med) & (np.abs(mv_r) >= thr)
                for ex_lbl in ("1555", "OVN_0930"):
                    for dir_lbl, dir_sgn in (("CONT", 1.0), ("FADE", -1.0)):
                        vg = np.zeros(D, dtype=np.float64)
                        vc = np.zeros(D, dtype=np.float64)
                        vn = np.zeros(D, dtype=np.int8)
                        fr_list = []
                        for k in np.flatnonzero(sig_d):
                            p0 = Cf[k, b_b]
                            p1 = Cf[k, 475] if ex_lbl == "1555" else (next_930[k] if next_ok[k] else np.nan)
                            stop_pts = 0.5 * atr20[k]  # normalized risk unit = 0.5 ATR
                            if not (np.isfinite(p0) and np.isfinite(p1) and stop_pts > 0):
                                continue
                            sd = (1.0 if mv[k] > 0 else -1.0) * dir_sgn
                            gi = int(g_idx[k])
                            vg[gi] = sd * (p1 - p0) / stop_pts
                            c_r = rt_pts / stop_pts
                            vc[gi] = c_r
                            vn[gi] = 1
                            fr_list.append(c_r)
                        if fr_list:
                            add_cell(
                                {"mec": "M2_MOC_IMB", "sym": sym, "win": w_name, "thr": thr, "exit": ex_lbl, "dir": dir_lbl},
                                vg, vn, vc, float(np.median(fr_list)),
                            )
        del mat, O, H, L, C, Cf, V
        gc.collect()

    # === M3_PAIR_RS (8 pairs x 3 times x 2 z x 2 dir) ===
    print("=== BUILDING M3_PAIR_RS ===", flush=True)
    for s1, s2 in PAIRS:
        if s1 not in pair_snaps or s2 not in pair_snaps:
            continue
        common_d = sorted(set(pair_snaps[s1]) & set(pair_snaps[s2]))
        if len(common_d) < 120:
            continue
        rt1, rt2 = canon_rt_pts(cost_cfg, s1), canon_rt_pts(cost_cfg, s2)
        for t_lbl, t_pos in (("1000", 1), ("1100", 2), ("1330", 3)):
            spreads = []
            for d in common_d:
                v1, v2 = pair_snaps[s1][d], pair_snaps[s2][d]
                r1 = (v1[t_pos] / v1[0] - 1.0) / (v1[5] / v1[0])
                r2 = (v2[t_pos] / v2[0] - 1.0) / (v2[5] / v2[0])
                spreads.append(r1 - r2)
            sp_s = pd.Series(spreads)
            z_s = ((sp_s - sp_s.rolling(60, min_periods=30).mean().shift(1)) / sp_s.rolling(60, min_periods=30).std(ddof=1).shift(1).replace(0, np.nan)).to_numpy(np.float64)
            for z_thr in (1.5, 2.0):
                for dir_lbl, dir_sgn in (("REV", -1.0), ("CONT", 1.0)):
                    vg = np.zeros(D, dtype=np.float64)
                    vc = np.zeros(D, dtype=np.float64)
                    vn = np.zeros(D, dtype=np.int8)
                    fr_list = []
                    for k, d in enumerate(common_d):
                        gi = day_to_idx.get(d, -1)
                        if gi < 0 or not np.isfinite(z_s[k]) or abs(z_s[k]) < z_thr:
                            continue
                        v1, v2 = pair_snaps[s1][d], pair_snaps[s2][d]
                        g1 = (v1[4] - v1[t_pos]) / v1[5]
                        g2 = (v2[4] - v2[t_pos]) / v2[5]
                        sd = (1.0 if z_s[k] > 0 else -1.0) * dir_sgn
                        vg[gi] = sd * 0.5 * (g1 - g2)
                        c_r = 0.5 * (rt1 / v1[5] + rt2 / v2[5])
                        vc[gi] = c_r
                        vn[gi] = 1
                        fr_list.append(c_r)
                    if fr_list:
                        add_cell(
                            {"mec": "M3_PAIR_RS", "pair": f"{s1}_{s2}", "time": t_lbl, "z": z_thr, "dir": dir_lbl},
                            vg, vn, vc, float(np.median(fr_list)),
                        )

    n_cells = len(cell_meta)
    print(f"\n=== TENSOR BUILT: D={D} x n_cells={n_cells} ===", flush=True)
    M_net1 = np.column_stack(cols_net1).astype(np.float64)
    M_net2 = np.column_stack(cols_net2).astype(np.float64)
    M_gross = np.column_stack(cols_gross).astype(np.float64)
    N_mat = np.column_stack(cols_n).astype(np.float64)

    V_sq = (M_net1 ** 2).sum(axis=0)
    ok = V_sq > 0
    M_net1, M_net2, M_gross, N_mat, V_sq = M_net1[:, ok], M_net2[:, ok], M_gross[:, ok], N_mat[:, ok], V_sq[ok]
    cell_meta = [cell_meta[i] for i in np.flatnonzero(ok)]
    cols_fric = [cols_fric[i] for i in np.flatnonzero(ok)]
    Ms = M_net1 / np.sqrt(V_sq)
    z_real = M_net1.sum(axis=0) / np.sqrt(V_sq)
    p_norm = normal_p(z_real)
    q_bh = bh_q(p_norm)

    # Mandatory CPU vs GPU parity check (2,048 sims)
    sub_nc = min(Ms.shape[1], 512)
    a_cpu, t_cpu = run_gpu_max_null(Ms[:, :sub_nc], 2048, 7, use_gpu=False)
    parity_diff = 0.0
    parity_status = "CPU_ONLY"
    t_gpu_par = t_cpu
    if has_cuda:
        b_gpu, t_gpu_par = run_gpu_max_null(Ms[:, :sub_nc], 2048, 7, use_gpu=True)
        parity_diff = float(np.max(np.abs(a_cpu - b_gpu)))
        parity_status = "PASS" if parity_diff < 1e-3 else "FAIL"
        print(f"PARITY CHECK (2048 sims, {sub_nc} cols): max_abs_diff={parity_diff:.6e} -> {parity_status} (cpu={t_cpu:.2f}s gpu={t_gpu_par:.2f}s)", flush=True)
        if parity_status != "PASS":
            raise RuntimeError(f"CPU/GPU parity FAILED: max_abs_diff={parity_diff}")

    # Full 100,000-permutation max_null on GPU!
    N_SIMS = 100000 if has_cuda else 20000
    nul, t_null = run_gpu_max_null(Ms, N_SIMS, 20261231, use_gpu=has_cuda)
    q95_null = float(np.quantile(nul, 0.95))
    q99_null = float(np.quantile(nul, 0.99))
    print(f"MAX_NULL ({N_SIMS} perms on {gpu_name}): q95={q95_null:.3f} q99={q99_null:.3f} in {t_null:.2f}s", flush=True)

    # Summarize all cells & filter survivors
    rows = []
    survivors = []
    for c_i in range(Ms.shape[1]):
        m = cell_meta[c_i]
        act = N_mat[:, c_i] > 0
        n_tr = int(act.sum())
        n1 = M_net1[act, c_i]
        n2 = M_net2[act, c_i]
        gr = M_gross[act, c_i]
        z_v = float(z_real[c_i])
        p_max = float((np.sum(nul >= abs(z_v)) + 1) / (len(nul) + 1))
        qb = float(q_bh[c_i])
        fr = float(cols_fric[c_i])
        ea_m = act & m_ea
        la_m = act & (~m_ea)
        ev_m = act & m_ev
        od_m = act & (~m_ev)
        ea_mu = float(M_net1[ea_m, c_i].mean()) if ea_m.any() else None
        la_mu = float(M_net1[la_m, c_i].mean()) if la_m.any() else None
        ev_mu = float(M_net1[ev_m, c_i].mean()) if ev_m.any() else None
        od_mu = float(M_net1[od_m, c_i].mean()) if od_m.any() else None
        ex5 = float(np.sort(n1)[:-5].mean()) if n_tr > 5 else float(n1.mean())
        c_orb = float(np.corrcoef(M_net1[:, c_i], orb_vec)[0, 1]) if orb_vec.std() > 0 else 0.0
        c_rup = float(np.corrcoef(M_net1[:, c_i], rup_vec)[0, 1]) if rup_vec.std() > 0 else 0.0

        row = {
            **m,
            "n": n_tr,
            "gross_r": round(float(gr.mean()), 4),
            "net1_r": round(float(n1.mean()), 4),
            "net2_r": round(float(n2.mean()), 4),
            "fric_r": round(fr, 4),
            "z": round(z_v, 3),
            "p_max_gpu": round(p_max, 5),
            "q_bh": round(qb, 5),
            "ex5_r": round(ex5, 4),
            "ea_r": round(ea_mu, 4) if ea_mu is not None else None,
            "la_r": round(la_mu, 4) if la_mu is not None else None,
            "ev_r": round(ev_mu, 4) if ev_mu is not None else None,
            "od_r": round(od_mu, 4) if od_mu is not None else None,
            "corr_orb": round(c_orb, 3),
            "corr_rup": round(c_rup, 3),
        }
        rows.append(row)
        passes = (
            n_tr >= 80
            and (p_max <= 0.05 or qb <= 0.05)
            and float(n1.mean()) > 0
            and float(n2.mean()) > 0
            and fr <= 0.08
            and (ea_mu is not None and ea_mu > 0)
            and (la_mu is not None and la_mu > 0)
            and (ev_mu is not None and ev_mu > 0)
            and (od_mu is not None and od_mu > 0)
            and ex5 > 0
            and abs(c_orb) < 0.35
            and abs(c_rup) < 0.35
        )
        if passes:
            survivors.append(row)

    rows_top = sorted(rows, key=lambda x: -abs(x["z"]))
    payload = {
        "generado_utc": pd.Timestamp.utcnow().isoformat(),
        "corte_estricto": "SOLO DESC A5 (2006-2026-09, < 2026-09-30T22:00:00Z, sin K76); cero REP y cero HOLDOUT",
        "elapsed_s": round(time.time() - t_all, 1),
        "gpu": {"cuda": has_cuda, "name": gpu_name, "vram_gb": gpu_vram_gb},
        "parity": {"status": parity_status, "max_abs_diff": parity_diff, "cpu_s": round(t_cpu, 2), "gpu_s": round(t_gpu_par, 2)},
        "max_null": {"n_sims": N_SIMS, "seconds": round(t_null, 2), "q95": round(q95_null, 3), "q99": round(q99_null, 3), "mean": round(float(nul.mean()), 3)},
        "n_sessions_desc": D,
        "n_cells": Ms.shape[1],
        "n_survivors": len(survivors),
        "survivors": sorted(survivors, key=lambda x: -x["z"]),
        "top_40": rows_top[:40],
        "rows_pos_top30": sorted([r for r in rows if r["net1_r"] > 0], key=lambda x: -x["z"])[:30],
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\n[SAVED] {OUT_JSON} ({OUT_JSON.stat().st_size} B) in {payload['elapsed_s']}s | cells={Ms.shape[1]} | survivors={len(survivors)}", flush=True)
    print("\n=== TOP 15 POSITIVE BY Z ===")
    for r in payload["rows_pos_top30"][:15]:
        print(f"  {r['mec']:11s} {str(r.get('sym') or r.get('pair')):7s} z={r['z']:+.2f} pMax={r['p_max_gpu']:.4f} qBH={r['q_bh']:.4f} n={r['n']:4d} net1={r['net1_r']:+.3f} net2={r['net2_r']:+.3f} fr={r['fric_r']:.3f} ea/la={r['ea_r']}/{r['la_r']} cO={r['corr_orb']:+.2f}")


if __name__ == "__main__":
    main()
