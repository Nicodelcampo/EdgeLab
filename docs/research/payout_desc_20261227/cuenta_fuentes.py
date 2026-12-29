"""Aporte incremental y escenario sin ventaja. El apéndice extra retiene bruto antes de fricción."""
import numpy as np
import pandas as pd
from evaluar import DIR, base_causal, calendario, exigir_desc, metricas, PLANES, rt, serie


def extra_neto(x,ret):
    # Conservar una fracción de la media bruta positiva, pagando toda la fricción.
    y=x.copy()
    recorte=(1-ret)*max(0.,x.bruto.mean())
    y["neto"]-=recorte
    y["minimo"]-=recorte
    return y


def principal(lote="FUENTES",planes=("Flex50_50","FTMO_Growth")):
    dias=calendario()
    op=pd.read_csv(DIR/"OPERACIONES.csv.gz")
    exigir_desc(op.sesion)
    base=base_causal(op)
    tabla=pd.read_csv(DIR/f"{lote}.csv").query("n>0")
    elegidas=tabla.groupby(tabla.pata.str.split("_").str[1],sort=False).head(1)
    nombres=set(elegidas.pata)|set(tabla.loc[tabla.neto>0,"pata"])
    datos=pd.read_csv(DIR/f"{lote}_OPS.csv.gz")
    exigir_desc(datos.sesion)
    datos=datos[datos.evento & datos.sesion.isin(dias)].copy()
    datos["entra_ny"]=(pd.to_datetime(datos.sesion.astype(str))+pd.to_timedelta(datos.inicio,unit="m")).dt.strftime("%Y-%m-%d %H:%M")
    grupos={"base":base}
    for n in sorted(nombres):
        grupos[n]=base_causal(pd.concat([base,datos[datos.pata==n]],ignore_index=True))
    filas=[]
    for sem in (5,77):
        J=rt.indices(4000,253,len(dias),sem)
        for nombre,g in grupos.items():
            extra=g[g.pata==nombre]
            for ret in (.3,.5):
                for factor in ([ret,0] if len(extra) else [ret]):
                    p,lo=serie(g[g.pata!=nombre],dias,ret,0)
                    if len(extra):
                        a,b=serie(extra_neto(extra,factor),dias,1.,0)
                        p,lo=p+a,lo+b
                    assert np.all(lo<=np.minimum(p,0)+1e-6)
                    for firma in planes:
                        filas.append(dict(semilla=sem,grupo=nombre,plan=firma,retencion=ret,extra=factor,
                            operaciones=len(extra),dias_nuevos=(~extra.sesion.isin(base.sesion)).sum(),
                            reemplazadas=len(base)+len(extra)-len(g),
                            **metricas(J,p,lo,PLANES[firma])))
            print(sem,nombre,flush=True)
    pd.DataFrame(filas).round(6).to_csv(DIR/f"{lote}_CUENTA.csv",index=False)


if __name__=="__main__":
    principal()
