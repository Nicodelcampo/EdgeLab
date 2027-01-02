"""Control de la regla elegida: entrada atrasada, noche contra día, sin el mejor índice, y azar por bloques corridos. INTA=<paneles> python entradas.py <T.pkl>"""
import sys

import numpy as np
import pandas as pd

import regla as G
from compuesta import AQUI, SY, Datos, sharpe

D = Datos(pd.read_pickle(sys.argv[1])); w = D.pesos("propia", "C"); H = ["18:05", "18:06", "18:30", "20:00", "00:00", "03:00", "09:30", "12:00", "15:55"]; X = {}
for s in SY:
    p = G.B.P(s); a = G.rango(p); X[s] = pd.DataFrame({h: p.px(h) / a for h in H}, index=p.fe).reindex(D.f)
F = []; c = D.c[("ses", "c")]
def pon(n, a, b, cost=True, W=w):
    r = np.array([(X[s][b] - X[s][a]).to_numpy() for s in SY]).T; v = D.H & np.isfinite(r); r = np.where(v, r - (c if cost else 0), 0); x = (W * r).sum(1) / D.nh; q = (W * v).sum(1) > 0; F.append(dict(caso=n, dias=int(q.sum()), valor=round(x[q].sum() / ((W * v).sum(1) / D.nh)[q].sum(), 3), t=round(x[q].mean() / x[q].std() * q.sum() ** .5, 2), sharpe=round(sharpe(x, D.mes, D.meses), 2), t_22=round(x[q & (D.anio > 2021)].mean() / x[q & (D.anio > 2021)].std() * (q & (D.anio > 2021)).sum() ** .5, 2)))
for h in H[:5] + ["09:30"]: pon(f"neto entrando {h}", h, "15:55")
for a, b in zip(H, H[1:]):
    if a != "18:06" and b != "18:06": pon(f"bruto {a} a {b}", a, b, False)
for j, s in enumerate(SY): W = w.copy(); W[:, j] = 0; pon(f"neto sin {s}", "18:05", "15:55", W=W)
R = pd.DataFrame(F); print(R.to_string()); R.to_csv(AQUI / "ENTRADAS.csv", index=False)
