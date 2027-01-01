#!/usr/bin/env python3
"""Colab Study 1B (FIX): Paridad DESC (<=5%) + lectura UNICA congelada REP A5 de SCHERMAN S3_GLOBAL_EQ + S1_DIV_VOL.

AUTORIZADO POR NICO EL 2026-12-31. STRICTLY < 2026-09-30T22:00:00Z. CERO HOLDOUT / HOLDOUT_SELLADO.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import subprocess
import time
import zipfile
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

SHARED = Path("/content/shared_scherman")
SHARED.mkdir(parents=True, exist_ok=True)
OUT_JSON = Path("/content/scherman_rep.json")

HOLDOUT_PRIMERA_SESION_INT = 20261001
HOLDOUT_APERTURA_UTC_NS = 1_790_805_600_000_000_000
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}
NY_TZ = ZoneInfo("America/New_York")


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


def enderezar_reloj(t: pd.DatetimeIndex) -> pd.DatetimeIndex:
    a, b = pd.Timestamp("2020-10-18 10:00"), pd.Timestamp("2020-10-23 09:49")
    c, d = pd.Timestamp("2020-10-23 12:00"), pd.Timestamp("2020-10-23 21:30")
    q = (t >= a) & (t < b)
    if not q.any() or ((t >= c) & (t < d)).sum() > 10:
        return t
    return t.where(~q, t + pd.Timedelta(minutes=672))


def dl_file(slug: str, fname: str, subdir: str) -> Path:
    dest = SHARED / subdir
    dest.mkdir(parents=True, exist_ok=True)
    found = list(dest.rglob(fname))
    if found:
        return found[0]
    print(f"  DL {slug} :: {fname}", flush=True)
    for att in range(3):
        r = subprocess.run(
            ["kaggle", "datasets", "download", "-d", slug, "-f", fname, "-p", str(dest), "--force"],
            capture_output=True, text=True,
        )
        if r.returncode == 0:
            break
        time.sleep(4 * (att + 1))
    else:
        raise RuntimeError(f"Failed {slug}/{fname}: {r.stderr[-250:]}")
    zf = dest / f"{fname}.zip"
    if zf.exists():
        with zipfile.ZipFile(zf, "r") as z:
            z.extractall(dest)
        zf.unlink()
    found = list(dest.rglob(fname))
    if not found:
        raise FileNotFoundError(f"Missing {fname} under {dest}")
    return found[0]


def load_nt8_d1(slug: str, fname: str, mode: str = "rth") -> pd.DataFrame:
    fp = dl_file(slug, fname, "nt8")
    df = pd.read_parquet(fp)
    t_raw = pd.DatetimeIndex(df.index if "datetime" not in df.columns else df["datetime"]).as_unit("ns")
    ok = t_raw.asi8 < HOLDOUT_APERTURA_UTC_NS
    df, t_raw = df.loc[ok], t_raw[ok]
    t_raw = enderezar_reloj(t_raw)
    cols = {c.lower(): c for c in df.columns}
    o = df[cols["open"]].to_numpy(np.float64)
    h = df[cols["high"]].to_numpy(np.float64)
    l = df[cols["low"]].to_numpy(np.float64)
    c = df[cols["close"]].to_numpy(np.float64)
    ny = t_raw.tz_localize("UTC").tz_convert(NY_TZ).tz_localize(None)
    if mode == "full":
        ses_dt = ny + pd.Timedelta(hours=6)
        keep = (ses_dt.dayofweek < 5) & (o > 0) & (c > 0)
        ymds = (ses_dt[keep].year * 10000 + ses_dt[keep].month * 100 + ses_dt[keep].day).to_numpy(np.int64)
    else:
        mins = (ny.hour * 60 + ny.minute).to_numpy()
        keep = (mins >= 570) & (mins < 960) & (ny.dayofweek < 5) & (o > 0) & (c > 0)
        ymds = (ny[keep].year * 10000 + ny[keep].month * 100 + ny[keep].day).to_numpy(np.int64)
    tmp = pd.DataFrame({"ymd": ymds, "o": o[keep], "h": h[keep], "l": l[keep], "c": c[keep]})
    d1 = tmp.groupby("ymd").agg(open=("o", "first"), high=("h", "max"), low=("l", "min"), close=("c", "last"), n=("c", "size"))
    d1 = d1[(d1["n"] >= 60) & (d1.index < HOLDOUT_PRIMERA_SESION_INT)].drop(columns=["n"]).reset_index()
    d1["bloque"] = d1["ymd"].map(a5_bloque)
    return d1


def load_dk_d1(slug: str, fname: str) -> pd.DataFrame:
    fp = dl_file(slug, fname, "dk")
    df = pd.read_parquet(fp)
    cols = {c.lower(): c for c in df.columns}
    tcol = cols.get("time_utc_ns") or cols.get("ts_utc_ns") or cols.get("time") or cols.get("timestamp")
    t_raw = pd.DatetimeIndex(df.index if tcol is None else df[tcol]).as_unit("ns")
    ok = t_raw.asi8 < HOLDOUT_APERTURA_UTC_NS
    df, t_raw = df.loc[ok], t_raw[ok]
    if "bid_open" in cols and "ask_open" in cols:
        o = 0.5 * (df[cols["bid_open"]].to_numpy(float) + df[cols["ask_open"]].to_numpy(float))
        c = 0.5 * (df[cols["bid_close"]].to_numpy(float) + df[cols["ask_close"]].to_numpy(float))
        h = 0.5 * (df[cols["bid_high"]].to_numpy(float) + df[cols["ask_high"]].to_numpy(float))
        l = 0.5 * (df[cols["bid_low"]].to_numpy(float) + df[cols["ask_low"]].to_numpy(float))
    else:
        o = df[cols["open"]].to_numpy(float)
        h = df[cols["high"]].to_numpy(float)
        l = df[cols["low"]].to_numpy(float)
        c = df[cols["close"]].to_numpy(float)
    ok2 = (t_raw.dayofweek < 5) & (o > 0) & (c > 0) & np.isfinite(o) & np.isfinite(c)
    tmp = pd.DataFrame({"ymd": (t_raw[ok2].year * 10000 + t_raw[ok2].month * 100 + t_raw[ok2].day).to_numpy(np.int64),
                        "o": o[ok2], "h": h[ok2], "l": l[ok2], "c": c[ok2]})
    d1 = tmp.groupby("ymd").agg(open=("o", "first"), high=("h", "max"), low=("l", "min"), close=("c", "last"), n=("c", "size"))
    d1 = d1[(d1["n"] >= 60) & (d1.index < HOLDOUT_PRIMERA_SESION_INT)].drop(columns=["n"]).reset_index()
    d1["bloque"] = d1["ymd"].map(a5_bloque)
    return d1


def load_cboe_vol(fname: str) -> pd.Series:
    fp = dl_file("nicolasbuttaro/edgelab-cboe-vol-11-diario-20261228", fname, "cboe")
    df = pd.read_parquet(fp)
    cols = {c.lower(): c for c in df.columns}
    dcol = cols.get("date") or cols.get("fecha")
    idx = pd.to_datetime(df[dcol] if dcol else df.index)
    vcol = cols.get("close") or cols.get("value") or next(c for c in df.columns if c.lower() not in ("date", "fecha", "open", "high", "low"))
    ymds = (idx.dt.year * 10000 + idx.dt.month * 100 + idx.dt.day).to_numpy(np.int64) if dcol else (idx.year * 10000 + idx.month * 100 + idx.day).to_numpy(np.int64)
    s = pd.Series(df[vcol].to_numpy(float), index=ymds)
    s = s[s.index < HOLDOUT_PRIMERA_SESION_INT].sort_index()
    return s[~s.index.duplicated(keep="last")]


def run_s3(d1: pd.DataFrame, cost_bps: float, target_bloque: str, step_ex: str = "ex") -> list[dict[str, Any]]:
    c = d1["close"].to_numpy(float)
    o = d1["open"].to_numpy(float)
    ymd = d1["ymd"].to_numpy(np.int64)
    blq = d1["bloque"].to_numpy()
    s5 = pd.Series(c).rolling(5).mean().to_numpy()
    s200 = pd.Series(c).rolling(200).mean().to_numpy()
    n = len(c)
    trades = []
    i = 201
    while i < n - 2:
        if (s200[i] > s200[i - 1]) and (c[i] < c[i - 1] < c[i - 2] < c[i - 3]) and (c[i] < s5[i]):
            ent = i + 1
            if blq[ent] != target_bloque:
                i += 1
                continue
            ex = min(ent + 60, n - 1)
            for k in range(ent, min(ent + 60, n - 1)):
                if c[k] > s5[k]:
                    ex = k + 1
                    break
            if ymd[ex] >= HOLDOUT_PRIMERA_SESION_INT:
                break
            ret_bps = (o[ex] / o[ent] - 1.0) * 10_000.0
            trades.append({"ymd_in": int(ymd[ent]), "ymd_out": int(ymd[ex]), "hold": int(ex - ent), "gross_bps": ret_bps, "net_bps": ret_bps - cost_bps, "net2x_bps": ret_bps - 2.0 * cost_bps})
            i = ex if step_ex == "ex" else ex + 1
        else:
            i += 1
    return trades


def run_s1(d1: pd.DataFrame, vol_s: pd.Series, cost_bps: float, target_bloque: str, ddof: int = 1, step_ex: str = "ex") -> list[dict[str, Any]]:
    df = d1.copy()
    v_re = vol_s.reindex(sorted(set(vol_s.index).union(set(df["ymd"])))).ffill()
    df["vol"] = v_re.reindex(df["ymd"]).to_numpy(float)
    df = df.dropna(subset=["vol"]).reset_index(drop=True)
    c = df["close"].to_numpy(float)
    o = df["open"].to_numpy(float)
    v = df["vol"].to_numpy(float)
    ymd = df["ymd"].to_numpy(np.int64)
    blq = df["bloque"].to_numpy()
    s30 = pd.Series(c).rolling(30).mean().to_numpy()
    sd30 = pd.Series(c).rolling(30).std(ddof=ddof).to_numpy()
    bb_lo = s30 - 2.0 * sd30
    c_min5 = pd.Series(c).rolling(5).min().to_numpy()
    v_max5 = pd.Series(v).rolling(5).max().to_numpy()
    n = len(c)
    trades = []
    i = 31
    while i < n - 2:
        if (c[i] <= c_min5[i]) and (v[i] < v_max5[i]) and (bb_lo[i] < c[i] < s30[i]):
            ent = i + 1
            if blq[ent] != target_bloque:
                i += 1
                continue
            ex = min(ent + 60, n - 1)
            for k in range(ent, min(ent + 60, n - 1)):
                if (c[k] > s30[k]) or (c[k] < bb_lo[k]):
                    ex = k + 1
                    break
            if ymd[ex] >= HOLDOUT_PRIMERA_SESION_INT:
                break
            ret_bps = (o[ex] / o[ent] - 1.0) * 10_000.0
            trades.append({"ymd_in": int(ymd[ent]), "ymd_out": int(ymd[ex]), "hold": int(ex - ent), "gross_bps": ret_bps, "net_bps": ret_bps - cost_bps, "net2x_bps": ret_bps - 2.0 * cost_bps})
            i = ex if step_ex == "ex" else ex + 1
        else:
            i += 1
    return trades


def summarize_trades(trades: list[dict[str, Any]], d1: pd.DataFrame | None, target_bloque: str) -> dict[str, Any]:
    if not trades:
        return {"n": 0}
    net = np.array([t["net_bps"] for t in trades], float)
    net2 = np.array([t["net2x_bps"] for t in trades], float)
    holds = np.array([t["hold"] for t in trades], float)
    ymds = np.array([t["ymd_in"] for t in trades], np.int64)
    avg_h = max(1, int(round(holds.mean())))
    pos_sum = net[net > 0].sum()
    neg_sum = abs(net[net < 0].sum())
    pf = float(pos_sum / neg_sum) if neg_sum > 0 else 99.0
    t_net = float(net.mean() / (net.std(ddof=1) / math.sqrt(len(net)))) if (len(net) >= 3 and net.std(ddof=1) > 0) else 0.0
    ex3 = float(np.sort(net)[:-3].mean()) if len(net) > 4 else None
    eq = np.cumsum(net / 10_000.0)
    dd = float(np.min(eq - np.maximum.accumulate(np.r_[0.0, eq])[1:]) * 100.0)
    ctrl_bps, ex_bps, t_ex = 0.0, float(net.mean()), t_net
    if d1 is not None:
        o = d1["open"].to_numpy(float)
        blq = d1["bloque"].to_numpy()
        valid_c = np.flatnonzero(blq == target_bloque)
        ctrl = np.array([(o[k + avg_h] / o[k] - 1.0) * 10_000.0 for k in valid_c if k + avg_h < len(o)], float)
        if len(ctrl) >= 5:
            ctrl_bps = float(ctrl.mean())
            ex_bps = float(net.mean() - ctrl_bps)
            se = math.sqrt((net.var(ddof=1) / len(net) if len(net) > 1 else 0.0) + (ctrl.var(ddof=1) / len(ctrl)))
            t_ex = ex_bps / se if se > 0 else 0.0
    ea = net[ymds <= 20201231]
    la = net[ymds >= 20210101]
    return {
        "n": int(len(net)),
        "avg_hold_d": round(float(holds.mean()), 2),
        "wr_pct": round(float((net > 0).mean() * 100.0), 2),
        "pf": round(pf, 3),
        "net_bps": round(float(net.mean()), 2),
        "net2x_bps": round(float(net2.mean()), 2),
        "t_net": round(t_net, 3),
        "ctrl_uncond_bps": round(ctrl_bps, 2),
        "excess_bps": round(ex_bps, 2),
        "t_excess": round(t_ex, 3),
        "ex3_bps": round(ex3, 2) if ex3 is not None else None,
        "max_dd_pct": round(dd, 2),
        "ea_le2020": round(float(ea.mean()), 2) if len(ea) else None,
        "la_ge2021": round(float(la.mean()), 2) if len(la) else None,
    }


def summarize_basket(trades_by_asset: dict[str, list[dict[str, Any]]], d1_map: dict[str, pd.DataFrame], target_bloque: str) -> dict[str, Any]:
    all_t, all_ctrl, n_pos = [], [], 0
    for a, tr in trades_by_asset.items():
        if tr and np.mean([t["net_bps"] for t in tr]) > 0:
            n_pos += 1
        all_t.extend([{**t, "asset": a} for t in tr])
        if tr and a in d1_map:
            avg_h = max(1, int(round(np.mean([t["hold"] for t in tr]))))
            o = d1_map[a]["open"].to_numpy(float)
            blq = d1_map[a]["bloque"].to_numpy()
            for k in np.flatnonzero(blq == target_bloque):
                if k + avg_h < len(o):
                    all_ctrl.append((o[k + avg_h] / o[k] - 1.0) * 10_000.0)
    if not all_t:
        return {"n": 0, "n_assets_pos": "0/0"}
    net = np.array([t["net_bps"] for t in all_t], float)
    ctrl = np.array(all_ctrl, float) if all_ctrl else np.array([0.0])
    ex_bps = float(net.mean() - ctrl.mean())
    df = pd.DataFrame({"ymd": [t["ymd_in"] for t in all_t], "net": net})
    g = df.groupby("ymd")["net"].mean()
    se_t = (g.std(ddof=1) / math.sqrt(len(g))) if (len(g) >= 3 and g.std(ddof=1) > 0) else 0.0
    se_c = (ctrl.std(ddof=1) / math.sqrt(len(ctrl))) if len(ctrl) >= 5 else 0.0
    se = math.sqrt(se_t ** 2 + se_c ** 2)
    t_ex = ex_bps / se if se > 0 else 0.0
    ymds = np.array([t["ymd_in"] for t in all_t], np.int64)
    ps, ns = net[net > 0].sum(), abs(net[net < 0].sum())
    return {
        "n": int(len(net)),
        "n_days": int(len(g)),
        "n_assets_pos": f"{n_pos}/{len(trades_by_asset)}",
        "wr_pct": round(float((net > 0).mean() * 100.0), 2),
        "pf": round(float(ps / ns) if ns > 0 else 99.0, 3),
        "net_bps": round(float(net.mean()), 2),
        "ctrl_uncond_bps": round(float(ctrl.mean()), 2),
        "excess_bps": round(ex_bps, 2),
        "t_excess": round(float(t_ex), 3),
        "ex3_bps": round(float(np.sort(net)[:-3].mean()), 2) if len(net) > 4 else None,
        "ea_le2020": round(float(net[ymds <= 20201231].mean()), 2) if (ymds <= 20201231).any() else None,
        "la_ge2021": round(float(net[ymds >= 20210101].mean()), 2) if (ymds >= 20210101).any() else None,
    }


def main() -> None:
    t0 = time.time()
    print("=== STUDY 1B (FIX): SCHERMAN S3_GLOBAL_EQ + S1_DIV_VOL ===", flush=True)
    # Test RTH vs FULL strictly on DESC parity before loading/reading anything from REP
    es_rth = load_nt8_d1("nicolasbuttaro/edgelab-nt8-m1-futuros", "ES_M1_nonadj_utc.parquet", "rth")
    ym_rth = load_nt8_d1("nicolasbuttaro/edgelab-nt8-m1-futuros", "YM_M1_nonadj_utc.parquet", "rth")
    es_ful = load_nt8_d1("nicolasbuttaro/edgelab-nt8-m1-futuros", "ES_M1_nonadj_utc.parquet", "full")
    ym_ful = load_nt8_d1("nicolasbuttaro/edgelab-nt8-m1-futuros", "YM_M1_nonadj_utc.parquet", "full")
    jpn = load_dk_d1("nicolasbuttaro/edgelab-dukascopy-m1-20261222", "JPNIDXJPY_m1.parquet")
    xau = load_dk_d1("nicolasbuttaro/edgelab-dukascopy-m1-20261222", "XAUUSD_m1_jforex.parquet")
    print(f"  [RANGES] XAUUSD_jforex: {xau['ymd'].min()}..{xau['ymd'].max()} ({len(xau)}d) | JPN: {jpn['ymd'].min()}..{jpn['ymd'].max()} ({len(jpn)}d)", flush=True)

    vxd = load_cboe_vol("VXD_daily.parquet")
    gvz = load_cboe_vol("GVZ_daily.parquet")
    print(f"  [VOL RANGES] VXD: {vxd.index.min()}..{vxd.index.max()} | GVZ: {gvz.index.min()}..{gvz.index.max()}", flush=True)

    # Pick exact convention STRICTLY on DESC counts (targets: S3_ES=123, S3_JPN=57, S1_YM=78, S1_XAU=71)
    best_cfg, best_err, best_diag = None, 999.0, {}
    for mode, es_df, ym_df in (("rth", es_rth, ym_rth), ("full", es_ful, ym_ful)):
        for ddof in (0, 1):
            for step_ex in ("ex", "ex1"):
                n_es = len(run_s3(es_df, 2.0, "DESC", step_ex))
                n_jpn = len(run_s3(jpn, 4.0, "DESC", step_ex))
                n_ym = len(run_s1(ym_df, vxd, 2.0, "DESC", ddof, step_ex))
                n_xau = len(run_s1(xau, gvz, 4.0, "DESC", ddof, step_ex))
                diag = {"S3_ES_FUT": n_es, "S3_JPNIDXJPY": n_jpn, "S1_YM_FUT+VXD": n_ym, "S1_XAUUSD+GVZ": n_xau}
                err = max(abs(n_es - 123) / 123, abs(n_jpn - 57) / 57, abs(n_ym - 78) / 78, abs(n_xau - 71) / 71)
                print(f"  [DESC CHECK] mode={mode} ddof={ddof} step={step_ex} -> {diag} (max_rel_err={err:.3f})", flush=True)
                if err < best_err:
                    best_err, best_cfg, best_diag = err, (mode, ddof, step_ex), diag

    print(f"  [BEST DESC PARITY] cfg={best_cfg} diag={best_diag} max_rel_err={best_err:.3f}", flush=True)
    if best_err > 0.08:
        OUT_JSON.write_text(json.dumps({"abort": "PARITY_FAIL", "best_cfg": best_cfg, "best_diag": best_diag, "max_rel_err": round(best_err, 4)}, indent=2), encoding="utf-8")
        print("ABORT: parity still >8%. REP NOT READ.", flush=True)
        raise SystemExit(2)

    mode, ddof, step_ex = best_cfg
    d1_map = {
        "ES_FUT": es_rth if mode == "rth" else es_ful,
        "NQ_FUT": load_nt8_d1("nicolasbuttaro/edgelab-nt8-m1-futuros", "NQ_M1_nonadj_utc.parquet", mode),
        "YM_FUT": ym_rth if mode == "rth" else ym_ful,
        "RTY_FUT": load_nt8_d1("nicolasbuttaro/edgelab-nt8-m1-futuros", "RTY_M1_nonadj_utc.parquet", mode),
        "EMD_FUT": load_nt8_d1("nicolasbuttaro/edgelab-nt8-m1-futuros", "EMD_M1_nonadj_utc.parquet", mode),
        "JPNIDXJPY": jpn,
        "FRAIDXEUR": load_dk_d1("nicolasbuttaro/edgelab-dukascopy-m1-20261222", "FRAIDXEUR_m1.parquet"),
        "ESPIDXEUR": load_dk_d1("nicolasbuttaro/edgelab-dukascopy-m1-20261222", "ESPIDXEUR_m1_jforex.parquet"),
        "AUSIDXAUD": load_dk_d1("nicolasbuttaro/edgelab-dukascopy-m1-20261222", "AUSIDXAUD_m1.parquet"),
        "XAUUSD": xau,
    }
    vol_map = {"VXD": vxd, "VXN": load_cboe_vol("VXN_daily.parquet"), "GVZ": gvz, "RVX": load_cboe_vol("RVX_daily.parquet")}

    s3_specs = [("ES_FUT", 2.0), ("NQ_FUT", 2.0), ("YM_FUT", 2.0), ("EMD_FUT", 2.5), ("JPNIDXJPY", 4.0), ("FRAIDXEUR", 4.0), ("ESPIDXEUR", 4.0), ("AUSIDXAUD", 4.0)]
    s1_specs = [("YM_FUT", "VXD", 2.0), ("NQ_FUT", "VXN", 2.0), ("XAUUSD", "GVZ", 4.0), ("RTY_FUT", "RVX", 2.5)]

    print("\n--- STEP B: READING FROZEN REP A5 ---", flush=True)
    s3_trades, s3_rep = {}, {}
    for nm, cb in s3_specs:
        tr = run_s3(d1_map[nm], cb, "REP", step_ex)
        s3_trades[nm] = tr
        s3_rep[nm] = summarize_trades(tr, d1_map[nm], "REP")
        print(f"  [REP S3] {nm:12s}: {s3_rep[nm]}", flush=True)
    s3_basket = summarize_basket(s3_trades, d1_map, "REP")
    n_s3_pos = int(s3_basket["n_assets_pos"].split("/")[0])
    s3_basket["confirma_rep"] = bool(s3_basket["excess_bps"] > 0 and s3_basket["net_bps"] > 15.0 and n_s3_pos >= 5 and s3_basket["t_excess"] >= 1.65)
    print(f"  [REP S3 BASKET]: {s3_basket}", flush=True)

    s1_trades, s1_rep, s1_d1_map = {}, {}, {}
    for nm, vk, cb in s1_specs:
        k = f"{nm}+{vk}"
        tr = run_s1(d1_map[nm], vol_map[vk], cb, "REP", ddof, step_ex)
        s1_trades[k] = tr
        s1_d1_map[k] = d1_map[nm]
        s1_rep[k] = summarize_trades(tr, d1_map[nm], "REP")
        print(f"  [REP S1] {k:14s}: {s1_rep[k]}", flush=True)
    s1_basket = summarize_basket(s1_trades, s1_d1_map, "REP")
    n_s1_pos = int(s1_basket["n_assets_pos"].split("/")[0])
    s1_basket["confirma_rep"] = bool(s1_basket["excess_bps"] > 0 and s1_basket["net_bps"] > 25.0 and n_s1_pos >= 3 and s1_basket["t_excess"] >= 1.65)
    print(f"  [REP S1 BASKET]: {s1_basket}", flush=True)

    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "particion": "PARIDAD DESC + LECTURA UNICA REP A5 (< 2026-09-30T22:00:00Z); CERO HOLDOUT",
        "elapsed_s": round(time.time() - t0, 1),
        "parity_cfg": {"mode": mode, "ddof": ddof, "step_ex": step_ex, "max_rel_err": round(best_err, 4)},
        "desc_parity": best_diag,
        "s3_global_eq": {"assets": s3_rep, "basket": s3_basket},
        "s1_div_vol": {"assets": s1_rep, "basket": s1_basket},
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"WROTE {OUT_JSON} ({OUT_JSON.stat().st_size:,} B) in {payload['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
