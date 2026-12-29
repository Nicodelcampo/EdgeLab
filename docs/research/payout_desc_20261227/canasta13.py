"""Seguimiento de dos filtros comunes. Agrupar contratos simultáneos por día."""
import numpy as np
import pandas as pd
from evaluar import DIR, exigir_desc, a5_bloque


def calcular(x):
    exigir_desc(x.sesion)
    meses=[int(t.strftime("%Y%m")) for t in pd.date_range("2020-01-01","2026-09-01",freq="MS")
           if a5_bloque(t.strftime("%Y%m15"))=="DESC"]
    filas=[]
    for k in ["alto","curva"]:
        assert x.groupby("sesion")[k].nunique().max()==1
        g=x[x[k]]
        for nombre,h in [("total",g),("sin2020",g[g.sesion>=20210101]),*g.groupby(g.sesion//10000)]:
            mm=[m for m in meses if nombre=="total" or (nombre=="sin2020" and m>=202101) or m//100==nombre]
            d=h.groupby("sesion").neto.sum()
            r=(h.neto/h.riesgo).groupby(h.sesion//100).sum().reindex(mm,fill_value=0)
            filas.append(dict(filtro=k,grupo=nombre,n=len(h),dias=len(d),mes=len(h)/len(mm),
                bruto=h.bruto.mean(),neto=h.neto.mean(),adverso=h.estres.mean(),
                saldo=d.sum(),sin5=d.sort_values()[:-5].sum(),R_mes=r.mean(),
                t_mes=r.mean()*np.sqrt(len(r))/r.std() if r.std()>0 else np.nan,
                meses_positivos=(r>0).sum(),activos=(r!=0).sum(),meses=len(mm)))
    return pd.DataFrame(filas)


if __name__=="__main__":
    calcular(pd.read_csv(DIR/"CASOS13.csv")).round(4).to_csv(DIR/"CANASTA13.csv",index=False)
