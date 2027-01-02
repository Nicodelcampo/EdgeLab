"""Calibración puntual de fricción, sin guardar niveles ni generar señales."""

import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd

ROOT = Path(__file__).parent


def book(c, v):
    req = (
        Request(
            "https://api.hyperliquid.xyz/info",
            data=json.dumps({"type": "l2Book", "coin": c}).encode(),
            headers={"Content-Type": "application/json"},
        )
        if v == "hl"
        else f"https://fapi.binance.com/fapi/v1/depth?symbol={c}USDT&limit=100"
    )
    with urlopen(req, timeout=7) as r:
        d = json.load(r)
    if v == "hl":
        return d["time"], [
            [(float(a["px"]), float(a["sz"])) for a in l] for l in d["levels"]
        ]
    return d["T"], [[(float(p), float(q)) for p, q in d[s]] for s in ("bids", "asks")]


def walk(levels, usd):
    b, a = levels
    mid = (a[0][0] + b[0][0]) / 2
    if a[0][0] < b[0][0]:
        raise ValueError("cruzado")
    total = 0
    for sign, l in [(-1, b), (1, a)]:
        left = usd / mid
        for p, q in l:
            take = min(left, q)
            total += sign * take * (p - mid)
            left -= take
            if left <= 1e-10:
                break
        if left > 1e-10:
            return float("nan")
    return total / usd * 10000


def main():
    coins = (
        pd.read_csv(ROOT / "operaciones.csv")
        .query("modo=='demora' and regla=='ALL'")
        .coin.unique()
    )
    rows = []
    with ThreadPoolExecutor(2) as pool:
        for c in coins:
            try:
                (h, x), (b, y) = pool.map(lambda v, coin=c: book(coin, v), ["hl", "bn"])
                for size in [100, 1000, 5000]:
                    rows.append([c, h, b, size, walk(x, size), walk(y, size)])
            except (OSError, KeyError, IndexError, ValueError) as e:
                print(c, str(e)[:60], flush=True)
            time.sleep(0.15)
    pd.DataFrame(
        rows, columns=["coin", "hl_ms", "bn_ms", "usd", "hl_bp", "bn_bp"]
    ).to_csv(ROOT / "libros.csv", index=False)


if __name__ == "__main__":
    main()
