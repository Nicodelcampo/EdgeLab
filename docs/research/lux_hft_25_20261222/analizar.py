"""Junta las sumas por día y arma las tablas CSV del informe."""
import glob
import numpy as np, pandas as pd
from hl import resumen, MET, FAM

def leer(p):
    f = glob.glob(p); return pd.concat([pd.read_parquet(x) for x in f], ignore_index=True) if f else None

todos = lambda D, claves: pd.concat([resumen(D, claves, m, neto=True).assign(metrica=m) for m in MET], ignore_index=True)
# ---- HFT y cruce
H = leer("out/hft_main_*.parquet")
if H is not None:
    H = H.groupby(["def_", "prof", "toque", "grupo", "dia"], as_index=False).sum(numeric_only=True)
    todos(H, ["def_", "prof", "toque"]).to_csv("hft_por_definicion.csv", index=False, float_format="%.5f")
    Hi = leer("out/hft_main_*.parquet")
    todos(Hi, ["inst", "def_", "prof"]).to_csv("hft_por_mercado.csv", index=False, float_format="%.5f")
    x = leer("out/hft_attr_*.parquet")
    x = x.groupby(["def_", "attr", "nivel", "prof", "grupo", "dia"], as_index=False).sum(numeric_only=True)
    todos(x, ["def_", "attr", "nivel", "prof"]).to_csv("hft_atributos.csv", index=False, float_format="%.5f")
    # racimo contra zona aislada: (real - control) de cada uno y la diferencia, por día
    filas = []
    for met in MET:
        for (prof, toque), g in H.groupby(["prof", "toque"]):
            infl, val = {}, {}
            for (df, gr), gg in g.groupby(["def_", "grupo"]):
                s = gg.groupby("dia")[[met, "n_" + met]].sum(); N = s["n_" + met].sum()
                if N < 30: continue
                mu = s[met].sum() / N; val[df, gr] = mu; infl[df, gr] = (s[met] - mu * s["n_" + met]) / N
            for df in H.def_.unique():
                for ctl in "DO":
                    ks = [(df, "R"), (df, ctl), ("aislada", "R"), ("aislada", ctl)]
                    if df == "aislada" or any(k not in val for k in ks): continue
                    v = val[ks[0]] - val[ks[1]] - val[ks[2]] + val[ks[3]]
                    u = infl[ks[0]].sub(infl[ks[1]], fill_value=0).sub(infl[ks[2]], fill_value=0).add(infl[ks[3]], fill_value=0)
                    filas.append(dict(metrica=met, prof=prof, toque=toque, def_=df, control=ctl, exceso_racimo_menos_aislada=v, t=v / np.sqrt((u ** 2).sum())))
    pd.DataFrame(filas).to_csv("hft_racimo_vs_aislada.csv", index=False, float_format="%.5f")
C = leer("out/cruce_*.parquet")
if C is not None:
    C = C.groupby(["cruce", "prof", "toque", "grupo", "dia"], as_index=False).sum(numeric_only=True)
    todos(C, ["cruce", "prof", "toque"]).to_csv("cruce_lux_hft.csv", index=False, float_format="%.5f")
print("ok")
