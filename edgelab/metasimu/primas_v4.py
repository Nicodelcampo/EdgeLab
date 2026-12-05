"""Primas fechadas nuevas para el catálogo del MetaSimu (MOTOR_V4_PRIMAS, 2026-12-05).

Pedido de Nico (2026-12-05): «llevá adelante tu propuesta» del paneo (`docs/research/paneo_conexion_20261205/PANEO.md` §4): darle al
motor V3-T más materia prima de prima conocida y fechada, y medirlo como proceso.

Cada regla es una anomalía publicada con su año en `fechas_publicacion.ANIO`, de calendario o de curva. Ninguna se construye mirando
retornos: los parámetros son los de la fuente. Todas las fechas usadas son públicas antes de operar:
- feriados de la NYSE por regla de calendario (no por la ausencia de una fila en los datos, que delataría cierres no programados);
- FOMC programadas (`pre_fomc_limpio_20261127.build_clean_fomc_calendar`, sin reuniones de emergencia);
- tasas ^TNX y ^IRX del día anterior.

Convención del motor (`motor_v2.backtest_single_v2`): la posición decidida al cierre de la barra i cobra la barra i+1. Por eso cada señal
mira la fecha de la próxima sesión hábil (`_proxima`), que se conoce de antemano por el calendario.

Pares L/S simétricos (`is_prior_sym`), como el resto del generador fechado. La semana de vencimiento de opciones queda afuera:
F-FLUJOS-INST-20Y (NO_REPETIR) ya descartó el ciclo de OpEx en índices.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from pandas.tseries.holiday import (AbstractHolidayCalendar, GoodFriday, Holiday, USLaborDay, USMartinLutherKingJr,
                                    USMemorialDay, USPresidentsDay, USThanksgivingDay, nearest_workday)

ARQ = "CALENDAR_SESS"
RATES_TERM = ("TLT", "IEF", "IEI", "TIP")


class _NYSE(AbstractHolidayCalendar):
    rules = [
        Holiday("Año nuevo", month=1, day=1, observance=nearest_workday),
        USMartinLutherKingJr, USPresidentsDay, GoodFriday, USMemorialDay,
        Holiday("Juneteenth", month=6, day=19, start_date="2022-01-01", observance=nearest_workday),
        Holiday("Independencia", month=7, day=4, observance=nearest_workday),
        USLaborDay, USThanksgivingDay,
        Holiday("Navidad", month=12, day=25, observance=nearest_workday),
    ]


def feriados_nyse(desde="2004-01-01", hasta="2027-12-31") -> pd.DatetimeIndex:
    h = _NYSE().holidays(desde, hasta)
    return h[h.dayofweek < 5]


def _proxima(fechas: pd.DatetimeIndex, feriados: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Próxima sesión hábil programada después de cada fecha (días de semana que no son feriado NYSE)."""
    fer = set(feriados)
    out = []
    for d in fechas:
        x = d + pd.Timedelta(days=1)
        while x.dayofweek >= 5 or x in fer:
            x += pd.Timedelta(days=1)
        out.append(x)
    return pd.DatetimeIndex(out)


def es_vispera(dias: pd.DatetimeIndex, feriados: pd.DatetimeIndex) -> np.ndarray:
    """True si la sesión es la última antes de un feriado NYSE de día de semana (Ariel 1990)."""
    fer = set(feriados)
    sig = dias + pd.Timedelta(days=1)
    # la víspera: el próximo día de semana es feriado (lunes feriado → la víspera es el viernes)
    sig = pd.DatetimeIndex([x + pd.Timedelta(days=2) if x.dayofweek == 5 else x for x in sig])
    return np.asarray([x in fer for x in sig], dtype=bool)


def semana_par_fomc(dias: pd.DatetimeIndex, fomc: pd.DatetimeIndex, feriados: pd.DatetimeIndex) -> np.ndarray:
    """Semanas pares del ciclo FOMC (Cieslak, Morse y Vissing-Jorgensen): la semana 0 va del día −1 al +3 de la reunión.

    Cuenta en sesiones hábiles programadas desde el día anterior a la última reunión programada (que se conoce con un año de anticipación).
    """
    hab = pd.bdate_range(dias.min() - pd.Timedelta(days=120), dias.max() + pd.Timedelta(days=10))
    hab = hab[~hab.isin(feriados)]
    pos = pd.Series(np.arange(len(hab)), index=hab)
    f_idx = np.sort(pos.reindex(fomc).dropna().to_numpy().astype(int))
    out = np.zeros(len(dias), dtype=bool)
    for k, d in enumerate(dias):
        if d not in pos.index:
            continue
        i = int(pos[d])
        anclas = f_idx[f_idx - 1 <= i]
        if not len(anclas):
            continue
        sem = (i - (anclas[-1] - 1)) // 5
        out[k] = sem % 2 == 0 and sem <= 6
    return out


def reglas_primas(df: pd.DataFrame, key: str, ctx: dict) -> list[tuple[str, str, str, int, bool, bool, pd.Series]]:
    """Reglas nuevas para una serie D1 (ETF o CME). `ctx`: feriados y fomc (DatetimeIndex) y spread (Serie diaria TNX−IRX)."""
    fechas = pd.to_datetime(df["fecha"].astype(str), format="%Y%m%d")
    fechas = pd.DatetimeIndex(fechas)
    prox = _proxima(fechas, ctx["feriados"])
    ix = df.index

    def s(x):
        return pd.Series(np.asarray(x, dtype=np.float64), index=ix)

    vis = s(es_vispera(prox, ctx["feriados"]))
    pre_fomc = s(prox.isin(ctx["fomc"]))
    invierno = s(np.isin(prox.month, (11, 12, 1, 2, 3, 4)))
    par = s(semana_par_fomc(prox, ctx["fomc"], ctx["feriados"]))

    reglas = [
        ("PREHOL_L", ARQ, "L", 1, True, True, vis),
        ("PREHOL_S", ARQ, "S", 1, False, True, -vis),
        ("PREFOMC_L", ARQ, "L", 1, True, True, pre_fomc),
        ("PREFOMC_S", ARQ, "S", 1, False, True, -pre_fomc),
        ("FOMCCYC_L", ARQ, "L", 5, True, True, par),
        ("FOMCCYC_S", ARQ, "S", 5, False, True, -par),
        ("HALLOWEEN_LS", ARQ, "LS", 120, True, True, 2.0 * invierno - 1.0),
    ]
    if key in RATES_TERM:
        sp = ctx["spread"]
        prev = sp.reindex(sp.index.union(fechas)).ffill().shift(1).reindex(fechas)       # spread del día anterior
        media = sp.rolling(252, min_periods=126).mean().reindex(sp.index.union(fechas)).ffill().shift(1).reindex(fechas)
        lado = np.where(prev.to_numpy() > media.to_numpy(), 1.0, np.where(prev.to_numpy() < media.to_numpy(), -1.0, 0.0))
        lado[~np.isfinite(prev.to_numpy()) | ~np.isfinite(media.to_numpy())] = 0.0
        reglas.append(("TERM_LS", "TREND_BO", "LS", 60, True, True, s(lado)))
    return reglas


def contexto(root) -> dict:
    """Calendarios y tasas, todos públicos antes de operar."""
    import sys
    sys.path.insert(0, str(root / "tools"))
    from pre_fomc_limpio_20261127 import build_clean_fomc_calendar
    fomc = pd.DatetimeIndex(build_clean_fomc_calendar().index).normalize()

    def _y(n):
        d = pd.read_parquet(root / f"data/macro_risk_premia/{n}.parquet")
        if d.index.tz is not None:
            d.index = d.index.tz_convert("America/New_York").tz_localize(None)
        return pd.to_numeric(d["val"], errors="coerce").groupby(d.index.normalize()).last()

    spread = (_y("IDX_TNX") - _y("IDX_IRX")).dropna()
    return dict(feriados=feriados_nyse(), fomc=fomc, spread=spread)
