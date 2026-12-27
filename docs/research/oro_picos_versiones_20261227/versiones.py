"""22 versiones de pico por delante. Uso: versiones.py <matrices> <salida.pkl>. Arma la tabla de 15 futuros × 10 momentos con un puntaje por versión."""
# K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente.
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parent / "picos_por_que_20261227"), str(AQ.parent / "metales_noche_picos_20261226")]
import noche as N
from prediccion import GR
B, M0, m = N.B, N.M0, N.m
# nombre: (minutos por vela, k, clase, sesiones atrás desde, hasta)
FR = {"giro 5m k6": (5, 6, 0, 5, 0), "giro 5m k24": (5, 24, 0, 5, 0), "giro 15m k2": (15, 2, 0, 5, 0), "giro 15m k4": (15, 4, 0, 5, 0), "giro 15m k8": (15, 8, 0, 5, 0), "giro 15m k16": (15, 16, 0, 5, 0), "giro 60m k2": (60, 2, 0, 5, 0), "giro 60m k4": (60, 4, 0, 5, 0), "giro de cierres": (15, 4, 1, 5, 0), "sin tocar": (15, 4, 2, 5, 0), "ya superado": (15, 4, 3, 5, 0), "rol cambiado": (15, 4, 4, 5, 0), "pegado a otro": (15, 2, 5, 5, 0), "con volumen": (15, 4, 6, 5, 0), "sólo de hoy": (15, 4, 0, 0, 0), "sólo previos": (15, 4, 0, 5, 1), "de 6 a 15 sesiones": (15, 4, 0, 15, 6)}
ZZ = {"zigzag 0,1": .1, "zigzag 0,2": .2, "zigzag 0,35": .35, "zigzag 0,5": .5}; VER = [*FR, *ZZ, "extremos de sesión"]; LIM = (.15, .25, .5)
# nombre: (desde, hasta y entrada, salida)
MOM = {"Asia": (None, None, "16:30"), "18:00 a 03:00": ("18:00", "03:00", "16:30"), "03:00 a 08:20": ("03:00", "08:20", "16:30"), "18:00 a 08:20": ("18:00", "08:20", "16:30"), "18:00 a 09:30": ("18:00", "09:30", "16:30"), "08:20 a 10:00": ("08:20", "10:00", "16:30"), "08:20 a 11:00": ("08:20", "11:00", "16:30"), "08:20 a 13:30": ("08:20", "13:30", "16:30"), "ayer, hasta 03:00": ("ayer", "18:05", "03:00"), "ayer, hasta 08:20": ("ayer", "18:05", "08:20")}


@njit(cache=True)
def cuenta(nv, q, e0, a, out):
    """Cuántos a 0,15/0,25/0,5 ATR y, para desempatar, cercanía; y el control de 0,5 a 0,75."""
    d = 9.
    for z in range(q):
        x = (nv[z] - e0) / a
        if x <= 0: continue
        if x < d: d = x
        for w, L in enumerate((.15, .25, .5)):
            if x <= L: out[w] += 1
        if .5 < x <= .75: out[3] += 1
    for w in range(3): out[w] += .5 / (1 + d)
    out[4] = d


@njit(cache=True)
def giros(h, l, c, v, u, cad, fila, ent, pe, g0, mi, k, cl, a0, b0):
    out = np.zeros((len(fila), 5)); nb = h.shape[1]
    for t in range(len(fila)):
        i = fila[t]
        if not cad[i]: out[t] = np.nan; continue
        n = (a0 - b0 + 1) * nb; H = np.empty(n); L = np.empty(n); V = np.empty(n); q = 0
        for s in range(i - a0, i - b0 + 1):
            for z in range(nb if s < i else int(ent[t]) // mi):
                if np.isfinite(h[s, z]) and np.isfinite(l[s, z]): H[q] = c[s, z] if cl == 1 else h[s, z]; L[q] = c[s, z] if cl == 1 else l[s, z]; V[q] = v[s, z]; q += 1
        g = g0[t]; X = H[:q].copy() if (g > 0) != (cl == 4) else -L[:q]; e0 = pe[t] * g
        if cl == 4: X = -L[:q] if g > 0 else H[:q].copy()
        med = np.median(V[:q]) if cl == 6 and q else 0.; nv = np.empty(q); n = 0
        for z in range(k, q - k):
            ok = True
            for y in range(1, k + 1):
                if X[z - y] >= X[z] or X[z + y] > X[z]: ok = False; break
            if not ok: continue
            if cl in (2, 3):
                s = z + k < q and X[z + 1:].max() > X[z]
                if s != (cl == 3): continue
            if cl == 6 and V[z] <= med: continue
            nv[n] = -X[z] if cl == 4 else X[z]; n += 1
        if cl == 5:
            y = nv[:n].copy(); r = 0
            for z in range(n):
                if np.sum(np.abs(y - y[z]) <= .05 * u[i]) > 1: nv[r] = y[z]; r += 1
            n = r
        cuenta(nv, n, e0, u[i], out[t])
    return out


@njit(cache=True)
def zigzag(h, l, u, cad, fila, ent, pe, g0, th):
    out = np.zeros((len(fila), 5)); nb = h.shape[1]
    for t in range(len(fila)):
        i = fila[t]
        if not cad[i]: out[t] = np.nan; continue
        nv = np.empty(6 * nb); n = 0; g = g0[t]; hi = -np.inf; lo = np.inf; sube = True; x = th * u[i]
        for s in range(i - 5, i + 1):
            for z in range(nb if s < i else int(ent[t]) // 15):
                if not np.isfinite(h[s, z]) or not np.isfinite(l[s, z]): continue
                A = h[s, z] if g > 0 else -l[s, z]; D = l[s, z] if g > 0 else -h[s, z]
                if sube:
                    if A > hi: hi = A
                    elif hi - D >= x: nv[n] = hi; n += 1; sube = False; lo = D
                else:
                    if D < lo: lo = D
                    elif A - lo >= x: sube = True; hi = A
        cuenta(nv, n, pe[t] * g, u[i], out[t])
    return out


def marcos(P):
    F = {}; n = len(P.u)
    for w in (5, 15, 60):
        a = P.H.shape[1] // w * w; r = lambda x: x[:, :a].reshape(n, -1, w)
        with np.errstate(all="ignore"): h, l = np.nanmax(r(P.H), 2), np.nanmin(r(P.L), 2)
        F[w] = (h, l, r(P.F)[:, :, -1].copy(), np.nansum(r(P.V), 2))
    return F


def puntajes(P, F, f, ent, pe, g):
    """{versión: [ops × 5]} — cuentas a 0,15/0,25/0,5, control 0,5–0,75 y distancia al más cercano, en la dirección g."""
    R = {}; c15 = np.array([i >= 15 and P.cont[i - 14:i + 1].all() for i in range(len(P.u))])
    for nm, (w, k, cl, a, b) in FR.items(): R[nm] = giros(*F[w], P.u, c15 if a == 15 else P.cad, f, ent, pe, g, w, k, cl, a, b)
    for nm, th in ZZ.items(): R[nm] = zigzag(F[15][0], F[15][1], P.u, P.cad, f, ent, pe, g, th)
    S = [];
    with np.errstate(all="ignore"):
        for a, b in ((0, m("02:00") - M0), (m("02:00") - M0, m("08:20") - M0), (m("08:20") - M0, 1380)): S.append((np.nanmax(P.H[:, a:b], 1), np.nanmin(P.L[:, a:b], 1)))
    o = np.zeros((len(f), 5))
    for t, i in enumerate(f):
        if not P.cad[i]: o[t] = np.nan; continue
        nv = np.concatenate([(A[i - 5:i] if g[t] > 0 else -D[i - 5:i]) for A, D in S]); nv = nv[np.isfinite(nv)]; cuenta(nv, len(nv), pe[t] * g[t], P.u[i], o[t])
    R["extremos de sesión"] = o; return R


def panel(s, d): M = B.Mkt(s, Path(d)); return N.Panel(s, M.O, M.H, M.L, M.C, M.V, M.u, M.ses, M.ok & np.isfinite(M.u), M.cont, None)


def senal(P, nm):
    """fila, minuto de entrada, lado del movimiento, minuto de salida."""
    a, b, fin = MOM[nm]; n = len(P.u); r = np.arange(n); fin = m(fin) - M0
    if nm == "Asia": f, j, l = N.madrugada(P); return f, j + 1, l, fin
    if a == "ayer": mv = np.r_[np.nan, (P.cl - P.F[:, 5])[:-1]] / P.u; mv[~P.cont] = np.nan; e = 5
    else: e = m(b) - M0; mv = (P.F[r, e - 1] - (P.F[r, m(a) - M0 - 1] if a != "18:00" else P.F[r, 1])) / P.u
    f = np.flatnonzero(P.ok & (np.abs(mv) > .3)); return f, np.full(len(f), e), np.sign(mv[f]).astype(np.int64), fin


def uno(a):
    s, d = a; P = panel(s, d); F = marcos(P); S = []
    for nm in MOM:
        f, e, g, fin = senal(P, nm)
        for sg in (1, -1):
            nada = np.full(len(f), np.nan); r = N.salir(P.O, P.H, P.L, P.C, P.u, f, e, sg * g, fin, np.full(len(f), .75), nada, 0., 0); r1 = N.salir(P.O, P.H, P.L, P.C, P.u, f, e + 5, sg * g, fin, np.full(len(f), .75), nada, 0., 0); k = np.isfinite(r[:, 0]) & P.cad[f]; c, _ = B.costo(s, r[k, 1] + M0, r[k, 2] + M0); T = pd.DataFrame(dict(sym=s, mom=nm, sigue=sg, dia=P.ses[f[k]], fila=f[k], ent=r[k, 1], pe=r[k, 3], g=g[k], bruto=r[k, 0], costo=c / P.u[f[k]], tarde=r1[k, 0]))
            if sg == 1: Q = puntajes(P, F, f[k], r[k, 1], r[k, 3], g[k].astype(np.int64))
            for v, q in Q.items():
                for w, L in enumerate(LIM): T[f"{v}|{L}"] = q[:, w]
                T[f"{v}|control"] = q[:, 3]; T[f"{v}|dist"] = q[:, 4]
            S.append(T)
    return pd.concat(S)


if __name__ == "__main__":
    with Pool(3) as p: T = pd.concat(p.imap_unordered(uno, [(s, sys.argv[1]) for g in GR.values() for s in g]), ignore_index=True)
    T["grupo"] = T.sym.map({s: g for g, l in GR.items() for s in l}); T = T.copy(); T[T.select_dtypes("float64").columns] = T.select_dtypes("float64").astype("float32"); T.to_pickle(sys.argv[2]); print(len(T), "filas", T.groupby("sym").size().to_dict()); x = T[(T.sym == "GC") & (T.mom == "Asia") & (T.sigue == 1)]; print("ORO Asia", len(x), "neto", (x.bruto - x.costo).mean().round(4))
