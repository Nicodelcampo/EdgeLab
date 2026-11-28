"""Nulo de exposición igual para el meta-simulador (M5/M6, auditoría Claude 2026-11-28).

Separa el retorno de una estrategia en **timing** (acertar cuándo estar) y **exposición** (estar, en promedio, comprado o vendido). El
nulo desplaza la posición en el tiempo de forma circular: conserva dirección, exposición media, duración de cada tramo y rotación, y
destruye sólo el momento. El nulo de signo aleatorio (`GEN_NULO`) no alcanza, porque una regla sólo comprada le gana en un mercado
alcista sin acertar nada.

    timing     = retorno real − media de los desplazados
    exposición = media de los desplazados
"""
from __future__ import annotations

from typing import Callable

import numpy as np
import pandas as pd

N_DESPL = 100
DESPL_MIN = 60
SEMILLA = 20261128


def desfases(n: int, k: int = N_DESPL, minimo: int = DESPL_MIN, semilla: int = SEMILLA) -> np.ndarray:
    """k desfases circulares en [minimo, n − minimo), reproducibles."""
    if n <= 2 * minimo:
        raise ValueError(f"serie de {n} barras: no alcanza para desfases de al menos {minimo}")
    return np.random.default_rng(semilla).integers(minimo, n - minimo, size=k)


def desplazar(pos: np.ndarray, L: int) -> np.ndarray:
    """Posición (1D) o matriz de pesos (barras × activos) corrida L barras en el tiempo, circular."""
    return np.roll(np.asarray(pos, dtype=np.float64), int(L), axis=0)


def descomponer(evaluar: Callable[[np.ndarray], np.ndarray], pos: np.ndarray, k: int = N_DESPL,
                semilla: int = SEMILLA) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """`evaluar(pos) -> retornos diarios`. Devuelve (total, timing, exposición), alineados día a día."""
    total = np.asarray(evaluar(np.asarray(pos, dtype=np.float64)), dtype=np.float64)
    nul = [np.asarray(evaluar(desplazar(pos, L)), dtype=np.float64) for L in desfases(len(pos), k, semilla=semilla)]
    with np.errstate(all="ignore"):
        expo = np.nanmean(np.vstack(nul), axis=0)
    return total, total - expo, expo


def descomponer_pesos(evaluar: Callable[[pd.DataFrame], np.ndarray], W: pd.DataFrame, k: int = N_DESPL,
                      semilla: int = SEMILLA) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Igual que `descomponer`, para estrategias multi-activo: desplaza las filas de la matriz de pesos."""
    def ev(arr: np.ndarray) -> np.ndarray:
        return evaluar(pd.DataFrame(arr, index=W.index, columns=W.columns))
    return descomponer(ev, W.to_numpy(np.float64), k=k, semilla=semilla)
