"""Cuánto queda de la celda de energía después de haberla elegido del mapa. Uso: python contraccion.py <mapa.pkl de miedo_busqueda_20261226/mapa.py>"""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
K, B, N, C, MES = pd.read_pickle(sys.argv[1]); I = pd.DataFrame(K, columns="g forma entra sale th reg".split()); n = N.sum(1); ok = n >= 150
an = np.array([p.year for p in MES]); im = an % 2 == 1; mu = B.sum(1) / np.maximum(n, 1); c = C.sum(1) / np.maximum(n, 1)
se = np.sqrt((np.where(N > 0, B - mu[:, None] * N, 0) ** 2).sum(1)) / np.maximum(n, 1)     # error por mes
def tau2(q):   # variancia de la ventaja bruta verdadera entre celdas: covarianza de años impares y pares, sin su ruido
    a, b = (B[q][:, s].sum(1) / np.maximum(N[q][:, s].sum(1), 1) for s in (im, ~im)); return np.mean(a * b), np.corrcoef(a, b)[0, 1]
f = I.eval("g=='energia' and forma=='ayer dia' and entra==571 and sale==955 and reg=='propio alto'").to_numpy()
F = {"todo el mapa": ok, "volatilidad propia alta": ok & (I.reg == "propio alto").to_numpy(), "energía": ok & (I.g == "energia").to_numpy(), "energía y volatilidad alta": ok & ((I.g == "energia") & (I.reg == "propio alto")).to_numpy(), "misma ventana, vol. alta": ok & I.eval("entra==571 and sale==955 and reg=='propio alto'").to_numpy()}
print("celdas", len(I), "usables", ok.sum())
for i in np.flatnonzero(f):
    print(f"\ncelda umbral {I.th[i]}: ops {n[i]:.0f} bruto {mu[i]:+.4f} error {se[i]:.4f} costo {c[i]:.4f} | puesto por |bruto/error| {1 + (np.abs(mu[ok] / se[ok]) > abs(mu[i] / se[i])).sum()} de {ok.sum()}")
    for k, q in F.items():
        t2, r = tau2(q); t2 = max(t2, 0); w = t2 / (t2 + se[i] ** 2); print(f"  {k:28s} celdas {q.sum():5d} corr {r:+.2f} ventaja típica ±{t2 ** .5:.4f} | conserva {w:.0%} | bruto {w * mu[i]:+.4f} neto {w * abs(mu[i]) - c[i]:+.4f}")
# prueba directa: elegir en una mitad de los años la mejor N de energía/vol alta (o de todo) y leer la otra
for k in ("energía y volatilidad alta", "volatilidad propia alta", "todo el mapa"):
    q = np.flatnonzero(F[k])
    for top in (1, 10, 50):
        L = []
        for a, b in ((im, ~im), (~im, im)):
            sg = np.sign(B[q][:, a].sum(1)); G = sg[:, None] * B[q]; na, nb = N[q][:, a].sum(1), np.maximum(N[q][:, b].sum(1), 1); net = G[:, a].sum(1) - C[q][:, a].sum(1); sd = np.sqrt((B[q][:, a] ** 2).sum(1)); j = np.argsort(-np.where(na > 60, net / sd, -9))[:top]
            L.append(((net / np.maximum(na, 1))[j].mean(), ((G[:, b].sum(1) - C[q][:, b].sum(1)) / nb)[j].mean()))
        x = np.mean(L, 0); print(f"elegir {top:2d} en {k:28s}: neto donde se eligió {x[0]:+.4f}, en la otra mitad {x[1]:+.4f}")
# la regla publicada (umbral 0,75): bruto 0,0682, error 0,0242 (bootstrap por mes de romper.py), costo 0,0213
print("\nregla publicada"); b0, e0, c0 = .0682, .0242, .0213
for k, q in F.items(): t2 = max(tau2(q)[0], 0); w = t2 / (t2 + e0 ** 2); s = (w * e0 ** 2) ** .5; print(f"  {k:28s} conserva {w:.0%} bruto {w * b0:+.4f} neto {w * b0 - c0:+.4f} (± {s:.4f})")
from math import erfc
z = np.abs(mu[ok] / se[ok])
for x in (2.46, 2.71): print(f"  celdas con |bruto/error| > {x}: {(z > x).sum()}, por azar se esperan {ok.sum() * erfc(x / 2 ** .5):.0f}")
print("misma celda en los otros grupos (al revés de ayer, 09:31-15:55, volatilidad propia alta)")
for th in (.5, 1.):
    o = []
    for i in np.flatnonzero(I.eval("forma=='ayer dia' and entra==571 and sale==955 and reg=='propio alto' and th==@th")): print(f"  {th} {I.g[i]:8s} ops {n[i]:.0f} bruto al revés {-mu[i]:+.4f} error {se[i]:.4f} neto {-mu[i] - c[i]:+.4f}"); o += [i] * (I.g[i] != "energia")
    o = np.array(o); y, s2 = -mu[o], se[o] ** 2; wt = 1 / s2; m0 = (y * wt).sum() / wt.sum(); print(f"  {th} media de los otros cuatro grupos {m0:+.4f}")
