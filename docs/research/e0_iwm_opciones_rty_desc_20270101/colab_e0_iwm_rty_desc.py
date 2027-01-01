#!/usr/bin/env python3
"""Colab CPU — E0 DESC A5: Opciones reales propias de IWM (IWM_options.parquet) en RTY intradia (M2K).

ESTRICTAMENTE DESC A5 (< 2026-09-30T22:00:00Z). CERO REP, CERO HOLDOUT, CERO HOLDOUT_SELLADO.
"""
from __future__ import annotations

import datetime as dt
import gc
import hashlib
import json
import math
import subprocess
import time
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

OUT_JSON = Path("/content/e0_iwm_rty_desc.json")
DATA_DIR = Path("/content/e0_iwm_data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

HOLDOUT_UTC = pd.Timestamp("2026-09-30T22:00:00Z")
HOLDOUT_FIRST_YMD = 20261001
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

FUT_SLUG = "nicolasbuttaro/edgelab-nt8-m1-v2-20261222"
VOL_SLUG = "nicolasbuttaro/edgelab-cboe-vol-11-diario-20261228"
VOL_FILE = "cboe_11_volatility_daily_dev_ext2006.parquet"
GH_BASE = "https://github.com/lambdaclass/options_backtester/releases/download/data-v1"

MULT_M2K = 5.0       # USD per RTY point in M2K micro
COST_1X = 2.88       # RT canonical M2K USD
COST_2X = 5.76       # 2x stress USD


def a5_meses(anio: int) -> dict[int, str]:
    anio = int(anio)
    if anio not in _A5_CACHE:
        sem = int.from_bytes(
            hashlib.sha256(f"{A5_SEMILLA}:{anio}".encode()).digest()[:8], "little"
        )
        perm = np.random.default_rng(sem).permutation(np.arange(1, 13))
        out, i = {}, 0
        for nombre, k in A5_REPARTO:
            for m in perm[i:i + k]:
                out[int(m)] = nombre
            i += k
        _A5_CACHE[anio] = out
    return _A5_CACHE[anio]


def is_desc_ymd(ymd: int) -> bool:
    if ymd >= HOLDOUT_FIRST_YMD or ymd < 20080101:
        return False
    return a5_meses(ymd // 10000)[(ymd // 100) % 100] == "DESC"


def dl_kaggle(slug: str, fname: str) -> Path:
    target = DATA_DIR / fname
    if not target.exists():
        print(f"  [KAGGLE] DL {slug} :: {fname}", flush=True)
        for att in range(3):
            r = subprocess.run(
                ["kaggle", "datasets", "download", "-d", slug, "-f", fname, "-p", str(DATA_DIR), "--force"],
                capture_output=True, text=True,
            )
            if r.returncode == 0:
                break
            if att == 2:
                raise RuntimeError(f"Failed {slug}/{fname}: {r.stderr[-300:]}")
            time.sleep(4 * (att + 1))
        zf = DATA_DIR / f"{fname}.zip"
        if zf.exists():
            with zipfile.ZipFile(zf, "r") as z:
                z.extractall(DATA_DIR)
            zf.unlink()
    assert target.exists(), f"Missing {target}"
    return target


def dl_gh_options(sym: str) -> Path:
    target = DATA_DIR / f"{sym}_options.parquet"
    if not target.exists():
        url = f"{GH_BASE}/{sym}_options.parquet"
        print(f"  [GH] DL {url}", flush=True)
        for att in range(3):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 research-client"})
                with urllib.request.urlopen(req, timeout=180) as resp:
                    data = resp.read()
                target.write_bytes(data)
                print(f"  [GH] OK {target.name} ({len(data):,} B)", flush=True)
                break
            except Exception as e:
                if att == 2:
                    raise RuntimeError(f"Failed downloading {url}: {e}")
                time.sleep(5 * (att + 1))
    return target


def bs_gamma(S: np.ndarray, K: np.ndarray, T: np.ndarray, sigma: np.ndarray, r: float = 0.02) -> np.ndarray:
    """Black-Scholes gamma vectorized."""
    valid = (S > 0) & (K > 0) & (T > 0) & (sigma > 0.01) & (sigma < 5.0)
    out = np.zeros_like(S, dtype=np.float64)
    if not np.any(valid):
        return out
    Sv, Kv, Tv, sv = S[valid], K[valid], T[valid], sigma[valid]
    sq = sv * np.sqrt(Tv)
    d1 = (np.log(Sv / Kv) + (r + 0.5 * sv * sv) * Tv) / sq
    pdf = np.exp(-0.5 * d1 * d1) / math.sqrt(2.0 * math.pi)
    out[valid] = pdf / (Sv * sq)
    return out


def _iv_at_delta(g: pd.DataFrame, target_delta: float, tol: float = 0.10) -> pd.Series:
    d = (g["delta"] - target_delta).abs()
    x = g.loc[d <= tol].copy()
    x["_d"] = d.loc[d <= tol]
    x = x.sort_values("_d").drop_duplicates(["date", "expiration"])
    return x.set_index(["date", "expiration"])["implied_volatility"]


def _interp_var(d_arr: np.ndarray, v_arr: np.ndarray, target: float) -> float:
    ok = np.isfinite(d_arr) & np.isfinite(v_arr) & (d_arr > 0) & (v_arr > 0)
    d, v = d_arr[ok], v_arr[ok]
    if len(d) == 0:
        return float("nan")
    order = np.argsort(d)
    d, v = d[order], v[order]
    if not ((d[0] <= target <= d[-1]) or np.abs(d - target).min() <= target / 2.5):
        return float("nan")
    t_clip = float(np.clip(target, d[0], d[-1]))
    tot_var = np.interp(t_clip, d, (v ** 2) * d)
    return float(math.sqrt(max(tot_var / t_clip, 0.0)))


def build_options_daily(sym: str) -> tuple[pd.DataFrame, dict[str, Any]]:
    fp = dl_gh_options(sym)
    pf = pq.ParquetFile(fp)
    names = list(pf.schema.names)
    print(f"  [{sym}] schema={names} row_groups={pf.metadata.num_row_groups}", flush=True)
    cols_lower = {c.lower(): c for c in names}
    want = ["date", "expiration", "type", "strike", "bid", "ask", "delta", "implied_volatility", "volume", "open_interest", "gamma"]
    read_cols = [cols_lower[c] for c in want if c in cols_lower]

    has_oi = "open_interest" in cols_lower
    has_vol = "volume" in cols_lower
    has_gamma = "gamma" in cols_lower
    has_iv = "implied_volatility" in cols_lower
    has_delta = "delta" in cols_lower

    # Stream row-groups to keep peak RAM < 500 MB on Colab Standard CPU
    spot_chunks = []
    iv_chunks = []
    vol_chunks = []
    gex_chunks = []
    gex_method = "unavailable"

    for rg in range(pf.metadata.num_row_groups):
        t = pf.read_row_group(rg, columns=read_cols).to_pandas()
        t.columns = [c.lower() for c in t.columns]
        t["date"] = pd.to_datetime(t["date"]).dt.normalize()
        t["expiration"] = pd.to_datetime(t["expiration"]).dt.normalize()
        t["dte"] = (t["expiration"] - t["date"]).dt.days
        t = t[(t["date"] < pd.Timestamp("2026-10-01")) & (t["dte"].between(1, 70))]
        if not len(t):
            continue
        t["tp"] = t["type"].astype(str).str.lower().str[0]
        t["bid"] = pd.to_numeric(t["bid"], errors="coerce").fillna(0.0)
        t["ask"] = pd.to_numeric(t["ask"], errors="coerce").fillna(0.0)
        t["strike"] = pd.to_numeric(t["strike"], errors="coerce")
        if has_iv:
            t["implied_volatility"] = pd.to_numeric(t["implied_volatility"], errors="coerce")
        if has_delta:
            t["delta"] = pd.to_numeric(t["delta"], errors="coerce")
        if has_vol:
            t["volume"] = pd.to_numeric(t["volume"], errors="coerce").fillna(0.0)
        if has_oi:
            t["open_interest"] = pd.to_numeric(t["open_interest"], errors="coerce").fillna(0.0)
        if has_gamma:
            t["gamma"] = pd.to_numeric(t["gamma"], errors="coerce")

        # 1. Spot S via put-call parity (keep only shortest expiration candidates per date)
        m = t[(t["bid"] >= 0) & (t["ask"] > 0) & (t["ask"] >= t["bid"]) & t["strike"].notna()].copy()
        if len(m):
            m["mid"] = 0.5 * (m["bid"] + m["ask"])
            min_exp = m.groupby("date")["expiration"].transform("min")
            m = m[m["expiration"] == min_exp]
            piv = m.pivot_table(index=["date", "expiration", "strike"], columns="tp", values="mid", aggfunc="mean").dropna().reset_index()
            if len(piv):
                piv["diff_cp"] = (piv["c"] - piv["p"]).abs()
                piv["spot_imp"] = piv["strike"] + piv["c"] - piv["p"]
                piv = piv.sort_values("diff_cp").groupby(["date", "expiration"]).head(5)
                spot_chunks.append(piv[["date", "expiration", "diff_cp", "spot_imp"]])
        # Keep only compact IV-delta rows per (date, expiration)
        if has_iv and has_delta:
            q = t[(t["bid"] > 0) & (t["ask"] >= t["bid"]) & (t["implied_volatility"].between(0.03, 3.0))]
            if len(q):
                c_q = q[q["tp"] == "c"]
                p_q = q[q["tp"] == "p"]
                part = pd.DataFrame({
                    "c50": _iv_at_delta(c_q, 0.50),
                    "p50": _iv_at_delta(p_q, -0.50),
                    "c25": _iv_at_delta(c_q, 0.25),
                    "p25": _iv_at_delta(p_q, -0.25),
                }).reset_index()
                if len(part):
                    iv_chunks.append(part)
        # 3. PCR30 sums (DTE <= 30)
        if has_vol:
            vsub = t[t["dte"] <= 30]
            if len(vsub):
                vol_chunks.append(vsub.groupby(["date", "tp"], as_index=False)["volume"].sum())
        # 4. GEX candidate rows (DTE <= 45, OI > 0) — compact columns only
        if has_oi:
            keep_g = ["date", "dte", "tp", "strike", "open_interest"]
            if has_gamma:
                keep_g.append("gamma")
            if has_iv:
                keep_g.append("implied_volatility")
            gsub = t[(t["dte"] <= 45) & (t["open_interest"] > 0) & t["strike"].notna()][keep_g].copy()
            if len(gsub):
                # Downcast to float32 to minimize memory if we keep across row-groups
                gsub["strike"] = gsub["strike"].astype(np.float32)
                gsub["open_interest"] = gsub["open_interest"].astype(np.float32)
                gsub["dte"] = gsub["dte"].astype(np.int16)
                gex_chunks.append(gsub)
        del t
        if rg % 5 == 0:
            gc.collect()

    # Finalize Spot S per date (pick min expiration per date, then median of top 5 closest C-P strikes)
    spot_all = pd.concat(spot_chunks, ignore_index=True)
    del spot_chunks
    min_exp_all = spot_all.groupby("date")["expiration"].transform("min")
    spot_all = spot_all[spot_all["expiration"] == min_exp_all]
    spot_s = spot_all.sort_values("diff_cp").groupby("date").head(5).groupby("date")["spot_imp"].median()
    spot_s = spot_s[(spot_s > 1.0) & np.isfinite(spot_s)]
    del spot_all
    gc.collect()

    # Finalize IV7, IV30, SKEW25
    iv_tbl = pd.concat(iv_chunks, ignore_index=True)
    del iv_chunks
    iv_tbl = iv_tbl.groupby(["date", "expiration"], as_index=False)[["c50", "p50", "c25", "p25"]].mean()
    iv_tbl["dte"] = (iv_tbl["expiration"] - iv_tbl["date"]).dt.days.astype(float)
    iv_tbl["atm"] = iv_tbl[["c50", "p50"]].mean(axis=1, skipna=False)
    iv_rows = {}
    for d_key, g in iv_tbl.groupby("date"):
        da = g["dte"].to_numpy(float)
        iv_rows[d_key] = {
            "iv7": _interp_var(da, g["atm"].to_numpy(float), 7.0),
            "iv30": _interp_var(da, g["atm"].to_numpy(float), 30.0),
            "p25": _interp_var(da, g["p25"].to_numpy(float), 30.0),
            "c25": _interp_var(da, g["c25"].to_numpy(float), 30.0),
        }
    daily = pd.DataFrame.from_dict(iv_rows, orient="index").sort_index()
    daily["spot"] = spot_s.reindex(daily.index)
    daily["skew25"] = (daily["p25"] - daily["c25"]) / daily["iv30"]
    daily["term_ratio"] = daily["iv7"] / daily["iv30"]
    del iv_tbl
    gc.collect()

    # Finalize PCR30
    if has_vol and vol_chunks:
        vall = pd.concat(vol_chunks, ignore_index=True)
        vg = vall.groupby(["date", "tp"])["volume"].sum().unstack(fill_value=0.0)
        pv = vg["p"] if "p" in vg.columns else pd.Series(0.0, index=vg.index)
        cv = vg["c"] if "c" in vg.columns else pd.Series(0.0, index=vg.index)
        daily["pcr30"] = (pv / cv.replace(0.0, np.nan)).replace([np.inf, -np.inf], np.nan).reindex(daily.index)
        del vol_chunks, vall
    else:
        daily["pcr30"] = np.nan

    # Finalize GEX local +-2%
    if has_oi and gex_chunks:
        gex_parts = []
        for gsub in gex_chunks:
            gsub["S"] = gsub["date"].map(spot_s)
            gsub = gsub.dropna(subset=["S"])
            gsub = gsub[(gsub["S"] > 0) & ((gsub["strike"].astype(np.float64) / gsub["S"] - 1.0).abs() <= 0.02)]
            if not len(gsub):
                continue
            if has_gamma and gsub["gamma"].notna().mean() > 0.5:
                gam = gsub["gamma"].fillna(0.0).to_numpy(np.float64)
                gex_method = "parquet_gamma"
            elif has_iv:
                gam = bs_gamma(
                    gsub["S"].to_numpy(np.float64),
                    gsub["strike"].to_numpy(np.float64),
                    np.maximum(gsub["dte"].to_numpy(np.float64), 0.5) / 365.0,
                    gsub["implied_volatility"].fillna(0.0).to_numpy(np.float64),
                )
                if gex_method == "unavailable":
                    gex_method = "bs_gamma_from_iv"
            else:
                gam = np.zeros(len(gsub), dtype=np.float64)
                gex_method = "no_gamma_no_iv"
            sign = np.where(gsub["tp"].to_numpy() == "c", 1.0, -1.0)
            oi = gsub["open_interest"].to_numpy(np.float64)
            S_arr = gsub["S"].to_numpy(np.float64)
            gsub["gex_c"] = sign * gam * oi * 100.0 * (S_arr ** 2) * 0.01
            gex_parts.append(gsub.groupby("date")["gex_c"].sum())
        del gex_chunks
        if gex_parts:
            daily["gex_local"] = pd.concat(gex_parts).groupby(level=0).sum().reindex(daily.index)
        else:
            daily["gex_local"] = np.nan
        gc.collect()
    else:
        daily["gex_local"] = np.nan

    # Store integer YYYYMMDD index
    daily["ymd"] = (daily.index.year * 10000 + daily.index.month * 100 + daily.index.day).astype(np.int32)
    daily = daily[daily["ymd"] < HOLDOUT_FIRST_YMD].sort_index()
    # Strictly causal 252d rolling ranks (at date D-1 using data <= D-1)
    for col in ("skew25", "pcr30", "iv30"):
        daily[f"{col}_p252"] = daily[col].rolling(252, min_periods=120).rank(pct=True)

    meta = {
        "sym": sym,
        "schema": names,
        "rows": int(len(daily)),
        "min_date": str(daily.index.min().date()) if len(daily) else None,
        "max_date": str(daily.index.max().date()) if len(daily) else None,
        "has_oi": has_oi,
        "has_vol": has_vol,
        "has_gamma": has_gamma,
        "gex_method": gex_method,
        "skew25_nn": int(daily["skew25"].notna().sum()),
        "pcr30_nn": int(daily["pcr30"].notna().sum()),
        "gex_nn": int(daily["gex_local"].notna().sum()),
        "gex_neg_pct": round(float((daily["gex_local"].dropna() < 0).mean() * 100.0), 2) if daily["gex_local"].notna().any() else None,
    }
    print(f"  [{sym}] META: {meta}", flush=True)
    gc.collect()
    return daily, meta


def load_rty_sessions() -> pd.DataFrame:
    fp = dl_kaggle(FUT_SLUG, "RTY_M1_nonadj_utc.parquet")
    df = pd.read_parquet(fp)
    cols = {c.lower(): c for c in df.columns}
    tcol = next((cols[k] for k in ("time_utc_ns", "ts_utc_ns", "time_utc", "datetime", "timestamp", "time") if k in cols), None)
    idx = pd.DatetimeIndex(pd.to_datetime(df[tcol], unit="ns" if (tcol and "ns" in tcol) else None, utc=True)) if tcol else pd.DatetimeIndex(df.index)
    idx = idx.tz_localize("UTC") if idx.tz is None else idx.tz_convert("UTC")
    ok = idx < HOLDOUT_UTC
    df, idx = df.loc[ok], idx[ok]
    ny = idx.tz_convert("America/New_York")

    w = pd.DataFrame({
        "o": df[cols["open"]].to_numpy(np.float64),
        "h": df[cols["high"]].to_numpy(np.float64),
        "l": df[cols["low"]].to_numpy(np.float64),
        "c": df[cols["close"]].to_numpy(np.float64),
        "mins": (ny.hour * 60 + ny.minute).to_numpy(np.int32),
        "dow": ny.dayofweek.to_numpy(np.int32),
    }, index=ny)
    # CME trading session date: shift +6h so >=18:00 NY maps to next calendar day
    ses_dt = (ny + pd.Timedelta(hours=6)).normalize().tz_localize(None)
    w["ses_dt"] = ses_dt
    w["ses_ymd"] = (ses_dt.year * 10000 + ses_dt.month * 100 + ses_dt.day).astype(np.int32)
    w = w[(w["dow"] < 5) | ((w["dow"] == 6) & (w["mins"] >= 1080))]  # Sun >= 18:00 belongs to Mon
    w = w[(w["o"] > 0) & (w["c"] > 0) & (w["ses_ymd"] < HOLDOUT_FIRST_YMD)]
    # Fix weekend Sunday -> Monday session date (Sunday +6h is Monday already!)
    w = w[w["ses_dt"].dt.dayofweek < 5]

    # RTH: 09:30 (570) .. 15:55 (955)
    rth_all = w[(w["mins"] >= 570) & (w["mins"] <= 955)]
    rth_g = rth_all.groupby("ses_dt").agg(
        rth_o=("o", "first"), rth_h=("h", "max"), rth_l=("l", "min"), rth_c=("c", "last"), rth_n=("c", "size")
    )
    # RTH entry 09:32 (572) .. 15:55 (955)
    rth_e = w[(w["mins"] >= 572) & (w["mins"] <= 955)]
    rth_eg = rth_e.groupby("ses_dt").agg(rth_e_o=("o", "first"), rth_e_c=("c", "last"))

    # NOC: 18:05 (1085) .. 09:25 (565)
    noc = w[(w["mins"] >= 1085) | (w["mins"] <= 565)].sort_index()
    noc_g = noc.groupby("ses_dt").agg(noc_o=("o", "first"), noc_c=("c", "last"), noc_n=("c", "size"))

    ses = rth_g.join(rth_eg, how="inner").join(noc_g, how="inner")
    ses = ses[(ses["rth_n"] >= 120) & (ses["noc_n"] >= 60)].sort_index()
    ses["ymd"] = (ses.index.year * 10000 + ses.index.month * 100 + ses.index.day).astype(np.int32)
    ses = ses[ses["ymd"] < HOLDOUT_FIRST_YMD]

    # Window points & USD (M2K $5/pt)
    ses["pts_noc"] = ses["noc_c"] - ses["noc_o"]
    ses["pts_rth"] = ses["rth_e_c"] - ses["rth_e_o"]
    ses["pts_ses"] = ses["rth_e_c"] - ses["noc_o"]   # 18:05 -> 15:55 flat before 16:40

    # Causal previous-day metrics (strictly D-1)
    rth_rng = ses["rth_h"] - ses["rth_l"]
    ses["ibs_prev"] = ((ses["rth_c"] - ses["rth_l"]) / rth_rng.replace(0.0, np.nan)).shift(1)
    ses["ret_pts_prev"] = (ses["rth_c"] - ses["rth_o"]).shift(1)
    ses["atr20_prev"] = rth_rng.rolling(20, min_periods=15).mean().shift(1)
    ses["prev_dt"] = pd.Series(ses.index, index=ses.index).shift(1)
    ses["prev_ymd"] = ses["ymd"].shift(1)

    print(f"  [RTY] sessions={len(ses)} ({ses.index.min().date()}..{ses.index.max().date()})", flush=True)
    return ses


def _welch(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    diff = float(x.mean() - y.mean())
    vx = float(x.var(ddof=1)) / len(x) if len(x) > 1 else 0.0
    vy = float(y.var(ddof=1)) / len(y) if len(y) > 1 else 0.0
    se = math.sqrt(vx + vy)
    return diff, (diff / se if se > 0 else 0.0)


def eval_cell(
    df: pd.DataFrame,
    mask: pd.Series,
    pts_col: str,
    name: str,
    bloque: str,
    ventana: str,
    req_gross_usd: float,
    panico_m: pd.Series,
    ibs10_m: pd.Series,
    spy_sk_m: pd.Series,
) -> dict[str, Any]:
    sub = df.loc[mask].dropna(subset=[pts_col, "atr20_prev"])
    ctrl_sub = df.dropna(subset=[pts_col, "atr20_prev"])
    n = len(sub)
    if n < 10:
        return {"celda": name, "bloque": bloque, "ventana": ventana, "n": int(n), "note": "n<10"}

    pts = sub[pts_col].to_numpy(np.float64)
    atr = np.maximum(sub["atr20_prev"].to_numpy(np.float64), 1e-6)
    gross = pts * MULT_M2K
    net1 = gross - COST_1X
    net2 = gross - COST_2X
    net1_r = (pts - COST_1X / MULT_M2K) / atr
    ctrl_gross = ctrl_sub[pts_col].to_numpy(np.float64) * MULT_M2K
    ex_usd, t_ex = _welch(gross, ctrl_gross)

    sd = float(net1.std(ddof=1)) if n > 1 else 0.0
    t_net = float(net1.mean() / (sd / math.sqrt(n))) if (n >= 3 and sd > 0) else 0.0
    ps = float(net1[net1 > 0].sum())
    ns = float(abs(net1[net1 < 0].sum()))
    pf = round(ps / ns if ns > 0 else 99.0, 3)
    ex5 = float(np.sort(net1)[:-5].mean()) if n > 8 else None

    ymds = sub["ymd"].to_numpy(np.int32)
    yrs = ymds // 10000
    mths = (ymds // 100) % 100
    ea = net1[yrs <= 2021]
    la = net1[yrs >= 2022]
    ev = net1[(mths % 2) == 0]
    od = net1[(mths % 2) == 1]

    n_months_desc = max(1, int((df["ymd"] // 100).nunique()))
    ops_mes = n / n_months_desc

    ov_pan = float(panico_m.loc[sub.index].mean() * 100.0) if len(sub) else 0.0
    ov_ibs = float(ibs10_m.loc[sub.index].mean() * 100.0) if len(sub) else 0.0
    ov_spy = float(spy_sk_m.loc[sub.index].mean() * 100.0) if len(sub) else 0.0

    # E0 pass gate
    passes_e0 = bool(
        net2.mean() > 0
        and gross.mean() >= req_gross_usd
        and ex_usd > 0
        and t_ex >= 1.65
        and (len(ea) > 0 and ea.mean() > 0)
        and (len(la) > 0 and la.mean() > 0)
        and (ex5 is not None and ex5 > 0)
    )

    return {
        "celda": name,
        "bloque": bloque,
        "ventana": ventana,
        "n": int(n),
        "ops_mes": round(ops_mes, 2),
        "wr_pct": round(float((net1 > 0).mean() * 100.0), 2),
        "pf": pf,
        "gross_usd": round(float(gross.mean()), 2),
        "req_gross_usd": req_gross_usd,
        "net1x_usd": round(float(net1.mean()), 2),
        "net2x_usd": round(float(net2.mean()), 2),
        "net1x_r": round(float(net1_r.mean()), 4),
        "t_net": round(t_net, 3),
        "ctrl_gross_usd": round(float(ctrl_gross.mean()), 2),
        "ex_usd": round(ex_usd, 2),
        "t_ex": round(t_ex, 3),
        "ex5_usd": round(ex5, 2) if ex5 is not None else None,
        "ea_2017_2021": round(float(ea.mean()), 2) if len(ea) else None,
        "la_2022_2025": round(float(la.mean()), 2) if len(la) else None,
        "ev_m": round(float(ev.mean()), 2) if len(ev) else None,
        "od_m": round(float(od.mean()), 2) if len(od) else None,
        "ov_panico_pct": round(ov_pan, 1),
        "ov_ibs10_pct": round(ov_ibs, 1),
        "ov_spy_sk_pct": round(ov_spy, 1),
        "passes_e0": passes_e0,
    }


def main() -> None:
    t0 = time.time()
    print("=== E0 DESC A5: IWM OPTIONS -> RTY (M2K) ===", flush=True)

    iwm, iwm_meta = build_options_daily("IWM")
    spy, spy_meta = build_options_daily("SPY")
    rty = load_rty_sessions()

    # Load VIX strictly for PANICO overlap diagnostics (VIX > 1.2 * SMA10, causal D-1)
    vdf = pd.read_parquet(dl_kaggle(VOL_SLUG, VOL_FILE))
    vdf.index = pd.DatetimeIndex(pd.to_datetime(vdf.index)).normalize()
    if vdf.index.tz is not None:
        vdf.index = vdf.index.tz_localize(None)
    vdf = vdf.loc[vdf.index < pd.Timestamp("2026-10-01")].sort_index()
    vix = vdf["vix_close"].dropna()
    vix_panico = (vix > 1.2 * vix.rolling(10, min_periods=10).mean()).astype(bool)

    # Align strictly CAUSAL D-1 options snapshot (< session date, max 5 calendar days gap)
    def attach_prev(src: pd.DataFrame, prefix: str, cols: list[str]) -> pd.DataFrame:
        s_idx = src.index
        out = pd.DataFrame(index=rty.index)
        pos = np.searchsorted(s_idx.to_numpy(), rty.index.to_numpy(), side="left") - 1
        ok = pos >= 0
        pos_c = np.maximum(pos, 0)
        matched_dt = s_idx.to_numpy()[pos_c]
        gap_days = (rty.index.to_numpy() - matched_dt) / np.timedelta64(1, "D")
        ok = ok & (gap_days >= 1.0) & (gap_days <= 5.0)
        for col in cols:
            vals = src[col].to_numpy(np.float64)[pos_c]
            out[f"{prefix}_{col}"] = np.where(ok, vals, np.nan)
        out[f"{prefix}_snap_dt"] = np.where(ok, matched_dt, np.datetime64("NaT"))
        return out

    iwm_prev = attach_prev(iwm, "iwm", ["iv7", "iv30", "skew25", "skew25_p252", "term_ratio", "pcr30", "pcr30_p252", "gex_local", "spot"])
    spy_prev = attach_prev(spy, "spy", ["iv30", "skew25_p252", "gex_local"])

    df = rty.join(iwm_prev).join(spy_prev)
    # Causal VIX panico aligned strictly < session date
    vp_pos = np.searchsorted(vix_panico.index.to_numpy(), df.index.to_numpy(), side="left") - 1
    vp_ok = vp_pos >= 0
    df["vix_panico_prev"] = np.where(vp_ok, vix_panico.to_numpy(bool)[np.maximum(vp_pos, 0)], False)

    # Strictly causal IWM/SPY IV ratio and its 252d rolling percentile computed on options calendar (D-1)
    iv_ratio_cal = (iwm["iv30"] / spy["iv30"].reindex(iwm.index)).dropna()
    iv_ratio_p252_cal = iv_ratio_cal.rolling(252, min_periods=120).rank(pct=True)
    rat_pos = np.searchsorted(iv_ratio_p252_cal.index.to_numpy(), df.index.to_numpy(), side="left") - 1
    rat_ok = (rat_pos >= 0) & ((df.index.to_numpy() - iv_ratio_p252_cal.index.to_numpy()[np.maximum(rat_pos, 0)]) / np.timedelta64(1, "D") <= 5.0)
    df["iv_ratio_p252"] = np.where(rat_ok, iv_ratio_p252_cal.to_numpy(np.float64)[np.maximum(rat_pos, 0)], np.nan)

    # STRICTLY FILTER TO DESC A5 ONLY (< 2026-10-01, ZERO REP, ZERO HOLDOUT)
    is_desc = df["ymd"].map(is_desc_ymd).to_numpy(bool)
    df_desc = df.loc[is_desc].copy()
    assert int(df_desc["ymd"].max()) < HOLDOUT_FIRST_YMD
    # Verify NO non-DESC day leaked in
    for y in df_desc["ymd"].unique():
        assert a5_meses(int(y) // 10000)[(int(y) // 100) % 100] == "DESC"

    # Drop any rows without IWM options snapshot (starts 2017-07 for RTY)
    df_desc = df_desc.dropna(subset=["iwm_iv30"])
    print(f"  [ALIGNED DESC] n_sessions={len(df_desc)} ({df_desc.index.min().date()}..{df_desc.index.max().date()}), months={(df_desc['ymd']//100).nunique()}", flush=True)

    # Diagnostic sanity check: correlation of IWM vs SPY skew25/gex_local
    corr_skew = float(df_desc[["iwm_skew25_p252", "spy_skew25_p252"]].corr().iloc[0, 1])
    corr_gex = float(df_desc[["iwm_gex_local", "spy_gex_local"]].dropna().corr().iloc[0, 1]) if df_desc[["iwm_gex_local", "spy_gex_local"]].dropna().shape[0] > 20 else None
    print(f"  [CORR] iwm_vs_spy skew25_p252={corr_skew:.3f} | gex_local={corr_gex}", flush=True)

    # Overlap masks
    panico_m = df_desc["vix_panico_prev"].astype(bool)
    ibs10_m = (df_desc["ibs_prev"] < 0.10).fillna(False)
    spy_sk_m = (df_desc["spy_skew25_p252"] >= 0.80).fillna(False)
    gex_neg = (df_desc["iwm_gex_local"] < 0.0).fillna(False)
    gex_pos = (df_desc["iwm_gex_local"] >= 0.0).fillna(False)
    caida_05 = (df_desc["ret_pts_prev"] < -0.5 * df_desc["atr20_prev"]).fillna(False)

    # Frozen E0 cells
    specs = [
        # Block 1: Standalone IWM options sensors on RTY (NOC 18:05-09:25 and RTH 09:32-15:55)
        ("IWM_SKEW25_P80_NOC", "B1_STANDALONE", "NOC", "pts_noc", 15.5, (df_desc["iwm_skew25_p252"] >= 0.80).fillna(False)),
        ("IWM_SKEW25_P80_RTH", "B1_STANDALONE", "RTH", "pts_rth", 17.6, (df_desc["iwm_skew25_p252"] >= 0.80).fillna(False)),
        ("IWM_SKEW25_ONLY_NOC", "B1_STANDALONE", "NOC", "pts_noc", 15.5, ((df_desc["iwm_skew25_p252"] >= 0.80) & ~spy_sk_m).fillna(False)),
        ("IWM_SKEW25_ONLY_RTH", "B1_STANDALONE", "RTH", "pts_rth", 17.6, ((df_desc["iwm_skew25_p252"] >= 0.80) & ~spy_sk_m).fillna(False)),
        ("IWM_PCR30_P80_NOC", "B1_STANDALONE", "NOC", "pts_noc", 15.5, (df_desc["iwm_pcr30_p252"] >= 0.80).fillna(False)),
        ("IWM_PCR30_P80_RTH", "B1_STANDALONE", "RTH", "pts_rth", 17.6, (df_desc["iwm_pcr30_p252"] >= 0.80).fillna(False)),
        ("IWM_SPY_IV_RATIO_P80_NOC", "B1_STANDALONE", "NOC", "pts_noc", 15.5, (df_desc["iv_ratio_p252"] >= 0.80).fillna(False)),
        ("IWM_SPY_IV_RATIO_P80_RTH", "B1_STANDALONE", "RTH", "pts_rth", 17.6, (df_desc["iv_ratio_p252"] >= 0.80).fillna(False)),
        ("IWM_TERM_INV_NOC", "B1_STANDALONE", "NOC", "pts_noc", 15.5, (df_desc["iwm_term_ratio"] >= 1.05).fillna(False)),
        ("IWM_TERM_INV_RTH", "B1_STANDALONE", "RTH", "pts_rth", 17.6, (df_desc["iwm_term_ratio"] >= 1.05).fillna(False)),
        # Block 2: IWM GEX local +-2% conditioning reversion in RTY (RTH & SES 18:05-15:55)
        ("IBS10_ALL_RTH", "B2_GEX_REGIME", "RTH", "pts_rth", 17.6, ibs10_m),
        ("IBS10_GEX_NEG_RTH", "B2_GEX_REGIME", "RTH", "pts_rth", 17.6, ibs10_m & gex_neg),
        ("IBS10_GEX_POS_RTH", "B2_GEX_REGIME", "RTH", "pts_rth", 17.6, ibs10_m & gex_pos),
        ("IBS10_ALL_SES", "B2_GEX_REGIME", "SES", "pts_ses", 15.5, ibs10_m),
        ("IBS10_GEX_NEG_SES", "B2_GEX_REGIME", "SES", "pts_ses", 15.5, ibs10_m & gex_neg),
        ("IBS10_GEX_POS_SES", "B2_GEX_REGIME", "SES", "pts_ses", 15.5, ibs10_m & gex_pos),
        ("CAIDA05_GEX_NEG_RTH", "B2_GEX_REGIME", "RTH", "pts_rth", 17.6, caida_05 & gex_neg),
        ("CAIDA05_GEX_POS_RTH", "B2_GEX_REGIME", "RTH", "pts_rth", 17.6, caida_05 & gex_pos),
        ("CAIDA05_GEX_NEG_SES", "B2_GEX_REGIME", "SES", "pts_ses", 15.5, caida_05 & gex_neg),
        ("CAIDA05_GEX_POS_SES", "B2_GEX_REGIME", "SES", "pts_ses", 15.5, caida_05 & gex_pos),
    ]

    results = []
    print("\n=== RESULTS (STRICTLY DESC A5, M2K $5/pt, RT=$2.88 / 2x=$5.76) ===", flush=True)
    for name, blk, vent, pcol, req_g, m in specs:
        r = eval_cell(df_desc, m, pcol, name, blk, vent, req_g, panico_m, ibs10_m, spy_sk_m)
        results.append(r)
        if "note" in r:
            print(f"  {name:26s} | n={r['n']} ({r['note']})", flush=True)
        else:
            flag = " [PASS_E0]" if r["passes_e0"] else ""
            print(
                f"  {name:26s} | n={r['n']:3d} ({r['ops_mes']:4.1f}/m) WR={r['wr_pct']:5.1f}% PF={r['pf']:4.2f} "
                f"gr={r['gross_usd']:+6.2f} n1={r['net1x_usd']:+6.2f} n2={r['net2x_usd']:+6.2f} "
                f"ctrl={r['ctrl_gross_usd']:+5.2f} EX={r['ex_usd']:+6.2f} t_ex={r['t_ex']:+5.2f} "
                f"ex5={r['ex5_usd']} ea/la={r['ea_2017_2021']}/{r['la_2022_2025']} "
                f"ov(P/I/S)={r['ov_panico_pct']:.0f}/{r['ov_ibs10_pct']:.0f}/{r['ov_spy_sk_pct']:.0f}%{flag}",
                flush=True,
            )

    # Extra contrast: Welch difference GEX_NEG vs GEX_POS inside IBS10 and CAIDA05
    contrasts = {}
    for label, base_m, pcol in (
        ("IBS10_RTH_GEX_NEG_vs_POS", ibs10_m, "pts_rth"),
        ("IBS10_SES_GEX_NEG_vs_POS", ibs10_m, "pts_ses"),
        ("CAIDA05_RTH_GEX_NEG_vs_POS", caida_05, "pts_rth"),
        ("CAIDA05_SES_GEX_NEG_vs_POS", caida_05, "pts_ses"),
    ):
        a = df_desc.loc[base_m & gex_neg, pcol].dropna().to_numpy(np.float64) * MULT_M2K
        b = df_desc.loc[base_m & gex_pos, pcol].dropna().to_numpy(np.float64) * MULT_M2K
        if len(a) >= 10 and len(b) >= 10:
            diff, tval = _welch(a, b)
            contrasts[label] = {"n_neg": len(a), "mean_neg": round(float(a.mean()), 2), "n_pos": len(b), "mean_pos": round(float(b.mean()), 2), "diff_usd": round(diff, 2), "t_welch": round(tval, 3)}
            print(f"  [CONTRAST] {label:28s}: neg={a.mean():+.2f}(n={len(a)}) vs pos={b.mean():+.2f}(n={len(b)}) diff={diff:+.2f} t={tval:+.2f}", flush=True)

    # Unconditional baselines
    baselines = {
        "NOC_uncond_gross_usd": round(float(df_desc["pts_noc"].mean() * MULT_M2K), 2),
        "RTH_uncond_gross_usd": round(float(df_desc["pts_rth"].mean() * MULT_M2K), 2),
        "SES_uncond_gross_usd": round(float(df_desc["pts_ses"].mean() * MULT_M2K), 2),
        "gex_neg_share_pct": round(float(gex_neg.mean() * 100.0), 2),
        "corr_iwm_spy_skew25_p252": round(corr_skew, 3),
        "corr_iwm_spy_gex_local": round(corr_gex, 3) if corr_gex is not None else None,
    }

    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "particion": "SOLO DESC A5 (< 2026-09-30T22:00:00Z); CERO REP / HOLDOUT / HOLDOUT_SELLADO",
        "elapsed_s": round(time.time() - t0, 1),
        "aligned_desc_sessions": int(len(df_desc)),
        "aligned_desc_range": [str(df_desc.index.min().date()), str(df_desc.index.max().date())],
        "iwm_meta": iwm_meta,
        "spy_meta": spy_meta,
        "baselines": baselines,
        "cells": results,
        "contrasts_gex": contrasts,
        "n_pass_e0": int(sum(1 for r in results if r.get("passes_e0"))),
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nWROTE {OUT_JSON} ({OUT_JSON.stat().st_size:,} B) in {payload['elapsed_s']}s | n_pass_e0={payload['n_pass_e0']}/{len(results)}", flush=True)


if __name__ == "__main__":
    main()
