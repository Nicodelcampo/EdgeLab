"""Sólo costos relativos. El directorio de entrada se genera con reloj56.py."""

import bisect
import gzip
import json
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd

from edgelab.costos import extremo_all_bp

ROOT = Path(__file__).parent


def read(path):
    data = defaultdict(list)
    compressed = path.with_suffix(".jsonl.gz")
    with (path.open() if path.exists() else gzip.open(compressed, "rt")) as f:
        for line in f:
            c, *rest = json.loads(line)
            data[c].append(rest)
    return data


def vwap(levels, qty):
    cost = 0
    left = qty
    for px, q in levels:
        part = min(left, float(q))
        cost += part * float(px)
        left -= part
        if left <= 1e-10:
            return cost / qty
    return float("nan")


def events(c, h, b, counts):
    b = sorted(b, key=lambda x: x[0])
    ts = [x[0] for x in b]

    def at(t):
        i = bisect.bisect_right(ts, t) - 1
        return b[i] if i >= 0 and t - ts[i] <= 1000 else None

    ticks = sorted([r for r in h if isinstance(r[2], str)])
    last = 0
    for start, seen, bid, ask in h:
        if (
            isinstance(bid, str)
            or not 0 <= seen - start <= 1000
            or seen - last < 10000
            or seen + 15000 > ts[-1]
        ):
            continue
        last = seen
        base = at(seen)
        if not base:
            continue
        counts[c][0] += 2
        mid = (float(base[2][0][0]) + float(base[3][0][0])) / 2
        for side, p, ag in [(1, bid, "A"), (-1, ask, "B")]:
            hit = next(
                (
                    (t, r)
                    for t, r, a, x in ticks
                    if seen + 1000 < t <= seen + 10000
                    and a == ag
                    and side * (x - p) < 0
                    and 0 <= r - t <= 2000
                ),
                None,
            )
            if not hit:
                continue
            counts[c][1] += 1
            t, r = hit
            targets = [seen, t, r, r + 250, r + 1000, r + 5000]
            books = [at(u) for u in targets]
            if any(x is None for x in books):
                continue
            half = side * (1 - 2 * p / (bid + ask)) * 1e4
            qty = 100 / p

            def cost(x, sign, qty=qty, mid=mid):
                v = vwap(x[2 if sign == 1 else 3], qty)
                return sign * (1 - v / mid) * 10000

            costs = [cost(x, side) for x in books]
            opposite = cost(books[-1], -side) - cost(books[2], -side)
            visible = next(
                (x for x in reversed(b) if x[1] <= r and 0 <= r - x[0] <= 1000), None
            )
            yield [
                c,
                seen,
                side,
                t,
                r,
                r - t,
                max(u - x[0] for u, x in zip(targets, books)),
                half,
                *costs,
                opposite,
                cost(visible, side) if visible else float("nan"),
                extremo_all_bp(1, 1, half, costs[2], True),
            ]


def main(path):
    h, b = read(path / "h"), read(path / "b")
    counts = {c: [0, 0] for c in h}
    a = pd.DataFrame(
        [row for c in h if b[c] for row in events(c, h[c], b[c], counts)],
        columns=[
            "coin",
            "seen",
            "side",
            "cross",
            "receipt",
            "lag",
            "age",
            "half",
            "base",
            "hit",
            "now",
            "ms250",
            "sec1",
            "sec5",
            "opposite5",
            "visible",
            "total",
        ],
    ).dropna()
    pd.DataFrame.from_dict(
        counts, orient="index", columns=["intentos", "cruces"]
    ).sort_index().to_csv(ROOT / "cobertura56.csv", index_label="coin")
    print(len(h), len(b), len(a), a.coin.nunique())
    a.to_csv(ROOT / "costo56.csv", index=False)
    print(
        a[
            [
                "lag",
                "age",
                "half",
                "base",
                "hit",
                "now",
                "ms250",
                "sec1",
                "sec5",
                "total",
            ]
        ]
        .agg(["mean", "median"])
        .T
    )
    print((a.sec5 - a.now).mean(), a.opposite5.mean())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
