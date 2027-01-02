"""Paso 4: la mejora con volatilidad alta, ¿es bruta o sólo costo más barato? Uso: python bruto.py <carpeta_temporal> <tabla.csv>"""
import pickle, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
T = pd.read_csv(sys.argv[2]); T = T[T.valida]; G = dict(indices=("ES","NQ","YM","RTY","EMD"), metales=("GC","SI","HG"), energia=("CL","NG"), tasas=("ZN","ZB"), divisas=("6E","6B"))
D = {m: pickle.load(open(f"{sys.argv[1]}/{m}.pkl", "rb")) for g in G.values() for m in g}; F = []
for r in T.itertuples():
    k = (r.senal, r.entra, r.sale); q = [m for m in G[r.grupo] if k in D[m]["R"]]; f = dict(grupo=r.grupo)
    for n, v in (("alta", 1), ("resto", 0)):
        for x, c in (("bruto", 0), ("neto", 1)): f[f"{x}_{n}"] = pd.concat([pd.Series(np.where(D[m]["alta"] == v, D[m]["R"][k] - c * D[m]["c"], np.nan), D[m]["ses"]) for m in q], axis=1).mean(axis=1).mean()
    F.append(f)
F = pd.DataFrame(F); F["mejora_bruta"] = F.bruto_alta - F.bruto_resto; F["mejora_neta"] = F.neto_alta - F.neto_resto; print(F.groupby("grupo").median().round(4)); print(F.drop(columns="grupo").median().round(4)); print((F.mejora_bruta > 0).groupby(F.grupo).mean().round(2), (F.mejora_bruta > 0).mean())
