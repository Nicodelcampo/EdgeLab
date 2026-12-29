"""Segundas visitas del mismo lado con y sin pared. K68 heredado."""
import numpy as np
import pandas as pd
from memoria10 import DIR, exigir_desc, Z, rasgos, vincular


def seleccionar(x):
    exigir_desc(x.sesion)
    u=x[(x.tendencia==1)&(x.vol>0)&(x.vol<1.5)]
    a=u.sort_values("minuto").drop_duplicates(Z)
    u=u.merge(a[a.hacia==1][Z],on=Z,validate="many_to_one")
    u=pd.concat([rasgos(g,m) for m,g in u.groupby("mercado")],ignore_index=True)
    q=vincular(u)
    q=q[q.orden==2].copy()
    assert q.hacia.eq(1).all()
    q["tipo"]=np.where(q.vol<.5,"vacio","normal")
    q["frontal"]=np.select([q.frente<.5,q.frente<1.5],["bajo","medio"],default="pared")
    q["huella"]=q.resultado_inicial.map(dict(paso="larga",profundo="larga",superficial="corta",dentro="dentro"))
    q["rec"]=q.avance10-q.avance3
    q["epoca"]=np.where(q.sesion>=20200101,"reciente","previa")
    q["inicio"]=np.where(q.avance3<0,"negativo","otro")
    q["cerca"]=q.distancia.eq(1)
    return q


if __name__=="__main__":
    seleccionar(pd.read_parquet(DIR/"PARED9.parquet")).to_csv(DIR/"VISITAS11.csv",index=False)
