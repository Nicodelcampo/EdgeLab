"""K68. Dos fechas DESC fuera de roll. Ningún precio de validación."""
import numpy as np
import pandas as pd
from evaluar import DIR, costos, exigir_desc, mcal, a5_bloque
from barras import leer
from flujos_desc import elegible
from m1 import MICRO, salida
from edgelab.research import encaje, movimiento_costo
from edgelab.sdk import stats, regla_fija

INICIO={"NQ":2008,"ES":2008,"YM":2008,"RTY":2018}


def fechas(m):
    c=mcal.get_calendar("NYSE").schedule(str(INICIO[m])+"-01-01","2026-09-30")
    ok=c.market_close.dt.tz_convert("America/New_York").dt.hour.eq(16)
    f=c.index.strftime("%Y%m%d").astype(int)
    ok &= np.array([a5_bloque(s)=="DESC" and elegible(s,m) for s in f])
    return c.index[ok & ok.shift(fill_value=False)],c.index[:-1][ok.iloc[1:].values & ok.iloc[:-1].values]


def senales(m):
    b=leer(m,INICIO[m],volumen=True)
    hoy,ayer=fechas(m)
    def pos(n,ix=hoy):
        return b.index.get_indexer(ix+pd.Timedelta(minutes=n))
    k,t,u,v,i,j=pos(570),pos(600),pos(929),pos(959,ayer),pos(930),pos(960)
    o,c,w=[b[s].to_numpy(float) for s in ("open","close","volume")]
    a=np.sign(o[t]-c[v])
    d=np.sign(o[u]-c[v])
    z=np.zeros(len(hoy))
    ok=(k>=0)&(u==k+359)
    mat=k[ok,None]+np.arange(359)
    p,q=c[mat],w[mat]
    vv=q.sum(1)
    mu=(p*q).sum(1)/np.maximum(vv,1)
    sd=np.sqrt((((p-mu[:,None])**2)*q).sum(1)/np.maximum(vv,1))
    z[ok]=np.where((vv>0)&(sd>0)&((o[u[ok]]-mu)*d[ok]>=sd),d[ok],0)
    valido=(i>=0)&(j==i+30)
    x=pd.DataFrame(dict(sesion=hoy.strftime("%Y%m%d").astype(int),previa=ayer.strftime("%Y%m%d").astype(int),
        A=np.where((v>=0)&(t>=0),a,0),B=np.where((v>=0)&(u>=0),d,0),
        C=np.where(v>=0,z,0),ejecutable=valido))
    exigir_desc(x.sesion)
    exigir_desc(x.previa)
    return x,b,i,j


def puerta(m,x,b,i,j):
    o=b.open.to_numpy(float)
    filas=[]
    for ini in (INICIO[m],2020):
        mask=x.ejecutable & (x.sesion>=ini*10000+101)
        a=o[i[mask]]
        sd=2*np.median(movimiento_costo.costo_pb(MICRO[m],a))/np.std(np.log(o[j[mask]]/a)*1e4,ddof=1)
        for nombre in "ABC":
            signo=x[nombre].isin([-1,1])
            n=int((signo&mask).sum())
            q=encaje.proyectar_a5(n,f"{ini}-01","2026-09")
            r=encaje.evaluar("intradia_prop",q["ops_mes"],q["ops_rep"],bruto_sd=sd)
            filas.append(dict(mercado=m,regla=nombre,desde=ini,n=n,perdidas_datos=int(
                (signo & ~x.ejecutable & (x.sesion>=ini*10000+101)).sum()),**q,bruto_sd=sd,estado=r["veredicto"]))
    return pd.DataFrame(filas)


def contar():
    tablas=[]
    for m in INICIO:
        tablas.append(puerta(m,*senales(m)))
        print(m,flush=True)
    pd.concat(tablas).to_csv(DIR/"CONTEO7.csv",index=False)


if __name__=="__main__":
    contar()
