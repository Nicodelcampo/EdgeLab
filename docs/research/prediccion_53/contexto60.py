"""Cruce DESC sin optimización. Desde raíz ejecutar con PYTHONPATH=."""

from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.holdout import mascara_a5_desc

OUT = Path(__file__).parent


def classify(d):
    valid = (d.oi0 > 0) & (d.oi1 > 0) & (d.vol > 0) & d.buy.between(0, d.vol)
    d = d[valid].copy()
    d["oi"] = d.oi1 / d.oi0 - 1
    d["flow"] = np.sign(d.signal) * (2 * d.buy / d.vol - 1)
    d["reduce"] = d.oi < 0
    d["apoya"] = d.flow > 0
    d["filtro"] = d.reduce & d.apoya
    return d


def stats(x):
    r = x.inverso
    return [
        len(x),
        x.coin.nunique(),
        x.fecha.str[:10].nunique(),
        -x.bruto.mean(),
        r.mean(),
        r.median(),
        (r > 0).mean(),
        x.neto.mean(),
        r.mean() - 5,
        r.sort_values().iloc[:-3].mean(),
        r[~x.coin.isin(["VVV", "PUMP"])].mean(),
        r[x.history_days >= 30].mean(),
        r[x.fecha.str.startswith("2025")].mean(),
        r[x.fecha.str.startswith("2026")].mean(),
        x.m1.mean(),
        x.m5.mean(),
    ]


def main():
    a = pd.read_csv(OUT / "eventos59.csv.gz")
    a = a[a.regla.str.startswith("extremo_")]
    b = pd.read_csv(OUT / "fuentes60.csv")
    c = (
        pd.read_csv(OUT / "contraste59.csv")
        .pivot(index=["coin", "fecha"], columns="demora", values="neto")
        .rename(columns={1: "m1", 5: "m5"})
    )
    keys = ["coin", "fecha"]
    d = classify(a.merge(b, on=keys, validate="one_to_one").join(c, on=keys))
    assert (
        len(a) == len(b) == 150
        and mascara_a5_desc(pd.to_datetime(d.fecha).dt.strftime("%Y%m%d")).all()
    )
    d.to_csv(OUT / "eventos60.csv", index=False)
    rows = []
    for rule, x in d.groupby("regla"):
        for label, y in [
            ("todos", x),
            ("objetivo", x[x.filtro]),
            ("resto", x[~x.filtro]),
        ]:
            rows.append([rule, label, *stats(y)])
        for (red, aligned), y in x.groupby(["reduce", "apoya"]):
            rows.append([rule, f"cae{int(red)}_apoya{int(aligned)}", *stats(y)])
    out = pd.DataFrame(
        rows,
        columns=[
            "regla",
            "grupo",
            "n",
            "activos",
            "dias",
            "bruto",
            "neto",
            "mediana",
            "wr",
            "opuesto",
            "estres",
            "ex3",
            "sin_vvv_pump",
            "historial30",
            "y25",
            "y26",
            "m1",
            "m5",
        ],
    )
    out.to_csv(OUT / "resumen60.csv", index=False)
    print(out.round(2).to_string(index=False))
    print(b.liquidation.value_counts())


if __name__ == "__main__":
    main()
