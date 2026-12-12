"""Lectura de contado (Dukascopy) para el lote B de E0 por clase: yen (USDJPY y cruces) y Europa (DAX y CAC 40).

Estado: experimental. Pre-registro: docs/research/e0_canastas_t2_20261212/PREREGISTRO.md y su adenda ADENDA_LOTE_B.md.

Lleva las velas M1 de contado al mismo formato que el lote A usa con los futuros de NT8 (`tools/kaggle_banco_tenencia_20261212.py`:
índice = apertura del minuto, columnas o/h/l/c) para que `catalogo_condiciones.resumen_sesiones`, los momentos por sesión y
`banco_tenencia.armar_panel` sirvan sin cambios:

- Yen: hora de Nueva York sin zona. La sesión es la de CME (desde las 18:00 NY es el día siguiente), igual que en los futuros.
- Europa: hora local (Berlín o París). La sesión es el día calendario local. Para el resumen de sesión (condiciones de las reglas) se
  usan sólo las velas del contado, 09:00 a 17:30 local, con el índice corrido −6 h para que `fecha_operativa` (+6 h) devuelva la fecha
  local. Los momentos del panel son 09:00 (frontera 0, apertura local), 13:00, 17:30 (frontera 2, salida) y la última vela del día
  local (frontera 3). La ventana de 30 minutos del panel (`banco_tenencia.MOMENTO_MIN`, escrita en minutos de NY) se respeta corriendo
  el minuto informado por la diferencia entre el objetivo de NY y el local, así el panel no cambia.

Las CSV de SQX traen Date (AAAAMMDD), Time, Open, High, Low, Close, Volume; las `*_M1_dukas` en hora del servidor (NY + 7) y las de
`m1_intradia.EN_UTC` en UTC (auditoría 2026-11-16). Los parquet del PR 214 traen `ts_utc` (apertura del minuto, UTC).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

SERVIDOR_MENOS_NY = 7
EN_UTC = ("DEUIDXEUR",)                      # subconjunto de m1_intradia.EN_UTC que usa este lote
ZONA_EUROPA = {"DAX": "Europe/Berlin", "CAC": "Europe/Paris"}
CONTADO = (9 * 60, 17 * 60 + 30)            # sesión de contado local, minutos [desde, hasta]
MOMENTOS_LOCAL = {"p_0930": (9, 0), "p_1400": (13, 0), "p_1600": (17, 30)}
MOMENTOS_NY = {"p_0930": (9, 30), "p_1400": (14, 0), "p_1600": (16, 0)}
CORRIMIENTO_H = 6                             # catalogo_condiciones.fecha_operativa suma 6 h


def _fecha_int(idx: pd.DatetimeIndex) -> np.ndarray:
    return (idx.year * 10000 + idx.month * 100 + idx.day).to_numpy()


def sqx_utc(D: pd.DataFrame, nombre: str) -> pd.DatetimeIndex:
    """Apertura del minuto en UTC sin zona desde Date/Time de una CSV de SQX."""
    raw = pd.to_datetime(D["Date"].astype(str) + " " + D["Time"].astype(str), format="%Y%m%d %H:%M:%S")
    if nombre.startswith(EN_UTC):
        return pd.DatetimeIndex(raw)
    if "_M1_dukas" in nombre:
        ny = (raw - pd.Timedelta(hours=SERVIDOR_MENOS_NY)).dt.tz_localize("America/New_York", ambiguous="NaT",
                                                                          nonexistent="shift_forward")
        return pd.DatetimeIndex(ny.dt.tz_convert("UTC").dt.tz_localize(None))
    raise ValueError(f"{nombre}: zona horaria del M1 no declarada")


def a_zona(utc: pd.DatetimeIndex, zona: str) -> pd.DatetimeIndex:
    """UTC sin zona → hora de `zona` sin zona (NaT se conserva)."""
    t = pd.DatetimeIndex(utc)
    if t.tz is None:
        t = t.tz_localize("UTC")
    return t.tz_convert(zona).tz_localize(None)


def velas(idx: pd.DatetimeIndex, o, h, l, c) -> pd.DataFrame:
    M = pd.DataFrame(dict(o=np.asarray(o, float), h=np.asarray(h, float), l=np.asarray(l, float), c=np.asarray(c, float)),
                     index=pd.DatetimeIndex(idx))
    M = M[M.index.notna() & np.isfinite(M[["o", "h", "l", "c"]].to_numpy()).all(axis=1)]
    return M[~M.index.duplicated(keep="last")].sort_index()


def fecha_ny(idx: pd.DatetimeIndex) -> np.ndarray:
    """Sesión CME: desde las 18:00 NY es el día siguiente (igual que catalogo_condiciones.fecha_operativa)."""
    return _fecha_int(pd.DatetimeIndex(idx) + pd.Timedelta(hours=CORRIMIENTO_H))


def fecha_local(idx: pd.DatetimeIndex) -> np.ndarray:
    return _fecha_int(pd.DatetimeIndex(idx))


def solo_desc(M: pd.DataFrame, fechas: np.ndarray, desc: set) -> pd.DataFrame:
    """Deja sólo las velas cuya sesión es DESC y lo verifica."""
    ok = np.isin(fechas, np.fromiter(desc, np.int64))
    X = M[ok]
    assert set(np.unique(fechas[ok]).tolist()) <= desc, "una vela fuera de DESC paso el filtro"
    return X


def para_resumen_local(M_local: pd.DataFrame) -> pd.DataFrame:
    """Velas del contado (09:00 a 17:30 local) con el índice corrido −6 h: `resumen_sesiones` agrupa entonces por fecha local."""
    m = M_local.index.hour * 60 + M_local.index.minute
    X = M_local[(m >= CONTADO[0]) & (m <= CONTADO[1])].copy()
    X.index = X.index - pd.Timedelta(hours=CORRIMIENTO_H)
    return X


def momentos_local(M_local: pd.DataFrame) -> pd.DataFrame:
    """Momentos por sesión local con las mismas columnas que los del lote A (`p_ini`, `p_fin`, `velas`, `p_0930`, `min_0930`, ...).
    `p_0930` es el precio a las 09:00 local, `p_1400` a las 13:00 y `p_1600` a las 17:30: cierre de la última vela con hora <= HH:MM.
    `min_*` informa el minuto usado corrido a la escala de NY (minuto local − objetivo local + objetivo NY), así la ventana de 30 min
    de `banco_tenencia.MOMENTO_MIN` exige que la vela esté dentro de los 30 min previos al objetivo local."""
    f = fecha_local(M_local.index)
    m = (M_local.index.hour * 60 + M_local.index.minute).to_numpy()
    df = pd.DataFrame(dict(f=f, o=M_local["o"].to_numpy(), c=M_local["c"].to_numpy(), m=m))
    g = df.groupby("f", sort=True)
    out = pd.DataFrame(dict(p_ini=g["o"].first(), p_fin=g["c"].last(), velas=g.size()))
    for nombre, (hh, mm) in MOMENTOS_LOCAL.items():
        obj = hh * 60 + mm
        ny = MOMENTOS_NY[nombre][0] * 60 + MOMENTOS_NY[nombre][1]
        g2 = df[df.m <= obj].groupby("f")
        out[nombre] = g2["c"].last().reindex(out.index)
        out["min_" + nombre[2:]] = (g2["m"].last() - obj + ny).reindex(out.index)
    return out
