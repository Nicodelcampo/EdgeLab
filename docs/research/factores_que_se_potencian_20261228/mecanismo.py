"""Devolver lo de ayer según miedo, volumen y rango de hoy: bruto y neto por casilla. Uso: mecanismo.py <matriz.npz>. Escribe MECANISMO.csv."""
# K68: ajusta — usa la matriz de `matriz.py`, sin salto de contrato ni sesiones de empalme.
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ))
import matriz as MA
from base import t_dia
Z = {k: v for k, v in np.load(sys.argv[1]).items()}; S, N, F = Z["S"], Z["N"], Z["F"]; g = S[:, 1]; T = pd.DataFrame(dict(clase=Z["clase"], hora=Z["hora"], fecha=Z["fecha"], sym=Z["sym"], b=-g * Z["r"], c=Z["c"], g=g, vix=N[:, 1], vol=N[:, 0], ra=N[:, 4], rh=N[:, 5], dia=np.sign(F[:, 0]) * g, tam=np.abs(F[:, 1])))[g != 0]; T["n"], T["y"] = T.b - T.c, T.fecha // 10000; L = []
def fila(n, x): L.append(dict(regla=n, ops=len(x), dias=x.fecha.nunique(), bruto=x.b.mean(), costo=x.c.mean(), neto=x.n.mean(), t=t_dia(x.n, x.fecha), par=x.n[x.y % 2 == 0].mean(), impar=x.n[x.y % 2 == 1].mean(), hasta19=x.n[x.y < 2020].mean(), de20=x.n[x.y >= 2020].mean(), compra=x.n[x.g < 0].mean(), vende=x.n[x.g > 0].mean(), sin5=(x.groupby("fecha").n.sum().sort_values().iloc[:-5].sum()) / len(x)))
for c in range(5):
    for q in range(4):
        x = T[(T.clase == c) & (T.hora == q)]; k = f"{MA.CLASES[c]} {MA.HORAS[q] // 60}:{MA.HORAS[q] % 60:02d} "
        fila(k + "ayer", x); fila(k + "+miedo", x[x.vix > 0]); fila(k + "+miedo+volumen", x[(x.vix > 0) & (x.vol > 0)]); fila(k + "+miedo+rango hoy", x[(x.vix > 0) & (x.rh > 0)]); fila(k + "+miedo+vol+rango", x[(x.vix > 0) & (x.vol > 0) & (x.rh > 0)]); fila(k + "sin miedo", x[x.vix < 0])
L = pd.DataFrame(L); L.round(4).to_csv(AQ / "MECANISMO.csv", index=False); pd.set_option("display.width", 220); print(L[L.regla.str.startswith("INDICES")].round(3).to_string(index=False)); print(L[~L.regla.str.startswith("INDICES") & (L.t > 1)].round(3).to_string(index=False))
