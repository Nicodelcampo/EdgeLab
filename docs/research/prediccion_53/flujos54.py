"""Ejecutar desde raíz con PYTHONPATH=. y zip de Kaggle como argumento."""

import json
import sys
import zipfile

import numpy as np
import pandas as pd
from auditar53 import OUT, PREFIX, panel, serie, trades

from edgelab.costos import costo_all_bp


def run(z, c):
    def read(n):
        return json.loads(z.read(PREFIX + n + ".json"))

    _, _, m = list(panel(z, c))[-1]
    bn = read("bn_" + c + "USDT")
    b = serie(bn, "fundingTime", "fundingRate")
    mark = serie(bn, "fundingTime", "markPrice")
    h = serie(read("hl_" + c), "time", "fundingRate")
    candles = read("hl_c8h_" + c)
    prices = pd.DataFrame({k: serie(candles, "T", k, 1) for k in ["c", "l", "h"]})
    for s in (h, b, mark):
        s.index = s.index.floor("min")
    for tr in trades(c, "demora", m):
        if tr["regla"] != "ALL":
            continue
        start = tr["fecha"]
        end = start + pd.Timedelta(days=7)
        sign = np.sign(m.d.loc[:start].iloc[-4:-1].mean())
        x, y = m.loc[start, ["x", "y"]]
        u, v = m.loc[end, ["x", "y"]]
        hh = h[(h.index > start) & (h.index <= end)]
        bb = b[(b.index > start) & (b.index <= end)]
        assert (
            len(hh) == 168
            and abs(sign * (hh.sum() - bb.sum()) * 1e4 - tr["fund"]) < 1e-5
        )
        mid = (x + y) / 2
        paid = -bb * mark.loc[bb.index] * sign
        hl = prices.loc[hh.index.ceil("8h")].to_numpy() * np.array(hh * sign)[:, None]
        scale = 10000 / mid
        price = sign * (v - y - u + x) * scale
        gross = price + scale * (hl[:, 0].sum() + paid.sum())
        yield {
            "coin": c,
            "fecha": start,
            "n_bn": len(bb),
            "n_hl": len(hh),
            "prev": tr["bruto"],
            "px": price,
            "fund_bn": paid.sum() * scale,
            "fund_hl": hl[:, 0].sum() * scale,
            "gross": gross,
            "low": gross + (hl.min(axis=1) - hl[:, 0]).sum() * scale,
            "high": gross + (hl.max(axis=1) - hl[:, 0]).sum() * scale,
            "hl_ratio": u / x,
            "bn_ratio": v / y,
            "x0": x / mid,
            "y0": y / mid,
        }


def main(path):
    with zipfile.ZipFile(path) as z:
        coins = (
            pd.read_csv(OUT / "operaciones.csv")
            .query("modo=='demora' and regla=='ALL'")
            .coin.unique()
        )
        t = pd.DataFrame(r for c in coins for r in run(z, c))
    assert len(t) == 352
    t.to_csv(OUT / "flujos.csv", index=False)


def balance():
    t = pd.read_csv(OUT / "flujos.csv")
    books = pd.read_csv(OUT / "libros.csv")
    books = books[(books.hl_ms - books.bn_ms).abs() <= 2000].dropna()

    def cost(d, h, b):
        return costo_all_bp(d.hl_ratio, d.bn_ratio, h, b, d.x0, d.y0)

    t["fee"] = cost(t, 0, 0)
    t["pre"] = t.gross - t.fee
    print(t.mean(numeric_only=True).round(3))
    print(t.groupby(t.fecha.str[:4]).pre.agg(["size", "mean"]))
    d = t.merge(books, on="coin")
    d["cost"] = cost(d, d.hl_bp, d.bn_bp)
    d["net"] = d.gross - d.cost
    d["control"] = -d.gross - d.cost
    d["stress"] = d.low - d.cost
    d["optimista"] = d.high - d.cost
    d.to_csv(OUT / "balance.csv", index=False)
    print(
        d.groupby("usd")[
            ["gross", "pre", "cost", "net", "control", "stress", "optimista"]
        ]
        .mean()
        .round(2)
    )
    print(d.groupby("usd").net.agg(["size", "median"]))
    print(d.groupby(["usd", d.fecha.str[:4]]).net.mean())


if __name__ == "__main__":
    main(sys.argv[1])
    balance()
