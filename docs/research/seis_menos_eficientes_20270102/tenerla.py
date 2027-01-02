"""Idea 1, mirada DESPUÉS de ver `cuando_cierra.py`: comprar la local barata contra su ADR y tenerla un plazo fijo, contra el promedio de las locales. Sólo DESC. Uso: python tenerla.py <seis.pkl>. K68: sin futuros."""
import sys

import numpy as np
import pandas as pd

from edgelab.holdout import a5_bloque
from edgelab.sdk.acciones_ar import limpiar
from edgelab.sdk.desvio import medir, posiciones

D = pd.read_pickle(sys.argv[1]); L = "GGAL YPFD BMA PAMP BBAR CEPU TGSU2 TECO2 LOMA EDN SUPV CRES IRSA".split(); N = "GGAL YPF BMA PAM BBAR CEPU TGS TEO LOMA EDN SUPV CRESY IRS".split()
T = lambda q, c: pd.DataFrame({a: D[k].drop_duplicates("date").set_index("date")[c].astype(float) for a, k in q.items()}).sort_index()
A, P = T({a: "stocks/" + a for a in L}, "c"), T({a: "stocks/" + a for a in L}, "o"); B = T({a: "usa_stocks/" + b for a, b in zip(L, N)}, "c"); i = A.index.intersection(B.index); i = i[A.loc[i].notna().sum(axis=1) >= 5]; A, P, B = A.loc[i], P.loc[i], B.loc[i]
Ra, Rb = limpiar(A), limpiar(B); d = np.log1p(Ra).fillna(0) - np.log1p(Rb).fillna(0); d = d.where(d.abs() < .25); d = d.sub(d.median(axis=1), axis=0).fillna(0.); S = d.cumsum(); Z = (S - S.rolling(20).median().shift(1)).where(A.notna()).to_numpy()
f = i.str.replace("-", "").astype(int).to_numpy(); X = Ra.sub(Ra.mean(axis=1), axis=0).fillna(0.).to_numpy(); Y = Rb.sub(Rb.mean(axis=1), axis=0).fillna(0.); rng = np.random.default_rng(8); k = np.array([a5_bloque(int(x)) == "DESC" for x in f])
# lo mismo avisado sólo por el ADR (subió contra el grupo en 5 ruedas) o sólo por la local (cayó): ¿hace falta mirar las dos plazas?
sube = -np.log1p(Y).rolling(5).sum().to_numpy(); cae = np.log1p(pd.DataFrame(X)).rolling(5).sum().to_numpy()
nunca = -9.
for et, z, th in (("barata 2 %", Z, .02), ("barata 3 %", Z, .03), ("barata 4 %", Z, .04), ("sólo el ADR subió 5 %", sube, .05), ("sólo la local cayó 5 %", cae, .05)):
    for n in (5, 10, 20):
        H = posiciones(z, th, nunca, n, vender=False); s = medir(H, X, .014, f, rng); v = [medir(H, X, .014, f, filtro=(f >= a) & (f < b)).get("bruto") for a, b in ((0, 20190901), (20190901, 20250415), (20250415, 20261001))]; print(et, n, "ruedas", s, "bruto por tramo", v)
z = Z <= -.02; u = z & ~np.roll(z, 1, 0) & k[:, None]; ap = (P / A.shift() - 1).where(lambda x: x.abs() < .25); ap = ap.sub(ap.mean(axis=1), axis=0).to_numpy(); t, j = np.nonzero(u); t, j = t[t < len(f) - 2], j[t < len(f) - 2]; e = X[t + 1, j] - ap[t + 1, j]; e = e[np.isfinite(e)]; print("de la apertura al cierre de la rueda siguiente, contra el promedio: %+.2f %% (t %.1f, %d avisos)" % (e.mean() * 100, e.mean() / e.std() * len(e) ** .5, len(e)))
