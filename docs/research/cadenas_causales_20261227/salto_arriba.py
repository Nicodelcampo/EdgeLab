"""K68: `senales.cargar_con_pasado`. Rupturas compradas cuando el mercado abre muy arriba (salto en el tercio alto de 250 sesiones), solas y dentro de ORB_NQ. Uso: salto_arriba.py R2.pkl U.pkl"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from edgelab.sdk import en_cuenta as E, estrategias as ES, fichas as F, senales as S
from medir import INDICES, puesto
R = pd.read_pickle(sys.argv[1])
def alto(M): q = puesto(R[M.sym][1].salto) > 2 / 3; q = pd.Series(q, R[M.sym][1].index).reindex(M.ses).fillna(False).to_numpy(bool); return q, np.isfinite(R[M.sym][1].salto.reindex(M.ses).to_numpy())
def salto_alto(M): q, v = alto(M); n = len(q); return dict(activa=q & v, valida=v, lado=np.ones(n), lados=np.c_[q, np.zeros(n, bool)])
S.SENALES["_SALTO"] = S.Senal(salto_alto, INDICES, 570, "auxiliar de este estudio")
def corre(s):
    M = S.cargar_con_pasado(s, ("DESC",)); f = F.completar(dict(id="salto", senal="_SALTO", ventana=["09:30", "15:55"], unidad="sesion20", mercados=[s], stop_atr=.4, entrada=dict(disparador="ruptura_rango", disparos=2, parametros=dict(rangos=[15, 60])))); o = E.en_dolares(M, f, F.operar(M, f)); q, _ = alto(M)
    b = E.en_dolares(M, F.completar(dict(ES.catalogo()["ORB_NQ"]["ficha"], mercados=[s])), F.operar(M, F.completar(dict(ES.catalogo()["ORB_NQ"]["ficha"], mercados=[s])))); return s, o, b.assign(alto=pd.Series(q, M.ses).reindex(b.fecha).to_numpy())
def st(x): return f"{len(x):4d} ops {x.mean():+.3f} t {x.mean() / x.std() * len(x) ** .5:+.2f}" if len(x) > 5 else f"{len(x)} ops"
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: T = {s: (o, b) for s, o, b in ex.map(corre, INDICES)}
    e = lambda o: o[o.clase == "EVENTO"].assign(neto=lambda x: x.bruto - x.costo_usd / x.usd)
    for s, (o, b) in T.items():
        a, c = e(o), e(b); ya = set(c.fecha); r = a.fecha >= 20180101; print(s, "salto+ comprada:", st(a.neto), "| 2018+", st(a.neto[r]), "| dias que ORB no opera", st(a.neto[r & ~a.fecha.isin(ya)]))
        for nom, m in (("ORB, compra con salto alto", (c.lado > 0) & c.alto), ("ORB, compra sin salto alto", (c.lado > 0) & ~c.alto), ("ORB, venta", c.lado < 0)): print("    ", nom, st(c.neto[m]), "| 2018+", st(c.neto[m & (c.fecha >= 20180101)]))
    A = pd.concat([o.assign(mercado=s) for s, (o, b) in T.items()]); A = A[A.fecha >= 20180101]
    print(pd.DataFrame(E.por_mercado(A, E.conservacion()["rupturas"])).T.to_string())
    w = e(A[A.mercado == "NQ"]); print("NQ por anio USD", (w.bruto * w.usd - w.costo_usd).groupby(w.fecha // 10000).sum().round(0).to_dict())
