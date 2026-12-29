"""Desglose posterior para VIX en Russell. Sólo DESC de la tanda 5."""
import pandas as pd
from inventario5 import contraste
from evaluar import DIR, exigir_desc, base_causal, calendario
from cesta4 import medir_cesta
from complementos import aporte


def main():
    x=pd.read_csv(DIR/"SENALES5.csv")
    b=base_causal(pd.read_csv(DIR/"OPERACIONES.csv.gz"))
    exigir_desc(x.sesion)
    exigir_desc(b.sesion)
    r=x[x.pata=="RTY_inventario"].dropna(subset=["miedo"]).copy()
    r["grande"]=r.impulso_pb.abs()>r.impulso_pb.abs().groupby(r.anio).transform("median")
    filas=[]
    for anio in [0,*sorted(r.anio.unique())]:
        g=r[r.anio!=anio]
        filas.append(dict(excluido=anio,**contraste(g,"miedo",("grande",))))
    pd.DataFrame(filas).round(6).to_csv(DIR/"CONTROL5.csv",index=False)
    a=x[(x.pata=="GC_inventario")|x.miedo.eq(True)]
    e=a.groupby("sesion",as_index=False).neto.sum().assign(evento=True)
    dias=calendario()
    info=aporte(e,b.groupby("sesion").neto.sum(),dias)
    y=pd.DataFrame(medir_cesta(a,b,dias,"mixta")).assign(**info)
    y.round(6).to_csv(DIR/"MIXTA5.csv",index=False)
    print(y.groupby(["retencion","extra"])[["cobra_63","pierde_252","media_252"]].mean())
    print(info)


if __name__=="__main__":
    main()
