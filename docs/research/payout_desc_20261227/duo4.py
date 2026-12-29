"""Concentración de resultados por año. Selección posterior, sólo DESC."""
import pandas as pd
from evaluar import DIR, calendario, exigir_desc, base_causal
from cesta4 import medir_cesta
from complementos import aporte


def main():
    x=pd.read_csv(DIR/"HUECOS_OPS.csv.gz")
    b=base_causal(pd.read_csv(DIR/"OPERACIONES.csv.gz"))
    exigir_desc(x.sesion)
    exigir_desc(b.sesion)
    dias=calendario()
    x=x[x.evento & x.pata.isin(["GC_inventario","RTY_inventario"])]
    pd.DataFrame(medir_cesta(x,b,dias,"duo")).round(6).to_csv(DIR/"DUO4.csv",index=False)
    e=x.groupby("sesion",as_index=False).neto.sum().assign(evento=True)
    print(aporte(e,b.groupby("sesion").neto.sum(),dias))
    t=x.pivot(index="sesion",columns="pata",values="neto").reindex(dias)
    print("Compartidas",len(t.dropna()),"correlación diaria",t.fillna(0).corr().iloc[0,1])
    filas=[]
    for n,g in [*x.groupby("pata"),("duo",e)]:
        v=g[g.sesion.isin(dias)].set_index("sesion").neto
        for a in sorted(set(dias//10000)):
            dentro=v[v.index//10000==a]
            fuera=v[v.index//10000!=a]
            filas.append(dict(pata=n,anio=a,n=len(dentro),total=dentro.sum(),media_sin_anio=fuera.mean()))
    pd.DataFrame(filas).round(6).to_csv(DIR/"ANIOS4.csv",index=False)


if __name__=="__main__":
    main()
