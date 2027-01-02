"""Sensibilidad posterior. Zip Kaggle y zip de índice horario Binance INIT de febrero 2026."""

import json
import sys
import zipfile

import pandas as pd
from auditar53 import OUT, PREFIX, serie


def main(archive, index):
    start = pd.Timestamp("2026-02-11 08:00", tz="UTC")
    hours = pd.date_range(start, periods=169, freq="h")
    with zipfile.ZipFile(archive) as z:

        def load(name):
            return json.loads(z.read(PREFIX + name + ".json"))

        rates = serie(load("hl_INIT"), "time", "fundingRate")
        rates.index = rates.index.floor("min")
        hl = serie(load("hl_c8h_INIT"), "T", "c", 1)
        bn = serie(load("bn_m8h_INITUSDT"), 6, 4, 1)
    x = pd.read_csv(index, compression="zip")
    ref = serie(x.to_dict("records"), "close_time", "close", 1).loc[hours]
    p = (hl[start] + bn[start]) / 2
    scale = -10000 * rates.loc[hours[1:]].values / p
    cost = scale * hl.loc[hours[1:].ceil("8h")].values
    alternative = scale * ref.iloc[1:].values
    d = pd.read_csv(OUT / "decisiones58.csv")
    r = d[(d.coin == "INIT") & (pd.to_datetime(d.fecha) == start)].iloc[0]
    assert abs(cost.sum() - r.fund_hl) < 1e-6 and r.side == 1 and r.route == "take"
    print(
        cost.sum(),
        alternative.sum(),
        r.net_adapt + alternative.sum() - cost.sum(),
        d.net_adapt.mean() + (alternative.sum() - cost.sum()) / len(d),
    )
    pd.DataFrame({"utc": hours[1:], "hl_8h": cost, "indice_bn_1h": alternative}).to_csv(
        OUT / "init58.csv", index=False
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
