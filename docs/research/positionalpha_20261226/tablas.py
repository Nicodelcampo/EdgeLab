"""Tablas de la biblioteca. Uso: tablas.py OPERACIONES.pkl. R = resultado sobre el riesgo de cada operación (1 % por operación, como ellos).
`propio` = bruto menos la deriva del mercado durante el tiempo expuesto y del mismo lado: el control con la misma exposición."""
# K68: excluye — lee operaciones ya cerradas.
import sys
import numpy as np, pandas as pd
X = pd.read_pickle(sys.argv[1]); X = X[X.riesgo > 0].copy(); X["b"] = X.bruto / X.riesgo; X["n"] = (X.bruto - X.costo) / X.riesgo; X["p"] = (X.bruto - X.deriva) / X.riesgo; X["pn"] = X.p - X.costo / X.riesgo
X["mes"] = X.fecha // 100; X["r5"] = X.regla
def t(x, col):                       # un dato por mes: junta mercados y operaciones que se mueven juntas
    v = x.groupby("mes")[col].sum(); m = x.groupby("mes").size(); e = v - m * x[col].mean(); return x[col].mean() * m.sum() / np.sqrt((e ** 2).sum()) if len(v) > 5 else np.nan
corte = 20180101
def fila(x):
    a, b = x[x.fecha < corte], x[x.fecha >= corte]
    return dict(n=len(x), al_mes=len(x) / x.mes.nunique(), bruto=x.b.mean(), costo=(x.costo / x.riesgo).mean(), neto=x.n.mean(), t=t(x, "n"), propio=x.pn.mean(), t_propio=t(x, "pn"), antes=a.n.mean(), despues=b.n.mean(), noche=x.noche.mean(), merc=(x.groupby("sym").n.mean() > 0).sum())
pd.set_option("display.width", 220)
if __name__ == "__main__":
    T = pd.DataFrame({k: fila(x) for k, x in X.groupby("regla")}).T; T.insert(0, "f", X.groupby("regla").fuente.first()); print(T.sort_values("t", ascending=False).round(3).to_string())
    P = pd.DataFrame({k: fila(x) for k, x in X.groupby(["regla", "sym"]) if len(x) >= 60}).T; print("pares", len(P), "positivos", (P.neto > 0).sum(), "en las dos mitades", ((P.antes > 0) & (P.despues > 0)).sum(), "t>3", (P.t > 3).sum(), "t<-3", (P.t < -3).sum())
    print(P.sort_values("t_propio", ascending=False).head(30).drop(columns="merc").round(3).to_string())
    I = P[(P.noche < .02)]; print("\nplanas en el día\n", I.sort_values("t_propio", ascending=False).head(12).drop(columns="merc").round(3).to_string())
