# K68: excluye — sólo lee operaciones ya armadas por las fichas.
"""Paso 2: ¿qué señal temprana, vista en unos años, anticipa que una regla gane neto en los otros? Sólo DESC. Uso: tasa.py <carpeta con fichas_todas.pkl y ronda.pkl>.
«Sobrevive» = en los años que no se miraron gana neto con t mayor que 1. Cada señal pesa igual, tenga las variantes que tenga."""
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.sdk.fichas import grupo
from edgelab.sinapsis.memoria import CLASE

T0 = Path(sys.argv[1]); AQ = Path(__file__).resolve().parent; D = {}
MIEDO = "CAIDA_FUERTE COMBINADA IBS10 ESTRES_VIX SORPRESA_DE_MIEDO DESCOMPRESION_VIX9D C2_VZ IV_NASDAQ PRIMA_IV VOL_SURFACE".split()
for a, m, d in pickle.load(open(T0 / "ronda.pkl", "rb"))[1]:
    s, *w = a.split("__"); d = d.reset_index(); d["fecha"] = d.fecha.astype(int); D.setdefault(("mecánica", s, s, a, CLASE.get(m, "?"), "__".join(w[:1])), []).append(d.groupby("fecha")[["bruto", "costo"]].sum())
for l, f, o in pickle.load(open(T0 / "fichas_todas.pkl", "rb")):
    if not len(o): continue
    o = o.assign(fecha=o.fecha.astype(str).str.replace("-", "").str[:8].astype(int))
    for m, x in o.groupby("mercado"): D.setdefault(("con razón", f["senal"], grupo(f), l + "/" + f["id"], CLASE.get(m, "?"), "-".join(f["ventana"])), []).append(x.groupby("fecha")[["bruto", "costo"]].sum())
L = []; t = lambda s: s.mean() / s.std() * len(s) ** .5
for k, v in D.items():
    x = pd.concat(v).groupby(level=0).mean(); a = x.index // 10000
    for c, m in (("pares → impares", a % 2 == 0), ("impares → pares", a % 2 == 1), ("hasta 2018 → desde 2019", a < 2019)):
        A, B = x[m], x[~m]
        if min(len(A), len(B)) >= 30: n = B.bruto - B.costo; L.append(dict(zip(("origen", "senal", "grupo", "id", "clase", "ventana"), k), corte=c, dias_mes=len(A) / (12 * a[m].nunique()), razon=A.bruto.mean() / A.costo.mean(), t_bruto=t(A.bruto), neto=n.mean(), gana=n.mean() > 0, vive=n.mean() > 0 and t(n) > 1))
d = pd.DataFrame(L); d["miedo"] = d.senal.isin(MIEDO); F = []


def tabla(que, k, q):
    z = q.groupby([k, "origen", "senal"], observed=True)[["gana", "vive", "neto"]].mean().groupby(level=0, observed=True).mean(); z["filas"] = q.groupby(k, observed=True).size(); z["senales"] = q.groupby(k, observed=True).senal.nunique()
    F.extend(dict(tabla=que, tramo=str(i), **r) for i, r in z.round(3).iterrows())


d["b_c"] = pd.cut(d.razon, [-np.inf, 0, 1, 1.5, 3, np.inf]); d["t_b"] = pd.cut(d.t_bruto, [-np.inf, 0, 1, 2, 3, np.inf]); d["frec"] = pd.cut(d.dias_mes, [0, 1, 2, 4, 8, 31])
for n, q in (("todas", d), ("sin miedo", d[~d.miedo]), ("miedo", d[d.miedo]), ("mecánicas", d[d.origen == "mecánica"]), *((f"corte {c}", d[d.corte == c]) for c in d.corte.unique())): tabla("bruto/costo, " + n, "b_c", q)
tabla("t bruto", "t_b", d); tabla("días por mes", "frec", d); h = d.ventana.str.extract(r"^(\d\d):(\d\d)-(\d\d):(\d\d)$").astype(float); d["horas"] = pd.cut(((h[2] - h[0]) * 60 + h[3] - h[1]) % 1440 / 60, [0, 1, 3, 7, 12, 24]); tabla("horas de la ventana, con razón", "horas", d[h[0].notna()]); tabla("clase", "clase", d); tabla("origen", "origen", d)
g = ["origen", "grupo", "clase", "ventana", "corte"]; b = d[d.groupby(g).cumcount() == 0].set_index(g).razon.rename("base"); e = d.join(b, on=g)          # el tanteo: la primera variante de cada grupo decide
for n, q in (("todas", e), ("sin miedo", e[~e.miedo])):
    for u in (0, .5, 1, 1.5, 2, 3): k = q.base > u; F.append(dict(tabla="tanteo, " + n, tramo=f"base > {u}", corre=round(k.mean(), 3), conserva=round(q.vive[k].sum() / q.vive.sum(), 3), vive=round(q.vive[k].mean(), 3), vive_sin_tanteo=round(q.vive.mean(), 3), filas=int(k.sum())))
T = pd.DataFrame(F); T.to_csv(AQ / "TASAS.csv", index=False, lineterminator="\n"); print(d.groupby("origen").id.nunique().to_dict()); print(T.to_string(index=False))
