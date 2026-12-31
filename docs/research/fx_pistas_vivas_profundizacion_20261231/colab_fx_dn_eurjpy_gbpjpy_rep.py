#!/usr/bin/env python3
"""Colab CPU — ONE-SHOT frozen REP reading for A1_DN_EURJPY_GBPJPY (08:00 UTC, K33_1X).
Plus DESC-only real hourly spread measurement on the newly uploaded EURJPY s1 dataset.

STRICTLY:
  - Strategy evaluation: A5 REP months ONLY (< 2026-09-30T22:00:00Z). ZERO HOLDOUT evaluation.
  - EURJPY s1 hourly spread check: A5 DESC months ONLY (< 2026-09-30T22:00:00Z).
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

OUT_JSON = Path("/content/colab_fx_dn_eurjpy_gbpjpy_rep_20261231.json")
DATA_DIR = Path("/content/fx_rep_data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

HOLDOUT_UTC = pd.Timestamp("2026-09-30T22:00:00Z")
LDN_TZ = ZoneInfo("Europe/London")
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

M1_SLUG = "nicolasbuttaro/edgelab-dukascopy-m1-20261222"
EURJPY_S1_SLUG = "nicolasbuttaro/edgelab-forex-eurjpy-ticks-2326-20261231"

RT_BPS = {"EURJPY": 2.4, "GBPJPY": 2.4}
K33_SWAP = {
    "EURJPY": (0.25, -1.25),
    "GBPJPY": (0.40, -1.45),
}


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


def a5_bucket(dt: pd.Timestamp) -> str:
    if dt >= pd.Timestamp("2026-10-01") or dt < pd.Timestamp("2016-01-01"):
        return "HOLDOUT"
    return a5_meses(dt.year)[dt.month]


def dl_file(slug: str, fname: str, out_dir: Path) -> Path:
    target = out_dir / fname
    if target.exists():
        return target
    print(f"  DL {slug} :: {fname}", flush=True)
    subprocess.run(
        ["kaggle", "datasets", "download", "-d", slug, "-f", fname, "-p", str(out_dir), "--force"],
        check=True,
    )
    zf = out_dir / f"{fname}.zip"
    if zf.exists():
        with zipfile.ZipFile(zf, "r") as z:
            z.extractall(out_dir)
        zf.unlink()
    if not target.exists():
        matches = list(out_dir.rglob(fname))
        if matches:
            return matches[0]
        raise FileNotFoundError(f"Missing {target}")
    return target


def load_m1_snapshots(fname: str) -> dict[str, pd.DataFrame]:
    fp = dl_file(M1_SLUG, fname, DATA_DIR)
    df = pd.read_parquet(fp)
    cols = {c.lower(): c for c in df.columns}
    tcol = next((cols[k] for k in ("time_utc_ns", "ts_utc_ns", "time_utc", "datetime", "timestamp", "time") if k in cols), None)
    idx = pd.DatetimeIndex(pd.to_datetime(df[tcol], unit="ns" if (tcol and "ns" in tcol) else None, utc=True)) if tcol else pd.DatetimeIndex(df.index)
    idx = idx.tz_localize("UTC") if idx.tz is None else idx.tz_convert("UTC")

    def _mid(b: str, a: str, fb: str) -> np.ndarray:
        if b in cols and a in cols:
            return 0.5 * (df[cols[b]].to_numpy(np.float64) + df[cols[a]].to_numpy(np.float64))
        return df[cols[fb]].to_numpy(np.float64)

    w = pd.DataFrame({"open": _mid("bid_open", "ask_open", "open"), "close": _mid("bid_close", "ask_close", "close")}, index=idx)
    del df
    w = w.loc[w.index < HOLDOUT_UTC]
    w = w[~w.index.duplicated(keep="last")].sort_index()
    w = w[(w["open"] > 0) & (w["close"] > 0) & np.isfinite(w["open"]) & np.isfinite(w["close"])]

    d_norm = w.index.normalize().tz_localize(None)
    daily = w.groupby(d_norm).agg(open=("open", "first"), close=("close", "last"), bars=("close", "count")).sort_index()
    daily = daily[(daily.index.dayofweek < 5) & (daily["bars"] >= 30) & (daily.index < pd.Timestamp("2026-10-01"))]

    snaps: dict[str, pd.DataFrame] = {"00UTC": daily[["open", "close"]].copy()}
    m8 = (w.index.dayofweek < 5) & (w.index.hour == 8) & (w.index.minute <= 5)
    if m8.any():
        sub = w.loc[m8].groupby(w.index[m8].normalize().tz_localize(None))["open"].first().sort_index()
        snaps["08UTC"] = pd.DataFrame({"open": sub, "close": sub}).reindex(daily.index).dropna()
    del w
    fp.unlink(missing_ok=True)
    gc.collect()
    return snaps


def rolling_ols_z(y: pd.Series, x: pd.Series, L: int = 20) -> tuple[pd.Series, pd.Series]:
    df = pd.concat([y.rename("y"), x.rename("x")], axis=1).dropna()
    yy = df["y"].to_numpy(np.float64)
    xx = df["x"].to_numpy(np.float64)
    n = len(df)
    z_out = np.full(n, np.nan, dtype=np.float64)
    b_out = np.full(n, np.nan, dtype=np.float64)
    for t in range(L - 1, n):
        ys = yy[t - L + 1:t + 1]
        xs = xx[t - L + 1:t + 1]
        vx = xs.var()
        if vx <= 1e-12:
            continue
        beta = float(np.cov(xs, ys, ddof=0)[0, 1] / vx)
        alpha = float(ys.mean() - beta * xs.mean())
        resid = ys - (alpha + beta * xs)
        sd = float(resid.std(ddof=1))
        if sd > 1e-12:
            z_out[t] = resid[-1] / sd
            b_out[t] = beta
    return pd.Series(z_out, index=df.index).reindex(y.index), pd.Series(b_out, index=df.index).reindex(y.index)


def swap_days_triple_wed(d_in: pd.Timestamp, d_out: pd.Timestamp) -> float:
    if d_out <= d_in:
        return 0.0
    cur = d_in
    units = 0.0
    while cur < d_out:
        dow = cur.dayofweek
        if dow == 2:
            units += 3.0
        elif dow < 5:
            units += 1.0
        cur += pd.Timedelta(days=1)
    return units


def one_sided_p_from_t(t_val: float) -> float:
    return 0.5 * math.erfc(t_val / math.sqrt(2.0))


def summarize(rows: list[dict], label: str) -> dict:
    n = len(rows)
    if n == 0:
        return {"label": label, "n": 0}
    nb = np.array([r["net_bps"] for r in rows], dtype=np.float64)
    gb = np.array([r["gross_bps"] for r in rows], dtype=np.float64)
    sw = np.array([r["swap_cost_bps"] for r in rows], dtype=np.float64)
    mu = float(nb.mean())
    sd = float(nb.std(ddof=1)) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n > 0 else 0.0
    t_val = mu / se if se > 0 else 0.0
    p_one = one_sided_p_from_t(t_val)
    mde80 = 2.49 * se if se > 0 else None  # approx one-sided alpha=0.05, power=0.80
    ex5 = float(np.sort(nb)[:-5].mean()) if n > 5 else None
    wr = float((nb > 0).mean() * 100.0)
    ps = float(nb[nb > 0].sum())
    ns = float(-nb[nb < 0].sum())
    pf = (ps / ns) if ns > 0 else 99.0
    return {
        "label": label,
        "n": int(n),
        "wr_pct": round(wr, 2),
        "pf": round(pf, 3),
        "gross_bps": round(float(gb.mean()), 2),
        "swap_cost_bps": round(float(sw.mean()), 2),
        "net_bps": round(mu, 2),
        "sd_bps": round(sd, 2),
        "t_net": round(t_val, 3),
        "p_one_sided": round(p_one, 4),
        "mde80_bps": round(mde80, 2) if mde80 is not None else None,
        "ex5_bps": round(ex5, 2) if ex5 is not None else None,
        "avg_hold_b": round(float(np.mean([r["hold_b"] for r in rows])), 2),
        "avg_swap_units": round(float(np.mean([r["swap_units"] for r in rows])), 2),
    }


def eval_rep_only(
    ej_sig: pd.DataFrame, gj_sig: pd.DataFrame,
    ej_ex: pd.DataFrame, gj_ex: pd.DataFrame,
    swap_mult: float, zero_swap: bool = False,
) -> list[dict]:
    """Run causal sequence identically; ONLY collect/retain trades whose entry_date is in REP
    (strictly ZERO HOLDOUT stats computed, stored, or printed).
    """
    idx = ej_sig.index.intersection(gj_sig.index).intersection(ej_ex.index).intersection(gj_ex.index)
    d1s, d2s = ej_sig.loc[idx], gj_sig.loc[idx]
    d1e, d2e = ej_ex.loc[idx], gj_ex.loc[idx]
    z, bt = rolling_ols_z(np.log(d1s["close"]), np.log(d2s["close"]), 20)
    z_a = z.to_numpy(np.float64)
    b_a = bt.to_numpy(np.float64)
    op1 = d1e["open"].to_numpy(np.float64)
    op2 = d2e["open"].to_numpy(np.float64)
    sw1_l, sw1_s = K33_SWAP["EURJPY"]
    sw2_l, sw2_s = K33_SWAP["GBPJPY"]
    c1_rt, c2_rt = RT_BPS["EURJPY"], RT_BPS["GBPJPY"]

    rep_rows = []
    i = 0
    n_tot = len(idx)
    while i < n_tot - 2:
        dt_in = idx[i + 1]
        if not np.isfinite(z_a[i]) or abs(z_a[i]) < 2.0:
            i += 1
            continue
        b_in = float(b_a[i])
        if not np.isfinite(b_in) or abs(b_in) > 3.0 or abs(b_in) < 0.1:
            i += 1
            continue
        side = -1 if z_a[i] > 0 else 1
        j_end = min(i + 10, n_tot - 2)
        j = i + 1
        while j < j_end:
            if np.isfinite(z_a[j]) and abs(z_a[j]) <= 0.5:
                break
            j += 1
        ex_idx = j + 1
        dt_out = idx[ex_idx]

        # Only record REP entry trades whose exit does NOT touch HOLDOUT (>= 2026-10-01 or HOLDOUT month)
        b_in_grp = a5_bucket(dt_in)
        b_out_grp = a5_bucket(dt_out)
        if b_in_grp == "REP" and b_out_grp != "HOLDOUT" and dt_out < pd.Timestamp("2026-10-01"):
            if np.isfinite(op1[i + 1]) and np.isfinite(op1[ex_idx]) and np.isfinite(op2[i + 1]) and np.isfinite(op2[ex_idx]):
                b_hold = max(1, ex_idx - (i + 1))
                sw_units = swap_days_triple_wed(dt_in, dt_out)
                w_norm = 1.0 + abs(b_in)
                r1 = (op1[ex_idx] / op1[i + 1] - 1.0) * 1e4
                r2 = (op2[ex_idx] / op2[i + 1] - 1.0) * 1e4
                gross = (side * r1 - side * b_in * r2) / w_norm
                rt_cost = (c1_rt + abs(b_in) * c2_rt) / w_norm
                if zero_swap:
                    swap_cost = 0.0
                else:
                    s1_side = side
                    s2_side = -side * (1 if b_in >= 0 else -1)
                    rsw1 = sw1_l if s1_side > 0 else sw1_s
                    rsw2 = sw2_l if s2_side > 0 else sw2_s
                    swap_cost = -((rsw1 + abs(b_in) * rsw2) / w_norm) * sw_units * swap_mult
                rep_rows.append({
                    "entry_date": dt_in.strftime("%Y-%m-%d"),
                    "exit_date": dt_out.strftime("%Y-%m-%d"),
                    "year": int(dt_in.year),
                    "both_in_rep": (b_out_grp == "REP"),
                    "side": int(side),
                    "beta": round(b_in, 4),
                    "hold_b": int(b_hold),
                    "swap_units": float(sw_units),
                    "gross_bps": round(float(gross), 3),
                    "rt_cost_bps": round(float(rt_cost), 3),
                    "swap_cost_bps": round(float(swap_cost), 3),
                    "net_bps": round(float(gross - rt_cost - swap_cost), 3),
                })
        i = ex_idx
    return rep_rows


def measure_eurjpy_desc_spreads() -> dict:
    """Measure real EURJPY hourly spreads (00:00 UTC, 08:00 UTC, 13:00 UTC, 16:00 UK) from s1_*.parquet on DESC days ONLY."""
    print("=== EURJPY s1 DESC-only real hourly spread check ===", flush=True)
    # List s1 files from the newly uploaded dataset
    r = subprocess.run(
        ["kaggle", "datasets", "files", EURJPY_S1_SLUG, "--page-size", "200", "-v"],
        capture_output=True, text=True, check=True,
    )
    s1_files = []
    for ln in r.stdout.splitlines():
        if ln.startswith("s1_") and ".parquet" in ln:
            s1_files.append(ln.split(",")[0].strip())
    # Filter ONLY DESC months (2023-2026-09)
    desc_s1 = []
    for fn in sorted(s1_files):
        ym = fn.replace("s1_", "").replace(".parquet", "")
        y, m = int(ym[:4]), int(ym[4:6])
        if y == 2026 and m >= 10:
            continue
        if a5_meses(y)[m] == "DESC":
            desc_s1.append(fn)
    print(f"  DESC s1 files selected: {len(desc_s1)} / {len(s1_files)}", flush=True)

    d_sub = DATA_DIR / "ej_s1"
    d_sub.mkdir(parents=True, exist_ok=True)
    buckets: dict[str, list[float]] = {"00UTC": [], "08UTC": [], "13UTC": [], "16UK": []}
    for fn in desc_s1:
        p = dl_file(EURJPY_S1_SLUG, fn, d_sub)
        df = pd.read_parquet(p, columns=["time_utc_ns", "bid", "ask"])
        df = df[(df["time_utc_ns"] < int(HOLDOUT_UTC.value)) & (df["bid"] > 0) & (df["ask"] >= df["bid"])]
        if len(df) == 0:
            p.unlink(missing_ok=True)
            continue
        idx = pd.DatetimeIndex(pd.to_datetime(df["time_utc_ns"], unit="ns", utc=True))
        mid = 0.5 * (df["bid"].to_numpy(np.float64) + df["ask"].to_numpy(np.float64))
        spr_bps = ((df["ask"].to_numpy(np.float64) - df["bid"].to_numpy(np.float64)) / mid) * 1e4
        # Sample weekday windows (<=5 min after hour)
        wd = idx.dayofweek < 5
        for tag, hr in (("00UTC", 0), ("08UTC", 8), ("13UTC", 13)):
            m = wd & (idx.hour == hr) & (idx.minute < 5)
            if m.any():
                buckets[tag].append(float(np.median(spr_bps[m])))
        ldn = idx.tz_convert(LDN_TZ)
        m_uk = (ldn.dayofweek < 5) & (ldn.hour == 16) & (ldn.minute < 5)
        if m_uk.any():
            buckets["16UK"].append(float(np.median(spr_bps[m_uk])))
        p.unlink(missing_ok=True)
        del df
        gc.collect()

    out = {}
    for tag, vals in buckets.items():
        if vals:
            arr = np.array(vals, dtype=np.float64)
            out[tag] = {
                "n_months": int(len(arr)),
                "median_one_way_bps": round(float(np.median(arr)), 3),
                "mean_one_way_bps": round(float(np.mean(arr)), 3),
                "p90_one_way_bps": round(float(np.percentile(arr, 90)), 3),
                "est_rt_2legs_eurjpy_approx_bps": round(float(np.median(arr)) * 2.0, 3),
            }
    return out


def main() -> None:
    t0 = time.time()
    print("=== FROZEN REP READING: A1_DN_EURJPY_GBPJPY (ZERO HOLDOUT) ===", flush=True)
    ej = load_m1_snapshots("EURJPY_m1_jforex.parquet")
    gj = load_m1_snapshots("GBPJPY_m1_jforex.parquet")
    print(f"  loaded EURJPY={len(ej['00UTC'])}d GBPJPY={len(gj['00UTC'])}d", flush=True)

    # Primary: 08:00 UTC K33_1X
    p_1x = eval_rep_only(ej["00UTC"], gj["00UTC"], ej["08UTC"], gj["08UTC"], swap_mult=1.0)
    p_2x = eval_rep_only(ej["00UTC"], gj["00UTC"], ej["08UTC"], gj["08UTC"], swap_mult=2.0)
    p_0 = eval_rep_only(ej["00UTC"], gj["00UTC"], ej["08UTC"], gj["08UTC"], swap_mult=0.0, zero_swap=True)
    p_both = [r for r in p_1x if r["both_in_rep"]]

    # Secondary: 00:00 UTC K33_1X & K33_2X
    s00_1x = eval_rep_only(ej["00UTC"], gj["00UTC"], ej["00UTC"], gj["00UTC"], swap_mult=1.0)
    s00_2x = eval_rep_only(ej["00UTC"], gj["00UTC"], ej["00UTC"], gj["00UTC"], swap_mult=2.0)

    sum_p1x = summarize(p_1x, "PRIMARY_08UTC_K33_1X")
    sum_p2x = summarize(p_2x, "SECONDARY_08UTC_K33_2X")
    sum_p0 = summarize(p_0, "SECONDARY_08UTC_SWAP_0")
    sum_both = summarize(p_both, "SENS_BOTH_IN_REP_08UTC_K33_1X")
    sum_00_1x = summarize(s00_1x, "SECONDARY_00UTC_K33_1X")
    sum_00_2x = summarize(s00_2x, "SECONDARY_00UTC_K33_2X")

    # Verdict rule strictly as pre-registered
    n_p = sum_p1x["n"]
    net_p = sum_p1x.get("net_bps", 0.0)
    t_p = sum_p1x.get("t_net", 0.0)
    wr_p = sum_p1x.get("wr_pct", 0.0)
    net_2x = sum_p2x.get("net_bps", 0.0)
    if n_p >= 15 and net_p >= 5.0 and net_2x > 0.0 and t_p >= 1.65 and wr_p >= 55.0:
        veredicto = "CONFIRMA"
    elif net_p <= 0.0:
        veredicto = "DESCARTA"
    else:
        veredicto = "NO_CONCLUYENTE"

    # Side & yearly breakdown for primary
    sides = {
        "LONG_EJ_SHORT_GJ": summarize([r for r in p_1x if r["side"] == 1], "LONG_EJ_SHORT_GJ"),
        "SHORT_EJ_LONG_GJ": summarize([r for r in p_1x if r["side"] == -1], "SHORT_EJ_LONG_GJ"),
    }
    yearly = []
    if p_1x:
        df_y = pd.DataFrame(p_1x)
        for yr, g in df_y.groupby("year"):
            yearly.append({
                "year": int(yr), "n": int(len(g)),
                "wr_pct": round(float((g["net_bps"] > 0).mean() * 100.0), 1),
                "net_bps": round(float(g["net_bps"].mean()), 2),
                "gross_bps": round(float(g["gross_bps"].mean()), 2),
            })

    # Companion DESC-only EURJPY real hourly spreads
    ej_spreads = measure_eurjpy_desc_spreads()

    payload = {
        "generado_utc": pd.Timestamp.utcnow().isoformat(),
        "particion": "SOLO REP A5 (< 2026-09-30T22:00:00Z, salidas sin pisar HOLDOUT); spreads EURJPY SOLO DESC",
        "elapsed_s": round(time.time() - t0, 1),
        "veredicto_preregistrado": veredicto,
        "primario": sum_p1x,
        "secundarios": {
            "08UTC_K33_2X": sum_p2x,
            "08UTC_SWAP_0": sum_p0,
            "08UTC_BOTH_IN_REP_K33_1X": sum_both,
            "00UTC_K33_1X": sum_00_1x,
            "00UTC_K33_2X": sum_00_2x,
        },
        "lados_primario": sides,
        "por_anio_primario": yearly,
        "trades_primario_rep": p_1x,
        "eurjpy_spreads_reales_desc": ej_spreads,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\n[SAVED] {OUT_JSON} ({OUT_JSON.stat().st_size} B) in {payload['elapsed_s']}s", flush=True)
    print(f"\n=== VEREDICTO PRE-REGISTRADO: {veredicto} ===")
    for s in (sum_p1x, sum_p2x, sum_p0, sum_both, sum_00_1x, sum_00_2x):
        print(f"  {s['label']:30s} n={s.get('n',0):2d} WR={s.get('wr_pct',0):5.1f}% net={s.get('net_bps',0):+6.2f}bp t={s.get('t_net',0):+5.2f} p={s.get('p_one_sided',1):.4f} mde80={s.get('mde80_bps')}")
    print("\n=== EURJPY REAL HOURLY SPREADS (DESC s1) ===")
    print(json.dumps(ej_spreads, indent=2))


if __name__ == "__main__":
    main()
