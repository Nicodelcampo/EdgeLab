"""Las dos rupturas de NQ juntas, con y sin filtro de gamma, contra 200 filtros iguales corridos en el tiempo. Uso: canasta_rupturas.py MATRICES OPCIONES"""
# K68: ajusta — ver estado.py.
import sys
from pathlib import Path
import numpy as np, pandas as pd
MM, OP = Path(sys.argv[1]), Path(sys.argv[2])
import estado as E, estrategias as S
from estado import B
M = B.Mkt("NQ", MM); F = E.fotos(OP, "QQQ"); D = []
for n in S.ROT:
    _, d = S.leer(f"docs/estrategias/{n}.csv.gz"); k = E.cruce(d.sesion, F); d, k = d[k >= 0].copy(), k[k >= 0]; i = np.searchsorted(M.ses, d.sesion); ref = pd.Series(M.p(966), index=M.ses).reindex(F.index[k]).to_numpy(); d["ret"] = (M.F[i, d.ent.to_numpy() - B.M0 - 1] - ref) / d.precio_entrada.to_numpy() * 100; d["k"], d["n"], d["peso"] = k, n, 1 / d.neto.std(); D.append(d)
D = pd.concat(D); G = E.giros(len(F)); y = (D.neto * D.peso).to_numpy(); ses = M.ses[M.ok & (M.ses >= 20200101) & (M.ses <= F.index.max())]; f = F.dist.to_numpy()
def canasta(w, desde=20200101):
    x = pd.Series(np.where(w, y, 0.)).groupby(D.sesion.to_numpy()).sum().reindex(ses[ses >= desde], fill_value=0.); c = x.cumsum(); return x.mean() / x.std() * 252 ** .5, (c.cummax() - c).max(), x.sum() / len(x) * 21
print("operaciones", D.groupby("n").size().to_dict())
for nom, W in (("precio al entrar (escrito antes)", [np.roll(f, g)[D.k] + D.ret.to_numpy() < 0 for g in G]), ("foto de ayer (visto después)", [np.roll(f, g)[D.k] < 0 for g in G]), ("GEX público, tercio alto afuera", [np.roll(F.gex_p.to_numpy(), g)[D.k] <= 2 / 3 for g in G])):
    z = np.array([[np.mean([y[w & q].mean() - y[~w & q].mean() for q in ((D.n == n).to_numpy() for n in S.ROT)]), *canasta(w)] for w in W]); g = z[1:]; p = (1 + (g >= z[0]).sum(0)) / len(z); pc = (1 + (g[:, 2] <= z[0, 2]).sum()) / len(z); s0, s1 = canasta(np.ones(len(y), bool)), canasta(W[0])
    print(f"\n{nom}: queda {W[0].mean():.0%} de las operaciones; diferencia en desvíos {z[0, 0]:.3f}, azar {np.median(g[:, 0]):.3f}, p una cola {p[0]:.3f}"); print(f"  Sharpe {s0[0]:.2f} → {s1[0]:.2f}; con filtros corridos {np.median(g[:, 1]):.2f} (95 %: {np.quantile(g[:, 1], .95):.2f}), p {p[1]:.3f} | peor caída {s0[1]:.1f} → {s1[1]:.1f} desvíos (corridos {np.median(g[:, 2]):.1f}, p {pc:.3f}) | por mes {s0[2]:.2f} → {s1[2]:.2f} | por año", {int(a): (round(float(y[(D.sesion // 10000 == a) & W[0]].mean()), 2), round(float(y[(D.sesion // 10000 == a) & ~W[0]].mean()), 2)) for a in sorted((D.sesion // 10000).unique())})
sd = y.std(); ef = .5 * z[0, 0]; b5 = pd.Series([E.a5_bloque(int(x)) for x in M.ses if 20200101 <= x < 20261001]).value_counts(); print("\nsesiones por bloque desde 2020", b5.to_dict())
from statistics import NormalDist as N
w = W[0]; w = np.roll(f, 0)[D.k] + D.ret.to_numpy() < 0; por = len(y[D.sesion >= 20200101]) / b5["DESC"]
for q in (["REP"], ["HOLDOUT"], ["REP", "HOLDOUT"]):
    n = por * sum(b5.get(x, 0) for x in q); es = (1 / (n * w.mean()) + 1 / (n * (1 - w.mean()))) ** .5; print(q, "ops esperadas", round(n), "potencia p<0,10 con el efecto entero y con la mitad:", [round(1 - N().cdf(1.2816 - e / es), 2) for e in (y[w].mean() - y[~w].mean(), .5 * (y[w].mean() - y[~w].mean()))])
