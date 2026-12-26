"""Devolución del cierre en NQ, ES, YM y RTY: regla congelada el 2026-12-24 (docs/research/devuelve_vs_panico_20261224/). Pista en papel, sin dinero.

Movimiento del cierre: precio medio de 15:45 a 15:55 menos precio medio de 15:25 a 15:35 (NY, 11 minutos cada uno), en ATR de 20 sesiones previas.
Si pasa de 0,14 en valor absoluto, al otro día se opera al revés: entra 09:31 y sale 15:55. Los días de cierre anticipado no dan señal ni se operan.
La marca de PÁNICO usa 3 o más de 10 motivos de caída y 2 o más de 4 de miedo; es sólo una etiqueta. Funciones puras: no leen datos ni calculan resultados."""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

INDICES = {"NQ": "MNQ", "ES": "MES", "YM": "MYM", "RTY": "M2K"}
UMBRAL = 0.14
ENTRADA, SALIDA = 571, 955                       # 09:31 y 15:55 NY
CIERRE_INI, CIERRE_FIN = range(925, 936), range(945, 956)


def dias_de_velas(velas: pd.DataFrame) -> pd.DataFrame:
    """Por día: movimiento del cierre en puntos, precio de entrada y de salida. `velas`: 1 minuto, hora NY de apertura. NaN si falta el dato."""
    m = velas.index.hour * 60 + velas.index.minute; k = (m >= ENTRADA) & (m < 960); d = pd.DataFrame(dict(dia=velas.index.strftime("%Y%m%d")[k].astype(int), m=m[k], o=velas["o"].to_numpy()[k], c=velas["c"].to_numpy()[k]))
    O, C = (d.pivot(index="dia", columns="m", values=x).reindex(columns=range(ENTRADA, 960)) for x in ("o", "c")); F = C.ffill(axis=1); entera = O[list(range(945, 960))].notna().sum(axis=1) >= 8
    previo = lambda r: F[[t - 1 for t in r]].mean(axis=1, skipna=False)                                   # último precio conocido antes de cada minuto
    precio = lambda t: O[list(range(t, t + 4))].bfill(axis=1).iloc[:, 0]                                  # apertura del minuto o de los 3 siguientes
    return pd.DataFrame(dict(movimiento=(previo(CIERRE_FIN) - previo(CIERRE_INI)).where(entera), entrada=precio(ENTRADA), salida=precio(SALIDA), entera=entera))


def lado(movimiento_atr: float) -> int:
    return 0 if not np.isfinite(movimiento_atr) or abs(movimiento_atr) <= UMBRAL else int(-np.sign(movimiento_atr))


def motivos_caida(S: pd.DataFrame) -> pd.Series:
    """Cuántos de los 10 motivos de caída de PÁNICO se cumplen al cierre. `S`: h, l, c de 18:00 a 16:00 y ATR, una fila por sesión, índice de fechas."""
    r = S.c.diff() / S.atr; d = r.fillna(0).cumsum(); ibs, rango = (S.c - S.l) / (S.h - S.l), (S.h - S.l) / S.atr; sube, baja = r.clip(lower=0).ewm(alpha=.5).mean(), (-r).clip(lower=0).ewm(alpha=.5).mean(); minimo = d <= d.rolling(7).min()
    return sum(x.astype(int) for x in (ibs < .15, r < -.7, r.rolling(3).sum() < -1.2, 100 * sube / (sube + baja) < 15, minimo, minimo & (r.rolling(200, min_periods=60).sum() > 0), d - d.rolling(10).mean() < -1.5, (rango > 1.5) & (r < 0), pd.Series(S.index.dayofweek == 0, S.index) & (r < -.2), (r < 0).rolling(3).sum() == 3))


def motivos_miedo(vix: pd.DataFrame, vix3m: pd.Series, vvix: pd.Series) -> pd.Series:
    """Cuántos de 4 motivos de miedo se cumplen al cierre: curva invertida, VIX 10 % sobre su media de 10, VVIX en su 10 % más alto y cierre del VIX en máximos."""
    c = vix.c; return (c / vix3m.reindex(vix.index) > 1).astype(int) + (c / c.rolling(10).mean() > 1.1) + (vvix.rolling(252, min_periods=120).rank(pct=True).reindex(vix.index) > .9) + ((c - vix.l) / (vix.h - vix.l) > .9)


def operaciones(dias: pd.DataFrame, sesiones: pd.DataFrame, panico: pd.Series) -> list[dict[str, Any]]:
    """Una fila por sesión cerrada con la anterior disponible. `sesiones`: índice AAAAMMDD con `atr`; `panico`: marca al cierre de cada sesión."""
    F, out = list(sesiones.index), []
    for a, b in zip(F[:-1], F[1:]):
        if a not in dias.index or b not in dias.index: continue
        z = dias.movimiento[a] / sesiones.atr[a]; s = lado(z); q = dias.loc[b]; f = f"{b // 10000}-{b // 100 % 100:02d}-{b % 100:02d}"
        if s and not (q.entera and np.isfinite(q.entrada) and np.isfinite(q.salida)): out.append(dict(dia=f, estado="SIN_DATO")); continue
        out.append(dict(dia=f, estado="OPERO", lado="LARGO" if s > 0 else "CORTO", precio_entrada=float(q.entrada), precio_salida=float(q.salida), panico=panico.get(a)) if s else dict(dia=f, estado="SIN_ENTRADA", panico=panico.get(a)))
    return out
