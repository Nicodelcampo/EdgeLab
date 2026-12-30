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


def azares(y: np.ndarray, cuantas: int, az: np.random.Generator, dia: Any) -> np.ndarray:
    """[casos, 1 + cuantas]: el resultado y sus versiones al azar. Con un caso por día (`dia=None`) se corre en el tiempo. Con varios, `dia` dice de qué día es cada uno y se da vuelta el signo de días enteros:
    correr filas mezcla compras y ventas de un mismo día, rompe el parecido entre ellas y deja un azar demasiado angosto (K79: daba p 0,003 a algo que en los 2.700 días anteriores vale cero)."""
    if dia is None: return np.column_stack([y, *(np.roll(y, k) for k in corridas(len(y), cuantas, az))])
    d, u = pd.factorize(np.asarray(dia))
    if len(u) < 40: raise ValueError(f"{len(u)} días no alcanzan para sortear")
    m = y.mean(); return np.column_stack([y, m + (y - m)[:, None] * az.choice([-1., 1.], (len(u), cuantas))[d]]).astype(y.dtype)


def barrer(X: pd.DataFrame, y: Any, az: np.random.Generator, veces: int = 300, minimo: int = 150, *, dia: Any) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Tabla de factores con su t, y el juicio del conjunto: el tope de |t| que el azar supera el 5 % de las veces mirando los mismos factores, y cuántos pasan de 3 contra cuántos pasan por azar.
    `dia`: ver `azares` (None declara un caso por día). El azar conserva cómo se parecen los factores entre sí y cuánto dura cada estado."""
    y = np.asarray(y, float); A = X.to_numpy(np.float32); d = (A != 0).sum(0); q = d >= minimo; A, nombres, d = A[:, q], X.columns[q], d[q]; y = np.clip(y, *np.quantile(y, [.01, .99])).astype(np.float32)
    Y = azares(y, veces, az, dia); T = np.vstack([_tes(A[:, i:i + 4000], Y, minimo) for i in range(0, A.shape[1], 4000)]); a = np.abs(T); m, c = a.max(0), (a > 3).sum(0)
    tabla = pd.DataFrame(dict(factor=nombres, dias=d, t=T[:, 0])).assign(p_todos=lambda f: [(1 + (m[1:] >= abs(x) - 1e-6).sum()) / (veces + 1) for x in f.t]).sort_values("t", key=np.abs, ascending=False).reset_index(drop=True)
    return tabla, dict(factores=int(len(d)), mejor_t=float(m[0]), tope_azar=float(np.quantile(m[1:], .95)), pasan_3=int(c[0]), pasan_3_azar=float(np.median(c[1:])), p_conjunto=float((1 + (c[1:] >= c[0]).sum()) / (veces + 1)))


def eligen_afuera(X: pd.DataFrame, y: Any, mitad: Any, az: np.random.Generator, mejores: int = 30, veces: int = 300, minimo: int = 100, *, dia: Any) -> dict[str, Any]:
    """Se eligen los `mejores` por |t| en una mitad y se mide su t medio, con el signo elegido, en la otra; ida y vuelta. Cero es que no conservan nada. `p` contra el mismo procedimiento con `y` al azar dentro de cada mitad (`dia`: ver `azares`)."""
    y, h = np.asarray(y, float), np.asarray(mitad, bool); A = X.to_numpy(np.float32); A = A[:, ((A[h] != 0).sum(0) >= minimo) & ((A[~h] != 0).sum(0) >= minimo)]; lo, hi = np.quantile(y, [.01, .99]); y = np.clip(y, lo, hi).astype(np.float32); P = []
    for q in (h, ~h): z = y[q]; Z = azares(z, veces, az, None if dia is None else np.asarray(dia)[q]); P.append(np.vstack([_tes(A[q][:, i:i + 4000], Z, minimo) for i in range(0, A.shape[1], 4000)]))
    def conserva(a: np.ndarray, b: np.ndarray) -> float: i = np.argpartition(-np.abs(a), mejores)[:mejores]; return float((np.sign(a[i]) * b[i]).mean())
    r = np.array([(conserva(P[0][:, k], P[1][:, k]) + conserva(P[1][:, k], P[0][:, k])) / 2 for k in range(veces + 1)]); return dict(t_afuera=float(r[0]), azar_95=float(np.quantile(r[1:], .95)), p=float((1 + (r[1:] >= r[0]).sum()) / (veces + 1)))


FORMAS = ("juntos", "mejor", "treinta", "promedio")


def adelante(X: pd.DataFrame, Y: np.ndarray, bloque: Any, forma: str = "juntos", freno: float = 10., aprende_min: int = 150) -> np.ndarray:
    """Pronóstico de cada columna de Y aprendiendo, bloque por bloque (años), sólo de los anteriores. Vacío mientras no haya `aprende_min` casos.
    juntos: regresión con todos los factores y freno `freno` × cantidad de factores. mejor: el de mayor |t| hasta ahí. treinta: los 30 de mayor |t| votando con su signo. promedio: todos votando con el signo que traen (para factores ya orientados)."""
    if forma not in FORMAS: raise ValueError(f"forma {forma!r}: usar {FORMAS}")
    x, b = X.to_numpy(np.float32), np.asarray(bloque); P = np.full(Y.shape, np.nan)
    if np.any(np.diff(b) < 0): raise ValueError("los casos tienen que venir ordenados en el tiempo")
    for h in np.unique(b):
        e, q = b < h, b == h
        if e.sum() < aprende_min: continue
        if forma == "promedio": P[q] = x[q].mean(1)[:, None]; continue
        z, y = x[e], Y[e] - Y[e].mean(0)
        if forma == "juntos":
            l = freno * x.shape[1]; w = z.astype(float); K = w @ w.T + l * np.eye(len(w)) if len(w) < x.shape[1] else w.T @ w + l * np.eye(x.shape[1])
            P[q] = x[q].astype(float) @ (w.T @ np.linalg.solve(K, y) if len(w) < x.shape[1] else np.linalg.solve(K, w.T @ y)); continue
        usa = np.flatnonzero((z != 0).sum(0) >= min(100, len(z) // 4)); T = _tes(z[:, usa], y.astype(np.float32), 1); k = 1 if forma == "mejor" else 30
        for c in range(Y.shape[1]): i = np.argpartition(-np.abs(T[:, c]), k)[:k]; P[q, c] = x[q][:, usa[i]] @ np.sign(T[i, c]) / k
    return P


def juzgar(X: pd.DataFrame, y: Any, bloque: Any, az: np.random.Generator, forma: str = "juntos", veces: int = 200, *, dia: Any, **k: Any) -> dict[str, Any]:
    """¿El pronóstico hecho sólo con el pasado acierta? Correlación con lo que pasó y su p contra el azar (`dia`: ver `azares`); y lo que dan los casos de pronóstico alto y bajo (mitades de cada bloque)."""
    y = np.asarray(y, float); Y = azares(y, veces, az, dia); P = adelante(X, Y, bloque, forma, **k); q = np.isfinite(P[:, 0])
    if q.sum() < 60: return dict(casos=int(q.sum()))
    def corr(a: np.ndarray, b: np.ndarray) -> float: return float(np.corrcoef(a, b)[0, 1]) if a.std() > 0 else 0.
    r = np.array([corr(P[q, c], Y[q, c]) for c in range(Y.shape[1])]); f = pd.Series(P[q, 0]); alto = (f > f.groupby(np.asarray(bloque)[q]).transform("median")).to_numpy()
    return dict(casos=int(q.sum()), corr=r[0], p=float((1 + (r[1:] >= r[0]).sum()) / (veces + 1)), alto=float(y[q][alto].mean()), bajo=float(y[q][~alto].mean()), pronostico=P[:, 0])


def en_grupo(p: Any, q: float = .10) -> np.ndarray:
    """Cuáles pasan cuando se miraron todas estas a la vez (Benjamini y Hochberg)."""
    p = np.asarray(p, float); o = np.argsort(p); ok = p[o] <= q * np.arange(1, len(p) + 1) / len(p); n = int(np.max(np.flatnonzero(ok)) + 1) if ok.any() else 0; r = np.zeros(len(p), bool); r[o[:n]] = True; return r
