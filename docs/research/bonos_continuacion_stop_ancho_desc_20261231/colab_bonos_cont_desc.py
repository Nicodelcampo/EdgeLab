#!/usr/bin/env python3
"""Colab DESC Study: Bonos ZN/ZB Continuación matinal con stop ancho (SL >= 1.25 ATR20 / NO_SL).

STRICTLY A5 DESC ONLY (< 2026-09-30T22:00:00Z). ZERO REP, ZERO HOLDOUT.
"""
from __future__ import annotations

import datetime as dt
import gc
import hashlib
import json
import math
import subprocess
import time
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

SHARED_DIR = Path("/content/shared_data")
SHARED_DIR.mkdir(parents=True, exist_ok=True)
OUT_JSON = Path("/content/bonos_cont_desc.json")
CAL_PATH = Path("/content/calendario_usd_tier1.csv")

HOLDOUT_PRIMERA_SESION_INT = 20261001
HOLDOUT_APERTURA_UTC_NS = 1_790_805_600_000_000_000
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}
NY_TZ = ZoneInfo("America/New_York")

FUT_COSTS = {
    "ZN": {"tick": 0.015625, "tv": 15.625, "spr_t": 1.0, "comm": 2.62},
    "ZB": {"tick": 0.03125,  "tv": 31.25,  "spr_t": 1.0, "comm": 2.76},
}


def rt_cost_pts(sym: str, slip_ticks_per_leg: float = 1.0) -> float:
    c = FUT_COSTS[sym]
    pv = c["tv"] / c["tick"]
    return c["spr_t"] * c["tick"] + 2.0 * slip_ticks_per_leg * c["tick"] + c["comm"] / pv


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
    dest = SHARED_DIR / subdir
    dest.mkdir(parents=True, exist_ok=True)
    found = list(dest.rglob(fname))
    if found:
        return found[0]
    print(f"  DL {slug} :: {fname} -> {subdir}", flush=True)
    for att in range(3):
        r = subprocess.run(["kaggle", "datasets", "download", "-d", slug, "-f", fname, "-p", str(dest), "--force"],
                           capture_output=True, text=True)
        if r.returncode == 0:
            break
        time.sleep(4 * (att + 1))
    else:
        raise RuntimeError(f"Download failed {slug}/{fname}: {r.stdout[-300:]} {r.stderr[-300:]}")
    zf = dest / f"{fname}.zip"
    if zf.exists():
        with zipfile.ZipFile(zf, "r") as z:
            z.extractall(dest)
        zf.unlink()
    found = list(dest.rglob(fname))
    if not found:
        raise FileNotFoundError(f"Missing {fname} under {dest}")
    return found[0]


def load_macro_0830_dates() -> set[int]:
    df = pd.read_csv(CAL_PATH)
    t_ny = pd.to_datetime(df["ts_utc"], utc=True).dt.tz_convert(NY_TZ)
    hm = t_ny.dt.hour * 100 + t_ny.dt.minute
    ymd = t_ny.dt.year * 10000 + t_ny.dt.month * 100 + t_ny.dt.day
    ok = (hm >= 825) & (hm <= 835) & (ymd < HOLDOUT_PRIMERA_SESION_INT)
    out = set(int(x) for x in ymd[ok].unique())
    print(f"  [CAL] MACRO_0830 dates pre-HD={len(out)}", flush=True)
    return out


def load_cme_sessions(fp: Path, sym: str) -> dict[int, dict[str, Any]]:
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
    uno = (~t_raw.duplicated()) & (o > 0) & (h > 0) & (l > 0) & (c > 0)
    t_raw, o, h, l, c = t_raw[uno], o[uno], h[uno], l[uno], c[uno]
    ny = t_raw.tz_localize("UTC").tz_convert(NY_TZ).tz_localize(None).as_unit("ns")
    ses_dt = ny + pd.Timedelta(hours=6)
    keep = ses_dt.dayofweek < 5
    ny, ses_dt, o, h, l, c = ny[keep], ses_dt[keep], o[keep], h[keep], l[keep], c[keep]
    ymd = (ses_dt.year * 10000 + ses_dt.month * 100 + ses_dt.day).to_numpy(np.int64)
    mins = (ny.hour * 60 + ny.minute).to_numpy(np.int32)
    ses_min = np.where(mins >= 1080, mins - 1440, mins)
    order = np.lexsort((ses_min, ymd))
    ymd, ses_min, o, h, l, c = ymd[order], ses_min[order], o[order], h[order], l[order], c[order]
    cuts = np.flatnonzero(np.diff(ymd)) + 1
    starts, ends = np.r_[0, cuts], np.r_[cuts, len(ymd)]
    all_d, all_rng, bounds = [], [], {}
    for s, e in zip(starts, ends):
        d = int(ymd[s])
        if d >= HOLDOUT_PRIMERA_SESION_INT:
            continue
        sm = ses_min[s:e]
        dm = (sm >= 480) & (sm <= 960)
        if dm.sum() >= 60:
            all_d.append(d)
            all_rng.append(float(h[s:e][dm].max() - l[s:e][dm].min()))
            bounds[d] = (int(s), int(e))
    atr_s = pd.Series(all_rng).shift(1).rolling(20, min_periods=15).mean()
    atr_map = {d: float(v) for d, v in zip(all_d, atr_s.to_numpy()) if np.isfinite(v) and v > 0}
    days: dict[int, dict[str, Any]] = {}
    for d in all_d:
        if a5_bloque(d) != "DESC":
            continue
        s, e = bounds[d]
        days[d] = {"ymd": d, "sm": ses_min[s:e], "o": o[s:e], "h": h[s:e], "l": l[s:e], "c": c[s:e], "atr20": atr_map.get(d, np.nan)}
    print(f"  [CME {sym}] DESC sessions={len(days)} ({min(days)}..{max(days)})", flush=True)
    return days


def _price_at(sm: np.ndarray, arr: np.ndarray, target_min: int, tol: int = 5) -> float | None:
    idx = np.searchsorted(sm, target_min)
    if idx < len(sm) and abs(int(sm[idx]) - target_min) <= tol:
        return float(arr[idx])
    if idx > 0 and abs(int(sm[idx - 1]) - target_min) <= tol:
        return float(arr[idx - 1])
    return None


def _sim(dd: dict[str, Any], ent_m: int, ex_m: int, side: int, sl_mult: float | None, c1: float, c2: float) -> dict[str, Any] | None:
    sm, o, h, l, c, atr = dd["sm"], dd["o"], dd["h"], dd["l"], dd["c"], dd["atr20"]
    if not (np.isfinite(atr) and atr > 0):
        return None
    i0 = int(np.searchsorted(sm, ent_m))
    if i0 >= len(sm) or int(sm[i0]) > ent_m + 5:
        return None
    epx = float(o[i0])
    risk = (sl_mult * atr) if sl_mult is not None else atr
    sl_px = (epx - side * sl_mult * atr) if sl_mult is not None else None
    ex_px = None
    for j in range(i0, len(sm)):
        if int(sm[j]) >= ex_m:
            ex_px = float(o[j]); break
        if sl_px is not None:
            if side == 1:
                if j > i0 and o[j] <= sl_px: ex_px = float(o[j]); break
                if l[j] <= sl_px: ex_px = sl_px; break
            else:
                if j > i0 and o[j] >= sl_px: ex_px = float(o[j]); break
                if h[j] >= sl_px: ex_px = sl_px; break
    if ex_px is None:
        lj = int(np.searchsorted(sm, ex_m)) - 1
        if lj < i0: return None
        ex_px = float(c[lj])
    gr = (ex_px - epx) * side
    return {
        "ymd": dd["ymd"], "fric_r": c1 / risk,
        "r_gross": gr / risk,
        "r_net": (gr - c1) / risk,
        "r_adv": (gr - c2) / risk,
        "bps_net": 10000.0 * (gr - c1) / epx,
    }


def _tstat(x: np.ndarray) -> float:
    if len(x) < 5: return 0.0
    s = float(np.std(x, ddof=1))
    return float(np.mean(x) / (s / math.sqrt(len(x)))) if s > 0 else 0.0


def summarize(trades: list[dict[str, Any]]) -> tuple[dict[str, Any], dict[int, float]]:
    if not trades:
        return {"n": 0}, {}
    by_day: dict[int, list[float]] = defaultdict(list)
    by_day_g: dict[int, list[float]] = defaultdict(list)
    for t in trades:
        by_day[t["ymd"]].append(t["r_net"])
        by_day_g[t["ymd"]].append(t["r_gross"])
    d_sum = {int(k): float(np.sum(v)) for k, v in by_day.items()}
    d_g = np.array([np.mean(v) for v in by_day_g.values()], np.float64)
    r_net = np.array([t["r_net"] for t in trades], np.float64)
    r_gr = np.array([t["r_gross"] for t in trades], np.float64)
    r_adv = np.array([t["r_adv"] for t in trades], np.float64)
    fric = np.array([t["fric_r"] for t in trades], np.float64)
    yrs = np.array([t["ymd"] // 10000 for t in trades], np.int32)
    uy = sorted(set(int(y) for y in yrs))
    ea, la = r_net[yrs < 2018], r_net[yrs >= 2018]
    ev, od = r_net[yrs % 2 == 0], r_net[yrs % 2 == 1]
    t_cl = _tstat(np.array(list(d_sum.values()), np.float64))
    pos, neg = r_net[r_net > 0].sum(), -r_net[r_net < 0].sum()
    est_m = max(1.0, sum(5.0 if yy == 2026 else 7.0 for yy in range(min(uy), max(uy) + 1)))
    return {
        "n": len(trades), "n_days": len(d_sum), "ops_mes_est": round(len(trades) / est_m, 2),
        "wr_pct": round(100.0 * float((r_net > 0).mean()), 2),
        "fric_r_med": round(float(np.median(fric)), 4),
        "r_gross": round(float(r_gr.mean()), 4), "r_net": round(float(r_net.mean()), 4),
        "r_adv": round(float(r_adv.mean()), 4), "pf": round(float(pos / neg) if neg > 0 else 0.0, 3),
        "t_cl_gross": round(_tstat(d_g), 3), "t_cl_net": round(t_cl, 3),
        "p_cl_net": round(0.5 * math.erfc(t_cl / math.sqrt(2.0)), 5),
        "r_ea": round(float(ea.mean()), 4) if len(ea) else None,
        "r_la": round(float(la.mean()), 4) if len(la) else None,
        "r_ev": round(float(ev.mean()), 4) if len(ev) else None,
        "r_od": round(float(od.mean()), 4) if len(od) else None,
        "yr_pos": f"{sum(1 for yy in uy if float(r_net[yrs == yy].mean()) > 0)}/{len(uy)}",
    }, {k: round(v, 6) for k, v in sorted(d_sum.items())}


def max_null_perm(day_maps: dict[str, dict[int, float]], n_perms: int = 10000, seed: int = 20261231) -> dict[str, Any]:
    keys = [k for k, v in day_maps.items() if len(v) >= 20]
    if not keys: return {"K": 0}
    all_days = sorted(set().union(*(day_maps[k].keys() for k in keys)))
    d_idx = {d: i for i, d in enumerate(all_days)}
    D, K = len(all_days), len(keys)
    M = np.zeros((D, K), np.float64); CNT = np.zeros((D, K), np.float64)
    for j, k in enumerate(keys):
        for d, v in day_maps[k].items():
            M[d_idx[d], j] = v; CNT[d_idx[d], j] = 1.0
    n_k, sum_sq = CNT.sum(axis=0), (M ** 2).sum(axis=0)
    rng = np.random.default_rng(seed)
    max_t = np.empty(n_perms, np.float64)
    for b0 in range(0, n_perms, 500):
        bs = min(500, n_perms - b0)
        S = rng.choice(np.array([-1.0, 1.0]), size=(bs, D))
        mean = (S @ M) / n_k
        var = np.maximum((sum_sq - n_k * mean ** 2) / np.maximum(n_k - 1.0, 1.0), 1e-12)
        max_t[b0:b0 + bs] = (mean / np.sqrt(var / n_k)).max(axis=1)
    obs = {k: _tstat(np.array(list(day_maps[k].values()), np.float64)) for k in keys}
    q95, q99 = float(np.quantile(max_t, 0.95)), float(np.quantile(max_t, 0.99))
    surv = sorted([k for k, tv in obs.items() if tv > q95], key=lambda k: -obs[k])
    return {"K": K, "D_union": D, "n_perms": n_perms, "q95": round(q95, 3), "q99": round(q99, 3),
            "n_surv_95": len(surv), "n_surv_99": sum(1 for k in keys if obs[k] > q99),
            "surv_95": [{"cell": k, "t_cl": round(obs[k], 3), "p_max": round(float((max_t >= obs[k]).mean()), 5)} for k in surv]}


def main() -> None:
    t0 = time.time()
    print("=== BONOS ZN/ZB CONTINUACION STOP ANCHO (DESC A5) ===", flush=True)
    macro_0830 = load_macro_0830_dates()
    es_fp = dl_file("nicolasbuttaro/edgelab-nt8-m1-v2-20261222", "ES_M1_nonadj_utc.parquet", "nt8_v2")
    zn_fp = dl_file("nicolasbuttaro/edgelab-nt8-m1-v2-20261222", "ZN_M1_nonadj_utc.parquet", "nt8_v2")
    zb_fp = dl_file("nicolasbuttaro/edgelab-nt8-m1-futuros", "ZB_M1_nonadj_utc.parquet", "nt8_fut")

    es_days = load_cme_sessions(es_fp, "ES")
    es_w3 = {}
    for d, dd in es_days.items():
        p0, p1 = _price_at(dd["sm"], dd["c"], 505), _price_at(dd["sm"], dd["c"], 585)
        if p0 and p1: es_w3[d] = p1 / p0 - 1.0
    del es_days; gc.collect()

    buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)
    windows = [("W1_0800_0945", 480, 585, 590), ("W2_0825_0900", 505, 540, 545), ("W3_0825_0945", 505, 585, 590)]
    stops = [("SL125", 1.25), ("SL150", 1.50), ("SL200", 2.00), ("NOSL", None)]

    for sym, fp in [("ZN", zn_fp), ("ZB", zb_fp)]:
        bdays = load_cme_sessions(fp, sym)
        c1, c2 = rt_cost_pts(sym, 1.0), rt_cost_pts(sym, 2.0)
        for wn, s_m, e_m, ent_m in windows:
            rows = []
            for d in sorted(bdays):
                dd = bdays[d]
                p0, p1 = _price_at(dd["sm"], dd["c"], s_m), _price_at(dd["sm"], dd["c"], e_m)
                pp0, pp1 = _price_at(dd["sm"], dd["c"], 600), _price_at(dd["sm"], dd["c"], 685)
                if p0 and p1 and np.isfinite(dd["atr20"]):
                    rows.append({
                        "d": d, "r": p1 / p0 - 1.0,
                        "is_m": d in macro_0830, "es_r": es_w3.get(d, np.nan),
                        "r_plc": (pp1 / pp0 - 1.0) if (pp0 and pp1) else np.nan,
                    })
            fdf = pd.DataFrame(rows)
            fdf["q75"] = fdf["r"].abs().shift(1).rolling(60, min_periods=20).quantile(0.75)
            fdf["q75_p"] = fdf["r_plc"].abs().shift(1).rolling(60, min_periods=20).quantile(0.75)
            for sl_lbl, sl_m in stops:
                for row in fdf.itertuples():
                    if not (np.isfinite(row.q75) and row.r != 0): continue
                    d = int(row.d); dd = bdays[d]; sd = 1 if row.r > 0 else -1
                    strong = abs(row.r) > row.q75
                    tr_c = _sim(dd, ent_m, 900, sd, sl_m, c1, c2)
                    if not tr_c: continue
                    if strong:
                        buckets[f"{sym}_{wn}_CONT_ALL_{sl_lbl}"].append(tr_c)
                        buckets[f"BASKET_{wn}_CONT_ALL_{sl_lbl}"].append(tr_c)
                        if row.is_m:
                            buckets[f"{sym}_{wn}_CONT_M0830_{sl_lbl}"].append(tr_c)
                            buckets[f"BASKET_{wn}_CONT_M0830_{sl_lbl}"].append(tr_c)
                        if wn == "W3_0825_0945" and np.isfinite(row.es_r) and (row.r * row.es_r < 0):
                            buckets[f"{sym}_{wn}_CONT_DIVES_{sl_lbl}"].append(tr_c)
                            buckets[f"BASKET_{wn}_CONT_DIVES_{sl_lbl}"].append(tr_c)
                        tr_f = _sim(dd, ent_m, 900, -sd, sl_m, c1, c2)
                        if tr_f and sl_lbl in ("SL150", "NOSL"):
                            buckets[f"CTRL_{sym}_{wn}_FADE_{sl_lbl}"].append(tr_f)
                    elif sl_lbl in ("SL150", "NOSL"):
                        buckets[f"CTRL_{sym}_{wn}_WEAK_CONT_{sl_lbl}"].append(tr_c)
                    if wn == "W1_0800_0945" and sl_lbl == "SL150" and np.isfinite(row.q75_p) and abs(row.r_plc) > row.q75_p:
                        tr_p = _sim(dd, 690, 900, 1 if row.r_plc > 0 else -1, sl_m, c1, c2)
                        if tr_p: buckets[f"PLC_{sym}_1130_CONT_SL150"].append(tr_p)
        del bdays; gc.collect()

    res, day_maps = {}, {}
    for k in sorted(buckets):
        st, dm = summarize(buckets[k])
        res[k] = st
        if not k.startswith("CTRL_") and not k.startswith("PLC_"):
            day_maps[k] = dm
    mn = max_null_perm(day_maps, n_perms=10000, seed=20261231)
    print(f"\nMAX_NULL (Bonos): K={mn['K']} D={mn['D_union']} q95={mn['q95']} q99={mn['q99']} surv_95={mn['n_surv_95']}", flush=True)
    for k in sorted(day_maps, key=lambda x: -res[x].get("t_cl_net", -99))[:15]:
        r = res[k]
        print(f"  {k:<34} n={r['n']:>4} fric={r['fric_r_med']:.3f} gr={r['r_gross']:+.4f} net={r['r_net']:+.4f} adv={r['r_adv']:+.4f} t={r['t_cl_net']:+.2f} ea/la={r['r_ea']}/{r['r_la']} yr+={r['yr_pos']}", flush=True)

    export_keys = sorted(day_maps, key=lambda x: -res[x].get("t_cl_net", -99))[:12]
    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "particion": "SOLO DESC A5 (< 2026-09-30T22:00:00Z); CERO REP/HOLDOUT",
        "elapsed_s": round(time.time() - t0, 1),
        "max_null": mn,
        "resultados": res,
        "series_diarias_desc_r_net": {k: day_maps[k] for k in export_keys},
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"DONE Bonos in {payload['elapsed_s']}s -> {OUT_JSON} ({OUT_JSON.stat().st_size:,} bytes)", flush=True)


if __name__ == "__main__":
    main()
