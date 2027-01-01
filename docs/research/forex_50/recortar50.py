"""Recortes DESC en UTC para dos pares con horario local de Londres."""

import sys
from pathlib import Path
import pandas as pd
import pyarrow.dataset as ds

D = Path(__file__).resolve().parent
P = D.parent / "tokio_cl_49"
sys.path.insert(0, str(P))
from recortar49 import dias


def horas50(s):
    return [pd.Timestamp(str(s) + " 00:55", tz="UTC")] + [
        pd.Timestamp(str(s) + f" {h}:01", tz="Europe/London").tz_convert("UTC")
        for h in ["08", "09"]
    ]


def cortar(f, out):
    m = int(f.stem.split("_")[1])
    fechas = dias()
    t = ds.field("time_utc_ns")
    filtro = None
    for s in fechas.index[fechas.index // 100 == m]:
        for d in horas50(s):
            p = (t >= d.value - 66 * 10**9) & (t <= d.value + 331 * 10**9)
            filtro = p if filtro is None else filtro | p
    if filtro is None:
        raise ValueError("Mes sin fechas DESC")
    x = (
        ds.dataset(f, format="parquet")
        .to_table(columns=["time_utc_ns", "bid", "ask"], filter=filtro)
        .to_pandas()
    )
    assert len(x) > 0 and x.time_utc_ns.is_monotonic_increasing
    x.to_parquet(out / f.name, index=False)


if __name__ == "__main__":
    cortar(Path(sys.argv[1]), Path(sys.argv[2]))
