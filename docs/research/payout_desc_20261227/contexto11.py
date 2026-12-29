"""Extensión posterior a la comparación sin pared. Misma regla de visitas."""
import pandas as pd
import numpy as np
from memoria10 import Z, exigir_desc, DIR, rasgos, vincular
from contrastes11 import Y


def contextos(x):
    exigir_desc(x.sesion)
    a=x.sort_values("minuto").drop_duplicates(Z)
    a=a[(a.vol>0)&(a.vol<1.5)&(a.frente>=1.5)&(a.hacia!=0)]
    u=x.merge(a[Z],on=Z,validate="many_to_one")
    q=vincular(pd.concat([rasgos(g,m) for m,g in u.groupby("mercado")],ignore_index=True))
    q=q[(q.orden==2)&(q.resultado_inicial!="dentro")].copy()
    q["tipo"]=np.where(q.vol<.5,"vacio","normal")
    q["huella"]=np.where(q.resultado_inicial=="superficial","corta","larga")
    q["rec"]=q.avance10-q.avance3
    q["epoca"]=np.where(q.sesion>=20200101,"reciente","previa")
    q["alternativo"]=(q.tipico<.5)&(q.frente_tip>=1.5)
    return q


def resumen(q):
    filas=[]
    campos=["tipo","huella","tendencia","hacia"]
    for k in [None,"epoca","alternativo"]:
        for indice,g in q.groupby(campos+([k] if k else [])):
            d=g.groupby("sesion")[Y].mean()
            filas.append(dict(corte=k or "todo",grupo="_".join(map(str,indice)),n=len(g),fechas=len(d),
                **d.mean().to_dict(),sin5=d.avance10.sort_values()[:-5].mean(),
                positivos=(d.avance10>0).mean(),delta_disponible=g.delta.notna().sum()))
    return pd.DataFrame(filas)


if __name__=="__main__":
    q=contextos(pd.read_parquet(DIR/"PARED9.parquet"))
    q.to_csv(DIR/"EVENTOS11.csv",index=False)
    resumen(q).round(5).to_csv(DIR/"CONTEXTO11.csv",index=False)
