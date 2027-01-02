"""¿El pico atrae y acelera? Nivel verdadero contra nivel falso a la misma distancia, en 15 futuros. Uso: iman.py <matrices>."""
# K68: ajusta — matrices con el salto de contrato quitado.
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parent / "metales_noche_picos_20261226")]
import noche as N
B, M0 = N.B, N.M0


@njit(cache=True)
def mirar(H, L, F, h, l, u, cad, ok, horas, k, sem, tk):
    """Cada hora de decisión y lado: distancia al pico más cercano (0,05 a 0,6 ATR); el falso es el de otra sesión puesto a esa distancia y redondeado al tick. ¿Lo toca en 2 h? Y avance 60 min tras el cruce."""
    np.random.seed(sem); S = []; nb = h.shape[1]; n = len(u); D = np.zeros(4096); nd = 0
    for i in range(5, n):
        if not cad[i] or not ok[i] or not np.isfinite(u[i]): continue
        for j0 in horas:
            p = F[i, j0 - 1]
            if not np.isfinite(p): continue
            X0 = np.empty(6 * nb); Y0 = np.empty(6 * nb); q = 0
            for s in range(i - 5, i + 1):
                for z in range(nb if s < i else j0 // 15):
                    if np.isfinite(h[s, z]) and np.isfinite(l[s, z]): X0[q] = h[s, z]; Y0[q] = -l[s, z]; q += 1
            for g in (1, -1):
                X = X0 if g > 0 else Y0; e = g * p; dr = np.nan; top = -np.inf; m = 0; giros = np.zeros(400)
                for z in range(q): top = max(top, X[z])
                for z in range(k, q - k):
                    x = X[z]
                    if x <= e: continue
                    b = True
                    for y in range(1, k + 1):
                        if X[z - y] >= x or X[z + y] > x: b = False; break
                    if b:
                        if m < 400: giros[m] = (x - e) / u[i]; m += 1
                        if not (x - e) / u[i] >= dr: dr = (x - e) / u[i]
                if not (.05 <= dr <= .6): continue
                df = np.nan
                if nd > 100:
                    for _ in range(20):
                        c = D[np.random.randint(0, min(nd, 4096))]; lejos = True
                        for a in range(m):
                            if abs(giros[a] - c) < .03: lejos = False; break
                        if lejos: df = c; break
                D[nd % 4096] = dr; nd += 1
                for real, d in ((1, dr), (0, df)):
                    if not np.isfinite(d): continue
                    nv = e + (np.round(d * u[i] / tk[i]) * tk[i] if real == 0 else d * u[i]); to = -1
                    for j in range(j0, min(j0 + 120, H.shape[1] - 65)):
                        v = H[i, j] if g > 0 else -L[i, j]
                        if v > nv: to = j; break
                    r15 = np.nan; r60 = np.nan
                    if to > 0: r15 = (g * F[i, to + 15] - nv) / u[i]; r60 = (g * F[i, to + 60] - nv) / u[i]
                    S.append((i, j0, g, real, d, 1. if to > 0 else 0., r15, r60, (top - nv) / u[i]))
    return S


def uno(a):
    s, d = a; M = B.Mkt(s, Path(d)); P = N.Panel(s, M.O, M.H, M.L, M.C, M.V, M.u, M.ses, M.ok & np.isfinite(M.u), M.cont, None); S = []
    with np.errstate(all="ignore"): w = np.abs(np.diff(P.F, axis=1)); w[~(w > 1e-9)] = np.inf; tk = w.min(1); tk[~np.isfinite(tk)] = 1e-9    # el tick de esa sesión
    for k in (4, 8): S.append(pd.DataFrame(mirar(P.H, P.L, P.F, P.h15, P.l15, P.u, P.cad, P.ok, np.array([120, 240, 360, 480, 600, 720, 840, 960, 1080, 1140]), k, 7, tk), columns=["fila", "j", "g", "real", "d", "toca", "r15", "r60", "techo"]).assign(k=k))
    T = pd.concat(S); T["sym"] = s; T["dia"] = P.ses[T.fila]; return T


if __name__ == "__main__":
    with Pool(3) as p: T = pd.concat(p.imap_unordered(uno, [(s, sys.argv[1]) for s in ("ES", "NQ", "YM", "RTY", "EMD", "GC", "SI", "HG", "CL", "NG", "ZN", "ZB", "6E", "6B", "6J")]), ignore_index=True)
    T["td"] = pd.cut(T.d, [.05, .1, .15, .2, .3, .4, .6]); L = []; pd.set_option("display.width", 200)
    for (k, s), z in [((k, s), z) for k in (4, 8) for s, z in [("todos", T[T.k == k]), *T[T.k == k].groupby("sym")]]:
        f = {"k": k, "mercado": s, "casos": len(z)}
        for c in ("toca", "r15", "r60"):                       # diferencia pareada por distancia, t por día
            w = z[z[c].notna()]; m = w.groupby(["td", "sym", "j"], observed=True)[c].transform("mean"); e = (w[c] - m) * np.where(w.real == 1, 1, -1); a = w[w.real == 1][c].mean(); b = w[w.real == 0][c].mean(); D = (w[c] - m)[w.real == 1].groupby(w.dia).mean().sub((w[c] - m)[w.real == 0].groupby(w.dia).mean()).dropna(); f |= {f"{c}_pico": a, f"{c}_falso": b, f"{c}_dif": D.mean(), f"{c}_t": D.mean() / D.std() * len(D) ** .5}
        L.append(f)
    L = pd.DataFrame(L); L.round(4).to_csv(AQ / "IMAN.csv", index=False); print(L.round(3).to_string(index=False)); w = T[(T.real == 1) & (T.k == 8) & T.r60.notna()]; w = w.assign(que=np.where(w.techo <= 1e-9, "era el extremo de 5 días", "había más arriba")); print(w.groupby("que")[["r15", "r60"]].agg(["mean", "size"]).round(4)); print(w[w.sym == "GC"].groupby("que")[["r15", "r60"]].agg(["mean", "size"]).round(4))
