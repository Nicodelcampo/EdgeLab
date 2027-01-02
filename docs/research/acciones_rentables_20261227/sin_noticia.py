"""Vender el salto grande hacia arriba sin nada presentado, desarmado. Uso: sin_noticia.py <tmp> <presentado.parquet>. Sólo DESC. Los números 1 ATR y 09:35 ya se eligieron mirando 148 cortes: acá se ven los vecinos y el espejo."""
# K68: no aplica — acciones al contado; los días de división se sacan en `bajar.py`.
import sys
import numpy as np, pandas as pd
import noticias as N
Z, M = N.Z, N.M; tmp, f = sys.argv[1:3]; N.HORA = N.hora(tmp, f); S = []; pd.set_option("display.width", 200); pd.set_option("display.max_rows", 200)
for cual in ("eleccion", "reserva", "tercero"):
    G = Z.abrir(tmp, cual); x = G["x"]; g = N.grupos(tmp, f, x, G["dias"]); s = np.sign(x.salto.to_numpy()); n = len(x)
    for h, j in (("09:35", 5), ("09:45", 15), ("10:00", 30)):
        for st in ((1., 99.) if j == 5 else (1.,)):
            T, T1 = (M.simular(G, ent=Z.entrada(G, -s, np.full(n, float(j)), ta), st=st)[0] for ta in (0, 1)); k = np.isfinite(T.r).to_numpy() & (T.r.abs() < 9000).to_numpy(); S.append(pd.DataFrame(dict(h=h, st=st, g=g[k], tk=x.tk[k], dia=x.dia[k], a=x.salto[k], pos=x.pos[k], costo=x.costo[k], px=x.base[k], dv=x.dv14[k], r5=x.r5[k], r=T.r[k], n=(T.r - x.costo)[k], n1=(T1.r - x.costo)[k], mk=T.mk[k], el=cual == "eleccion")))
A = pd.concat(S, ignore_index=True); L = []


def fila(z, n):
    d = z.groupby("dia")[["r", "n", "n1", "mk"]].mean()
    if len(d) < 60: return
    e = z[z.el].groupby("dia").n.mean(); o = z[~z.el].groupby("dia").n.mean(); L.append(dict(caso=n, ops=len(z), dias=len(d), bruto=d.r.mean(), costo=z.costo.mean(), neto=d.n.mean(), t=M.t(d.n), elegir=e.mean(), otros=o.mean(), tarde=d.n1.mean(), sin10=np.sort(d.n)[:-10].mean(), desde17=d.n[d.index > 20170101].mean(), t17=M.t(d.n[d.index > 20170101]), sin_sp=(d.n - d.mk).mean(), peor=z.n.min()))


b = A[(A.h == "09:35") & (A.st == 1)]
for g, nm in ((4, "nada"), (0, "balance"), (-1, "sin dato"), (3, "otra 8-K"), (1, "oferta"), (2, "fusión")): fila(b[(b.g == g) & (b.a > 1)], f"vender salto arriba > 1 | {nm}"); fila(b[(b.g == g) & (b.a < -1)], f"comprar salto abajo > 1 | {nm}")
for u in (.25, .5, .75, 1.25, 1.5, 2., 3.): fila(b[(b.g == 4) & (b.a > u)], f"nada, arriba > {u}")
for h, st in (("09:35", 99.), ("09:45", 1.), ("10:00", 1.)): fila(A[(A.h == h) & (A.st == st) & (A.g == 4) & (A.a > 1)], f"nada, arriba > 1, {h}, stop {st:.0f}")
z = b[(b.g == 4) & (b.a > 1)]
for n, q in (("precio < 20", z.px < 20), ("precio >= 20", z.px >= 20), ("mueve < 100 M", z.dv < 1e8), ("mueve >= 100 M", z.dv >= 1e8), ("5 días previos arriba", z.r5 > 0), ("5 días previos abajo", z.r5 <= 0), ("las 20 de más volumen", z.pos <= 20), ("las otras 20", z.pos > 20)): fila(z[q], f"nada > 1 | {n}")
L = pd.DataFrame(L); L.round(2).to_csv(N.AQ / "SIN_NOTICIA.csv", index=False); print(L.round(1).to_string(index=False)); y = z.groupby("dia").n.mean(); y = y.groupby(y.index // 10000).agg(["mean", "size"]).round(0).astype(int); print("por año:", {k: (v["mean"], v["size"]) for k, v in y.iterrows()})
