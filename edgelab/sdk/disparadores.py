"""Entradas intradía que se incrustan en una señal diaria: la señal fija el lado y el día; el disparador, el momento.

Cada disparador recibe la sesión completa ya orientada al lado de la operación (para una venta, los precios cambian de signo) y devuelve
(D, S): D[i, j] es verdadero si la condición se cumple con la vela j cerrada y S[i, j] es el nivel de stop estructural de ese momento.
Se entra en la apertura de la vela siguiente. Nada usa velas posteriores a j (`tests/test_disparadores.py` lo comprueba para todos).
Para sumar uno: una función y una línea en `DISPARADORES`."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

import numpy as np
from numba import njit

NADA = np.nan


@dataclass
class Sesion:
    """Velas orientadas [sesión, minuto]; `i0` es la columna donde empieza la ventana y `u` la unidad de riesgo en puntos."""
    O: np.ndarray; H: np.ndarray; L: np.ndarray; C: np.ndarray; V: np.ndarray; i0: int; u: np.ndarray


@njit(cache=True)
def _extremo(X: np.ndarray, n: int, signo: float) -> np.ndarray:
    """Máximo (signo 1) o mínimo (−1) de las últimas `n` columnas, incluida la actual; ignora vacíos."""
    f, c = X.shape; Y = np.full((f, c), np.nan); cola = np.empty(c, np.int64)
    for i in range(f):
        a = b = 0
        for j in range(c):
            while a < b and cola[a] <= j - n: a += 1
            if np.isfinite(X[i, j]):
                while a < b and signo * X[i, cola[b - 1]] <= signo * X[i, j]: b -= 1
                cola[b] = j; b += 1
            if a < b: Y[i, j] = X[i, cola[a]]
    return Y


def maximo(X: np.ndarray, n: int) -> np.ndarray: return _extremo(X, n, 1.0)


def minimo(X: np.ndarray, n: int) -> np.ndarray: return _extremo(X, n, -1.0)


def _atras(X: np.ndarray, k: int) -> np.ndarray:
    Y = np.full(X.shape, np.nan); Y[:, k:] = X[:, :-k]; return Y


@njit(cache=True)
def _llenar(X: np.ndarray) -> np.ndarray:
    Y = X.copy()
    for i in range(X.shape[0]):
        for j in range(1, X.shape[1]):
            if not np.isfinite(Y[i, j]): Y[i, j] = Y[i, j - 1]
    return Y


def _nuevo(x: np.ndarray) -> np.ndarray:
    """Sólo el paso de falso a verdadero."""
    y = x.copy(); y[:, 1:] &= ~x[:, :-1]; return y


def _desde_inicio(X: np.ndarray, i0: int, f: Any) -> np.ndarray:
    Y = np.full(X.shape, np.nan); Y[:, i0:] = f.accumulate(np.where(np.isfinite(X[:, i0:]), X[:, i0:], np.inf if f is np.minimum else -np.inf), axis=1); return np.where(np.isfinite(Y), Y, np.nan)


def retroceso(s: Sesion, atr: float = 0.25, desde: str = "maximo"):
    """El cierre cae `atr` unidades desde el máximo de la ventana (o desde su apertura). Stop: otro tanto más abajo."""
    C = _llenar(s.C); u = s.u[:, None]; ref = _desde_inicio(s.H, s.i0, np.maximum) if desde == "maximo" else np.broadcast_to(C[:, [s.i0]], C.shape)
    return _nuevo(C <= ref - atr * u), C - atr * u


def giro(s: Sesion, atr: float = 0.25, velas: int = 5, memoria: int = 60):
    """Tras caer `atr` unidades desde el máximo de `memoria` minutos, el cierre supera el máximo de las últimas `velas`. Stop: el mínimo de la caída."""
    C = _llenar(s.C); piso = minimo(s.L, memoria); cayo = maximo(s.H, memoria) - minimo(s.L, velas * 2) >= atr * s.u[:, None]; return _nuevo(cayo & (C > _atras(maximo(s.H, velas), 1))), piso


def barrida(s: Sesion, memoria: int = 120, espera: int = 15, atr_min: float = 0.0):
    """Perfora el mínimo de los `memoria` minutos anteriores y lo recupera con un cierre dentro de `espera` minutos. Stop: el mínimo de la barrida."""
    C = _llenar(s.C); nivel = _atras(minimo(s.L, memoria), espera); piso = minimo(s.L, espera); return _nuevo((piso < nivel - atr_min * s.u[:, None]) & (C > nivel)), piso


def falla_de_rango(s: Sesion, rango: int = 30, espera: int = 60):
    """El precio rompe por debajo del rango de los primeros `rango` minutos de la ventana y vuelve a cerrar adentro. Stop: el mínimo de la ruptura."""
    C = _llenar(s.C); base, piso = _del_rango(s, rango)[1], minimo(s.L, espera); d = (piso < base) & (C > base); d[:, :s.i0 + rango] = False; return _nuevo(d), piso


def ruptura(s: Sesion, rango: int = 30):
    """Cierre por encima del rango de los primeros `rango` minutos. Stop: el otro lado del rango."""
    C = _llenar(s.C); techo, base = _del_rango(s, rango); d = C > techo; d[:, :s.i0 + rango] = False; return _nuevo(d), np.broadcast_to(base, C.shape)


def _del_rango(s: Sesion, rango: int) -> tuple[np.ndarray, np.ndarray]:
    a, b = s.H[:, s.i0:s.i0 + rango], s.L[:, s.i0:s.i0 + rango]; ok = np.isfinite(a).any(1)
    return np.where(ok, np.max(np.where(np.isfinite(a), a, -np.inf), 1), np.nan)[:, None], np.where(ok, np.min(np.where(np.isfinite(b), b, np.inf), 1), np.nan)[:, None]


def vwap_reclamo(s: Sesion, minutos_abajo: int = 30, atr: float = 0.0):
    """Vuelve a cerrar sobre el VWAP de la sesión tras `minutos_abajo` por debajo y a una distancia de al menos `atr`. Stop: el mínimo de ese tramo."""
    C = _llenar(s.C); w = _vwap(s); abajo = maximo(np.where(np.isfinite(s.C), C - w, np.nan), minutos_abajo); lejos = minimo(np.where(np.isfinite(s.C), C - w, np.nan), minutos_abajo)
    return _nuevo((C > w) & (_atras(abajo, 1) < 0) & (_atras(lejos, 1) <= -atr * s.u[:, None])), minimo(s.L, minutos_abajo)


def vwap_toque(s: Sesion, atr: float = 0.25):
    """Compra barata: el cierre queda `atr` unidades por debajo del VWAP de la sesión. Stop: otro tanto más abajo."""
    C = _llenar(s.C); u = s.u[:, None]; return _nuevo(C <= _vwap(s) - atr * u), C - atr * u


def _vwap(s: Sesion) -> np.ndarray:
    v = np.nan_to_num(s.V); t = np.nan_to_num((s.H + s.L + s.C) / 3); a = np.cumsum(v, 1); return np.where(a > 0, np.cumsum(v * t, 1) / np.where(a > 0, a, 1), np.nan)


def climax(s: Sesion, veces: float = 4.0, memoria: int = 60, atr: float = 0.1):
    """Venta con volumen `veces` mayor que la media de `memoria` minutos, 5 minutos de caída de al menos `atr`, y vela que cierra en su mitad superior."""
    C = _llenar(s.C); v = np.nan_to_num(s.V); a = np.cumsum(v, 1); media = np.full(v.shape, np.nan); media[:, memoria:] = (a[:, memoria:] - a[:, :-memoria]) / memoria
    d = (s.V > veces * _atras(media, 1)) & (_atras(C, 5) - minimo(s.L, 5) >= atr * s.u[:, None]) & (s.C >= (s.H + s.L) / 2); return _nuevo(d), minimo(s.L, 5)


def inmediata(s: Sesion):
    """Entra al inicio de la ventana y reentra tras `enfriamiento` minutos de un stop (control sin disparador). Stop: 1 unidad."""
    d = np.zeros(s.C.shape, bool); d[:, s.i0:] = True; return d, s.C - s.u[:, None]


DISPARADORES: dict[str, Callable[..., tuple[np.ndarray, np.ndarray]]] = dict(retroceso=retroceso, giro=giro, barrida=barrida, falla_de_rango=falla_de_rango, ruptura=ruptura,
                                                                         vwap_reclamo=vwap_reclamo, vwap_toque=vwap_toque, climax=climax, inmediata=inmediata)


@njit(cache=True)
def ejecutar(D: np.ndarray, S: np.ndarray, O: np.ndarray, L: np.ndarray, H: np.ndarray, u: np.ndarray, i0: int, hasta: int, fin: np.ndarray, px: np.ndarray, valida: np.ndarray,
             stop_atr: float, estructural: bool, objetivo: float, tope: int, riesgo_min: float, riesgo_max: float, enfriamiento: int = 0) -> np.ndarray:
    """Disparos sucesivos por sesión, uno a la vez, hasta `tope`: filas (sesión, entrada, salida, precio de entrada, de salida, riesgo, toca, mínimo).
    El stop con hueco sale en la apertura; si una vela toca stop y objetivo, cuenta el stop; el objetivo exige atravesarlo."""
    out = []
    for i in range(D.shape[0]):
        if not valida[i]: continue
        j, k = i0, 0
        while j < min(hasta, fin[i]) and k < tope:
            if not D[i, j]: j += 1; continue
            e = j + 1
            while e < fin[i] and not np.isfinite(O[i, e]): e += 1
            if e >= fin[i] or e > j + 15: j += 1; continue
            pe = O[i, e]; riesgo = pe - S[i, j] if estructural else (stop_atr if stop_atr > 0 else 1.0) * u[i]
            if estructural:
                if not np.isfinite(riesgo) or riesgo > riesgo_max * u[i]: j += 1; continue
                riesgo = max(riesgo, riesgo_min * u[i])
            hay_stop = estructural or stop_atr > 0; sp, tp = pe - riesgo, pe + objetivo * riesgo; sale, x, toca, peor = px[i], fin[i], 0.0, pe
            for m in range(e, fin[i]):
                if not np.isfinite(L[i, m]): continue
                peor = min(peor, L[i, m])
                if hay_stop and L[i, m] <= sp: sale = min(sp, O[i, m]) if m > e else sp; x = m; toca = 1.0; break
                if objetivo > 0 and H[i, m] > tp: sale = tp; x = m; break
            out.append((float(i), float(e), float(x), pe, sale, riesgo, toca, peor)); k += 1; j = max(x + enfriamiento, j + 1)
    return np.array(out) if out else np.empty((0, 8))
