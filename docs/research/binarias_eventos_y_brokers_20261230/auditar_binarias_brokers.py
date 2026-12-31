#!/usr/bin/env python3
"""Live public API audit of binary/event-contract payouts & spreads (Deriv v1 WS + Kalshi v2 Read REST).

Uses documented public endpoints only. NO logins, NO Cloudflare/CAPTCHA evasion, NO OTC scraping.
Outputs JSON to docs/research/binarias_eventos_y_brokers_20261230/BROKER_AUDIT_LIVE.json.
"""
from __future__ import annotations

import asyncio
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
import websockets

import os
OUT_PATH = Path(
    os.environ.get(
        "BROKER_AUDIT_OUT",
        r"C:\EdgeLab\worktree_cloud\docs\research\binarias_eventos_y_brokers_20261230\BROKER_AUDIT_LIVE.json",
    )
)
DERIV_WS = "wss://api.derivws.com/trading/v1/options/ws/public"
KALSHI_BASE = "https://external-api-read.kalshi.com/trade-api/v2"

TARGET_SYMS = [
    "frxUSDJPY",
    "frxEURUSD",
    "frxGBPUSD",
    "frxEURJPY",
    "frxGBPJPY",
    "frxAUDJPY",
    "frxXAUUSD",
]
DURATIONS = [
    (5, "t"),
    (1, "m"),
    (5, "m"),
    (15, "m"),
    (1, "h"),
    (1, "d"),
]
CONTRACT_TYPES = ["CALL", "PUT", "CALLE", "PUTE"]


async def audit_deriv() -> dict:
    out: dict = {
        "endpoint": DERIV_WS,
        "status": "unknown",
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "active_fx_gold_indices": [],
        "min_durations_by_sym": {},
        "proposals": [],
    }
    try:
        async with websockets.connect(DERIV_WS, open_timeout=15, close_timeout=10) as ws:
            t0 = time.perf_counter()
            await ws.send(json.dumps({"active_symbols": "brief"}))
            r1 = json.loads(await asyncio.wait_for(ws.recv(), timeout=15))
            out["active_symbols_rtt_ms"] = round((time.perf_counter() - t0) * 1000.0, 1)
            syms = r1.get("active_symbols", [])
            out["total_active_symbols"] = len(syms)
            out["status"] = "ok"

            avail_codes = set()
            us_idx_sym = None
            for s in syms:
                code = s.get("underlying_symbol", "")
                mkt = s.get("market", "")
                if code in TARGET_SYMS or (mkt == "indices" and any(k in code for k in ("US", "OTC_NDX", "OTC_SPX", "OTC_DJI"))):
                    out["active_fx_gold_indices"].append({
                        "underlying_symbol": code,
                        "name": s.get("underlying_symbol_name"),
                        "market": mkt,
                        "submarket": s.get("submarket"),
                        "pip_size": s.get("pip_size"),
                        "exchange_is_open": s.get("exchange_is_open"),
                        "trade_count": s.get("trade_count"),
                    })
                    avail_codes.add(code)
                    if us_idx_sym is None and mkt == "indices" and s.get("exchange_is_open") == 1:
                        us_idx_sym = code

            probe_syms = [c for c in TARGET_SYMS if c in avail_codes]
            if us_idx_sym:
                probe_syms.append(us_idx_sym)

            # Query contracts_for per symbol first so we only ask valid durations
            valid_pairs: dict[str, set[tuple[str, str]]] = {}
            for code in probe_syms:
                await ws.send(json.dumps({"contracts_for": code}))
                rc = json.loads(await asyncio.wait_for(ws.recv(), timeout=10))
                avail = rc.get("contracts_for", {}).get("available", [])
                info_list = []
                vset = set()
                for item in avail:
                    ct = item.get("contract_type")
                    cat = item.get("contract_category")
                    if ct in CONTRACT_TYPES and cat == "callput" and int(item.get("barriers", 1)) == 1:
                        info_list.append({
                            "contract_type": ct,
                            "expiry_type": item.get("expiry_type"),
                            "min_dur": item.get("min_contract_duration"),
                            "max_dur": item.get("max_contract_duration"),
                        })
                        vset.add((ct, item.get("expiry_type")))
                out["min_durations_by_sym"][code] = info_list
                valid_pairs[code] = vset

            # Now query live proposals for valid combinations
            for code in probe_syms:
                min_map = {}
                for info in out["min_durations_by_sym"].get(code, []):
                    min_map.setdefault(info["contract_type"], []).append((info["expiry_type"], info["min_dur"]))
                for ctype in CONTRACT_TYPES:
                    if ctype not in min_map:
                        continue
                    for dur, unit in DURATIONS:
                        # Map unit to expiry_type check
                        allowed_types = {et for et, _ in min_map[ctype]}
                        if unit == "t" and "tick" not in allowed_types:
                            continue
                        if unit in ("s", "m", "h") and "intraday" not in allowed_types:
                            continue
                        if unit == "d" and "daily" not in allowed_types:
                            continue
                        # Check min_dur quickly for intraday
                        req = {
                            "proposal": 1,
                            "amount": 10,
                            "basis": "stake",
                            "contract_type": ctype,
                            "currency": "USD",
                            "duration": dur,
                            "duration_unit": unit,
                            "underlying_symbol": code,
                        }
                        t1 = time.perf_counter()
                        await ws.send(json.dumps(req))
                        rp = json.loads(await asyncio.wait_for(ws.recv(), timeout=10))
                        rtt_ms = (time.perf_counter() - t1) * 1000.0
                        if "error" in rp:
                            out["proposals"].append({
                                "underlying_symbol": code,
                                "contract_type": ctype,
                                "duration": f"{dur}{unit}",
                                "ok": False,
                                "error_code": rp["error"].get("code"),
                                "error_msg": rp["error"].get("message"),
                                "rtt_ms": round(rtt_ms, 1),
                            })
                        else:
                            pr = rp.get("proposal", {})
                            ask = float(pr.get("ask_price", 0) or 0)
                            pay = float(pr.get("payout", 0) or 0)
                            payout_pct = (pay - ask) / ask if ask > 0 else None
                            be_wr = ask / pay if pay > 0 else None
                            out["proposals"].append({
                                "underlying_symbol": code,
                                "contract_type": ctype,
                                "duration": f"{dur}{unit}",
                                "ok": True,
                                "ask_price": ask,
                                "payout": round(pay, 2),
                                "payout_pct": round(payout_pct, 4) if payout_pct is not None else None,
                                "breakeven_wr": round(be_wr, 4) if be_wr is not None else None,
                                "spot": pr.get("spot"),
                                "longcode": pr.get("longcode"),
                                "rtt_ms": round(rtt_ms, 1),
                            })
    except Exception as exc:
        out["status"] = "exception" if out["status"] != "ok" else "partial_exception"
        out["exception"] = f"{type(exc).__name__}: {exc}"
    return out


def audit_kalshi() -> dict:
    out: dict = {
        "endpoint": KALSHI_BASE,
        "status": "ok",
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "series": [],
    }
    try:
        for st in ("KXINXU", "KXNASDAQ100U", "KXEURUSD", "KXUSDJPY", "KXWTI", "KXGOLD", "KXFED", "KXBTC"):
            r = requests.get(f"{KALSHI_BASE}/markets", params={"status": "open", "series_ticker": st, "limit": 200}, timeout=15)
            if r.status_code != 200:
                out["series"].append({"series_ticker": st, "http_status": r.status_code})
                continue
            mkts = r.json().get("markets", [])
            atm = []
            for m in mkts:
                try:
                    yb = float(m.get("yes_bid_dollars") or 0)
                    ya = float(m.get("yes_ask_dollars") or 0)
                    mid = 0.5 * (yb + ya)
                    if 0.25 <= mid <= 0.75:
                        atm.append({
                            "dist": abs(mid - 0.5),
                            "ticker": m.get("ticker"),
                            "title": m.get("title"),
                            "yes_bid": yb,
                            "yes_ask": ya,
                            "spread_dollars": round(ya - yb, 4),
                            "mid_prob": round(mid, 4),
                            "volume": m.get("volume_fp"),
                            "close_time": m.get("close_time"),
                        })
                except Exception:
                    pass
            atm.sort(key=lambda x: x["dist"])
            for x in atm:
                x.pop("dist", None)
            out["series"].append({"series_ticker": st, "open_count": len(mkts), "atm_count": len(atm), "atm_top5": atm[:5]})
    except Exception as exc:
        out["status"] = "exception"
        out["exception"] = f"{type(exc).__name__}: {exc}"
    return out


async def main() -> None:
    deriv = await audit_deriv()
    kalshi = audit_kalshi()
    payload = {
        "captured_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "deriv": deriv,
        "kalshi": kalshi,
        "manual_brokers_note": (
            "Quotex, IQ Option y Pocket Option no tienen API pública oficial de cotización/ejecución; "
            "no se evaden Cloudflare/CAPTCHAs ni logins. Usar plantilla CSV manual "
            "scratch/brokers_manual_quotex_iq_pocket.csv para capturar payouts reales en demo."
        ),
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    ok_p = [p for p in deriv.get("proposals", []) if p.get("ok")]
    err_p = [p for p in deriv.get("proposals", []) if not p.get("ok")]
    print(f"Saved -> {OUT_PATH} ({OUT_PATH.stat().st_size} B)")
    print(f"\n[DERIV] status={deriv['status']} total_syms={deriv.get('total_active_symbols')} ok={len(ok_p)} err={len(err_p)} rtt={deriv.get('active_symbols_rtt_ms')}ms")
    for p in ok_p:
        print(f"  OK  {p['underlying_symbol']:10s} {p['contract_type']:5s} {p['duration']:4s} | ask={p['ask_price']:.2f} pay={p['payout']:6.2f} payout={p['payout_pct']*100:5.2f}% BE={p['breakeven_wr']*100:5.2f}% rtt={p['rtt_ms']}ms")
    if err_p:
        print("  SAMPLE ERRORS:")
        seen = set()
        for e in err_p:
            k = f"{e['underlying_symbol']}:{e['contract_type']}:{e['duration']}:{e.get('error_code')}"
            if k not in seen and len(seen) < 10:
                seen.add(k)
                print(f"    {k} -> {e.get('error_msg')}")
    print(f"\n[KALSHI] status={kalshi['status']}")
    for s in kalshi.get("series", []):
        if s.get("open_count", 0) > 0:
            print(f"  {s['series_ticker']:12s} open={s['open_count']:3d} atm={s['atm_count']:2d}")
            for x in s.get("atm_top5", [])[:2]:
                print(f"    {x['ticker']}: bid={x['yes_bid']:.2f} ask={x['yes_ask']:.2f} spr={x['spread_dollars']:.2f} vol={x['volume']} | close={x['close_time']}")


if __name__ == "__main__":
    asyncio.run(main())
