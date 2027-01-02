"""Las señales chicas juntas: cuánto da la suma contra el costo. Uso: juntas.py <eventos.parquet>. Mirado después de `elegir.py`."""
# K68: ajusta — misma tabla de eventos.
import sys
import numpy as np, pandas as pd
import elegir as E
T = pd.read_parquet(sys.argv[1]); C = E.condiciones(T); G = T.sym.map({s: g for g, l in E.GR.items() for s in l}); f = T.fecha.to_numpy(); L = []
P = {"picos por delante": C["picos por delante: alto"], "historia detrás": C["historia hacia el stop: alto"], "en nodo": C["rango en nodo de volumen: alto"], "poco volumen en el rango": C["volumen del rango: bajo"], "barrió el otro lado": C["fakeout: barrió el otro lado"], "no va hacia el VWAP": C["se aleja del VWAP"]}
n = sum(v.astype(int) for v in P.values()).to_numpy()
for fa in (0, 1):
    for k in range(7):
        q = (n == k) & (T.falsa == fa).to_numpy(); d = E.dia(T.b_largo.to_numpy()[q], f[q]); L.append(dict(tipo=("ruptura", "falsa")[fa], a_favor=k, n=q.sum(), bruto=d.mean(), t=E.t(d), costo=T.c_largo[q].mean(), **{g: T.b_largo[q & (G == g).to_numpy()].mean() for g in E.GR}))
print(pd.DataFrame(L).round(3).to_string(index=False)); q = (n >= 5) & (T.falsa == 0).to_numpy(); X = T[q]; print(X.groupby(["sym"]).agg(n=("lado", "size"), bruto=("b_largo", "mean"), costo=("c_largo", "mean")).round(3).T.to_string()); print(X.groupby("rango").agg(n=("lado", "size"), bruto=("b_largo", "mean"), costo=("c_largo", "mean")).round(3).T.to_string())
