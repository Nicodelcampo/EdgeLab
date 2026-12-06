"""Implementación modular de los 11 bloques de CONTEXTO de `catalogo_bloques.json`.

Cada función recibe `(datos: DatosMercado, params: dict)` y devuelve `np.ndarray[bool]` de longitud `T`,
estrictamente causal (solo usa datos `<= t`). Si falta una serie opcional `cross_asset`, devuelve todo `False`
sin lanzar error.
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from .bloques_base import (
    DatosMercado,
    dias_habiles_restantes_mes,
    registrar_contexto,
    rolling_mean,
    rolling_quantile_causal,
    rolling_std,
    zscore_causal,
)


@registrar_contexto("CTX_COMP_ATR_BAJA")
def ctx_comp_atr_baja(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    atr_c = datos.atr(int(params.get("atr_corto", 5)))
    atr_l = datos.atr(int(params.get("atr_largo", 50)))
    umbral = float(params.get("umbral", 0.80))
    ratio = np.where(np.isfinite(atr_l) & (atr_l > 1e-12), atr_c / atr_l, np.nan)
    return np.isfinite(ratio) & (ratio < umbral)


@registrar_contexto("CTX_REGIMEN_CALMA_HMM")
def ctx_regimen_calma_hmm(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    """Proxy causal liviano de estado 'calma' (vol realizada debajo de su percentil móvil)."""
    w = int(params.get("ventana_vol", 21))
    q_max = float(params.get("percentil_calma_max", 0.75))
    vol = rolling_std(datos.retornos(), w)
    w_ref = max(w * 3, 63)
    techo = rolling_quantile_causal(vol, w_ref, q_max)
    return np.isfinite(vol) & np.isfinite(techo) & (vol <= techo)


@registrar_contexto("CTX_EXPANSION_PREVIA_EXTREMA")
def ctx_expansion_previa_extrema(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    k_atr = float(params.get("k_atr", 1.5))
    rango = datos.high - datos.low
    atr20 = datos.atr(20)
    return np.isfinite(atr20) & (atr20 > 1e-12) & (rango > k_atr * atr20)


@registrar_contexto("CTX_RISK_ON_BONOS_ZB")
def ctx_risk_on_bonos_zb(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    zb = datos.cross_asset.get("ZB")
    if zb is None:
        return np.zeros(datos.n, dtype=bool)
    w = int(params.get("ventana_zb", 21))
    signo = int(params.get("signo_zb", 1))
    sma = rolling_mean(zb, w)
    ok = np.isfinite(sma)
    return ok & (zb > sma) if signo >= 0 else ok & (zb < sma)


@registrar_contexto("CTX_TENDENCIA_LARGA_SMA")
def ctx_tendencia_larga_sma(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    w = int(params.get("ventana_sma", 63))
    sma = rolling_mean(datos.close, w)
    return np.isfinite(sma) & (datos.close > sma)


@registrar_contexto("CTX_VENTANA_SESION_INST")
def ctx_ventana_sesion_inst(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    ventana = str(params.get("ventana", "ny_open"))
    horas = datos.timestamps.hour
    if ventana == "ny_open":
        return np.asarray((horas >= 9) & (horas <= 11), dtype=bool)
    if ventana == "london_open":
        return np.asarray((horas >= 3) & (horas <= 6), dtype=bool)
    if ventana == "overnight_cme":
        return np.asarray((horas >= 18) | (horas <= 8), dtype=bool)
    raise ValueError(f"Ventana de sesión desconocida: {ventana!r}")


@registrar_contexto("CTX_CALENDARIO_TOM_MACRO")
def ctx_calendario_tom_macro(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    dias_fin = int(params.get("dias_fin_mes", 2))
    restantes = dias_habiles_restantes_mes(datos.timestamps)
    return restantes <= dias_fin


@registrar_contexto("CTX_VOL_TARGET_INVERSE")
def ctx_vol_target_inverse(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    w = int(params.get("ventana_vol", 21))
    techo_rel = float(params.get("techo_vol_rel", 1.5))
    vol = rolling_std(datos.retornos(), w)
    vol_med = rolling_mean(vol, max(w * 3, 63))
    return np.isfinite(vol) & np.isfinite(vol_med) & (vol_med > 1e-12) & (vol <= techo_rel * vol_med)


@registrar_contexto("CTX_COMPRESION_IV_LOCAL")
def ctx_compresion_iv_local(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    iv = datos.cross_asset.get("IV_LOCAL")
    if iv is None:
        return np.zeros(datos.n, dtype=bool)
    w = int(params.get("ventana_z", 6))
    z_max = float(params.get("z_iv_max", -1.0))
    z = zscore_causal(iv, w)
    return np.isfinite(z) & (z < z_max)


@registrar_contexto("CTX_EFICIENCIA_FLUJO_VOL")
def ctx_eficiencia_flujo_vol(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    w = int(params.get("ventana_ef", 14))
    ratio_min = float(params.get("ratio_vol_min", 1.0))
    c = pd.Series(datos.close, dtype=np.float64)
    cambio_neto = (c - c.shift(w)).abs().to_numpy(dtype=np.float64)
    camino = c.diff().abs().rolling(w, min_periods=w).sum().to_numpy(dtype=np.float64)
    ef = np.where(np.isfinite(camino) & (camino > 1e-12), cambio_neto / camino, np.nan)
    vol_c = rolling_mean(datos.volume, w)
    vol_l = rolling_mean(datos.volume, max(w * 4, 56))
    ratio_v = np.where(np.isfinite(vol_l) & (vol_l > 1e-12), vol_c / vol_l, np.nan)
    return np.isfinite(ef) & np.isfinite(ratio_v) & (ef >= 0.30) & (ratio_v >= ratio_min)


@registrar_contexto("CTX_SIN_FILTRO_BASE")
def ctx_sin_filtro_base(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    return np.ones(datos.n, dtype=bool)


def _ema_np(x: np.ndarray, span: int) -> np.ndarray:
    return pd.Series(x, dtype=np.float64).ewm(span=int(span), adjust=False, min_periods=int(span)).mean().to_numpy(dtype=np.float64)


@registrar_contexto("CTX_NR7_COMPRESION")
def ctx_nr7_compresion(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    """Compresión de rango (AlgoCloud ENTRY_VOL / NR7): rango[t] es el mínimo de las últimas `ventana` barras."""
    w = max(int(params.get("ventana", 7)), 2)
    rango = datos.high - datos.low
    r_min = pd.Series(rango, dtype=np.float64).rolling(w, min_periods=w).min().to_numpy(dtype=np.float64)
    return np.isfinite(r_min) & (rango > 0.0) & (rango <= r_min + 1e-12)


@registrar_contexto("CTX_ATR_EXPANDING")
def ctx_atr_expanding(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    """Expansión de volatilidad (SQX ATR + AlgoCloud ATR Expanding): ATR corto > umbral * ATR largo."""
    atr_c = datos.atr(int(params.get("atr_corto", 5)))
    atr_l = datos.atr(int(params.get("atr_largo", 20)))
    umbral = float(params.get("umbral", 1.05))
    return np.isfinite(atr_c) & np.isfinite(atr_l) & (atr_l > 1e-12) & (atr_c > umbral * atr_l)


def _macd_hist(close: np.ndarray, params: dict[str, Any]) -> np.ndarray:
    fast = int(params.get("fast", 12))
    slow = int(params.get("slow", 26))
    sig = int(params.get("signal", 9))
    macd = _ema_np(close, fast) - _ema_np(close, slow)
    linea = pd.Series(macd, dtype=np.float64).ewm(span=sig, adjust=False, min_periods=sig).mean().to_numpy(dtype=np.float64)
    return macd - linea


@registrar_contexto("CTX_MACD_DIR_LONG")
def ctx_macd_dir_long(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    """Sesgo MACD alcista (SQX EURUSD 1.25x / USDJPY 1.44x): MACD > Signal."""
    h = _macd_hist(datos.close, params)
    return np.isfinite(h) & (h > 0.0)


@registrar_contexto("CTX_MACD_DIR_SHORT")
def ctx_macd_dir_short(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    """Sesgo MACD bajista (SQX simétrico): MACD < Signal."""
    h = _macd_hist(datos.close, params)
    return np.isfinite(h) & (h < 0.0)


@registrar_contexto("CTX_ESTACIONAL_NOV_ABR")
def ctx_estacional_nov_abr(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    """Filtro estacional Noviembre-Abril (AlgoCloud FILTER_SEAS / Halloween)."""
    meses = np.asarray(datos.timestamps.month, dtype=np.int32)
    return np.isin(meses, (11, 12, 1, 2, 3, 4))
