"""Indicadores públicos Cboe. Sólo cierres DESC y operaciones K68 de frecuencia6."""
import csv
import os
from pathlib import Path
import numpy as np
import pandas as pd
from evaluar import DIR, a5_bloque, exigir_desc, mcal

SIMBOLOS="VIX VXN RVX OVX GVZ VIX9D VIX3M VIX6M VIX1Y VVIX SKEW VXD".split()
PROPIO={"RTY":"RVX","GC":"GVZ","YM":"VXD"}


def leer(ruta,cal):
    permitidas={d for d in cal if a5_bloque(int(d))=="DESC"}
    series={}
    tabla=[]
    for s in SIMBOLOS:
        valores={}
        with (ruta/(s+".csv")).open(encoding="utf-8-sig") as f:
            for fila in csv.DictReader(f):
                mm,dd,yy=map(int,fila["DATE"].split("/"))
                d=yy*10000+mm*100+dd
                if d not in permitidas:
                    continue
                v=fila.get("CLOSE",fila.get(s))
                if v in ("",None,"."):
                    continue
                assert d not in valores
                valores[d]=float(v)
        a=pd.Series(valores).sort_index()
        exigir_desc(a.index)
        assert np.isfinite(a).all()
        series[s]=a.where(a>0)
        tabla.append(dict(serie=s,inicio=a.index.min(),fin=a.index.max(),cierres=a.gt(0).sum(),
                          no_positivos=a.le(0).sum(),url=f"https://cdn.cboe.com/api/global/us_indices/daily_prices/{s}_History.csv"))
    return pd.DataFrame(series).reindex(cal),pd.DataFrame(tabla)


def medir(x,serie,meses):
    exigir_desc(x.sesion)
    filas=[]
    casos=[]
    for m,s in PROPIO.items():
        g=x[(x.regla==m+"_revierte")&x.evento&(x.sesion>=20200101)].copy()
        n=len(g)
        z=serie[[s,"VIX","VIX9D"]]
        datos=z.shift(1).join(z.shift(2).add_suffix("_2"))
        datos["d1"]=z.index.to_series().shift(1)
        datos["d2"]=z.index.to_series().shift(2)
        g=g.join(datos,on="sesion").dropna(subset=datos.columns)
        for k in ["d1","d2"]:
            g[k]=g[k].astype(int)
            exigir_desc(g[k])
        assert ((g.d2<g.d1)&(g.d1<g.sesion)).all()
        g["alto"]=g.VIX>22
        g["curva"]=g.VIX9D>g.VIX
        g["sube"]=g[s]>g[s+"_2"]
        g["relativo"]=g[s]/g.VIX>g[s+"_2"]/g.VIX_2
        filtros=["alto","curva","sube","relativo"]
        casos.append(g[["sesion","regla","d1","d2","bruto","costo","neto","estres","riesgo"]+filtros])
        for k in ["base"]+filtros:
            a=g if k=="base" else g[g[k]]
            c=g.loc[~g.index.isin(a.index)]
            r=(a.neto/a.riesgo).groupby(a.sesion//100).sum().reindex(meses,fill_value=0)
            filas.append(dict(mercado=m,filtro=k,original=n,n=len(a),mes=len(a)/len(meses),
                proyectadas=14*len(a)/len(meses),bruto=a.bruto.mean(),neto=a.neto.mean(),
                adverso=a.estres.mean(),descartadas=c.neto.mean(),R_mes=r.mean(),
                t_mes=r.mean()*np.sqrt(len(r))/r.std() if r.std()>0 else np.nan,positivos=(r>0).mean()))
    return pd.DataFrame(filas),pd.concat(casos)


if __name__=="__main__":
    cal=pd.Index(mcal.get_calendar("NYSE").valid_days("2006-01-01","2026-09-30").strftime("%Y%m%d").astype(int))
    z,tabla=leer(Path(os.environ["CBOE_DIR"]),cal)
    tabla.to_csv(DIR/"COBERTURA13.csv",index=False)
    meses=sorted({d//100 for d in cal if d>=20200101 and a5_bloque(int(d))=="DESC"})
    assert len(meses)==46
    a,b=medir(pd.read_csv(DIR/"OPERACIONES6.csv.gz"),z,meses)
    a.round(5).to_csv(DIR/"CBOE13.csv",index=False)
    b.to_csv(DIR/"CASOS13.csv",index=False)
