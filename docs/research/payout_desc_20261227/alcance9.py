"""Cobertura y concentración de los eventos de pared sin emparejar."""
import pandas as pd
from evaluar import DIR, exigir_desc
from edgelab.research.encaje import proyectar_a5


def calcular(x):
    exigir_desc(x.sesion)
    z=x[(x.tendencia==1)&(x.hacia==1)&x.vol.between(0,.5,inclusive="neither")&(x.frente>=1.5)].copy()
    z["epoca"]=z.sesion>=20200101
    filas=[]
    for a,u in [("ambos",z),*z.groupby("aumento")]:
        for k,g in [("total",u),*u.groupby("mercado"),*u.groupby("epoca")]:
            d=g.groupby("sesion").avance10.mean()
            primero=g.sort_values("minuto").drop_duplicates(["sesion","mercado"])
            filas.append(dict(aumento=a,grupo=k,n=len(g),fechas=len(d),avance=d.mean(),
               mediana=d.median(),sin5=d.sort_values()[:-5].mean(),
               primero=primero.groupby("sesion").avance10.mean().mean(),
               positivos=(d>0).mean(),paso=g.groupby("sesion").paso.mean().mean()))
    n=z[z.epoca].drop_duplicates(["sesion","mercado"]).shape[0]
    print(n,proyectar_a5(n,"2020-01","2026-09"))
    return pd.DataFrame(filas)


if __name__=="__main__":
    calcular(pd.read_parquet(DIR/"PARED9.parquet")).round(6).to_csv(DIR/"ALCANCE9.csv",index=False)


def separados(x):
    exigir_desc(x.sesion)
    z=x[(x.tendencia==1)&(x.hacia==1)&x.vol.between(0,.5,inclusive="neither")&(x.frente>=1.5)]
    filas=[]
    for (s,m),g in z.groupby(["sesion","mercado"]):
        ultimo=None
        for a in g.sort_values("minuto").itertuples():
            if ultimo is None or a.minuto>=ultimo+10:
                filas.append(dict(sesion=s,mercado=m,minuto=a.minuto,primero=ultimo is None,
                                  avance10=a.avance10,paso=a.paso,aumento=a.aumento))
                ultimo=a.minuto
    return pd.DataFrame(filas)


if __name__=="__main__":
    t=separados(pd.read_parquet(DIR/"PARED9.parquet"))
    t.to_csv(DIR/"SEPARADOS9.csv",index=False)
    for desde in [20080101,20200101]:
        y=t[t.sesion>=desde]
        for k,g in [("todos",y),*y.groupby("primero")]:
            d=g.groupby("sesion").avance10.mean()
            print(desde,k,len(g),len(d),d.mean(),d.sort_values()[:-5].mean())
