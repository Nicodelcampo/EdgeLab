"""PYTHONPATH=. python docs/research/prediccion_53/auditar53.py archivo_kaggle.zip"""

import json
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.holdout import mascara_a5_desc

OUT = Path(__file__).parent
PREFIX = "hl_binance_alt_cache/" * 2
DAYS = pd.date_range("2025-01-01", "2026-09-30").strftime("%Y%m%d")
VALID = set(DAYS[mascara_a5_desc(DAYS)])


def allowed(index):
    return index.strftime("%Y%m%d").isin(VALID)


def serie(rows, t, v, plus=0):
    times = pd.to_datetime([int(r[t]) + plus for r in rows], unit="ms", utc=True)
    ok = (
        allowed(times)
        & (times.year >= 2025)
        & (times < pd.Timestamp("2026-10-01", tz="UTC"))
    )
    s = pd.Series([float(r[v]) for r, y in zip(rows, ok) if y], index=times[ok])
    return s[~s.index.duplicated()].sort_index()


def panel(z, c):
    def read(name):
        return json.loads(z.read(PREFIX + name + ".json"))

    b = serie(read("bn_" + c + "USDT"), "fundingTime", "fundingRate")
    h = serie(read("hl_" + c), "time", "fundingRate")
    x = serie(read("hl_c8h_" + c), "T", "c", 1)
    y = serie(read("bn_m8h_" + c + "USDT"), 6, 4, 1)
    old = b.groupby(b.index.round("8h")).last()
    future = b.index.to_series().groupby(b.index.round("8h")).last()
    lead = (future - future.index) > pd.Timedelta("1h")
    stats = {
        "coin": c,
        "pagos": len(b),
        "omitidos": len(b) - len(old),
        "anticipados": int(lead.sum()),
    }
    for s in (x, y):
        s.index = s.index.round("8h")
    for mode in ["original", "suma", "demora"]:
        hh = h.groupby(
            h.index.ceil("8h")
            if mode == "original"
            else h.index.floor("min").ceil("8h")
        )
        bb = (
            old
            if mode == "original"
            else b.groupby(b.index.floor("min").ceil("8h")).sum()
        )
        d = (hh.sum()[hh.size() >= (7 if mode == "original" else 8)] - bb) * 10000
        m = pd.concat({"d": d, "x": x, "y": y}, axis=1).dropna().sort_index()
        m = m[allowed(m.index)]
        yield stats, mode, m


def trades(c, mode, m):
    d, x, y = m.to_numpy().T
    time = m.index
    for rule in ["ALL", "S1"]:
        sig = m.d.rolling(3).mean().to_numpy() if rule == "ALL" else d
        lag = int(mode == "demora")
        i = 3
        while i < len(d) - 21:
            j = i - lag
            if (
                time[i].month != time[i + 21].month
                or time[i + 21] - time[i] != pd.Timedelta(days=7)
                or abs(sig[j]) < (3 if rule == "ALL" else 12)
                or (
                    mode != "original"
                    and time[i] - time[j - 2 if rule == "ALL" else j]
                    != pd.Timedelta(hours=8 * (lag + 2 * (rule == "ALL")))
                )
            ):
                i += 1
                continue
            side = np.sign(sig[j])
            k = 21
            if rule == "S1":
                for a in range(1, 21):
                    if side * d[j + a] < 2:
                        k = min(21, a)
                        break
            fund = side * d[i + 1 : i + k + 1].sum()
            price = side * (y[i + k] / y[i] - x[i + k] / x[i]) * 10000
            yield {
                "coin": c,
                "modo": mode,
                "regla": rule,
                "fecha": time[i],
                "fund": fund,
                "precio": price,
                "bruto": fund + price,
                "m12": fund + price - 12,
                "t24": fund + price - 24,
            }
            i += k


def main(path):
    rows = []
    counts = []
    with zipfile.ZipFile(path) as z:
        for name in sorted(z.namelist()):
            if not name.startswith(PREFIX + "bn_") or "m8h" in name:
                continue
            c = name.split("/")[-1][3:-9]
            for stats, mode, m in panel(z, c):
                if mode == "original":
                    counts.append(stats)
                rows.extend(trades(c, mode, m))
    a = pd.DataFrame(counts)
    print(a.sum(numeric_only=True), (a.omitidos > 0).sum(), (a.anticipados > 0).sum())
    a.to_csv(OUT / "pagos.csv", index=False)
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "operaciones.csv", index=False)
    print(
        t.groupby(["regla", "modo"])
        .agg(
            n=("fund", "size"),
            fund=("fund", "mean"),
            px=("precio", "mean"),
            gross=("bruto", "mean"),
            net=("m12", "mean"),
            stress=("t24", "mean"),
        )
        .round(2)
    )


if __name__ == "__main__":
    main(sys.argv[1])
