"""Implementación modular de los 12 bloques de GATILLO de `catalogo_bloques.json`.

Cada función devuelve un vector `np.ndarray[int8]` estrictamente MONODIRECCIONAL:
  - Bloques `*_LONG`: valores en `{0, +1}`
  - Bloques `*_SHORT`: valores en `{0, -1}`
Evaluado en `t` usando solo barras `<= t` (ejecución en `open[t+1]`).
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from .bloques_base import (
    DatosMercado,
    dias_habiles_restantes_mes,
    registrar_gatillo,
    rolling_max_prev,
    rolling_min_prev,
    rolling_std,
    zscore_causal,
)


def _tsmom_promedio(close: np.ndarray, horizontes_str: str) -> np.ndarray:
    hs = [int(x) for x in str(horizontes_str).split("-") if x.strip()]
    s = pd.Series(close, dtype=np.float64)
    comps = []
    for h in hs:
        prev = s.shift(h)
        ret = ((s - prev) / prev.replace(0.0, np.nan)).to_numpy(dtype=np.float64)
        comps.append(ret)
    if not comps:
        return np.full(len(close), np.nan, dtype=np.float64)
    mat = np.vstack(comps)
    valid = np.all(np.isfinite(mat), axis=0)
    out = np.full(len(close), np.nan, dtype=np.float64)
    out[valid] = mat[:, valid].mean(axis=0)
    return out


@registrar_gatillo("GAT_REV_DIA_EXTREMO_LONG")
def gat_rev_dia_extremo_long(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    dias_neg = int(params.get("dias_neg", 2))
    z_min = float(params.get("z_ret_min", -1.0))
    r = datos.retornos()
    neg = (r < 0.0).astype(np.int32)
    racha = pd.Series(neg).rolling(dias_neg, min_periods=dias_neg).sum().to_numpy(dtype=np.float64)
    z = zscore_causal(r, 20)
    cond = (racha == dias_neg) & np.isfinite(z) & (z <= z_min)
    return np.where(cond, 1, 0).astype(np.int8)


@registrar_gatillo("GAT_REV_DIA_EXTREMO_SHORT")
def gat_rev_dia_extremo_short(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    z_max = float(params.get("z_ret_max", 1.5))
    z = zscore_causal(datos.retornos(), 20)
    cond = np.isfinite(z) & (z >= z_max)
    return np.where(cond, -1, 0).astype(np.int8)


@registrar_gatillo("GAT_RUPTURA_RANGO_LONG")
def gat_ruptura_rango_long(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    lb = int(params.get("lookback_barras", 12))
    techo = rolling_max_prev(datos.high, lb)
    cond = np.isfinite(techo) & (datos.close > techo)
    return np.where(cond, 1, 0).astype(np.int8)


@registrar_gatillo("GAT_RUPTURA_RANGO_SHORT")
def gat_ruptura_rango_short(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    lb = int(params.get("lookback_barras", 12))
    piso = rolling_min_prev(datos.low, lb)
    cond = np.isfinite(piso) & (datos.close < piso)
    return np.where(cond, -1, 0).astype(np.int8)


@registrar_gatillo("GAT_TSMOM_MULTI_HORIZONTE_LONG")
def gat_tsmom_long(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    horizontes = str(params.get("horizontes", "21-63-126"))
    mom = _tsmom_promedio(datos.close, horizontes)
    cond = np.isfinite(mom) & (mom > 0.0)
    return np.where(cond, 1, 0).astype(np.int8)


@registrar_gatillo("GAT_TSMOM_MULTI_HORIZONTE_SHORT")
def gat_tsmom_short(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    horizontes = str(params.get("horizontes", "21-63-126"))
    mom = _tsmom_promedio(datos.close, horizontes)
    cond = np.isfinite(mom) & (mom < 0.0)
    return np.where(cond, -1, 0).astype(np.int8)


@registrar_gatillo("GAT_RETROCESO_HACIA_VWAP_LONG")
def gat_retroceso_vwap_long(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    k = float(params.get("desvio_vwap_atr", 1.0))
    vwap = datos.vwap_diario()
    atr20 = datos.atr(20)
    cond = np.isfinite(atr20) & (atr20 > 1e-12) & ((vwap - datos.close) >= k * atr20)
    return np.where(cond, 1, 0).astype(np.int8)


@registrar_gatillo("GAT_FUERZA_RELATIVA_CROSS_LONG")
def gat_fuerza_relativa_cross_long(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    hermano = datos.cross_asset.get("HERMANO")
    if hermano is None:
        return np.zeros(datos.n, dtype=np.int8)
    w = int(params.get("ventana_spread", 12))
    z_u = float(params.get("z_umbral", 1.5))
    valid = (datos.close > 1e-12) & (hermano > 1e-12)
    spread = np.where(valid, np.log(np.where(valid, datos.close / np.where(valid, hermano, 1.0), 1.0)), np.nan)
    z = zscore_causal(spread, w)
    cond = np.isfinite(z) & (z <= -z_u)
    return np.where(cond, 1, 0).astype(np.int8)


@registrar_gatillo("GAT_TURTLES_DONCHIAN_LONG")
def gat_turtles_donchian_long(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    canal = int(params.get("canal_dias", 20))
    techo = rolling_max_prev(datos.high, canal)
    cond = np.isfinite(techo) & (datos.close > techo)
    return np.where(cond, 1, 0).astype(np.int8)


@registrar_gatillo("GAT_IBS_EXTREMO_LONG")
def gat_ibs_extremo_long(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    ibs_max = float(params.get("ibs_max", 0.20))
    rango = datos.high - datos.low
    ibs = np.where(rango > 1e-12, (datos.close - datos.low) / np.where(rango > 1e-12, rango, 1.0), np.nan)
    cond = np.isfinite(ibs) & (ibs < ibs_max)
    return np.where(cond, 1, 0).astype(np.int8)


@registrar_gatillo("GAT_BANDA_RUIDO_MOMENTUM_LONG")
def gat_banda_ruido_long(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    k_sigma = float(params.get("k_sigma", 1.0))
    velas_abs = np.abs(datos.close - datos.open)
    sigma = rolling_std(velas_abs, 20)
    cond = np.isfinite(sigma) & (sigma > 1e-12) & (datos.close > (datos.open + k_sigma * sigma))
    return np.where(cond, 1, 0).astype(np.int8)


@registrar_gatillo("GAT_REBALANCEO_TOM_LONG")
def gat_rebalanceo_tom_long(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    dias = int(params.get("dias_antes_cierre_mes", 2))
    restantes = dias_habiles_restantes_mes(datos.timestamps)
    return np.where(restantes <= dias, 1, 0).astype(np.int8)


# ------------------------------------------------------------------------------------------------------------------------------------
# Gatillos DIARIOS NATIVOS (catálogo v2, 2026-12-05, paso 2 de auditoria_descartes_20261205/AUDITORIA.md).
# IBS, la racha diaria y el fin de mes son mecanismos de la SESIÓN CME completa (18:00 → 17:00 NY), no de cada barra de 1 h: los bloques
# del catálogo v1 los calculaban en cada barra y TOM disparaba en todas las barras de los últimos días. Éstos calculan el OHLC de la
# sesión y disparan UNA vez, en la última barra de la sesión (entrada a la apertura de la barra siguiente, como todo el motor).
# ------------------------------------------------------------------------------------------------------------------------------------
def _sesiones(datos: DatosMercado) -> tuple[np.ndarray, np.ndarray, pd.DataFrame]:
    """(id de sesión por barra, máscara de última barra de cada sesión, OHLC por sesión indexado por id)."""
    clave = "sesiones_cme"
    if clave not in datos._cache:
        ses = (datos.timestamps + pd.Timedelta(hours=6)).normalize()
        cod, uniq = pd.factorize(ses)
        ultima = np.r_[cod[1:] != cod[:-1], True]
        df = pd.DataFrame({"s": cod, "o": datos.open, "h": datos.high, "l": datos.low, "c": datos.close})
        g = df.groupby("s").agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"))
        g["fecha"] = pd.DatetimeIndex(uniq)[g.index]
        datos._cache[clave] = (cod, ultima, g)
    return datos._cache[clave]


def _en_cierre(datos: DatosMercado, cond_sesion: np.ndarray, signo: int) -> np.ndarray:
    cod, ultima, _ = _sesiones(datos)
    out = np.zeros(datos.n, dtype=np.int8)
    out[ultima & np.asarray(cond_sesion, dtype=bool)[cod]] = signo
    return out


@registrar_gatillo("GAT_IBS_DIARIO_LONG")
def gat_ibs_diario_long(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    ibs_max = float(params.get("ibs_max", 0.20))
    _, _, g = _sesiones(datos)
    rango = (g.h - g.l).to_numpy()
    ibs = np.where(rango > 1e-12, (g.c - g.l).to_numpy() / np.where(rango > 1e-12, rango, 1.0), np.nan)
    return _en_cierre(datos, np.isfinite(ibs) & (ibs < ibs_max), 1)


@registrar_gatillo("GAT_REV_DIA_DIARIO_LONG")
def gat_rev_dia_diario_long(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    dias_neg = int(params.get("dias_neg", 2))
    z_min = float(params.get("z_ret_min", -1.0))
    _, _, g = _sesiones(datos)
    r = g.c.pct_change().to_numpy()
    racha = pd.Series((r < 0).astype(float)).rolling(dias_neg, min_periods=dias_neg).sum().to_numpy()
    z = zscore_causal(np.nan_to_num(r), 20)
    return _en_cierre(datos, (racha == dias_neg) & np.isfinite(z) & (z <= z_min), 1)


@registrar_gatillo("GAT_TOM_DIARIO_LONG")
def gat_tom_diario_long(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    """Un disparo por mes: al cierre de la sesión a la que le quedan `dias_antes_cierre_mes` + 1 días hábiles (entra para los últimos N)."""
    dias = int(params.get("dias_antes_cierre_mes", 3))
    _, _, g = _sesiones(datos)
    rest = dias_habiles_restantes_mes(pd.DatetimeIndex(g["fecha"]))
    mes = pd.DatetimeIndex(g["fecha"]).to_period("M").to_numpy()
    cond = rest <= dias + 1
    primera = cond & ~pd.Series(cond).groupby(mes).shift(1, fill_value=False).to_numpy(dtype=bool)
    return _en_cierre(datos, primera, 1)


@registrar_gatillo("GAT_TOM_VENTANA_LONG")
def gat_tom_ventana_long(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    """Cambio de mes en su ventana documentada (2026-12-05, corrige a GAT_TOM_DIARIO_LONG, que medía el día −2): dispara al cierre de la
    sesión a la que le quedan `dias_restantes` días hábiles contando la actual (2 = penúltimo día hábil), una vez por mes. Con
    `SAL_N_SESIONES` (sesiones = 4) la tenencia cubre el último día hábil y los tres primeros del mes siguiente."""
    objetivo = int(params.get("dias_restantes", 2))
    _, _, g = _sesiones(datos)
    rest = dias_habiles_restantes_mes(pd.DatetimeIndex(g["fecha"]))
    mes = pd.DatetimeIndex(g["fecha"]).to_period("M").to_numpy()
    cond = rest == objetivo
    primera = cond & ~pd.Series(cond).groupby(mes).shift(1, fill_value=False).to_numpy(dtype=bool)
    return _en_cierre(datos, primera, 1)


def _bb_bandas(datos: DatosMercado, w: int, k: float) -> tuple[np.ndarray, np.ndarray]:
    s = pd.Series(datos.close, dtype=np.float64)
    ma = s.rolling(w, min_periods=w).mean().to_numpy(dtype=np.float64)
    sd = s.rolling(w, min_periods=w).std(ddof=1).to_numpy(dtype=np.float64)
    return ma + k * sd, ma - k * sd


def _kc_bandas(datos: DatosMercado, w: int, k: float) -> tuple[np.ndarray, np.ndarray]:
    ema = pd.Series(datos.close, dtype=np.float64).ewm(span=w, adjust=False, min_periods=w).mean().to_numpy(dtype=np.float64)
    atr = datos.atr(w)
    return ema + k * atr, ema - k * atr


@registrar_gatillo("GAT_BREAKOUT_BB_LONG")
def gat_breakout_bb_long(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    """Ruptura superior de banda Bollinger causal (SQX BB_BAND 1.68x)."""
    w = int(params.get("ventana", 20))
    k = float(params.get("k_std", 2.0))
    up, _ = _bb_bandas(datos, w, k)
    cond = np.isfinite(up) & (datos.close > up)
    return np.where(cond, 1, 0).astype(np.int8)


@registrar_gatillo("GAT_BREAKOUT_BB_SHORT")
def gat_breakout_bb_short(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    """Ruptura inferior de banda Bollinger causal (SQX BB_BAND)."""
    w = int(params.get("ventana", 20))
    k = float(params.get("k_std", 2.0))
    _, lo = _bb_bandas(datos, w, k)
    cond = np.isfinite(lo) & (datos.close < lo)
    return np.where(cond, -1, 0).astype(np.int8)


@registrar_gatillo("GAT_BREAKOUT_KC_LONG")
def gat_breakout_KC_long(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    """Ruptura superior de canal Keltner causal (SQX KC_CHANNEL + AlgoCloud Keltner BO)."""
    w = int(params.get("ventana", 20))
    k = float(params.get("k_atr", 1.5))
    up, _ = _kc_bandas(datos, w, k)
    cond = np.isfinite(up) & (datos.close > up)
    return np.where(cond, 1, 0).astype(np.int8)


@registrar_gatillo("GAT_BREAKOUT_KC_SHORT")
def gat_breakout_KC_short(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    """Ruptura inferior de canal Keltner causal (SQX KC_CHANNEL + AlgoCloud Keltner BO)."""
    w = int(params.get("ventana", 20))
    k = float(params.get("k_atr", 1.5))
    _, lo = _kc_bandas(datos, w, k)
    cond = np.isfinite(lo) & (datos.close < lo)
    return np.where(cond, -1, 0).astype(np.int8)


@registrar_gatillo("GAT_INSIDE_BAR_BO_LONG")
def gat_inside_bar_bo_long(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    """Ruptura alcista tras inside bar en `t-1` respecto a `t-2` (AlgoCloud ENTRY_BO Inside Bar BO Long)."""
    h, low, c = datos.high, datos.low, datos.close
    out = np.zeros(datos.n, dtype=np.int8)
    if datos.n < 3:
        return out
    ib = (h[1:-1] <= h[:-2]) & (low[1:-1] >= low[:-2])
    bo = ib & (c[2:] > h[:-2])
    out[2:] = np.where(bo, 1, 0).astype(np.int8)
    return out


@registrar_gatillo("GAT_INSIDE_BAR_BO_SHORT")
def gat_inside_bar_bo_short(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    """Ruptura bajista tras inside bar en `t-1` respecto a `t-2` (AlgoCloud ENTRY_BO Inside Bar BO Short)."""
    h, low, c = datos.high, datos.low, datos.close
    out = np.zeros(datos.n, dtype=np.int8)
    if datos.n < 3:
        return out
    ib = (h[1:-1] <= h[:-2]) & (low[1:-1] >= low[:-2])
    bo = ib & (c[2:] < low[:-2])
    out[2:] = np.where(bo, -1, 0).astype(np.int8)
    return out


@registrar_gatillo("GAT_NR7_BO_LONG")
def gat_nr7_bo_long(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    """Ruptura alcista de barra `t-1` que fue rango mínimo de `ventana` previas (AlgoCloud NR7 Breakout Long)."""
    w = max(int(params.get("ventana", 7)), 2)
    rango = datos.high - datos.low
    r_min = pd.Series(rango, dtype=np.float64).rolling(w, min_periods=w).min().to_numpy(dtype=np.float64)
    out = np.zeros(datos.n, dtype=np.int8)
    if datos.n <= w:
        return out
    nr_prev = np.isfinite(r_min[:-1]) & (rango[:-1] > 0.0) & (rango[:-1] <= r_min[:-1] + 1e-12)
    bo = nr_prev & (datos.close[1:] > datos.high[:-1])
    out[1:] = np.where(bo, 1, 0).astype(np.int8)
    return out


@registrar_gatillo("GAT_NR7_BO_SHORT")
def gat_nr7_bo_short(datos: DatosMercado, params: dict[str, Any]) -> np.ndarray:
    """Ruptura bajista de barra `t-1` que fue rango mínimo de `ventana` previas (AlgoCloud NR7 Breakout Short)."""
    w = max(int(params.get("ventana", 7)), 2)
    rango = datos.high - datos.low
    r_min = pd.Series(rango, dtype=np.float64).rolling(w, min_periods=w).min().to_numpy(dtype=np.float64)
    out = np.zeros(datos.n, dtype=np.int8)
    if datos.n <= w:
        return out
    nr_prev = np.isfinite(r_min[:-1]) & (rango[:-1] > 0.0) & (rango[:-1] <= r_min[:-1] + 1e-12)
    bo = nr_prev & (datos.close[1:] < datos.low[:-1])
    out[1:] = np.where(bo, -1, 0).astype(np.int8)
    return out
