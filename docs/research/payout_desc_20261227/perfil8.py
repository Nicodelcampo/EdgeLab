"""Experimento causal M1 de mercado. K68 excluye ventanas de roll. Sólo DESC."""
import os
import json
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.dataset as ds
from evaluar import DIR, costos, exigir_desc, a5_bloque
from barras import leer
from flujos_desc import elegible

MERCADOS=("ES","NQ","YM","RTY","GC","CL")


def perfil(l,h,c,v):
    """Precios en ticks enteros. Bordes entre ticks, sin perder masa en extremos."""
    base=l.min()
    ancho=(h.max()-base+1)/16
    bordes=base+np.ceil(np.arange(17)*ancho).astype(int)
    pesos=np.maximum(0,np.minimum(h[:,None]+1,bordes[1:])-np.maximum(l[:,None],bordes[:-1]))
    pesos=pesos/(h-l+1)[:,None]
    tip=np.floor(((l+h+c)/3-base)/ancho).astype(int)
    return base,ancho,v@pesos,pesos.sum(0),np.bincount(tip,weights=v,minlength=16),pesos


def ticks(m):
    if m not in ("YM","RTY","GC"):
        return {}
    meta=json.loads((DIR.parents[1]/"data_catalog/RESOLVER.json").read_text())
    ref={r["date"]:r["contract"] for r in meta["instruments"][m]["sessions"]
         if r["approved"] and a5_bloque(r["date"])=="DESC"}
    src=ds.dataset(Path(os.environ["FLUJO_DIR"])/(m+"__60s.parquet"),format="parquet")
    x=src.to_table(filter=ds.field("session_date").isin(list(ref))).to_pandas()
    t=pd.to_datetime(x.bucket_utc_ns,unit="ns",utc=True).dt.tz_convert("America/New_York")
    x["min"]=t.dt.hour*60+t.dt.minute
    x=x[(x.contract==x.session_date.map(ref))&x["min"].between(570,689)]
    return {int(d.replace("-","")):g for d,g in x.sort_values("min").groupby("session_date")
            if len(g)==120 and g["min"].nunique()==120}


def observar(a):
    o,h,l,c,v=a.T
    base,w,p,t,tip,pesos=perfil(l[:120],h[:120],c[:120],v[:120])
    if w<2 or p.sum()<=0:
        return None
    z=(c-base)/w
    bins=np.floor(z).astype(int)
    k=np.arange(120,375)
    k=k[(bins[k]>=1)&(bins[k]<=14)&(np.abs(bins[k]-bins[k-1])==1)]
    j=bins[k]
    lado=j-bins[k-1]
    prof=np.where(lado>0,z[k]-j,1-(z[k]-j))
    fut=(bins[k[:,None]+np.arange(1,11)]-j[:,None])*lado[:,None]
    sale=fut!=0
    pos=sale.argmax(1)
    signo=np.where(sale.any(1),np.sign(fut[np.arange(len(k)),pos]),0)
    dur=np.where(signo!=0,pos+1,10)
    vol3=v[k[:,None]-np.arange(3)].mean(1)
    vol15=v[k[:,None]-np.arange(3,18)].mean(1)
    impulso=(h-l)[k[:,None]-np.arange(5)].mean(1)/w
    tendencia=abs(c[119]-o[0])>=.5*(h[:120].max()-l[:120].min())
    poc=p.argmax()
    p,t,tip=[r/r.mean() for r in (p,t,tip)]
    y=pd.DataFrame(dict(minuto=k+570,zona=j,lado=lado,prof=prof,impulso=impulso,
        vol=p[j],tiempo=t[j],tipico=tip[j],valle=(p[j]<p[j-1])&(p[j]<p[j+1]),
        tendencia=int(tendencia),hacia=np.sign((poc-j)*lado),aumento=(vol3>vol15).astype(int),
        paso=(signo>0).astype(int),rechazo=(signo<0).astype(int),duracion=dur,
        rapido=((signo>0)&(dur<=3)).astype(int)))
    y["visita"]=y.groupby("zona").cumcount()+1
    return y,pesos


def correr(m):
    b=leer(m,2008,volumen=True)
    tick=costos.tick_size(m)
    b=b.between_time("09:30","15:54")
    exigir_desc(b.ses.unique())
    ref=ticks(m)
    out,ctrl=[],[]
    total=usadas=0
    for d,g in b.groupby("ses"):
        if not elegible(d,m):
            continue
        total+=1
        if len(g)!=385:
            continue
        a=g[["open","high","low","close","volume"]].to_numpy(float)
        if not np.isfinite(a).all() or (a[:,4]<0).any():
            continue
        a[:,:4]=np.rint(a[:,:4]/tick)
        r=observar(a)
        if r is None:
            continue
        usadas+=1
        y,pesos=r
        out.append(y.assign(sesion=d,mercado=m))
        if d in ref:
            q=ref[d]
            if np.array_equal(np.rint(q.close.to_numpy()),a[:120,3]):
                v=a[:120,4]
                u=q.volume.to_numpy(float)
                n=q.trades.to_numpy(float)
                p=v@pesos
                def clas(x):
                    return (x>0)&(x<.5*x.mean())
                ctrl.append(dict(sesion=d,mercado=m,volumen_igual=(v==u).mean(),
                    corr_vol=np.corrcoef(p,u@pesos)[0,1],corr_trades=np.corrcoef(p,n@pesos)[0,1],
                    vacios=clas(p).sum(),coinciden=(clas(p)&clas(n@pesos)).sum()))
    print(m,total,usadas,len(ctrl),flush=True)
    return pd.concat(out),ctrl


if __name__=="__main__":
    partes,ctrl=[],[]
    for m in MERCADOS:
        x,t=correr(m)
        partes.append(x)
        ctrl.extend(t)
    y=pd.concat(partes,ignore_index=True)
    exigir_desc(y.sesion)
    y.to_parquet(DIR/"PERFIL8.parquet",index=False,compression="zstd")
    pd.DataFrame(ctrl).to_csv(DIR/"TICKS8.csv",index=False)
