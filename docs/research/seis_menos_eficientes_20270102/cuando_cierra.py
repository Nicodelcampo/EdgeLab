"""Control de la idea 1: cuánto del desvío ya se cerró antes de poder operar. Sólo DESC. La acción se compara con el promedio y no con la mediana: contra la mediana, cualquier acción nerviosa parece ganar (+1,33 % en 9 ruedas que con el promedio no existe). Uso: python cuando_cierra.py <seis.pkl>. K68: sin futuros."""
import sys

import numpy as np
import pandas as pd

from edgelab.holdout import a5_bloque
from edgelab.sdk.acciones_ar import limpiar

D = pd.read_pickle(sys.argv[1]); L = "GGAL YPFD BMA PAMP BBAR CEPU TGSU2 TECO2 LOMA EDN SUPV CRES IRSA".split(); N = "GGAL YPF BMA PAM BBAR CEPU TGS TEO LOMA EDN SUPV CRESY IRS".split()
T = lambda q, c: pd.DataFrame({a: D[k].drop_duplicates("date").set_index("date")[c].astype(float) for a, k in q.items()}).sort_index()
A, P = T({a: "stocks/" + a for a in L}, "c"), T({a: "stocks/" + a for a in L}, "o"); B = T({a: "usa_stocks/" + b for a, b in zip(L, N)}, "c"); i = A.index.intersection(B.index); i = i[A.loc[i].notna().sum(axis=1) >= 5]; A, P, B = A.loc[i], P.loc[i], B.loc[i]
ra, rb = np.log1p(limpiar(A)), np.log1p(limpiar(B)); d = ra.fillna(0) - rb.fillna(0); d = d.where(d.abs() < .25); d = d.sub(d.median(axis=1), axis=0).fillna(0.); S = d.cumsum(); Z = S - S.rolling(20).median().shift(1)
ab = np.log(P / A.shift()).where(lambda x: x.abs() < .25); ab = ab.sub(ab.mean(axis=1), axis=0); lo = ra.sub(ra.mean(axis=1), axis=0); ny = rb.sub(rb.mean(axis=1), axis=0)     # apertura, rueda local y ADR, contra el grupo
k = np.array([a5_bloque(int(x.replace("-", ""))) == "DESC" for x in i]); u = (Z <= -.02) & (Z.shift(1) > -.02) & k[:, None]; w = u.to_numpy(); print("avisos", int(w.sum()), "desvío medio al avisar %", round(Z.to_numpy()[w].mean() * 100, 2))
for n, x in (("se cierra en la rueda siguiente", d.shift(-1)), ("  de eso, la local ya en la apertura", ab.shift(-1)), ("  la local en toda la rueda", lo.shift(-1)), ("  el ADR en toda la rueda", ny.shift(-1)), ("la local de la apertura al cierre siguiente", lo.shift(-1) - ab.shift(-1)), ("la local en las 9 ruedas que siguen", lo[::-1].rolling(9).sum()[::-1].shift(-2)), ("se cierra en las 9 que siguen", d[::-1].rolling(9).sum()[::-1].shift(-2))): v = x.to_numpy()[w]; v = v[np.isfinite(v)]; print(f"{n}: {v.mean() * 100:+.2f} % (t {v.mean() / v.std() * len(v) ** .5:.1f})")
