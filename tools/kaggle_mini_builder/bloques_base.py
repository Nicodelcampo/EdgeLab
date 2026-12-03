"""Base modular para bloques del Mini-Builder Kaggle (registros tipo SQX + utilidades causales).

Regla de oro (lección EXP-041):
  Todo bloque de contexto o gatillo evaluado en la barra `t` usa EXCLUSIVAMENTE datos `<= t`.
  La entrada de ejecución ocurre en `open[t + 1]`. Jamás se usan datos futuros (`> t`).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

import numpy as np
import pandas as pd

ContextoFn = Callable[["DatosMercado", dict[str, Any]], np.ndarray]
GatilloFn = Callable[["DatosMercado", dict[str, Any]], np.ndarray]
SalidaFn = Callable[["DatosMercado", dict[str, Any], float], dict[str, Any]]

REGISTRO_CONTEXTOS: dict[str, ContextoFn] = {}
REGISTRO_GATILLOS: dict[str, GatilloFn] = {}
REGISTRO_SALIDAS: dict[str, SalidaFn] = {}


def registrar_contexto(block_id: str) -> Callable[[ContextoFn], ContextoFn]:
    def _dec(fn: ContextoFn) -> ContextoFn:
        REGISTRO_CONTEXTOS[block_id] = fn
        return fn
    return _dec


def registrar_gatillo(block_id: str) -> Callable[[GatilloFn], GatilloFn]:
    def _dec(fn: GatilloFn) -> GatilloFn:
        REGISTRO_GATILLOS[block_id] = fn
        return fn
    return _dec


def registrar_salida(block_id: str) -> Callable[[SalidaFn], SalidaFn]:
    def _dec(fn: SalidaFn) -> SalidaFn:
        REGISTRO_SALIDAS[block_id] = fn
        return fn
    return _dec


@dataclass
class DatosMercado:
    """Contenedor alineado de OHLCV + calendario + series cross-asset opcionales."""

    timestamps: pd.DatetimeIndex
    open: np.ndarray
    high: np.ndarray
    low: np.ndarray
    close: np.ndarray
    volume: np.ndarray
    cross_asset: dict[str, np.ndarray] = field(default_factory=dict)
    _cache: dict[str, np.ndarray] = field(default_factory=dict, repr=False)

    def __post_init__(self) -> None:
        self.timestamps = pd.DatetimeIndex(self.timestamps)
        self.open = np.asarray(self.open, dtype=np.float64)
        self.high = np.asarray(self.high, dtype=np.float64)
        self.low = np.asarray(self.low, dtype=np.float64)
        self.close = np.asarray(self.close, dtype=np.float64)
        self.volume = np.asarray(self.volume, dtype=np.float64)
        n = len(self.timestamps)
        for nom, arr in (("open", self.open), ("high", self.high), ("low", self.low), ("close", self.close), ("volume", self.volume)):
            if arr.shape != (n,):
                raise ValueError(f"Longitud incompatible en {nom}: {arr.shape} vs ({n},)")
        for k, v in list(self.cross_asset.items()):
            arr = np.asarray(v, dtype=np.float64)
            if arr.shape != (n,):
                raise ValueError(f"Longitud incompatible en cross_asset[{k!r}]: {arr.shape} vs ({n},)")
            self.cross_asset[k] = arr

    @property
    def n(self) -> int:
        return len(self.timestamps)

    def atr(self, ventana: int = 20) -> np.ndarray:
        clave = f"atr_{int(ventana)}"
        if clave not in self._cache:
            prev_c = np.empty_like(self.close)
            prev_c[0] = self.close[0]
            prev_c[1:] = self.close[:-1]
            tr = np.maximum(
                self.high - self.low,
                np.maximum(np.abs(self.high - prev_c), np.abs(self.low - prev_c)),
            )
            self._cache[clave] = rolling_mean(tr, int(ventana))
        return self._cache[clave]

    def retornos(self) -> np.ndarray:
        if "ret" not in self._cache:
            r = np.zeros(self.n, dtype=np.float64)
            prev = self.close[:-1]
            r[1:] = np.where(np.abs(prev) > 1e-12, (self.close[1:] - prev) / prev, 0.0)
            self._cache["ret"] = r
        return self._cache["ret"]

    def vwap_diario(self) -> np.ndarray:
        """VWAP acumulado estrictamente causal dentro de cada fecha de calendario."""
        if "vwap_d" not in self._cache:
            tp = (self.high + self.low + self.close) / 3.0
            vol = np.maximum(self.volume, 0.0)
            fechas = self.timestamps.normalize().asi8
            out = np.empty(self.n, dtype=np.float64)
            cum_pv = 0.0
            cum_v = 0.0
            prev_f = -1
            for i in range(self.n):
                if fechas[i] != prev_f:
                    cum_pv = 0.0
                    cum_v = 0.0
                    prev_f = fechas[i]
                cum_pv += tp[i] * vol[i]
                cum_v += vol[i]
                out[i] = cum_pv / cum_v if cum_v > 1e-12 else tp[i]
            self._cache["vwap_d"] = out
        return self._cache["vwap_d"]


def rolling_mean(x: np.ndarray, w: int) -> np.ndarray:
    """Media móvil estrictamente causal (usa `<= t`; NaN en los primeros `w - 1`)."""
    s = pd.Series(x, dtype=np.float64)
    return s.rolling(int(w), min_periods=int(w)).mean().to_numpy(dtype=np.float64)


def rolling_std(x: np.ndarray, w: int) -> np.ndarray:
    """Desvío móvil estrictamente causal (usa `<= t`; NaN en los primeros `w - 1`)."""
    s = pd.Series(x, dtype=np.float64)
    return s.rolling(int(w), min_periods=int(w)).std(ddof=1).to_numpy(dtype=np.float64)


def rolling_max_prev(x: np.ndarray, w: int) -> np.ndarray:
    """Máximo de las `w` barras ANTERIORES (`t-w .. t-1`), excluyendo `t`."""
    s = pd.Series(x, dtype=np.float64)
    return s.shift(1).rolling(int(w), min_periods=int(w)).max().to_numpy(dtype=np.float64)


def rolling_min_prev(x: np.ndarray, w: int) -> np.ndarray:
    """Mínimo de las `w` barras ANTERIORES (`t-w .. t-1`), excluyendo `t`."""
    s = pd.Series(x, dtype=np.float64)
    return s.shift(1).rolling(int(w), min_periods=int(w)).min().to_numpy(dtype=np.float64)


def rolling_quantile_causal(x: np.ndarray, w: int, q: float) -> np.ndarray:
    """Cuantil móvil estrictamente causal (usa `<= t`)."""
    s = pd.Series(x, dtype=np.float64)
    return s.rolling(int(w), min_periods=int(w)).quantile(float(q)).to_numpy(dtype=np.float64)


def zscore_causal(x: np.ndarray, w: int) -> np.ndarray:
    """Z-score móvil estrictamente causal."""
    m = rolling_mean(x, w)
    sd = rolling_std(x, w)
    return np.where(np.isfinite(sd) & (sd > 1e-12), (x - m) / sd, np.nan)


def dias_habiles_restantes_mes(timestamps: pd.DatetimeIndex) -> np.ndarray:
    """Cuenta días hábiles restantes hasta fin de mes según calendario (sin usar precios)."""
    fechas = timestamps.normalize()
    out = np.empty(len(fechas), dtype=np.int32)
    cache: dict[tuple[int, int], pd.DatetimeIndex] = {}
    for i, ts in enumerate(fechas):
        key = (ts.year, ts.month)
        if key not in cache:
            ini = pd.Timestamp(year=ts.year, month=ts.month, day=1)
            fin = ini + pd.offsets.MonthEnd(0)
            cache[key] = pd.bdate_range(ini, fin)
        out[i] = int((cache[key] >= ts).sum())
    return out
