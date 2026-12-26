"""Rasgos de perfil de volumen de 1, 5 y 20 sesiones y sus controles sin volumen, sobre las operaciones de filtros_indicadores_20261226. Uso: medir.py <carpeta con T_*.parquet> <salida> | medir.py --control"""
# K68: ajusta — los perfiles de varios días se arman sobre `precio − corrimiento` (edgelab.sdk.filtros) y la sesión del empalme queda vacía.
from __future__ import annotations

import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

from edgelab.sdk import filtros as FI
from edgelab.sdk import senales as Q
from edgelab.sdk.senales import M0, Mercado, ancho_sesion

VENTANAS = (1, 5, 20); MINIMO = {1: 1, 5: 5, 20: 15}


@njit(cache=True)
def _area(h):
    """(casillero más operado, primero y último del área del 70 %)."""
    k = int(h.argmax()); a = z = k; s = h[k]; tot = h.sum(); n = len(h)
    while s < 0.7 * tot:
        ab = h[a - 1] if a > 0 else -1.0; ar = h[z + 1] if z < n - 1 else -1.0
        if ar >= ab: z += 1; s += ar
        else: a -= 1; s += ab
    return k, a, z


@njit(cache=True)
def _histogramas(X, V, base, paso, n):
    """Volumen y minutos por escalón de precio de cada sesión."""
    A = np.zeros((X.shape[0], n)); B = np.zeros((X.shape[0], n))
    for i in range(X.shape[0]):
        for j in range(X.shape[1]):
            if np.isfinite(X[i, j]): k = min(max(int((X[i, j] - base) / paso), 0), n - 1); A[i, k] += V[i, j]; B[i, k] += 1
    return A, B


def compuestos(M: Mercado, u: np.ndarray):
    """Por sesión `i` y ventana `w`: (más operado, piso, techo) con volumen, con tiempo y con el rango, usando sólo sesiones ANTERIORES a `i`. Precios corridos."""
    c = FI.corrimiento(M); X = (M.H + M.L + M.C) / 3 - c[:, None]; hi, lo = np.nanmax(X, 1), np.nanmin(X, 1); n = len(X); V = np.nan_to_num(M.V); tramo = np.cumsum(~M.contigua); R = {(k, w): np.full((3, n), np.nan) for k in ("volumen", "tiempo", "rango") for w in VENTANAS}; dens = {w: [None] * n for w in VENTANAS}
    for i in range(1, n):
        if M.empalme[i] or not np.isfinite(u[i]): continue
        for w in VENTANAS:
            a = max(i - w, 0)
            while a < i and tramo[a] != tramo[i]: a += 1
            if i - a < MINIMO[w]: continue
            b0, b1 = np.nanmin(lo[a:i]), np.nanmax(hi[a:i]); paso = max(0.02 * u[i], (b1 - b0) / 2000)
            if not b1 > b0: continue
            m = int((b1 - b0) / paso) + 1; A, B = _histogramas(X[a:i], V[a:i], b0, paso, m); suave = np.ones(3) / 3
            for k, h in (("volumen", A.sum(0)), ("tiempo", B.sum(0))):
                if h.sum() <= 0: continue
                g = np.convolve(h, suave, "same") if m >= 3 else h; q, p, t = _area(g); R[k, w][:, i] = b0 + (q + .5) * paso, b0 + p * paso, b0 + (t + 1) * paso
                if k == "volumen": dens[w][i] = (b0, paso, g / (g[g > 0].mean()))
            R["rango", w][:, i] = (b0 + b1) / 2, b0 + 0.15 * (b1 - b0), b1 - 0.15 * (b1 - b0)
    return c, R, dens


@njit(cache=True)
def _hoy(X, V, i, j, u):
    """Más operado de la sesión en curso con las velas anteriores a la de entrada; hace falta una hora de velas."""
    r = np.full(len(i), np.nan)
    for t in range(len(i)):
        x = X[i[t], :j[t]]; ok = np.isfinite(x); y = x[ok]; v = V[i[t], :j[t]][ok]
        if len(y) < 60: continue
        b = y.min(); paso = 0.02 * u[t]; h = np.zeros(int((y.max() - b) / paso) + 1)
        for q in range(len(y)): h[int((y[q] - b) / paso)] += v[q]
        if h.sum() > 0: r[t] = b + (h.argmax() + .5) * paso
    return r


@njit(cache=True)
def _intactos(poc, tramo, emp, H, L, i, j, p, s, u, vida):
    """Distancia al precio más operado diario sin volver a tocar más cercano, adelante y atrás (2 = no hay), de las últimas `vida` sesiones."""
    R = np.full((len(i), 2), 2.0); m = H.shape[1]
    for t in range(len(i)):
        if emp[i[t]]: R[t] = np.nan; continue
        mx = -np.inf; mn = np.inf                                                        # máximo y mínimo entre el cierre de aquella sesión y la entrada
        for q in range(j[t]):
            if np.isfinite(H[i[t], q]): mx = max(mx, H[i[t], q]); mn = min(mn, L[i[t], q])
        for d in range(i[t] - 1, max(i[t] - 1 - vida, -1), -1):
            if tramo[d] != tramo[i[t]]: break
            x = poc[d]
            if np.isfinite(x) and not (mn <= x <= mx):
                z = s[t] * (x - p[t]) / u[t]
                if z > 0: R[t, 0] = min(R[t, 0], z)
                else: R[t, 1] = min(R[t, 1], -z)
            for q in range(m):
                if np.isfinite(H[d, q]): mx = max(mx, H[d, q]); mn = min(mn, L[d, q])
    return R


def rasgos(M: Mercado, T: pd.DataFrame) -> pd.DataFrame:
    uu = ancho_sesion(M); c, R, dens = compuestos(M, uu); i = np.searchsorted(M.ses, T.ses.to_numpy()); j = T.m_ent.to_numpy(int) - M0; s, u = T.lado.to_numpy(float), T.u.to_numpy(float); p = T.p_ent.to_numpy(float) - c[i]; F = {}
    for (k, w), Z in R.items():
        poc, a, b = Z[:, i]; F[f"{k}_{w}:centro"] = s * (p - poc) / u; F[f"{k}_{w}:falta_al_borde"] = np.where(s > 0, b - p, p - a) / u; F[f"{k}_{w}:afuera"] = np.where(p > b, s, np.where(p < a, -s, 0.0)) + 0 * poc
        F[f"{k}_{w}:ancho_area"] = (b - a) / u
    for x, y in ((1, 5), (1, 20), (5, 20)): F[f"volumen_migra_{x}_{y}:centro"] = s * (R["volumen", x][0] - R["volumen", y][0])[i] / u
    F["volumen_acuerdo:cuantos_debajo"] = sum(np.sign(F[f"volumen_{w}:centro"]) for w in VENTANAS)
    for w in (5, 20):
        aca, ade, atr = (np.full(len(T), np.nan) for _ in range(3))
        for t in range(len(T)):
            q = dens[w][i[t]]
            if q is None: continue
            b0, paso, h = q; k = int(np.floor((p[t] - b0) / paso)); m = max(int(0.25 * u[t] / paso), 1); g = lambda a, b: h[max(a, 0):max(b, 0)].sum() / m; aca[t] = h[k] if 0 <= k < len(h) else 0.0; ar, ab = g(k + 1, k + 1 + m), g(k - m, k); ade[t], atr[t] = (ar, ab) if s[t] > 0 else (ab, ar)
        F[f"volumen_nodo_{w}:en_el_precio"] = aca; F[f"volumen_nodo_{w}:adelante"] = ade; F[f"volumen_nodo_{w}:atras"] = atr; F[f"volumen_nodo_{w}:balance"] = atr - ade
    poc1 = np.r_[R["volumen", 1][0][1:], np.nan]; X = (M.H + M.L + M.C) / 3 - c[:, None]; Z = _intactos(poc1, np.cumsum(~M.contigua), M.empalme, M.H - c[:, None], M.L - c[:, None], i, j, p, s, u, 20); F["volumen_intactos:adelante"], F["volumen_intactos:atras"] = Z.T
    hoy = _hoy(X, np.nan_to_num(M.V), i, j, u); F["volumen_hoy:centro"] = s * (p - hoy) / u; F["volumen_hoy:contra_ayer"] = s * (hoy - R["volumen", 1][0][i]) / u; return pd.DataFrame(F, index=T.index).astype(np.float32)


def mercado(a) -> str:
    sym, ent, sal = a; t0 = time.time(); M = Q.cargar(sym); T = pd.read_parquet(f"{ent}/T_{sym}.parquet"); X = rasgos(M, T); X.to_parquet(f"{sal}/X_{sym}.parquet"); y = pd.read_parquet(f"{ent}/X_{sym}.parquet", columns=["PERFIL:poc_de_ayer"]).iloc[:, 0]
    return f"{sym}: {len(T)} operaciones, {X.shape[1]} rasgos, con perfil de 20: {X['volumen_20:centro'].notna().mean():.0%}; igual al de ayer de la librería: correlación {X['volumen_1:centro'].corr(y):.3f}; {time.time() - t0:.0f} s"


def control() -> None:
    """Cambia el futuro y corre el contrato en datos reales: los rasgos no se tienen que mover."""
    M = Q.cargar("NQ"); u = ancho_sesion(M); r = np.random.default_rng(5); lim = M.contigua & ~M.empalme & np.isfinite(u); e = np.flatnonzero(M.empalme & (np.arange(len(u)) > 300)); f = []
    ses = np.unique(np.r_[r.choice(np.flatnonzero(lim)[300:], 60), e[:20] + 1, e[:20] + 7]); ses = ses[(ses < len(u)) & lim[np.minimum(ses, len(u) - 1)]]
    for i in ses: f += [(M.ses[i], j + M0, M.O[i, j], s, u[i]) for j in (0, 5, 300, 930, 1200) for s in (1., -1.) if np.isfinite(M.O[i, j])]
    T = pd.DataFrame(f, columns=["ses", "m_ent", "p_ent", "lado", "u"]); A = rasgos(M, T); peor = 0.0; n = 0
    for i in ses[::9]:
        for j in (0, 300, 1200):
            q = (T.ses == M.ses[i]) & (T.m_ent == j + M0)
            if not q.any(): continue
            N = Mercado(M.sym, M.ses, M.bloque, M.contigua, M.empalme, *(x.copy() for x in (M.O, M.H, M.L, M.C)), M.S, M.V.copy())
            for x in (N.O, N.H, N.L, N.C): x[i, j:] *= 1.05; x[i + 1:] *= 0.8
            N.O[i, j] = M.O[i, j]; N.V[i, j:] *= 7; N.V[i + 1:] *= 7; B = rasgos(N, T[q]); assert (A[q].isna() == B.isna()).all().all(); peor = max(peor, float(np.nanmax(np.abs(A[q] - B)))); n += 1
    k = int(e[5]); S = M.S.copy(); S["c_crudo"] = S.c_crudo + np.where(np.arange(len(u)) >= k, 500.0, 0.0); N = Mercado(M.sym, M.ses, M.bloque, M.contigua, M.empalme, *(np.where(np.arange(len(u))[:, None] >= k, x + 500.0, x) for x in (M.O, M.H, M.L, M.C)), S, M.V); Z = T[(T.ses > M.ses[k]) & (T.ses <= M.ses[k + 25])]; W = Z.assign(p_ent=Z.p_ent + 500.0); d = float(np.nanmax(np.abs(rasgos(M, Z) - rasgos(N, W)))); print(f"futuro cambiado {n} veces: mayor diferencia {peor:.6f}; otro salto de contrato, {len(Z)} operaciones: {d:.4f}"); assert peor < 1e-4 and d < 0.05


if __name__ == "__main__":
    if sys.argv[1] == "--control": control(); sys.exit()
    with ProcessPoolExecutor(3) as ex:
        for x in ex.map(mercado, [(f.stem[2:], sys.argv[1], sys.argv[2]) for f in sorted(Path(sys.argv[1]).glob("T_*.parquet"), key=lambda f: -f.stat().st_size)]): print(x, flush=True)
