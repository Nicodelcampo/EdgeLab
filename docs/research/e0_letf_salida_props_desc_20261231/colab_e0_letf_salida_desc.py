#!/usr/bin/env python3
"""Colab E0 (B1): LETF / flujo obligado 15:30->15:55 NY como salida SIN COSTO en ORB_NQ y RUPTURA_PREVIA.

STRICTLY A5 DESC ONLY (< 2026-09-30T22:00:00Z). ZERO REP, ZERO HOLDOUT.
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

SHARED_DIR = Path("/content/shared_data")
SHARED_DIR.mkdir(parents=True, exist_ok=True)
OUT_JSON = Path("/content/e0_letf_salida_resultados.json")
EST_DIR = Path("/content")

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
    dest = SHARED_DIR / subdir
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


def _pick_at(sm: np.ndarray, arr: np.ndarray, target_min: int, tol: int = 3) -> float | None:
    idx = int(np.searchsorted(sm, target_min))
    best_i, best_d = -1, tol + 1
    for cand in (idx - 1, idx):
        if 0 <= cand < len(sm):
            dd = abs(int(sm[cand]) - target_min)
            if dd < best_d:
                best_d, best_i = dd, cand
    return float(arr[best_i]) if best_i >= 0 else None


def load_sessions(fp: Path, sym: str) -> pd.DataFrame:
    df = pd.read_parquet(fp)
    t_raw = pd.DatetimeIndex(df.index if "datetime" not in df.columns else df["datetime"]).as_unit("ns")
    ok = t_raw.asi8 < HOLDOUT_APERTURA_UTC_NS
    df, t_raw = df.loc[ok], t_raw[ok]
    t_raw = enderezar_reloj(t_raw)
    cols = {c.lower(): c for c in df.columns}
    o = df[cols["open"]].to_numpy(np.float64)
    c = df[cols["close"]].to_numpy(np.float64)
    uno = (~t_raw.duplicated()) & (o > 0) & (c > 0)
    t_raw, o, c = t_raw[uno], o[uno], c[uno]
    ny = t_raw.tz_localize("UTC").tz_convert(NY_TZ).tz_localize(None).as_unit("ns")
    ses_dt = ny + pd.Timedelta(hours=6)
    keep = ses_dt.dayofweek < 5
    ny, ses_dt, o, c = ny[keep], ses_dt[keep], o[keep], c[keep]
    ymd = (ses_dt.year * 10000 + ses_dt.month * 100 + ses_dt.day).to_numpy(np.int64)
    mins = (ny.hour * 60 + ny.minute).to_numpy(np.int32)
    ses_min = np.where(mins >= 1080, mins - 1440, mins)
    order = np.lexsort((ses_min, ymd))
    ymd, ses_min, o, c = ymd[order], ses_min[order], o[order], c[order]
    cuts = np.flatnonzero(np.diff(ymd)) + 1
    starts, ends = np.r_[0, cuts], np.r_[cuts, len(ymd)]

    rows = []
    for s, e in zip(starts, ends):
        d = int(ymd[s])
        if d >= HOLDOUT_PRIMERA_SESION_INT:
            continue
        sm = ses_min[s:e]
        oo = o[s:e]
        cc = c[s:e]
        # 14:00=840, 14:25=865, 15:30=930, 15:55=955, 15:59=959
        px_1400_o = _pick_at(sm, oo, 840, 3)
        px_1425_o = _pick_at(sm, oo, 865, 3)
        px_1530_o = _pick_at(sm, oo, 930, 2)
        px_1529_c = _pick_at(sm, cc, 929, 2)
        px_1555_o = _pick_at(sm, oo, 955, 2)
        px_1559_c = _pick_at(sm, cc, 959, 5)
        rows.append({
            "sesion": d,
            "px_1400_o": px_1400_o,
            "px_1425_o": px_1425_o,
            "px_1530_o": px_1530_o,
            "px_1529_c": px_1529_c,
            "px_1555_o": px_1555_o,
            "px_1559_c": px_1559_c,
            "n_bars": int(e - s),
        })
    sdf = pd.DataFrame(rows).sort_values("sesion").reset_index(drop=True)
    sdf["prev_close_1600"] = sdf["px_1559_c"].shift(1)
    # Note: strictly causal prev_close from previous valid session
    sdf["ret_day_1530"] = sdf["px_1529_c"] / sdf["prev_close_1600"] - 1.0
    sdf["ret_day_1400"] = sdf["px_1400_o"] / sdf["prev_close_1600"] - 1.0
    sdf["ret_1530_1555"] = sdf["px_1555_o"] / sdf["px_1530_o"] - 1.0
    sdf["ret_1400_1425"] = sdf["px_1425_o"] / sdf["px_1400_o"] - 1.0
    sdf["bloque"] = sdf["sesion"].map(a5_bloque)
    sdf = sdf[sdf["bloque"] == "DESC"].copy().reset_index(drop=True)
    print(f"  [{sym}] DESC sessions={len(sdf)} ({sdf['sesion'].min()}..{sdf['sesion'].max()})", flush=True)
    return sdf


def _stats_bps(arr: np.ndarray) -> dict[str, Any]:
    arr = arr[np.isfinite(arr)]
    n = len(arr)
    if n < 5:
        return {"n": int(n), "mean_bps": None, "t": None}
    mu = float(arr.mean() * 10_000.0)
    sd = float(arr.std(ddof=1) * 10_000.0)
    t_val = (mu / (sd / math.sqrt(n))) if sd > 0 else 0.0
    wr = float((arr > 0).mean() * 100.0)
    return {"n": int(n), "mean_bps": round(mu, 2), "wr_pct": round(wr, 2), "t": round(t_val, 3)}


def anatomy_block(sdf: pd.DataFrame, sym: str) -> dict[str, Any]:
    sub = sdf[(sdf["sesion"] >= 20100101)].dropna(
        subset=["ret_day_1530", "ret_1530_1555", "ret_day_1400", "ret_1400_1425"]
    ).copy()
    sub["abs_day"] = sub["ret_day_1530"].abs()
    sub["sig_1530_1555"] = np.sign(sub["ret_day_1530"]) * sub["ret_1530_1555"]
    sub["sig_1400_1425"] = np.sign(sub["ret_day_1400"]) * sub["ret_1400_1425"]
    sub["half"] = np.where(sub["sesion"] < 20200101, "ea_2010_2019", "la_2020_2026")

    out: dict[str, Any] = {"sym": sym, "n_days_2010_2026": int(len(sub)), "thresholds": {}, "quintiles": {}, "placebo_1400_1425": {}}
    for lbl, mask in [
        ("quiet_lt_050", sub["abs_day"] < 0.005),
        ("all", sub["abs_day"] >= 0.0),
        ("ge_050", sub["abs_day"] >= 0.005),
        ("ge_075", sub["abs_day"] >= 0.0075),
        ("ge_100", sub["abs_day"] >= 0.010),
        ("ge_150", sub["abs_day"] >= 0.015),
    ]:
        s_all = sub.loc[mask]
        st = _stats_bps(s_all["sig_1530_1555"].to_numpy())
        st["ea_2010_2019"] = _stats_bps(s_all.loc[s_all["half"] == "ea_2010_2019", "sig_1530_1555"].to_numpy())["mean_bps"]
        st["la_2020_2026"] = _stats_bps(s_all.loc[s_all["half"] == "la_2020_2026", "sig_1530_1555"].to_numpy())["mean_bps"]
        out["thresholds"][lbl] = st

        p_all = sub.loc[sub["ret_day_1400"].abs() >= (0.0075 if lbl == "ge_075" else 0.010 if lbl == "ge_100" else 0.005 if lbl == "ge_050" else 0.015 if lbl == "ge_150" else 0.0)]
        if lbl == "quiet_lt_050":
            p_all = sub.loc[sub["ret_day_1400"].abs() < 0.005]
        out["placebo_1400_1425"][lbl] = _stats_bps(p_all["sig_1400_1425"].to_numpy())

    # Causal rolling quintiles are ideal, here descriptive anatomy by in-sample qcut labeled explicitly
    q = pd.qcut(sub["abs_day"], 5, labels=["Q1_quiet", "Q2", "Q3", "Q4", "Q5_strong"])
    for qname in ["Q1_quiet", "Q2", "Q3", "Q4", "Q5_strong"]:
        out["quintiles"][qname] = _stats_bps(sub.loc[q == qname, "sig_1530_1555"].to_numpy())
    return out


def _cluster_stats_r(df: pd.DataFrame, col: str) -> dict[str, Any]:
    n = len(df)
    if n == 0:
        return {"n": 0, "n_days": 0}
    g = df.groupby("sesion")[col].sum()
    nd = len(g)
    mu = float(df[col].mean())
    tot = float(df[col].sum())
    win_imp = float((df[col] > 0).mean() * 100.0)
    if nd >= 3 and g.std(ddof=1) > 0:
        t_cl = float(g.mean() / (g.std(ddof=1) / math.sqrt(nd)))
    else:
        t_cl = 0.0
    ea1 = df[df["sesion"] < 20200101][col]
    la1 = df[df["sesion"] >= 20200101][col]
    ea2 = df[df["sesion"] < 20230101][col]
    la2 = df[df["sesion"] >= 20230101][col]
    ev = df[(df["sesion"] // 10000) % 2 == 0][col]
    od = df[(df["sesion"] // 10000) % 2 == 1][col]
    return {
        "n": int(n),
        "n_days": int(nd),
        "delta_r_mean": round(mu, 4),
        "delta_r_total": round(tot, 2),
        "win_improved_pct": round(win_imp, 1),
        "t_cl": round(t_cl, 3),
        "pre2020": round(float(ea1.mean()), 4) if len(ea1) else None,
        "post2020": round(float(la1.mean()), 4) if len(la1) else None,
        "pre2023": round(float(ea2.mean()), 4) if len(ea2) else None,
        "post2023": round(float(la2.mean()), 4) if len(la2) else None,
        "ev": round(float(ev.mean()), 4) if len(ev) else None,
        "od": round(float(od.mean()), 4) if len(od) else None,
    }


def eval_strategy(name: str, csv_path: Path, nq_sdf: pd.DataFrame) -> tuple[dict[str, Any], pd.DataFrame]:
    df = pd.read_csv(csv_path)
    df["sesion"] = df["sesion"].astype(int)
    df = df[df["sesion"].map(a5_bloque) == "DESC"].copy()
    df["t_out"] = df["sale_ny"].astype(str).str[11:16]
    df["side"] = np.where(df["lado"].astype(str).str.upper().str.startswith("C"), 1.0, -1.0)
    m = df.merge(
        nq_sdf[["sesion", "px_1530_o", "px_1555_o", "ret_day_1530"]],
        on="sesion", how="left",
    )
    # Parity check on trades exiting exactly at 15:55
    p55 = m[(m["t_out"] == "15:55") & m["px_1555_o"].notna()].copy()
    diff_55 = (p55["precio_salida"] - p55["px_1555_o"]).abs()
    r_chk = p55["side"] * (p55["precio_salida"] - p55["precio_entrada"]) / p55["R_puntos"]
    diff_r = (r_chk - p55["R_bruto"]).abs()

    # Trades still open at 15:30 NY
    op = m[(m["t_out"] > "15:30") & m["px_1530_o"].notna() & m["ret_day_1530"].notna()].copy()
    op["R_1530"] = op["side"] * (op["px_1530_o"] - op["precio_entrada"]) / op["R_puntos"]
    op["delta_R"] = op["R_1530"] - op["R_bruto"]
    op["day_sign"] = np.sign(op["ret_day_1530"])
    op["abs_day"] = op["ret_day_1530"].abs()
    op["against"] = op["day_sign"] == -op["side"]
    op["with_dir"] = op["day_sign"] == op["side"]
    op["strat"] = name

    res = {
        "strategy": name,
        "n_total_desc": int(len(df)),
        "n_open_1530": int(len(op)),
        "parity_1555_n": int(len(p55)),
        "parity_1555_med_abs_pts": round(float(diff_55.median()), 4) if len(diff_55) else None,
        "parity_1555_max_abs_pts": round(float(diff_55.max()), 4) if len(diff_55) else None,
        "parity_r_bruto_max_diff": round(float(diff_r.max()), 5) if len(diff_r) else None,
        "base_open_1530_r_mean": round(float(op["R_bruto"].mean()), 4) if len(op) else None,
        "exit_1530_all": _cluster_stats_r(op, "delta_R"),
        "against_all": _cluster_stats_r(op[op["against"]], "delta_R"),
        "against_ge_050": _cluster_stats_r(op[op["against"] & (op["abs_day"] >= 0.005)], "delta_R"),
        "against_ge_075": _cluster_stats_r(op[op["against"] & (op["abs_day"] >= 0.0075)], "delta_R"),
        "against_ge_100": _cluster_stats_r(op[op["against"] & (op["abs_day"] >= 0.010)], "delta_R"),
        "ctrl_with_all": _cluster_stats_r(op[op["with_dir"]], "delta_R"),
        "ctrl_with_ge_050": _cluster_stats_r(op[op["with_dir"] & (op["abs_day"] >= 0.005)], "delta_R"),
        "ctrl_with_ge_075": _cluster_stats_r(op[op["with_dir"] & (op["abs_day"] >= 0.0075)], "delta_R"),
        "ctrl_with_ge_100": _cluster_stats_r(op[op["with_dir"] & (op["abs_day"] >= 0.010)], "delta_R"),
        "ctrl_quiet_lt_050": _cluster_stats_r(op[op["abs_day"] < 0.005], "delta_R"),
    }
    return res, op


def main() -> None:
    t0 = time.time()
    print("=== E0 B1: LETF 15:30->15:55 NY como salida SIN COSTO (DESC A5) ===", flush=True)
    nq_fp = dl_file("nicolasbuttaro/edgelab-nt8-m1-futuros", "NQ_M1_nonadj_utc.parquet", "nt8_m1")
    es_fp = dl_file("nicolasbuttaro/edgelab-nt8-m1-futuros", "ES_M1_nonadj_utc.parquet", "nt8_m1")
    nq_sdf = load_sessions(nq_fp, "NQ")
    es_sdf = load_sessions(es_fp, "ES")

    anat = {"NQ": anatomy_block(nq_sdf, "NQ"), "ES": anatomy_block(es_sdf, "ES")}
    print("\n--- ANATOMIA FISICA 15:30->15:55 NY (signed by ret_day, bps) ---", flush=True)
    for sym in ("NQ", "ES"):
        print(f"  {sym} (n={anat[sym]['n_days_2010_2026']}):", flush=True)
        for k in ("quiet_lt_050", "all", "ge_050", "ge_075", "ge_100", "ge_150"):
            v = anat[sym]["thresholds"][k]
            p = anat[sym]["placebo_1400_1425"][k]
            print(f"    {k:12s} | 15:30->15:55 n={v['n']:4d} mu={v.get('mean_bps')} t={v.get('t')} ea/la={v.get('ea_2010_2019')}/{v.get('la_2020_2026')} | PLC14:00 mu={p.get('mean_bps')} t={p.get('t')}", flush=True)

    r_orb, op_orb = eval_strategy("ORB_NQ", EST_DIR / "ORB_NQ.csv.gz", nq_sdf)
    r_rup, op_rup = eval_strategy("RUPTURA_PREVIA", EST_DIR / "RUPTURA_PREVIA.csv.gz", nq_sdf)
    op_both = pd.concat([op_orb, op_rup], ignore_index=True)
    r_comb = {
        "n_open_1530": int(len(op_both)),
        "exit_1530_all": _cluster_stats_r(op_both, "delta_R"),
        "against_all": _cluster_stats_r(op_both[op_both["against"]], "delta_R"),
        "against_ge_050": _cluster_stats_r(op_both[op_both["against"] & (op_both["abs_day"] >= 0.005)], "delta_R"),
        "against_ge_075": _cluster_stats_r(op_both[op_both["against"] & (op_both["abs_day"] >= 0.0075)], "delta_R"),
        "against_ge_100": _cluster_stats_r(op_both[op_both["against"] & (op_both["abs_day"] >= 0.010)], "delta_R"),
        "ctrl_with_all": _cluster_stats_r(op_both[op_both["with_dir"]], "delta_R"),
        "ctrl_with_ge_050": _cluster_stats_r(op_both[op_both["with_dir"] & (op_both["abs_day"] >= 0.005)], "delta_R"),
        "ctrl_with_ge_075": _cluster_stats_r(op_both[op_both["with_dir"] & (op_both["abs_day"] >= 0.0075)], "delta_R"),
        "ctrl_with_ge_100": _cluster_stats_r(op_both[op_both["with_dir"] & (op_both["abs_day"] >= 0.010)], "delta_R"),
        "ctrl_quiet_lt_050": _cluster_stats_r(op_both[op_both["abs_day"] < 0.005], "delta_R"),
    }

    print("\n--- IMPACTO SALIDA 15:30 NY (COSTO MARGINAL = 0 R) ---", flush=True)
    for lbl, obj in (("ORB_NQ", r_orb), ("RUPTURA_PREVIA", r_rup), ("COMBINADO", r_comb)):
        print(f"  {lbl}: open_1530={obj['n_open_1530']} parity_pts_med={obj.get('parity_1555_med_abs_pts')} max_r_diff={obj.get('parity_r_bruto_max_diff')}", flush=True)
        for k in ("against_all", "against_ge_050", "against_ge_075", "against_ge_100", "ctrl_with_all", "ctrl_with_ge_075", "ctrl_with_ge_100", "ctrl_quiet_lt_050"):
            v = obj[k]
            if v["n"] == 0:
                print(f"    {k:18s}: n=0", flush=True)
            else:
                print(f"    {k:18s}: n={v['n']:3d}({v['n_days']:3d}d) dR={v['delta_r_mean']:+.4f} tot={v['delta_r_total']:+.2f} t={v['t_cl']:+.2f} imp={v['win_improved_pct']:.1f}% pre20/post20={v['pre2020']}/{v['post2020']} pre23/post23={v['pre2023']}/{v['post2023']}", flush=True)

    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "particion": "SOLO DESC A5 (< 2026-09-30T22:00:00Z); CERO REP/HOLDOUT",
        "elapsed_s": round(time.time() - t0, 1),
        "anatomia": anat,
        "ORB_NQ": r_orb,
        "RUPTURA_PREVIA": r_rup,
        "COMBINADO": r_comb,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"WROTE {OUT_JSON} ({OUT_JSON.stat().st_size:,} B) in {payload['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
