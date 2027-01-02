"""K68: tabla de `medir.py` y señales del SDK. Revisa la cadena que salió de `trios.py`: miedo caro ayer, gigantes con mucha venta en corto, caída ayer. Uso: miedo_absorbido.py R.pkl"""
import sys
import numpy as np, pandas as pd
from edgelab.sdk import senales as S
from medir import INDICES, puesto
R = pd.read_pickle(sys.argv[1]); CAL = R["NQ"][0].index; CAL = CAL[CAL >= 20190201]; g = np.random.default_rng(5)
def serie(s, regla, v="dia", k=1, corr=0):
    t, f = R[s][0].reindex(CAL), R[s][k]; q = pd.DataFrame({c: puesto(f[c]) for c in ("corto_gigantes", "seguro", "ayer", "obligado", "corto")}, f.index).reindex(CAL); z = regla(q).to_numpy(); y = t[f"{v}_c_bruto"].to_numpy(); n = y - t[f"{v}_c_costo_usd"].to_numpy(); return pd.Series(np.where(z, np.roll(n, corr), np.nan), CAL)
def res(regla, v="dia", k=1, ss=INDICES, det=False):
    X = pd.DataFrame({s: serie(s, regla, v, k) for s in ss}); n = X.sum(axis=1, min_count=1).dropna(); y = n.index.to_numpy() // 10000
    r = dict(dias=len(n), neto=n.mean(), t=n.mean() / n.std() * len(n) ** .5, mediana=n.median(), sin5=n.sort_values()[:-5].mean(), pares=n[y % 2 == 0].mean(), impares=n[y % 2 == 1].mean()); return (r, n) if det else r
A = lambda q, c, u=2 / 3: q[c] > u; B = lambda q, c, u=1 / 3: q[c] < u
V = {"todos los dias": lambda q: q.seguro.notna() & q.corto_gigantes.notna(), "miedo": lambda q: B(q, "seguro"), "miedo y gigantes sin cortos": lambda q: B(q, "seguro") & B(q, "corto_gigantes"), "miedo y gigantes al medio": lambda q: B(q, "seguro") & ~A(q, "corto_gigantes") & ~B(q, "corto_gigantes"),
     "miedo y gigantes con cortos (MG)": lambda q: B(q, "seguro") & A(q, "corto_gigantes"), "MG y ayer cayo": lambda q: B(q, "seguro") & A(q, "corto_gigantes") & B(q, "ayer"), "gigantes con cortos sin miedo": lambda q: ~B(q, "seguro") & A(q, "corto_gigantes"), "miedo y cortos del ETF": lambda q: B(q, "seguro") & A(q, "corto")}
T = []
for nom, r in V.items():
    for v in ("dia", "tarde"):
        for quien, ss in (("cuatro", INDICES), ("NQ", ("NQ",)), ("ES", ("ES",))): T.append(dict(regla=nom, ventana=v, mercado=quien, **res(r, v, ss=ss)))
print(pd.DataFrame(T).round(2).to_string())
MG = V["miedo y gigantes con cortos (MG)"]; print("un dia mas tarde", res(MG, k=2)); r, n = res(MG, det=True); y = n.index // 10000; print(pd.DataFrame(dict(dias=n.groupby(y).size(), neto=n.groupby(y).mean().round(0), suma=n.groupby(y).sum().round(0))).T.to_string())
print("umbrales", {(a, b): (lambda x: (x["dias"], round(x["neto"]), round(x["t"], 1)))(res(lambda q: B(q, "seguro", a) & A(q, "corto_gigantes", b))) for a in (.2, .33, .45) for b in (.55, .67, .8)})
M = S.cargar_con_pasado("ES", ("DESC",)); ix = pd.Index(M.ses); O = {}
for nom in ("PANICO", "IBS10", "DEVUELVE_CIERRE", "REVERSION_DE_DIA", "C2_VZ", "CAIDA_FUERTE"):
    if nom in S.SENALES:
        s = S.SENALES[nom]; q = s.funcion(M, **(s.parametros or {})); O[nom] = pd.Series(q["activa"], ix).reindex(n.index).fillna(False).astype(bool)
print("superposicion con lo que ya hay", {k: round(v.mean(), 2) for k, v in O.items()}); otro = pd.DataFrame(O).any(axis=1); base = res(V["miedo"], det=True)[1]
for nom, x in (("con otra regla", n[otro]), ("sin ninguna otra", n[~otro])): print(nom, len(x), round(x.mean(), 1), "t", round(x.mean() / x.std() * len(x) ** .5, 2))
