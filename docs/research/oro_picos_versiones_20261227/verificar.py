"""Rehace el doble pico del oro con pandas, sin las funciones de `versiones.py` ni el simulador, y altera el futuro. Uso: verificar.py <matrices> <tabla.pkl>."""
# K68: ajusta — matrices con el salto de contrato quitado.
import sys
import numpy as np, pandas as pd
import versiones as V, prueba as Z


def niveles(Hs, Ls, k, g):
    """Giros en velas de 15 minutos pegadas en una sola serie."""
    X = pd.Series(np.concatenate(Hs) if g > 0 else -np.concatenate(Ls)); o = pd.Series(np.concatenate(Hs)).notna() & pd.Series(np.concatenate(Ls)).notna(); X = X[o].reset_index(drop=True); a = X.shift(1).rolling(k).max(); d = X[::-1].shift(1).rolling(k).max()[::-1]; return X[(a < X) & (d <= X)].to_numpy()


def puntaje(P, i, e, pe, g, k, a, b):
    H, L = [], []
    for s in range(i - a, i - b + 1):
        n = 92 if s < i else e // 15; h = P.H[s, :n * 15].reshape(n, 15); l = P.L[s, :n * 15].reshape(n, 15); v = np.isfinite(h).any(1); H.append(np.where(v, np.nanmax(np.where(v[:, None], h, 0), 1), np.nan)); L.append(np.where(v, np.nanmin(np.where(v[:, None], l, 0), 1), np.nan))
    d = (niveles(H, L, k, g) - g * pe) / P.u[i]; d = d[d > 0]; return (d <= .25).sum() + .5 / (1 + (d.min() if len(d) else 9.))


def operar(P, i, e, g, fin):
    pe = P.O[i, e]; st = pe - g * .75 * P.u[i]
    for j in range(e, fin):
        if not np.isfinite(P.O[i, j]): continue
        if j > e and g * (P.O[i, j] - st) <= 0: return g * (P.O[i, j] - pe) / P.u[i]
        if (P.L[i, j] <= st if g > 0 else P.H[i, j] >= st): return -.75
    z = [j for j in range(fin, min(fin + 5, 1380)) if np.isfinite(P.O[i, j])]; x = P.O[i, z[0]] if z else P.C[i, np.flatnonzero(np.isfinite(P.C[i, :fin + 5]))[-1]]; return g * (x - pe) / P.u[i]


if __name__ == "__main__":
    import warnings; warnings.filterwarnings("ignore")
    P = V.panel("GC", sys.argv[1]); T = pd.read_pickle(sys.argv[2]); T = T[(T.sym == "GC") & (T.mom == "Asia") & (T.sigue == 1)].sort_values("dia").reset_index(drop=True); fin = V.m("16:30") - V.M0; ents = T.ent.astype(int); R = []
    for i, e, g in zip(T.fila, ents, T.g.astype(int)): pe = P.O[i, e]; R.append((operar(P, i, e, g, fin), puntaje(P, i, e, pe, g, 8, 5, 0), puntaje(P, i, e, pe, g, 4, 15, 6)))
    R = pd.DataFrame(R, columns=["bruto", "re", "vi"]); va = T["de 6 a 15 sesiones|0.25"].notna(); print("bruto, mayor diferencia", np.abs(R.bruto - T.bruto).max().round(4), "| puntaje reciente distinto en", (np.abs(R.re - T["giro 15m k8|0.25"]) > .01).sum(), "| viejo distinto en", (np.abs(R.vi - T["de 6 a 15 sesiones|0.25"])[va] > .01).sum(), "de", int(va.sum())); a, b = Z.mitad(R.re) == 1, Z.mitad(R.vi.where(va)) == 1; n = R.bruto - T.costo; print("a mano, los dos:", int((a & b).sum()), "ops neto", round(n[a & b].mean(), 3), "| resto", round(n[~(a & b)].mean(), 3))
    # futuro: se arruina todo lo posterior a la entrada y se recalculan los puntajes
    H, L = P.H.copy(), P.L.copy(); c = 0
    for i, e, g, r, v in zip(T.fila, ents, T.g.astype(int), R.re, R.vi): pe = P.O[i, e]; P.H[i, e + 1:] = 1e6; P.L[i, e + 1:] = -1e6; h1, l1 = P.H[i + 1:i + 3].copy(), P.L[i + 1:i + 3].copy(); P.H[i + 1:i + 3] = 1e6; P.L[i + 1:i + 3] = -1e6; q = puntaje(P, i, e, pe, g, 8, 5, 0); c += abs(q - r) > .01; P.H[i], P.L[i] = H[i], L[i]; P.H[i + 1:i + 3] = h1; P.L[i + 1:i + 3] = l1
    print("puntajes que cambian al arruinar el futuro:", c)
