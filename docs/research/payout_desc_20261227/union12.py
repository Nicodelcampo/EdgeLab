"""Diagnóstico de costos, un micro sintético. Control de reloj y dirección matinal."""
import numpy as np
import pandas as pd
from origen12 import DIR, exigir_desc, leer, costos, elegible
MICRO=dict(ES="MES",NQ="MNQ",YM="MYM",RTY="M2K",GC="MGC",CL="MCL")


def separar(x):
    exigir_desc(x.sesion)
    out=[]
    for (m,d),g in x[x.rama=="B"].groupby(["mercado","sesion"]):
        ultimo=-100
        for k,h in g.groupby("minuto"):
            if k-ultimo<10 or h.lado.nunique()!=1:
                continue
            out.append(dict(mercado=m,sesion=d,minuto=k,signo=-h.lado.iloc[0],perfiles=len(h)))
            ultimo=k
    return pd.DataFrame(out)


def medir(m,x):
    b=leer(m,2008,volumen=True).between_time("09:30","15:54")
    dias=b.groupby("ses").size()
    fechas=np.array([d for d,n in dias.items() if n==385 and elegible(d,m)])
    b=b[b.ses.isin(fechas)]
    o,h,l,c,v=[b[k].to_numpy().reshape(-1,385) for k in ("open","high","low","close","volume")]
    tick=costos.tick_size(m)
    rango=np.rint((h[:,:120].max(1)-l[:,:120].min(1))/tick)
    mov=np.rint((c[:,119]-o[:,0])/tick)
    valido=(abs(mov)>=.5*rango)&(rango>=31)&(v[:,:120].sum(1)>0)
    contrato=MICRO[m]
    punto=costos.tick_value_usd(contrato)/costos.tick_size(contrato)
    costo=costos.friccion_rt_usd(contrato)
    out=[]
    for a in x.itertuples(index=False):
        i=np.searchsorted(fechas,a.sesion)
        assert fechas[i]==a.sesion and valido[i]
        k=a.minuto-570
        pares=valido&(np.sign(mov)==np.sign(mov[i]))&(fechas//10000==a.sesion//10000)&(fechas!=a.sesion)
        assert pares.any()
        bruto=(c[:,k+10]-o[:,k+1])*a.signo*punto
        out.append(dict(**a._asdict(),contrato=contrato,entrada=o[i,k+1],salida=c[i,k+10],
                     bruto=bruto[i],costo=costo,neto=bruto[i]-costo,control_bruto=bruto[pares].mean(),
                     control_neto=bruto[pares].mean()-costo,pares=pares.sum()))
    return pd.DataFrame(out)


def resumen(x):
    filas=[]
    for e,g in x.groupby(x.sesion>=20200101):
        for m,a in [("todos",g),*g.groupby("mercado")]:
            d=a.groupby("sesion").neto.sum()
            filas.append(dict(reciente=e,mercado=m,n=len(a),dias=len(d),
                **a[["bruto","costo","neto","control_bruto","control_neto"]].mean().to_dict(),
                total=d.sum(),sin5=d.sort_values()[:-5].sum(),positivos=(d>0).mean()))
    return pd.DataFrame(filas)


if __name__=="__main__":
    s=separar(pd.read_csv(DIR/"EVENTOS12.csv"))
    x=pd.concat([medir(m,g) for m,g in s.groupby("mercado")])
    x.to_csv(DIR/"MICROS12.csv",index=False)
    resumen(x).round(4).to_csv(DIR/"COSTO12.csv",index=False)
