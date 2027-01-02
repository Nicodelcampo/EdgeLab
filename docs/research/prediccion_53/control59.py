"""Diagnóstico posterior. Control de rebote en otra moneda a la misma hora."""

import sys
import zipfile

import pandas as pd
from relativo59 import OUT, data, shift

from edgelab.costos import friccion_funding59


def main(path):
    books = pd.read_csv(OUT / "libros.csv").query("usd==100").set_index("coin")
    frames = []
    with zipfile.ZipFile(path) as archive:
        for c, l in books.iterrows():
            m = data(archive, c, pd.DataFrame())
            r = shift(m.y, 1) / shift(m.y, 4) - 1
            ratio = shift(m.y, -1) / m.y
            a = pd.DataFrame(
                {
                    "coin": c,
                    "ret": r,
                    "diff": shift(m.h - m.b, 1) * 1e4,
                    "long": (ratio - 1 - shift(m.bcash, -1) / m.y) * 1e4,
                    "cost": friccion_funding59("bn", ratio, l.bn_bp),
                }
            )
            frames.append(
                a[shift(m.y, 2).notna() & shift(m.y, 3).notna() & m.y.notna()]
            )
    pool = pd.concat(frames)
    x = pd.read_csv(OUT / "eventos59.csv.gz").query("regla=='extremo_giro'")
    rows = []
    for t in x.itertuples():
        g = pool.loc[[pd.Timestamp(t.fecha)]].reset_index(drop=True)
        r = g.loc[g.coin == t.coin, "ret"].item()
        z = g[(g["diff"].abs() < 3) & (g.ret * r > 0)]
        if z.empty:
            continue
        q = z.loc[(z.ret - r).abs().idxmin()]
        rows.append(
            [t.coin, t.fecha, q.coin, r, q.ret, t.inverso, -t.side * q.long - q.cost]
        )
    y = pd.DataFrame(
        rows,
        columns=[
            "coin",
            "fecha",
            "control",
            "previo",
            "previo_control",
            "neto",
            "placebo",
        ],
    ).dropna()
    y["delta"] = y.neto - y.placebo
    y.to_csv(OUT / "control59.csv", index=False)
    print(y[["neto", "placebo", "delta"]].agg(["size", "mean", "median"]))
    print(
        y.groupby(y.fecha.str[:4]).delta.mean(), y.delta.sort_values().iloc[:-3].mean()
    )


if __name__ == "__main__":
    main(sys.argv[1])
