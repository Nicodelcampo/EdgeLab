"""Entradas a zonas del perfil de volumen armado con velas M1. Uso: eventos.py <matrices> <carpeta> <chica|grande>. Sólo DESC; matrices de `momentum_con_motivo_20261226/base.py`."""
# K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente.
import sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parent / "momentum_con_motivo_20261226"), str(AQ.parents[2])]
import base as B
from edgelab import costos
M0 = B.M0; Z = 16; MERC = ("ES", "NQ", "YM", "RTY", "EMD", "GC", "SI", "HG", "CL", "NG", "ZN", "ZB", "6E", "6B", "6J")
# nombre: tramos (sesión del perfil relativa a hoy, desde, hasta, primera entrada, última entrada), en minutos de la sesión
PERF = {"mañana": [(0, 570, 690, 690, 945)], "noche": [(0, -360, 570, 570, 945)], "ayer": [(-1, 570, 960, -355, 945)],
        "120 min": [(0, a - 120, a, a, min(a + 60, 945)) for a in range(-240, 945, 60)], "240 min": [(0, a - 240, a, a, min(a + 120, 945)) for a in range(-120, 945, 120)]}
GRANDE = {"5 días": [(-1, -360, 1015, -355, 945)], "20 días": [(-1, -360, 1015, -355, 945)]}
ESC = {"chica": (PERF, 1, 10, (10, 30, 60, 120), 120), "grande": (GRANDE, 0, 60, (30, 120, 240, 1400), 1400)}   # perfiles, sesiones del perfil (0: las del nombre), espera, salidas, tope con niveles
COL = ["fila", "j", "lado", "w", "d", "df", "db", "t", "tf", "tb", "s", "sf", "sb", "poc", "poc_t", "poc_s", "dir", "orden", "hondo", "av10", "av3", "paso", "prof", "ent", "pe", "b1", "b2", "b3", "b4", "bniv", "jniv", "zona"]


@njit(cache=True)
def repartir(h, l, v, base, w, bor, D):
    """Suma `v` de cada vela repartida pareja entre sus ticks, por zona."""
    for k in range(len(h)):
        if not np.isfinite(h[k]) or not np.isfinite(v[k]): continue
        n = h[k] - l[k] + 1
        for z in range(max(0, int((l[k] - base) / w) - 1), Z):
            if bor[z] > h[k]: break
            x = min(h[k] + 1, bor[z + 1]) - max(l[k], bor[z])
            if x > 0: D[z] += v[k] * x / n


@njit(cache=True)
def niveles(O, H, L, C, i, e, fin, g, st, ob):
    """Sale en stop u objetivo, lo que toque primero; si la vela toca los dos, stop."""
    ul = np.nan; ju = e
    for q in range(e, fin + 1):
        if not np.isfinite(O[i, q]): continue
        if q > e and g * (O[i, q] - st) <= 0: return O[i, q], q
        if (g > 0 and L[i, q] <= st) or (g < 0 and H[i, q] >= st): return st, q
        if (g > 0 and H[i, q] > ob) or (g < 0 and L[i, q] < ob): return ob, q
        ul = C[i, q]; ju = q
    return ul, ju


@njit(cache=True)
def recorrer(O, H, L, C, V, F, ok, cont, dd, a0, a1, e0, e1, cierre, minimo, dias, espera, h1, h2, h3, h4, tope):
    """Precios en ticks. Una fila por entrada a una zona desde la vecina que pueda servir a alguna regla o control."""
    m = 0; S = np.empty((4096, 32), np.float32); n, nc = O.shape; p = np.zeros(Z); t = np.zeros(Z); s = np.zeros(Z); bor = np.zeros(Z + 1); ult = np.zeros((Z, 2), np.int64); cu = np.zeros((Z, 2), np.int64); ho = np.zeros((Z, 2))
    for i in range(dias, n):
        if not ok[i] or not cont[i]: continue
        if dias > 1 and not cont[i - dias + 1:i + 1].all(): continue
        r = i + dd; hi = -np.inf; lo = np.inf; vis = 0; ab = np.nan; ci = np.nan
        for x in range(r - dias + 1, r + 1):
            for k in range(a0, a1):
                if np.isfinite(C[x, k]):
                    hi = max(hi, H[x, k]); lo = min(lo, L[x, k]); vis += 1; ci = C[x, k]
                    if not np.isfinite(ab): ab = O[x, k]
        if vis < minimo * (a1 - a0) * dias: continue
        w = (hi - lo + 1) / Z
        if w < 2: continue
        for z in range(Z + 1): bor[z] = lo + np.ceil(z * w)
        p[:] = 0; t[:] = 0; s[:] = 0; previo = r - dias >= 0 and cont[r - dias + 1:r + 1].all()
        for x in range(r - dias + 1, r + 1):
            repartir(H[x, a0:a1], L[x, a0:a1], V[x, a0:a1], lo, w, bor, p); repartir(H[x, a0:a1], L[x, a0:a1], np.ones(a1 - a0), lo, w, bor, t)
            if previo: repartir(H[x, a0:a1], L[x, a0:a1], V[x - 1, a0:a1], lo, w, bor, s)
        if p.sum() <= 0: continue
        pp = p.argmax(); pt = t.argmax(); ps = s.argmax() if s.sum() > 0 else -1; p /= p.mean(); t /= t.mean()
        if s.sum() > 0: s /= s.mean()
        di = np.sign(ci - ab) if abs(ci - ab) >= .5 * (hi - lo) else 0.
        ult[:] = -10**6; cu[:] = 0; ho[:] = -1.; ant = np.nan
        if e0 > 0 and np.isfinite(F[i, e0 - 1]): ant = F[i, e0 - 1]
        for j in range(e0, e1):
            c = C[i, j]
            if not np.isfinite(c): continue
            if not np.isfinite(ant): ant = c; continue
            z = int(np.floor((c - lo) / w)); za = int(np.floor((ant - lo) / w)); ant = c
            if z < 1 or z > Z - 2 or abs(z - za) != 1: continue
            g = z - za; q = 0 if g > 0 else 1
            if j - ult[z, q] < espera: continue
            ult[z, q] = j; cu[z, q] += 1; viejo = ho[z, q]
            # qué hizo este intento durante la espera: sólo lo usa el próximo, que llega cuando ya pasó
            f = (c - lo) / w - z; prof = f if g > 0 else 1 - f; mx = prof; paso = 0
            for k in range(j + 1, min(j + espera + 1, nc)):
                if not np.isfinite(C[i, k]): continue
                y = (C[i, k] - lo) / w - z; y = y if g > 0 else 1 - y
                if y >= 1: paso = 1; break
                if y < 0: paso = -1; break
                mx = max(mx, y)
            if cu[z, q] == 1: ho[z, q] = 1. if paso == 1 or mx >= .5 else 0.
            v1 = 0 < p[z] < .5 or 0 < t[z] < .5 or 0 < s[z] < .5; ha = np.sign(pp - z) == g
            if not v1 and not (ha and .5 <= p[z] < 1.5 and (p[z + g] >= 1.5 or viejo >= 0 or j % 3 == 0)) and not (np.sign(pp - z) == -g and p[z] < 1.5 and p[z - g] >= 1.5): continue
            e = -1
            for k in range(j + 1, min(j + 6, nc)):
                if np.isfinite(O[i, k]): e = k; break
            if e < 0: continue
            pe = O[i, e]; u = w; fz = cierre if j < cierre else nc - 5; ob = lo + (pp + .5) * w if ha else pe + 3 * g * w; st = lo + ((za if g > 0 else za + 1)) * w
            if g * (ob - pe) <= 0: ob = pe + g * w
            if g * (pe - st) <= 0: st = pe - g * w
            x, jx = niveles(O, H, L, C, i, e, min(fz, e + tope), g, st, ob)
            fila = np.array([i, j, g, w, p[z], p[z + g], p[z - g], t[z], t[z + g], t[z - g], s[z], s[z + g], s[z - g], (pp - z) * g, (pt - z) * g, (ps - z) * g if ps >= 0 else 0, di * g, cu[z, q], viejo,
                      g * (F[i, min(j + 10, nc - 1)] - c) / w, g * (F[i, min(j + 3, nc - 1)] - c) / w, paso, prof, e, pe, g * (F[i, min(e + h1 - 1, fz)] - pe), g * (F[i, min(e + h2 - 1, fz)] - pe), g * (F[i, min(e + h3 - 1, fz)] - pe), g * (F[i, min(e + h4 - 1, fz)] - pe), g * (x - pe), jx, z], np.float32)
            if m == len(S): N = np.empty((2 * m, len(fila)), np.float32); N[:m] = S; S = N
            S[m] = fila; m += 1
    return S[:m]


def mercado(x):
    sym, d, corta, sal, esc = x; PF, dias, espera, HS, tope = ESC[esc]; M = B.Mkt(sym, Path(d)); tk = costos.tick_size(sym); r = lambda X: np.rint(np.asarray(X, float) / tk); O, H, L, C, F = (r(getattr(M, k)) for k in "OHLCF"); V = np.asarray(M.V, float); ok = M.ok & np.isfinite(M.u); T = []
    if corta: ok = ok & (M.ses % 10000 // 100 == 3)
    for nom, tr in PF.items():
        for dd, a0, a1, e0, e1 in tr:
            S = recorrer(O, H, L, C, V, F, ok, M.cont, dd, a0 - M0, a1 - M0, e0 - M0, e1 - M0, 955 - M0, .7 if dias else .5, dias or int(nom.split()[0]), espera, *HS, tope)
            if len(S): T.append(pd.DataFrame(S, columns=COL).assign(perfil=nom))
    T = pd.concat(T, ignore_index=True); i = T.fila.to_numpy(np.int64); u = M.u[i] / tk; en = T.ent.to_numpy() + M0; fz = np.where(T.j < 955 - M0, 955, 1375)
    for z, h in enumerate(HS, 1): T[f"c{z}"] = (B.costo(sym, en, np.minimum(en + h, fz))[0] / tk / u).astype(np.float32); T[f"b{z}"] = (T[f"b{z}"] / u).astype(np.float32)
    k, est = B.costo(sym, en, T.jniv.to_numpy() + M0); T["cniv"] = (k / tk / u).astype(np.float32); T["bniv"] = (T.bniv / u).astype(np.float32); T["wu"] = (T.w / u).astype(np.float32)
    T["fecha"] = M.ses[i].astype(np.int32); T["min"] = (T.j + M0).astype(np.int16); T["sym"] = sym; T["est"] = est
    T = T.drop(columns=["fila", "jniv", "pe", "ent", "j"]); T["perfil"] = T.perfil.astype("category")
    if sal: T.to_parquet(Path(sal) / f"{sym}.parquet"); return sym, len(T), T.groupby("perfil", observed=True).agg(n=("lado", "size"), ancho=("wu", "median"), costo=("c1", "median"))
    return T


if __name__ == "__main__":
    t0 = time.time(); esc = sys.argv[3]; Path(sys.argv[2]).mkdir(parents=True, exist_ok=True)
    with Pool(4) as p: R = p.map(mercado, [(s, sys.argv[1], False, sys.argv[2], esc) for s in MERC], chunksize=1)
    print(sum(r[1] for r in R), "eventos", round(time.time() - t0), "s"); print(pd.concat({r[0]: r[2] for r in R}).round(4).to_string())
