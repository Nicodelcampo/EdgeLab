"""Sondeo de fricción. No envía órdenes ni guarda identidades."""

import json
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request, urlopen

import pandas as pd
from libros54 import ROOT, book, walk


def snap(c):
    h, x = book(c, "hl")
    b, y = book(c, "bn")
    return h, x, b, y


def probe(c):
    try:
        h, x, b, y = snap(c)
        time.sleep(31)
        j, z, k, w = snap(c)
        req = Request(
            "https://api.hyperliquid.xyz/info",
            data=json.dumps({"type": "recentTrades", "coin": c}).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urlopen(req, timeout=8) as r:
            t = json.load(r)
        if (
            max(abs(h - b), abs(j - k)) > 2000
            or min(j, k) < h + 31000
            or not t
            or min(a["time"] for a in t) > h + 1000
        ):
            return []

        def mid(l):
            return (l[0][0][0] + l[1][0][0]) / 2

        out = []
        for i, s in enumerate([1, -1]):
            p, q = x[i][0]
            hits = [
                a
                for a in t
                if h + 1000 < a["time"] <= h + 31000
                and a["side"] == ("A" if s == 1 else "B")
                and s * (float(a["px"]) - p) <= 0
            ]
            qty = sum(float(a["sz"]) for a in hits)
            through = any(s * (float(a["px"]) - p) < 0 for a in hits)
            out.append(
                [
                    c,
                    h,
                    b,
                    j,
                    k,
                    s,
                    q * p,
                    qty * p,
                    through,
                    through or qty >= q + 100 / p,
                    1e4 * s * (1 - p / mid(x)),
                    walk(x, 100),
                    walk(y, 100),
                    walk(w, 100),
                    1e4 * s * (1 - mid(w) / mid(y)),
                    1e4 * s * (mid(z) / mid(x) - mid(w) / mid(y)),
                ]
            )
        return out
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        return []


if __name__ == "__main__":
    coins = pd.read_csv(ROOT / "flujos.csv").coin.unique()
    rows = []
    with ThreadPoolExecutor(58) as pool:
        for n in range(3):
            jobs = []
            for c in coins:
                jobs.append(pool.submit(probe, c))
                time.sleep(0.21)
            for job in jobs:
                rows.extend([n, *r] for r in job.result())
            pd.DataFrame(
                rows,
                columns=[
                    "r",
                    "coin",
                    "h",
                    "b",
                    "j",
                    "k",
                    "side",
                    "ahead_usd",
                    "hit_usd",
                    "through",
                    "fill",
                    "half",
                    "hl",
                    "bn",
                    "bn_end",
                    "hedge_loss",
                    "relative",
                ],
            ).to_csv(ROOT / "cola_nueva.csv", index=False)
            print(n, len(rows), flush=True)
