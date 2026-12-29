"""K68. Exclusión de ventanas de empalme. Sólo sesiones y dos vísperas DESC."""
import os
from pathlib import Path
import numpy as np
import pandas as pd
from evaluar import DIR,costos,exigir_desc,a5_bloque,mcal
from m1 import MICRO,salida
from flujos_desc import elegible
from barras import leer

TRIO=["GC","RTY","YM"]
NUEVOS=["NQ","ES","CL","HG","SI"]
OTROS=["6E","6B","6J","ZN","ZB","NG"]
INDICES=["ES","NQ","RTY","YM"]


def calendario():
    c=mcal.get_calendar("NYSE").valid_days("2011-12-01","2026-09-30").tz_localize(None)
    dias=c.strftime("%Y%m%d").astype(int)
    desc=np.array([a5_bloque(int(s))=="DESC" for s in dias])
    f=Path(os.environ["KAGGLE_DIARIO"])/"cboe_11_volatility_daily_dev.parquet"
    v=pd.read_parquet(f,columns=["vix_close","vix9d_close"],filters=[("date","in",c[desc].to_pydatetime().tolist())])
    v=v.reindex(c)
    a=v.shift(1)
    a["d1"]=pd.Series(dias,index=c).shift()
    a["d2"]=pd.Series(dias,index=c).shift(2)
    a["alto"]=a.vix_close>22
    a["curva"]=a.vix9d_close>a.vix_close
    a.index=dias
    z=a.loc[desc&(dias>=20120101)&v.shift(2).notna().all(axis=1).values].dropna()
    for col in ["d1","d2"]:
        z[col]=z[col].astype(int)
        exigir_desc(z[col])
    return z[["alto","curva","d1","d2"]]


def reglas(o,h,l,noche):
    am=np.sign(o[30]-o[0])
    if am and np.isfinite(noche) and noche:
        yield ("revierte" if am*noche<0 else "continua"),int(am)
    hi,lo=h[:15].max(),l[:15].min()
    if o[30]>hi or o[30]<lo:
        yield "ruptura",1 if o[30]>hi else -1
    elif lo<o[30]<hi:
        arriba=h[15:30].max()>hi
        abajo=l[15:30].min()<lo
        if arriba!=abajo:
            yield "barrido",-1 if arriba else 1


def mercado(m,cal):
    b=leer(m,2012)
    contrato=MICRO.get(m,m)
    fee,adv=[costos.friccion_rt_usd(contrato,k) for k in ("base","adverso")]
    tick,valor=costos.tick_size(contrato),costos.tick_value_usd(contrato)
    r=int((240-fee)/valor)
    assert r>0
    o,h,l=[b[k].to_numpy(float) for k in ("open","high","low")]
    def pos(k):
        return b.index.get_indexer(pd.to_datetime(cal.index.astype(str))+pd.Timedelta(minutes=k))
    indices=np.array([pos(k) for k in [180,570,600,602,603,861,900,902,903,955]]).T
    t=b.index.hour.to_numpy()*60+b.index.minute.to_numpy()
    out=[]
    for d,(i,k,f,a,u,j,p,q,w,y) in zip(cal.index,indices):
        if k<0 or not elegible(d,m):
            continue
        def ejecutar(nombre,lado,entrada,fin):
            def sim(e,s):
                return salida(o[e:fin+1],h[e:fin+1],l[e:fin+1],s,r,tick,valor)
            bruto,peor,dif=sim(entrada,lado)
            out.append(dict(sesion=d,mercado=m,contrato=contrato,regla=nombre,lado=lado,
                inicio=t[entrada],precio=o[entrada],fin=t[entrada+dif],stop=entrada+dif<fin,
                bruto=bruto,costo=fee,neto=bruto-fee,estres=bruto-adv,demora=sim(entrada+1,lado)[0]-fee,
                opuesto=sim(entrada,-lado)[0]-fee,minimo=peor-fee,riesgo=r*valor+fee))
        if f==k+30 and a>f and u==a+1 and j>u and np.isfinite(o[k:j+1]).all():
            for nombre,lado in reglas(o[k:f+1],h[k:f],l[k:f],o[k]-o[i] if i>=0 else np.nan):
                ejecutar(nombre,lado,a,j)
        if m in INDICES and p==k+330 and q>p and w==q+1 and y>w and o[p]!=o[k]:
            ejecutar("cierre",int(np.sign(o[p]-o[k])),q,y)
    return pd.DataFrame(out).join(cal,on="sesion")


if __name__=="__main__":
    c=calendario()
    partes=[]
    for m in TRIO+NUEVOS+OTROS:
        g=mercado(m,c)
        print(m,len(g),flush=True)
        partes.append(g)
    x=pd.concat(partes,ignore_index=True)
    exigir_desc(x.sesion)
    x.to_csv(DIR/"OPERACIONES14.csv.gz",index=False,compression=dict(method="gzip",mtime=0))
