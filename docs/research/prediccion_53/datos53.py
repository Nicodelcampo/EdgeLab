"""Descarga reducida de contratos cerrados DESC. Ejecutar desde raíz con PYTHONPATH=."""

import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

from edgelab.holdout import mascara_a5_desc

BASE = "https://external-api-read.kalshi.com/trade-api/v2/historical/markets/"
OUT = Path(__file__).parent


def get(url):
    for n in range(3):
        try:
            with urllib.request.urlopen(url, timeout=12) as r:
                return json.load(r)
        except OSError as exc:
            if getattr(exc, "code", 0) == 404 or n == 2:
                raise
            time.sleep(1 + n)


def fetch(t):
    a = int(t.timestamp())
    b = a + 900
    end = t + pd.Timedelta(minutes=15)
    k = "KXBTC15M-" + end.strftime("%y%b%d%H%M-%M").upper()
    p = f"btc-updown-15m-{a}"
    d = {"ny": str(t), "ticker": k, "slug": p}
    try:
        m = get(BASE + k)["market"]
        if (
            int(pd.Timestamp(m["open_time"]).timestamp()) != a
            or int(pd.Timestamp(m["close_time"]).timestamp()) != b
        ):
            raise ValueError("hora K")
        d["kalshi"] = {"yes": 1, "no": 0}[m["result"]]
        h = get(BASE + k + f"/candlesticks?start_ts={a}&end_ts={b}&period_interval=1")
        if h["ticker"] != k:
            raise ValueError("ticker")
        bars = {x["end_period_ts"]: x for x in h["candlesticks"]}
        for i in (5, 6):
            bar = bars[a + i * 60]
            for side in ["bid", "ask"]:
                d[side + str(i)] = round(float(bar["yes_" + side]["close"]) * 100, 5)
            d["vol" + str(i)] = float(bar["volume"])
    except (OSError, KeyError, ValueError, TypeError, IndexError) as e:
        d["error_k"] = str(e)[:70]
    try:
        m = get("https://gamma-api.polymarket.com/markets/slug/" + p)
        if (
            m["slug"] != p
            or not m["closed"]
            or int(pd.Timestamp(m["eventStartTime"]).timestamp()) != a
            or int(pd.Timestamp(m["endDate"]).timestamp()) != b
        ):
            raise ValueError("hora P")
        up = json.loads(m["outcomes"]).index("Up")
        d["poly"] = {"1": 1, "0": 0}[json.loads(m["outcomePrices"])[up]]
    except (OSError, KeyError, ValueError, TypeError, IndexError) as e:
        d["error_p"] = str(e)[:70]
    return d


def slots():
    x = pd.date_range("2026-01-01", "2026-09-30", freq="B")
    return [
        pd.Timestamp(f"{day.date()} {h}", tz="America/New_York")
        for day in x[mascara_a5_desc(x.strftime("%Y%m%d"))]
        for h in ["10:00", "12:00", "15:45"]
    ]


if __name__ == "__main__":
    with ThreadPoolExecutor(5) as pool:
        rows = []
        for r in pool.map(fetch, slots()):
            rows.append(r)
            if len(rows) % 30 == 0:
                print(len(rows), r, flush=True)
        pd.DataFrame(rows).to_csv(OUT / "muestra.csv", index=False)
