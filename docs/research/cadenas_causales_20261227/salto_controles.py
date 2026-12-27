"""K68: `senales.cargar_con_pasado`. Salto alto y ruptura comprada: años y mercado que no entraron en la búsqueda, umbrales vecinos, y si conviene poner más tamaño en ORB_NQ esos días. Uso: salto_controles.py"""
import numpy as np, pandas as pd
from edgelab.sdk import en_cuenta as E, estrategias as ES, fichas as F, senales as S
from medir import puesto
def salto(M): return (M.primera(M.O, 570, 5) - M.previo(M.ultimo(960))) / S.ancho_sesion(M)
def libre(M): n = len(M.ses); return dict(activa=np.ones(n, bool), valida=np.ones(n, bool), lado=np.ones(n), lados=np.ones((n, 2), bool))
S.SENALES["_LIBRE"] = S.Senal(libre, S.FUTUROS_16, S.M0, "auxiliar de este estudio")
st = lambda x: f"{len(x)} ops {x.mean():+.3f} t {x.mean() / x.std() * len(x) ** .5:+.2f}"
Z = {}
for s in ("NQ", "ES", "YM", "EMD"):
    M = S.cargar_con_pasado(s, ("DESC",)); f = F.completar(dict(id="x", senal="_LIBRE", ventana=["09:30", "15:55"], unidad="sesion20", mercados=[s], stop_atr=.4, entrada=dict(disparador="ruptura_rango", disparos=2, parametros=dict(rangos=[15, 60])))); o = E.en_dolares(M, f, F.operar(M, f)); o = o[o.clase == "EVENTO"]
    o = o.assign(q=pd.Series(puesto(salto(M)), M.ses).reindex(o.fecha).to_numpy(), n=o.bruto - o.costo_usd / o.usd); Z[s] = o
    for nom, m in (("2006-2009", o.fecha < 20100101), ("2010 en adelante", o.fecha >= 20100101)): print(s, nom, "| compra, salto alto", st(o.n[m & (o.lado > 0) & (o.q > 2 / 3)]), "| compra, salto medio o bajo", st(o.n[m & (o.lado > 0) & (o.q <= 2 / 3)]), "| venta, salto bajo", st(o.n[m & (o.lado < 0) & (o.q < 1 / 3)]), "| venta, resto", st(o.n[m & (o.lado < 0) & (o.q >= 1 / 3)]))
o = Z["NQ"]; print("umbrales NQ, compra", {u: st(o.n[(o.lado > 0) & (o.q > u)]) for u in (.5, .6, .67, .75, .8)})
M = S.cargar_con_pasado("NQ", ("DESC",)); f = F.completar(ES.catalogo()["ORB_NQ"]["ficha"]); b = E.en_dolares(M, f, F.operar(M, f)); b = b[(b.clase == "EVENTO") & (b.fecha >= 20180101)]; al = pd.Series(puesto(salto(M)) > 2 / 3, M.ses).reindex(b.fecha).to_numpy(bool) & (b.lado > 0).to_numpy(); fe, orb, peor = E._orb()
d = lambda x: (lambda t: (t.bruto - t.costo, t.peor - t.costo))(E.por_dia(x).reindex(fe).fillna(0)); quita = (lambda p: (p[p != 0].mean() * (fe.size * 0 + (p != 0).to_numpy())))(d(b)[0]) * .53      # se lleva al 47 % que las rupturas conservaron
def prueba(m): p, lo = d(b[m]); k = p[p != 0].mean() * .53; h = (p != 0).to_numpy(); r = E.cuenta(orb + p.to_numpy() - k * h, peor + lo.to_numpy() - k * h); return r
g = np.random.default_rng(2); print("ORB_NQ sola", E.cuenta(orb, peor)); print("doble en compra con salto alto", al.sum(), "de", len(b), prueba(al)); print("doble siempre", prueba(np.ones(len(b), bool)))
A = [prueba(g.permutation(al)) for _ in range(120)]; z = prueba(al); print("doble al azar: p de ganar tanto", np.mean([x["neto"] >= z["neto"] for x in A]), "p de perder tan poco", np.mean([x["pierde"] <= z["pierde"] for x in A])); print("doble en operaciones al azar", pd.DataFrame(A).describe().loc[["mean", "min", "max"]].round(3).to_dict()); print("sin las ventas", E.cuenta(*(lambda p, l: (p.to_numpy() - p[p != 0].mean() * .53 * (p != 0).to_numpy(), l.to_numpy()))(*d(b[b.lado > 0]))))
