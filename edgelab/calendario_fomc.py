"""Anuncios programados del FOMC: fuente única (K73, 2026-12-21).

La columna `is_fomc_day` del calendario de eventos trae 5 fechas que no son un anuncio programado (reuniones de urgencia, notas y el
primer día de una reunión de dos) y le falta 2012-08-01; `is_fomc_statement_day` trae 18. Además el anuncio no salió siempre a las 14:00:
en 2011–2012 hubo 8 a las 12:30, y una regla que sale 13:55 pensando que está «antes del anuncio» en esos días sale después.
Nadie lee esas columnas del parquet: se usa este módulo o `edgelab.sdk.datos.cargar_calendario_eventos`, que ya las trae corregidas."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

ARCHIVO = Path(__file__).resolve().parents[1] / "config/calendarios/fomc.json"


@lru_cache(maxsize=1)
def anuncios() -> dict[int, int]:
    """{fecha AAAAMMDD: minuto del día en Nueva York} de cada anuncio programado."""
    d = json.loads(ARCHIVO.read_text(encoding="utf-8"))["anuncios"]
    return {int(f.replace("-", "")): int(h[:2]) * 60 + int(h[3:]) for f, h in d.items()}


def sesiones_pre_fomc(salida_min: int = 0) -> set[int]:
    """Días de anuncio en los que una posición cerrada en `salida_min` (minuto NY) sale antes del anuncio. Con 0, todos."""
    return {f for f, m in anuncios().items() if salida_min < m}


def corregir_columnas(df: pd.DataFrame) -> pd.DataFrame:
    """Reescribe las columnas FOMC de un calendario indexado por fecha con los anuncios programados."""
    out = df.copy(); dias = pd.DatetimeIndex(out.index).normalize()
    fechas = pd.to_datetime([str(f) for f in sorted(anuncios())]); es = dias.isin(fechas)
    for c in ("is_fomc_day", "is_fomc_statement_day"):
        if c in out: out[c] = es
    pos = np.flatnonzero(es); i = np.searchsorted(pos, np.arange(len(out))); hay = i < len(pos)      # después del último anuncio queda lo que traía
    prox = pos[np.minimum(i, len(pos) - 1)] if len(pos) else np.zeros(len(out), int); hay &= len(pos) > 0
    if "market_days_to_next_fomc" in out: out["market_days_to_next_fomc"] = np.where(hay, prox - np.arange(len(out)), out["market_days_to_next_fomc"])
    if "days_to_next_fomc" in out: out["days_to_next_fomc"] = np.where(hay, (dias[prox] - dias).days, out["days_to_next_fomc"])
    return out
