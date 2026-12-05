"""Implementación modular de los 6 bloques de SALIDA de `catalogo_bloques.json`.

Dos tipos según fase:
  - `gpu_matricial`: calcula el vector `retornos_brutos` [T] (entrada en `open[t+1]`, salida en `close[exit_idx]`).
    El descuento de fricción (`|S| * friccion`) se aplica simétricamente para long (+1) y short (-1) en Fase 1.
  - `cpu_numba`: devuelve parámetros de simulación secuencial barra-a-barra (`sl_atr`, `tp_atr`, `trail_atr`, `max_barras`, `friccion`).
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from .bloques_base import DatosMercado, registrar_salida


def _hhmm_a_minutos(hhmm: str) -> int:
    h, m = str(hhmm).strip().split(":")
    return int(h) * 60 + int(m)


# 2026-12-05 (MOTOR_MINI_BUILDER_MEJORAS): con True, una entrada cuya salida cae después de un hueco entre bloques A5 (> 4 días sin
# barras) da NaN en vez del movimiento del hueco; `compositor.ejecutar_fase1` anula esas señales. False conserva el motor congelado v1/v2.
CORTAR_HUECOS = False
HUECO_MIN_NS = 4 * 86_400 * 10**9


def _retornos_desde_indices(datos: DatosMercado, exit_idx: np.ndarray) -> np.ndarray:
    T = datos.n
    ret = np.zeros(T, dtype=np.float32)
    if T < 2:
        return ret
    t = np.arange(T - 1)
    ex = np.clip(exit_idx[:-1], t + 1, T - 1)
    raw = datos.close[ex] - datos.open[t + 1]
    ret[:-1] = np.where(np.isfinite(raw), raw, 0.0).astype(np.float32)
    if CORTAR_HUECOS:
        dif = np.diff(datos.timestamps.values)                # no asi8: la unidad depende de la versión de pandas
        hueco_acum = np.r_[0, np.cumsum(dif > np.timedelta64(HUECO_MIN_NS, "ns"))]
        cruza = hueco_acum[ex] != hueco_acum[t + 1]
        ret[:-1][cruza] = np.nan
        ret[-1] = np.nan
    return ret


@registrar_salida("SAL_HORIZONTE_FIJO_N_BARRAS")
def sal_horizonte_fijo(datos: DatosMercado, params: dict[str, Any], friccion: float = 0.0) -> dict[str, Any]:
    barras = max(int(params.get("barras", 8)), 1)
    T = datos.n
    exit_idx = np.minimum(np.arange(T) + barras, max(T - 1, 0))
    return {"fase": "gpu_matricial", "retornos_brutos": _retornos_desde_indices(datos, exit_idx), "friccion": float(friccion)}


@registrar_salida("SAL_HORIZONTE_EOD")
def sal_horizonte_eod(datos: DatosMercado, params: dict[str, Any], friccion: float = 0.0) -> dict[str, Any]:
    hora_lim = _hhmm_a_minutos(str(params.get("hora_cierre", "15:55")))
    T = datos.n
    exit_idx = np.arange(T, dtype=np.int64)
    if T >= 2:
        fechas = datos.timestamps.normalize().asi8
        mins = datos.timestamps.hour * 60 + datos.timestamps.minute
        # Última barra válida <= hora_cierre por día (o la última barra del día)
        ultimo_dia: dict[int, int] = {}
        for i in range(T):
            f = int(fechas[i])
            if f not in ultimo_dia or mins[i] <= hora_lim:
                ultimo_dia[f] = i
        for t in range(T - 1):
            f_ent = int(fechas[t + 1])
            ex = ultimo_dia.get(f_ent, t + 1)
            exit_idx[t] = max(ex, t + 1)
    return {"fase": "gpu_matricial", "retornos_brutos": _retornos_desde_indices(datos, exit_idx), "friccion": float(friccion)}


@registrar_salida("SAL_OVERNIGHT_APERTURA")
def sal_overnight_apertura(datos: DatosMercado, params: dict[str, Any], friccion: float = 0.0) -> dict[str, Any]:
    hora_sal = _hhmm_a_minutos(str(params.get("hora_salida", "09:30")))
    T = datos.n
    exit_idx = np.arange(T, dtype=np.int64)
    if T >= 2:
        fechas = datos.timestamps.normalize().asi8
        mins = datos.timestamps.hour * 60 + datos.timestamps.minute
        for t in range(T - 1):
            f_ent = int(fechas[t + 1])
            cap = min(t + 48, T - 1)
            elegido = cap
            for k in range(t + 1, cap + 1):
                if (fechas[k] == f_ent and mins[t + 1] < hora_sal and mins[k] >= hora_sal) or (
                    fechas[k] > f_ent and mins[k] >= hora_sal
                ):
                    elegido = k
                    break
            exit_idx[t] = elegido
    return {"fase": "gpu_matricial", "retornos_brutos": _retornos_desde_indices(datos, exit_idx), "friccion": float(friccion)}


@registrar_salida("SAL_SEMANAL_VIERNES")
def sal_semanal_viernes(datos: DatosMercado, params: dict[str, Any], friccion: float = 0.0) -> dict[str, Any]:
    T = datos.n
    exit_idx = np.arange(T, dtype=np.int64)
    if T >= 2:
        iso = datos.timestamps.isocalendar()
        semanas = (iso["year"].to_numpy() * 100 + iso["week"].to_numpy()).astype(np.int64)
        ultimo_sem: dict[int, int] = {}
        for i in range(T):
            ultimo_sem[int(semanas[i])] = i
        for t in range(T - 1):
            ex = ultimo_sem.get(int(semanas[t + 1]), t + 1)
            exit_idx[t] = max(ex, t + 1)
    return {"fase": "gpu_matricial", "retornos_brutos": _retornos_desde_indices(datos, exit_idx), "friccion": float(friccion)}


@registrar_salida("SAL_SL_TP_ATR_ANCHO")
def sal_sl_tp_atr_ancho(datos: DatosMercado, params: dict[str, Any], friccion: float = 0.0) -> dict[str, Any]:
    return {
        "fase": "cpu_numba",
        "sl_atr": float(params.get("sl_atr", 1.5)),
        "tp_atr": float(params.get("tp_atr", 3.0)),
        "trail_atr": 0.0,
        "max_barras": int(params.get("max_barras", 24)),
        "friccion": float(friccion),
    }


@registrar_salida("SAL_TRAILING_ATR_SEGURO")
def sal_trailing_atr_seguro(datos: DatosMercado, params: dict[str, Any], friccion: float = 0.0) -> dict[str, Any]:
    trail = float(params.get("trail_atr", 2.0))
    return {
        "fase": "cpu_numba",
        "sl_atr": trail,
        "tp_atr": 0.0,
        "trail_atr": trail,
        "max_barras": int(params.get("max_barras", 48)),
        "friccion": float(friccion),
    }


# 2026-12-05 (paso 2 de la auditoría de descartes, catálogo v2): las salidas con stop/objetivo/trailing quedaban fuera de la búsqueda
# (sólo Fase 2). Estas dos son la misma lógica en Fase 1 matricial: dan el resultado por barra de entrada para el lado largo
# (`retornos_brutos`) y para el corto (`retornos_corto`, en puntos a favor del corto); `compositor.ejecutar_fase1` usa cada vector con
# las columnas de su dirección.
def _salida_direccional(datos: DatosMercado, sl: float, tp: float, trail: float, max_barras: int, friccion: float) -> dict[str, Any]:
    from .fase2_cpu_numba import resultado_por_entrada
    atr = datos.atr(20)
    out = {}
    for lado, clave in ((1, "retornos_brutos"), (-1, "retornos_corto")):
        pts, ex = resultado_por_entrada(datos.open, datos.high, datos.low, datos.close, atr, lado, sl, tp, max_barras, trail)
        r = pts.astype(np.float32)
        if CORTAR_HUECOS:
            dif = np.diff(datos.timestamps.values)
            hueco_acum = np.r_[0, np.cumsum(dif > np.timedelta64(HUECO_MIN_NS, "ns"))]
            t = np.arange(datos.n)
            ok = ex >= 0
            cruza = np.zeros(datos.n, dtype=bool)
            cruza[ok] = hueco_acum[ex[ok]] != hueco_acum[np.minimum(t[ok] + 1, datos.n - 1)]
            r[cruza] = np.nan
        out[clave] = r                                       # NaN = no simulable (ATR inválido o cruza hueco): la Fase 1 la anula
    return {"fase": "gpu_matricial", "direccional": True, **out, "friccion": float(friccion)}


@registrar_salida("SAL_SL_TP_ATR_DIR")
def sal_sl_tp_atr_dir(datos: DatosMercado, params: dict[str, Any], friccion: float = 0.0) -> dict[str, Any]:
    return _salida_direccional(datos, float(params.get("sl_atr", 1.5)), float(params.get("tp_atr", 3.0)), 0.0,
                               int(params.get("max_barras", 24)), friccion)


@registrar_salida("SAL_TRAILING_ATR_DIR")
def sal_trailing_atr_dir(datos: DatosMercado, params: dict[str, Any], friccion: float = 0.0) -> dict[str, Any]:
    trail = float(params.get("trail_atr", 2.0))
    return _salida_direccional(datos, trail, 0.0, trail, int(params.get("max_barras", 48)), friccion)


@registrar_salida("SAL_N_SESIONES")
def sal_n_sesiones(datos: DatosMercado, params: dict[str, Any], friccion: float = 0.0) -> dict[str, Any]:
    """Salida al cierre de la `sesiones`-ésima sesión CME (18:00 → 17:00 NY) contada desde la de la entrada (2026-12-05): para
    mecanismos de varios días (cambio de mes) sin depender de cuántas barras tiene cada sesión."""
    n = max(int(params.get("sesiones", 4)), 1)
    T = datos.n
    ses = pd.factorize((datos.timestamps + pd.Timedelta(hours=6)).normalize())[0]
    ultima_de = np.full(ses.max() + 1 if T else 0, -1, dtype=np.int64)
    ultima_de[ses] = np.arange(T)                                       # última barra de cada sesión
    ent = np.minimum(np.arange(T) + 1, max(T - 1, 0))
    obj = np.minimum(ses[ent] + n - 1, ses.max() if T else 0)
    exit_idx = np.maximum(ultima_de[obj], ent)
    return {"fase": "gpu_matricial", "retornos_brutos": _retornos_desde_indices(datos, exit_idx), "friccion": float(friccion)}
