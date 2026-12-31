#!/usr/bin/env python3
"""Colab CPU/T4 — ONE-SHOT frozen HOLDOUT A5 reading for WMR_1600UK EOM (GBPUSD + EURUSD).

Explicitly authorized by Nico (2026-12-31): "abri el holdout de la prioridad 3".
Strictly implements docs/research/binarias_solape_y_fixes_20261231/PREREGISTRO_HOLDOUT.md:
  - ONLY A5 HOLDOUT months (2018-01-01 .. 2026-09-30, time_utc_ns < 2026-09-30T22:00:00Z).
  - ZERO >= 2026-10-01 (C:\\EdgeLab\\HOLDOUT_SELLADO untouched).
  - ZERO re-optimization, ZERO grid search.
  - Reports 3 FX prop spot-net cost tiers alongside binary EV_80 / EV_90.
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

OUT_JSON = Path("/content/colab_wmr1600_eom_holdout_20261231.json")
DATA_DIR = Path("/content/wmr_hd_data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

HOLDOUT_UTC = pd.Timestamp("2026-09-30T22:00:00Z")
LDN_TZ = ZoneInfo("Europe/London")
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

S1_SLUG = "nicolasbuttaro/edgelab-forex-s1-20261230"
TICKS_2326 = {
    "GBPUSD": ("nicolasbuttaro/edgelab-dukascopy-6b-gbpusd", "GBPUSD_ticks.parquet"),
    "EURUSD": ("nicolasbuttaro/edgelab-dukascopy-6e-eurusd", "EURUSD_ticks.parquet"),
}
# FX prop cost tiers:
#   Tier 1: raw Dukascopy bid/ask
#   Tier 2: raw Dukascopy bid/ask + $5/lot RT FX prop commission (~0.45 bps on EUR/GBP approx; exact $5/100k = 0.50 bps on USD-quoted nominal)
PROP_COMM_5USD_BPS = 0.45
#   Tier 3: config/costos/forex_props_costos.json conservative RT bps (estimado: true)
PROP_CONS_RT_BPS = {"GBPUSD": 1.6, "EURUSD": 1.2}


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


def is_holdout_a5_ymd(ymd: int) -> bool:
    y, m = ymd // 10000, (ymd // 100) % 100
    if ymd >= 20261001 or y < 2018:
        return False
    return a5_meses(y)[m] == "HOLDOUT"


def one_sided_p_from_t(t_val: float) -> float:
    return 0.5 * math.erfc(t_val / math.sqrt(2.0))


def dl_file(slug: str, fname: str, out_dir: Path) -> Path:
    target = out_dir / fname
    if target.exists():
        return target
    print(f"  DL {slug} :: {fname}", flush=True)
    for attempt in range(3):
        r = subprocess.run(
            ["kaggle", "datasets", "download", "-d", slug, "-f", fname, "-p", str(out_dir), "--force"],
            capture_output=True, text=True,
        )
        if r.returncode == 0:
            break
        time.sleep(4 * (attempt + 1))
    else:
        raise RuntimeError(f"Download failed for {slug}/{fname}: {r.stdout[-300:]} {r.stderr[-300:]}")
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


def download_s1_once() -> Path:
    s1_root = DATA_DIR / "s1_all"
    if s1_root.exists() and any(s1_root.rglob("s1_*.parquet")):
        return s1_root
    s1_root.mkdir(parents=True, exist_ok=True)
    print(f"  DL {S1_SLUG} (zip)", flush=True)
    subprocess.run(
        ["kaggle", "datasets", "download", "-d", S1_SLUG, "-p", str(s1_root), "--unzip", "--force"],
        check=True,
    )
    return s1_root


def ingest_df_utc(df: pd.DataFrame, day_map: dict[int, list]) -> None:
    cols = {c.lower(): c for c in df.columns}
    tcol = cols["time_utc_ns"]
    ts = df[tcol].to_numpy(np.int64)
    bid = df[cols["bid"]].to_numpy(np.float64)
    ask = df[cols["ask"]].to_numpy(np.float64)
    m = (ts < int(HOLDOUT_UTC.value)) & (bid > 0) & (ask >= bid) & np.isfinite(bid) & np.isfinite(ask)
    if not m.any():
        return
    ts, bid, ask = ts[m], bid[m], ask[m]
    sec_all = ts // 1_000_000_000
    day_idx = sec_all // 86400
    sod = (sec_all % 86400).astype(np.int32)
    u_days = np.unique(day_idx)
    for d_i in u_days:
        dt_d = pd.Timestamp(int(d_i) * 86400, unit="s", tz="UTC")
        if dt_d.dayofweek >= 5:
            continue
        ymd = int(dt_d.year * 10000 + dt_d.month * 100 + dt_d.day)
        if not is_holdout_a5_ymd(ymd):
            continue
        md = day_idx == d_i
        sd = sod[md]
        # 13:30..17:30 UTC covers 15:30..16:45 Europe/London in both GMT and BST
        mw = (sd >= 13 * 3600 + 1800) & (sd <= 17 * 3600 + 1800)
        if not mw.any():
            continue
        sd_w, bd_w, ak_w = sd[mw], bid[md][mw], ask[md][mw]
        keep = np.r_[sd_w[:-1] != sd_w[1:], True]
        day_map.setdefault(ymd, []).append((sd_w[keep], bd_w[keep], ak_w[keep]))


def load_sym_wmr_holdout_days(sym: str, s1_root: Path) -> dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]]:
    day_map: dict[int, list] = {}
    files = sorted(f for f in s1_root.rglob("s1_*.parquet") if sym in f.parent.name.upper())
    print(f"  [{sym}] s1 files found: {len(files)}", flush=True)
    for p in files:
        ym_s = p.stem.replace("s1_", "")
        if len(ym_s) == 6 and ym_s.isdigit():
            y, m = int(ym_s[:4]), int(ym_s[4:6])
            if y < 2018 or y > 2026 or (y == 2026 and m >= 10) or a5_meses(y)[m] != "HOLDOUT":
                continue
        ingest_df_utc(pd.read_parquet(p, columns=["time_utc_ns", "bid", "ask"]), day_map)
    gc.collect()

    slug, fn = TICKS_2326[sym]
    d_sub2 = DATA_DIR / f"t2326_{sym}"
    d_sub2.mkdir(parents=True, exist_ok=True)
    p2 = dl_file(slug, fn, d_sub2)
    import pyarrow.parquet as pq
    pf = pq.ParquetFile(p2)
    print(f"  [{sym}] ticks parquet row_groups={pf.num_row_groups}", flush=True)
    for rg in range(pf.num_row_groups):
        tb = pf.read_row_group(rg, columns=["time_utc_ns", "bid", "ask"])
        ingest_df_utc(tb.to_pandas(), day_map)
    del pf
    p2.unlink(missing_ok=True)
    gc.collect()

    out: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
    for ymd, chunks in day_map.items():
        if len(chunks) == 1:
            s, b, a = chunks[0]
        else:
            s = np.concatenate([c[0] for c in chunks])
            b = np.concatenate([c[1] for c in chunks])
            a = np.concatenate([c[2] for c in chunks])
        order = np.argsort(s, kind="stable")
        s, b, a = s[order], b[order], a[order]
        keep = np.r_[s[:-1] != s[1:], True]
        out[ymd] = (s[keep], b[keep], a[keep])
    return out


def quote_at(d: tuple[np.ndarray, np.ndarray, np.ndarray], target_sec: int, max_stale: int = 120) -> tuple[float, float] | None:
    s, b, a = d
    idx = int(np.searchsorted(s, target_sec, side="right")) - 1
    if idx < 0 or target_sec - int(s[idx]) > max_stale:
        return None
    return float(b[idx]), float(a[idx])


def ldn_sec_to_utc_sod(ymd: int, hh: int, mm: int, ss: int = 0) -> int:
    y, m, d = ymd // 10000, (ymd // 100) % 100, ymd % 100
    t_ldn = pd.Timestamp(year=y, month=m, day=d, hour=hh, minute=mm, second=ss, tz=LDN_TZ)
    t_utc = t_ldn.tz_convert("UTC")
    return int(t_utc.hour * 3600 + t_utc.minute * 60 + t_utc.second)


def eom_rank_bday(ymd: int) -> int:
    y, m, d = ymd // 10000, (ymd // 100) % 100, ymd % 100
    dt_cur = pd.Timestamp(y, m, d)
    last_dom = dt_cur + pd.offsets.MonthEnd(0)
    bdays = pd.bdate_range(dt_cur.replace(day=1), last_dom)
    if dt_cur == bdays[-1]:
        return 0
    if len(bdays) >= 2 and dt_cur == bdays[-2]:
        return 1
    return 2


def collect_trades(
    sym: str,
    days: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]],
    target_rk: int,
    hh: int, mm: int, ss: int,
    h_s: int = 1800,
) -> list[dict]:
    rows: list[dict] = []
    for ymd in sorted(days):
        if eom_rank_bday(ymd) != target_rk:
            continue
        d = days[ymd]
        t_in = ldn_sec_to_utc_sod(ymd, hh, mm, ss)
        q_in = quote_at(d, t_in, max_stale=120)
        q_out = quote_at(d, t_in + h_s, max_stale=120)
        if not q_in or not q_out:
            continue
        b_in, a_in = q_in
        b_out, a_out = q_out
        m_in = 0.5 * (b_in + a_in)
        m_out = 0.5 * (b_out + a_out)
        # SHORT_FIX_1600: side = -1
        diff = -(m_out - m_in)
        win = 1 if diff > 0 else (-1 if diff < 0 else 0)
        ev80 = 80.0 if win == 1 else (-100.0 if win == -1 else 0.0)
        ev90 = 90.0 if win == 1 else (-100.0 if win == -1 else 0.0)
        lin_mid_bps = (1.0 - m_out / m_in) * 1e4
        lin_raw_bps = (1.0 - a_out / b_in) * 1e4
        lin_prop_5usd_bps = lin_raw_bps - PROP_COMM_5USD_BPS
        lin_prop_cons_bps = lin_mid_bps - PROP_CONS_RT_BPS[sym]
        spr_in_bps = (a_in - b_in) / m_in * 1e4
        spr_out_bps = (a_out - b_out) / m_out * 1e4
        rows.append({
            "date": f"{ymd // 10000:04d}-{(ymd // 100) % 100:02d}-{ymd % 100:02d}",
            "ymd": int(ymd),
            "year": int(ymd // 10000),
            "sym": sym,
            "win": int(win),
            "ev80_pct": float(ev80),
            "ev90_pct": float(ev90),
            "lin_mid_bps": round(float(lin_mid_bps), 3),
            "lin_net_bps": round(float(lin_raw_bps), 3),
            "lin_prop_5usd_bps": round(float(lin_prop_5usd_bps), 3),
            "lin_prop_cons_bps": round(float(lin_prop_cons_bps), 3),
            "spr_in_bps": round(float(spr_in_bps), 3),
            "spr_out_bps": round(float(spr_out_bps), 3),
        })
    return rows


def summarize_rows(rows: list[dict], meta: dict) -> dict | None:
    n = len(rows)
    if n == 0:
        return None
    w = np.array([r["win"] for r in rows], dtype=np.float64)
    ev80 = np.array([r["ev80_pct"] for r in rows], dtype=np.float64)
    ev90 = np.array([r["ev90_pct"] for r in rows], dtype=np.float64)
    lin = np.array([r["lin_net_bps"] for r in rows], dtype=np.float64)
    l5 = np.array([r["lin_prop_5usd_bps"] for r in rows], dtype=np.float64)
    lc = np.array([r["lin_prop_cons_bps"] for r in rows], dtype=np.float64)
    s_in = np.array([r["spr_in_bps"] for r in rows], dtype=np.float64)
    s_out = np.array([r["spr_out_bps"] for r in rows], dtype=np.float64)

    mu80 = float(ev80.mean())
    sd80 = float(ev80.std(ddof=1)) if n > 1 else 0.0
    se80 = sd80 / math.sqrt(n) if n > 0 else 0.0
    t80 = mu80 / se80 if se80 > 0 else 0.0
    p_one = one_sided_p_from_t(t80)
    mde80 = 2.49 * se80 if se80 > 0 else None

    wr = float((w == 1).mean() * 100.0)
    by_day: dict[int, list[float]] = {}
    for r in rows:
        by_day.setdefault(r["ymd"], []).append(r["ev80_pct"])
    day_means = np.array([np.mean(v) for v in by_day.values()], dtype=np.float64)
    n_days = len(day_means)
    sd_day = float(day_means.std(ddof=1)) if n_days > 1 else 0.0
    se_day = sd_day / math.sqrt(n_days) if n_days > 0 else 0.0
    t_day = float(day_means.mean()) / se_day if se_day > 0 else 0.0
    p_day = one_sided_p_from_t(t_day)

    lin_mu = float(lin.mean())
    lin_sd = float(lin.std(ddof=1)) if n > 1 else 0.0
    t_lin = lin_mu / (lin_sd / math.sqrt(n)) if lin_sd > 0 else 0.0

    return {
        **meta,
        "n": int(n),
        "n_days": int(n_days),
        "wins": int((w == 1).sum()),
        "losses": int((w == -1).sum()),
        "ties": int((w == 0).sum()),
        "wr_pct": round(wr, 2),
        "ev80_pct": round(mu80, 2),
        "sd_ev80_pct": round(sd80, 2),
        "t_ev80": round(t80, 3),
        "p_one_sided": round(p_one, 4),
        "mde80_ev80_pct": round(mde80, 2) if mde80 is not None else None,
        "t_ev80_day_clustered": round(t_day, 3),
        "p_one_sided_day_clustered": round(p_day, 4),
        "ev90_pct": round(float(ev90.mean()), 2),
        "lin_net_bps": round(lin_mu, 3),
        "t_lin": round(t_lin, 3),
        "lin_prop_5usd_bps": round(float(l5.mean()), 3),
        "lin_prop_cons_bps": round(float(lc.mean()), 3),
        "spr_in_bps": round(float(s_in.mean()), 3),
        "spr_out_bps": round(float(s_out.mean()), 3),
    }


def yearly_breakdown(rows: list[dict]) -> list[dict]:
    if not rows:
        return []
    df = pd.DataFrame(rows)
    out = []
    for yr, g in df.groupby("year"):
        out.append({
            "year": int(yr),
            "n": int(len(g)),
            "wins": int((g["win"] == 1).sum()),
            "wr_pct": round(float((g["win"] == 1).mean() * 100.0), 1),
            "ev80_pct": round(float(g["ev80_pct"].mean()), 2),
            "ev90_pct": round(float(g["ev90_pct"].mean()), 2),
            "lin_net_bps": round(float(g["lin_net_bps"].mean()), 3),
            "lin_prop_5usd_bps": round(float(g["lin_prop_5usd_bps"].mean()), 3),
            "lin_prop_cons_bps": round(float(g["lin_prop_cons_bps"].mean()), 3),
        })
    return out


def eval_verdict_single(prim: dict | None, non_eom: dict | None) -> dict:
    if not prim or not non_eom:
        return {"ok": False, "gap_wr_pp": None, "status": "INSUFFICIENT"}
    gap = round(float(prim["wr_pct"] - non_eom["wr_pct"]), 2)
    passes = prim["ev80_pct"] >= 10.0 and prim["t_ev80"] >= 1.65 and gap >= 10.0
    return {
        "ev80_pct": prim["ev80_pct"],
        "t_ev80": prim["t_ev80"],
        "p_one_sided": prim["p_one_sided"],
        "wr_eom": prim["wr_pct"],
        "wr_non_eom": non_eom["wr_pct"],
        "gap_wr_pp": gap,
        "passes_confirma": bool(passes),
    }


def main() -> None:
    t0 = time.time()
    print("=== FROZEN ONE-SHOT HOLDOUT A5 READING: WMR_1600UK EOM (ZERO >= 2026-10-01) ===", flush=True)
    s1_root = download_s1_once()
    days_by_sym: dict[str, dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]]] = {}
    for sym in ("GBPUSD", "EURUSD"):
        days_by_sym[sym] = load_sym_wmr_holdout_days(sym, s1_root)
        n_d = len(days_by_sym[sym])
        rng = f"{min(days_by_sym[sym])}..{max(days_by_sym[sym])}" if n_d else "EMPTY"
        print(f"  [{sym}] loaded {n_d} HOLDOUT-A5 days ({rng})", flush=True)

    specs = [
        ("EOM_LAT60", 0, 16, 1, 0, 1800),
        ("NON_EOM_LAT60", 2, 16, 1, 0, 1800),
        ("T1_EOM_LAT60", 1, 16, 1, 0, 1800),
        ("EOM_LAT5", 0, 16, 0, 5, 1800),
    ]
    trades: dict[str, dict[str, list[dict]]] = {}
    summaries: dict[str, dict | None] = {}
    for lbl, rk, hh, mm, ss, hs in specs:
        trades[lbl] = {}
        for sym in ("GBPUSD", "EURUSD"):
            rows = collect_trades(sym, days_by_sym[sym], rk, hh, mm, ss, hs)
            trades[lbl][sym] = rows
            summaries[f"{sym}_{lbl}"] = summarize_rows(
                rows, {"cell": f"{sym}_{lbl}", "sym": sym, "spec": lbl, "entry_uk": f"{hh:02d}:{mm:02d}:{ss:02d}", "h_s": hs}
            )
        basket_rows = sorted(
            trades[lbl]["GBPUSD"] + trades[lbl]["EURUSD"],
            key=lambda r: (r["ymd"], r["sym"]),
        )
        trades[lbl]["BASKET"] = basket_rows
        summaries[f"BASKET_{lbl}"] = summarize_rows(
            basket_rows, {"cell": f"BASKET_{lbl}", "sym": "GBPUSD+EURUSD", "spec": lbl, "entry_uk": f"{hh:02d}:{mm:02d}:{ss:02d}", "h_s": hs}
        )

    chk_gbp = eval_verdict_single(summaries["GBPUSD_EOM_LAT60"], summaries["GBPUSD_NON_EOM_LAT60"])
    chk_bsk = eval_verdict_single(summaries["BASKET_EOM_LAT60"], summaries["BASKET_NON_EOM_LAT60"])
    p_gbp = summaries["GBPUSD_EOM_LAT60"]
    p_bsk = summaries["BASKET_EOM_LAT60"]

    if chk_gbp.get("passes_confirma") or chk_bsk.get("passes_confirma"):
        veredicto = "CONFIRMA"
    elif (p_gbp and p_gbp["ev80_pct"] <= 0.0) and (p_bsk and p_bsk["ev80_pct"] <= 0.0):
        veredicto = "DESCARTA"
    else:
        veredicto = "NO_CONCLUYENTE"

    payload = {
        "generado_utc": pd.Timestamp.utcnow().isoformat(),
        "particion": "SOLO HOLDOUT A5 (2018-01-01..2026-09-30, time_utc_ns < 2026-09-30T22:00:00Z); CERO >= 2026-10-01",
        "preregistro": "docs/research/binarias_solape_y_fixes_20261231/PREREGISTRO_HOLDOUT.md",
        "elapsed_s": round(time.time() - t0, 1),
        "holdout_days_loaded": {sym: len(days_by_sym[sym]) for sym in ("GBPUSD", "EURUSD")},
        "veredicto_preregistrado": veredicto,
        "cost_tiers_note": {
            "lin_net_bps": "Dukascopy real bid/ask",
            "lin_prop_5usd_bps": f"Dukascopy real bid/ask + ${5}/lot RT FX prop comm ({PROP_COMM_5USD_BPS} bp)",
            "lin_prop_cons_bps": f"mid - forex_props_costos.json estimado ({PROP_CONS_RT_BPS})",
        },
        "evaluacion_regla": {
            "GBPUSD_EOM_LAT60": chk_gbp,
            "BASKET_EOM_LAT60": chk_bsk,
        },
        "primarios": {
            "GBPUSD_EOM_LAT60": summaries["GBPUSD_EOM_LAT60"],
            "BASKET_EOM_LAT60": summaries["BASKET_EOM_LAT60"],
        },
        "diagnosticos_e_informativos": {
            k: v for k, v in summaries.items()
            if k not in ("GBPUSD_EOM_LAT60", "BASKET_EOM_LAT60")
        },
        "por_anio": {
            "GBPUSD_EOM_LAT60": yearly_breakdown(trades["EOM_LAT60"]["GBPUSD"]),
            "EURUSD_EOM_LAT60": yearly_breakdown(trades["EOM_LAT60"]["EURUSD"]),
            "BASKET_EOM_LAT60": yearly_breakdown(trades["EOM_LAT60"]["BASKET"]),
        },
        "trades_holdout_eom_lat60": trades["EOM_LAT60"]["BASKET"],
        "trades_holdout_eom_lat5": trades["EOM_LAT5"]["BASKET"],
        "trades_holdout_t1_eom_lat60": trades["T1_EOM_LAT60"]["BASKET"],
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\n[SAVED] {OUT_JSON} ({OUT_JSON.stat().st_size} B) in {payload['elapsed_s']}s", flush=True)
    print(f"\n=== VEREDICTO PRE-REGISTRADO HOLDOUT A5: {veredicto} ===")
    for k in (
        "GBPUSD_EOM_LAT60", "EURUSD_EOM_LAT60", "BASKET_EOM_LAT60",
        "GBPUSD_NON_EOM_LAT60", "EURUSD_NON_EOM_LAT60", "BASKET_NON_EOM_LAT60",
        "GBPUSD_T1_EOM_LAT60", "EURUSD_T1_EOM_LAT60", "BASKET_T1_EOM_LAT60",
        "GBPUSD_EOM_LAT5", "EURUSD_EOM_LAT5", "BASKET_EOM_LAT5",
    ):
        s = summaries.get(k)
        if not s:
            print(f"  {k:24s} EMPTY")
            continue
        print(
            f"  {k:24s} n={s['n']:3d} (d={s['n_days']:3d}) WR={s['wr_pct']:5.1f}% "
            f"EV80={s['ev80_pct']:+6.2f}% (t={s['t_ev80']:+5.2f}, t_cl={s['t_ev80_day_clustered']:+5.2f}, p={s['p_one_sided']:.4f}) "
            f"raw={s['lin_net_bps']:+5.2f}bp $5={s['lin_prop_5usd_bps']:+5.2f}bp cons={s['lin_prop_cons_bps']:+5.2f}bp"
        )


if __name__ == "__main__":
    main()
