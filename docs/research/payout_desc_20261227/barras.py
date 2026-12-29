"""Filtro A5 por sesión CME antes de materializar precios. Sin cálculo sobre días sellados."""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import pyarrow.dataset as ds
from evaluar import a5_bloque, exigir_desc, operaciones


def leer(m, desde=2020, volumen=False):
    f = Path(os.environ["M1_DIR"]) / f"{m}_M1_nonadj_utc.parquet"
    source = ds.dataset(f,format="parquet")
    fechas = pd.date_range(f"{desde}-01-01", "2026-09-30")
    dias = [x for x in fechas if a5_bloque(x.strftime("%Y%m%d")) == "DESC"]
    tramos = []
    for d in dias:
        if not tramos or d - tramos[-1][1] > pd.Timedelta(days=1):
            tramos.append([d,d])
        tramos[-1][1] = d

    def utc(d):
        return (d + pd.Timedelta(hours=18)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None).to_pydatetime()

    t = ds.field("datetime")
    mask = None
    for inicio, fin in tramos:
        tramo = (t >= utc(inicio - pd.Timedelta(days=1))) & (t < utc(fin))
        mask = tramo if mask is None else mask | tramo
    a = source.to_table(columns=["datetime","open","high","low","close"]+(["volume"] if volumen else []),filter=mask).to_pandas(ignore_metadata=True)
    a.index = pd.DatetimeIndex(a.pop("datetime")).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    if not a.index.is_monotonic_increasing or a.index.has_duplicates:
        raise ValueError(m + ": reloj ambiguo")
    s = a.index + pd.Timedelta(hours=6)
    a["ses"] = s.year*10000+s.month*100+s.day
    exigir_desc(a.ses.unique())
    return a


def contrastar(ops):
    partes = []
    for m,x in ops.groupby("mercado"):
        b = leer(m)
        x = x.copy()
        ent, sal = pd.to_datetime(x.entra_ny), pd.to_datetime(x.sale_ny)
        if not np.allclose(b.open.reindex(ent),x.precio_entrada,rtol=0,atol=1e-6):
            raise ValueError("Precio de entrada incompatible: " + m)
        if not np.allclose(b.open.reindex(sal[~x.stop]), x.precio_salida[~x.stop],rtol=0,atol=1e-6):
            raise ValueError("Precio de salida incompatible: " + m)
        minimo = []
        for r,i,j in zip(x.itertuples(), b.index.get_indexer(ent), b.index.get_indexer(sal)):
            if i < 0 or j < i or b.ses.iloc[i] != r.sesion or b.ses.iloc[j] != r.sesion:
                raise ValueError("Reloj de operación inválido")
            a = b.iloc[i:j]
            mov = (a.low.min()-r.precio_entrada if r.lado=="COMPRA" else r.precio_entrada-a.high.max())
            minimo.append(min(0,r.neto,min(0,mov)*r.escala-r.costo))
        x["minimo"] = minimo
        partes.append(x)
    return pd.concat(partes)
