"""Observación prospectiva manual en demo. No abre cuentas ni envía órdenes."""
from pathlib import Path
import sys
import pandas as pd
import numpy as np
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[2]))
from edgelab.sdk import calendario_japon as jp


def plantilla(year):
    pagos=set().union(*(jp.dias_de_pago(year,year,d) for d in [5,10,15,20,25]))
    filas=[]
    for dia in sorted(pagos):
        t=pd.Timestamp(str(dia)+" 00:55:00",tz="UTC")
        for plazo in [300,5]:
            filas.append(dict(senal_utc=t.isoformat(),buenos_aires=t.tz_convert("America/Argentina/Buenos_Aires").isoformat(),
                simbolo="USDJPY",lado="PUT",plazo_s=plazo,plataforma="",mercado="",estado="",pago_pct="",
                aceptada_utc="",vence_utc="",apertura="",cierre="",resultado="",ref_apertura="",ref_cierre="",nota=""))
    return pd.DataFrame(filas)


def comparar(x):
    x=x.copy()
    if x.empty or not x.estado.isin(["no_ofrece","rechazada","liquidada"]).all():
        raise ValueError("Indicar el estado de cada observación")
    claves=["plataforma","mercado","simbolo","plazo_s"]
    if x[claves+["senal_utc"]].isna().any().any() or x.duplicated(claves+["senal_utc"]).any():
        raise ValueError("Identificación incompleta o duplicada")
    if not (x.lado.eq("PUT")&x.simbolo.eq("USDJPY")&x.mercado.isin(["regular","OTC"])).all():
        raise ValueError("Sólo USDJPY PUT, regular u OTC separado")
    for k in ["aceptada_utc","vence_utc","senal_utc"]:
        x[k]=pd.to_datetime(x[k],utc=True,format="mixed")
    x["latencia"]=(x.aceptada_utc-x.senal_utc).dt.total_seconds()
    x["duracion"]=(x.vence_utc-x.aceptada_utc).dt.total_seconds()
    filas=[]
    for grupo,z in x.groupby(claves):
        a=z[z.estado=="liquidada"].copy()
        if not a.empty:
            campos=["pago_pct","apertura","cierre","ref_apertura","ref_cierre","duracion","latencia"]
            a[campos]=a[campos].apply(pd.to_numeric)
            if (not np.isfinite(a[campos]).all().all() or not a.pago_pct.between(0,100).all()
                or not a.resultado.isin(["gana","pierde","devuelta"]).all() or (a.duracion<=0).any()
                or (a.latencia<0).any() or (a[campos[1:5]]<=0).any().any()):
                raise ValueError("Revisar tiempos, precios, pagos y liquidaciones")
        real=np.select([a.resultado=="gana",a.resultado=="pierde"],[a.pago_pct/100,-1.],default=0.)
        ref=np.sign(a.ref_apertura-a.ref_cierre)
        filas.append(dict(zip(claves,grupo),observadas=len(z),liquidadas=len(a),ausentes=(z.estado=="no_ofrece").sum(),
            rechazadas=(z.estado=="rechazada").sum(),demora_mediana=a.latencia.median(),duracion_mediana=a.duracion.median(),
            pago_medio=a.pago_pct.mean(),cambios_signo=(ref!=np.sign(a.apertura-a.cierre)).sum(),
            neto=real.sum(),ev_real=real.mean() if len(a) else np.nan,
            ev_ref90=np.where(ref>0,.9,np.where(ref<0,-1.,0.)).mean() if len(a) else np.nan))
    return pd.DataFrame(filas)


if __name__=="__main__":
    if len(sys.argv)==1:
        plantilla(2027).to_csv(D/"DEMO41.csv",index=False)
    else:
        print(comparar(pd.read_csv(sys.argv[1])).to_string(index=False))
