#!/usr/bin/env python3
"""E0 DESC A5 — Mercados de prediccion (Polymarket / Kalshi).

Bloque A: Foto microestructural en vivo (spreads bid/ask y profundidad CLOB, CERO PnL).
Bloque B: Calibracion y Favorite-Longshot Bias (FLB) STRICTLY DESC A5 (< 2026-09-30T22:00:00Z).
Bloque C: Sobrerreaccion / reversion de shocks 24h STRICTLY DESC A5 (< 2026-09-30T22:00:00Z).

Cache crudo se guarda FUERA del repo (en scratch). Cero REP, cero HOLDOUT, cero HOLDOUT_SELLADO.
"""
from __future__ import annotations

import concurrent.futures as cf
import datetime as dt
import hashlib
import json
import math
import statistics
import time
import urllib.error
import urllib.request
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

OUT_JSON = Path(__file__).resolve().parent / "E0_RESULTADOS.json"
CACHE_DIR = Path(
    r"C:\Users\nicoc\.gemini\antigravity\brain\417d395c-1bd7-4157-b782-277352881af1\scratch\polymarket_cache"
)
CACHE_DIR.mkdir(parents=True, exist_ok=True)
HIST_CACHE = CACHE_DIR / "prices_v2"
HIST_CACHE.mkdir(parents=True, exist_ok=True)

HOLDOUT_UTC_TS = int(dt.datetime(2026, 9, 30, 22, 0, 0, tzinfo=dt.timezone.utc).timestamp())
HOLDOUT_FIRST_YMD = 20261001
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

RF_ANNUAL = 0.045  # 4.5% USD risk-free opportunity cost
MAX_DESC_MARKETS = 600
MAX_PAGES = 20
HEADERS = {"User-Agent": "Mozilla/5.0 edgelab-research", "Accept": "application/json"}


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
    if ymd >= HOLDOUT_FIRST_YMD or ymd < 20200101:
        return False
    return a5_meses(ymd // 10000)[(ymd // 100) % 100] == "DESC"


def fetch_json(url: str, retries: int = 3, timeout: int = 20) -> Any:
    last_err: Exception | None = None
    for att in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                raise
            last_err = e
            wait = 2.0 * (att + 1) if e.code == 429 else 1.0 * (att + 1)
            time.sleep(wait)
        except Exception as e:
            last_err = e
            time.sleep(1.0 * (att + 1))
    assert last_err is not None
    raise last_err


def parse_ts(s: str | None) -> int | None:
    if not s:
        return None
    s = str(s).strip().replace("Z", "+00:00").replace(" ", "T")
    if s.endswith("+00"):
        s += ":00"
    try:
        d = dt.datetime.fromisoformat(s)
        if d.tzinfo is None:
            d = d.replace(tzinfo=dt.timezone.utc)
        return int(d.timestamp())
    except Exception:
        return None


def parse_list(v: Any) -> list[Any]:
    if isinstance(v, list):
        return v
    if isinstance(v, str):
        try:
            out = json.loads(v)
            return out if isinstance(out, list) else []
        except Exception:
            return []
    return []


def event_key(m: dict[str, Any]) -> str:
    evs = m.get("events")
    if isinstance(evs, list) and evs and isinstance(evs[0], dict):
        ek = evs[0].get("slug") or evs[0].get("id")
        if ek:
            return str(ek)
    slug = str(m.get("slug") or m.get("id"))
    parts = slug.split("-")
    return "-".join(parts[:5]) if len(parts) > 5 else slug


# --- BLOCK A: Live microstructural spread & depth audit (ZERO PnL) ---
def run_block_a() -> dict[str, Any]:
    print("=== BLOCK A: LIVE SPREAD & DEPTH AUDIT (NO PnL) ===", flush=True)
    pm_active = fetch_json(
        "https://gamma-api.polymarket.com/markets?active=true&closed=false&order=volume24hr&ascending=false&limit=60"
    )
    pm_rows = []
    for m in pm_active:
        tids = parse_list(m.get("clobTokenIds"))
        if not tids:
            continue
        try:
            bk = fetch_json(f"https://clob.polymarket.com/book?token_id={tids[0]}", retries=2, timeout=12)
        except Exception:
            continue
        bids = bk.get("bids") or []
        asks = bk.get("asks") or []
        if not bids or not asks:
            continue
        best_bid = max(float(b["price"]) for b in bids)
        best_ask = min(float(a["price"]) for a in asks)
        if best_ask < best_bid:
            continue
        mid = 0.5 * (best_bid + best_ask)
        if not (0.05 <= mid <= 0.95):
            continue
        spread = best_ask - best_bid
        bid_sz = sum(float(b["size"]) * float(b["price"]) for b in bids if float(b["price"]) == best_bid)
        ask_sz = sum(float(a["size"]) * float(a["price"]) for a in asks if float(a["price"]) == best_ask)
        pm_rows.append({
            "question": str(m.get("question", ""))[:65],
            "vol24h": round(float(m.get("volume24hr") or 0.0), 0),
            "mid": round(mid, 4),
            "spread_c": round(spread * 100.0, 2),
            "top_bid_usd": round(bid_sz, 0),
            "top_ask_usd": round(ask_sz, 0),
            "band": "tail" if (mid <= 0.20 or mid >= 0.80) else "mid",
        })

    def _stats(rows: list[dict[str, Any]], key: str) -> dict[str, Any]:
        vals = [r[key] for r in rows]
        if not vals:
            return {"n": 0}
        arr = np.array(vals, float)
        return {
            "n": len(vals),
            "median": round(float(np.median(arr)), 3),
            "mean": round(float(np.mean(arr)), 3),
            "p75": round(float(np.percentile(arr, 75)), 3),
            "p90": round(float(np.percentile(arr, 90)), 3),
        }

    pm_summary = {
        "n_scanned": len(pm_active),
        "n_uncertain_05_95": len(pm_rows),
        "all_spread_c": _stats(pm_rows, "spread_c"),
        "tail_spread_c": _stats([r for r in pm_rows if r["band"] == "tail"], "spread_c"),
        "mid_spread_c": _stats([r for r in pm_rows if r["band"] == "mid"], "spread_c"),
        "top_bid_usd": _stats(pm_rows, "top_bid_usd"),
        "top_ask_usd": _stats(pm_rows, "top_ask_usd"),
        "samples": pm_rows[:8],
    }
    print(f"  [PM LIVE] uncertain={len(pm_rows)} | all_spread_c={pm_summary['all_spread_c']} | tail={pm_summary['tail_spread_c']} | mid={pm_summary['mid_spread_c']}", flush=True)

    # Kalshi non-MVE open sample (use events endpoint with liquid volume)
    k_rows = []
    try:
        ev_res = fetch_json("https://api.elections.kalshi.com/trade-api/v2/events?status=open&with_nested_markets=true&limit=100", timeout=25)
        for ev in ev_res.get("events", []):
            for km in ev.get("markets", []):
                if km.get("mve_collection_ticker"):
                    continue
                yb = km.get("yes_bid_dollars")
                ya = km.get("yes_ask_dollars")
                vol24 = float(km.get("volume_24h_fp") or 0.0)
                if yb is None or ya is None or vol24 < 50.0:
                    continue
                bf, af = float(yb), float(ya)
                if af < bf or bf <= 0.0 or af >= 1.0:
                    continue
                mid = 0.5 * (bf + af)
                if not (0.05 <= mid <= 0.95):
                    continue
                k_rows.append({
                    "ticker": km.get("ticker"),
                    "vol24": round(vol24, 0),
                    "mid": round(mid, 4),
                    "spread_c": round((af - bf) * 100.0, 2),
                    "band": "tail" if (mid <= 0.20 or mid >= 0.80) else "mid",
                })
    except Exception as e:
        print(f"  [KALSHI LIVE WARN] {e}", flush=True)

    k_summary = {
        "n_liquid_05_95_vol50": len(k_rows),
        "all_spread_c": _stats(k_rows, "spread_c"),
        "tail_spread_c": _stats([r for r in k_rows if r["band"] == "tail"], "spread_c"),
        "mid_spread_c": _stats([r for r in k_rows if r["band"] == "mid"], "spread_c"),
        "samples": sorted(k_rows, key=lambda x: -x["vol24"])[:8],
    }
    print(f"  [KALSHI LIVE] liquid={len(k_rows)} | all_spread_c={k_summary['all_spread_c']}", flush=True)
    return {"polymarket": pm_summary, "kalshi": k_summary}


# --- Download resolved DESC A5 Polymarket markets ---
def load_desc_markets() -> list[dict[str, Any]]:
    meta_cache = CACHE_DIR / "resolved_markets_desc.json"
    if meta_cache.exists():
        data = json.loads(meta_cache.read_text(encoding="utf-8"))
        print(f"  [CACHE] loaded {len(data)} DESC resolved markets", flush=True)
        return data

    print("=== FETCHING RESOLVED POLYMARKET MARKETS (< 2026-09-30T22:00:00Z, DESC A5 ONLY) ===", flush=True)
    desc_markets: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for page in range(MAX_PAGES):
        offset = page * 100
        url = (
            "https://gamma-api.polymarket.com/markets?closed=true&limit=100"
            f"&offset={offset}&end_date_max=2026-09-30T22:00:00Z&order=volumeNum&ascending=false"
        )
        batch = fetch_json(url, timeout=25)
        if not batch:
            break
        min_vol_page = 1e18
        for m in batch:
            mid_id = str(m.get("id"))
            if mid_id in seen_ids:
                continue
            seen_ids.add(mid_id)
            vol = float(m.get("volumeNum") or 0.0)
            min_vol_page = min(min_vol_page, vol)
            if vol < 100_000.0:
                continue
            outcomes = [str(o).strip().lower() for o in parse_list(m.get("outcomes"))]
            oprices = parse_list(m.get("outcomePrices"))
            tids = parse_list(m.get("clobTokenIds"))
            if len(outcomes) != 2 or len(oprices) != 2 or len(tids) != 2:
                continue
            if "yes" not in outcomes or "no" not in outcomes:
                continue
            yi = outcomes.index("yes")
            ni = outcomes.index("no")
            try:
                py_res = float(oprices[yi])
                pn_res = float(oprices[ni])
            except Exception:
                continue
            if py_res >= 0.99 and pn_res <= 0.01:
                resolved_yes = 1
            elif py_res <= 0.01 and pn_res >= 0.99:
                resolved_yes = 0
            else:
                continue
            cts = parse_ts(m.get("closedTime")) or parse_ts(m.get("endDate"))
            if cts is None or cts >= HOLDOUT_UTC_TS:
                continue
            closed_ymd = int(dt.datetime.fromtimestamp(cts, tz=dt.timezone.utc).strftime("%Y%m%d"))
            if not is_desc_ymd(closed_ymd):
                continue
            # Strict assertion: zero REP, zero HOLDOUT, zero TERMINAL
            assert closed_ymd < HOLDOUT_FIRST_YMD
            assert a5_meses(closed_ymd // 10000)[(closed_ymd // 100) % 100] == "DESC"
            desc_markets.append({
                "id": mid_id,
                "question": str(m.get("question", ""))[:90],
                "event_key": event_key(m),
                "vol": round(vol, 2),
                "yes_tid": str(tids[yi]),
                "resolved_yes": resolved_yes,
                "closed_ts": cts,
                "closed_ymd": closed_ymd,
            })
        print(f"  page {page:2d} offset={offset:4d} min_vol=${min_vol_page:,.0f} | desc_so_far={len(desc_markets)}", flush=True)
        if len(desc_markets) >= MAX_DESC_MARKETS or min_vol_page < 100_000.0:
            break
        time.sleep(0.15)

    desc_markets = sorted(desc_markets, key=lambda x: -x["vol"])[:MAX_DESC_MARKETS]
    meta_cache.write_text(json.dumps(desc_markets), encoding="utf-8")
    print(f"  [SAVED CACHE] {len(desc_markets)} DESC markets (events={len({m['event_key'] for m in desc_markets})})", flush=True)
    return desc_markets


def fetch_history_one(m: dict[str, Any]) -> tuple[str, list[tuple[int, float]], str]:
    tid = m["yes_tid"]
    fp = HIST_CACHE / f"{tid}.json"
    if fp.exists():
        raw = json.loads(fp.read_text(encoding="utf-8"))
        return m["id"], raw, "cache"
    url = f"https://data-api.polymarket.com/v2/prices-history?token_id={tid}&interval=max&bucket_seconds=86400"
    try:
        res = fetch_json(url, retries=3, timeout=20)
        data = res.get("data", []) if isinstance(res, dict) else []
        pts = [(int(p["timestamp"]), float(p["price"])) for p in data if p.get("price") is not None]
        pts.sort(key=lambda x: x[0])
        fp.write_text(json.dumps(pts), encoding="utf-8")
        return m["id"], pts, "ok" if pts else "empty"
    except urllib.error.HTTPError as e:
        return m["id"], [], f"http_{e.code}"
    except Exception:
        return m["id"], [], "err"


def cluster_stats(rows: list[dict[str, Any]], val_key: str) -> dict[str, Any]:
    if not rows:
        return {"n_ops": 0, "n_events": 0}
    by_ev: dict[str, list[float]] = defaultdict(list)
    for r in rows:
        by_ev[r["event_key"]].append(float(r[val_key]))
    ev_means = np.array([float(np.mean(vs)) for vs in by_ev.values()], float)
    n_ev = len(ev_means)
    mu_op = float(np.mean([r[val_key] for r in rows]))
    mu_ev = float(ev_means.mean())
    sd_ev = float(ev_means.std(ddof=1)) if n_ev > 1 else 0.0
    t_ev = float(mu_ev / (sd_ev / math.sqrt(n_ev))) if (n_ev >= 3 and sd_ev > 0) else 0.0
    ex3 = float(np.sort(ev_means)[:-3].mean()) if n_ev > 5 else None
    return {
        "n_ops": len(rows),
        "n_events": n_ev,
        "mean_op": round(mu_op, 4),
        "mean_ev": round(mu_ev, 4),
        "t_ev": round(t_ev, 3),
        "ex3_ev": round(ex3, 4) if ex3 is not None else None,
    }


def main() -> None:
    t0 = time.time()
    block_a = run_block_a()
    # Real half-spread cost measured from live Polymarket CLOB (fallback conservatively to 0.01 = 1c)
    pm_tail_med = block_a["polymarket"]["tail_spread_c"].get("median") or 1.0
    pm_mid_med = block_a["polymarket"]["mid_spread_c"].get("median") or 1.0
    cost_tail_half = max(pm_tail_med, 0.2) / 100.0 * 0.5   # taker entry half-spread
    cost_mid_rt = max(pm_mid_med, 0.2) / 100.0              # taker round-trip 1 full spread
    print(f"  [COSTS] tail_half_spread={cost_tail_half*100:.2f}c | mid_rt_spread={cost_mid_rt*100:.2f}c", flush=True)

    markets = load_desc_markets()
    print(f"\n=== FETCHING V2 PRICE HISTORIES FOR {len(markets)} DESC MARKETS ===", flush=True)
    hist_map: dict[str, list[tuple[int, float]]] = {}
    status_cnt: dict[str, int] = defaultdict(int)
    with cf.ThreadPoolExecutor(max_workers=6) as ex:
        for i, (mid_id, pts, st) in enumerate(ex.map(fetch_history_one, markets), 1):
            status_cnt[st] += 1
            if len(pts) >= 3:
                hist_map[mid_id] = pts
            if i % 100 == 0 or i == len(markets):
                print(f"  fetched {i}/{len(markets)} | valid(>=3pts)={len(hist_map)} | status={dict(status_cnt)}", flush=True)

    # --- BLOCK B: Calibration & Favorite-Longshot Bias (DESC A5) ---
    print("\n=== BLOCK B: CALIBRATION & FAVORITE-LONGSHOT BIAS (DESC A5) ===", flush=True)
    bands = [(0.02, 0.10), (0.10, 0.20), (0.20, 0.35), (0.35, 0.65), (0.65, 0.80), (0.80, 0.90), (0.90, 0.98)]
    flb_results: dict[str, Any] = {}
    for h_days in (7, 3, 1):
        obs = []
        for m in markets:
            pts = hist_map.get(m["id"])
            if not pts:
                continue
            target_ts = m["closed_ts"] - h_days * 86400
            cand = [p for p in pts if p[0] <= target_ts]
            if not cand:
                continue
            ts_obs, price = cand[-1]
            # Require snapshot reasonably close to target (within 3 days) and strictly in (0.01, 0.99)
            if (target_ts - ts_obs) > 3 * 86400 or not (0.01 < price < 0.99):
                continue
            actual_hold = max((m["closed_ts"] - ts_obs) / 86400.0, 0.5)
            yr = int(dt.datetime.fromtimestamp(m["closed_ts"], tz=dt.timezone.utc).year)
            obs.append({
                "id": m["id"],
                "event_key": m["event_key"],
                "price": price,
                "res": m["resolved_yes"],
                "hold_d": actual_hold,
                "yr": yr,
            })

        band_rows = []
        for lo, hi in bands:
            sub = [o for o in obs if lo <= o["price"] < hi]
            if not sub:
                continue
            evs = defaultdict(list)
            for o in sub:
                evs[o["event_key"]].append(o["res"] - o["price"])
            ev_m = np.array([np.mean(v) for v in evs.values()], float)
            avg_p = float(np.mean([o["price"] for o in sub]))
            win_r = float(np.mean([o["res"] for o in sub]))
            t_ev = float(ev_m.mean() / (ev_m.std(ddof=1) / math.sqrt(len(ev_m)))) if (len(ev_m) >= 3 and ev_m.std(ddof=1) > 0) else 0.0
            band_rows.append({
                "band": f"{lo:.2f}-{hi:.2f}",
                "n": len(sub),
                "n_ev": len(evs),
                "avg_p": round(avg_p, 4),
                "realized": round(win_r, 4),
                "edge_pp": round((win_r - avg_p) * 100.0, 2),
                "t_ev": round(t_ev, 3),
            })

        # Explicit tradeable strategies: BUY YES if p >= 0.85, BUY NO if p <= 0.15 (cost = half_spread / 1 full spread)
        def eval_flb_strat(sub_list: list[dict[str, Any]], label: str) -> dict[str, Any]:
            trades = []
            for o in sub_list:
                if o["price"] >= 0.85:
                    entry_g = o["price"]
                    pay = float(o["res"])
                else:
                    entry_g = 1.0 - o["price"]
                    pay = float(1 - o["res"])
                e1 = min(entry_g + cost_tail_half, 0.999)
                e2 = min(entry_g + 2.0 * cost_tail_half, 0.999)
                roi_g = (pay - entry_g) / entry_g * 100.0
                roi_1 = (pay - e1) / e1 * 100.0
                roi_2 = (pay - e2) / e2 * 100.0
                rf_period = RF_ANNUAL * (o["hold_d"] / 365.0) * 100.0
                trades.append({
                    "event_key": o["event_key"],
                    "roi_g": roi_g,
                    "roi_1": roi_1,
                    "roi_2": roi_2,
                    "ex_rf_1": roi_1 - rf_period,
                    "hold_d": o["hold_d"],
                    "yr": o["yr"],
                })
            if not trades:
                return {"strat": label, "n_ops": 0}
            sg = cluster_stats(trades, "roi_g")
            s1 = cluster_stats(trades, "roi_1")
            s2 = cluster_stats(trades, "roi_2")
            sr = cluster_stats(trades, "ex_rf_1")
            avg_h = float(np.mean([t["hold_d"] for t in trades]))
            ann_ex_rf = sr["mean_op"] * (365.0 / max(avg_h, 0.5))
            ea = [t["roi_1"] for t in trades if t["yr"] <= 2024]
            la = [t["roi_1"] for t in trades if t["yr"] >= 2025]
            return {
                "strat": label,
                "n_ops": s1["n_ops"],
                "n_events": s1["n_events"],
                "avg_hold_d": round(avg_h, 2),
                "roi_gross_pct": sg["mean_op"],
                "roi_net1x_pct": s1["mean_op"],
                "roi_net2x_pct": s2["mean_op"],
                "t_ev_net1x": s1["t_ev"],
                "t_ev_net2x": s2["t_ev"],
                "ex3_ev_net1x": s1["ex3_ev"],
                "ann_excess_rf_pct": round(ann_ex_rf, 2),
                "ea_le2024_net1x": round(float(np.mean(ea)), 3) if ea else None,
                "la_ge2025_net1x": round(float(np.mean(la)), 3) if la else None,
            }

        fav_sub = [o for o in obs if o["price"] >= 0.85]
        lng_sub = [o for o in obs if o["price"] <= 0.15]
        s_all = eval_flb_strat(fav_sub + lng_sub, f"FLB_ALL_H{h_days}D")
        s_fav = eval_flb_strat(fav_sub, f"BUY_FAV_GE85_H{h_days}D")
        s_lng = eval_flb_strat(lng_sub, f"FADE_LNG_LE15_H{h_days}D")
        flb_results[f"H{h_days}D"] = {"n_obs": len(obs), "bands": band_rows, "strategies": [s_all, s_fav, s_lng]}
        print(f"  [H={h_days}d] n_obs={len(obs)} | {s_all}", flush=True)
        for br in band_rows:
            print(f"    {br['band']}: n={br['n']:3d} ev={br['n_ev']:3d} avg_p={br['avg_p']:.3f} real={br['realized']:.3f} edge={br['edge_pp']:+5.2f}pp t={br['t_ev']:+5.2f}", flush=True)

    # --- BLOCK C: 24h Shock Reversion (DESC A5, vol >= $250K, |dp| >= 0.15) ---
    print("\n=== BLOCK C: 24H SHOCK REVERSION (|dp|>=0.15, p in [0.15, 0.85], DESC A5) ===", flush=True)
    shocks = {1: [], 3: []}
    for m in markets:
        if m["vol"] < 250_000.0:
            continue
        pts = hist_map.get(m["id"])
        if not pts or len(pts) < 6:
            continue
        last_idx = -10
        for i in range(1, len(pts) - 3):
            if i - last_idx < 3:
                continue
            ts_prev, p_prev = pts[i - 1]
            ts_cur, p_cur = pts[i]
            if (ts_cur - ts_prev) > 2 * 86400:
                continue
            if (m["closed_ts"] - ts_cur) < 4 * 86400:
                continue
            if not (0.15 <= p_cur <= 0.85):
                continue
            dp = p_cur - p_prev
            if abs(dp) < 0.15:
                continue
            last_idx = i
            side = -1.0 if dp > 0 else 1.0  # fade the jump
            yr = int(dt.datetime.fromtimestamp(ts_cur, tz=dt.timezone.utc).year)
            for h in (1, 3):
                if i + h < len(pts) and (pts[i + h][0] - ts_cur) <= (h + 1) * 86400 and pts[i + h][0] < m["closed_ts"]:
                    ret_g_c = side * (pts[i + h][1] - p_cur) * 100.0  # cents
                    shocks[h].append({
                        "event_key": m["event_key"],
                        "ret_g_c": ret_g_c,
                        "ret_1_c": ret_g_c - cost_mid_rt * 100.0,
                        "ret_2_c": ret_g_c - 2.0 * cost_mid_rt * 100.0,
                        "yr": yr,
                    })

    shock_summary = {}
    for h in (1, 3):
        rows = shocks[h]
        sg = cluster_stats(rows, "ret_g_c")
        s1 = cluster_stats(rows, "ret_1_c")
        s2 = cluster_stats(rows, "ret_2_c")
        ea = [r["ret_1_c"] for r in rows if r["yr"] <= 2024]
        la = [r["ret_1_c"] for r in rows if r["yr"] >= 2025]
        shock_summary[f"H{h}D"] = {
            "n_ops": s1["n_ops"],
            "n_events": s1["n_events"],
            "gross_c": sg["mean_op"],
            "net1x_c": s1["mean_op"],
            "net2x_c": s2["mean_op"],
            "t_ev_gross": sg["t_ev"],
            "t_ev_net1x": s1["t_ev"],
            "ex3_ev_net1x": s1["ex3_ev"],
            "ea_le2024_net1x_c": round(float(np.mean(ea)), 3) if ea else None,
            "la_ge2025_net1x_c": round(float(np.mean(la)), 3) if la else None,
        }
        print(f"  [SHOCK h={h}d] {shock_summary[f'H{h}D']}", flush=True)

    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "particion": "SOLO DESC A5 (< 2026-09-30T22:00:00Z); CERO REP / HOLDOUT / HOLDOUT_SELLADO",
        "elapsed_s": round(time.time() - t0, 1),
        "costs_used": {"tail_half_spread_c": round(cost_tail_half * 100.0, 3), "mid_rt_spread_c": round(cost_mid_rt * 100.0, 3)},
        "n_desc_markets_selected": len(markets),
        "n_desc_markets_with_history": len(hist_map),
        "history_fetch_status": dict(status_cnt),
        "block_a_live_microstructure": block_a,
        "block_b_flb_desc": flb_results,
        "block_c_shocks_desc": shock_summary,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nWROTE {OUT_JSON} ({OUT_JSON.stat().st_size:,} B) in {payload['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
