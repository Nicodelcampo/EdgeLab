"""Fuentes públicas Binance restringidas al contexto previo de eventos DESC."""

import io
import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
from auditar53 import OUT, VALID


def fetch(url):
    for n in range(3):
        try:
            with urllib.request.urlopen(url, timeout=15) as r:
                return r.read()
        except OSError as e:
            if getattr(e, "code", 0) == 404 or n == 2:
                raise
            time.sleep(n + 1)


def inputs(row):
    t = pd.Timestamp(row.fecha)
    start = t - pd.Timedelta(minutes=65)
    end = t - pd.Timedelta(minutes=5)
    assert (
        all(x.strftime("%Y%m%d") in VALID for x in (t, start, end))
        and start.date() == end.date()
    )
    sym = row.coin + "USDT"
    date = str(start.date())
    base = "https://data.binance.vision/data/futures/um/daily/"

    def daily(kind):
        return fetch(f"{base}{kind}/{sym}/{sym}-{kind}-{date}.zip")

    d = {"coin": row.coin, "fecha": row.fecha}
    try:
        m = pd.read_csv(io.BytesIO(daily("metrics")), compression="zip")
        m.index = pd.to_datetime(m.create_time, utc=True)
        d["oi0"], d["oi1"] = m.loc[[start, end], "sum_open_interest"]
    except (OSError, ValueError, KeyError) as e:
        d["error_oi"] = str(e)[:100]
    try:
        lo = int(start.timestamp() * 1000)
        hi = int(end.timestamp() * 1000)
        k = json.loads(
            fetch(
                f"https://fapi.binance.com/fapi/v1/klines?symbol={sym}&interval=5m&startTime={lo}&endTime={hi - 1}&limit=12"
            )
        )
        if [x[0] for x in k] != list(range(lo, hi, 300000)):
            raise ValueError("hueco")
        d["vol"] = sum(float(x[5]) for x in k)
        d["buy"] = sum(float(x[9]) for x in k)
    except (OSError, ValueError, KeyError) as e:
        d["error_vol"] = str(e)[:100]
    try:
        daily("liquidationSnapshot")
        d["liquidation"] = "disponible"
    except OSError as e:
        d["liquidation"] = str(e)[:60]
    return d


if __name__ == "__main__":
    x = pd.read_csv(OUT / "eventos59.csv.gz")
    x = x[x.regla.str.startswith("extremo_")]
    with ThreadPoolExecutor(7) as pool:
        rows = []
        for i, d in enumerate(pool.map(inputs, x.itertuples())):
            rows.append(d)
            if i % 20 == 0:
                print(i, d, flush=True)
    pd.DataFrame(rows).to_csv(OUT / "fuentes60.csv", index=False)
