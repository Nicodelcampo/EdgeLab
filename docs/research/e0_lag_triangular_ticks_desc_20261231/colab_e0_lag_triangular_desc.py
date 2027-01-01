#!/usr/bin/env python3
"""Colab E0 (D): Lag triangular FX al segundo en ticks/s1 reales sincronizados (DESC A5, 2023-2026-09).

+ Auxiliar Carril C: spread real bid/ask por hora de GBPJPY, EURJPY y EURGBP.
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
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

SHARED_DIR = Path("/content/shared_data_tri")
SHARED_DIR.mkdir(parents=True, exist_ok=True)
OUT_JSON = Path("/content/e0_lag_triangular_resultados.json")

HOLDOUT_APERTURA_UTC_NS = 1_790_805_600_000_000_000
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}
UK_TZ = ZoneInfo("Europe/London")

MAJOR_SPECS = {
    "EURUSD": ("nicolasbuttaro/edgelab-dukascopy-6e-eurusd", "EURUSD_ticks.parquet"),
    "GBPUSD": ("nicolasbuttaro/edgelab-dukascopy-6b-gbpusd", "GBPUSD_ticks.parquet"),
    "USDJPY": ("nicolasbuttaro/edgelab-dukascopy-6j-usdjpy", "USDJPY_ticks.parquet"),
}
CROSS_SPECS = {
    "EURJPY": ("nicolasbuttaro/edgelab-forex-eurjpy-ticks-2326-20261231", "s1_{ym}.parquet"),
    "GBPJPY": ("nicolasbuttaro/edgelab-forex-gbpjpy-ticks-2326-20261231", "s1_{ym}.parquet"),
    "EURGBP": ("nicolasbuttaro/edgelab-forex-eurgbp-ticks-2326-20261231", "s1_{ym}.parquet"),
}
ALL_PAIRS = tuple(MAJOR_SPECS) + tuple(CROSS_SPECS)
CACHE_DIR = Path("/content/maj_cache")
CACHE_DIR.mkdir(parents=True, exist_ok=True)

TRIANGLES = [
    ("EURJPY", "EURUSD", "USDJPY", "mul"),
    ("GBPJPY", "GBPUSD", "USDJPY", "mul"),
    ("EURGBP", "EURUSD", "GBPUSD", "div"),
]
HORIZONS = (1, 2, 5, 15, 60, 300)
DIAG_HORIZONS = (5, 60, 300)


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


def desc_months_2326() -> list[str]:
    out = []
    for y in range(2023, 2027):
        mm = a5_meses(y)
        for m in range(1, 13):
            if y == 2026 and m > 9:
                continue
            if mm[m] == "DESC":
                out.append(f"{y}{m:02d}")
    return out


def dl_parquet(slug: str, remote_name: str, local_dir: Path) -> Path | None:
    local_dir.mkdir(parents=True, exist_ok=True)
    base = Path(remote_name).name
    existing = list(local_dir.rglob(base))
    if existing:
        return existing[0]
    for att in range(3):
        r = subprocess.run(
            ["kaggle", "datasets", "download", "-d", slug, "-f", remote_name, "-p", str(local_dir), "--force"],
            capture_output=True, text=True,
        )
        if r.returncode == 0:
            break
        if "404" in r.stderr or "Not Found" in r.stderr:
            return None
        time.sleep(3 * (att + 1))
    else:
        print(f"    [WARN] failed {slug}/{remote_name}: {r.stderr[-160:]}", flush=True)
        return None
    zf = local_dir / f"{base}.zip"
    if zf.exists():
        with zipfile.ZipFile(zf, "r") as z:
            z.extractall(local_dir)
        zf.unlink()
    found = list(local_dir.rglob(base))
    return found[0] if found else None


def read_s1_arrays(fp: Path, printed_schema: set[str]) -> tuple[np.ndarray, np.ndarray, np.ndarray] | None:
    pf = pq.ParquetFile(fp)
    names_raw = pf.schema_arrow.names
    tag = fp.parent.name
    if tag not in printed_schema:
        print(f"  [SCHEMA {tag}] {names_raw} rows={pf.metadata.num_rows:,}", flush=True)
        printed_schema.add(tag)
    names = {c.lower(): c for c in names_raw}
    tcol = names.get("ts_utc_ns") or names.get("time_utc_ns") or names.get("sec_utc") or names.get("ts_sec") or names.get("time") or names.get("timestamp")
    bcol = names.get("bid") or names.get("bid_close") or names.get("bid_last")
    acol = names.get("ask") or names.get("ask_close") or names.get("ask_last")
    if not (tcol and bcol and acol):
        print(f"    [SKIP] unsupported schema in {fp}: {names_raw}", flush=True)
        return None
    tbl = pf.read(columns=[tcol, bcol, acol])
    ts_arr = tbl.column(tcol).to_numpy(zero_copy_only=False)
    if np.issubdtype(ts_arr.dtype, np.datetime64):
        sec = ts_arr.astype("datetime64[s]").astype(np.int64)
    else:
        ti = ts_arr.astype(np.int64)
        if len(ti) == 0:
            return None
        v0 = abs(int(ti[0]))
        if v0 > 10**16:
            sec = ti // 1_000_000_000
        elif v0 > 10**13:
            sec = ti // 1_000_000
        elif v0 > 10**11:
            sec = ti // 1_000
        else:
            sec = ti
    bid = tbl.column(bcol).to_numpy(zero_copy_only=False).astype(np.float64)
    ask = tbl.column(acol).to_numpy(zero_copy_only=False).astype(np.float64)
    m = (sec < (HOLDOUT_APERTURA_UTC_NS // 1_000_000_000)) & (bid > 0) & (ask >= bid) & np.isfinite(bid) & np.isfinite(ask)
    if not m.any():
        return None
    sec, bid, ask = sec[m], bid[m], ask[m]
    # Keep last quote per second
    if len(sec) > 1 and np.any(sec[1:] <= sec[:-1]):
        order = np.argsort(sec, kind="mergesort")
        sec, bid, ask = sec[order], bid[order], ask[order]
    keep_last = np.r_[sec[:-1] != sec[1:], True]
    return sec[keep_last], bid[keep_last], ask[keep_last]


def uk_window_mask(day_start_sec: int) -> np.ndarray:
    """Returns boolean mask of len 86400 for 08:00-17:00 UK excl. 15:45-16:15 UK."""
    dt_noon = dt.datetime.fromtimestamp(day_start_sec + 43200, tz=dt.timezone.utc).astimezone(UK_TZ)
    off = int(dt_noon.utcoffset().total_seconds())
    sod = np.arange(86400, dtype=np.int32)
    uk_sod = (sod + off) % 86400
    m = (uk_sod >= 8 * 3600) & (uk_sod < 17 * 3600)
    excl_wmr = (uk_sod >= 15 * 3600 + 45 * 60) & (uk_sod < 16 * 3600 + 15 * 60)
    return m & (~excl_wmr)


def ffill_to_grid(sec: np.ndarray, bid: np.ndarray, ask: np.ndarray, day_start: int, max_stale: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Maps sparse seconds onto 86400-element day grid with forward-fill up to max_stale seconds."""
    b_raw = np.full(86400, np.nan, dtype=np.float64)
    a_raw = np.full(86400, np.nan, dtype=np.float64)
    idx_last = np.full(86400, -1, dtype=np.int32)
    sod = sec - day_start
    ok = (sod >= 0) & (sod < 86400)
    sod, bid, ask = sod[ok], bid[ok], ask[ok]
    if len(sod) == 0:
        return b_raw, a_raw, np.zeros(86400, dtype=bool)
    b_raw[sod] = bid
    a_raw[sod] = ask
    idx_last[sod] = sod
    last_pos = np.maximum.accumulate(idx_last)
    exact = idx_last >= 0
    if max_stale == 0:
        return b_raw, a_raw, exact
    valid = (last_pos >= 0) & ((np.arange(86400, dtype=np.int32) - last_pos) <= max_stale)
    safe_pos = np.where(last_pos >= 0, last_pos, 0)
    b_out = np.where(valid, b_raw[safe_pos], np.nan)
    a_out = np.where(valid, a_raw[safe_pos], np.nan)
    return b_out, a_out, valid


def sample_events_cooldown(mask: np.ndarray, cooldown: int = 300) -> np.ndarray:
    idxs = np.flatnonzero(mask)
    if len(idxs) == 0:
        return idxs
    out = [int(idxs[0])]
    last = int(idxs[0])
    for x in idxs[1:]:
        xi = int(x)
        if xi - last >= cooldown:
            out.append(xi)
            last = xi
    return np.array(out, dtype=np.int32)


def eval_events(ev_list: list[dict[str, Any]], label: str) -> dict[str, Any]:
    if not ev_list:
        return {"label": label, "n": 0, "n_days": 0}
    n = len(ev_list)
    days = sorted({e["day"] for e in ev_list})
    out: dict[str, Any] = {"label": label, "n": int(n), "n_days": int(len(days)), "basis_abs_mean": round(float(np.mean([abs(e["b0"]) for e in ev_list])), 3), "spr_cross_mean": round(float(np.mean([e["spr0"] for e in ev_list])), 3), "horizons": {}}
    for h in HORIZONS:
        hk = str(h)
        vals = [e for e in ev_list if e["rc"][hk] is not None]
        if not vals:
            continue
        rc = np.array([e["rc"][hk] for e in vals], dtype=np.float64)
        rs = np.array([e["rs"][hk] for e in vals], dtype=np.float64)
        db = np.array([e["db"][hk] for e in vals], dtype=np.float64)
        row: dict[str, Any] = {
            "n": int(len(vals)),
            "ret_cross_rev_bps": round(float(rc.mean()), 3),
            "ret_synth_fol_bps": round(float(rs.mean()), 3),
            "basis_close_bps": round(float(db.mean()), 3),
        }
        if h in DIAG_HORIZONS:
            # Binary win: cross moves strictly in reversion direction (-sign(b0) * (mid_h - mid_0) > 0)
            wins = (rc > 0).astype(np.float64)
            ties = (rc == 0).astype(np.float64)
            losses = (rc < 0).astype(np.float64)
            ev80 = wins * 0.80 - losses * 1.00
            ev90 = wins * 0.90 - losses * 1.00
            # Penalized -0.25 bp strike
            wins_p = (rc > 0.25).astype(np.float64)
            loss_p = (rc < 0.25).astype(np.float64)
            ev80_p = wins_p * 0.80 - loss_p * 1.00
            # Spot net bps (entry at ask/bid, exit at bid/ask = raw_rev - 0.5*(spr0+sprh))
            net_spot = np.array([e["net_spot"][hk] for e in vals], dtype=np.float64)
            # Day-clustered t-stat for EV80
            df_ev = pd.DataFrame({"day": [e["day"] for e in vals], "ev80": ev80})
            g = df_ev.groupby("day")["ev80"].mean()
            t_cl = float(g.mean() / (g.std(ddof=1) / math.sqrt(len(g)))) if (len(g) >= 3 and g.std(ddof=1) > 0) else 0.0
            row.update({
                "wr_pct": round(float(wins.mean() * 100.0), 2),
                "tie_pct": round(float(ties.mean() * 100.0), 2),
                "ev80_pct": round(float(ev80.mean() * 100.0), 2),
                "ev80_pen025_pct": round(float(ev80_p.mean() * 100.0), 2),
                "ev90_pct": round(float(ev90.mean() * 100.0), 2),
                "t_cl_ev80": round(t_cl, 3),
                "net_spot_bps": round(float(net_spot.mean()), 3),
            })
        out["horizons"][hk] = row
    return out


def collect_spreads_for_day(sec: np.ndarray, bid: np.ndarray, ask: np.ndarray, day_start: int, ymd: int, out_dict: dict[str, list[float]]) -> None:
    mid = 0.5 * (bid + ask)
    spr_bps = (ask - bid) / mid * 10_000.0
    sod = sec - day_start
    dt_noon = dt.datetime.fromtimestamp(day_start + 43200, tz=dt.timezone.utc).astimezone(UK_TZ)
    off_uk = int(dt_noon.utcoffset().total_seconds())
    # Windows +/- 120s around 00:00 UTC, 08:00 UTC, 13:00 UTC, 16:00 UK
    for lbl, center_utc in (
        ("0000_UTC", 0),
        ("0800_UTC", 8 * 3600),
        ("1300_UTC", 13 * 3600),
        ("1600_UK", (16 * 3600 - off_uk) % 86400),
    ):
        if lbl == "0000_UTC":
            m = (sod >= 0) & (sod <= 180)
        else:
            m = (sod >= center_utc - 120) & (sod <= center_utc + 120)
        if m.any():
            out_dict[lbl].append(float(np.median(spr_bps[m])))
    # Also overall 08:00-17:00 UK
    uk_sod = (sod + off_uk) % 86400
    m_all = (uk_sod >= 8 * 3600) & (uk_sod < 17 * 3600)
    if m_all.any():
        out_dict["0800_1700_UK"].append(float(np.median(spr_bps[m_all])))


def cache_major_desc_months(sym: str, slug: str, fname: str, wanted_yms: set[str], printed_schema: set[str]) -> None:
    """Downloads a single full ticks parquet for a major FX pair, extracts DESC A5 2023-2026-09 s1 last-quotes, saves monthly .npz, deletes raw parquet."""
    print(f"\n[CACHE MAJOR] {sym} <- {slug}/{fname}", flush=True)
    raw_dir = SHARED_DIR / f"raw_{sym}"
    fp = dl_parquet(slug, fname, raw_dir)
    if fp is None:
        raise FileNotFoundError(f"Failed to download {slug}/{fname}")
    pf = pq.ParquetFile(fp)
    names_raw = pf.schema_arrow.names
    print(f"  [SCHEMA {sym}] {names_raw} rgs={pf.num_row_groups} rows={pf.metadata.num_rows:,}", flush=True)
    printed_schema.add(sym)
    names = {c.lower(): c for c in names_raw}
    tcol = names.get("ts_utc_ns") or names.get("time_utc_ns") or names.get("ts_ns") or names.get("sec_utc") or names.get("time") or names.get("timestamp")
    bcol = names.get("bid") or names.get("bid_close")
    acol = names.get("ask") or names.get("ask_close")
    if not (tcol and bcol and acol):
        raise ValueError(f"Unsupported schema {names_raw} in {fname}")

    ym_buckets: dict[str, list[tuple[np.ndarray, np.ndarray, np.ndarray]]] = {ym: [] for ym in wanted_yms}
    min_sec = int(dt.datetime(2023, 1, 1, tzinfo=dt.timezone.utc).timestamp())
    max_sec = HOLDOUT_APERTURA_UTC_NS // 1_000_000_000
    for rg in range(pf.num_row_groups):
        tbl = pf.read_row_group(rg, columns=[tcol, bcol, acol])
        ts_arr = tbl.column(tcol).to_numpy(zero_copy_only=False)
        if np.issubdtype(ts_arr.dtype, np.datetime64):
            sec = ts_arr.astype("datetime64[s]").astype(np.int64)
        else:
            ti = ts_arr.astype(np.int64)
            if len(ti) == 0:
                continue
            v0 = abs(int(ti[0]))
            if v0 > 10**16:
                sec = ti // 1_000_000_000
            elif v0 > 10**13:
                sec = ti // 1_000_000
            elif v0 > 10**11:
                sec = ti // 1_000
            else:
                sec = ti
        # Quick skip row-group outside 2023-2026-09
        if len(sec) == 0 or int(sec[-1]) < min_sec or int(sec[0]) >= max_sec:
            continue
        bid = tbl.column(bcol).to_numpy(zero_copy_only=False).astype(np.float64)
        ask = tbl.column(acol).to_numpy(zero_copy_only=False).astype(np.float64)
        sod = sec % 86400
        # Keep 06:45..17:15 UTC (covers 08:00-17:00 UK in both GMT and BST)
        m = (sec >= min_sec) & (sec < max_sec) & (sod >= 6 * 3600 + 45 * 60) & (sod < 17 * 3600 + 15 * 60) & (bid > 0) & (ask >= bid) & np.isfinite(bid) & np.isfinite(ask)
        if not m.any():
            continue
        sec, bid, ask = sec[m], bid[m], ask[m]
        # Reduce to 1s last-quote immediately inside row-group
        keep_last = np.r_[sec[:-1] != sec[1:], True]
        sec, bid, ask = sec[keep_last], bid[keep_last], ask[keep_last]
        dts = pd.to_datetime(sec, unit="s", utc=True)
        yms = (dts.year * 100 + dts.month).to_numpy(np.int64)
        for ymi in np.unique(yms):
            ym_s = str(int(ymi))
            if ym_s not in ym_buckets:
                continue
            mm = yms == ymi
            ym_buckets[ym_s].append((sec[mm], bid[mm], ask[mm]))
    saved = 0
    for ym_s, chunks in ym_buckets.items():
        if not chunks:
            continue
        sec = np.concatenate([c[0] for c in chunks])
        bid = np.concatenate([c[1] for c in chunks])
        ask = np.concatenate([c[2] for c in chunks])
        order = np.argsort(sec, kind="mergesort")
        sec, bid, ask = sec[order], bid[order], ask[order]
        keep_last = np.r_[sec[:-1] != sec[1:], True]
        np.savez(CACHE_DIR / f"{sym}_{ym_s}.npz", sec=sec[keep_last], bid=bid[keep_last], ask=ask[keep_last])
        saved += 1
    print(f"  [CACHE {sym}] saved {saved}/{len(wanted_yms)} DESC months; deleting raw parquet", flush=True)
    try:
        fp.unlink()
    except OSError:
        pass
    del ym_buckets
    gc.collect()


def main() -> None:
    t0 = time.time()
    print("=== E0 D: Lag triangular FX al segundo (DESC A5, 2023-2026-09) ===", flush=True)
    months = desc_months_2326()
    wanted_yms = set(months)
    print(f"DESC A5 months (2023-2026-09): {len(months)} -> {months[0]}..{months[-1]}", flush=True)

    printed_schema: set[str] = set()
    # Step 1: cache DESC A5 months for the 3 major FX pairs from their full ticks parquets
    for sym, (slug, fname) in MAJOR_SPECS.items():
        cache_major_desc_months(sym, slug, fname, wanted_yms, printed_schema)

    # Accumulators per (mode, triangle)
    modes = ("exact_1s", "ffill_15s")
    dist_samples: dict[tuple[str, str], dict[str, list[np.ndarray]]] = {
        (md, cr): {"b_abs": [], "spr": []} for md in modes for cr, _, _, _ in TRIANGLES
    }
    stats_counts: dict[tuple[str, str], dict[str, int]] = {
        (md, cr): {"n_sec": 0, "n_gt_spr05": 0, "n_gt_full3": 0} for md in modes for cr, _, _, _ in TRIANGLES
    }
    events_p99: dict[tuple[str, str], list[dict[str, Any]]] = {(md, cr): [] for md in modes for cr, _, _, _ in TRIANGLES}
    events_fix15: dict[tuple[str, str], list[dict[str, Any]]] = {(md, cr): [] for md in modes for cr, _, _, _ in TRIANGLES}
    events_plc: dict[tuple[str, str], list[dict[str, Any]]] = {(md, cr): [] for md in modes for cr, _, _, _ in TRIANGLES}
    prev_p99: dict[tuple[str, str], float | None] = {(md, cr): None for md in modes for cr, _, _, _ in TRIANGLES}
    prev_p50: dict[tuple[str, str], float | None] = {(md, cr): None for md in modes for cr, _, _, _ in TRIANGLES}

    # Auxiliary Lane C real spreads
    spread_acc: dict[str, dict[str, list[float]]] = {
        p: {k: [] for k in ("0000_UTC", "0800_UTC", "1300_UTC", "1600_UK", "0800_1700_UK")}
        for p in ("GBPJPY", "EURJPY", "EURGBP")
    }

    n_months_ok = 0
    for ym in months:
        print(f"\n--- Month {ym} ---", flush=True)
        pair_data: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
        ok_all = True
        for sym in MAJOR_SPECS:
            npz_p = CACHE_DIR / f"{sym}_{ym}.npz"
            if not npz_p.exists():
                print(f"  [MISS MAJOR] {sym} {ym}", flush=True)
                ok_all = False
                continue
            z = np.load(npz_p)
            pair_data[sym] = (z["sec"], z["bid"], z["ask"])
        for sym, (slug, pat) in CROSS_SPECS.items():
            fp = dl_parquet(slug, pat.format(ym=ym), SHARED_DIR / sym)
            if fp is None:
                print(f"  [MISS CROSS] {sym} {ym}", flush=True)
                ok_all = False
                continue
            arr = read_s1_arrays(fp, printed_schema)
            if arr is None:
                ok_all = False
                continue
            pair_data[sym] = arr
            try:
                fp.unlink()
            except OSError:
                pass
        if not ok_all or len(pair_data) < 6:
            print(f"  [SKIP MONTH] {ym} got {list(pair_data.keys())}", flush=True)
            del pair_data
            gc.collect()
            continue

        n_months_ok += 1
        # Partition indices by UTC day
        day_maps: dict[str, dict[int, tuple[int, int]]] = {}
        all_days_sets = []
        for sym, (sec, _, _) in pair_data.items():
            di = sec // 86400
            cuts = np.flatnonzero(np.diff(di)) + 1
            starts, ends = np.r_[0, cuts], np.r_[cuts, len(di)]
            dmap = {int(di[s]): (int(s), int(e)) for s, e in zip(starts, ends)}
            day_maps[sym] = dmap
            all_days_sets.append(set(dmap.keys()))
        common_days = sorted(set.intersection(*all_days_sets))

        for di in common_days:
            day_start = di * 86400
            d_obj = dt.datetime.fromtimestamp(day_start, tz=dt.timezone.utc)
            if d_obj.weekday() >= 5:
                continue
            ymd = int(d_obj.strftime("%Y%m%d"))
            wmask = uk_window_mask(day_start)

            # Aux spreads (Lane C debt)
            for sym in ("GBPJPY", "EURJPY", "EURGBP"):
                s, e = day_maps[sym][di]
                sec_d, bid_d, ask_d = pair_data[sym]
                collect_spreads_for_day(sec_d[s:e], bid_d[s:e], ask_d[s:e], day_start, ymd, spread_acc[sym])

            for md, max_stale in (("exact_1s", 0), ("ffill_15s", 15)):
                grids: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
                for sym in ALL_PAIRS:
                    s, e = day_maps[sym][di]
                    sec_d, bid_d, ask_d = pair_data[sym]
                    grids[sym] = ffill_to_grid(sec_d[s:e], bid_d[s:e], ask_d[s:e], day_start, max_stale)

                for cr, l1, l2, op in TRIANGLES:
                    bc, ac, vc = grids[cr]
                    b1, a1, v1 = grids[l1]
                    b2, a2, v2 = grids[l2]
                    valid = wmask & vc & v1 & v2
                    if int(valid.sum()) < 200:
                        continue
                    mc = 0.5 * (bc + ac)
                    m1 = 0.5 * (b1 + a1)
                    m2 = 0.5 * (b2 + a2)
                    ms = (m1 * m2) if op == "mul" else (m1 / m2)
                    b_bps = (mc / ms - 1.0) * 10_000.0
                    spr_c = (ac - bc) / mc * 10_000.0
                    spr_1 = (a1 - b1) / m1 * 10_000.0
                    spr_2 = (a2 - b2) / m2 * 10_000.0
                    spr_3 = spr_c + spr_1 + spr_2

                    bv = np.abs(b_bps[valid])
                    sv = spr_c[valid]
                    s3v = spr_3[valid]
                    st = stats_counts[(md, cr)]
                    st["n_sec"] += int(len(bv))
                    st["n_gt_spr05"] += int((bv > sv + 0.5).sum())
                    st["n_gt_full3"] += int((bv > s3v).sum())
                    # Subsample 1/30 for quantile estimation (memory bounded, unbiased)
                    dist_samples[(md, cr)]["b_abs"].append(bv[::30].astype(np.float32))
                    dist_samples[(md, cr)]["spr"].append(sv[::30].astype(np.float32))

                    # Causal events using previous day's rolling p99 / p50
                    p99_prev = prev_p99[(md, cr)]
                    p50_prev = prev_p50[(md, cr)]

                    def record_ev(mask_ev: np.ndarray, dest: list[dict[str, Any]]) -> None:
                        idxs = sample_events_cooldown(mask_ev & valid, cooldown=300)
                        for t in idxs:
                            if t + 300 >= 86400:
                                continue
                            b0 = float(b_bps[t])
                            sgn = -1.0 if b0 > 0 else 1.0  # reversion direction on cross
                            mc0, ms0, spr0 = float(mc[t]), float(ms[t]), float(spr_c[t])
                            rc_d, rs_d, db_d, ns_d = {}, {}, {}, {}
                            for h in HORIZONS:
                                hk = str(h)
                                th = t + h
                                if valid[th]:
                                    mch, msh, sprh = float(mc[th]), float(ms[th]), float(spr_c[th])
                                    rev_bps = sgn * (mch / mc0 - 1.0) * 10_000.0
                                    rc_d[hk] = rev_bps
                                    rs_d[hk] = (-sgn) * (msh / ms0 - 1.0) * 10_000.0
                                    db_d[hk] = (-sgn) * (float(b_bps[th]) - b0)
                                    ns_d[hk] = rev_bps - 0.5 * (spr0 + sprh)
                                else:
                                    rc_d[hk] = rs_d[hk] = db_d[hk] = ns_d[hk] = None
                            dest.append({"day": ymd, "b0": b0, "spr0": spr0, "rc": rc_d, "rs": rs_d, "db": db_d, "net_spot": ns_d})

                    if p99_prev is not None and p50_prev is not None:
                        record_ev(np.abs(b_bps) > p99_prev, events_p99[(md, cr)])
                        record_ev(np.abs(b_bps) <= p50_prev, events_plc[(md, cr)])
                    record_ev(np.abs(b_bps) > 1.5, events_fix15[(md, cr)])

                    # Update causal thresholds STRICTLY after finishing this day
                    prev_p99[(md, cr)] = float(np.percentile(bv, 99.0))
                    prev_p50[(md, cr)] = float(np.percentile(bv, 50.0))

        del pair_data, day_maps
        gc.collect()

    print(f"\n=== SUMMARY (months_ok={n_months_ok}/{len(months)}) ===", flush=True)
    tri_out: dict[str, Any] = {}
    for md in modes:
        for cr, l1, l2, op in TRIANGLES:
            key = f"{cr}_{md}"
            b_arr = np.concatenate(dist_samples[(md, cr)]["b_abs"]) if dist_samples[(md, cr)]["b_abs"] else np.array([], np.float32)
            s_arr = np.concatenate(dist_samples[(md, cr)]["spr"]) if dist_samples[(md, cr)]["spr"] else np.array([], np.float32)
            st = stats_counts[(md, cr)]
            ns = max(st["n_sec"], 1)
            dist_info = {
                "n_sec": st["n_sec"],
                "pct_gt_spr_plus_05": round(st["n_gt_spr05"] / ns * 100.0, 4),
                "pct_gt_full_3legs": round(st["n_gt_full3"] / ns * 100.0, 4),
                "b_abs_p50": round(float(np.percentile(b_arr, 50)), 3) if len(b_arr) else None,
                "b_abs_p95": round(float(np.percentile(b_arr, 95)), 3) if len(b_arr) else None,
                "b_abs_p99": round(float(np.percentile(b_arr, 99)), 3) if len(b_arr) else None,
                "b_abs_p999": round(float(np.percentile(b_arr, 99.9)), 3) if len(b_arr) else None,
                "spr_cross_mean_bps": round(float(s_arr.mean()), 3) if len(s_arr) else None,
                "spr_cross_p50_bps": round(float(np.percentile(s_arr, 50)), 3) if len(s_arr) else None,
            }
            ev_p99 = eval_events(events_p99[(md, cr)], "causal_p99")
            ev_f15 = eval_events(events_fix15[(md, cr)], "abs_gt_1p5bp")
            ev_pl = eval_events(events_plc[(md, cr)], "placebo_le_p50")
            tri_out[key] = {"dist": dist_info, "causal_p99": ev_p99, "abs_gt_1p5bp": ev_f15, "placebo_le_p50": ev_pl}
            print(f"\n[{key}] sec={dist_info['n_sec']:,} spr={dist_info['spr_cross_mean_bps']}bp b_p50/95/99/99.9={dist_info['b_abs_p50']}/{dist_info['b_abs_p95']}/{dist_info['b_abs_p99']}/{dist_info['b_abs_p999']} >spr+0.5={dist_info['pct_gt_spr_plus_05']}% >3legs={dist_info['pct_gt_full_3legs']}%", flush=True)
            for ev_lbl, ev_obj in (("p99", ev_p99), ("gt1.5", ev_f15), ("PLC", ev_pl)):
                if ev_obj["n"] == 0:
                    continue
                h5 = ev_obj["horizons"].get("5", {})
                h60 = ev_obj["horizons"].get("60", {})
                h300 = ev_obj["horizons"].get("300", {})
                print(f"  {ev_lbl:5s} n={ev_obj['n']:4d}({ev_obj['n_days']:3d}d) | +5s rev={h5.get('ret_cross_rev_bps')} WR={h5.get('wr_pct')}% EV80={h5.get('ev80_pct')}% pen={h5.get('ev80_pen025_pct')}% spot={h5.get('net_spot_bps')} | +60s rev={h60.get('ret_cross_rev_bps')} EV80={h60.get('ev80_pct')}% | +300s rev={h300.get('ret_cross_rev_bps')} EV80={h300.get('ev80_pct')}%", flush=True)

    # Aux spreads summary
    aux_spreads: dict[str, Any] = {}
    print("\n--- AUX CARRIL C: REAL BID/ASK SPREADS (bps, DESC 2023-2026-09) ---", flush=True)
    for sym, buckets in spread_acc.items():
        aux_spreads[sym] = {}
        row_s = []
        for k, vals in buckets.items():
            if vals:
                aux_spreads[sym][k] = {"n_days": len(vals), "mean_bps": round(float(np.mean(vals)), 3), "med_bps": round(float(np.median(vals)), 3)}
                row_s.append(f"{k}={aux_spreads[sym][k]['mean_bps']}(med {aux_spreads[sym][k]['med_bps']})")
        print(f"  {sym}: " + " | ".join(row_s), flush=True)

    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "particion": "SOLO DESC A5 (< 2026-09-30T22:00:00Z); CERO REP/HOLDOUT",
        "months_used": months,
        "months_ok": n_months_ok,
        "elapsed_s": round(time.time() - t0, 1),
        "triangulos": tri_out,
        "spreads_reales_bps": aux_spreads,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"WROTE {OUT_JSON} ({OUT_JSON.stat().st_size:,} B) in {payload['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
