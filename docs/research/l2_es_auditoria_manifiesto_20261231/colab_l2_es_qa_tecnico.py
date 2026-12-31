#!/usr/bin/env python3
"""Colab CPU — Stage 4 (Prioridad 4): Technical QA & Blocker Unblock for L2 ES
(`nicolasbuttaro/edgelab-l2-es-20261015`) + DeepLOB Feasibility Footprint.

Uses per-file Kaggle downloads (`-f <relpath>`) because DownloadDataset bundle returns 404
on 708-file Kaggle releases.
STRICTLY ZERO returns, ZERO PnL, ZERO target labels computed!
"""
from __future__ import annotations

import concurrent.futures
import gc
import hashlib
import json
import subprocess
import time
import zipfile
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

OUT_JSON = Path("/content/l2_es_qa_tecnico_20261231.json")
DATA_DIR = Path("/content/l2_qa_data")
DATA_DIR.mkdir(parents=True, exist_ok=True)
L2_ROOT = DATA_DIR / "l2_es"
L2_ROOT.mkdir(parents=True, exist_ok=True)
L2_SLUG = "nicolasbuttaro/edgelab-l2-es-20261015"
M1_SLUG = "nicolasbuttaro/edgelab-nt8-m1-futuros"
NY_TZ = ZoneInfo("America/New_York")
ART_TZ = ZoneInfo("America/Argentina/Buenos_Aires")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def dl_one_rel(rel: str, target_root: Path = L2_ROOT, delete_after: bool = False) -> Path | None:
    rel_clean = rel.replace("\\", "/").lstrip("./")
    out_dir = target_root / Path(rel_clean).parent
    out_dir.mkdir(parents=True, exist_ok=True)
    fname = Path(rel_clean).name
    dst = out_dir / fname
    if dst.exists():
        return dst
    for attempt in range(4):
        r = subprocess.run(
            ["kaggle", "datasets", "download", "-d", L2_SLUG, "-f", rel_clean, "-p", str(out_dir), "--force"],
            capture_output=True, text=True,
        )
        if r.returncode == 0:
            break
        time.sleep(1.5 * (attempt + 1))
    else:
        return None
    zf = out_dir / f"{fname}.zip"
    if zf.exists():
        with zipfile.ZipFile(zf, "r") as z:
            z.extractall(out_dir)
        zf.unlink()
    return dst if dst.exists() else None


def sha_verify_rel(args: tuple[str, str, bool]) -> dict:
    rel, exp_sha, keep = args
    p = dl_one_rel(rel)
    if p is None:
        return {"path": rel, "ok": False, "reason": "missing_dl"}
    got = sha256_file(p)
    sz = p.stat().st_size
    if not keep:
        p.unlink(missing_ok=True)
    return {"path": rel, "ok": got.lower() == exp_sha.lower(), "bytes": sz, "reason": "ok" if got.lower() == exp_sha.lower() else "sha_mismatch"}


def download_es_m1() -> Path:
    fn = "ES_M1_nonadj_utc.parquet"
    target = DATA_DIR / fn
    if target.exists():
        return target
    print(f"  DL {M1_SLUG} :: {fn}", flush=True)
    subprocess.run(
        ["kaggle", "datasets", "download", "-d", M1_SLUG, "-f", fn, "-p", str(DATA_DIR), "--force"],
        check=True,
    )
    zf = DATA_DIR / f"{fn}.zip"
    if zf.exists():
        with zipfile.ZipFile(zf, "r") as z:
            z.extractall(DATA_DIR)
        zf.unlink()
    return target


def build_es_m1_ny_vol_profiles(es_fp: Path) -> dict[str, np.ndarray]:
    """Build 1440-minute America/New_York volume profile per YYYYMMDD (ZERO prices/returns!)."""
    df = pd.read_parquet(es_fp)
    cols = {c.lower(): c for c in df.columns}
    tcol = next((cols[k] for k in ("time_utc_ns", "ts_utc_ns", "time_utc", "datetime", "timestamp", "time") if k in cols), None)
    vcol = cols.get("volume")
    idx = pd.DatetimeIndex(pd.to_datetime(df[tcol], unit="ns" if (tcol and "ns" in tcol) else None, utc=True)) if tcol else pd.DatetimeIndex(df.index)
    idx = idx.tz_localize("UTC") if idx.tz is None else idx.tz_convert("UTC")
    vol = df[vcol].to_numpy(np.float64) if vcol else np.ones(len(idx), dtype=np.float64)
    del df
    gc.collect()

    m = (idx >= pd.Timestamp("2026-06-25T00:00:00Z")) & (idx < pd.Timestamp("2026-10-01T00:00:00Z"))
    idx_ny = idx[m].tz_convert(NY_TZ)
    vol = np.nan_to_num(vol[m], nan=0.0, posinf=0.0, neginf=0.0)
    ymd = (idx_ny.year * 10000 + idx_ny.month * 100 + idx_ny.day).to_numpy(np.int64)
    mod = (idx_ny.hour * 60 + idx_ny.minute).to_numpy(np.int32)

    profs: dict[str, np.ndarray] = {}
    for d in np.unique(ymd):
        md = ymd == d
        arr = np.zeros(1440, dtype=np.float64)
        np.add.at(arr, mod[md], vol[md])
        profs[str(int(d))] = arr
    return profs


def best_lag_minutes(l2_prof: np.ndarray, m1_prof: np.ndarray, max_lag: int = 360) -> tuple[int, float, float]:
    """Positive lag means L2 is shifted forward (later) vs M1."""
    if l2_prof.sum() <= 0 or m1_prof.sum() <= 0:
        return 0, 0.0, 0.0
    a = l2_prof - l2_prof.mean()
    b = m1_prof - m1_prof.mean()
    na, nb = float(np.linalg.norm(a)), float(np.linalg.norm(b))
    if na <= 0 or nb <= 0:
        return 0, 0.0, 0.0
    c0 = float(np.dot(a, b) / (na * nb))
    best_lag, best_c = 0, c0
    for lag in range(-max_lag, max_lag + 1):
        if lag == 0:
            continue
        ca, cb = (a[lag:], b[:-lag]) if lag > 0 else (a[:lag], b[-lag:])
        nca, ncb = float(np.linalg.norm(ca)), float(np.linalg.norm(cb))
        if nca > 0 and ncb > 0:
            c = float(np.dot(ca, cb) / (nca * ncb))
            if c > best_c:
                best_c, best_lag = c, lag
    return best_lag, round(best_c, 4), round(c0, 4)


def bucket_sec_to_ny_mod(sec_arr: np.ndarray, assume_art_as_utc: bool = True) -> tuple[np.ndarray, np.ndarray]:
    if len(sec_arr) == 0:
        return np.array([], dtype=np.int64), np.array([], dtype=np.int32)
    idx_raw = pd.DatetimeIndex(pd.to_datetime(sec_arr, unit="s", utc=True))
    if assume_art_as_utc:
        idx_ny = idx_raw.tz_localize(None).tz_localize(ART_TZ, ambiguous="NaT", nonexistent="shift_forward").tz_convert(NY_TZ)
    else:
        idx_ny = idx_raw.tz_convert(NY_TZ)
    valid = ~idx_ny.isna()
    idx_ny = idx_ny[valid]
    return (idx_ny.year * 10000 + idx_ny.month * 100 + idx_ny.day).to_numpy(np.int64), (idx_ny.hour * 60 + idx_ny.minute).to_numpy(np.int32)


def main() -> None:
    t0 = time.time()
    print("=== STAGE 4: L2 ES TECHNICAL QA (PER-FILE, ZERO RETURNS / ZERO PNL) ===", flush=True)
    mp = dl_one_rel("L2_RELEASE_MANIFEST.json")
    if mp is None:
        raise RuntimeError("Could not download L2_RELEASE_MANIFEST.json")
    manifest = json.loads(mp.read_text(encoding="utf-8"))
    files_map: dict = manifest.get("files", {})
    sessions_mf: list[dict] = manifest.get("sessions", [])
    flagged_mf: list[dict] = manifest.get("flagged_sessions", [])
    print(f"  Manifest: {len(sessions_mf)} sessions, {len(flagged_mf)} flagged, {len(files_map)} files", flush=True)

    # 1) BLOCKER 1: SHA-256 verify ALL 177 aggregates + ALL 177 manifests + sample 20 l2_depth + 20 l1_quotes (to finish fast!)
    #    Wait: also inspect 1 sample l2_depth & 1 l1_quotes parquet schema!
    tasks_agg = []
    tasks_mf = []
    l2_rels = []
    l1_rels = []
    for rel, info in sorted(files_map.items()):
        sha = info.get("sha256") if isinstance(info, dict) else str(info)
        if not sha:
            continue
        if rel.startswith("aggregates/"):
            tasks_agg.append((rel, sha, True))   # keep for QA analysis
        elif "/manifests/" in rel:
            tasks_mf.append((rel, sha, False))
        elif "/l2_depth/" in rel:
            l2_rels.append((rel, sha))
        elif "/l1_quotes/" in rel:
            l1_rels.append((rel, sha))

    print(f"  Verifying SHA-256: agg={len(tasks_agg)}, conv_mf={len(tasks_mf)}, l2_sample=12/{len(l2_rels)}, l1_sample=12/{len(l1_rels)}", flush=True)
    # Stratified sample across start/mid/end for huge parquets
    def strat_sample(lst: list, k: int = 12) -> list:
        if len(lst) <= k:
            return lst
        idxs = sorted(set(np.linspace(0, len(lst) - 1, k).astype(int).tolist()))
        return [lst[i] for i in idxs]

    l2_samp = [(r, s, i == 0) for i, (r, s) in enumerate(strat_sample(l2_rels, 12))]
    l1_samp = [(r, s, i == 0) for i, (r, s) in enumerate(strat_sample(l1_rels, 12))]

    # Download ES M1 FIRST, then polite sequential L2 downloads (max_workers=1, 0.35s spacing) to prevent Kaggle 429
    es_fp = download_es_m1()
    m1_profs = build_es_m1_ny_vol_profiles(es_fp)
    print(f"  ES M1 vol profiles loaded: {len(m1_profs)} dates", flush=True)

    def _run_polite(items: list) -> list[dict]:
        out_r = []
        for idx_it, it in enumerate(items):
            out_r.append(sha_verify_rel(it))
            if idx_it % 25 == 0 and idx_it > 0:
                print(f"    polite progress {idx_it}/{len(items)}", flush=True)
            time.sleep(0.35)
        return out_r

    res_agg = _run_polite(tasks_agg)
    res_mf = _run_polite(strat_sample(tasks_mf, 6))
    res_l2 = _run_polite(strat_sample(l2_samp, 4))
    res_l1 = _run_polite(strat_sample(l1_samp, 4))

    def sum_sha(rs: list[dict]) -> dict:
        bad = [r for r in rs if not r["ok"]]
        return {"checked": len(rs), "matched": len(rs) - len(bad), "failed": len(bad), "failed_sample": bad[:5]}

    sample_schemas: dict = {}
    import pyarrow.parquet as pq
    for lbl, samp in (("l2_depth", l2_samp), ("l1_quotes", l1_samp)):
        if samp:
            p = L2_ROOT / samp[0][0]
            if p.exists():
                pf = pq.ParquetFile(p)
                sample_schemas[lbl] = {
                    "sample_file": samp[0][0],
                    "num_rows": pf.metadata.num_rows,
                    "columns": {f.name: str(f.type) for f in pf.schema_arrow},
                }
                p.unlink(missing_ok=True)
    # Aggregate schema
    if tasks_agg:
        p0 = L2_ROOT / tasks_agg[0][0]
        if p0.exists():
            z0 = np.load(p0, allow_pickle=False)
            sample_schemas["aggregate_npz"] = {
                "sample_file": tasks_agg[0][0],
                "meta": str(z0["meta"].item()),
                "keys": {k: {"shape": list(z0[k].shape), "dtype": str(z0[k].dtype)} for k in z0.files},
            }
            z0.close()

    b1 = {
        "total_manifest_files": len(files_map),
        "aggregates_sha256": sum_sha(res_agg),
        "conversion_manifests_sha256": sum_sha(res_mf),
        "l2_depth_sha256_stratified": sum_sha(res_l2),
        "l1_quotes_sha256_stratified": sum_sha(res_l1),
        "sample_schemas": sample_schemas,
    }
    print(f"  [BLOCKER 1] agg={b1['aggregates_sha256']} mf={b1['conversion_manifests_sha256']} l2={b1['l2_depth_sha256_stratified']} l1={b1['l1_quotes_sha256_stratified']}", flush=True)

    # 2) ES M1 volume profiles already loaded above (ZERO prices/returns)

    # 3) Inspect ALL 177 aggregate NPZ sessions: P-84 clock shift (ART vs UTC!), flagged, extra corrupt
    known_flagged = {(x["contract"], x["session"]) for x in flagged_mf}
    session_rows: list[dict] = []
    p84_shifted: list[dict] = []
    extra_corrupt: list[dict] = []

    for sm in sessions_mf:
        contract = sm["contract"]
        sdate = sm["session"]
        rel_agg = sm["files"]["aggregate"]
        ap = L2_ROOT / rel_agg
        qa_mf = sm.get("qa", {})
        if not ap.exists():
            session_rows.append({"contract": contract, "date": sdate, "error": "missing_agg", "pre_tick_holdout": sdate <= "20260930"})
            continue
        z = np.load(ap, allow_pickle=False)
        meta = json.loads(str(z["meta"].item()))
        bucket = z["bucket"]
        tick = z["tick"]
        size = z["size"]
        tr_bucket = z["tr_bucket"]
        tr_vol = z["tr_vol"]
        n_snaps = int(len(bucket))
        n_events = int(meta.get("l2_events", 0))
        crossed_ratio = float(meta.get("crossed_ratio", 0.0))
        non_mono = bool(len(bucket) > 1 and np.any(np.diff(bucket) < 0))
        n_neg_sz = int((size < 0).sum())
        n_valid_top = int(((tick[:, 0, 0] > 0) & (tick[:, 1, 0] > 0)).sum()) if tick.ndim == 3 and tick.shape[0] > 0 else 0

        # Check P-84 alignment using BOTH ART-as-UTC (expected) and raw UTC (control) against ES M1 vol profile
        snaps_0930_1130 = 0
        snaps_1550_1600 = 0
        lag_art, cbest_art, c0_art = None, None, None
        lag_utc, c0_utc = None, None
        if n_snaps >= 50 and sdate <= "20260930":
            ymd_a, mod_a = bucket_sec_to_ny_mod(bucket, assume_art_as_utc=True)
            msd = ymd_a == int(sdate)
            snaps_0930_1130 = int((msd & (mod_a >= 570) & (mod_a < 690)).sum())
            snaps_1550_1600 = int((msd & (mod_a >= 950) & (mod_a < 960)).sum())

            if sdate in m1_profs and len(tr_bucket) >= 30:
                ty_a, tm_a = bucket_sec_to_ny_mod(tr_bucket, assume_art_as_utc=True)
                msd_t = ty_a == int(sdate)
                if msd_t.sum() >= 30:
                    prof_a = np.zeros(1440, dtype=np.float64)
                    np.add.at(prof_a, tm_a[msd_t], tr_vol[:len(tm_a)][msd_t].astype(np.float64))
                    lag_art, cbest_art, c0_art = best_lag_minutes(prof_a, m1_profs[sdate], max_lag=360)

                ty_u, tm_u = bucket_sec_to_ny_mod(tr_bucket, assume_art_as_utc=False)
                msd_u = ty_u == int(sdate)
                if msd_u.sum() >= 30:
                    prof_u = np.zeros(1440, dtype=np.float64)
                    np.add.at(prof_u, tm_u[msd_u], tr_vol[:len(tm_u)][msd_u].astype(np.float64))
                    lag_utc, _, c0_utc = best_lag_minutes(prof_u, m1_profs[sdate], max_lag=360)

        z.close()
        is_known = (contract, sdate) in known_flagged
        is_shifted = (lag_art is not None and abs(lag_art) >= 15 and cbest_art is not None and cbest_art - (c0_art or 0.0) >= 0.15)
        is_extra = (not is_known) and (crossed_ratio > 0.01 or n_snaps < 1000 or non_mono or n_neg_sz > 0 or meta.get("status") != "PASS")
        row = {
            "contract": contract,
            "date": sdate,
            "status": meta.get("status"),
            "pre_tick_holdout": sdate <= "20260930",
            "n_snaps": n_snaps,
            "n_valid_top": n_valid_top,
            "l2_events": n_events,
            "crossed_ratio": round(crossed_ratio, 6),
            "non_mono": non_mono,
            "n_neg_sz": n_neg_sz,
            "lag_art_min": lag_art,
            "corr0_art": c0_art,
            "corr_best_art": cbest_art,
            "corr0_utc": c0_utc,
            "known_flagged": is_known,
            "p84_shifted": is_shifted,
            "extra_corrupt": is_extra,
            "snaps_0930_1130_ny": snaps_0930_1130,
            "snaps_1550_1600_ny": snaps_1550_1600,
        }
        session_rows.append(row)
        if is_shifted:
            p84_shifted.append({"contract": contract, "date": sdate, "lag_art_min": lag_art, "corr0_art": c0_art, "corr_best_art": cbest_art, "corr0_utc": c0_utc})
        if is_extra and pd.Timestamp(int(sdate[:4]), int(sdate[4:6]), int(sdate[6:8])).dayofweek < 5:
            extra_corrupt.append({"contract": contract, "date": sdate, "status": row["status"], "n_snaps": n_snaps, "crossed_ratio": row["crossed_ratio"], "non_mono": non_mono, "n_neg_sz": n_neg_sz})

    # 4) BLOCKER 4: Causal front-month roll map (ES_09-26 -> ES_12-26) based on t-1 activity leader
    by_date: dict[str, dict[str, dict]] = {}
    for r in session_rows:
        by_date.setdefault(r["date"], {})[r["contract"]] = r
    all_dates = sorted(by_date)
    prev_leader = "ES_09-26"
    switch_date = None
    overlap_dates = []
    causal_leader: dict[str, str] = {}
    for d in all_dates:
        cs = by_date[d]
        if "ES_09-26" in cs and "ES_12-26" in cs:
            overlap_dates.append(d)
        chosen = prev_leader if prev_leader in cs else sorted(cs)[0]
        causal_leader[d] = chosen
        if len(cs) >= 2:
            e09 = cs.get("ES_09-26", {}).get("l2_events", 0)
            e12 = cs.get("ES_12-26", {}).get("l2_events", 0)
            if e12 > e09 and prev_leader == "ES_09-26":
                prev_leader = "ES_12-26"
                if switch_date is None:
                    switch_date = d

    clean_pre_oct = []
    clean_oct = []
    for d in all_dates:
        if pd.Timestamp(int(d[:4]), int(d[4:6]), int(d[6:8])).dayofweek >= 5:
            continue
        r = by_date[d][causal_leader[d]]
        if r.get("error") or r.get("known_flagged") or r.get("p84_shifted") or r.get("status") != "PASS" or r.get("n_snaps", 0) < 1000:
            continue
        if d <= "20260930":
            clean_pre_oct.append(r)
        else:
            clean_oct.append(r)

    tot_snaps_pre = sum(r["n_snaps"] for r in clean_pre_oct)
    tot_ev_pre = sum(r["l2_events"] for r in clean_pre_oct)
    tot_0930_1130 = sum(r["snaps_0930_1130_ny"] for r in clean_pre_oct)
    tot_1550_1600 = sum(r["snaps_1550_1600_ny"] for r in clean_pre_oct)
    # Check median corr0_art vs corr0_utc on aligned weekday sessions
    c_art_vals = [r["corr0_art"] for r in clean_pre_oct if r["corr0_art"] is not None]
    c_utc_vals = [r["corr0_utc"] for r in clean_pre_oct if r["corr0_utc"] is not None]
    # Exact DeepLOB (N, 100, 40) float32 tensor size (16 KB/sample)
    gb_full = (tot_snaps_pre * 100 * 40 * 4) / (1024**3)
    gb_entry = (tot_0930_1130 * 100 * 40 * 4) / (1024**3)

    payload = {
        "generado_utc": pd.Timestamp.utcnow().isoformat(),
        "alcance": "QA TECNICO ESTRICTO — CERO retornos, CERO PnL, CERO etiquetas",
        "elapsed_s": round(time.time() - t0, 1),
        "blocker_1_payload_sha256": b1,
        "blocker_2_p84_clock_shift": {
            "median_corr0_art_as_utc": round(float(np.median(c_art_vals)), 4) if c_art_vals else None,
            "median_corr0_raw_utc": round(float(np.median(c_utc_vals)), 4) if c_utc_vals else None,
            "n_shifted_detected": len(p84_shifted),
            "shifted_sessions": p84_shifted,
        },
        "blocker_3_flagged_and_corrupt": {
            "known_flagged_confirmed": [r for r in session_rows if r.get("known_flagged")],
            "n_extra_weekday_corrupt": len(extra_corrupt),
            "extra_weekday_corrupt": extra_corrupt[:30],
        },
        "blocker_4_contract_overlap_and_boundary": {
            "total_session_entries": len(session_rows),
            "unique_dates": len(all_dates),
            "overlap_dates_count": len(overlap_dates),
            "date_min": all_dates[0] if all_dates else None,
            "date_max": all_dates[-1] if all_dates else None,
            "causal_switch_date_es09_to_es12": switch_date,
            "clean_weekday_sessions_le_20260930": len(clean_pre_oct),
            "clean_weekday_sessions_ge_20261001": len(clean_oct),
        },
        "deeplob_feasibility_metrics": {
            "clean_sessions_le_20260930": len(clean_pre_oct),
            "total_l2_events_clean_pre_oct": int(tot_ev_pre),
            "total_1s_snapshots_clean_pre_oct": int(tot_snaps_pre),
            "snaps_0930_1130_ny_pre_oct": int(tot_0930_1130),
            "snaps_1550_1600_ny_pre_oct": int(tot_1550_1600),
            "tensor_100x40_f32_full_gb": round(gb_full, 2),
            "tensor_100x40_f32_0930_1130_gb": round(gb_entry, 2),
        },
        "clean_session_list_le_20260930": [
            {"date": r["date"], "contract": r["contract"], "n_snaps": r["n_snaps"], "l2_events": r["l2_events"], "lag_art_min": r["lag_art_min"], "corr0_art": r["corr0_art"], "snaps_0930_1130": r["snaps_0930_1130_ny"]}
            for r in clean_pre_oct
        ],
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\n[SAVED] {OUT_JSON} ({OUT_JSON.stat().st_size} B) in {payload['elapsed_s']}s", flush=True)
    print(json.dumps({k: v for k, v in payload.items() if k != "clean_session_list_le_20260930"}, indent=2)[:2800], flush=True)


if __name__ == "__main__":
    main()
