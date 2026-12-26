"""Ruptura de la apertura de Nueva York en BTC y ETH: la regla congelada de docs/research/opus_nuevo_cripto_20261222/ruptura.py.

Ancla: apertura de las 09:30 NY, todos los días. De 10:30 a 16:00, cada media hora, si el cierre supera al ancla en más de 2 veces el
movimiento medio (en valor absoluto) de esa misma hora en los 14 días previos, compra a la apertura de la vela siguiente. Una sola entrada
por día. Sale a las 17:00 NY, o en la vela siguiente a un cierre por debajo del ancla. Funciones puras: no leen datos ni calculan resultados."""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

SIMBOLOS = ("BTCUSDT", "ETHUSDT")
ANCLA, VELAS, DIAS_BASE, MULTIPLO = 570, 30, 14, 2.0          # 09:30 NY, 30 velas de 15 minutos hasta las 17:00
CONTROLES = tuple(range(60, 391, 30))                          # minutos desde el ancla: de 10:30 a 16:00
PESO_VS_COMBO = 0.82                                           # nocional por cada dólar del combo para llevar la mitad de su riesgo (DESC, 2026-12-24)


def _hora(minutos: int) -> str:
    m = ANCLA + minutos; return f"{m // 60:02d}:{m % 60:02d}"


def sesiones(velas: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Aperturas y cierres por día (filas) y vela desde las 09:30 (columnas 0 a 30). `velas`: 15 minutos, índice UTC de apertura."""
    t = velas.index.tz_localize("UTC").tz_convert("America/New_York"); k = (t.hour * 60 + t.minute - ANCLA) // 15; ok = (k >= 0) & (k <= VELAS)
    d = pd.DataFrame(dict(dia=t.strftime("%Y-%m-%d")[ok], k=k[ok], open=velas["open"].to_numpy()[ok], close=velas["close"].to_numpy()[ok]))
    dias = pd.date_range(d.dia.min(), d.dia.max()).strftime("%Y-%m-%d"); return tuple(d.pivot(index="dia", columns="k", values=c).reindex(index=dias, columns=range(VELAS + 1)) for c in ("open", "close"))


def _umbral(O: pd.DataFrame, C: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Movimiento desde el ancla y umbral que deja cada día para el SIGUIENTE, por hora de control."""
    M = C[[q // 15 - 1 for q in CONTROLES]].div(O[0], axis=0) - 1; M.columns = list(CONTROLES)
    return M, MULTIPLO * M.abs().rolling(DIAS_BASE, min_periods=DIAS_BASE).mean()


def operaciones(velas: pd.DataFrame) -> pd.DataFrame:
    """Una fila por día completo con umbral: SIN_ENTRADA, u hora y precio de entrada y salida."""
    O, C = sesiones(velas); M, U = _umbral(O, C); U = U.shift(1); filas = []
    for dia in O.index:
        o, c = O.loc[dia].to_numpy(), C.loc[dia].to_numpy()
        if U.loc[dia].isna().any() or np.isnan(o).any() or np.isnan(c[:VELAS]).any(): continue
        z = (M.loc[dia] > U.loc[dia]).to_numpy(); r: dict[str, Any] = dict(dia=dia, estado="SIN_ENTRADA")
        if z.any():
            i = CONTROLES[int(z.argmax())] // 15; w = np.flatnonzero(c[i:VELAS] < o[0]); j = i + int(w[0]) + 1 if len(w) else VELAS
            r = dict(dia=dia, estado="OPERO", entrada=_hora(i * 15), precio_entrada=float(o[i]), salida=_hora(j * 15), precio_salida=float(o[j]), motivo="VOLVIO_AL_ANCLA" if len(w) else "17:00")
        filas.append(r)
    return pd.DataFrame(filas)


def umbrales(velas: pd.DataFrame) -> dict[str, Any] | None:
    """Suba necesaria desde las 09:30, en %, para la sesión siguiente a la última completa. None si faltan días en la base."""
    O, C = sesiones(velas); ok = O.notna().all(axis=1) & C[list(range(VELAS))].notna().all(axis=1); u = O.index[ok][-1] if ok.any() else None
    if u is None: return None
    f = _umbral(O.loc[:u], C.loc[:u])[1].iloc[-1]
    return None if f.isna().any() else dict(sesion=(pd.Timestamp(u) + pd.Timedelta(days=1)).strftime("%Y-%m-%d"), suba_pct={_hora(q): round(float(f[q]) * 100, 2) for q in CONTROLES})
