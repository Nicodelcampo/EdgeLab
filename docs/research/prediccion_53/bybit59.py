"""Descarga pública limitada a segmentos DESC."""

import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
from auditar53 import OUT, VALID


def pull(args):
    coin, start, end = args
    lo = int(start.timestamp() * 1000)
    hi = int((end + pd.Timedelta(days=1)).timestamp() * 1000) - 1
    rows = []
    for kind, api, lim in [
        ("rate", "funding/history", 200),
        ("price", "mark-price-kline", 1000),
    ]:
        stop = hi
        while stop >= lo:
            url = f"https://api.bybit.com/v5/market/{api}?category=linear&symbol={coin}USDT&start={lo}&end={stop}&interval=60&limit={lim}"
            if kind == "rate":
                url = (
                    url.replace("start=", "startTime=")
                    .replace("end=", "endTime=")
                    .replace("&interval=60", "")
                )
            for n in range(3):
                try:
                    with urllib.request.urlopen(url, timeout=14) as r:
                        d = json.load(r)
                    if d["retCode"]:
                        raise ValueError(d["retMsg"])
                    break
                except (OSError, ValueError):
                    if n == 2:
                        raise
                    time.sleep(1 + n)
            items = d["result"]["list"]
            for x in items:
                t, v = (
                    (int(x["fundingRateTimestamp"]), float(x["fundingRate"]))
                    if kind == "rate"
                    else (int(x[0]), float(x[4]))
                )
                if not lo <= t <= stop:
                    raise ValueError("fuera de rango")
                rows.append([coin, kind, t, v])
            if len(items) < lim:
                break
            stop = min(row[2] for row in rows if row[1] == kind) - 1
    return rows


if __name__ == "__main__":
    dates = pd.Series(pd.to_datetime(sorted(VALID), utc=True))
    tasks = [
        (c, g.min(), g.max())
        for c in pd.read_csv(OUT / "proxy56.csv").coin.unique()
        for _, g in dates.groupby((dates.diff() != pd.Timedelta(days=1)).cumsum())
    ]
    with ThreadPoolExecutor(5) as pool:
        results = []
        for i, x in enumerate(pool.map(pull, tasks)):
            results.extend(x)
            if i % 10 == 0:
                print(i, len(results), flush=True)
    pd.DataFrame(results, columns=["coin", "kind", "ms", "value"]).to_csv(
        OUT / "bybit59.csv.gz", index=False, compression={"method": "gzip", "mtime": 0}
    )
