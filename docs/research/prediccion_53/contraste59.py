"""Contraste posterior con aperturas de velas de transacciones, nunca fills."""

import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
from auditar53 import OUT, VALID

from edgelab.costos import friccion_funding59


def check(row):
    t = pd.Timestamp(row.fecha)
    end = t + pd.Timedelta(hours=8)
    if any(u.strftime("%Y%m%d") not in VALID for u in (t, end)):
        return []
    px = []
    for u in (t, end):
        ms = int(u.timestamp() * 1000)
        url = f"https://fapi.binance.com/fapi/v1/klines?symbol={row.coin}USDT&interval=1m&startTime={ms}&endTime={ms + 359999}&limit=6"
        for n in range(3):
            try:
                with urllib.request.urlopen(url, timeout=12) as r:
                    a = json.load(r)
                break
            except OSError:
                if n == 2:
                    raise
                time.sleep(1 + n)
        px.append({int(b[0] - ms) // 60000: float(b[1]) for b in a if b[8] > 0})
    out = []
    for i in [1, 5]:
        if all(i in p for p in px):
            x, y = [p[i] for p in px]
            ratio = y / x
            fund = -row.funding * row.mark / x
            cost = friccion_funding59("bn", ratio, row.bn_bp)
            out.append(
                [
                    row.coin,
                    row.fecha,
                    i,
                    x,
                    y,
                    -row.side,
                    fund,
                    cost,
                    -row.side * (ratio - 1) * 10000 + fund - cost,
                ]
            )
    return out


if __name__ == "__main__":
    x = (
        pd.read_csv(OUT / "eventos59.csv.gz")
        .query("regla=='extremo_giro'")
        .merge(pd.read_csv(OUT / "libros.csv").query("usd==100")[["coin", "bn_bp"]])
    )
    with ThreadPoolExecutor(5) as pool:
        rows = [a for batch in pool.map(check, x.itertuples()) for a in batch]
    d = pd.DataFrame(
        rows,
        columns=[
            "coin",
            "fecha",
            "demora",
            "entrada",
            "salida",
            "lado",
            "funding",
            "costo",
            "neto",
        ],
    )
    d.to_csv(OUT / "contraste59.csv", index=False)
    print(d.groupby("demora").neto.agg(["size", "mean", "median"]))
