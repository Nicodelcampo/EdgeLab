"""Junta la evidencia: corrección por selección, combinación con lo no visto, solapes y serie diaria. Lee las OPS_*.csv de los otros tres programas."""
import numpy as np
import pandas as pd

from comun import AQUI, contraer, ee, t_dia


def par(o, c="neto"): return o[c].mean(), ee(o, c)
def junta(*L):
    """Media ponderada por inverso de la varianza."""
    w = np.array([1 / e ** 2 for _, e in L]); return float((w * [m for m, _ in L]).sum() / w.sum()), float(w.sum() ** -.5)


I, T, C = (pd.read_csv(AQUI / f) for f in ("OPS_1_2_INDICES.csv", "OPS_3_TEMPORADA.csv", "OPS_4_CRIPTO.csv")); q = lambda D, d, s=None: D[(D.dato == d) & (D.sym.isin(s) if s else True)]
EXTR = q(I, "devuelve_AFUERA"); casos = dict(reversion=(q(I, "reversion_ELEGIDO"), q(I, "reversion_AFUERA"), q(I, "reversion_AFUERA")), devuelve=(q(I, "devuelve_ELEGIDO"), EXTR[EXTR.sym.isin(("DAX", "SMI"))], EXTR),
    temporada=(q(T, "ELEGIDO"), q(T, "AFUERA"), pd.concat([q(T, "AFUERA"), q(T, "DIARIO_1990_2005_SIETE")])), ruptura=(q(C, "PUBLICADO_2020_2026"), q(C, "BTC_ETH_2013_2019"), pd.concat([q(C, "BTC_ETH_2013_2019"), q(C, "ALTCOINS_2018_2021")[lambda x: x.f < 20200000]])))
R = []; Z = []
for n, (el, pr, todo) in casos.items():
    m, s = par(el); t = t_dia(el); mu = contraer(t); fs = mu / t; a = (m * fs, s); p, x = par(pr), par(todo); j, js = junta(a, p); k, ks = junta(a, x); Z.append(t_dia(pr))
    R.append(dict(pista=n, publicado=m, t=t, tras_seleccion=a[0], frac_seleccion=fs, no_visto=p[0], ee_no_visto=p[1], techo95=p[0] + 1.645 * p[1], mitad_publicado=m / 2, excluye_mitad=p[0] + 1.645 * p[1] < m / 2, no_visto_con_apoyo=x[0], ee_apoyo=x[1], junto=j, ee_junto=js, frac_junto=max(j / m, 0), junto_con_apoyo=k, frac_con_apoyo=max(k / m, 0), z_elegido_menos_no_visto=(m - p[0]) / (s ** 2 + p[1] ** 2) ** .5))
R = pd.DataFrame(R).round(4); pd.set_option("display.width", 200, "display.max_columns", 40); print(R.T.to_string()); R.to_csv(AQUI / "CONTRACCION.csv", index=False)
# no contar dos veces: reversión afuera son las compras de devuelve afuera; se cuenta una sola
o = casos["reversion"][1].merge(EXTR[["sym", "f"]], on=["sym", "f"]); print("operaciones de reversión afuera que también son de devuelve:", len(o), "de", len(casos["reversion"][1])); z = np.array([t_dia(EXTR), Z[2], Z[3]]); print("z juntas de tres apuestas distintas (devolución afuera, temporada, ruptura):", z.round(2), "suma", round(z.sum() / 3 ** .5, 2))
for n, D in (("reversión elegida", casos["reversion"][0]), ("devuelve elegida", casos["devuelve"][0]), ("devuelve afuera", EXTR), ("altcoins 2018-21", q(C, "ALTCOINS_2018_2021")), ("altcoins 2022-26", q(C, "ALTCOINS_2022_2026"))): e0 = D.neto.std() / len(D) ** .5; print(f"{n}: {len(D)} operaciones valen como {len(D) * (e0 / ee(D, 'neto')) ** 2:.0f} independientes")
# altcoins: cuánto es lo mismo que BTC/ETH
b = q(C, "PUBLICADO_2020_2026"); b = pd.concat([b, q(C, "BTC_ETH_2013_2019")]);
for d in ("ALTCOINS_2018_2021", "ALTCOINS_2022_2026"):
    a = q(C, d); con = a.f.isin(b.f); x = a.groupby("f").neto.mean(); y = b.groupby("f").neto.mean(); k = x.index.intersection(y.index)
    print(d, "correlación diaria con BTC/ETH", round(x[k].corr(y[k]), 2), "| con ruptura de BTC/ETH ese día:", con.sum(), round(a.bruto[con].mean(), 1), "t", round(t_dia(a[con], "bruto"), 2), "| sin ella:", (~con).sum(), round(a.bruto[~con].mean(), 1), "t", round(t_dia(a[~con], "bruto"), 2), "| promedio por día (no por operación) bruto", round(a.groupby("f").bruto.mean().mean(), 1), "neto", round(x.mean(), 1), "t", round(x.mean() / x.std() * len(x) ** .5, 2))
S = []
for n, (_, pr, _x) in casos.items(): S.append(pr.groupby("f")[["bruto", "neto"]].sum().round(4).assign(pista=n, unidad="pb" if n == "ruptura" else "ATR", ops=pr.groupby("f").size()).reset_index().rename(columns={"f": "fecha"}))
pd.concat(S)[["pista", "fecha", "ops", "bruto", "neto", "unidad"]].to_csv(AQUI / "SERIE_DIARIA.csv", index=False)
