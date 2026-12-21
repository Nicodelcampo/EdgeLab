"""Detector congelable. Recibe exclusivamente contextos sintéticos, nunca el escenario."""
from functools import lru_cache
import numpy as np
from edgelab.discovery import banco_m1 as B, forma_m1 as F


@lru_cache(None)
def universo():
    rs = [F.reglas(s) for s in F.PANEL]
    for par in zip(*rs,strict=True):
        x,y = [{k:v for k,v in r.items() if k not in ("id","inst")} for r in par]
        if x!=y:
            raise ValueError("reglas no emparejadas")
    return rs, [B.G._friccion(s) for s in F.PANEL]


def medidas(contextos):
    rs,costos = universo()
    series = []
    for ctx,r,fr in zip(contextos,rs,costos,strict=True):
        if not ctx.get("artificial"):
            raise ValueError("sólo mercados artificiales")
        o,h,l,c = (ctx[k] for k in "ohlc")
        sube = c>=o
        x = dict(ctx,m1_sintetico=True,tick=.25,tstart=np.arange(len(o)+1)*4,
                 tpx=np.column_stack([o,np.where(sube,l,h),np.where(sube,h,l),c]).ravel())
        series.append(B.panel(x,r,fr)[:2])
    if not np.array_equal(np.unique(contextos[0]["ses"]),np.unique(contextos[1]["ses"])):
        raise ValueError("sesiones desalineadas")
    return tuple(np.stack(v,axis=1) for v in zip(*series))


def agrupar(m,n,conjunto):
    if conjunto:
        # Una fila por fecha, no por activo. La covarianza entra en el
        # cuadrado de la suma y el signo nulo es compartido en la fecha.
        return m.mean(axis=1),n.any(axis=1),np.ones(len(m))
    return m.reshape(len(m),-1),n.reshape(len(n),-1),np.ones(len(m))


def predecir(bloques,seed):
    d,r = (tuple(np.concatenate(a) for a in zip(*bloques[i:i+2])) for i in (0,2))
    resultado = {}
    rs,_ = universo()
    for metodo in ("individual","conjunto"):
        junto = metodo=="conjunto"
        x,y = agrupar(*d,junto),agrupar(*r,junto)
        j = B.elegir(x,False,[seed,0])
        rep = j is not None and B.elegir(y,False,[seed,1],j)==j
        ids = rs[0] if junto else rs[0]+rs[1]
        n = np.minimum(x[1].sum(0),y[1].sum(0))
        resultado[metodo] = dict(identidad=None if j is None else ids[j]["mecanismo"],
            candidata=None if j is None else ids[j]["id"].replace("_ES","_PAR") if junto else ids[j]["id"],
            confirma=rep, elegibles=sorted({item["mecanismo"] for item,k in zip(ids,n) if k>=30}))
    return resultado
