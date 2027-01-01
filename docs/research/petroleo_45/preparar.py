"""Prepara sólo DESC para el lector NT8 del SDK. K68 se resuelve en el SDK."""

import sys, os, json, tempfile
from pathlib import Path
import pandas as pd
import numpy as np
import pyarrow.dataset as ds

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[2]))
from edgelab.holdout import mascara_a5_desc
from edgelab.sdk import senales as Q, salud_datos as SD
from edgelab.research.m1_intradia import enderezar_reloj


def filtrar(path):
    f = ds.dataset(path, format="parquet")
    fechas = pd.date_range("2006-01-01", "2026-09-30", freq="D")
    fechas = fechas[mascara_a5_desc(fechas.strftime("%Y%m%d"))]
    col = ds.field("datetime")
    bloques = []
    for _, g in pd.Series(fechas).groupby(fechas.to_period("M")):
        a = (
            (g.min() - pd.Timedelta(hours=6))
            .tz_localize("America/New_York")
            .tz_convert("UTC")
            .tz_localize(None)
        )
        b = (
            (g.max() + pd.Timedelta(hours=17))
            .tz_localize("America/New_York")
            .tz_convert("UTC")
            .tz_localize(None)
        )
        bloques.append((col >= a.to_pydatetime()) & (col < b.to_pydatetime()))
    while len(bloques) > 1:
        bloques = [
            bloques[i] | bloques[i + 1] if i + 1 < len(bloques) else bloques[i]
            for i in range(0, len(bloques), 2)
        ]
    return f.to_table(filter=bloques[0]).to_pandas(ignore_metadata=True)


def preparar(sym):
    ruta = Path(os.environ["M1_DIR"]) / f"{sym}_M1_nonadj_utc.parquet"
    destino = Path(os.environ["EDGELAB_DATOS"]) / "m1nt8" / ruta.name
    destino.parent.mkdir(parents=True, exist_ok=True)
    if destino.exists() or destino.resolve() == ruta.resolve():
        raise FileExistsError(destino)
    x = filtrar(ruta)
    t = pd.DatetimeIndex(x.datetime)
    h = enderezar_reloj(t)
    ny = h.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    ses = (ny + pd.Timedelta(hours=6)).normalize()
    assert mascara_a5_desc(ses.unique().strftime("%Y%m%d")).all()
    info = dict(
        filas=len(x),
        reloj=int((t != h).sum()),
        duplicados=int(h.duplicated().sum()),
        ceros=int((x[["open", "high", "low", "close"]] == 0).any(axis=1).sum()),
        inhabiles=int((ses.dayofweek >= 5).sum()),
    )
    x.set_index("datetime").to_parquet(destino)
    del x, ny, ses, t, h
    return {**SD.futuro(sym), **info}


if __name__ == "__main__":
    filas = []
    for sym in ["CL", "6J", "NKD"] + [
        m for m in Q.FUTUROS_16 if m not in ("CL", "6J", "NKD")
    ]:
        fila = preparar(sym)
        print(fila, flush=True)
        filas.append(fila)
        pd.DataFrame(filas).to_csv(D / "SALUD45.csv", index=False)
