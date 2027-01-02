"""Campanas del perfil de volumen: aprende su forma y encuentra las que son muy buenas salvo por una mordida.

La mordida se define contra la campana que debería haber ahí: para cada pedazo, una regresión dice cuánto volumen pide el resto de la forma. Sin término fijo, así que da igual la escala.
Orden: `candidatas` → `alisar` → `rasgos` → `aprender` → `buscar`. «Buena» es el 1 % mejor: con el 10 % las propias buenas traen huecos y una mordida de 60 % no se distingue (medido el 2026-12-30). El modelo se guarda en un .npz chico (`guardar`, `abrir`)."""
# K68: no aplica — recibe volumen por precio de una sola sesión y un solo contrato.
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from numba import njit

N = 48                                                                  # casilleros de una campana
ANCHOS = (4, 5, 6, 8, 10, 12)
VENTANAS = np.array([(a, a + w) for w in ANCHOS for a in range(3, N - 3 - w + 1)])


@njit(cache=True)
def _picos(h: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Bordes de los pedazos (valles) y alto de cada pico. Junta los que casi no tienen valle entre medio."""
    n = len(h); P = [i for i in range(1, n - 1) if h[i] > h[i - 1] and h[i] >= h[i + 1]]
    if not P: return np.array([0, n]), np.array([0.])
    V = [P[i] + int(np.argmin(h[P[i]:P[i + 1] + 1])) for i in range(len(P) - 1)]
    while len(V):
        r = np.array([h[V[i]] / min(h[P[i]], h[P[i + 1]]) for i in range(len(V))]); i = int(np.argmax(r))
        if r[i] < .85 and len(V) < 8: break
        if h[P[i]] >= h[P[i + 1]]: P.pop(i + 1)
        else: P.pop(i)
        V.pop(i)
    return np.array([0] + V + [n]), np.array([h[p] for p in P])


@njit(cache=True)
def _suave(v: np.ndarray, s: float) -> np.ndarray:
    k = max(int(3 * s), 1); w = np.exp(-.5 * (np.arange(-k, k + 1) / s) ** 2); o = np.zeros(len(v))
    for i in range(len(v)):
        a, b = max(0, i - k), min(len(v), i + k + 1); u = w[a - i + k:b - i + k]; o[i] = (v[a:b] * u).sum() / u.sum()
    return o


@njit(cache=True)
def _llevar(v: np.ndarray, n: int) -> tuple[np.ndarray, float, float]:
    """Volumen por precio → `n` casilleros iguales entre los precios que dejan 1 % de cada lado. Devuelve también esos dos precios, en ticks desde el primero (borde izquierdo del tick)."""
    c = np.zeros(len(v) + 1); c[1:] = np.cumsum(v); t = c[-1]; e = np.arange(len(v) + 1).astype(np.float64); a = np.interp(np.array([.01 * t]), c, e)[0]; b = np.interp(np.array([.99 * t]), c, e)[0]
    q = np.interp(a + (b - a) * np.arange(n + 1) / n, e, c); return np.diff(q), a, b


@njit(cache=True)
def candidatas(v: np.ndarray, minimo: int = 24, parte: float = .4) -> tuple[np.ndarray, np.ndarray]:
    """Pedazos del perfil (o uniones de hasta cuatro vecinos) con `parte` del volumen o más y `minimo` precios o más. Devuelve formas [casos, N] que suman 1 y bordes [casos, 2] en ticks desde el primer precio."""
    F = np.zeros((40, N)); E = np.zeros((40, 2)); k = 0; tot = v.sum()
    if len(v) < minimo or tot <= 0: return F[:0], E[:0]
    B, _ = _picos(_suave(v, max(len(v) / 40, 1.)))
    for i in range(len(B) - 1):
        for j in range(i + 1, min(i + 5, len(B))):
            s = v[B[i]:B[j]]
            if len(s) < minimo or s.sum() < parte * tot or k >= 40: continue
            f, a, b = _llevar(s, N)
            if b - a < minimo * .8: continue
            F[k] = f / f.sum(); E[k, 0] = B[i] + a; E[k, 1] = B[i] + b; k += 1
    return F[:k], E[:k]


@njit(cache=True)
def _subida(x: np.ndarray) -> np.ndarray:
    """La curva creciente más parecida (mínimos cuadrados)."""
    y = np.zeros(len(x)); w = np.zeros(len(x)); k = 0
    for z in x:
        y[k] = z; w[k] = 1.; k += 1
        while k > 1 and y[k - 2] > y[k - 1]: y[k - 2] = (y[k - 2] * w[k - 2] + y[k - 1] * w[k - 1]) / (w[k - 2] + w[k - 1]); w[k - 2] += w[k - 1]; k -= 1
    o = np.zeros(len(x)); i = 0
    for j in range(k):
        for _ in range(int(w[j])): o[i] = y[j]; i += 1
    return o


@njit(cache=True)
def rasgos(F: np.ndarray) -> np.ndarray:
    """[casos, 3]: cuánto se aparta de subir a un solo pico y bajar (0 es perfecta), puntas contra el pico, y lugar del pico (0 a 1)."""
    R = np.zeros((len(F), 3))
    for i in range(len(F)):
        s = _suave(F[i], 1.); p = int(np.argmax(s)); u = np.concatenate((_subida(F[i, :p + 1]), _subida(F[i, p:][::-1])[::-1][1:])); R[i, 0] = np.abs(F[i] - u).sum(); R[i, 1] = max(F[i, :4].mean(), F[i, -4:].mean()) / s[p]; R[i, 2] = p / (len(s) - 1)
    return R


def alisar(F: np.ndarray, s: float = .7) -> np.ndarray:
    """Promedia cada casillero con sus vecinos (campana de `s` casilleros): saca los picos de un solo precio."""
    k = int(3 * s) + 1; w = np.exp(-.5 * (np.arange(-k, k + 1) / s) ** 2); p = np.pad(F, ((0, 0), (k, k))); G = sum(p[:, k + d:k + d + F.shape[1]] * w[d + k] for d in range(-k, k + 1)); return G / G.sum(1, keepdims=True)


def _bien(R: np.ndarray, puntas: float = .25) -> np.ndarray: return (R[:, 1] <= puntas) & (np.abs(R[:, 2] - .5) <= .22)


def sembrar(F: np.ndarray, R: np.ndarray, parte: float = .03) -> np.ndarray:
    """Las primeras campanas buenas: la `parte` que mejor sube y baja, con puntas flacas y pico hacia el medio."""
    q = _bien(R); m = min(int(parte * len(F)), q.sum()); z = np.where(q, R[:, 0], np.inf); return np.sort(np.argsort(z, kind="stable")[:m])


@dataclass
class Modelo:
    B: np.ndarray                   # [ventana, N]: volumen que el resto pide en cada pedazo
    media: np.ndarray; desvio: np.ndarray
    fino: np.ndarray                # [ventana, N, N]: lo mismo, casillero por casillero, para rellenar
    ve: np.ndarray                  # [ventana]: pedazos donde una campana buena tiene volumen a la vista (las puntas no)
    corte: float; nota: float

    def falta(self, F: np.ndarray) -> np.ndarray:
        """[casos, ventanas]: logaritmo de lo que el resto pide sobre lo que hay, en desvíos de las campanas buenas."""
        return (_razon(F, self.B) - self.media) / self.desvio

    def rellenar(self, F: np.ndarray, w: np.ndarray) -> np.ndarray:
        """La campana sin mordida: el pedazo `w` de cada caso, reemplazado por lo que pide el resto."""
        G = F.copy(); H = np.maximum(np.einsum("ijk,ik->ij", self.fino[w], F), 0); a = np.arange(N); m = (a >= VENTANAS[w, 0][:, None]) & (a < VENTANAS[w, 1][:, None]); G[m] = H[m]; return G / G.sum(1, keepdims=True)

    def calidad(self, F: np.ndarray) -> np.ndarray:
        """Desacuerdo medio entre cada pedazo de 6 y lo que pide el resto: menos es mejor campana."""
        q = VENTANAS[:, 1] - VENTANAS[:, 0] == 6; return np.abs(self.falta(F)[:, q]).mean(1)


def _razon(F: np.ndarray, B: np.ndarray) -> np.ndarray: c = np.cumsum(np.pad(F, ((0, 0), (1, 0))), 1); hay = c[:, VENTANAS[:, 1]] - c[:, VENTANAS[:, 0]]; return np.log(np.maximum(F @ B.T, 1e-4) / np.maximum(hay, 1e-4))


def ajustar(F: np.ndarray, freno: float = 1e-3) -> tuple[np.ndarray, np.ndarray]:
    """Por cada pedazo, cuánto volumen va ahí según lo de afuera (regresión sin término fijo, con lo de afuera llevado a sumar 1)."""
    B = np.zeros((len(VENTANAS), N)); T = np.zeros((len(VENTANAS), N, N))
    for i, (a, b) in enumerate(VENTANAS):
        o = np.r_[0:a, b:N]; s = F[:, o].sum(1, keepdims=True); x = F[:, o] / s; y = F[:, a:b] / s; g = x.T @ x; c = np.linalg.solve(g + freno * np.trace(g) / len(o) * np.eye(len(o)), x.T @ y); T[i][np.ix_(range(a, b), o)] = c.T; B[i, o] = c.sum(1)
    return B, T


def aprender(F: np.ndarray, R: np.ndarray, parte: float = .01, semilla: float = .03, vueltas: int = 4, falsas: float = .01, freno: float = 1e-3) -> tuple[Modelo, np.ndarray]:
    """Siembra con la `semilla` más prolija, aprende a completar, se queda con la `parte` mejor explicada y repite. Los errores normales y los cortes salen de la mitad de los casos que no ajustó. Devuelve el modelo y las campanas buenas elegidas."""
    k = sembrar(F, R, semilla); ok = _bien(R); n = min(int(parte * len(F)), len(k))
    if n < 200: raise ValueError(f"{n} campanas buenas: hacen falta 200 para aprender {len(VENTANAS)} pedazos")
    for v in range(vueltas + 1):
        a, b = k[::2], k[1::2]; B, T = ajustar(F[a], freno); d = _razon(F[b], B); p = F[k].mean(0); M = Modelo(B, d.mean(0), d.std(0), T, np.array([p[x:y].mean() * N >= .35 for x, y in VENTANAS]), 0., 0.)
        if v < vueltas: z = np.where(ok, M.calidad(F), np.inf); k = np.sort(np.argsort(z, kind="stable")[:n])
    M.corte = float(np.quantile(M.falta(F[b])[:, M.ve].max(1), 1 - falsas)); M.nota = float(np.quantile(M.calidad(F[b]), .9)); return M, k


def buscar(M: Modelo, F: np.ndarray, falta_minima: float = .5) -> dict[str, np.ndarray]:
    """Para cada caso, el pedazo al que más le falta: `falta` en desvíos, `hondo` (0 a 1), bordes en casilleros, calidad de la campana una vez rellena, y `mordida` si pasa el corte, falta al menos `falta_minima` del volumen y la rellena es de las buenas. El corte solo no alcanza: los errores normales se midieron en las mejores, y en campanas apenas comunes marcaba ruido (41 % en el caso armado de la prueba)."""
    z = np.where(M.ve, M.falta(F), -np.inf); w = z.argmax(1); G = M.rellenar(F, w); r = _razon(F, M.B)[np.arange(len(F)), w]; q = M.calidad(G); R = rasgos(G); f = z[np.arange(len(F)), w]
    h = 1 - np.exp(-r); return dict(falta=f, hondo=h, a=VENTANAS[w, 0], b=VENTANAS[w, 1], calidad=q, limpia=R[:, 0], llena=G, mordida=(f > M.corte) & (h >= falta_minima) & (q <= M.nota) & _bien(R))


def guardar(M: Modelo, archivo: Path) -> None: np.savez_compressed(archivo, B=M.B.astype(np.float32), media=M.media, desvio=M.desvio, fino=M.fino.astype(np.float32), ve=M.ve, corte=M.corte, nota=M.nota)


def abrir(archivo: Path) -> Modelo: d: Any = np.load(archivo); return Modelo(d["B"].astype(float), d["media"], d["desvio"], d["fino"].astype(float), d["ve"], float(d["corte"]), float(d["nota"]))
