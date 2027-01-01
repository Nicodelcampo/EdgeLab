#!/usr/bin/env python3
"""E0 Frente 2A — Hyperliquid (DEX horario) vs Binance USDT-M (CEX 8h) funding & basis (SOLO DESC A5).

Rango: 2024-01-01 .. 2026-09-30T22:00:00Z, filtrado ESTRICTAMENTE a meses DESC A5.
Cache crudo FUERA del repo (en scratch). Cero REP, cero HOLDOUT, cero HOLDOUT_SELLADO.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

OUT_JSON = Path(__file__).resolve().parent / "E0_RESULTADOS.json"
CACHE_DIR = Path(
    r"C:\Users\nicoc\.gemini\antigravity\brain\417d395c-1bd7-4157-b782-277352881af1\scratch\hl_binance_cache"
)
CACHE_DIR.mkdir(parents=True, exist_ok=True)

START_DT = dt.datetime(2024, 1, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
END_DT = dt.datetime(2026, 9, 30, 22, 0, 0, tzinfo=dt.timezone.utc)
START_MS = int(START_DT.timestamp() * 1000)
END_MS = int(END_DT.timestamp() * 1000)
HOLDOUT_FIRST_YMD = 20261001

A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

COINS = [
    "BTC", "ETH", "SOL", "XRP", "DOGE", "BNB", "AVAX", "LINK", "SUI", "ARB",
    "OP", "NEAR", "APT", "ATOM", "UNI", "AAVE", "LTC", "BCH", "DOT", "FIL",
    "TIA", "INJ", "WIF", "ADA", "TRX",
]
HEADERS_GET = {"User-Agent": "Mozilla/5.0 edgelab-research", "Accept": "application/json"}
HEADERS_POST = {"User-Agent": "Mozilla/5.0 edgelab-research", "Content-Type": "application/json"}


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
    if ymd >= HOLDOUT_FIRST_YMD or ymd < 20240101:
        return False
    return a5_meses(ymd // 10000)[(ymd // 100) % 100] == "DESC"


def req_json(url: str, body: dict[str, Any] | None = None, retries: int = 4) -> Any:
    last_err: Exception | None = None
    for att in range(retries):
        try:
            if body is None:
                req = urllib.request.Request(url, headers=HEADERS_GET)
            else:
                req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers=HEADERS_POST)
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            last_err = e
            time.sleep(2.5 * (att + 1) if e.code == 429 else 1.2 * (att + 1))
        except Exception as e:
            last_err = e
            time.sleep(1.2 * (att + 1))
    assert last_err is not None
    raise last_err


def fetch_hl_funding(coin: str) -> pd.DataFrame:
    fp = CACHE_DIR / f"hl_{coin}.json"
    if fp.exists():
        rows = json.loads(fp.read_text(encoding="utf-8"))
    else:
        rows = []
        cur = START_MS
        while cur < END_MS:
            chunk = req_json(
                "https://api.hyperliquid.xyz/info",
                {"type": "fundingHistory", "coin": coin, "startTime": cur, "endTime": END_MS},
            )
            if not chunk:
                break
            rows.extend(chunk)
            last_t = int(chunk[-1]["time"])
            if last_t <= cur:
                break
            cur = last_t + 1
            if len(chunk) < 495:
                break
            time.sleep(0.08)
        rows = [r for r in rows if int(r["time"]) < END_MS]
        fp.write_text(json.dumps(rows), encoding="utf-8")
    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame({
        "ts_ms": [int(r["time"]) for r in rows],
        "hl_fr": [float(r["fundingRate"]) for r in rows],
        "hl_prem": [float(r["premium"]) for r in rows],
    })
    df = df.drop_duplicates("ts_ms").sort_values("ts_ms")
    # Bucket into 8h windows ending at 00:00, 08:00, 16:00 UTC (aligned with Binance funding settlement)
    ts = pd.to_datetime(df["ts_ms"], unit="ms", utc=True)
    df["slot8h"] = ts.dt.ceil("8h")
    g = df.groupby("slot8h").agg(hl_8h=("hl_fr", "sum"), hl_prem=("hl_prem", "mean"), hl_n=("hl_fr", "size"))
    # Keep complete 8h buckets (7..9 hourly samples) strictly before END_DT
    g = g[(g["hl_n"] >= 7) & (g.index <= pd.Timestamp(END_DT))]
    return g


def fetch_bn_funding(coin: str) -> pd.DataFrame:
    sym = f"{coin}USDT"
    fp = CACHE_DIR / f"bn_{sym}.json"
    if fp.exists():
        rows = json.loads(fp.read_text(encoding="utf-8"))
    else:
        rows = []
        cur = START_MS
        while cur < END_MS:
            url = f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}&startTime={cur}&endTime={END_MS}&limit=1000"
            try:
                chunk = req_json(url)
            except Exception:
                break
            if not isinstance(chunk, list) or not chunk:
                break
            rows.extend(chunk)
            last_t = int(chunk[-1]["fundingTime"])
            if last_t <= cur or len(chunk) < 995:
                break
            cur = last_t + 1
            time.sleep(0.08)
        rows = [r for r in rows if int(r["fundingTime"]) < END_MS]
        fp.write_text(json.dumps(rows), encoding="utf-8")
    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame({
        "ts_ms": [int(r["fundingTime"]) for r in rows],
        "bn_8h": [float(r["fundingRate"]) for r in rows],
        "bn_mark": [float(r["markPrice"]) if r.get("markPrice") else np.nan for r in rows],
    })
    df = df.drop_duplicates("ts_ms").sort_values("ts_ms")
    df["slot8h"] = pd.to_datetime(df["ts_ms"], unit="ms", utc=True).dt.round("8h")
    g = df.groupby("slot8h").agg(bn_8h=("bn_8h", "last"), bn_mark=("bn_mark", "last"))
    g = g[g.index <= pd.Timestamp(END_DT)]
    return g


def cluster_day_stats(rows: list[dict[str, Any]], key: str) -> dict[str, Any]:
    if not rows:
        return {"n_ops": 0, "n_days": 0}
    df = pd.DataFrame(rows)
    g = df.groupby("ymd")[key].mean()
    n_d = len(g)
    sd = float(g.std(ddof=1)) if n_d > 1 else 0.0
    t_d = float(g.mean() / (sd / math.sqrt(n_d))) if (n_d >= 3 and sd > 0) else 0.0
    ex3 = float(np.sort(g.to_numpy())[:-3].mean()) if n_d > 5 else None
    return {
        "n_ops": int(len(df)),
        "n_days": int(n_d),
        "mean_bps": round(float(df[key].mean()), 2),
        "day_mean_bps": round(float(g.mean()), 2),
        "t_day": round(t_d, 3),
        "ex3_day_bps": round(ex3, 2) if ex3 is not None else None,
    }


def main() -> None:
    t0 = time.time()
    print("=== E0 FRENTE 2A: HYPERLIQUID vs BINANCE FUNDING & BASIS (DESC A5) ===", flush=True)

    # Check live universe availability in Hyperliquid
    hl_meta = req_json("https://api.hyperliquid.xyz/info", {"type": "metaAndAssetCtxs"})
    hl_uni = {u["name"] for u in hl_meta[0]["universe"]}
    active_coins = [c for c in COINS if c in hl_uni]
    print(f"  HL active match: {len(active_coins)}/{len(COINS)} -> {active_coins}", flush=True)

    panel_map: dict[str, pd.DataFrame] = {}
    all_diffs = []
    all_prems = []
    for c in active_coins:
        try:
            hl = fetch_hl_funding(c)
            bn = fetch_bn_funding(c)
            if hl.empty or bn.empty:
                print(f"  [SKIP] {c}: hl={len(hl)} bn={len(bn)}", flush=True)
                continue
            m = hl.join(bn, how="inner").sort_index()
            m["ymd"] = (m.index.year * 10000 + m.index.month * 100 + m.index.day).astype(np.int32)
            m["diff_bps"] = (m["hl_8h"] - m["bn_8h"]) * 10_000.0
            m["prem_bps"] = m["hl_prem"] * 10_000.0
            m["diff_24h_prev"] = m["diff_bps"].rolling(3, min_periods=3).mean()  # known at slot t
            m["prem_24h_prev"] = m["prem_bps"].rolling(3, min_periods=3).mean()
            m["ret_24h_bps"] = (m["bn_mark"].shift(-3) / m["bn_mark"] - 1.0) * 10_000.0
            # Filter strictly to DESC A5 slots for reporting/eval
            m["is_desc"] = m["ymd"].map(is_desc_ymd).to_numpy(bool)
            assert int(m["ymd"].max()) < HOLDOUT_FIRST_YMD
            panel_map[c] = m
            d_sub = m.loc[m["is_desc"]]
            all_diffs.append(d_sub["diff_bps"].dropna().abs())
            all_prems.append(d_sub["prem_bps"].dropna().abs())
            print(f"  [OK] {c:5s}: common={len(m):4d} desc={int(m['is_desc'].sum()):4d} | |diff| med={d_sub['diff_bps'].abs().median():.2f}bp p90={d_sub['diff_bps'].abs().quantile(0.9):.2f}bp", flush=True)
        except Exception as e:
            print(f"  [ERR] {c}: {e}", flush=True)

    diff_cat = pd.concat(all_diffs).to_numpy(float)
    prem_cat = pd.concat(all_prems).to_numpy(float)
    dist_stats = {
        "n_coins": len(panel_map),
        "n_obs_desc_8h": int(len(diff_cat)),
        "abs_diff_8h_bps": {
            "median": round(float(np.median(diff_cat)), 3),
            "mean": round(float(np.mean(diff_cat)), 3),
            "p75": round(float(np.percentile(diff_cat, 75)), 3),
            "p90": round(float(np.percentile(diff_cat, 90)), 3),
            "p95": round(float(np.percentile(diff_cat, 95)), 3),
            "pct_ge_3bp": round(float((diff_cat >= 3.0).mean() * 100.0), 2),
            "pct_ge_5bp": round(float((diff_cat >= 5.0).mean() * 100.0), 2),
            "pct_ge_10bp": round(float((diff_cat >= 10.0).mean() * 100.0), 2),
        },
        "abs_hl_prem_bps": {
            "median": round(float(np.median(prem_cat)), 3),
            "p75": round(float(np.percentile(prem_cat, 75)), 3),
            "p90": round(float(np.percentile(prem_cat, 90)), 3),
        },
    }
    print(f"\n  [DIST DESC] {dist_stats}", flush=True)

    # --- 2A-1: Delta-neutral cross-exchange funding carry arbitrage (DESC A5) ---
    print("\n=== 2A-1: DELTA-NEUTRAL FUNDING ARB (HL vs BINANCE, DESC A5) ===", flush=True)
    arb_results = []
    for thr in (2.0, 3.0, 5.0):
        for h_slots, h_lbl in ((3, "24H"), (9, "72H"), (21, "7D")):
            trades = []
            for c, m in panel_map.items():
                diff = m["diff_bps"].to_numpy(float)
                d24 = m["diff_24h_prev"].to_numpy(float)
                prem = m["prem_bps"].to_numpy(float)
                ymds = m["ymd"].to_numpy(np.int32)
                is_d = m["is_desc"].to_numpy(bool)
                n = len(m)
                i = 3
                while i < n - h_slots:
                    if not is_d[i] or not np.isfinite(d24[i]) or abs(d24[i]) < thr:
                        i += 1
                        continue
                    # Check exit stays strictly inside < HOLDOUT_FIRST_YMD (already guaranteed by m)
                    side = 1.0 if d24[i] > 0 else -1.0  # +1: short HL / long BN (collect HL - BN)
                    # Funding collected over slots i+1 .. i+h_slots
                    fut_diff = diff[i + 1:i + 1 + h_slots]
                    if np.isnan(fut_diff).any():
                        i += 1
                        continue
                    gross_bps = float(side * fut_diff.sum())
                    # Basis risk proxy: adverse change in HL premium (short HL loses if prem rises)
                    dp_basis = float(-side * (prem[i + h_slots] - prem[i])) if (np.isfinite(prem[i]) and np.isfinite(prem[i + h_slots])) else 0.0
                    trades.append({
                        "coin": c,
                        "ymd": int(ymds[i]),
                        "yr": int(ymds[i]) // 10000,
                        "gross_bps": gross_bps,
                        "net_taker19": gross_bps - 19.0,
                        "net_maker7": gross_bps - 7.0,
                        "net_zero2": gross_bps - 2.0,
                        "basis_pnl_bps": dp_basis,
                        "net_maker7_w_basis": gross_bps + dp_basis - 7.0,
                    })
                    i += h_slots
            sg = cluster_day_stats(trades, "gross_bps")
            sm7 = cluster_day_stats(trades, "net_maker7")
            st19 = cluster_day_stats(trades, "net_taker19")
            sz2 = cluster_day_stats(trades, "net_zero2")
            sb = cluster_day_stats(trades, "net_maker7_w_basis")
            ann_factor = (365.0 * 3.0) / h_slots
            ea = [t["net_maker7"] for t in trades if t["yr"] <= 2024]
            la = [t["net_maker7"] for t in trades if t["yr"] >= 2025]
            row = {
                "thr_bp_8h": thr, "hold": h_lbl,
                "n_ops": sg["n_ops"], "n_days": sg["n_days"],
                "gross_bps": sg.get("mean_bps"), "ann_gross_pct": round((sg.get("mean_bps", 0) or 0) / 100.0 * ann_factor, 2),
                "net_zero2_bps": sz2.get("mean_bps"), "t_day_z2": sz2.get("t_day"),
                "net_maker7_bps": sm7.get("mean_bps"), "t_day_m7": sm7.get("t_day"), "ex3_m7": sm7.get("ex3_day_bps"),
                "net_taker19_bps": st19.get("mean_bps"), "t_day_t19": st19.get("t_day"),
                "net_m7_w_basis_bps": sb.get("mean_bps"), "t_day_m7b": sb.get("t_day"),
                "ea_2024_m7": round(float(np.mean(ea)), 2) if ea else None,
                "la_2526_m7": round(float(np.mean(la)), 2) if la else None,
                "basis_std_bps": round(float(np.std([t["basis_pnl_bps"] for t in trades])), 2) if trades else None,
            }
            arb_results.append(row)
            print(
                f"  thr>={thr:.0f}bp H={h_lbl:3s} | ops={row['n_ops']:4d} d={row['n_days']:3d} | "
                f"gr={row['gross_bps']:+6.2f} ({row['ann_gross_pct']:+5.1f}%a) | "
                f"m7={row['net_maker7_bps']:+6.2f} (t={row['t_day_m7']:+5.2f}, ex3={row['ex3_m7']}) | "
                f"t19={row['net_taker19_bps']:+6.2f} | m7+basis={row['net_m7_w_basis_bps']:+6.2f} (sd_b={row['basis_std_bps']}) | "
                f"24/25={row['ea_2024_m7']}/{row['la_2526_m7']}",
                flush=True,
            )

    # --- 2A-2: Cross-sectional directional signal (HL - BN funding & HL premium, 24h rebalance 00:00 UTC) ---
    print("\n=== 2A-2: CROSS-SECTIONAL DIRECTIONAL (TOP5 vs BOT5, 24H REBAL, DESC A5) ===", flush=True)
    # Build aligned daily (00:00 UTC) matrices
    diff_df = pd.DataFrame({c: m["diff_24h_prev"] for c, m in panel_map.items()})
    prem_df = pd.DataFrame({c: m["prem_24h_prev"] for c, m in panel_map.items()})
    ret_df = pd.DataFrame({c: m["ret_24h_bps"] for c, m in panel_map.items()})
    daily_idx = diff_df.index[diff_df.index.hour == 0]

    xs_results = []
    for sig_name, sig_mat in (("HL_MINUS_BN_FUNDING_24H", diff_df), ("HL_PREMIUM_24H", prem_df)):
        for mode_lbl, mult in (("MOM_LONG_HIGH", 1.0), ("CONTRA_SHORT_HIGH", -1.0)):
            d_rows = []
            for ts in daily_idx:
                ymd = int(ts.strftime("%Y%m%d"))
                if not is_desc_ymd(ymd):
                    continue
                s_row = sig_mat.loc[ts].dropna()
                r_row = ret_df.loc[ts].dropna()
                common = s_row.index.intersection(r_row.index)
                if len(common) < 12:
                    continue
                sr = s_row.loc[common].sort_values()
                bot = sr.index[:5]
                top = sr.index[-5:]
                gross = float(mult * (r_row.loc[top].mean() - r_row.loc[bot].mean()))
                d_rows.append({"ymd": ymd, "yr": ymd // 10000, "gross": gross, "net7": gross - 7.0, "net19": gross - 19.0})
            if not d_rows:
                continue
            df_x = pd.DataFrame(d_rows)
            g = df_x["gross"].to_numpy(float)
            n7 = df_x["net7"].to_numpy(float)
            n19 = df_x["net19"].to_numpy(float)
            sh_g = float(g.mean() / g.std(ddof=1) * math.sqrt(365)) if g.std(ddof=1) > 0 else 0.0
            sh_7 = float(n7.mean() / n7.std(ddof=1) * math.sqrt(365)) if n7.std(ddof=1) > 0 else 0.0
            t_g = float(g.mean() / (g.std(ddof=1) / math.sqrt(len(g)))) if g.std(ddof=1) > 0 else 0.0
            ea = df_x.loc[df_x["yr"] <= 2024, "gross"].mean()
            la = df_x.loc[df_x["yr"] >= 2025, "gross"].mean()
            res = {
                "signal": sig_name, "mode": mode_lbl, "n_days": int(len(df_x)),
                "gross_bps": round(float(g.mean()), 2), "sh_gross": round(sh_g, 3), "t_gross": round(t_g, 3),
                "net7_bps": round(float(n7.mean()), 2), "sh_net7": round(sh_7, 3),
                "net19_bps": round(float(n19.mean()), 2),
                "ea_2024_gr": round(float(ea), 2) if np.isfinite(ea) else None,
                "la_2526_gr": round(float(la), 2) if np.isfinite(la) else None,
            }
            xs_results.append(res)
            print(f"  {sig_name:24s} {mode_lbl:18s} | d={res['n_days']:3d} | gr={res['gross_bps']:+6.2f} (Sh={res['sh_gross']:+5.2f}, t={res['t_gross']:+5.2f}) | n7={res['net7_bps']:+6.2f} | n19={res['net19_bps']:+6.2f} | 24/25={res['ea_2024_gr']}/{res['la_2526_gr']}", flush=True)

    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "particion": "SOLO DESC A5 (2024-01-01 .. 2026-09-30T22:00:00Z); CERO REP / HOLDOUT / HOLDOUT_SELLADO",
        "elapsed_s": round(time.time() - t0, 1),
        "coins_ok": list(panel_map.keys()),
        "dist_stats": dist_stats,
        "block_2a1_funding_arb": arb_results,
        "block_2a2_xs_directional": xs_results,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nWROTE {OUT_JSON} ({OUT_JSON.stat().st_size:,} B) in {payload['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
