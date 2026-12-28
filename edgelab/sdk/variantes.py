"""Probar cambios (salidas, entradas, parámetros) sobre operaciones ya hechas sin repetir los errores del 2026-12-28.

Los que pasaron y qué los frena acá:
1. el minuto de entrada corrido uno: se salteaban las pérdidas del primer minuto → `preparar` exige que la vela de entrada abra en el precio de entrada;
2. la hora de salida que marcaba siempre el cierre aunque el stop hubiera saltado antes: un objetivo «ganaba» después de la pérdida → `preparar` exige que el precio de salida exista en su vela, y `ubicar_salida` la encuentra;
3. dejar afuera las operaciones que salen en el mismo minuto o en la vela de la salida → `con_confirmacion` toma lo peor cuando la vela es ambigua;
4. un t enorme con un puñado de operaciones → `t_suma` pide 30 días y un quinto de los de la regla original;
5. una orden llenada entre dos ticks, a un precio que no existe → `con_confirmacion` y `con_vuelta` redondean al tick en contra;
6. tablas con años sellados mezcladas en la carpeta → `preparar` rechaza todo lo que no sea DESC.
Además, `prueba_neutra`: en un mercado al azar ningún cambio puede ganar bruto. Si gana, mira el futuro. Es la red para el próximo error, el que todavía no conocemos."""
from __future__ import annotations

from collections.abc import Callable, Sequence
from types import SimpleNamespace
from typing import Any

import numpy as np
import pandas as pd
from numba import njit

from edgelab.holdout import a5_bloque

from . import senales as S

CAMPOS = ["i", "m0", "y0", "lado", "e", "a", "b"]


class VarianteInvalida(ValueError):
    """La tabla o la variante no se puede medir sin mirar el futuro o sin mezclar años sellados."""


@njit(cache=True)
def camino(H, L, O, r, a0, hasta, l, e, a, stop, obj, cierre):
    """Desde la columna `a0` hasta `hasta` (sin incluirla): resultado en rangos con stop y objetivo (0 = no hay); si caben los dos en una vela, el stop. `cierre`: lo que vale si no tocó nada."""
    for j in range(a0, hasta):
        if not np.isfinite(L[r, j]): continue
        mal = l * ((L[r, j] if l > 0 else H[r, j]) - e) / a; bien = l * ((H[r, j] if l > 0 else L[r, j]) - e) / a; ab = l * (O[r, j] - e) / a
        if stop > 0 and mal <= -stop: return min(-stop, ab) if j > a0 else -stop
        if obj > 0 and bien > obj + .25 / a: return obj
    return cierre


@njit(cache=True)
def _salidas(H, L, O, C, R, M0, Y0, LA, E, A, B, stops, objs, relojes, fin):
    n = len(R); out = np.empty((n, len(stops)))
    for i in range(n):
        for v in range(len(stops)):
            r, m, y = R[i], M0[i], Y0[i]
            if y <= m: out[i, v] = B[i]; continue
            if relojes[v] < 0: h = max(fin, m + 1); z = LA[i] * (C[r, h - 1] - E[i]) / A[i]
            elif relojes[v] == 0 or m + relojes[v] >= y: h = y; z = B[i]
            else: h = m + relojes[v]; z = LA[i] * (C[r, h - 1] - E[i]) / A[i]
            out[i, v] = camino(H, L, O, r, m, h, LA[i], E[i], A[i], stops[v], objs[v], z)
    return out


def ultimo_conocido(M: Any) -> np.ndarray:
    return pd.DataFrame(M.C).ffill(axis=1).to_numpy()


def preparar(M: Any, x: pd.DataFrame, limite: bool = False, exige: float = .95, nombre: str = "tabla") -> pd.DataFrame:
    """Controla y devuelve la tabla: `i` fila de la sesión, `m0` y `y0` columnas de entrada y salida (−1 si duerme abierta), `lado`, `e` precio de entrada, `a` unidad en puntos, `b` resultado bruto en
    unidades. Si trae `fecha`, tiene que ser DESC. `limite`: la regla entra dentro de la vela y no en su apertura."""
    falta = [c for c in CAMPOS if c not in x]
    if falta: raise VarianteInvalida(f"faltan columnas {falta}")
    if "fecha" in x:
        malas = sorted({int(f) for f in x.fecha if a5_bloque(int(f)) != "DESC"})
        if malas: raise VarianteInvalida(f"{len(malas)} sesiones fuera de DESC, la primera {malas[0]}: las variantes no se eligen con años sellados")
    x = x.dropna(subset=CAMPOS).reset_index(drop=True); d = x[x.y0 >= 0]; i, m, y = (d[c].to_numpy(int) for c in ("i", "m0", "y0")); e = d.e.to_numpy(float)
    if (y < m).any(): raise VarianteInvalida("hay salidas anteriores a la entrada")
    if len(d) >= 20:
        bien = np.nanmean((M.L[i, m] - .3 <= e) & (e <= M.H[i, m] + .3)) if limite else np.nanmean(np.abs(M.O[i, m] - e) < .3)
        if bien < exige: raise VarianteInvalida(f"{nombre}: la vela de entrada coincide con el precio de entrada sólo en el {bien:.0%}: el minuto está corrido")
        s = e + d.lado.to_numpy(float) * d.b.to_numpy(float) * d.a.to_numpy(float); k = np.minimum(y, M.O.shape[1] - 1); v = np.maximum(k - 1, 0); C = ultimo_conocido(M)
        ok = ((np.fmin(M.L[i, k], C[i, v]) - .3 <= s) & (s <= np.fmax(M.H[i, k], C[i, v]) + .3)) | ~np.isfinite(s)
        if ok.mean() < exige: raise VarianteInvalida(f"{nombre}: el precio de salida existe en su vela sólo en el {ok.mean():.0%}: la hora de salida no es la real")
    return x


def ubicar_salida(M: Any, x: pd.DataFrame, velas: int = 1, stop: np.ndarray | None = None) -> np.ndarray:
    """Columna real de la salida cuando la tabla no la trae bien. `velas`: la hora es el inicio de una vela de tantos minutos, y se busca adentro el primero en que el precio de salida existe.
    `stop`: puntos de stop de cada operación; las que perdieron eso salieron la primera vez que se tocó, no a la hora que dice la tabla."""
    Y = x.y0.to_numpy(int).copy(); w = M.O.shape[1]
    for n, (r, m, y, l, e, a, b) in enumerate(x[CAMPOS].itertuples(index=False)):
        if y < 0 or not np.isfinite(b): continue
        r, m, y = int(r), int(m), int(y); s = e + l * b * a
        if stop is not None and b * a <= -stop[n] + .3: t = np.flatnonzero((M.L[r, m:y + velas] <= e - stop[n] + .01) if l > 0 else (M.H[r, m:y + velas] >= e + stop[n] - .01)); Y[n] = m + t[0] if len(t) else y; continue
        j = np.arange(max(y, m), min(y + velas, w)); t = np.flatnonzero((M.L[r, j] - .3 <= s) & (s <= M.H[r, j] + .3)); Y[n] = j[t[0]] if len(t) else y
    return Y


def con_salidas(M: Any, x: pd.DataFrame, V: Sequence[tuple[float, float, int]], fin: int) -> np.ndarray:
    """Una columna por (stop, objetivo, reloj), en unidades y bruto. Reloj 0: la salida de la regla; positivo: a más tardar esos minutos; −1: sostener hasta la columna `fin` aunque la regla salga."""
    if any(r < 0 and s <= 0 for s, _, r in V): raise VarianteInvalida("sostener sin stop no dice cuánto se arriesga")
    st, ob, re = (np.array([v[k] for v in V], float) for k in range(3)); return _salidas(M.H, M.L, M.O, ultimo_conocido(M), *(x[c].to_numpy(np.int64) for c in ("i", "m0", "y0")), *(x[c].to_numpy(float) for c in ("lado", "e", "a", "b")), st, ob, re.astype(np.int64), fin)


def con_demora(M: Any, x: pd.DataFrame, minutos: int) -> np.ndarray:
    """Entrar `minutos` después, si la regla sigue adentro; el stop y la salida son los de la regla. Vacío = no entró."""
    R = np.full(len(x), np.nan)
    for n, (r, m, y, l, e, a, b) in enumerate(x[CAMPOS].itertuples(index=False)):
        if y < 0: R[n] = b
        elif m + minutos < y and np.isfinite(M.O[int(r), int(m) + minutos]): R[n] = b - l * (M.O[int(r), int(m) + minutos] - e) / a
    return R


def con_confirmacion(M: Any, x: pd.DataFrame, nivel: float, espera: int = 60, tick: float = .25) -> np.ndarray:
    """Orden `nivel` unidades más allá del precio de la regla, viva `espera` minutos y mientras la regla siga adentro. Si la regla perdió, la vela de su salida también puede llenar la orden: pudo confirmar primero
    y tocar el stop después, no se sabe, y se toma lo peor. La orden se llena en el primer precio negociable que cumple el nivel, no entre dos ticks."""
    R = np.full(len(x), np.nan)
    for n, (r, m, y, l, e, a, b) in enumerate(x[CAMPOS].itertuples(index=False)):
        r, m, y = int(r), int(m), int(y)
        if y < 0: R[n] = b; continue
        h = min(m + espera, y + int(b < 0)); k = np.ceil(nivel * a / tick - 1e-9) * tick / a; t = np.flatnonzero(l * ((M.H if l > 0 else M.L)[r, m:h] - e) / a >= k - 1e-9)
        if len(t): R[n] = b - (max(k, np.nan_to_num(l * (M.O[r, m + t[0]] - e) / a, nan=k)) if t[0] else k)
    return R


def con_vuelta(M: Any, x: pd.DataFrame, nivel: float, costo: np.ndarray, stop: float, ultima_salida: int, ultima_entrada: int, fin: int, tick: float = .25) -> np.ndarray:
    """La regla más una segunda entrada: si cerró perdiendo antes de `ultima_salida` y el precio vuelve a pasar su entrada por `nivel` antes de `ultima_entrada` (columnas), entra con `stop` y sostiene hasta `fin`. El costo de la segunda va restado."""
    C = ultimo_conocido(M); R = x.b.to_numpy(float).copy()
    for n, (r, m, y, l, e, a, b) in enumerate(x[CAMPOS].itertuples(index=False)):
        r, y = int(r), int(y)
        if y < 0 or b >= 0 or y >= ultima_salida: continue
        k = np.ceil(nivel * a / tick - 1e-9) * tick / a; t = np.flatnonzero(l * ((M.H if l > 0 else M.L)[r, y + 1:ultima_entrada] - e) / a >= k - 1e-9)
        if len(t): j = y + 1 + int(t[0]); w = e + l * max(k, np.nan_to_num(l * (M.O[r, j] - e) / a, nan=k)) * a; R[n] += camino(M.H, M.L, M.O, r, j + 1, fin, l, w, a, stop, 0.0, l * (C[r, fin - 1] - w) / a) - costo[n]
    return R


def t_suma(X: np.ndarray, dia: np.ndarray, minimo: float = .2) -> np.ndarray:
    """t de la suma por día de cada columna (la 0 es la original). −inf si operó menos de 30 días o menos de `minimo` de los días de la original."""
    d = pd.DataFrame(np.asarray(X, float)).groupby(np.asarray(dia)).sum(min_count=1).to_numpy(); n = np.isfinite(d).sum(0)
    with np.errstate(all="ignore"): m, s = np.nanmean(d, 0), np.nanstd(d, 0); return np.where((n >= max(30, minimo * n[0])) & (s > 0), m / np.maximum(s, 1e-12) * np.sqrt(np.maximum(n, 1)), -np.inf)


def elegir(X: np.ndarray, dia: np.ndarray, vecinas: Sequence[Sequence[int]], margen: float = .5) -> int:
    """La columna con mejor t promediado con sus vecinas; la 0 si no le gana a la original por `margen`."""
    t = t_suma(X, dia); s = np.array([np.mean([t[j] for j in v]) if np.isfinite(t[i]) else -np.inf for i, v in enumerate(vecinas)]); s[~np.isfinite(s)] = -np.inf; k = int(s[1:].argmax()) + 1; return k if s[k] > t[0] + margen else 0


def diferencia(d: np.ndarray, dia: np.ndarray) -> tuple[float, float]:
    g = pd.Series(d).groupby(np.asarray(dia)).sum(); return float(g.sum()), float(g.mean() / g.std() * len(g) ** .5) if len(g) > 5 and g.std() > 0 else 0.0


def elegir_afuera(X: np.ndarray, dia: np.ndarray, vecinas: Sequence[Sequence[int]], desde: int = 20180101) -> tuple[dict[str, Any], pd.Series]:
    """Elige dejando un año afuera y mide en ese año: lo que cuenta es `afuera`. `dentro` es la misma mejora en los años que eligieron; la diferencia es el sobreajuste. `previo`: antes de `desde`, que no elige."""
    dia = np.asarray(dia); v = dia >= desde; A = dia // 10000; F = np.zeros(len(dia)); q = []; Z = np.nan_to_num(X)
    for a in np.unique(A[v]): k = elegir(X[v & (A != a)], dia[v & (A != a)], vecinas); w = v & (A == a); F[w] = Z[w, k] - Z[w, 0]; q.append(k)
    k = elegir(X[v], dia[v], vecinas); t = t_suma(X[v], dia[v]); s, ts = diferencia(F[v], dia[v]); d, td = diferencia((Z[:, k] - Z[:, 0])[v], dia[v]); an = pd.Series(F[v]).groupby(A[v]).sum(); n = int(np.isfinite(X[v, 0]).sum())
    r: dict[str, Any] = dict(ops=n, neto=Z[v, 0].sum() / max(n, 1), t_original=float(t[0]), elegida=k, t_elegida=float(t[k]), dentro=d, t_dentro=td, afuera=s, t_afuera=ts, anios_mas=int((an > 0).sum()), anios_menos=int((an < 0).sum()), anios_que_cambia=int(np.sum(np.array(q) > 0)))
    if (~v).sum() > 60: r |= dict(zip(("previo", "t_previo"), diferencia((Z[:, k] - Z[:, 0])[~v], dia[~v])))
    return r, pd.Series(F[v], index=dia[v])


def mercado_al_azar(sesiones: int = 1500, columnas: int = 400, pasos: int = 12, semilla: int = 0) -> Any:
    """Velas de un minuto sin memoria ni tendencia: acá ninguna regla puede ganar."""
    z = np.random.default_rng(semilla).choice([-.25, .25], (sesiones, columnas * pasos)).cumsum(1).reshape(sesiones, columnas, pasos) + 20000; O = np.c_[np.full(sesiones, 20000.0), z[:, :-1, -1]]; return SimpleNamespace(O=O, H=np.maximum(z.max(2), O), L=np.minimum(z.min(2), O), C=z[:, :, -1])


def operaciones_al_azar(M: Any, stop: float = .3, semilla: int = 1) -> pd.DataFrame:
    """Un lado al azar por sesión con stop y salida al final: la hora y el precio de salida son los reales."""
    g = np.random.default_rng(semilla); n, w = M.O.shape; a = float(np.mean(M.H.max(1) - M.L.min(1))); F = []
    for r in range(n):
        m, l = int(g.integers(5, w // 2)), float(g.choice([-1, 1])); e = M.O[r, m]; t = np.flatnonzero(l * ((M.L if l > 0 else M.H)[r, m:w - 5] - e) <= -stop * a); F.append((r, m, m + int(t[0]) if len(t) else w - 5, l, e, a, -stop if len(t) else l * (M.O[r, w - 5] - e) / a))
    return pd.DataFrame(F, columns=CAMPOS)


def prueba_neutra(variante: Callable[[Any, pd.DataFrame], np.ndarray], tope: float = 3.0, sesiones: int = 1500) -> float:
    """Corre `variante(M, operaciones)` en doce mercados al azar y devuelve el t de lo que gana bruto. Más de `tope` = mira el futuro, y no se usa."""
    R = [np.asarray(variante(M := mercado_al_azar(sesiones, semilla=s), preparar(M, operaciones_al_azar(M, semilla=s + 100))), float).reshape(sesiones, -1) for s in range(12)]; Z = np.concatenate(R); n = np.isfinite(Z).sum(0)
    with np.errstate(all="ignore"): t = np.nanmean(Z, 0) / np.nanstd(Z, 0) * np.sqrt(n)
    peor = float(np.nanmax(np.where(n >= 30, t, np.nan)))
    if peor > tope: raise VarianteInvalida(f"gana en un mercado al azar (t {peor:.1f}): mira el futuro")
    return peor
