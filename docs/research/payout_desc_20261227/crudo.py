"""Auditoría posterior de las dos pistas CL. La prioridad en MCL la tiene inventario."""
import pandas as pd
import numpy as np
from evaluar import DIR, base_causal, calendario, exigir_desc, metricas, PLANES, rt, serie, costos
from barras import leer
from m1 import salida


def main():
    x=pd.read_csv(DIR/"M1_OPS.csv.gz")
    exigir_desc(x.sesion)
    b=leer("CL",2006)
    x=x[x.pata.isin(["CL_inventario","CL_continuidad"])].copy()
    t=costos.tick_size("MCL")
    v=costos.tick_value_usd("MCL")
    for i,r in x.iterrows():
        fecha=pd.Timestamp(str(r.sesion))
        d=b.loc[fecha+pd.Timedelta(minutes=667):fecha+pd.Timedelta(minutes=861)]
        if d.empty or d.index[0]!=fecha+pd.Timedelta(minutes=667): continue
        g,_,_=salida(d.open.values,d.high.values,d.low.values,r.lado,int((240-r.costo)/v),t,v)
        x.loc[i,"demora"]=g-r.costo
    filas=[]
    for nombre,g in x.groupby("pata"):
        medias=g.groupby("anio").neto.sum()
        rng=np.random.default_rng(77)
        cuenta=g.groupby("anio").size()
        idx=rng.integers(len(medias),size=(10000,len(medias)))
        muestras=medias.to_numpy()[idx].sum(1)/cuenta.to_numpy()[idx].sum(1)
        filas.append(dict(pata=nombre,n=len(g),neto=g.neto.mean(),p025=np.quantile(muestras,.025),
            p975=np.quantile(muestras,.975),tarde=g.demora.mean(),n_tarde=g.demora.count(),
            desde2025=g[g.anio>=2025].neto.mean(),n2025=(g.anio>=2025).sum(),
            positivos=(medias>0).sum(),anios=len(medias),sin_mejor=g[g.anio!=medias.idxmax()].neto.mean()))
    pd.DataFrame(filas).round(4).to_csv(DIR/"CRUDO.csv",index=False)
    dias=calendario()
    op=pd.read_csv(DIR/"OPERACIONES.csv.gz")
    exigir_desc(op.sesion)
    base=base_causal(op)
    x=x[x.sesion.isin(dias)]
    comb=x.sort_values("pata",ascending=False).drop_duplicates("sesion")
    grupos={"base":base,"ambas":pd.concat([base,comb])}
    for n,g in x.groupby("pata"):
        print(n,len(g),"libres",(~g.sesion.isin(base.sesion)).sum())
        grupos[n]=pd.concat([base,g])
    print("ambas",len(comb),"libres",(~comb.sesion.isin(base.sesion)).sum())
    filas=[]
    for sem in (5,77):
        J=rt.indices(4000,253,len(dias),sem)
        for nombre,y in grupos.items():
            for ret in (.25,.5):
                for ret_cl in ([ret,0] if nombre!="base" else [ret]):
                    p,l=serie(base,dias,ret,0)
                    cl=y[y.contrato=="MCL"]
                    if not cl.empty:
                        a,bajo=serie(cl,dias,ret_cl,0)
                        p=p+a
                        l=l+bajo
                    filas.append(dict(semilla=sem,grupo=nombre,retencion=ret,ret_cl=ret_cl,
                        **metricas(J,p,l,PLANES["Flex50_50"])))
    pd.DataFrame(filas).round(6).to_csv(DIR/"CRUDO_CUENTA.csv",index=False)


if __name__=="__main__":
    main()
