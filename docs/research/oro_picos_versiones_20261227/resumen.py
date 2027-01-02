"""Frecuencia, prueba conjunta de los 14 mercados y la plata contra los demás. Uso: resumen.py <tabla.pkl>."""
# K68: no aplica — usa la tabla de `versiones.py`, ya ajustada.
import sys
import numpy as np, pandas as pd
import versiones as V, prueba as Z
t = Z.t; T = pd.read_pickle(sys.argv[1]); T = T[(T.sigue == 1) & T.mom.isin(["Asia", "18:00 a 03:00"])].reset_index(drop=True); T["neto"] = (T.bruto - T.costo).astype(float); g = T.groupby(["sym", "mom"], sort=False); f = lambda c: g[c].transform(lambda q: pd.Series(Z.mitad(q), index=q.index)); a, v = f("giro 15m k8|0.25"), f("de 6 a 15 sesiones|0.25"); T["dos"] = np.where(a.isna() | v.isna(), np.nan, (a == 1) & (v == 1)); T = T[T.dos.notna()]; T["d"] = T.bruto - T.groupby(["sym", "mom"]).bruto.transform("mean")
meses = pd.read_pickle(sys.argv[1]).query("sym=='GC'").dia.floordiv(100).nunique(); print("meses de oro DESC", meses)
for n, q in (("14 sin oro, los dos tramos", T.sym != "GC"), ("13 sin metales preciosos", ~T.sym.isin(["GC", "SI"]))): z = T[q]; p = z.dos.mean(); w = (z.d * np.where(z.dos == 1, 1, -p / (1 - p))).groupby(z.dia).mean(); h = z[z.dos == 1].groupby("dia").neto.mean(); print(n, "dif", round(z.bruto[z.dos == 1].mean() - z.bruto[z.dos == 0].mean(), 3), "t", round(t(w), 2), "neto", round(h.mean(), 3), "t", round(t(h), 2))
for (s, m), z in T[T.sym.isin(["GC", "SI"])].groupby(["sym", "mom"]): x = z[z.dos == 1].groupby("dia").neto.mean(); y = x.index // 10000; print(s, m, len(x), "por mes", round(len(x) / meses, 1), "neto", round(x.mean(), 3), "t", round(t(x), 1), "t impar", round(t(x[y % 2 == 1]), 1), "t par", round(t(x[y % 2 == 0]), 1), "desde 2020", round(x[y >= 2020].mean(), 3))
