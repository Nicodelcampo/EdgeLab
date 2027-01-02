"""Compara los caminos del plan conjunto con la ventaja que cada pata conservó afuera. K68: no aplica, usa series diarias ya armadas.
Uso: INTA=<temporal con F_todo_0.66, 0.5 y 0.0 de flujos.py> python comparar.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

A = Path(__file__).resolve().parent; sys.path.insert(0, str(A.parent / "plan_cuentas_conjunto_20261225"))
import plan as P  # noqa: E402

D = {v: P.abre("todo", v) for v in (.66, .5, 0.0)}; T1 = pd.read_csv(P.A / "T1_PLANES.csv")
mezcla = lambda trz, combo: {**D[trz], "hyro": D[combo]["hyro"]}
CASOS = {"TRZ 66 %, COMBO mitad": mezcla(.66, .5), "los dos a mitad": D[.5], "TRZ cero, COMBO mitad": mezcla(0.0, .5), "sin ventaja": D[0.0]}
CAMINOS = [("P", "guardar"), ("H", "guardar"), ("H", "crecer"), ("L", "guardar"), ("L", "crecer"), ("LH", "crecer"), ("F", "guardar"), ("LHF", "crecer")]; F = []
for cap in (500, 1000, 2000):
    for arr, modo in CAMINOS:
        v = T1[(T1.capital == cap) & (T1.arranque == P.NOM[arr]) & (T1.cobros == modo)].iloc[0]
        for nom, d in CASOS.items():
            r = P.res(P.corre(d, cap, arr, modo)); F.append(dict(capital=cap, camino=P.NOM[arr], cobros=modo, caso=nom) | {k: r[k] for k in ("neto12", "med12", "pierde12", "neto24", "med24", "pierde24", "puesta_media")})
            if nom == "los dos a mitad": F[-1]["publicado_neto24"] = v["mitad|neto24"]
T = pd.DataFrame(F); T.round(3).to_csv(A / "CAMINOS.csv", index=False); q = T[T.publicado_neto24.notna()]
print("diferencia máxima con lo publicado a mitad:", np.abs(q.neto24 / q.publicado_neto24 - 1).max().round(4))
pd.set_option("display.width", 220); print(T.drop(columns="publicado_neto24").round(2).to_string(index=False))
