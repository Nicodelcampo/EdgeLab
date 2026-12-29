"""Comparación emparejada en DESC. La mejor t de cada familia sólo es diagnóstico."""
import numpy as np
import pandas as pd
from evaluar import DIR, base_causal, calendario, exigir_desc, metricas, PLANES, rt, serie


def main():
    dias=calendario()
    op=pd.read_csv(DIR/"OPERACIONES.csv.gz")
    exigir_desc(op.sesion)
    base=base_causal(op)
    tabla=pd.read_csv(DIR/"SESIONES.csv")
    elegidas=tabla.groupby(
        tabla.pata.str.split("_").str[1],sort=False).head(1)
    elegidas=set(elegidas.pata)|set(tabla.loc[tabla.pasa | (tabla.neto>0),"pata"])
    datos=pd.read_csv(DIR/"SESIONES_OPS.csv.gz")
    exigir_desc(datos.sesion)
    datos=datos[datos.evento & datos.sesion.isin(dias)]
    grupos={"base":base}
    for nombre in sorted(elegidas):
        x=datos[datos.pata==nombre].copy()
        x["entra_ny"]=(pd.to_datetime(x.sesion.astype(str))+pd.to_timedelta(x.inicio,unit="m")).dt.strftime("%Y-%m-%d %H:%M")
        grupos[nombre]=base_causal(pd.concat([base,x],ignore_index=True))
    filas=[]
    for sem in (5,77):
        J=rt.indices(4000,253,len(dias),sem)
        for nombre,g in grupos.items():
            extra=g[g.pata==nombre]
            for ret in (.25,.5):
                for factor in ([ret,0] if len(extra) else [ret]):
                    p,lo=serie(g[g.pata!=nombre],dias,ret,0)
                    if len(extra):
                        a,b=serie(extra,dias,factor,0)
                        p,lo=p+a,lo+b
                    filas.append(dict(semilla=sem,grupo=nombre,retencion=ret,extra=factor,
                        operaciones=len(extra),dias_nuevos=(~extra.sesion.isin(base.sesion)).sum(),
                        reemplazadas=len(base)+len(extra)-len(g),
                        **metricas(J,p,lo,PLANES["Flex50_50"])))
    pd.DataFrame(filas).round(6).to_csv(DIR/"SESIONES_CUENTA.csv",index=False)


if __name__=="__main__":
    main()
