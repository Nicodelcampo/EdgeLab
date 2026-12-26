"""Después de la prueba (no elige nada): qué aporta el umbral y qué la víspera en platino y paladio. Uso: partes.py <carpeta OANDA>."""
from probar import *
R = []
for n, P in (("platino+paladio", {s: oanda(s, sys.argv[1]) for s in ("XPTUSD", "XPDUSD")}), ("GC+SI+HG", {s: futuro(s) for s in ("GC", "SI", "HG")})):
    for k in (.2, .3):
        d = pd.concat([ops(p, k=k) for p in P.values()], ignore_index=True); v = np.array([P[s].rango[i - 1] / P[s].u[i] if i > 0 and P[s].sig[i] and not P[s].emp[i] else np.nan for s, i in zip(d.sym, d.i)])
        for t, m in (("todas", v == v), ("víspera >= 1", v >= 1), ("víspera < 1", v < 1)): x = d[m].groupby("ses").g.mean(); R.append(dict(datos=n, umbral=k, corte=t, ops=int(m.sum()), bruto=round(x.mean(), 3), t=round(tt(x), 2)))
pd.DataFrame(R).to_csv(AQUI / "PARTES.csv", index=False); print(pd.DataFrame(R).to_string(index=False))
