#!/usr/bin/env python3
"""E0 Frente 1B — Polymarket TIER MEDIANO ($50K - $1M vol) STRICTLY DESC A5 (< 2026-09-30T22:00:00Z).

Bloque A: Spread real y profundidad en vivo para mercados activos medianos ($10K <= vol24h <= $150K).
Bloque B: Calibracion y FLB (taker vs maker 0c) en mercados resueltos DESC ($50K-$1M).
Bloque C: Reversion de shocks 24h (|dp|>=15c, p in [0.15, 0.85]) taker vs maker 0c.

Cache crudo FUERA del repo (en scratch). Cero REP, cero HOLDOUT, cero HOLDOUT_SELLADO.
"""
from __future__ import annotations

import concurrent.futures as cf
import datetime as dt
import hashlib
import json
import math
import time
import urllib.error
import urllib.request
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

OUT_JSON = Path(__file__).resolve().parent / "E0_MIDTIER_RESULTADOS.json"
CACHE_DIR = Path(
    r"C:\Users\nicoc\.gemini\antigravity\brain\417d395c-1bd7-4157-b782-277352881af1\scratch\polymarket_cache"
)
CACHE_DIR.mkdir(parents=True, exist_ok=True)
HIST_CACHE = CACHE_DIR / "midtier_prices_v2"
HIST_CACHE.mkdir(parents=True, exist_ok=True)

HOLDOUT_UTC_TS = int(dt.datetime(2026, 9, 30, 22, 0, 0, tzinfo=dt.timezone.utc).timestamp())
HOLDOUT_FIRST_YMD = 20261001
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

RF_ANNUAL = 0.045
MAX_DESC_MARKETS = 600
MAX_PAGES = 25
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
            time.sleep(2.0 * (att + 1) if e.code == 429 else 1.0 * (att + 1))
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


def run_block_a_midtier() -> dict[str, Any]:
    print("=== BLOCK A (MID-TIER): LIVE SPREAD & DEPTH ($10K <= vol24h <= $150K) ===", flush=True)
    rows = []
    seen = set()
    for offset in (0, 100, 200):
        url = (
            "https://gamma-api.polymarket.com/markets?active=true&closed=false"
            f"&order=volume24hr&ascending=false&limit=100&offset={offset}"
        )
        batch = fetch_json(url)
        for m in batch:
            mid_id = str(m.get("id"))
            if mid_id in seen:
                continue
            seen.add(mid_id)
            v24 = float(m.get("volume24hr") or 0.0)
            if not (10_000.0 <= v24 <= 150_000.0):
                continue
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
            bb = max(float(b["price"]) for b in bids)
            ba = min(float(a["price"]) for a in asks)
            if ba < bb:
                continue
            mid = 0.5 * (bb + ba)
            if not (0.05 <= mid <= 0.95):
                continue
            bid_sz = sum(float(b["size"]) * float(b["price"]) for b in bids if float(b["price"]) == bb)
            ask_sz = sum(float(a["size"]) * float(a["price"]) for a in asks if float(a["price"]) == ba)
            rows.append({
                "question": str(m.get("question", ""))[:65],
                "vol24h": round(v24, 0),
                "mid": round(mid, 4),
                "spread_c": round((ba - bb) * 100.0, 2),
                "top_bid_usd": round(bid_sz, 0),
                "top_ask_usd": round(ask_sz, 0),
                "band": "tail" if (mid <= 0.20 or mid >= 0.80) else "mid",
            })
            if len(rows) >= 60:
                break
        if len(rows) >= 60:
            break

    def _stats(sub: list[dict[str, Any]], key: str) -> dict[str, Any]:
        vals = [r[key] for r in sub]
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

    out = {
        "n_uncertain_05_95": len(rows),
        "all_spread_c": _stats(rows, "spread_c"),
        "tail_spread_c": _stats([r for r in rows if r["band"] == "tail"], "spread_c"),
        "mid_spread_c": _stats([r for r in rows if r["band"] == "mid"], "spread_c"),
        "top_bid_usd": _stats(rows, "top_bid_usd"),
        "top_ask_usd": _stats(rows, "top_ask_usd"),
        "samples": rows[:8],
    }
    print(f"  [PM MID LIVE] n={len(rows)} | all={out['all_spread_c']} | tail={out['tail_spread_c']} | mid={out['mid_spread_c']}", flush=True)
    return out


def load_midtier_desc_markets() -> list[dict[str, Any]]:
    meta_cache = CACHE_DIR / "midtier_resolved_markets_desc.json"
    if meta_cache.exists():
        data = json.loads(meta_cache.read_text(encoding="utf-8"))
        print(f"  [CACHE] loaded {len(data)} mid-tier DESC markets", flush=True)
        return data

    print("=== FETCHING MID-TIER RESOLVED MARKETS ($50K-$1M, DESC A5 ONLY) ===", flush=True)
    desc_markets: list[dict[str, Any]] = []
    seen: set[str] = set()
    # Pull from high end ($1M down) and sample offsets to get diverse categories (not just same week!)
    for page in range(MAX_PAGES):
        offset = page * 100
        url = (
            "https://gamma-api.polymarket.com/markets?closed=true&limit=100"
            f"&offset={offset}&end_date_max=2026-09-30T22:00:00Z"
            "&volume_num_min=50000&volume_num_max=1000000&order=volumeNum&ascending=false"
        )
        try:
            batch = fetch_json(url, timeout=25)
        except urllib.error.HTTPError as e:
            if e.code == 422:
                print(f"  page {page:2d} hit offset cap (422), keeping {len(desc_markets)} markets", flush=True)
                break
            raise
        if not batch:
            break
        for m in batch:
            mid_id = str(m.get("id"))
            if mid_id in seen:
                continue
            seen.add(mid_id)
            vol = float(m.get("volumeNum") or 0.0)
            if not (50_000.0 <= vol <= 1_000_000.0):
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
                py_res, pn_res = float(oprices[yi]), float(oprices[ni])
            except Exception:
                continue
            if py_res >= 0.99 and pn_res <= 0.01:
                ry = 1
            elif py_res <= 0.01 and pn_res >= 0.99:
                ry = 0
            else:
                continue
            cts = parse_ts(m.get("closedTime")) or parse_ts(m.get("endDate"))
            if cts is None or cts >= HOLDOUT_UTC_TS:
                continue
            closed_ymd = int(dt.datetime.fromtimestamp(cts, tz=dt.timezone.utc).strftime("%Y%m%d"))
            if not is_desc_ymd(closed_ymd):
                continue
            assert closed_ymd < HOLDOUT_FIRST_YMD
            assert a5_meses(closed_ymd // 10000)[(closed_ymd // 100) % 100] == "DESC"
            desc_markets.append({
                "id": mid_id,
                "question": str(m.get("question", ""))[:90],
                "event_key": event_key(m),
                "vol": round(vol, 2),
                "yes_tid": str(tids[yi]),
                "resolved_yes": ry,
                "closed_ts": cts,
                "closed_ymd": closed_ymd,
            })
        if page % 5 == 0 or len(desc_markets) >= MAX_DESC_MARKETS:
            print(f"  page {page:2d} desc_so_far={len(desc_markets)}", flush=True)
        if len(desc_markets) >= MAX_DESC_MARKETS:
            break
        time.sleep(0.12)

    desc_markets = desc_markets[:MAX_DESC_MARKETS]
    meta_cache.write_text(json.dumps(desc_markets), encoding="utf-8")
    print(f"  [SAVED] {len(desc_markets)} mid-tier DESC markets (events={len({m['event_key'] for m in desc_markets})})", flush=True)
    return desc_markets


def fetch_history_one(m: dict[str, Any]) -> tuple[str, list[tuple[int, float]], str]:
    tid = m["yes_tid"]
    fp = HIST_CACHE / f"{tid}.json"
    if fp.exists():
        return m["id"], json.loads(fp.read_text(encoding="utf-8")), "cache"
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
    sd_ev = float(ev_means.std(ddof=1)) if n_ev > 1 else 0.0
    t_ev = float(ev_means.mean() / (sd_ev / math.sqrt(n_ev))) if (n_ev >= 3 and sd_ev > 0) else 0.0
    ex3 = float(np.sort(ev_means)[:-3].mean()) if n_ev > 5 else None
    return {
        "n_ops": len(rows),
        "n_events": n_ev,
        "mean_op": round(mu_op, 4),
        "t_ev": round(t_ev, 3),
        "ex3_ev": round(ex3, 4) if ex3 is not None else None,
    }


def main() -> None:
    t0 = time.time()
    block_a = run_block_a_midtier()
    pm_tail_med = block_a["tail_spread_c"].get("median") or 2.0
    pm_mid_med = block_a["mid_spread_c"].get("median") or 2.0
    cost_tail_half = max(pm_tail_med, 0.2) / 100.0 * 0.5
    cost_mid_rt = max(pm_mid_med, 0.2) / 100.0
    print(f"  [MID COSTS] tail_half_spread={cost_tail_half*100:.2f}c | mid_rt_spread={cost_mid_rt*100:.2f}c", flush=True)

    markets = load_midtier_desc_markets()
    hist_map: dict[str, list[tuple[int, float]]] = {}
    status_cnt: dict[str, int] = defaultdict(int)
    with cf.ThreadPoolExecutor(max_workers=6) as ex:
        for i, (mid_id, pts, st) in enumerate(ex.map(fetch_history_one, markets), 1):
            status_cnt[st] += 1
            if len(pts) >= 3:
                hist_map[mid_id] = pts
            if i % 150 == 0 or i == len(markets):
                print(f"  fetched {i}/{len(markets)} | valid={len(hist_map)} | status={dict(status_cnt)}", flush=True)

    # Block B: FLB (taker vs maker 0c)
    bands = [(0.02, 0.10), (0.10, 0.20), (0.20, 0.35), (0.35, 0.65), (0.65, 0.80), (0.80, 0.90), (0.90, 0.98)]
    flb_res = {}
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
            if (target_ts - ts_obs) > 3 * 86400 or not (0.01 < price < 0.99):
                continue
            hold_d = max((m["closed_ts"] - ts_obs) / 86400.0, 0.5)
            yr = int(dt.datetime.fromtimestamp(m["closed_ts"], tz=dt.timezone.utc).year)
            obs.append({"event_key": m["event_key"], "price": price, "res": m["resolved_yes"], "hold_d": hold_d, "yr": yr})

        def eval_s(sub_list: list[dict[str, Any]], label: str) -> dict[str, Any]:
            tr = []
            for o in sub_list:
                eg = o["price"] if o["price"] >= 0.85 else (1.0 - o["price"])
                pay = float(o["res"]) if o["price"] >= 0.85 else float(1 - o["res"])
                e1 = min(eg + cost_tail_half, 0.999)
                e2 = min(eg + 2.0 * cost_tail_half, 0.999)
                rg = (pay - eg) / eg * 100.0
                r1 = (pay - e1) / e1 * 100.0
                r2 = (pay - e2) / e2 * 100.0
                rf_p = RF_ANNUAL * (o["hold_d"] / 365.0) * 100.0
                tr.append({"event_key": o["event_key"], "rg": rg, "r1": r1, "r2": r2, "ex_rf_m": rg - rf_p, "hold_d": o["hold_d"], "yr": o["yr"]})
            if not tr:
                return {"strat": label, "n_ops": 0}
            sg, s1, s2, sr = cluster_stats(tr, "rg"), cluster_stats(tr, "r1"), cluster_stats(tr, "r2"), cluster_stats(tr, "ex_rf_m")
            avg_h = float(np.mean([t["hold_d"] for t in tr]))
            ea = [t["r1"] for t in tr if t["yr"] <= 2024]
            la = [t["r1"] for t in tr if t["yr"] >= 2025]
            return {
                "strat": label, "n_ops": s1["n_ops"], "n_events": s1["n_events"],
                "avg_hold_d": round(avg_h, 2),
                "maker_gross_pct": sg["mean_op"], "t_ev_maker": sg["t_ev"], "ex3_maker": sg["ex3_ev"],
                "taker1x_pct": s1["mean_op"], "taker2x_pct": s2["mean_op"], "t_ev_taker1x": s1["t_ev"],
                "ann_ex_rf_maker_pct": round(sr["mean_op"] * (365.0 / max(avg_h, 0.5)), 2),
                "ea_le2024_t1": round(float(np.mean(ea)), 3) if ea else None,
                "la_ge2025_t1": round(float(np.mean(la)), 3) if la else None,
            }

        fav = [o for o in obs if o["price"] >= 0.85]
        lng = [o for o in obs if o["price"] <= 0.15]
        b_rows = []
        for lo, hi in bands:
            sub = [o for o in obs if lo <= o["price"] < hi]
            if not sub:
                continue
            evs = defaultdict(list)
            for o in sub:
                evs[o["event_key"]].append(o["res"] - o["price"])
            em = np.array([np.mean(v) for v in evs.values()], float)
            ap = float(np.mean([o["price"] for o in sub]))
            wr = float(np.mean([o["res"] for o in sub]))
            tev = float(em.mean() / (em.std(ddof=1) / math.sqrt(len(em)))) if (len(em) >= 3 and em.std(ddof=1) > 0) else 0.0
            b_rows.append({"band": f"{lo:.2f}-{hi:.2f}", "n": len(sub), "n_ev": len(evs), "avg_p": round(ap, 4), "realized": round(wr, 4), "edge_pp": round((wr - ap) * 100.0, 2), "t_ev": round(tev, 3)})
        strats = [eval_s(fav + lng, f"FLB_ALL_H{h_days}D"), eval_s(fav, f"BUY_FAV_GE85_H{h_days}D"), eval_s(lng, f"FADE_LNG_LE15_H{h_days}D")]
        flb_res[f"H{h_days}D"] = {"n_obs": len(obs), "bands": b_rows, "strategies": strats}
        print(f"  [MID H={h_days}d] n_obs={len(obs)} | {strats[0]} | {strats[1]} | {strats[2]}", flush=True)

    # Block C: 24h Shock Reversion (taker vs maker 0c)
    shocks = {1: [], 3: []}
    for m in markets:
        pts = hist_map.get(m["id"])
        if not pts or len(pts) < 6:
            continue
        last_i = -10
        for i in range(1, len(pts) - 3):
            if i - last_i < 3:
                continue
            tp, pp = pts[i - 1]
            tc, pc = pts[i]
            if (tc - tp) > 2 * 86400 or (m["closed_ts"] - tc) < 4 * 86400:
                continue
            if not (0.15 <= pc <= 0.85) or abs(pc - pp) < 0.15:
                continue
            last_i = i
            side = -1.0 if (pc - pp) > 0 else 1.0
            yr = int(dt.datetime.fromtimestamp(tc, tz=dt.timezone.utc).year)
            for h in (1, 3):
                if i + h < len(pts) and (pts[i + h][0] - tc) <= (h + 1) * 86400 and pts[i + h][0] < m["closed_ts"]:
                    gc_c = side * (pts[i + h][1] - pc) * 100.0
                    shocks[h].append({
                        "event_key": m["event_key"],
                        "maker_c": gc_c,
                        "taker1_c": gc_c - cost_mid_rt * 100.0,
                        "taker2_c": gc_c - 2.0 * cost_mid_rt * 100.0,
                        "yr": yr,
                    })

    sh_out = {}
    for h in (1, 3):
        rows = shocks[h]
        sm, s1, s2 = cluster_stats(rows, "maker_c"), cluster_stats(rows, "taker1_c"), cluster_stats(rows, "taker2_c")
        ea = [r["maker_c"] for r in rows if r["yr"] <= 2024]
        la = [r["maker_c"] for r in rows if r["yr"] >= 2025]
        sh_out[f"H{h}D"] = {
            "n_ops": sm["n_ops"], "n_events": sm["n_events"],
            "maker_0c": sm["mean_op"], "t_ev_maker": sm["t_ev"], "ex3_maker": sm["ex3_ev"],
            "taker1x_c": s1["mean_op"], "t_ev_taker1x": s1["t_ev"],
            "taker2x_c": s2["mean_op"], "t_ev_taker2x": s2["t_ev"],
            "ea_le2024_maker_c": round(float(np.mean(ea)), 3) if ea else None,
            "la_ge2025_maker_c": round(float(np.mean(la)), 3) if la else None,
        }
        print(f"  [MID SHOCK h={h}d] {sh_out[f'H{h}D']}", flush=True)

    payload = {
        "generado_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "particion": "SOLO DESC A5 (< 2026-09-30T22:00:00Z); CERO REP / HOLDOUT / HOLDOUT_SELLADO",
        "elapsed_s": round(time.time() - t0, 1),
        "costs_used": {"tail_half_spread_c": round(cost_tail_half * 100.0, 3), "mid_rt_spread_c": round(cost_mid_rt * 100.0, 3)},
        "n_markets": len(markets), "n_with_history": len(hist_map),
        "history_fetch_status": dict(status_cnt),
        "block_a_midtier_live": block_a,
        "block_b_midtier_flb": flb_res,
        "block_c_midtier_shocks": sh_out,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"WROTE {OUT_JSON} ({OUT_JSON.stat().st_size:,} B) in {payload['elapsed_s']}s", flush=True)


if __name__ == "__main__":
    main()
