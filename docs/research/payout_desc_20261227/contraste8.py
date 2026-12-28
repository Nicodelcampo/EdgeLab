"""Comparaciones con controles de la misma celda. Errores agrupados por mes calendario."""
from math import erfc
import numpy as np
import pandas as pd
from evaluar import DIR, exigir_desc
from edgelab.sdk.stats import bh_fdr

MET=["paso","rechazo","duracion","rapido"]


def armar(y):
    y=y.copy()
    y["anio"]=y.sesion//10000
    y["mes"]=y.sesion//100
    y["hora"]=y.minuto//60
    y["epoca"]=np.where(y.anio<2020,"antes","reciente")
    y["prof3"]=np.minimum(2,(y.prof*3).astype(int))
    y["rango"]=y.groupby("mercado").impulso.rank(pct=True).mul(3).apply(np.ceil)
    y["tpo"]=pd.cut(y.tiempo,[-1,.25,.5,.75,1,1.5,2,np.inf],labels=False)
    y["estado"]=4*y.tendencia+2*(y.hacia==1)+y.aumento
    y["repite"]=(y.visita>1).astype(int)
    return y


def estimar(g):
    e=g[g.tratado]
    c=g[~g.tratado]
    a=e[MET].mean()
    b=(c[MET].mul(c.peso,axis=0)).sum()/len(e)
    res=(g[MET]-g.tratado.map({True:1,False:0}).to_numpy()[:,None]*(a-b).values-b).mul(g.peso*np.where(g.tratado,1,-1),axis=0)
    infl=res.groupby(g.mes).sum()/len(e)
    se=np.sqrt((infl**2).sum()*len(infl)/max(1,len(infl)-1))
    f=dict(n=len(e),sesiones=e.sesion.nunique(),meses=len(infl),controles=len(c))
    for k in MET:
        d=a[k]-b[k]
        f.update({k:a[k],"base_"+k:b[k],"dif_"+k:d,"li_"+k:d-1.96*se[k],"ls_"+k:d+1.96*se[k]})
    f["p"]=erfc(abs(a.paso-b.paso)/(np.sqrt(2)*se.paso)) if se.paso>0 else 1
    return f,infl


def comparar(y,tipo,col="vol",tiempo=False,contexto=True,denso=False,valle=False,visita=False):
    keys=["mercado","anio","hora","lado","prof3","rango"]
    if contexto:
        keys.append("estado")
    if tiempo:
        keys.append("tpo")
    if visita:
        keys.append("repite")
    trat=y[col].ge(1.5) if denso else y[col].between(0,.5,inclusive="neither")
    if valle:
        trat &= y.valle
    control=y[col].between(.5,1.5,inclusive="left")
    ok=(trat|control)&((y.hacia!=0) if contexto else True)
    z=y.loc[ok].copy()
    z["tratado"]=trat[ok]
    g=z.groupby(keys).tratado
    e=g.transform("sum")
    c=g.transform("size")-e
    z["peso"]=np.where(z.tratado,1,e/c.clip(lower=1))
    z=z[(c>=3)&(e>0)]
    filas=[]
    efectos={}
    def agregar(g,grupo,nombre):
        if len(g):
            f,i=estimar(g)
            filas.append(dict(prueba=tipo,grupo=grupo,valor=nombre,**f))
            efectos[grupo,str(nombre)]=(f,i)
    agregar(z,"total","todos")
    if contexto:
        for key in ["estado","mercado","epoca","hacia","aumento","tendencia"]+(["repite"] if visita else []):
            for nombre,g in z.groupby(key):
                agregar(g,key,nombre)
        for k in ["hacia","aumento","tendencia"]:
            a,ia=efectos[k,"1"]
            b,ib=efectos[k,"-1" if k=="hacia" else "0"]
            se=np.sqrt((ia.subtract(ib,fill_value=0)**2).sum())
            d=a["dif_paso"]-b["dif_paso"]
            filas.append(dict(prueba=tipo,grupo="interaccion",valor=k,dif_paso=d,
                              li_paso=d-1.96*se.paso,ls_paso=d+1.96*se.paso))
    return filas


if __name__=="__main__":
    x=pd.read_parquet(DIR/"PERFIL8.parquet")
    exigir_desc(x.sesion)
    y=armar(x)
    print(len(y),y.sesion.nunique(),(y.vol==0).sum(),flush=True)
    filas=[]
    for tipo,kw in [("general",dict(contexto=False)),("contexto",{}),("tiempo",dict(tiempo=True)),
                    ("tipico",dict(col="tipico",tiempo=True)),("valle",dict(valle=True,tiempo=True)),
                    ("visita",dict(visita=True,tiempo=True)),("denso",dict(denso=True,tiempo=True))]:
        filas.extend(comparar(y,tipo,**kw))
        print(tipo,flush=True)
    r=pd.DataFrame(filas)
    k=(r.prueba=="tiempo")&(r.grupo=="estado")
    r.loc[k,"q"]=bh_fdr(r.loc[k,"p"].tolist())[1]
    r.round(7).to_csv(DIR/"CONTRASTES8.csv",index=False)
