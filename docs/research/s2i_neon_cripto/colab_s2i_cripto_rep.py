#!/usr/bin/env python3
"""Colab Study 1A: Paridad DESC + lectura UNICA congelada REP A5 de S2I_NEON_CRIPTO (4H/8H).

AUTORIZADO POR NICO EL 2026-12-31. STRICTLY < 2026-09-30T22:00:00Z. CERO HOLDOUT / HOLDOUT_SELLADO.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import subprocess
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DATA_DIR = Path("/content/cripto_pit")
UNIV_PIT = Path("/content/UNIVERSO_PIT.csv")
BYBIT_CSV = Path("/content/BYBIT_LISTADO.csv")
OUT_JSON = Path("/content/s2i_cripto_rep.json")

HOLDOUT_PRIMERA_SESION_INT = 20261001
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

TRADFI_EXCLUDE = {
    "AAPLUSDT", "AMZNUSDT", "BUSDUSDT", "BZUSDT", "CLUSDT", "COINUSDT", "DRAMUSDT",
    "EURUSDT", "EWYUSDT", "FDUSDUSDT", "GBPUSDT", "GLDUSDT", "GOOGLUSDT", "HOODUSDT",
    "INTCUSDT", "JPYUSDT", "KORUUSDT", "METAUSDT", "MSFTUSDT", "MSTRUSDT", "MUUSDT",
    "NVDAUSDT", "PAXGUSDT", "PLTRUSDT", "QQQUSDT", "SKHYNIXUSDT", "SLVUSDT", "SNDKUSDT",
    "SOXLUSDT", "SPCXUSDT", "SPXUSDT", "TSLAUSDT", "TUSDUSDT", "USDCUSDT", "USDPUSDT",
    "USOUSDT", "XAGUSDT", "XAUUSDT", "BTCDOMUSDT", "DEFIUSDT",
}


def a5_meses(anio: int) -> dict[int, str]:
    anio = int(anio)
    if anio not in _A5_CACHE:
        sem = int.from_bytes(hashlib.sha256(f"{A5_SEMILLA}:{anio}".encode()).digest()[:8], "little")
        perm = np.random.default_rng(sem).permutation(np.arange(1, 13))
        out, i = {}, 0
        for nombre, k in A5_REPARTO:
            for m in perm[i:i + k]:
                out[int(m)] = nombre
            i += k
        _A5_CACHE[anio] = out
    return _A5_CACHE[anio]


def _dia_habil(td: int, paso: int) -> int:
    d = dt.date(td // 10000, (td // 100) % 100, td % 100) + dt.timedelta(days=paso)
    while d.weekday() >= 5:
        d += dt.timedelta(days=paso)
    return int(d.strftime("%Y%m%d"))


def a5_bloque(td: int) -> str:
    td = int(td)
    if td >= HOLDOUT_PRIMERA_SESION_INT:
        return "TERMINAL"
    b = a5_meses(td // 10000)[(td // 100) % 100]
    if b != "HOLDOUT":
        prev_d, next_d = _dia_habil(td, -1), _dia_habil(td, 1)
        if prev_d < HOLDOUT_PRIMERA_SESION_INT and a5_meses(prev_d // 10000)[(prev_d // 100) % 100] == "HOLDOUT":
            return "EMBARGO"
        if next_d < HOLDOUT_PRIMERA_SESION_INT and a5_meses(next_d // 10000)[(next_d // 100) % 100] == "HOLDOUT":
            return "EMBARGO"
    return b


def dl_dataset() -> None:
    if list(DATA_DIR.rglob("*_4h.parquet")):
        return
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    print("  DL nicolasbuttaro/edgelab-cripto-pit-desarrollo", flush=True)
    for att in range(3):
        r = subprocess.run(
            ["kaggle", "datasets", "download", "-d", "nicolasbuttaro/edgelab-cripto-pit-desarrollo",
             "-p", str(DATA_DIR), "--unzip", "--force"],
            capture_output=True, text=True,
        )
        if r.returncode == 0:
            return
        time.sleep(5 * (att + 1))
    raise RuntimeError(f"Failed download cripto dataset: {r.stderr[-300:]}")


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


def load_panel() -> dict[str, Any]:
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
    f_4h_list = sorted(DATA_DIR.rglob("*_4h.parquet"))
    print(f"  Found {len(f_4h_list)} 4H parquets", flush=True)
    for fp in f_4h_list:
        sym = fp.name.replace("_4h.parquet", "").split("__")[-1]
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

    f1_map = {fp.name.replace("_1d_funding.parquet", "").split("__")[-1]: fp for fp in DATA_DIR.rglob("*_1d_funding.parquet")}
    days_4h = C.index.normalize()
    f_bar_cols, f_lag_cols = {}, {}
    for sym in C.columns:
        fp1 = f1_map.get(sym)
        if fp1 is not None:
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

    z_cm4 = zscore_cs(cm4_42, E_byb)
    z_xsm = zscore_cs(xsm_cnt_42, E_byb)
    z_ofi = zscore_cs(ofi_z42, E_byb)
    z_fneg = np.nan_to_num(zscore_cs(-F_lag, E_byb), nan=0.0)
    scores_byb = {
        "COMBO_TRIPLE_42": 0.35 * z_cm4 + 0.35 * z_xsm + 0.30 * z_ofi,
        "COMBO_FCARRY_42": 0.35 * z_cm4 + 0.35 * z_xsm + 0.30 * z_ofi + 0.25 * z_fneg,
    }
    return dict(C=C, R=R_clean, Rv=R_valid, F_bar=F_bar, inv_vol=inv_vol, E_byb=E_byb, scores_byb=scores_byb)


def sharpe_d(s: pd.Series) -> float:
    x = s.to_numpy(dtype=np.float64)
    sd = x.std(ddof=1)
    return float(x.mean() / sd * math.sqrt(365.0)) if sd > 0 else 0.0


def eval_block(pan: dict[str, Any], W: np.ndarray, days_idx: pd.DatetimeIndex, label: str) -> dict[str, Any]:
    C = pan["C"]
    W_df = pd.DataFrame(W, index=C.index, columns=C.columns)
    wh = W_df.shift(1).fillna(0.0)
    dw = (wh - wh.shift(1).fillna(0.0)).abs().sum(axis=1)
    dmask = (wh != 0.0) & (~pan["Rv"])
    dpen = (dmask * (-0.30 * wh.abs())).sum(axis=1)
    pg = (wh * pan["R"]).sum(axis=1) + (-wh * pan["F_bar"]).sum(axis=1) + dpen

    p0 = pg.resample("D").sum().reindex(days_idx).fillna(0.0)
    p10 = (pg - 0.0005 * dw).resample("D").sum().reindex(days_idx).fillna(0.0)
    p20 = (pg - 0.0010 * dw).resample("D").sum().reindex(days_idx).fillna(0.0)
    p40 = (pg - 0.0020 * dw).resample("D").sum().reindex(days_idx).fillna(0.0)
    dhits = int(dmask.loc[dmask.index.normalize().isin(days_idx)].to_numpy().sum())
    rot_mes = float(dw.resample("D").sum().reindex(days_idx).fillna(0.0).mean() * 30.44)
    avg_gr = float(wh.abs().sum(axis=1).resample("D").mean().reindex(days_idx).mean())

    # 4H cumulative intraday min per day for prop simulation proxy
    m4 = pg.index.normalize().isin(days_idx)
    e10_4h = (pg - 0.0005 * dw).loc[m4]
    e20_4h = (pg - 0.0010 * dw).loc[m4]
    min10 = np.minimum(e10_4h.groupby(e10_4h.index.normalize()).cumsum().groupby(e10_4h.index.normalize()).min().reindex(days_idx).fillna(0.0), np.minimum(p10, 0.0))
    min20 = np.minimum(e20_4h.groupby(e20_4h.index.normalize()).cumsum().groupby(e20_4h.index.normalize()).min().reindex(days_idx).fillna(0.0), np.minimum(p20, 0.0))

    yr_res = {}
    yr_pos = 0
    for y in range(2022, 2027):
        sy = p10[p10.index.year == y]
        if len(sy):
            sh_y = sharpe_d(sy)
            ret_y = float(sy.sum() * 100.0)
            yr_res[str(y)] = {"n_days": int(len(sy)), "ret_pct": round(ret_y, 2), "sh_10": round(sh_y, 3)}
            if ret_y > 0:
                yr_pos += 1
    p10_ex24 = p10[p10.index.year != 2024]
    return {
        "bloque": label,
        "n_days": int(len(days_idx)),
        "sh_0": round(sharpe_d(p0), 3),
        "sh_10": round(sharpe_d(p10), 3),
        "sh_20": round(sharpe_d(p20), 3),
        "sh_40": round(sharpe_d(p40), 3),
        "ret10_pct": round(float(p10.sum() * 100.0), 2),
        "ret20_pct": round(float(p20.sum() * 100.0), 2),
        "sh10_ex2024": round(sharpe_d(p10_ex24), 3),
        "rot_mes": round(rot_mes, 2),
        "avg_gross": round(avg_gr, 3),
        "delist_hits": dhits,
        "years_pos": f"{yr_pos}/{len(yr_res)}",
        "by_year_10bps": yr_res,
        "series_10": {d.strftime("%Y-%m-%d"): round(float(v), 6) for d, v in p10.items()},
        "series_20": {d.strftime("%Y-%m-%d"): round(float(v), 6) for d, v in p20.items()},
        "min4h_10": {d.strftime("%Y-%m-%d"): round(float(v), 6) for d, v in min10.items()},
        "min4h_20": {d.strftime("%Y-%m-%d"): round(float(v), 6) for d, v in min20.items()},
    }


def main() -> None:
    t0 = time.time()
    print("=== STUDY 1A: S2I_NEON_CRIPTO 4H/8H (PARIDAD DESC + LECTURA UNICA REP) ===", flush=True)
    dl_dataset()
    pan = load_panel()
    C = pan["C"]
    uniq_days = pd.DatetimeIndex(sorted(C.index.normalize().unique()))
    blq = np.array([a5_bloque(int(d.strftime("%Y%m%d"))) for d in uniq_days])
    desc_days = uniq_days[(blq == "DESC") & (uniq_days >= pd.Timestamp("2022-01-01"))]
    rep_days = uniq_days[(blq == "REP") & (uniq_days >= pd.Timestamp("2022-01-01"))]
    print(f"Days >=2022: DESC={len(desc_days)} | REP={len(rep_days)} (ZERO HOLDOUT)", flush=True)

    cands = [
        ("B_BYB_COMBO_TRIPLE_42_K4H10_8H", "COMBO_TRIPLE_42", 1.367),
        ("B_BYB_COMBO_FCARRY_42_K4H10_8H", "COMBO_FCARRY_42", 1.557),
    ]
    E_arr = pan["E_byb"].to_numpy()
    iv_arr = pan["inv_vol"].to_numpy()

    # Step A: DESC Parity Gate (BEFORE reading REP)
    desc_parity = {}
    W_map = {}
    for cid, sk, target_sh in cands:
        W = build_weights_deadband_py(pan["scores_byb"][sk], E_arr, iv_arr, 4, 10, 2, 0.125)
        W_map[cid] = W
        dp = eval_block(pan, W, desc_days, "DESC")
        dp.pop("series_10"); dp.pop("series_20"); dp.pop("min4h_10"); dp.pop("min4h_20")
        diff = abs(dp["sh_10"] - target_sh)
        dp["target_sh10_desc"] = target_sh
        dp["parity_diff"] = round(diff, 3)
        desc_parity[cid] = dp
        print(f"  [PARITY DESC] {cid}: sh_10={dp['sh_10']} (target {target_sh}, diff={diff:.3f}) sh_20={dp['sh_20']} delist={dp['delist_hits']}", flush=True)
        if diff > 0.15:
            OUT_JSON.write_text(json.dumps({"abort": "PARITY_FAIL", "desc_parity": desc_parity}, indent=2), encoding="utf-8")
            print(f"ABORT: parity failed for {cid} (diff={diff:.3f} > 0.15). REP NOT READ.", flush=True)
            raise SystemExit(2)

    # Step B: SINGLE FROZEN REP READING + 100 circular time-shift placebos
    print("\n--- STEP B: READING FROZEN REP A5 (2022-2026-09) ---", flush=True)
    rng = np.random.default_rng(20261231)
    T = C.shape[0]
    rep_results = {}
    for cid, sk, target_sh in cands:
        rr = eval_block(pan, W_map[cid], rep_days, "REP")
        # 100 circular time-shift placebos on score matrix
        sc_mat = pan["scores_byb"][sk]
        shifts = rng.integers(180, T - 180, size=100)
        pl_sh = []
        R_df, F_df, Rv_df = pan["R"], pan["F_bar"], pan["Rv"]
        for sh in shifts:
            sc_sh = np.roll(sc_mat, int(sh), axis=0)
            Wp = build_weights_deadband_py(sc_sh, E_arr, iv_arr, 4, 10, 2, 0.125)
            W_df = pd.DataFrame(Wp, index=C.index, columns=C.columns)
            wh = W_df.shift(1).fillna(0.0)
            dw = (wh - wh.shift(1).fillna(0.0)).abs().sum(axis=1)
            dmask = (wh != 0.0) & (~Rv_df)
            dpen = (dmask * (-0.30 * wh.abs())).sum(axis=1)
            p10p = ((wh * R_df).sum(axis=1) + (-wh * F_df).sum(axis=1) + dpen - 0.0005 * dw).resample("D").sum().reindex(rep_days).fillna(0.0)
            pl_sh.append(sharpe_d(p10p))
        pl_arr = np.array(pl_sh, dtype=np.float64)
        p_plac = float((1 + np.sum(pl_arr >= rr["sh_10"])) / (1 + len(pl_arr)))
        retenc = rr["sh_10"] / desc_parity[cid]["sh_10"] if desc_parity[cid]["sh_10"] > 0 else 0.0
        rr["placebo_sh10_med"] = round(float(np.median(pl_arr)), 3)
        rr["placebo_sh10_p95"] = round(float(np.percentile(pl_arr, 95)), 3)
        rr["p_plac"] = round(p_plac, 4)
        rr["retencion_vs_desc"] = round(float(retenc), 3)
        n_yr_pos = int(rr["years_pos"].split("/")[0])
        rr["confirma_rep"] = bool(rr["sh_10"] > 0.60 and rr["sh_20"] > 0.40 and p_plac <= 0.05 and retenc >= 0.40 and n_yr_pos >= 3)
        rep_results[cid] = rr
        print(f"  [REP] {cid}: sh_10={rr['sh_10']} sh_20={rr['sh_20']} sh_40={rr['sh_40']} ex24={rr['sh10_ex2024']} yr+={rr['years_pos']} p_plac={rr['p_plac']} (p95={rr['placebo_sh10_p95']}) ret={rr['retencion_vs_desc']} CONF={rr['confirma_rep']}", flush=True)
        print(f"        by_year={rr['by_year_10bps']}", flush=True)

    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "particion": "PARIDAD DESC + LECTURA UNICA REP A5 (< 2026-09-30T22:00:00Z); CERO HOLDOUT",
        "elapsed_s": round(time.time() - t0, 1),
        "desc_parity": desc_parity,
        "rep_results": rep_results,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"WROTE {OUT_JSON} ({OUT_JSON.stat().st_size:,} B) in {payload['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
