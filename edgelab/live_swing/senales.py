"""Evaluador diario de señales congeladas del Núcleo 3P (`IBS_US2` + `TEMPORADA_INTL4` + `CRIPTO_COMBO`)."""
from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgelab import holdout
from edgelab.sdk.datos import cargar_sesiones_dukascopy_m1, cargar_sesiones_nt8


def evaluar_ibs_dia(close: float, high: float, low: float, posicion_abierta: bool = False) -> tuple[str, float]:
    """Evalúa regla IBS congelada (< 0,10 entra, > 0,50 sale)."""
    rng = float(high) - float(low)
    if rng <= 0.0:
        return ("MANTENER" if posicion_abierta else "PLANO"), float("nan")
    ibs = (float(close) - float(low)) / rng
    if not posicion_abierta and ibs < 0.10:
        return "COMPRAR", float(ibs)
    if posicion_abierta and ibs > 0.50:
        return "CERRAR", float(ibs)
    return ("MANTENER" if posicion_abierta else "PLANO"), float(ibs)


def en_ventana_temporada(fecha: dt.date) -> tuple[bool, int]:
    """Determina si el lunes de esa semana cae en la ventana [10, 45] días post-trimestre."""
    lunes = fecha - dt.timedelta(days=fecha.weekday())
    qm = (lunes.month - 1) // 3 * 3
    fin_q = dt.date(lunes.year - 1, 12, 31) if qm == 0 else dt.date(lunes.year, qm + 1, 1) - dt.timedelta(days=1)
    dias = int((lunes - fin_q).days)
    activo = (10 <= dias <= 45) and (fecha.weekday() < 5)
    return activo, dias


def estado_senales_fecha(
    fecha_str: str,
    posiciones_ibs: dict[str, bool] | None = None,
    datos_dir: Path | None = None,
    parquet_dk: Path | None = None,
) -> dict[str, Any]:
    """Calcula el estado de señales del Núcleo 3P para una fecha <= 2026-09-30 (simulación en seco)."""
    f_int = int(fecha_str.replace("-", ""))
    if holdout.es_holdout_trade_date(f_int):
        raise ValueError(f"{fecha_str} pertenece a TERMINAL sellado (>= 2026-10-01); uso exclusivo en vivo externo.")
    pos_map = posiciones_ibs or {}
    dt_obj = dt.date(f_int // 10000, f_int // 100 % 100, f_int % 100)

    ibs_estados: dict[str, Any] = {}
    for sym, etf, mic in (("YM", "DIA", "MYM"), ("RTY", "IWM", "M2K")):
        s = cargar_sesiones_nt8(sym, bloques=("DESC", "REP", "HOLDOUT"), datos_dir=datos_dir)
        s = s[s["fecha"] <= f_int]
        if s.empty:
            continue
        row = s.iloc[-1]
        accion, val_ibs = evaluar_ibs_dia(float(row["c"]), float(row["h"]), float(row["l"]), bool(pos_map.get(sym, False)))
        ibs_estados[sym] = {
            "etf": etf,
            "micro": mic,
            "fecha_sesion": int(row["fecha"]),
            "precio_ref": float(row["c"]),
            "atr20": float(row["atr"]) if np.isfinite(row["atr"]) else 0.0,
            "ibs": None if not np.isfinite(val_ibs) else round(val_ibs, 4),
            "accion": accion,
        }

    temp_act, dias_q = en_ventana_temporada(dt_obj)
    temp_specs = [
        ("DEUIDXEUR", "EWG", "FESX", "Europe/Berlin", 9 * 60, 17 * 60 + 30, 17 * 60 + 25, 320),
        ("FRAIDXEUR", "EWQ", "FESX", "Europe/Paris", 9 * 60, 17 * 60 + 30, 17 * 60 + 25, 320),
        ("JPNIDXJPY", "EWJ/1321.T", "MNK", "Asia/Tokyo", 9 * 60, 15 * 60, 14 * 60 + 55, 220),
        ("AUSIDXAUD", "EWA/IOZ.AX", "SPI", "Australia/Sydney", 10 * 60, 16 * 60, 15 * 60 + 55, 220),
    ]
    temp_estados: dict[str, Any] = {}
    for inst, etf, fut, tz, ap, ci, mibs, mv in temp_specs:
        s = cargar_sesiones_dukascopy_m1(inst, tz, ap, ci, mibs, min_velas=mv, bloques=("DESC", "REP", "HOLDOUT"), parquet_root=parquet_dk)
        s = s[s["fecha"] <= f_int]
        if s.empty:
            continue
        row = s.iloc[-1]
        accion = "MANTENER_LARGO" if temp_act and dt_obj.weekday() < 4 else ("CERRAR_VIERNES" if temp_act and dt_obj.weekday() == 4 else "PLANO")
        temp_estados[inst] = {
            "etf": etf,
            "futuro": fut,
            "fecha_sesion": int(row["fecha"]),
            "precio_ref": float(row["p_ibs"]),
            "atr20": float(row["atr"]) if np.isfinite(row["atr"]) else 0.0,
            "accion": accion,
        }

    return {
        "fecha": fecha_str,
        "ventana_temporada": {"activa": bool(temp_act), "dias_desde_trimestre": dias_q},
        "ibs_us2": ibs_estados,
        "temporada_intl4": temp_estados,
        "cripto_combo": {
            "venue": "Lighter Post-Only (0 bps) -> fallback taker 15m / Binance USDT-M",
            "regla": "50% 1D (CM4+XSMOM) + 50% 4H (CM4+XSMOM squeeze_ctrl) dollar-neutral",
            "accion": "REBALANCEO_ACTIVO",
        },
    }
