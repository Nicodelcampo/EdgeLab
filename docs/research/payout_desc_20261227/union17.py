"""K68 vía elegible. Señales sólo de barras cerradas DESC. Ver IDEAS_17.md."""
import numpy as np
import pandas as pd
from evaluar import DIR, costos, exigir_desc
from m1 import MICRO, salida, elegible, leer
from edgelab.research.encaje import proyectar_a5

MERCADOS = ["NQ","ES","YM","RTY","CL","GC","HG"]
VOTOS = ["temprano","tardio","flujo","migracion","posicion","mechas"]


def factores(o,h,l,c,v):
    assert o.shape[1] == 60
    def vwap(a,b):
        return np.average((h[:,a:b]+l[:,a:b]+c[:,a:b])/3, weights=v[:,a:b],axis=1)
    rango=h.max(1)-l.min(1)
    pos=(c[:,-1]-l.min(1))/np.where(rango>0,rango,1)
    presion=(v*(c-o)/np.where(h>l,h-l,1)).sum(1)
    signo=np.sign(c[:,-1]-o[:,0])
    rechazo=(v*(np.minimum(o,c)-l-h+np.maximum(o,c))).sum(1)
    a=pd.DataFrame(dict(temprano=c[:,29]-o[:,0],tardio=c[:,-1]-o[:,30],
                        flujo=presion,migracion=vwap(30,60)-vwap(0,30),posicion=pos-.5,mechas=rechazo))
    a=np.sign(a)
    a["contradiccion"]=np.where(signo*a.flujo<0,signo,0)
    a["extremo"]=np.where((pos-.5)*signo>=.25,signo,0)
    a["absorcion"]=np.where(a.contradiccion!=0,a.extremo,0)
    return a


def barras(m,sensores):
    b=leer(m,2008,volumen=True).between_time("09:30","15:02")
    ct=MICRO[m]
    tick,valor=costos.tick_size(ct),costos.tick_value_usd(ct)
    costo,stress=[costos.friccion_rt_usd(ct,k) for k in ("base","adverso")]
    tope=int((240-costo)/valor)
    dias=np.array([s for s in np.unique(b.ses) if elegible(s,m) and s not in (20201019,20201020,20201022)])
    fechas=pd.to_datetime(dias.astype(str))
    datos=b[["open","high","low","close","volume"]].to_numpy(float)
    for hora in [570,720]:
        i=b.index.get_indexer(fechas+pd.to_timedelta(hora,unit="m"))
        j=b.index.get_indexer(fechas+pd.to_timedelta(hora+182,unit="m"))
        ultimo=b.index.get_indexer(fechas+pd.to_timedelta(hora+59,unit="m"))
        previo=(i>=0)&(ultimo==i+59)&(fechas.day_of_week<5)
        x0=datos[i[previo,None]+np.arange(60)]
        valido=np.isfinite(x0).all((1,2))&(x0[:,:,4].reshape(-1,2,30).sum(2)>0).all(1)
        sf=factores(*x0[valido].transpose(2,0,1))
        sensores.append(pd.DataFrame(dict(sesion=dias[previo][valido],mercado=m,inicio=hora+62,flujo=sf.flujo)))
        ok=(i>=0)&(j==i+182)&(fechas.day_of_week<5)
        x=datos[i[ok,None]+np.arange(183)]
        good=np.isfinite(x).all((1,2))&(x[:,:60,4].reshape(-1,2,30).sum(2)>0).all(1)
        x=x[good]
        a=factores(*x[:,:60].transpose(2,0,1))
        a["sesion"]=dias[ok][good]
        a["mercado"]=m
        a["inicio"]=hora+62
        a["costo"]=costo
        a["adverso"]=stress
        for lado,k in [(1,"largo"),(-1,"corto")]:
            f=np.array([salida(*u[62:,:3].T,lado,tope,tick,valor) for u in x])
            a[k],a[k+"_min"],a[k+"_dur"]=f.T
        exigir_desc(a.sesion)
        yield a


def elegir(a):
    return [k for k in VOTOS if (a[k]!=0).sum()>=200 and
            0 < np.where(a[k]>0,a.largo,a.corto)[a[k]!=0].mean() < a.costo.iloc[0]]


def juntar(a,ks):
    if len(ks)<2:
        return np.zeros(len(a))
    v=a[ks].sum(axis=1)
    return np.where(abs(v)==len(ks),np.sign(v),0)


if __name__=="__main__":
    x=[]; sensores=[]
    for m in MERCADOS:
        print(m,flush=True)
        x.extend(barras(m,sensores))
    pd.concat(sensores).to_csv(DIR/"SENSORES18.csv",index=False)
    pd.concat(x).to_csv(DIR/"PANEL17.csv.gz",index=False,compression={"method":"gzip","mtime":0})
