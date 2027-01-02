"""Señales direccionales y spreads por ventanas cerradas DESC."""

import json
import sys
import zipfile

import numpy as np
import pandas as pd
from auditar53 import OUT, PREFIX, allowed, serie

from edgelab.costos import friccion_funding59

STEP = pd.Timedelta(hours=8)


def block(rates):
    rates = rates.copy()
    rates.index = rates.index.floor("min")
    assert rates.index.is_unique
    return rates.groupby(rates.index.ceil("8h")).sum()


def shift(x, n):
    return x.shift(freq=n * STEP).reindex(x.index)


def data(z, c, bb):
    def read(n):
        return json.loads(z.read(PREFIX + n + ".json"))

    bn = read("bn_" + c + "USDT")
    b = serie(bn, "fundingTime", "fundingRate")
    bp = serie(bn, "fundingTime", "markPrice")
    y = serie(read("bn_m8h_" + c + "USDT"), 6, 4, 1)
    h = serie(read("hl_" + c), "time", "fundingRate")
    x = serie(read("hl_c8h_" + c), "T", "c", 1)
    hr = block(h)
    hr = hr[h.groupby(h.index.floor("min").ceil("8h")).size() == 8]
    v = {"y": y, "x": x, "b": block(b), "h": hr, "bcash": block(b * bp)}
    if not bb.empty:
        s = bb[bb.coin == c]

        def get(k):
            q = s[s.kind == k]
            return pd.Series(
                q.value.to_numpy(), index=pd.to_datetime(q.ms, unit="ms", utc=True)
            )

        p = get("price").shift(freq="1h")
        f = get("rate")
        v.update(
            w=p[p.index.hour % 8 == 0], a=block(f), acash=block(f * p.reindex(f.index))
        )
    m = pd.DataFrame(v).sort_index()
    return m[allowed(m.index)]


def events(c, m, l, market, venue):
    y = m.y
    y1 = shift(y, -1)
    ratio = y1 / y
    old = shift(y, 1) / shift(y, 4) - 1
    idx = "h" if venue == "hl" else "a"
    sig = shift(m[idx] - m.b, 1) * 1e4
    direction = -np.sign(sig)
    ret = (ratio - 1) * 1e4
    carry = shift(m.bcash, -1) / y * 1e4
    cost = friccion_funding59("bn", ratio, l.bn_bp)
    mask = (sig.abs() >= 3) & old.notna() & shift(y, 2).notna() & shift(y, 3).notna()
    if venue == "hl":
        group = np.where(sig.abs() >= 12, "extremo", "base")
        state = np.where(old * sig < 0, "giro", "persiste")
        d = pd.DataFrame(
            {
                "coin": c,
                "mark": y,
                "history_days": (m.index - y.first_valid_index()).days,
                "fecha": m.index,
                "regla": np.char.add(np.char.add(group, "_"), state),
                "signal": sig,
                "side": direction,
                "precio": direction * ret,
                "funding": -direction * carry,
                "costo": cost,
                "mercado": direction * market.reindex(m.index),
                "legs": 1,
            }
        )
        yield d.loc[mask].dropna()
        mask &= sig.abs() >= 12
    x = m.x if venue == "hl" else m.w
    x1 = shift(x, -1)
    cash = shift(m.h, -1) * x1 if venue == "hl" else shift(m.acash, -1)
    mid = (x + y) / 2
    other = friccion_funding59(venue, x1 / x, l.hl_bp)
    a = pd.DataFrame(
        {
            "coin": c,
            "mark": y,
            "history_days": (m.index - y.first_valid_index()).days,
            "fecha": m.index,
            "regla": "spread_" + venue,
            "signal": sig,
            "side": direction,
            "precio": direction * (x1 - x - y1 + y) * 1e4 / mid,
            "funding": direction * (shift(m.bcash, -1) - cash) * 1e4 / mid,
            "costo": (other * x + cost * y) / mid,
            "mercado": 0,
            "legs": 2,
        }
    )
    yield a.loc[mask].dropna()


def main(path):
    books = pd.read_csv(OUT / "libros.csv").query("usd==100").set_index("coin")
    bb = pd.read_csv(OUT / "bybit59.csv.gz")
    with zipfile.ZipFile(path) as z:
        panels = {c: data(z, c, bb) for c in books.index}
    market = pd.concat(
        [(shift(m.y, -1) / m.y - 1) * 1e4 for m in panels.values()], axis=1
    ).mean(axis=1)
    rows = []
    for c, m in panels.items():
        for v in ["hl", "bb"] if c in bb.coin.unique() else ["hl"]:
            rows.extend(events(c, m, books.loc[c], market, v))
    t = pd.concat(rows, ignore_index=True)
    t["bruto"] = t.precio + t.funding
    t["neto"] = t.bruto - t.costo
    t["inverso"] = -t.bruto - t.costo
    t["estres"] = t.neto - 5 * t.legs
    t["residuo"] = t.neto - t.mercado
    t.to_csv(
        OUT / "eventos59.csv.gz",
        index=False,
        compression={"method": "gzip", "mtime": 0},
    )
    summary = []
    for rule, d in t.groupby("regla"):
        for period, x in [("total", d), *d.groupby(d.fecha.dt.year)]:
            summary.append(
                [
                    rule,
                    period,
                    len(x),
                    x.coin.nunique(),
                    x.fecha.dt.date.nunique(),
                    *x[
                        [
                            "precio",
                            "funding",
                            "bruto",
                            "neto",
                            "inverso",
                            "estres",
                            "residuo",
                        ]
                    ].mean(),
                    x.neto.median(),
                    x.neto.sort_values().iloc[:-3].mean(),
                    x.groupby(x.fecha.dt.date).neto.mean().mean(),
                ]
            )
    out = pd.DataFrame(
        summary,
        columns=[
            "regla",
            "periodo",
            "n",
            "activos",
            "dias",
            "precio",
            "funding",
            "bruto",
            "neto",
            "inverso",
            "estres",
            "residuo",
            "mediana",
            "ex3",
            "dia",
        ],
    )
    out.to_csv(OUT / "resumen59.csv", index=False)
    print(out.round(2).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1])
