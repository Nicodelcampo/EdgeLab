"""Contrastes de trayectoria. Diferencias pareadas por fecha del vacío."""
import pandas as pd
import numpy as np
from evaluar import DIR, exigir_desc

Y=["avance3","avance10","rec"]


def emparejar(q):
    filas=[]
    normales=q[q.tipo=="normal"]
    for a in q[q.tipo=="vacio"].itertuples():
        b=normales[(normales.mercado==a.mercado)&(normales.lado==a.lado)&
                   (normales.epoca==a.epoca)&(normales.frontal==a.frontal)&
                   (normales.resultado_inicial==a.resultado_inicial)&
                   (normales.sesion!=a.sesion)&((normales.minuto-a.minuto).abs()<=60)]
        if b.empty:
            continue
        d=(b.minuto-a.minuto).abs()/60+(b.prof-a.prof).abs()+abs(np.log(b.impulso/a.impulso))
        extra=abs(np.log(b.tiempo/a.tiempo))+(b.distancia!=a.distancia).astype(int)
        for regla,score in [("base",d),("ajuste",d+extra)]:
            c=b.loc[score.idxmin()]
            filas.append(dict(regla=regla,sesion=a.sesion,mercado=a.mercado,minuto=a.minuto,
                frontal=a.frontal,huella=a.huella,control=c.sesion,min_control=c.minuto,
                tiempo=a.tiempo,t_control=c.tiempo,impulso=a.impulso,i_control=c.impulso,
                **{k:getattr(a,k)-c[k] for k in Y}))
    return pd.DataFrame(filas)


def medir(q,p):
    filas=[]
    def registrar(nombre,g,grupos):
        for k,z in g.groupby(grupos):
            d=z.groupby("sesion")[Y].mean()
            filas.append(dict(prueba=nombre,grupo="_".join(map(str,k)),n=len(z),fechas=len(d),
                **d.mean().to_dict(),mediana=d.rec.median(),positivo=(d.rec>0).mean(),
                sin5=d.rec.sort_values()[:-5].mean(),sin5_final=d.avance10.sort_values()[:-5].mean()))
    registrar("general",q,["tipo","huella","frontal"])
    registrar("pares",p,["regla","huella","frontal"])
    v=q[q.tipo=="vacio"].copy()
    v["pared"]=np.where(v.frontal=="pared","con","sin")
    registrar("agrupado",v,["huella","pared"])
    for k in ["epoca","inicio","cerca"]:
        registrar(k,v,["huella","pared",k])
    registrar("amplio",v,["huella","epoca"])
    return pd.DataFrame(filas)


if __name__=="__main__":
    q=pd.read_csv(DIR/"VISITAS11.csv")
    exigir_desc(q.sesion)
    p=emparejar(q)
    p.to_csv(DIR/"PARES11.csv",index=False)
    medir(q,p).round(5).to_csv(DIR/"DENSIDAD11.csv",index=False)
