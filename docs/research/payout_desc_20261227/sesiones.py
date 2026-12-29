"""Segunda tanda. Reglas y criterios en IDEAS_2.md. Sólo datos de descubrimiento."""
import numpy as np
import pandas as pd
from evaluar import DIR, costos, exigir_desc
from barras import leer
from m1 import HERMANO, MICRO, salida
from flujos_desc import elegible
from edgelab.sdk.regla_fija import medir

LONDRES = {"6B","6E","6J","GC","SI"}
CRUCE = {"GC","SI","HG","CL","6B","ES","NQ"}


def tendencia(tramo):
    # Reindexar por días hábiles para no saltar fines de bloque, feriados ni roll.
    idx = pd.to_datetime(tramo.index.astype(str))
    s = pd.Series(np.sign(tramo.values),index=idx).asfreq("B")
    return (s.shift().rolling(3).sum()/3).reindex(idx).to_numpy()


def cargar(m):
    b = leer(m,2006,volumen=True)
    c = MICRO.get(m,m)
    tick,valor = costos.tick_size(c),costos.tick_value_usd(c)
    costo,stress = [costos.friccion_rt_usd(c,k) for k in ("base","adverso")]
    r=int((240-costo)/valor)
    o,h,l,v=[b[k].to_numpy(float) for k in ("open","high","low","volume")]
    fechas=np.array([s for s in np.unique(b.ses) if elegible(s,m)])
    idx=pd.to_datetime(fechas.astype(str))
    fechas=fechas[idx.day_of_week<5]
    idx=idx[idx.day_of_week<5]
    z=pd.DataFrame(index=pd.Index(fechas,name="sesion"))
    def pos(minutos):
        return b.index.get_indexer(idx+pd.to_timedelta(minutos,unit="m"))
    def precio(minutos):
        j=pos(minutos)
        return np.where(j>=0,o[j],np.nan)
    z["manana"]=precio(565)-precio(510)
    z["tres"]=tendencia(pd.Series(precio(861)-precio(570),index=z.index))
    z["ultimo"]=precio(600)-precio(585)
    k=pos(570)
    listo=(k>=0)&(pos(600)==k+30)
    matriz=k[listo,None]+np.arange(30)
    franjas=[]
    for a in (matriz[:,:15],matriz[:,15:]):
        franjas.append((h[a].max(1)-l[a].min(1),v[a].sum(1)))
    (h0,v0),(h1,v1)=franjas
    z.loc[listo,"agotamiento"]=((h1>h0)&(v1<v0)&(v1>0)).astype(float)
    horas={"ny":(571,861),"rev":(602,861)}
    if m in LONDRES:
        fix=(idx+pd.Timedelta(hours=16)).tz_localize("Europe/London").tz_convert("America/New_York")
        ny=np.asarray(fix.hour*60+fix.minute)
        z["impulso"]=precio(ny)-precio(ny-30)
        z["previo"]=precio(ny-30)-precio(ny-60)
        horas["uk"]=(ny+6,ny+175)
    z["costo"],z["adverso"],z["riesgo"],z["contrato"]=costo,stress,r*valor+costo,c
    for reloj,(inicio,fin) in horas.items():
        entradas=pos(inicio)
        finales=pos(fin)
        for lado in (-1,1):
            res=[]
            for i,j in zip(entradas,finales):
                if i<0 or j<=i:
                    res.append((np.nan,)*5)
                    continue
                def ejecutar(a):
                    return salida(o[a:j+1],h[a:j+1],l[a:j+1],lado,r,tick,valor)
                g,mae,t=ejecutar(i)
                late=ejecutar(i+1)[0] if b.index[i+1]-b.index[i]==pd.Timedelta(minutes=1) else np.nan
                res.append((g,mae,late,o[i],b.index[i+t].hour*60+b.index[i+t].minute))
            for col,val in zip(("bruto","minimo","demora","precio","fin"),zip(*res)):
                z[f"{reloj}_{lado}_{col}"]=val
        z[reloj+"_min"]=inicio
    return z


def reglas(m,x,voto):
    yield "liquidez","rev",-np.sign(x.ultimo),x.agotamiento
    yield "tendencia","ny",-np.sign(x.manana),pd.Series(
        np.where(x.tres.notna(),(x.tres.abs()==1)&(x.tres*x.manana<0),np.nan),index=x.index)
    if m in LONDRES:
        yield "londres","uk",-np.sign(x.impulso),(x.impulso.abs()>x.previo.abs()).where(x.previo.notna())
    if m in CRUCE:
        v=voto.reindex(x.index)
        yield "cruce","ny",np.sign(v),(v.abs()==3).where(v.notna())


def calcular(m,z,regla,reloj,lado,ev):
    x=z[["costo","adverso","riesgo","contrato"]].copy()
    x["lado"]=lado
    x["evento"]=ev
    x["inicio"]=z[reloj+"_min"]
    for col in ("bruto","minimo","demora","precio","fin"):
        x[col]=np.where(lado>0,z[f"{reloj}_1_{col}"],z[f"{reloj}_-1_{col}"])
    x=x.dropna(subset=["lado","evento","bruto"]).query("lado!=0").reset_index()
    x["evento"]=x.evento.astype(bool)
    x["neto"]=x.bruto-x.costo
    x["minimo"]-=x.costo
    x["demora"]-=x.costo
    x["estres"]=x.bruto-x.adverso
    x["anio"]=x.sesion//10000
    x["pata"]=m+"_"+regla
    x["mercado"]=m
    ctl=x[~x.evento].groupby(["anio","lado"]).neto.mean()
    x=x.join(ctl.rename("control"),on=["anio","lado"])
    e=x[x.evento]
    a=e[e.anio<2020].neto
    b=e[e.anio>=2020].neto
    if not len(e) or len(e)==len(x):
        return x,dict(pata=m+"_"+regla,n=len(e),pasa=False)
    O=x.assign(fecha=x.sesion,bloque="DESC",clase=np.where(x.evento,"EVENTO","NADA"),
        R=x.neto/x.riesgo,R_adv=x.estres/x.riesgo,stop=x.fin<(x.inicio+np.where(reloj=="uk",169,861-x.inicio)))
    for col in ("bruto","costo"):
        O[col]=O[col]/O.riesgo
    stats=medir(O,"EVENTO","DESC")
    sin5=e.neto.sort_values().iloc[:-5].mean()
    exceso=(e.neto-e.control).mean()
    cubre=e.control.notna().mean()
    pasa=(min(len(a),len(b))>=15 and len(e)>=60 and cubre>=.90 and stats["t_mes"]>=2
          and all(k>0 for k in [a.mean(),b.mean(),e.estres.mean(),e.demora.mean(),exceso,sin5]))
    return x,dict(pata=m+"_"+regla,n=len(e),bruto=e.bruto.mean(),neto=e.neto.mean(),antes=a.mean(),
        reciente=b.mean(),n_reciente=len(b),adverso=e.estres.mean(),demora=e.demora.mean(),cobertura=cubre,
        control=e.control.mean(),sin5=sin5,t_mes=stats["t_mes"],p=stats["p"],pasa=pasa)


def main():
    D={}
    for m in HERMANO:
        D[m]=cargar(m)
        print(m,len(D[m]),flush=True)
    voto=pd.concat([np.sign(D[k].manana) for k in ("6E","6J","ZN")],axis=1).sum(axis=1,min_count=3)
    tablas,filas=[],[]
    for m,x in D.items():
        for regla in reglas(m,x,voto):
            t,f=calcular(m,x,*regla)
            tablas.append(t)
            filas.append(f)
    y=pd.concat(tablas,ignore_index=True)
    exigir_desc(y.sesion)
    y.to_csv(DIR/"SESIONES_OPS.csv.gz",index=False,compression={"method":"gzip","mtime":0})
    r=pd.DataFrame(filas).sort_values("t_mes",ascending=False)
    r.round(5).to_csv(DIR/"SESIONES.csv",index=False)
    print(r.head(8).round(2).to_string())


if __name__=="__main__":
    main()
