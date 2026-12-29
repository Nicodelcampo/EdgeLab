"""K68: excluye ventanas de empalme. Sólo hipótesis nuevas del plan IDEAS_3."""
import gzip
import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal
import pyarrow.dataset as ds

from evaluar import DIR, a5_bloque, costos, exigir_desc
from barras import leer
from flujos_desc import elegible
from m1 import MICRO, salida
from edgelab.sdk.regla_fija import medir
from edgelab.sdk.stats import bh_fdr

IND = dict(NQ=("xlk","qqq"), ES=("spy","spy"), RTY=("mdy","iwm"), YM=("dia","dia"))
SIGNOS = dict(YM=1, RTY=1, MBT=1, GC=-1, ZB=-1, **{"6B":1,"6E":1,"6J":-1})
HASH = {"SERIES":"0ac0dcbec1bac78e831c12de0b79e60b1be02fe3fbf9c82b3cd454e0551eb02e",
        "AMPLITUD":"713ae24b7ebc5dc9bf1f51bfb4aa7c1e1ed81c2205f4fde8c4f78b22632c3d2b"}


def diario(nombre, dias):
    f=Path(os.environ[nombre])
    if hashlib.sha256(f.read_bytes()).hexdigest()!=HASH[nombre]:
        raise ValueError("Revisar versión de "+nombre)
    # Sólo interpretar columnas numéricas de las filas habilitadas.
    with gzip.open(f,"rt") as a:
        campos=next(a).strip().split(",")[1:]
        filas={}
        for linea in a:
            fecha,resto=linea.split(",",1)
            s=int(fecha.replace("-",""))
            if s in dias:
                if s in filas:
                    raise ValueError("Día duplicado")
                filas[s]=resto.strip().split(",")
    x=pd.DataFrame.from_dict(filas,orient="index",columns=campos).sort_index()
    exigir_desc(x.index)
    return x.apply(pd.to_numeric,errors="coerce")


def sensores():
    meta=json.loads((DIR.parents[1]/"data_catalog/RESOLVER.json").read_text())
    votos={}
    for m,k in SIGNOS.items():
        contratos={r["date"]:r["contract"] for r in meta["instruments"][m]["sessions"]
                   if r["approved"] and a5_bloque(r["date"])=="DESC"}
        src=ds.dataset(Path(os.environ["FLUJO_DIR"])/(m+"__60s.parquet"),format="parquet")
        x=src.to_table(filter=ds.field("session_date").isin(list(contratos))).to_pandas()
        t=pd.to_datetime(x.bucket_utc_ns,unit="ns",utc=True).dt.tz_convert("America/New_York")
        x["minuto"]=t.dt.hour*60+t.dt.minute
        x=x[(x.contract==x.session_date.map(contratos)) & x.minuto.between(570,599)].copy()
        x["sesion"]=x.session_date.str.replace("-","").astype(int)
        exigir_desc(x.sesion)
        if x.duplicated(["sesion","minuto"]).any():
            raise ValueError(m)
        g=x.sort_values("minuto").groupby("sesion")
        lado=np.sign(g.close.last()-g.open.first())
        votos[m]=(k*lado*(lado*g.signed_volume.sum()>0)).where((g.size()>=25)&(g.volume.sum()>0))
    return pd.DataFrame(votos)


def alta(x):
    return x.shift().rolling(60,min_periods=40).quantile(.75)


def fuentes():
    cal=mcal.get_calendar("NYSE").valid_days("2006-01-01","2026-09-30")
    todas=pd.Index(cal.strftime("%Y%m%d").astype(int),name="sesion")
    dias=pd.Index([s for s in todas if a5_bloque(int(s))=="DESC"],name="sesion")
    d=diario("SERIES",set(dias)).join(diario("AMPLITUD",set(dias)),how="outer").reindex(dias)
    for m,(_,c) in IND.items():
        d["rel_"+m]=d["corto_"+c]-d.corto_total
        for col in ("rel_"+m,"publico_"+m,"tamano_"+m):
            d["q_"+col]=alta(d[col].abs() if col.startswith("publico") else d[col])
    # Desplazar sobre el calendario completo. En bordes sellados queda NaN.
    d=d.reindex(todas)
    return d.shift().loc[dias],d.shift(2).loc[dias]


def casos(m,d,u,voto,es,z):
    a=np.sign(z.am)
    if m in IND:
        contado=u["contado_"+IND[m][0]]
        flujo=u["publico_"+m]
        q=u["q_publico_"+m]
        yield "rescate","am",-a,((a*flujo>0)&(a*contado>0)&(flujo.abs()>=q)).where((flujo+q+contado).notna())
        rel,q=d["rel_"+m],d["q_rel_"+m]
        yield "cortos","am",a.where(a>0),(rel>=q).where((rel+q).notna())
        b=np.sign(z.pm)
        t,q=u["tamano_"+m],u["q_tamano_"+m]
        yield "replica","pm",b,((t>=q)&(b*flujo<0)).where((t+q+flujo).notna()&(t>0))
        yield "desarme","am",a,((a*voto)<0).where(voto.notna())
    else:
        ev=((d.seguro<0)&(d["15"]>d.arriba15)).where((d.seguro+d["15"]+d.arriba15).notna())
        yield "refugio","am",pd.Series(1 if m=="GC" else -1,index=d.index).where(es<0),ev


def preparar(m,dias,continuo=True):
    b=leer(m,2006)
    ix=pd.to_datetime(dias.astype(str))
    def pos(n):
        return b.index.get_indexer(ix+pd.Timedelta(minutes=n))
    c=MICRO[m]
    tick,valor=costos.tick_size(c),costos.tick_value_usd(c)
    fee,adv=[costos.friccion_rt_usd(c,k) for k in ("base","adverso")]
    r=int((240-fee)/valor)
    o,h,l=[b[k].to_numpy(float) for k in ("open","high","low")]
    z=pd.DataFrame(index=dias)
    k=pos(570)
    valid=np.array([elegible(s,m) for s in dias]) & (k>=0)
    for reloj,hora,fin in [("am",600,861),("pm",900,955)]:
        if reloj=="pm" and m not in IND:
            continue
        f,i,j=pos(hora),pos(hora+2),pos(fin)
        ok=valid & (f==k+hora-570)
        z[reloj]=np.where(ok,(o[f]/o[k]-1)*1e4,np.nan)
        if continuo:
            ok &= (i==f+2)&(j==k+fin-570)
        else:
            ok &= (i>f)&(j>i+1)&(pos(hora+3)==i+1)
        for lado in (-1,1):
            filas=[]
            for n in np.flatnonzero(ok):
                a,t=i[n],j[n]
                def ejecutar(p):
                    return salida(o[p:t+1],h[p:t+1],l[p:t+1],lado,r,tick,valor)
                bruto,peor,delta=ejecutar(a)
                minuto=hora+2+delta if continuo else b.index[a+delta].hour*60+b.index[a+delta].minute
                filas.append((dias[n],lado,hora+2,o[a],minuto,bruto,peor-fee,ejecutar(a+1)[0]-fee,
                              bruto-fee,bruto-adv,fee,r*valor+fee,c,minuto<fin))
            y=pd.DataFrame(filas,columns="sesion lado inicio precio fin bruto minimo demora neto estres costo riesgo contrato stop".split())
            yield reloj,lado,y
    yield None,None,z


def incertidumbre(x,e):
    meses=np.unique(x.sesion//100)
    if len(meses)<3:
        return 1.,np.nan,np.nan
    m=e.groupby(e.sesion//100).neto.agg(["sum","size"]).reindex(meses,fill_value=0)
    # Sorteo circular de bloques de tres meses DESC disponibles, incluidos los de cero señales.
    rng=np.random.default_rng(30)
    i=rng.integers(len(m),size=(10000,(len(m)+2)//3,1))
    j=((i+np.arange(3))%len(m)).reshape(10000,-1)[:,:len(m)]
    n=m["size"].to_numpy()[j].sum(axis=1)
    r=m["sum"].to_numpy()
    muestras=r[j].sum(axis=1)
    p=(1+(muestras>=2*r.sum()).sum())/10001
    return p,*np.quantile(muestras[n>0]/n[n>0],[.025,.975])


def evaluar(m,nombre,reloj,lado,ev,z,pares):
    x=pd.concat([pares[reloj,k] for k in (-1,1)]).set_index("sesion")
    x=x[x.lado==lado.reindex(x.index)].join(ev.rename("evento")).dropna(subset=["evento"])
    x=x.sort_index().reset_index()
    x["pata"]=m+"_"+nombre
    x["impulso_pb"]=z[reloj].reindex(x.sesion).to_numpy()
    x["evento"]=x.evento.astype(bool)
    x["anio"]=x.sesion//10000
    x["tercil"]=np.ceil(x.impulso_pb.abs().groupby(x.anio).rank(pct=True)*3)
    keys=["anio","lado","tercil"]
    x=x.join(x[~x.evento].groupby(keys).neto.mean().rename("control"),on=keys)
    e=x[x.evento]
    a=e[e.anio<2020].neto
    b=e[e.anio>=2020].neto
    f=dict(pata=m+"_"+nombre,n=len(e),universo=len(x),recientes=len(b),t_mes=0,p=1,p_bloques=1,apta=False)
    if len(e)>=2 and len(x)>len(e):
        o=x.assign(fecha=x.sesion,bloque="DESC",clase=np.where(x.evento,"EVENTO","NADA"),
                   R=x.neto/x.riesgo,R_adv=x.estres/x.riesgo,bruto=x.bruto/x.riesgo,costo=x.costo/x.riesgo)
        s=medir(o,"EVENTO","DESC")
        f.update(bruto=e.bruto.mean(),costo=e.costo.mean(),neto=e.neto.mean(),antes=a.mean(),
                 reciente=b.mean(),adverso=e.estres.mean(),demora=e.demora.mean(),
                 sin5=e.neto.sort_values().iloc[:-5].mean(),exceso=(e.neto-e.control).mean(),
                 cobertura=e.control.notna().mean(),meses=s["meses"],t_mes=s["t_mes"],p=s["p"],p_placebo=s["p_placebo"])
        f["p_bloques"],f["ic_inf"],f["ic_sup"]=incertidumbre(x,e)
        f["apta"]=(min(len(a),len(b))>=30 and len(e)>=100 and f["cobertura"]>=.8
                   and f["bruto"]>=3*f["costo"] and f["t_mes"]>=2 and s["p_placebo"]<=.1
                   and all(f[k]>0 for k in ("antes","reciente","adverso","demora","sin5","exceso")))
    return x,f


def consenso(votos):
    completos=votos.notna().all(axis=1)
    return pd.Series(np.select([(votos==1).sum(axis=1)>=6,(votos==-1).sum(axis=1)>=6],
                               [1,-1],default=0),index=votos.index).where(completos)


def main():
    d,u=fuentes()
    votos=sensores().reindex(d.index)
    voto=consenso(votos)
    print("Sensores",votos.count().to_dict(),"juntos",voto.count(),flush=True)
    datos,filas=[],[]
    for m in ["ES","NQ","RTY","YM","CL","HG","GC"]:
        pares={(r,k):x for r,k,x in preparar(m,d.index)}
        z=pares.pop((None,None))
        if m=="ES":
            es=z.am
        for regla in casos(m,d,u,voto,es,z):
            x,f=evaluar(m,*regla,z,pares)
            datos.append(x)
            filas.append(f)
        print(m,flush=True)
    y=pd.concat(datos,ignore_index=True)
    exigir_desc(y.sesion)
    assert (y.minimo<=y.neto+1e-7).all() and (y.minimo<=0).all()
    y.to_csv(DIR/"FUENTES_OPS.csv.gz",index=False,compression={"method":"gzip","mtime":0})
    r=pd.DataFrame(filas).sort_values("t_mes",ascending=False)
    assert len(r)==19
    r["q"]=bh_fdr(r.p_bloques.tolist())[1]
    r["pasa"]=r.apta & (r.q<=.10)
    r.round(6).to_csv(DIR/"FUENTES.csv",index=False)
    print(r[["pata","n","neto","exceso","t_mes","q","pasa"]].round(2).to_string(index=False))


if __name__=="__main__":
    main()
