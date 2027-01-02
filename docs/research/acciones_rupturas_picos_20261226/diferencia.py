"""¿El filtro agrega sobre la base? Compara, por día, lo que queda contra lo que se saca. Uso: python -I diferencia.py <tmp> <eleccion|reserva|tercero>."""
# K68: no aplica — acciones al contado.
import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
import numpy as np, pandas as pd
import congelar as K
M = K.M


def dif(d, r, q):
    a, b = (pd.Series(r[z]).groupby(d[z]).agg(["mean", "size"]) for z in (q, ~q)); w = a.join(b, lsuffix="_a", rsuffix="_b", how="inner"); z = w.mean_a - w.mean_b; return z.mean(), M.t(z), len(z)


if __name__ == "__main__":
    tmp, cual = sys.argv[1:3]; G = K.abrir(tmp, cual); x = G["x"]; _, ent = M.simular(G); R = K.reglas(K.condiciones(G, ent, tmp, json.loads((K.AQ / "CONGELADO.json").read_text()))); top = (x.pos <= 20).to_numpy(); P = M.picos(G["p"], G["pic"], x["at"].to_numpy(), ent, 2, 1.)[:, 3]
    for sal, kw in (("cierre", {}), ("sigue picos k4", dict(sigue=4))):
        T, _ = M.simular(G, ent=ent, **kw); J = np.flatnonzero(top & np.isfinite(T.r)); d, r = x.dia.to_numpy()[J], (T.r - x.costo).to_numpy()[J]
        for n in ("A volumen previo alto", "B con balance", "C sin velas previas hacia el stop", "E sin comprar las más fuertes", "2 de A a D, con E"): m, t, k = dif(d, r, R[n][J]); print(f"{cual} {sal:15s} {n:34s} queda menos sale {m:+6.1f} pb (t {t:.1f}, {k} días)")
        s = T.lado.to_numpy()[J]; c = R["C sin velas previas hacia el stop"][J]
        for n, q in (("C, comprar", c & (s > 0)), ("C, vender", c & (s < 0)), ("no C, comprar", ~c & (s > 0)), ("no C, vender", ~c & (s < 0))): g = pd.Series(r[q]).groupby(d[q]).mean(); print(f"   {n:14s} ops {q.sum():5d} neto {g.mean():+.1f} (t {M.t(g):.1f})")
        print("   velas previas en la zona:", " | ".join(f"{a}-{b}: {r[(P[J] >= a) & (P[J] <= b)].mean():+.1f} ({((P[J] >= a) & (P[J] <= b)).sum()})" for a, b in ((0, 2), (3, 13), (14, 40), (41, 80), (81, 160), (161, 470))))
