"""K68. Misma muestra sin rolls de PARED9. Sólo visitas pasadas con horizonte completo."""
import numpy as np
import pandas as pd
from barras import leer
from evaluar import DIR, exigir_desc, costos
from alcance9 import separados

Z=["mercado","sesion","zona"]


def rasgos(g,m):
    b=leer(m,2008,volumen=True).between_time("09:30","15:54")
    fechas=np.sort(g.sesion.unique())
    b=b[b.ses.isin(fechas)]
    assert len(b)==385*len(fechas)
    c,v,h,l=[b[k].to_numpy(float).reshape(-1,385) for k in ("close","volume","high","low")]
    tick=costos.tick_size(m)
    i=np.searchsorted(fechas,g.sesion)
    k=g.minuto.to_numpy()-570
    base=l[:,:120].min(1)
    ancho=(h[:,:120].max(1)-base+tick)/16
    a=c[i[:,None],k[:,None]+np.arange(11)]
    pos=np.round((a-base[i,None])/ancho[i,None],8)-g.zona.to_numpy()[:,None]
    dentro=(pos>=0)&(pos<1)
    assert dentro[:,0].all()
    progreso=np.where(g.lado.to_numpy()[:,None]>0,pos,1-pos)
    maximo=np.where(np.logical_and.accumulate(dentro,axis=1),progreso,-1).max(1)
    ult=v[i[:,None],k[:,None]-np.arange(3)].mean(1)
    prev=v[i[:,None],k[:,None]-np.arange(3,18)].mean(1)
    rel=ult/np.where(prev>0,prev,np.nan)
    mov=np.maximum(tick,abs(c[i,k]-c[i,k-3]))/ancho[i]
    return g.assign(vol_rel=rel,mov=mov,esfuerzo=rel/mov,
                    resultado=np.select([g.paso.eq(1),g.rechazo.eq(0),maximo>=.5],
                                        ["paso","dentro","profundo"],default="superficial"))


def vincular(x):
    a=x.sort_values("minuto").drop_duplicates(Z)
    cols=["minuto","resultado","esfuerzo","mov","vol_rel","lado"]
    y=x.merge(a[Z+cols].rename(columns={k:k+"_inicial" for k in cols}),on=Z,validate="many_to_one")
    y=y[(y.minuto-y.minuto_inicial>=10)&(y.lado==y.lado_inicial)].copy()
    y["orden"]=y.sort_values("minuto").groupby(Z).cumcount()+2
    for k in ["esfuerzo","mov","vol_rel"]:
        y[k+"_baja"]=y[k]<y[k+"_inicial"]
    return y


def resumen(g,prueba,nombre):
    d=g.groupby("sesion").avance10.mean()
    m=(d-d.mean()).groupby(d.index//100).sum()
    margen=1.96*np.linalg.norm(m)/len(d)
    return dict(prueba=prueba,grupo=nombre,n=len(g),fechas=len(d),avance=d.mean(),
                mediana=d.median(),positivo=(d>0).mean(),sin5=d.sort_values()[:-5].mean(),
                paso=g.groupby("sesion").paso.mean().mean(),li=d.mean()-margen,ls=d.mean()+margen)


# SEGUIMIENTO
def seguimiento(r,q,registrar):
    for u in (r,q):
        u["huella"]=u.resultado_inicial.map(dict(paso="alcanzada",profundo="alcanzada",superficial="corta"))
        u["era"]=np.where(u.sesion>=20200101,"reciente","previa")
    for t,mask in [("total",r.orden>=2),("segunda",r.orden==2),("posterior",r.orden>2)]:
        registrar(r[mask],t+"_huella","huella")
        registrar(r[mask],t+"_eras",["era","huella"])
    registrar(r,"movimiento",["huella","mov_baja"])
    registrar(q,"control_huella",["tipo","huella"])
    q["tiempo_tipo"]=np.where(q.tiempo<.5,"breve","resto")
    registrar(q,"tiempo",["tipo","tiempo_tipo","huella"])
    pares=[]
    for a in q[q.tipo=="vacio"].dropna(subset=["huella"]).itertuples():
        b=q[(q.tipo=="normal")&(q.mercado==a.mercado)&(q.era==a.era)&
            (q.lado==a.lado)&(q.resultado_inicial==a.resultado_inicial)&
            ((q.minuto-a.minuto).abs()<=60)&(q.sesion!=a.sesion)]
        if b.empty:
            continue
        dist=(b.minuto-a.minuto).abs()/60+(b.prof-a.prof).abs()+abs(np.log(b.impulso/a.impulso))
        c=b.loc[dist.idxmin()]
        pares.append(dict(huella=a.huella,sesion=a.sesion,mercado=a.mercado,minuto=a.minuto,
                          fecha_control=c.sesion,min_control=c.minuto,vacio=a.avance10,
                          normal=c.avance10,avance10=a.avance10-c.avance10,paso=a.paso-c.paso))
    p=pd.DataFrame(pares)
    p.to_csv(DIR/"PARES10.csv",index=False)
    registrar(p,"diferencia","huella")


def main():
    x=pd.read_parquet(DIR/"PARED9.parquet")
    exigir_desc(x.sesion)
    s=separados(x)
    keys=["mercado","sesion","minuto"]
    # Sólo calcular perfiles de las primeras visitas, sus sucesoras y eventos originales.
    perfil=x[x.tendencia.eq(1)&(x.hacia==1)&(x.frente>=1.5)&(x.vol<1.5)&(x.vol>0)]
    u=x.merge(perfil[Z].drop_duplicates(),on=Z)
    u=pd.concat([rasgos(g,m) for m,g in u.groupby("mercado")],ignore_index=True)
    a=s[keys+["primero"]].merge(u,on=keys,validate="one_to_one").sort_values(keys)
    assert len(a)==len(s)
    a["clase"]=np.select([a.primero,a.duplicated(Z)],["primera","misma"],default="otra")
    r=vincular(a)
    assert len(r)==a.clase.eq("misma").sum()
    r.to_csv(DIR/"REENTRADAS10.csv",index=False)
    # Una visita de cualquier tipo antes de tomar la primera repetición del mismo lado.
    q=vincular(u)
    q=q[(q.orden==2)&(q.hacia==1)&(q.frente>=1.5)]
    q["tipo"]=np.where(q.vol<.5,"vacio","normal")
    filas=[]
    def registrar(g,p,campos):
        for k,h in g.groupby(campos):
            filas.append(resumen(h,p,"_".join(map(str,k if isinstance(k,tuple) else (k,)))))
    for t,ini in [("todo",20080101),("reciente",20200101)]:
        registrar(a[a.sesion>=ini],t,"clase")
        for k in ["resultado_inicial","esfuerzo_baja","mov_baja","vol_rel_baja","mercado"]:
            registrar(r[r.sesion>=ini],t+"_"+k,k)
        registrar(r[(r.sesion>=ini)&(r.orden==2)],t+"_segunda","resultado_inicial")
        registrar(q[q.sesion>=ini],t+"_control",["tipo","resultado_inicial"])
    seguimiento(r,q,registrar)
    pd.DataFrame(filas).round(6).to_csv(DIR/"MEMORIA10.csv",index=False)


if __name__=="__main__":
    main()
