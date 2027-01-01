#!/usr/bin/env python3
"""Colab CPU — E0 Stage 2 (SOLO DESC A5): Meseta p75/p80/p85 y transferencia fuera de activo de PCR30 en RTH.

Pares: IWM_PCR30 -> RTY (M2K), SPY_PCR30 -> ES (MES), QQQ_PCR30 -> NQ (MNQ).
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

OUT_JSON = Path("/content/e0_pcr30_meseta_desc.json")
DATA_DIR = Path("/content/e0_pcr30_data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

HOLDOUT_UTC = pd.Timestamp("2026-09-30T22:00:00Z")
HOLDOUT_FIRST_YMD = 20261001
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

FUT_SLUG = "nicolasbuttaro/edgelab-nt8-m1-v2-20261222"
GH_BASE = "https://github.com/lambdaclass/options_backtester/releases/download/data-v1"

SPECS = [
    ("IWM", "RTY", "RTY_M1_nonadj_utc.parquet", 5.0, 2.88, 5.76),
    ("SPY", "ES", "ES_M1_nonadj_utc.parquet", 5.0, 5.78, 11.56),
    ("QQQ", "NQ", "NQ_M1_nonadj_utc.parquet", 2.0, 3.96, 7.92),
]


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


def build_pcr30_series(sym: str) -> pd.DataFrame:
    fp = dl_gh_options(sym)
    pf = pq.ParquetFile(fp)
    cols_lower = {c.lower(): c for c in pf.schema.names}
    read_cols = [cols_lower[c] for c in ("date", "expiration", "type", "volume")]
    chunks = []
    for rg in range(pf.metadata.num_row_groups):
        t = pf.read_row_group(rg, columns=read_cols).to_pandas()
        t.columns = [c.lower() for c in t.columns]
        t["date"] = pd.to_datetime(t["date"]).dt.normalize()
        t["expiration"] = pd.to_datetime(t["expiration"]).dt.normalize()
        dte = (t["expiration"] - t["date"]).dt.days
        t = t[(t["date"] < pd.Timestamp("2026-10-01")) & (dte.between(1, 30))]
        if not len(t):
            continue
        t["tp"] = t["type"].astype(str).str.lower().str[0]
        t["volume"] = pd.to_numeric(t["volume"], errors="coerce").fillna(0.0)
        chunks.append(t.groupby(["date", "tp"], as_index=False)["volume"].sum())
    vall = pd.concat(chunks, ignore_index=True)
    del chunks
    vg = vall.groupby(["date", "tp"])["volume"].sum().unstack(fill_value=0.0).sort_index()
    pv = vg["p"] if "p" in vg.columns else pd.Series(0.0, index=vg.index)
    cv = vg["c"] if "c" in vg.columns else pd.Series(0.0, index=vg.index)
    pcr = (pv / cv.replace(0.0, np.nan)).replace([np.inf, -np.inf], np.nan)
    out = pd.DataFrame({"pcr30": pcr})
    out["pcr30_p252"] = out["pcr30"].rolling(252, min_periods=120).rank(pct=True)
    out = out.loc[out.index < pd.Timestamp("2026-10-01")]
    print(f"  [{sym}] PCR30: {len(out)}d ({out.index.min().date()}..{out.index.max().date()}), nn_p252={int(out['pcr30_p252'].notna().sum())}", flush=True)
    gc.collect()
    return out


def load_fut_sessions(fname: str) -> pd.DataFrame:
    fp = dl_kaggle(FUT_SLUG, fname)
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
        "c": df[cols["close"]].to_numpy(np.float64),
        "mins": (ny.hour * 60 + ny.minute).to_numpy(np.int32),
        "dow": ny.dayofweek.to_numpy(np.int32),
    }, index=ny)
    ses_dt = (ny + pd.Timedelta(hours=6)).normalize().tz_localize(None)
    w["ses_dt"] = ses_dt
    w = w[(w["dow"] < 5) | ((w["dow"] == 6) & (w["mins"] >= 1080))]
    w = w[(w["o"] > 0) & (w["c"] > 0) & (w["ses_dt"].dt.dayofweek < 5) & (w["ses_dt"] < pd.Timestamp("2026-10-01"))]

    rth_e = w[(w["mins"] >= 572) & (w["mins"] <= 955)]
    rth_g = rth_e.groupby("ses_dt").agg(rth_o=("o", "first"), rth_c=("c", "last"), rth_n=("c", "size"))
    noc = w[(w["mins"] >= 1085) | (w["mins"] <= 565)].sort_index()
    noc_g = noc.groupby("ses_dt").agg(noc_o=("o", "first"), noc_c=("c", "last"), noc_n=("c", "size"))
    ses = rth_g.join(noc_g, how="inner")
    ses = ses[(ses["rth_n"] >= 120) & (ses["noc_n"] >= 60)].sort_index()
    ses["ymd"] = (ses.index.year * 10000 + ses.index.month * 100 + ses.index.day).astype(np.int32)
    ses["pts_rth"] = ses["rth_c"] - ses["rth_o"]
    ses["pts_noc"] = ses["noc_c"] - ses["noc_o"]
    print(f"  [FUT] {fname}: {len(ses)}d ({ses.index.min().date()}..{ses.index.max().date()})", flush=True)
    del df, w
    gc.collect()
    return ses


def _welch(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    diff = float(x.mean() - y.mean())
    vx = float(x.var(ddof=1)) / len(x) if len(x) > 1 else 0.0
    vy = float(y.var(ddof=1)) / len(y) if len(y) > 1 else 0.0
    se = math.sqrt(vx + vy)
    return diff, (diff / se if se > 0 else 0.0)


def summarize(sub: pd.DataFrame, ctrl_df: pd.DataFrame, pts_col: str, mult: float, c1: float, c2: float, label: str, extra_out: list[dict[str, Any]] | None = None, fut_name: str = "") -> dict[str, Any]:
    n = len(sub)
    if n < 10:
        return {"celda": label, "n": int(n), "note": "n<10"}
    gross = sub[pts_col].to_numpy(np.float64) * mult
    net1 = gross - c1
    net2 = gross - c2
    ctrl = ctrl_df[pts_col].to_numpy(np.float64) * mult
    ex_usd, t_ex = _welch(gross, ctrl)
    sd = float(net1.std(ddof=1)) if n > 1 else 0.0
    t_net = float(net1.mean() / (sd / math.sqrt(n))) if (n >= 3 and sd > 0) else 0.0
    ps, ns = float(net1[net1 > 0].sum()), float(abs(net1[net1 < 0].sum()))
    pf = round(ps / ns if ns > 0 else 99.0, 3)
    ex5 = float(np.sort(net1)[:-5].mean()) if n > 8 else None
    ymds = sub["ymd"].to_numpy(np.int32)
    yrs = ymds // 10000
    mths = (ymds // 100) % 100
    ea = net1[yrs <= 2021]
    la = net1[yrs >= 2022]
    ev = net1[(mths % 2) == 0]
    od = net1[(mths % 2) == 1]
    n_m = max(1, int((ctrl_df["ymd"] // 100).nunique()))

    if extra_out is not None:
        for ymd, g_val, n1_val, n2_val, c_val in zip(ymds, gross, net1, net2, ctrl_mean := np.full(n, ctrl.mean())):
            extra_out.append({"fut": fut_name, "ymd": int(ymd), "gross": float(g_val), "net1": float(n1_val), "net2": float(n2_val), "ctrl": float(c_val)})

    return {
        "celda": label,
        "n": int(n),
        "ops_mes": round(n / n_m, 2),
        "wr_pct": round(float((net1 > 0).mean() * 100.0), 2),
        "pf": pf,
        "gross_usd": round(float(gross.mean()), 2),
        "net1x_usd": round(float(net1.mean()), 2),
        "net2x_usd": round(float(net2.mean()), 2),
        "t_net": round(t_net, 3),
        "ctrl_gross_usd": round(float(ctrl.mean()), 2),
        "ex_usd": round(ex_usd, 2),
        "t_ex": round(t_ex, 3),
        "ex5_usd": round(ex5, 2) if ex5 is not None else None,
        "ea_le2021": round(float(ea.mean()), 2) if len(ea) else None,
        "la_ge2022": round(float(la.mean()), 2) if len(la) else None,
        "ev_m": round(float(ev.mean()), 2) if len(ev) else None,
        "od_m": round(float(od.mean()), 2) if len(od) else None,
    }


def summarize_basket(rows: list[dict[str, Any]], label: str) -> dict[str, Any]:
    if not rows:
        return {"celda": label, "n": 0}
    df = pd.DataFrame(rows)
    # Cluster by entry date so correlated index days don't inflate N
    g = df.groupby("ymd")[["gross", "net1", "net2", "ctrl"]].mean()
    ex_d = g["gross"] - g["ctrl"]
    n_d = len(g)
    sd_ex = float(ex_d.std(ddof=1)) if n_d > 1 else 0.0
    t_ex_d = float(ex_d.mean() / (sd_ex / math.sqrt(n_d))) if (n_d >= 3 and sd_ex > 0) else 0.0
    sd_n1 = float(g["net1"].std(ddof=1)) if n_d > 1 else 0.0
    t_n1_d = float(g["net1"].mean() / (sd_n1 / math.sqrt(n_d))) if (n_d >= 3 and sd_n1 > 0) else 0.0
    yrs = g.index.to_numpy(np.int32) // 10000
    n1 = g["net1"].to_numpy(np.float64)
    ea = n1[yrs <= 2021]
    la = n1[yrs >= 2022]
    ps, ns = float(n1[n1 > 0].sum()), float(abs(n1[n1 < 0].sum()))
    return {
        "celda": label,
        "n_ops": int(len(df)),
        "n_days": int(n_d),
        "wr_day_pct": round(float((n1 > 0).mean() * 100.0), 2),
        "pf_day": round(ps / ns if ns > 0 else 99.0, 3),
        "gross_usd": round(float(g["gross"].mean()), 2),
        "net1x_usd": round(float(g["net1"].mean()), 2),
        "net2x_usd": round(float(g["net2"].mean()), 2),
        "t_net_day": round(t_n1_d, 3),
        "ctrl_usd": round(float(g["ctrl"].mean()), 2),
        "ex_usd": round(float(ex_d.mean()), 2),
        "t_ex_day": round(t_ex_d, 3),
        "ea_le2021": round(float(ea.mean()), 2) if len(ea) else None,
        "la_ge2022": round(float(la.mean()), 2) if len(la) else None,
    }


def main() -> None:
    t0 = time.time()
    print("=== E0 STAGE 2 (DESC A5): PCR30 PLATEAU p75/p80/p85 & TRANSFER (IWM/SPY/QQQ) ===", flush=True)

    pcr_map: dict[str, pd.DataFrame] = {}
    aligned_map: dict[str, pd.DataFrame] = {}
    for opt_sym, fut_sym, fname, mult, c1, c2 in SPECS:
        pcr_df = build_pcr30_series(opt_sym)
        pcr_map[opt_sym] = pcr_df
        fut_df = load_fut_sessions(fname)
        # Strictly causal D-1 snapshot (< session date, 1..5 calendar days)
        s_idx = pcr_df.index.to_numpy()
        pos = np.searchsorted(s_idx, fut_df.index.to_numpy(), side="left") - 1
        pos_c = np.maximum(pos, 0)
        gap = (fut_df.index.to_numpy() - s_idx[pos_c]) / np.timedelta64(1, "D")
        ok = (pos >= 0) & (gap >= 1.0) & (gap <= 5.0)
        df = fut_df.copy()
        df["pcr30"] = np.where(ok, pcr_df["pcr30"].to_numpy(np.float64)[pos_c], np.nan)
        df["pcr30_p252"] = np.where(ok, pcr_df["pcr30_p252"].to_numpy(np.float64)[pos_c], np.nan)
        # STRICTLY DESC A5 ONLY (< 2026-10-01)
        is_d = df["ymd"].map(is_desc_ymd).to_numpy(bool)
        df = df.loc[is_d].dropna(subset=["pcr30_p252"]).copy()
        assert int(df["ymd"].max()) < HOLDOUT_FIRST_YMD
        for y in df["ymd"].unique():
            assert a5_meses(int(y) // 10000)[(int(y) // 100) % 100] == "DESC"
        aligned_map[fut_sym] = df
        print(f"  [ALIGNED DESC] {opt_sym}->{fut_sym}: {len(df)}d ({df.index.min().date()}..{df.index.max().date()})", flush=True)

    # Daily correlation of PCR30 percentile between IWM, SPY, QQQ
    corr_df = pd.DataFrame({k: v["pcr30_p252"] for k, v in pcr_map.items()}).dropna()
    corr_desc = corr_df.loc[[is_desc_ymd(int(d.strftime("%Y%m%d"))) for d in corr_df.index]]
    corrs = corr_desc.corr().round(3).to_dict()
    print(f"  [PCR30 P252 CORR DESC] {corrs}", flush=True)

    # Evaluate plateau p75/p80/p85 RTH + p80 NOC contrast
    cells = []
    basket_rows: dict[str, list[dict[str, Any]]] = {"p75": [], "p80": [], "p85": []}
    for opt_sym, fut_sym, fname, mult, c1, c2 in SPECS:
        df_full = aligned_map[fut_sym]
        df_17 = df_full.loc[df_full.index >= pd.Timestamp("2017-07-11")]
        print(f"\n--- {opt_sym}_PCR30 -> {fut_sym} ---", flush=True)
        for sample_lbl, df_s in (("FULL", df_full), ("17_25", df_17)):
            if sample_lbl == "17_25" and fut_sym == "RTY":
                continue  # RTY FULL already starts 2017-07-11
            for q_lbl, q_thr in (("p75", 0.75), ("p80", 0.80), ("p85", 0.85)):
                sub = df_s.loc[df_s["pcr30_p252"] >= q_thr]
                use_b = basket_rows[q_lbl] if (sample_lbl == "17_25" or fut_sym == "RTY") else None
                r = summarize(sub, df_s, "pts_rth", mult, c1, c2, f"{opt_sym}_{fut_sym}_{sample_lbl}_RTH_{q_lbl}", use_b, fut_sym)
                cells.append(r)
                print(
                    f"  {r['celda']:28s} | n={r['n']:3d} ({r['ops_mes']:4.1f}/m) WR={r['wr_pct']:5.1f}% PF={r['pf']:4.2f} "
                    f"gr={r['gross_usd']:+6.2f} n1={r['net1x_usd']:+6.2f} n2={r['net2x_usd']:+6.2f} "
                    f"ctrl={r['ctrl_gross_usd']:+5.2f} EX={r['ex_usd']:+6.2f} t_ex={r['t_ex']:+5.2f} "
                    f"ex5={r['ex5_usd']} ea/la={r['ea_le2021']}/{r['la_ge2022']}",
                    flush=True,
                )
            # NOC p80 contrast
            sub_noc = df_s.loc[df_s["pcr30_p252"] >= 0.80]
            rn = summarize(sub_noc, df_s, "pts_noc", mult, c1, c2, f"{opt_sym}_{fut_sym}_{sample_lbl}_NOC_p80")
            cells.append(rn)
            print(
                f"  {rn['celda']:28s} | n={rn['n']:3d} ({rn['ops_mes']:4.1f}/m) WR={rn['wr_pct']:5.1f}% PF={rn['pf']:4.2f} "
                f"gr={rn['gross_usd']:+6.2f} n1={rn['net1x_usd']:+6.2f} n2={rn['net2x_usd']:+6.2f} "
                f"ctrl={rn['ctrl_gross_usd']:+5.2f} EX={rn['ex_usd']:+6.2f} t_ex={rn['t_ex']:+5.2f}",
                flush=True,
            )

    baskets = {}
    print("\n=== 3-INDEX BASKET (RTY+ES+NQ, 2017-2025 DESC, clustered by date) ===", flush=True)
    for q_lbl in ("p75", "p80", "p85"):
        b = summarize_basket(basket_rows[q_lbl], f"BASKET3_17_25_RTH_{q_lbl}")
        baskets[q_lbl] = b
        print(
            f"  {b['celda']:28s} | ops={b['n_ops']:3d} days={b['n_days']:3d} WR_d={b['wr_day_pct']:5.1f}% PF_d={b['pf_day']:4.2f} "
            f"gr={b['gross_usd']:+6.2f} n1={b['net1x_usd']:+6.2f} n2={b['net2x_usd']:+6.2f} "
            f"ctrl={b['ctrl_usd']:+5.2f} EX={b['ex_usd']:+6.2f} t_ex_d={b['t_ex_day']:+5.2f} "
            f"ea/la={b['ea_le2021']}/{b['la_ge2022']}",
            flush=True,
        )

    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "particion": "SOLO DESC A5 (< 2026-09-30T22:00:00Z); CERO REP / HOLDOUT / HOLDOUT_SELLADO",
        "elapsed_s": round(time.time() - t0, 1),
        "pcr30_p252_corr_desc": corrs,
        "cells": cells,
        "baskets_17_25_rth": baskets,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nWROTE {OUT_JSON} ({OUT_JSON.stat().st_size:,} B) in {payload['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
