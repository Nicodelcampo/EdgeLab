"""Diagnóstico posterior. ORB desplazadas por NQ_rescate contra días ORB del mismo año y lado."""
import numpy as np
import pandas as pd
from evaluar import DIR, base_causal, calendario, exigir_desc


def main():
    dias=calendario()
    base=base_causal(pd.read_csv(DIR/"OPERACIONES.csv.gz"))
    x=pd.read_csv(DIR/"FUENTES_OPS.csv.gz")
    exigir_desc(base.sesion)
    exigir_desc(x.sesion)
    x=x[(x.pata=="NQ_rescate") & x.evento & x.sesion.isin(dias)].copy()
    x["entra_ny"]=(pd.to_datetime(x.sesion.astype(str))+pd.to_timedelta(x.inicio,unit="m")).dt.strftime("%Y-%m-%d %H:%M")
    s=base_causal(pd.concat([base,x],ignore_index=True))
    f=s[s.pata=="NQ_rescate"]
    orb=base[(base.pata=="ORB_NQ")&(pd.to_datetime(base.entra_ny).dt.strftime("%H:%M")>="10:02")].copy()
    orb["anio"]=orb.sesion//10000
    z=orb[orb.sesion.isin(f.sesion)]
    assert len(z)==len(base)+len(f)-len(s)
    rng=np.random.default_rng(71)
    y=np.zeros(10000)
    for (a,l),g in z.groupby(["anio","lado"]):
        v=orb[(orb.anio==a)&(orb.lado==l)].neto.to_numpy()
        y+=np.array([rng.choice(v,size=len(g),replace=False).sum() for _ in y])
    print(len(z),z.neto.sum(),(1+(y<=z.neto.sum()).sum())/(len(y)+1),np.quantile(y,[.025,.975]))
    print(len(f),f.neto.mean(),f.neto.sort_values()[:-5].mean())


if __name__=="__main__":
    main()
