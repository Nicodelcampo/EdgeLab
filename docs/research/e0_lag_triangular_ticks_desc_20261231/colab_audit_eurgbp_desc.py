#!/usr/bin/env python3
"""Colab Audit (Study 2): Auditoría quirúrgica DESC de EURGBP |b(t)| > 1.5 pb (exact_1s).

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

SHARED = Path("/content/shared_eurgbp")
CACHE = Path("/content/maj_cache_eg")
SHARED.mkdir(parents=True, exist_ok=True)
CACHE.mkdir(parents=True, exist_ok=True)
OUT_JSON = Path("/content/audit_eurgbp_desc.json")
CAL_PATH = Path("/content/calendario_usd_tier1.csv")

HOLDOUT_APERTURA_UTC_NS = 1_790_805_600_000_000_000
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}
UK_TZ = ZoneInfo("Europe/London")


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
        return None
    zf = local_dir / f"{base}.zip"
    if zf.exists():
        with zipfile.ZipFile(zf, "r") as z:
            z.extractall(local_dir)
        zf.unlink()
    found = list(local_dir.rglob(base))
    return found[0] if found else None


def cache_major(sym: str, slug: str, fname: str, wanted_yms: set[str]) -> None:
    print(f"  [CACHE] {sym}", flush=True)
    fp = dl_parquet(slug, fname, SHARED / f"raw_{sym}")
    if fp is None:
        raise FileNotFoundError(f"Missing {slug}/{fname}")
    pf = pq.ParquetFile(fp)
    names = {c.lower(): c for c in pf.schema_arrow.names}
    tcol = names.get("time_utc_ns") or names.get("ts_utc_ns") or names.get("timestamp")
    bcol, acol = names["bid"], names["ask"]
    buckets: dict[str, list] = {ym: [] for ym in wanted_yms}
    min_sec = int(dt.datetime(2023, 1, 1, tzinfo=dt.timezone.utc).timestamp())
    max_sec = HOLDOUT_APERTURA_UTC_NS // 1_000_000_000
    for rg in range(pf.num_row_groups):
        tbl = pf.read_row_group(rg, columns=[tcol, bcol, acol])
        ts_arr = tbl.column(tcol).to_numpy(zero_copy_only=False)
        sec = ts_arr.astype("datetime64[s]").astype(np.int64) if np.issubdtype(ts_arr.dtype, np.datetime64) else (ts_arr.astype(np.int64) // 1_000_000_000)
        if len(sec) == 0 or int(sec[-1]) < min_sec or int(sec[0]) >= max_sec:
            continue
        bid = tbl.column(bcol).to_numpy(zero_copy_only=False).astype(np.float64)
        ask = tbl.column(acol).to_numpy(zero_copy_only=False).astype(np.float64)
        sod = sec % 86400
        m = (sec >= min_sec) & (sec < max_sec) & (sod >= 6 * 3600 + 45 * 60) & (sod < 17 * 3600 + 15 * 60) & (bid > 0) & (ask >= bid)
        if not m.any():
            continue
        sec, bid, ask = sec[m], bid[m], ask[m]
        kl = np.r_[sec[:-1] != sec[1:], True]
        sec, bid, ask = sec[kl], bid[kl], ask[kl]
        dts = pd.to_datetime(sec, unit="s", utc=True)
        yms = (dts.year * 100 + dts.month).to_numpy(np.int64)
        for ymi in np.unique(yms):
            yms_str = str(int(ymi))
            if yms_str in buckets:
                mm = yms == ymi
                buckets[yms_str].append((sec[mm], bid[mm], ask[mm]))
    for ym_s, chunks in buckets.items():
        if not chunks:
            continue
        sec = np.concatenate([c[0] for c in chunks])
        bid = np.concatenate([c[1] for c in chunks])
        ask = np.concatenate([c[2] for c in chunks])
        order = np.argsort(sec, kind="mergesort")
        sec, bid, ask = sec[order], bid[order], ask[order]
        kl = np.r_[sec[:-1] != sec[1:], True]
        np.savez(CACHE / f"{sym}_{ym_s}.npz", sec=sec[kl], bid=bid[kl], ask=ask[kl])
    try:
        fp.unlink()
    except OSError:
        pass
    del buckets
    gc.collect()


def read_eurgbp_s1(fp: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    pf = pq.ParquetFile(fp)
    tbl = pf.read(columns=["time_utc_ns", "bid", "ask"])
    sec = tbl.column("time_utc_ns").to_numpy(zero_copy_only=False).astype(np.int64) // 1_000_000_000
    bid = tbl.column("bid").to_numpy(zero_copy_only=False).astype(np.float64)
    ask = tbl.column("ask").to_numpy(zero_copy_only=False).astype(np.float64)
    m = (sec < HOLDOUT_APERTURA_UTC_NS // 1_000_000_000) & (bid > 0) & (ask >= bid)
    sec, bid, ask = sec[m], bid[m], ask[m]
    kl = np.r_[sec[:-1] != sec[1:], True]
    return sec[kl], bid[kl], ask[kl]


def summarize(rows: list[dict[str, Any]], key: str) -> dict[str, Any]:
    vals = [r for r in rows if r.get(key) is not None]
    if not vals:
        return {"n": 0}
    rc = np.array([r[key] for r in vals], dtype=np.float64)
    wins = (rc > 0).astype(np.float64)
    ties = (rc == 0).astype(np.float64)
    loss = (rc < 0).astype(np.float64)
    ev80 = wins * 0.80 - loss
    ev90 = wins * 0.90 - loss
    wp = (rc > 0.25).astype(np.float64)
    lp = (rc < 0.25).astype(np.float64)
    ev80_p = wp * 0.80 - lp
    df = pd.DataFrame({"day": [r["day"] for r in vals], "ev80": ev80})
    g = df.groupby("day")["ev80"].mean()
    t_cl = float(g.mean() / (g.std(ddof=1) / math.sqrt(len(g)))) if (len(g) >= 3 and g.std(ddof=1) > 0) else 0.0
    return {
        "n": int(len(vals)),
        "n_days": int(len(g)),
        "rc_bps": round(float(rc.mean()), 3),
        "wr_pct": round(float(wins.mean() * 100.0), 2),
        "tie_pct": round(float(ties.mean() * 100.0), 2),
        "ev80_pct": round(float(ev80.mean() * 100.0), 2),
        "ev80_pen025_pct": round(float(ev80_p.mean() * 100.0), 2),
        "ev90_pct": round(float(ev90.mean() * 100.0), 2),
        "t_cl_ev80": round(t_cl, 3),
    }


def main() -> None:
    t0 = time.time()
    print("=== AUDIT DESC (Study 2): EURGBP |b(t)| > 1.5 pb ===", flush=True)
    months = desc_months_2326()
    wanted = set(months)

    # Load Tier-1 USD event timestamps (strictly < 2026-10-01)
    cal = pd.read_csv(CAL_PATH)
    ev_sec = (pd.to_datetime(cal["ts_utc"], utc=True).astype("int64") // 1_000_000_000).to_numpy()
    ev_sec = np.sort(ev_sec[ev_sec < HOLDOUT_APERTURA_UTC_NS // 1_000_000_000])
    print(f"Loaded {len(ev_sec)} Tier-1 USD timestamps pre-HD", flush=True)

    cache_major("EURUSD", "nicolasbuttaro/edgelab-dukascopy-6e-eurusd", "EURUSD_ticks.parquet", wanted)
    cache_major("GBPUSD", "nicolasbuttaro/edgelab-dukascopy-6b-gbpusd", "GBPUSD_ticks.parquet", wanted)

    events: list[dict[str, Any]] = []
    for ym in months:
        fp = dl_parquet("nicolasbuttaro/edgelab-forex-eurgbp-ticks-2326-20261231", f"s1_{ym}.parquet", SHARED / "EURGBP")
        if fp is None or not (CACHE / f"EURUSD_{ym}.npz").exists() or not (CACHE / f"GBPUSD_{ym}.npz").exists():
            continue
        eg = read_eurgbp_s1(fp)
        eu_z = np.load(CACHE / f"EURUSD_{ym}.npz")
        gu_z = np.load(CACHE / f"GBPUSD_{ym}.npz")
        eu = (eu_z["sec"], eu_z["bid"], eu_z["ask"])
        gu = (gu_z["sec"], gu_z["bid"], gu_z["ask"])
        try:
            fp.unlink()
        except OSError:
            pass

        dmaps = {}
        sets = []
        for nm, (s_arr, _, _) in (("EG", eg), ("EU", eu), ("GU", gu)):
            di = s_arr // 86400
            cuts = np.flatnonzero(np.diff(di)) + 1
            st, en = np.r_[0, cuts], np.r_[cuts, len(di)]
            dmap = {int(di[a]): (int(a), int(b)) for a, b in zip(st, en)}
            dmaps[nm] = dmap
            sets.append(set(dmap))
        for di in sorted(set.intersection(*sets)):
            day_start = di * 86400
            d_obj = dt.datetime.fromtimestamp(day_start, tz=dt.timezone.utc)
            if d_obj.weekday() >= 5:
                continue
            ymd = int(d_obj.strftime("%Y%m%d"))
            yr = int(ymd // 10000)
            off_uk = int(dt.datetime.fromtimestamp(day_start + 43200, tz=dt.timezone.utc).astimezone(UK_TZ).utcoffset().total_seconds())
            sod = np.arange(86400, dtype=np.int32)
            uk_sod = (sod + off_uk) % 86400
            wmask = (uk_sod >= 8 * 3600) & (uk_sod < 17 * 3600) & ~((uk_sod >= 15 * 3600 + 45 * 60) & (uk_sod < 16 * 3600 + 15 * 60))

            grids = {}
            for nm, (sa, ba, aa) in (("EG", eg), ("EU", eu), ("GU", gu)):
                a, b = dmaps[nm][di]
                sd = sa[a:b] - day_start
                ok = (sd >= 0) & (sd < 86400)
                sd, bb, ab = sd[ok], ba[a:b][ok], aa[a:b][ok]
                bg = np.full(86400, np.nan)
                ag = np.full(86400, np.nan)
                vg = np.zeros(86400, dtype=bool)
                bg[sd], ag[sd], vg[sd] = bb, ab, True
                grids[nm] = (bg, ag, vg)

            bc, ac, vc = grids["EG"]
            b1, a1, v1 = grids["EU"]
            b2, a2, v2 = grids["GU"]
            valid = wmask & vc & v1 & v2
            mc = 0.5 * (bc + ac)
            ms = (0.5 * (b1 + a1)) / (0.5 * (b2 + a2))
            b_bps = (mc / ms - 1.0) * 10_000.0
            spr_c = (ac - bc) / mc * 10_000.0

            # Also build lightly forward-filled EG mid (<=5s) solely for measuring exit prices cleanly across latencies
            idx_last = np.maximum.accumulate(np.where(vc, sod, -1))
            eg_ok5 = (idx_last >= 0) & ((sod - idx_last) <= 5)
            eg_mid5 = np.where(eg_ok5, mc[np.where(idx_last >= 0, idx_last, 0)], np.nan)
            eg_spr5 = np.where(eg_ok5, spr_c[np.where(idx_last >= 0, idx_last, 0)], np.nan)

            idxs = np.flatnonzero(valid & (np.abs(b_bps) > 1.5))
            if len(idxs) == 0:
                continue
            picked = [int(idxs[0])]
            for x in idxs[1:]:
                if int(x) - picked[-1] >= 300:
                    picked.append(int(x))

            for t in picked:
                if t + 310 >= 86400:
                    continue
                b0 = float(b_bps[t])
                sgn = -1.0 if b0 > 0 else 1.0
                ts_utc = day_start + t
                pos = int(np.searchsorted(ev_sec, ts_utc))
                d_ev = min(
                    abs(ts_utc - int(ev_sec[pos])) if pos < len(ev_sec) else 999999,
                    abs(ts_utc - int(ev_sec[pos - 1])) if pos > 0 else 999999,
                )
                row: dict[str, Any] = {
                    "day": ymd,
                    "year": yr,
                    "uk_hour": int(uk_sod[t] // 3600),
                    "b0": round(b0, 3),
                    "spr0": round(float(spr_c[t]), 3),
                    "news_5m": bool(d_ev <= 300),
                    "news_15m": bool(d_ev <= 900),
                    "d_ev_s": int(d_ev),
                }
                for lat in (0, 1, 2, 3, 5):
                    te = t + lat
                    if not eg_ok5[te]:
                        for h in (60, 300):
                            row[f"l{lat}_h{h}"] = None
                        continue
                    px_e = float(eg_mid5[te])
                    row[f"spr_l{lat}"] = round(float(eg_spr5[te]), 3)
                    for h in (60, 300):
                        tx = te + h
                        if eg_ok5[tx]:
                            row[f"l{lat}_h{h}"] = round(sgn * (float(eg_mid5[tx]) / px_e - 1.0) * 10_000.0, 4)
                        else:
                            row[f"l{lat}_h{h}"] = None
                events.append(row)

    sprs = np.array([e["spr0"] for e in events], dtype=np.float64)
    hr_counts: dict[str, int] = {}
    for e in events:
        hk = f"{e['uk_hour']:02d}"
        hr_counts[hk] = hr_counts.get(hk, 0) + 1

    res = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "particion": "SOLO DESC A5 (2023-03..2026-07)",
        "elapsed_s": round(time.time() - t0, 1),
        "n_events": len(events),
        "spr0_quantiles_bps": {
            "p25": round(float(np.percentile(sprs, 25)), 3),
            "p50": round(float(np.percentile(sprs, 50)), 3),
            "p75": round(float(np.percentile(sprs, 75)), 3),
            "p90": round(float(np.percentile(sprs, 90)), 3),
            "max": round(float(np.max(sprs)), 3),
        } if len(sprs) else {},
        "uk_hour_counts": dict(sorted(hr_counts.items())),
        "latency_sweep": {
            f"lat{lat}_h{h}": summarize(events, f"l{lat}_h{h}")
            for h in (60, 300) for lat in (0, 1, 2, 3, 5)
        },
        "ea_la_h60": {
            "ea_2023_2024_l0": summarize([e for e in events if e["year"] <= 2024], "l0_h60"),
            "la_2025_2026_l0": summarize([e for e in events if e["year"] >= 2025], "l0_h60"),
            "ea_2023_2024_l2": summarize([e for e in events if e["year"] <= 2024], "l2_h60"),
            "la_2025_2026_l2": summarize([e for e in events if e["year"] >= 2025], "l2_h60"),
            "ev_yr_l0": summarize([e for e in events if e["year"] % 2 == 0], "l0_h60"),
            "od_yr_l0": summarize([e for e in events if e["year"] % 2 == 1], "l0_h60"),
        },
        "by_year_l0_h60": {str(y): summarize([e for e in events if e["year"] == y], "l0_h60") for y in (2023, 2024, 2025, 2026)},
        "news_split_h60": {
            "news_5m_l0": summarize([e for e in events if e["news_5m"]], "l0_h60"),
            "no_news_5m_l0": summarize([e for e in events if not e["news_5m"]], "l0_h60"),
            "news_5m_l2": summarize([e for e in events if e["news_5m"]], "l2_h60"),
            "no_news_5m_l2": summarize([e for e in events if not e["news_5m"]], "l2_h60"),
            "news_15m_l0": summarize([e for e in events if e["news_15m"]], "l0_h60"),
            "no_news_15m_l0": summarize([e for e in events if not e["news_15m"]], "l0_h60"),
        },
        "spr_split_h60": {
            "spr_le_15_l0": summarize([e for e in events if e["spr0"] <= 1.5], "l0_h60"),
            "spr_15_30_l0": summarize([e for e in events if 1.5 < e["spr0"] <= 3.0], "l0_h60"),
            "spr_gt_30_l0": summarize([e for e in events if e["spr0"] > 3.0], "l0_h60"),
            "spr_gt_30_l2": summarize([e for e in events if e["spr0"] > 3.0], "l2_h60"),
        },
    }
    OUT_JSON.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(f"\nEURGBP audit n={len(events)} | spr0={res['spr0_quantiles_bps']} | hrs={res['uk_hour_counts']}", flush=True)
    for k, v in res["latency_sweep"].items():
        if v["n"]:
            print(f"  {k:10s}: n={v['n']:3d} rc={v['rc_bps']:+.3f} WR={v['wr_pct']}% EV80={v['ev80_pct']:+.2f}% pen={v['ev80_pen025_pct']:+.2f}% t={v['t_cl_ev80']:+.2f}", flush=True)
    print("--- EA/LA h60 ---", flush=True)
    for k, v in res["ea_la_h60"].items():
        print(f"  {k:16s}: {v}", flush=True)
    print("--- NEWS SPLIT h60 ---", flush=True)
    for k, v in res["news_split_h60"].items():
        print(f"  {k:16s}: {v}", flush=True)
    print("--- SPR SPLIT h60 ---", flush=True)
    for k, v in res["spr_split_h60"].items():
        print(f"  {k:16s}: {v}", flush=True)
    print(f"WROTE {OUT_JSON} ({OUT_JSON.stat().st_size:,} B) in {res['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
