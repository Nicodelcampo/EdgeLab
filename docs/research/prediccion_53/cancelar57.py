"""Calibración de ejecución. No genera señales de trading ni envía órdenes."""

import bisect
import json
import math
import sys
from pathlib import Path

import pandas as pd
from medir56 import read, vwap

from edgelab.costos import extremo_all_bp

ROOT = Path(__file__).parent


def price(p, s, loss, sz):
    tick = 10 ** max(sz - 6, min(0, math.floor(math.log10(p)) - 4))
    return round(p - s * tick * math.ceil(p * loss / 10000 / tick), 9)


def policy(t, t2, alarm, delay):
    if alarm is None or t <= alarm + delay:
        return "original"
    if t2 > alarm + 2 * delay and math.isfinite(t2):
        return "nueva"
    return "fuera"


def replay(c, h, b, sz):
    quotes = sorted([r for r in h if len(r) == 6], key=lambda r: r[1])
    tape = sorted([r for r in h if len(r) == 5])
    b = sorted(b, key=lambda r: r[1])
    rx = [r[1] for r in b]
    book = sorted(b, key=lambda r: r[0])
    times = [r[0] for r in book]
    qs = sorted(quotes)
    stamps = [r[0] for r in qs]

    def best(t):
        i = bisect.bisect_right(stamps, t) - 1
        return qs[i] if i >= 0 else None

    last = 0
    for stamp, start, bid, ask, qb, qa in quotes:
        if (
            start - last < 10000
            or not 0 <= start - stamp <= 1000
            or start + 12500 > times[-1]
        ):
            continue
        i = bisect.bisect_right(rx, start) - 1
        if i < 0 or not 0 <= start - b[i][0] <= 1000:
            continue
        last = start
        end = start + 10000
        base = b[i]
        mid = (float(base[2][0][0]) + float(base[3][0][0])) / 2
        for s, p, queue in [(1, bid, qb), (-1, ask, qa)]:
            active = start + 1000

            def post(t, p, s=s):
                q = best(t)
                return q is not None and (p < q[3] if s == 1 else p > q[2])

            if not post(active, p):
                continue
            half = s * (1 - 2 * p / (bid + ask)) * 10000

            def cost(x, s=s, mid=mid, p=p):
                return s * (1 - vwap(x[2 if s == 1 else 3], 100 / p) / mid) * 10000

            initial = cost(base)
            if not math.isfinite(initial):
                continue
            alarm = None
            imbalance = usage = loss = 0
            for x in b[i + 1 : bisect.bisect_right(rx, end)]:
                if x[1] < active or not 0 <= x[1] - x[0] <= 1000:
                    continue
                diff = cost(x) - initial
                if math.isfinite(diff) and diff >= half:
                    alarm = x[1]
                    loss = diff
                    u, v = [sum(float(q) for _, q in levels) for levels in x[2:]]
                    imbalance = s * (v - u) / (v + u)
                    usage = (
                        sum(
                            q
                            for t, r, a, z, q in tape
                            if active < t
                            and r <= alarm
                            and a == ("A" if s == 1 else "B")
                            and z == p
                        )
                        / queue
                    )
                    break
            hits = [
                (t, r, z)
                for t, r, a, z, q in tape
                if active < t <= end
                and a == ("A" if s == 1 else "B")
                and s * (z - p) < 0
            ]

            def measure(hits, p, s=s, bid=bid, ask=ask, cost=cost):
                if not hits:
                    return math.inf, math.nan
                t, r, _ = hits[0]
                j = bisect.bisect_right(times, r) - 1
                if j < 0 or r - times[j] > 1000 or not 0 <= r - t <= 2000:
                    return t, math.nan
                return t, extremo_all_bp(
                    1, 1, s * (1 - 2 * p / (bid + ask)) * 10000, cost(book[j]), True
                )

            t, old = measure(hits, p)
            for delay in [100, 500, 1000]:
                t2, new = math.inf, math.nan
                if alarm is not None and t > alarm + delay and alarm + 2 * delay < end:
                    p2 = price(p, s, loss, sz)
                    if post(alarm + 2 * delay, p2):
                        t2, new = measure(
                            [
                                r
                                for r in hits
                                if r[0] > alarm + 2 * delay and s * (r[2] - p2) < 0
                            ],
                            p2,
                        )
                action = policy(t, t2, alarm, delay)
                yield [
                    c,
                    start,
                    s,
                    delay,
                    alarm is not None,
                    loss,
                    imbalance,
                    usage,
                    math.isfinite(t),
                    old,
                    action,
                    new,
                    (t - alarm if alarm and math.isfinite(t) else None),
                    half,
                ]


def main(paths):
    rows = []
    sizes = json.loads((ROOT / "decimales57.json").read_text())
    for n, path in enumerate(paths):
        h, b = read(path / "h"), read(path / "b")
        for c in sorted(h):
            if b[c]:
                rows.extend([n, *r] for r in replay(c, h[c], b[c], sizes[c]))
    x = pd.DataFrame(
        rows,
        columns=[
            "r",
            "coin",
            "start",
            "side",
            "delay",
            "alarm",
            "loss",
            "imbalance",
            "usage",
            "hit",
            "old",
            "action",
            "new",
            "lead",
            "half",
        ],
    )
    x.to_csv(ROOT / "eventos57.csv", index=False)
    for label, g in x.groupby(["delay", "r"]):
        z = g[g.hit]
        k = z[z.action == "original"]
        v = z[z.action == "nueva"]
        print(
            label,
            len(g),
            g.alarm.sum(),
            len(z),
            z.old.count(),
            len(k),
            len(v),
            v.new.count(),
            *[
                round(i, 2)
                for i in [z.old.mean(), k.old.mean(), pd.concat([k.old, v.new]).mean()]
            ],
        )


if __name__ == "__main__":
    main([Path(x) for x in sys.argv[1:]])
