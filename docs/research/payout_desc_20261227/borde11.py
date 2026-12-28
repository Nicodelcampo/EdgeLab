"""Sensibilidad posterior en cuartos de la densidad media, sin elegir nuevo corte."""
import pandas as pd
from evaluar import DIR, exigir_desc


def bordes(q):
    exigir_desc(q.sesion)
    g=q[q.huella=="larga"].copy()
    g["nivel"]=pd.cut(g.vol,[0,.25,.5,.75,1.5],right=False)
    g["franja"]=pd.cut(g.frente,[0,1,1.25,1.5,1.75,2,float("inf")],right=False)
    out=[]
    for (nivel,franja),z in g.groupby(["nivel","franja"],observed=True):
        d=z.groupby("sesion").avance10.mean()
        out.append(dict(nivel=nivel,franja=franja,n=len(z),dias=len(d),avance=d.mean(),
                        mediana=d.median(),sin5=d.sort_values()[:-5].mean()))
    return pd.DataFrame(out)


def vecinos(q):
    exigir_desc(q.sesion)
    out=[]
    for nombre,mask in [("frente_intermedio",(q.vol<.5)&q.frente.between(1,1.5,inclusive="left")),
                        ("zona_vecina",q.vol.between(.5,.75,inclusive="left")&(q.frente>=1.5)),
                        ("ampliada",(q.vol<.5)&(q.frente>=1))]:
        for (huella,epoca),z in q[mask].groupby(["huella","epoca"]):
            d=z.groupby("sesion")[["avance3","avance10","rec"]].mean()
            out.append(dict(grupo=nombre,huella=huella,epoca=epoca,n=len(z),dias=len(d),
                **d.mean().to_dict(),sin5=d.avance10.sort_values()[:-5].mean()))
    return pd.DataFrame(out)


def inversion(x):
    exigir_desc(x.sesion)
    y=x[x.vol.between(.5,.75,inclusive="left")].copy()
    out=[]
    for (t,h,e),z in y.groupby(["tendencia","hacia","epoca"]):
        for m,g in [("todos",z),*z.groupby("mercado")]:
            d=g.groupby("sesion").avance10.mean()
            out.append(dict(direccional=t,hacia=h,epoca=e,mercado=m,n=len(g),dias=len(d),
                            avance=d.mean(),mediana=d.median(),sin5_peores=d.sort_values()[5:].mean()))
    return pd.DataFrame(out)


def placebo(x):
    """Diferencia contra resto normal en estratos con soporte común."""
    exigir_desc(x.sesion)
    z=x[(x.hacia==1)&(x.vol>=.5)].copy()
    z["hora"]=z.minuto//60
    z["vecina"]=z.vol<.75
    out=[]
    for (t,e),g in z.groupby(["tendencia","epoca"]):
        keys=["mercado","hora","lado","huella"]
        c=g[~g.vecina].groupby(keys).avance10.mean().rename("control")
        a=g[g.vecina].join(c,on=keys).dropna(subset=["control"])
        d=a.groupby("sesion")[["avance10","control"]].mean()
        out.append(dict(direccional=t,epoca=e,n=len(a),dias=len(d),**d.mean().to_dict(),
                        diferencia=(d.avance10-d.control).mean()))
    return pd.DataFrame(out)


if __name__=="__main__":
    bordes(pd.read_csv(DIR/"VISITAS11.csv")).round(4).to_csv(DIR/"BORDES11.csv",index=False)
    vecinos(pd.read_csv(DIR/"VISITAS11.csv")).round(5).to_csv(DIR/"VECINOS11.csv",index=False)
    inversion(pd.read_csv(DIR/"EVENTOS11.csv")).round(5).to_csv(DIR/"INVERSION11.csv",index=False)
    placebo(pd.read_csv(DIR/"EVENTOS11.csv")).round(5).to_csv(DIR/"PLACEBO11.csv",index=False)
