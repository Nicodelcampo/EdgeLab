"""¿La ruptura de volatilidad es algo nuevo? Uso: volatilidad.py MESETA.pkl CARPETA_CON_MODULOS. Las 8 variantes a la vez, sin elegir."""
# K68: excluye — lee operaciones ya cerradas.
import sys, glob, os
import numpy as np, pandas as pd
X = pd.read_pickle(sys.argv[1]); X = X[(X.riesgo > 0) & X.regla.str.startswith("volat")].copy(); r = X.riesgo
X["n"] = (X.bruto - X.costo) / X.atr; X["pn"] = (X.bruto - X.costo - X.deriva) / X.atr; X["b"] = X.bruto / X.atr          # en ATR diario: igual tamaño para todas
def t(v): v = np.asarray(v, float); v = v[np.isfinite(v)]; return v.mean() / v.std(ddof=1) * len(v) ** .5 if len(v) > 5 else np.nan
def dia(x, k="n"): return x.groupby(["fecha", "regla"])[k].sum().unstack().fillna(0).mean(axis=1)
for s in ("NQ", "ES", "YM", "RTY", "GC", "CL"):
    x = X[X.sym == s]; o = []
    for a, b in ((20080101, 20171231), (20180101, 20191231), (20200101, 20221231), (20230101, 20261231)):
        y = x[(x.fecha >= a) & (x.fecha <= b)]
        if len(y): d, q = dia(y), dia(y, "pn"); o.append(f"{a // 10000}-{b // 10000}: neto {d.mean():+.4f} (t {t(d):.1f}) sin deriva {q.mean():+.4f} (t {t(q):.1f})")
    print(s, " | ".join(o))
x = X[(X.sym == "NQ") & (X.fecha >= 20200101)].copy()
D = dia(x); sys.path.insert(0, "docs/research/mejoras_con_flujo_20261226"); import mejoras as J
from edgelab.sdk import senales as Q
M = Q.cargar_con_pasado("NQ", ("DESC",)); T = J.operaciones(sys.argv[2], M)
des = M.ses[(M.bloque == "DESC") & (M.ses >= 20200101)]; D = D.reindex(des).fillna(0); mod, val, ses = "regla", "y", "ses"
W = T.groupby([ses, mod])[val].sum().unstack().reindex(des).fillna(0); print("correlacion diaria", W.corrwith(D).round(2).to_dict())
R = D[(W[["ORB_NQ", "RUPTURA_PREVIA"]] == 0).all(axis=1)]; print("dias sin ORB ni ruptura", len(R), "neto", round(R.mean(), 4), "t", round(t(R), 1), "| con ellas", round(D.drop(R.index).mean(), 4), "t", round(t(D.drop(R.index)), 1))
A = np.c_[np.ones(len(D)), W[["ORB_NQ", "RUPTURA_PREVIA"]].to_numpy()]; b = np.linalg.lstsq(A, D.to_numpy(), rcond=None)[0]; e = D.to_numpy() - A @ b; se = (np.linalg.inv(A.T @ A)[0, 0] * e.var()) ** .5; print("lo que agrega sobre las dos:", round(b[0], 4), "t", round(b[0] / se, 1))
