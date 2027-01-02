"""Funding de perpetuos sin perder pagos (K87). Cada moneda cobra cada 1, 4 u 8 horas y el intervalo cambia con el tiempo: quedarse con un pago por tramo omite el resto.
Todo es la suma de la tasa de cada pago; quien está comprado la paga y quien está vendido la cobra."""
from __future__ import annotations

import pandas as pd


def limpio(pagos: pd.Series) -> pd.Series:
    """Pagos por hora entera, en UTC sin zona. Dos tasas distintas en la misma hora son un error de la fuente, no un pago para tirar. Una serie ya limpia vuelve igual, para consultarla muchas veces."""
    if pagos.attrs.get("limpio"): return pagos
    p = pagos.dropna().astype(float); t = pd.DatetimeIndex(p.index); p.index = (t.tz_convert("UTC").tz_localize(None) if t.tz is not None else t).round("1h"); p = p.sort_index()
    p = p[~p.reset_index().duplicated().to_numpy()]
    if p.index.has_duplicates: raise ValueError(f"K87: dos tasas distintas en la misma hora: {p.index[p.index.duplicated()][:3].tolist()}")
    p.attrs["limpio"] = True; return p


def por_tramo(pagos: pd.Series, tramo: str = "8h") -> pd.Series:
    """Suma de todos los pagos de cada tramo, con la hora en que el tramo termina."""
    p = limpio(pagos); return p.groupby(p.index.ceil(tramo)).sum()


def entre(pagos: pd.Series, entrada, salida, hueco_max: str = "8h") -> float:
    """Funding de una posición abierta en `entrada` y cerrada en `salida`: pagos después de entrar y hasta salir inclusive. Falla si falta alguno (huecos mayores a `hueco_max`)."""
    a, b = pd.Timestamp(entrada), pd.Timestamp(salida); p = limpio(pagos); d = p[(p.index > a) & (p.index <= b)]; marcas = pd.DatetimeIndex([a, *d.index, b])
    if len(d) == 0 or marcas.to_series().diff().max() > pd.Timedelta(hueco_max): raise ValueError(f"K87: faltan pagos de funding entre {a} y {b} ({len(d)} encontrados)")
    return float(d.sum())
