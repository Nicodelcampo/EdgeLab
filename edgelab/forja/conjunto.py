"""Modo conjunto: cada regla se puntúa en todos los mercados a la vez, y las que sirven forman un voto por mercado y vela.

Mercado por mercado, la mejor de miles de variantes es casi siempre suerte. La misma regla en dieciséis mercados junta mucha más evidencia. Se puntúa en
bruto (cada clase de activo pesa igual) porque el voto se usa como filtro de operaciones que ya pagan su costo. Se elige sólo con el taller; el examen se
guarda aparte. Al lado corre siempre el doble falso: la misma regla con señales y factores de otra sesión.
"""
from __future__ import annotations

import json
import time
import zlib
from pathlib import Path

import numba as nb
import numpy as np

from .carrera import NF, Pista, ajustada, condiciones, nombre
from .datos import CLASE, MERCADOS, presentes, vix
from .panel import FAMILIAS, VENTANAS, Base, Panel, jugar, senales, sortear

HOGAR = {"IDX": "NY", "MET": "COMEX", "ENE": "COMEX", "BON": "COMEX", "FX": "LON"}
NC = 1 + 4 * NF                                   # siempre, o una condición
GIROS = (47, 109, 151, 211, 307, 401)              # sesiones que se corre el doble falso
CORTE = 2.5                                        # t conjunta de taller para guardar una regla
VOTO = dict(t=3., umbral=.5)                       # fijado el 2026-12-23, antes de juntar más reglas


class Mesa:
    """Todos los mercados disponibles, cada uno en su ventana principal."""

    def __init__(z, origen, cache, solo=None, costo=None):
        z.hay = presentes(origen); z.B = {m: Base(m, origen, cache) for m in z.hay}; vx = vix(origen)
        z.Z = {m: Pista(Panel(z.B[m], VENTANAS[HOGAR[CLASE[m]]], z.B, vx), (costo or {}).get(m, 0.)) for m in (solo or z.hay)}
        parte = lambda p: np.unique(np.concatenate([b.ses[b.parte == p] // 100 for b in z.B.values()])); z.taller = parte(1); z.Y = np.union1d(z.taller, parte(2)); z.et = np.isin(z.Y, z.taller)

    def puntuar(z, q: dict, r: int = 0, minimo: float = 30.) -> dict:
        """t conjunta mensual de la regla sola y con cada condición. Al revés también vale: es la misma regla con el lado cambiado."""
        ms = [m for m in MERCADOS if m in z.Z]; clases = sorted({CLASE[m] for m in ms}); U = np.zeros((len(z.Y), NC)); N = np.zeros((len(ms), NC)); h = 0
        for a, m in enumerate(ms):
            x = z.Z[m]; d, k, s, g, p = jugar(x.P, q, x.P.B.parte > 0, senales(x.P, q), x.fuente(r)); h = zlib.crc32(np.ascontiguousarray(d).tobytes() + np.ascontiguousarray(k).tobytes() + np.ascontiguousarray(s).tobytes(), h)
            if not len(d): continue
            C = condiciones(p); ym = np.searchsorted(z.Y, x.ym[d]); o = np.argsort(ym, kind="stable"); u, i = np.unique(ym[o], return_index=True); U[u] += np.add.reduceat((C * g[:, None])[o], i, 0) / sum(CLASE[y] == CLASE[m] for y in ms); N[a] = C[z.et[ym]].sum(0)
        n = N.sum(0); t = lambda X: X.mean(0) / np.maximum(X.std(0, ddof=1), 1e-9) * len(X) ** .5; T = np.where(n >= minimo * z.et.sum(), ajustada(t(U[z.et]), int(z.et.sum())), 0.); j = int(np.abs(T).argmax()); s = 1 if T[j] >= 0 else -1
        return dict(j=j, cond=nombre(j), s=s, t=round(float(abs(T[j])), 3), examen=round(float(s * t(U[~z.et])[j]), 3), ops=round(float(n[j] / z.et.sum()), 1), huella=h, clases=len(clases))


def tanda(origen, cache, salida, semilla: int, n: int, hasta: float) -> dict:
    """Puntúa reglas reales y falsas de a pares hasta que se acabe el tiempo. Guarda todas las cuentas, y la ficha sólo de las que pasan el corte."""
    z = Mesa(origen, cache); g = np.random.default_rng([semilla, n, 83]); i = 0
    with Path(salida).open("a", encoding="utf8") as fh:
        while time.time() < hasta:
            q = sortear(FAMILIAS[(i + n * 4) % len(FAMILIAS)], g); r = GIROS[i % len(GIROS)]; i += 1
            for giro in (0, r):
                o = z.puntuar(q, giro); fh.write(json.dumps(dict(giro=giro, mercados=len(z.hay), **o, **(dict(q=q) if o["t"] >= CORTE else {}))) + "\n")
            fh.flush()
    return dict(reglas=i)


# ---------------------------------------------------------------- voto
@nb.njit(cache=False)
def _fin(A, X, atr, b0, K, st, hz, tr, d, k0, pos):
    """Última vela en que la operación sigue abierta, con las mismas reglas de salida que `panel.operar`."""
    r = np.zeros(len(d), np.int64)
    for i in range(len(d)):
        e = d[i]; a = atr[e]; p = pos[i]; fr = A[e, b0 + k0[i] + 1, 0] - p * st * a; r[i] = K - 1
        for k in range(k0[i] + 1, K):
            h, l, c = A[e, b0 + k, 1], A[e, b0 + k, 2], A[e, b0 + k, 3]
            if c != c: continue
            if k > k0[i] + 1 and (X[e, k - 1] == -p or k - k0[i] > hz): r[i] = k - 1; break
            if (p > 0 and l <= fr) or (p < 0 and h >= fr): r[i] = k; break
            if tr > 0 and p * (c - fr) > tr * a: fr = c - p * tr * a
    return r


@nb.njit(cache=False)
def _pegar(H, d, k0, s, fin, v):
    for i in range(len(d)):
        for k in range(k0[i] + 1, fin[i] + 1): H[d[i], k] += s[i] * v


def abiertas(x: Pista, reglas: list[dict], r: int | None = None) -> np.ndarray:
    """[sesión, vela]: suma de los lados abiertos de todas las reglas. El valor de la vela k se conoce al cierre de la k-1."""
    P = x.P; H = np.zeros(P.c.shape, "float32"); y = np.sign(P.c - P.vw); cruce = np.where(y == np.c_[np.zeros(len(y)), y[:, :-1]], y, 0).astype("int8")
    for w in reglas:
        q = w["q"]; f = x.fuente(w["giro"] if r is None else r); d, k, s, _, p = jugar(P, q, P.B.parte > 0, senales(P, q), f); v = condiciones(p)[:, w["j"]] > 0; d, k, s = d[v], k[v], s[v]
        X = cruce if q["sale"] == "vwap" else np.zeros_like(cruce); X = X if f is None else X[f]; _pegar(H, d, k, s.astype("float64"), _fin(P.B.A, X, P.atr, P.b0, P.K, q["st"], q["hz"], .75 * q["st"] if q["sale"] == "arrastre" else 0., d, k, s), w["s"])
    return H


def voto(x: Pista, reglas: list[dict], r: int | None = None) -> np.ndarray:
    """`abiertas` en su escala del taller: 1 = un desvío."""
    H = abiertas(x, reglas, r); return H / (float(np.sqrt(np.nanmean(H[x.P.B.parte == 1] ** 2))) + 1e-9)


def distintas(filas: list[dict], minimo: float) -> dict[str, list[dict]]:
    """Reglas que pasan el corte, reales y falsas, sin las que hacen exactamente las mismas operaciones."""
    out = dict(real=[], falso=[]); ya = set()
    for w in sorted((w for w in filas if w["t"] >= minimo and "q" in w), key=lambda w: -w["t"]):
        c = (w["giro"] > 0, w["huella"], w["j"])
        if c not in ya: ya.add(c); out["falso" if w["giro"] else "real"].append(w)
    return out


def resumen(filas: list[dict]) -> dict:
    """Real contra falso: cuántas pasan cada corte y cómo les va en los meses que no eligieron."""
    out = dict(reglas=sum(not w["giro"] for w in filas))
    for c in (2.5, 3., 3.5, 4.): out[str(c)] = {n: dict(n=len(v), examen=round(float(np.mean([w["examen"] for w in v])), 2) if v else None, positivas=round(float(np.mean([w["examen"] > 0 for w in v])), 2) if v else None) for n, v in distintas(filas, c).items()}
    return out
