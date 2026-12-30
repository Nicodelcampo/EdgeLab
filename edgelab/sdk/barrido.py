"""Barrido de miles de factores contra una sola pregunta (¿para dónde va?) sin engañarse: el azar se mide corriendo el resultado en el tiempo y mirando la misma cantidad de factores.

Orden: `causal` para cada factor crudo, `cruces` para combinarlos con estados, `barrer` para juzgar el conjunto y cada uno, `eligen_afuera` para ver si lo elegido en una mitad sirve en la otra."""
# K68: no aplica — recibe factores ya armados.
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


def causal(x: Any, n: int = 250, signo: bool = False) -> np.ndarray:
    """El factor en desvíos de sus `n` valores previos, sin contar el de hoy, acotado a ±3. Con `signo` no se le resta la media: su cero significa algo (un movimiento). Vacío → 0, que es no opinar."""
    s = pd.Series(np.asarray(x, float)); g = s.rolling(n, min_periods=n // 3); m = 0. if signo else g.mean().shift(1); z = (s - m) / g.std().shift(1).replace(0., np.nan); return np.nan_to_num(z.clip(-3, 3).to_numpy(), posinf=0., neginf=0.)


def cruces(S: pd.DataFrame, E: pd.DataFrame, corte: float = .43) -> pd.DataFrame:
    """Cada factor con signo sólo cuando el estado está alto o sólo cuando está bajo (cerca de un tercio de los días cada uno). `S` y `E` ya pasaron por `causal`."""
    s = S.to_numpy(np.float32); L, n = [], []
    for e in E: L += [s * (E[e].to_numpy() > corte)[:, None], s * (E[e].to_numpy() < -corte)[:, None]]; n += [f"{c} | {e} {q}" for q in ("alto", "bajo") for c in S]
    return pd.DataFrame(np.hstack(L), index=S.index, columns=n)


def _tes(X: np.ndarray, Y: np.ndarray, minimo: int) -> np.ndarray:
    """t de la correlación de cada columna de X con cada columna de Y; vacío si el factor opina menos de `minimo` días."""
    X = X - X.mean(0); sx = np.sqrt((X ** 2).sum(0)); Y = Y - Y.mean(0); r = (X.T @ Y) / np.maximum(sx[:, None] * np.sqrt((Y ** 2).sum(0)), 1e-12); return r * np.sqrt(len(X) - 2) / np.sqrt(np.maximum(1 - r ** 2, 1e-12))


def corridas(n: int, cuantas: int, az: np.random.Generator, borde: int = 26) -> np.ndarray:
    c = np.arange(borde, n - borde)
    if len(c) < cuantas: raise ValueError(f"{n} días no alcanzan para {cuantas} corrimientos distintos")
    return np.sort(az.choice(c, cuantas, replace=False))


def barrer(X: pd.DataFrame, y: Any, az: np.random.Generator, veces: int = 300, minimo: int = 150) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Tabla de factores con su t, y el juicio del conjunto: el tope de |t| que el azar supera el 5 % de las veces mirando los mismos factores, y cuántos pasan de 3 contra cuántos pasan por azar.
    El azar corre `y` en el tiempo: conserva cómo se parecen los factores entre sí y cuánto dura cada estado."""
    y = np.asarray(y, float); A = X.to_numpy(np.float32); d = (A != 0).sum(0); q = d >= minimo; A, nombres, d = A[:, q], X.columns[q], d[q]; y = np.clip(y, *np.quantile(y, [.01, .99])).astype(np.float32)
    Y = np.column_stack([y, *(np.roll(y, k) for k in corridas(len(y), veces, az))]); T = np.vstack([_tes(A[:, i:i + 4000], Y, minimo) for i in range(0, A.shape[1], 4000)]); a = np.abs(T); m, c = a.max(0), (a > 3).sum(0)
    tabla = pd.DataFrame(dict(factor=nombres, dias=d, t=T[:, 0])).assign(p_todos=lambda f: [(1 + (m[1:] >= abs(x) - 1e-6).sum()) / (veces + 1) for x in f.t]).sort_values("t", key=np.abs, ascending=False).reset_index(drop=True)
    return tabla, dict(factores=int(len(d)), mejor_t=float(m[0]), tope_azar=float(np.quantile(m[1:], .95)), pasan_3=int(c[0]), pasan_3_azar=float(np.median(c[1:])), p_conjunto=float((1 + (c[1:] >= c[0]).sum()) / (veces + 1)))


def eligen_afuera(X: pd.DataFrame, y: Any, mitad: Any, az: np.random.Generator, mejores: int = 30, veces: int = 300, minimo: int = 100) -> dict[str, Any]:
    """Se eligen los `mejores` por |t| en una mitad y se mide su t medio, con el signo elegido, en la otra; ida y vuelta. Cero es que no conservan nada. `p` contra el mismo procedimiento con `y` corrido dentro de cada mitad."""
    y, h = np.asarray(y, float), np.asarray(mitad, bool); A = X.to_numpy(np.float32); A = A[:, ((A[h] != 0).sum(0) >= minimo) & ((A[~h] != 0).sum(0) >= minimo)]; lo, hi = np.quantile(y, [.01, .99]); y = np.clip(y, lo, hi).astype(np.float32); P = []
    for q in (h, ~h): z = y[q]; P.append(np.vstack([_tes(A[q][:, i:i + 4000], np.column_stack([z, *(np.roll(z, k) for k in corridas(len(z), veces, az))]), minimo) for i in range(0, A.shape[1], 4000)]))
    def conserva(a: np.ndarray, b: np.ndarray) -> float: i = np.argpartition(-np.abs(a), mejores)[:mejores]; return float((np.sign(a[i]) * b[i]).mean())
    r = np.array([(conserva(P[0][:, k], P[1][:, k]) + conserva(P[1][:, k], P[0][:, k])) / 2 for k in range(veces + 1)]); return dict(t_afuera=float(r[0]), azar_95=float(np.quantile(r[1:], .95)), p=float((1 + (r[1:] >= r[0]).sum()) / (veces + 1)))
