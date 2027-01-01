"""Extraer únicamente intervalos DESC. Sin cargar cotizaciones de otras fechas."""

from pathlib import Path
import sys
import pandas as pd
import pyarrow.dataset as ds

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[2]))
from edgelab.holdout import mascara_a5_desc


def dias():
    x = pd.read_csv(D.parent / "tokio_cl_48/FX_DIAS48.csv").query("sesion>=20230101")
    if not mascara_a5_desc(x.sesion).all() or not x.sesion.is_unique:
        raise ValueError("Fuera de DESC")
    return x.set_index("sesion").grupo


def horas(s):
    d = pd.Timestamp(str(s), tz="UTC")
    return [d + pd.Timedelta(minutes=m) for m in [50, 55, 150]] + [
        pd.Timestamp(str(s) + " 08:00", tz="Europe/London").tz_convert("UTC")
    ]


def recortar(f, dest):
    mes = int(f.stem.split("_")[1])
    fechas = dias()
    t = ds.field("time_utc_ns")
    condicion = None
    for s in fechas.index[fechas.index // 100 == mes]:
        for d in horas(s):
            p = (t >= d.value - 5 * 10**9) & (t <= d.value + 307 * 10**9)
            condicion = p if condicion is None else condicion | p
    if condicion is None:
        raise ValueError("Mes no solicitado")
    # Filtrar primero el reloj. No devolver otras filas.
    x = (
        ds.dataset(f, format="parquet")
        .to_table(columns=["time_utc_ns", "bid", "ask"], filter=condicion)
        .to_pandas()
    )
    assert len(x) and x.time_utc_ns.is_monotonic_increasing
    x.to_parquet(dest / f.name, index=False)


if __name__ == "__main__":
    recortar(Path(sys.argv[1]), Path(sys.argv[2]))
