"""Nulo de exposición igual para el meta-simulador (M5/M6, auditoría Claude 2026-11-28 + auditoría Antigravity 2026-12-01).

Separa el retorno de una estrategia en **timing** (acertar cuándo estar) y **exposición** (estar, en promedio, comprado o vendido). El
nulo desplaza la posición en el tiempo de forma circular: conserva dirección, exposición media, duración de cada tramo y rotación, y
destruye sólo el momento. El nulo de signo aleatorio (`GEN_NULO`) no alcanza, porque una regla sólo comprada le gana en un mercado
alcista sin acertar nada.

    timing     = retorno real − media de los desplazados = G_real − E[G_despl]  (BRUTO: cancela C!)
    exposición = media de los desplazados = E[G_despl] − C

Advertencia algebraica (Antigravity 2026-12-01): como el desplazamiento circular conserva la rotación C, el costo se resta igual en el
retorno real y en cada desplazado (`(G_real - C) - (G_despl - C) = G_real - G_despl`). Por eso `timing` cancela 100% de las fricciones y
NO debe usarse sin descontar costos para rankear reglas de alta rotación (H1). Usar `timing_neto(...)` para medir timing operable y
`descomponer_causal(...)` cuando el resultado se use para seleccionar antes de un origen t.
"""
from __future__ import annotations

from typing import Callable

import numpy as np
import pandas as pd

N_DESPL = 100
DESPL_MIN = 60
SEMILLA = 20261128


def desfases(n: int, k: int | None = None, minimo: int | None = None, semilla: int | None = None) -> np.ndarray:
    """k desfases circulares en [minimo, n − minimo), reproducibles."""
    k = N_DESPL if k is None else k
    minimo = DESPL_MIN if minimo is None else minimo
    semilla = SEMILLA if semilla is None else semilla
    if n <= 2 * minimo:
        raise ValueError(f"serie de {n} barras: no alcanza para desfases de al menos {minimo}")
    return np.random.default_rng(semilla).integers(minimo, n - minimo, size=k)


def desplazar(pos: np.ndarray, L: int) -> np.ndarray:
    """Posición (1D) o matriz de pesos (barras × activos) corrida L barras en el tiempo, circular."""
    return np.roll(np.asarray(pos, dtype=np.float64), int(L), axis=0)


def descomponer(evaluar: Callable[[np.ndarray], np.ndarray], pos: np.ndarray, k: int | None = None,
                semilla: int | None = None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """`evaluar(pos) -> retornos diarios`. Devuelve (total, timing, exposición), alineados día a día."""
    k = N_DESPL if k is None else k
    semilla = SEMILLA if semilla is None else semilla
    total = np.asarray(evaluar(np.asarray(pos, dtype=np.float64)), dtype=np.float64)
    nul = [np.asarray(evaluar(desplazar(pos, L)), dtype=np.float64) for L in desfases(len(pos), k, semilla=semilla)]
    with np.errstate(all="ignore"):
        expo = np.nanmean(np.vstack(nul), axis=0)
    return total, total - expo, expo


def descomponer_pesos(evaluar: Callable[[pd.DataFrame], np.ndarray], W: pd.DataFrame, k: int | None = None,
                      semilla: int | None = None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Igual que `descomponer`, para estrategias multi-activo: desplaza las filas de la matriz de pesos."""
    k = N_DESPL if k is None else k
    semilla = SEMILLA if semilla is None else semilla
    def ev(arr: np.ndarray) -> np.ndarray:
        return evaluar(pd.DataFrame(arr, index=W.index, columns=W.columns))
    return descomponer(ev, W.to_numpy(np.float64), k=k, semilla=semilla)


def timing_neto(r_timing: np.ndarray, r_1x: np.ndarray, r_2x: np.ndarray) -> np.ndarray:
    """Timing operable neto de 1× fricción real: `r_timing − max(r_1x − r_2x, 0) = G_real − E[G_despl] − C_1x`."""
    cost_1x = np.maximum(np.asarray(r_1x, dtype=np.float64) - np.asarray(r_2x, dtype=np.float64), 0.0)
    return np.asarray(r_timing, dtype=np.float64) - cost_1x


def descomponer_causal(
    evaluar_prefijo: Callable[[np.ndarray], np.ndarray],
    pos: np.ndarray,
    fin_idx: int,
    k: int | None = None,
    minimo: int | None = None,
    semilla: int | None = None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Descompone estrictamente sobre el prefijo `pos[:fin_idx]` para evitar fugas circulares desde barras futuras (`>= fin_idx`).

    `evaluar_prefijo(pos_pref)` debe devolver retornos de longitud `fin_idx`.
    """
    k = N_DESPL if k is None else k
    minimo = DESPL_MIN if minimo is None else minimo
    semilla = SEMILLA if semilla is None else semilla
    p_pref = np.asarray(pos[:fin_idx], dtype=np.float64)
    total = np.asarray(evaluar_prefijo(p_pref), dtype=np.float64)
    ls = desfases(len(p_pref), k=k, minimo=minimo, semilla=semilla)
    nul = [np.asarray(evaluar_prefijo(desplazar(p_pref, L)), dtype=np.float64) for L in ls]
    with np.errstate(all="ignore"):
        expo = np.nanmean(np.vstack(nul), axis=0)
    return total, total - expo, expo
