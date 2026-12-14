"""Estadísticas canónicas de research: FDR BH, bootstrap mensual, Sharpe IC90, MDD, N_eff."""
from __future__ import annotations

import datetime as dt
import math

import numpy as np


def bh_fdr(ps: list[float], q: float = 0.10) -> tuple[list[bool], list[float]]:
    """Corrección Benjamini-Hochberg exacta al nivel q."""
    k = len(ps)
    if k == 0:
        return [], []
    p = np.clip(np.asarray(ps, dtype=float), 0.0, 1.0)
    ord_i = np.argsort(p, kind="mergesort")
    p_ord = p[ord_i]
    ranks = np.arange(1, k + 1, dtype=float)
    q_ord = np.minimum.accumulate(np.clip((k * p_ord) / ranks, 0.0, 1.0)[::-1])[::-1]
    qv = np.empty_like(q_ord)
    qv[ord_i] = q_ord
    return (qv <= q).tolist(), qv.tolist()


def bootstrap_p_mensual(m: np.ndarray, reps: int = 10000, seed: int = 20261213) -> float:
    """P-valor bootstrap unilateral centrado en cero sobre serie mensual."""
    m = np.asarray(m, dtype=float)
    if len(m) < 3 or np.std(m, ddof=1) == 0.0:
        return 1.0
    rng = np.random.default_rng(seed)
    b = rng.choice(m - m.mean(), size=(int(reps), len(m))).mean(1)
    return float((b >= m.mean()).mean())


def sharpe_ic90_bloques(
    m: np.ndarray,
    reps: int = 2000,
    bloque: int = 3,
    seed: int = 20261213,
) -> tuple[float, list[float]]:
    """Sharpe anualizado mensual con IC90 por bootstrap estacionario de bloques."""
    m = np.asarray(m, dtype=float)
    n = len(m)
    if n < 3 or m.std(ddof=1) == 0.0:
        return 0.0, [0.0, 0.0]
    rng = np.random.default_rng(seed)
    sh = []
    for _ in range(int(reps)):
        idx = []
        i = int(rng.integers(n))
        while len(idx) < n:
            idx.append(i)
            i = int(rng.integers(n)) if rng.random() < 1.0 / bloque else (i + 1) % n
        x = m[idx]
        sd = x.std(ddof=1)
        sh.append(0.0 if sd == 0.0 else float(x.mean() / sd * math.sqrt(12.0)))
    return float(m.mean() / m.std(ddof=1) * math.sqrt(12.0)), [float(np.quantile(sh, 0.05)), float(np.quantile(sh, 0.95))]


def mdd_acumulado(m: np.ndarray) -> float:
    """Máximo drawdown acumulado en unidades de la serie (positivo >= 0)."""
    eq = np.cumsum(np.asarray(m, dtype=float))
    if not len(eq):
        return 0.0
    peak = np.maximum.accumulate(np.r_[0.0, eq])[1:]
    return float(np.max(peak - eq))


def neff_correlacion(corr: np.ndarray) -> float:
    """Número efectivo de fuentes independientes por entropía cuadrática espectral."""
    vals = np.linalg.eigvalsh(np.nan_to_num(corr, nan=0.0))
    vals = np.maximum(vals, 0.0)
    s1 = vals.sum()
    s2 = (vals ** 2).sum()
    return float((s1 ** 2) / s2) if s2 > 0 else 1.0


def bloques_contiguos(fe: np.ndarray, blq: np.ndarray) -> np.ndarray:
    """Identifica bloques contiguos sin cruzar saltos de partición ni huecos > 5 días."""
    dts = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fe]
    bid = np.zeros(len(fe), dtype=np.int64)
    for i in range(1, len(fe)):
        bid[i] = bid[i - 1] + (1 if (blq[i] != blq[i - 1] or (dts[i] - dts[i - 1]).days > 5) else 0)
    return bid
