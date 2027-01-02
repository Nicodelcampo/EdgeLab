"""Meseta, metales que no eligieron y patas distintas del doble pico. Uso: meseta.py <matrices> <oanda>."""
# K68: ajusta en futuros (matrices sin salto de contrato); al contado no aplica.
import sys
import numpy as np, pandas as pd
import versiones as V, prueba as Z
import afuera as A
N, B, M0, t = V.N, V.B, V.M0, Z.t


def ops(P, mo, cont=None):
    f, e, g, fin = V.senal(P, mo); n = np.full(len(f), np.nan); s = np.full(len(f), .75); r = N.salir(P.O, P.H, P.L, P.C, P.u, f, e, g, fin, s, n, 0., 0); r1 = N.salir(P.O, P.H, P.L, P.C, P.u, f, e + 5, g, fin, s, n, 0., 0); k = np.isfinite(r[:, 0]) & P.cad[f]; f, g, r, r1 = f[k], g[k].astype(np.int64), r[k], r1[k]; c = np.asarray(P.costo(r[:, 1] + M0, r[:, 2] + M0), float) / P.u[f] if cont is None else cont / P.u[f]
    return pd.DataFrame(dict(fila=f, dia=P.ses[f], g=g, ent=r[:, 1], pe=r[:, 3], bruto=r[:, 0], neto=r[:, 0] - c, tarde=r1[:, 0] - c))


def punt(P, F, T, k, a, b, L):
    cad = np.array([i >= a and P.cont[i - a + 1:i + 1].all() for i in range(len(P.u))]); q = V.giros(*F[15], P.u, cad, T.fila.to_numpy(), T.ent.to_numpy(), T.pe.to_numpy(), T.g.to_numpy(), 15, k, 0, a, b); return pd.Series(q[:, V.LIM.index(L)])


def dos(P, F, T, k1=8, k2=4, a=15, b=6, L=.25): x, y = Z.mitad(punt(P, F, T, k1, 5, 0, L)), Z.mitad(punt(P, F, T, k2, a, b, L)); return np.where(np.isnan(x) | np.isnan(y), np.nan, (x == 1) & (y == 1))


if __name__ == "__main__":
    pd.set_option("display.width", 220); d, oa = sys.argv[1:3]; Q = {}
    for s in ("GC", "SI"): P = V.panel(s, d); P.costo = lambda a, b, s=s: B.costo(s, a, b)[0]; Q[s] = (P, V.marcos(P))
    X = {(s, m): ops(Q[s][0], m) for s in Q for m in ("Asia", "18:00 a 03:00")}; L = []
    for k1 in (4, 8, 16):
        for k2 in (2, 4, 8):
            for a, b in ((10, 6), (15, 6), (20, 6), (20, 11)):
                for li in V.LIM:
                    T = X["GC", "Asia"]; z = dos(*Q["GC"], T, k1, k2, a, b, li); y = T.neto.to_numpy(); i = T.dia.to_numpy() // 10000 % 2 == 1; L.append(dict(k_reciente=k1, k_viejo=k2, viejo=f"{b}-{a}", dist=li, ops=int((z == 1).sum()), neto=y[z == 1].mean(), t=t(pd.Series(y[z == 1])), resto=y[z == 0].mean(), impar=y[(z == 1) & i].mean(), par=y[(z == 1) & ~i].mean()))
    L = pd.DataFrame(L); L.round(4).to_csv(V.AQ / "MESETA.csv", index=False); print("oro, meseta:", len(L), "variantes; ganan más que el resto", (L.neto > L.resto).sum(), "; t>2:", (L.t > 2).sum(), "; neto mín/mediana/máx", L.neto.min().round(3), L.neto.median().round(3), L.neto.max().round(3), "; impar y par a favor", ((L.impar > 0) & (L.par > 0)).sum())
    for c in ("k_reciente", "k_viejo", "viejo", "dist"): print(L.groupby(c)[["ops", "neto", "t", "resto"]].mean().round(3).to_string())
    R = []; CT = {"XPTUSD": 1.2, "XPDUSD": 2.0, "XAUUSD": .35, "XAGUSD": .02}           # costo ida y vuelta en dólares: supuesto, no medido
    for s in ("XPTUSD", "XPDUSD", "XAUUSD", "XAGUSD"):
        P = A.contado(s, oa); F = V.marcos(P)
        for m in ("Asia", "18:00 a 03:00"): T = ops(P, m, CT[s]); T["dos"] = dos(P, F, T); R.append(T.assign(sym=s, mom=m))
    R = pd.concat(R); print("\nmetales que no eligieron (costo supuesto)"); S = []
    for m in ("Asia", "18:00 a 03:00"):
        for n, q in [(s, R.sym == s) for s in CT] + [("platino y paladio", R.sym.isin(["XPTUSD", "XPDUSD"])), ("los cuatro", R.sym != "")]:
            z = R[q & (R.mom == m) & R.dos.notna()]; h, r = z[z.dos == 1], z[z.dos == 0]; dh, dr = h.groupby("dia").bruto.mean(), r.groupby("dia").bruto.mean(); S.append(dict(tramo=m, grupo=n, ops=len(h), bruto_dos=dh.mean(), t=t(dh), bruto_resto=dr.mean(), dif=dh.mean() - dr.mean(), t_dif=(dh.mean() - dr.mean()) / (dh.var() / len(dh) + dr.var() / len(dr)) ** .5, neto_dos=h.groupby("dia").neto.mean().mean()))
    S = pd.DataFrame(S); S.round(4).to_csv(V.AQ / "AFUERA.csv", index=False); print(S.round(3).to_string(index=False)); D = {}
    for (s, m), T in X.items(): z = dos(*Q[s], T); D[f"{s} {m}"] = T[z == 1].set_index("dia").neto
    D["ORO_MADRUGADA sin filtro"] = X["GC", "Asia"].set_index("dia").neto; W = pd.DataFrame(D); print("\ncorrelación por día (sin operar = 0)"); print(W.fillna(0).corr().round(2).to_string()); a, b = W["GC Asia"], W["GC 18:00 a 03:00"]; x = b[a.isna()].dropna(); print("oro 03:00 cuando Asia con doble pico no opera:", len(x), round(x.mean(), 3), "t", round(t(x), 1)); x = W["SI 18:00 a 03:00"][W[["GC Asia", "GC 18:00 a 03:00"]].isna().all(axis=1)].dropna(); print("plata 03:00 cuando el oro no opera:", len(x), round(x.mean(), 3), "t", round(t(x), 1)); u = a.fillna(b); c = pd.concat([u, W["SI 18:00 a 03:00"]], axis=1).mean(axis=1).dropna()
    for n, x in (("oro: Asia, y si no 03:00", u.dropna()), ("oro y plata, promedio del día", c)): y = x.index // 10000; print(n, len(x), "días", round(x.mean(), 3), "t", round(t(x), 1), "impar", round(x[y % 2 == 1].mean(), 3), "par", round(x[y % 2 == 0].mean(), 3), "desde 2016", round(x[y >= 2016].mean(), 3), "años a favor", f"{(x.groupby(y).sum() > 0).sum()}/{len(np.unique(y))}")
