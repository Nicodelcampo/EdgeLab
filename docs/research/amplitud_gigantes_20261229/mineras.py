"""K68: no aplica. Mineras de oro (GDX y GDXJ) después de verlas en CANASTAS.csv: por año, con el costo de cada época y con el de 2025-26, relación con QQQ, y el azar de elegir la mejor de 20. Uso: mineras.py CARPETA"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
T = pd.read_pickle(Path(sys.argv[1]) / "canastas.pkl"); CAN = [s for s in T.s.unique() if s not in ("QQQ", "SPY", "DIA", "IWM")]; t = lambda z: z.mean() / z.std() * len(z) ** .5
g = T[T.s.isin(["GDX", "GDXJ"])].groupby("fecha").mean(numeric_only=True); q = T[T.s == "QQQ"].set_index("fecha"); hoy = (g.costo / g.cambios.replace(0, np.nan))[g.index > 20250000].median(); print("costo por vuelta: hoy", round(hoy, 4), "histórico", round((g.costo / g.cambios.replace(0, np.nan)).median(), 4), "vueltas por día", round(g.cambios.mean(), 2))
for n, a, b in (("todo", 0, 3e7), ("hasta 2012", 0, 20129999), ("2013-2017", 2013e4, 20179999), ("desde 2018", 2018e4, 3e7), ("desde 2022", 2022e4, 3e7)):
    k = g[(g.index > a) & (g.index < b)]; h = k.bruto - k.cambios * hoy; u = pd.concat([h, (q.bruto - q.costo).reindex(k.index)], axis=1).dropna()
    print(n, len(k), "bruto", round(k.bruto.mean(), 4), "t", round(t(k.bruto), 2), "| neto época", round((k.bruto - k.costo).mean(), 4), "| neto costo de hoy", round(h.mean(), 4), "t", round(t(h), 2), "Sharpe", round(h.mean() / h.std() * 252 ** .5, 2), "| con QQQ", round(np.corrcoef(u.T)[0, 1], 2), "| en días que QQQ pierde", round(u[u.iloc[:, 1] < 0].iloc[:, 0].mean(), 4))
P = [f"p{i}" for i in range(100)]; mx = np.array([[t(k[p]) for p in P] for s in CAN if len(k := T[T.s == s]) > 250]).max(0); print("mejor t bruto de las canastas al azar: 50%", round(np.median(mx), 2), "95%", round(np.quantile(mx, .95), 2)); print(g.bruto.groupby(g.index // 10000).agg(["mean", "size"]).round(3).T.to_string())
