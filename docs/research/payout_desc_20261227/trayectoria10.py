"""Descomposición posterior. El cruce futuro nunca es filtro de entrada."""
import pandas as pd
from evaluar import DIR, exigir_desc

def calcular():
    x=pd.read_parquet(DIR/"PARED9.parquet")
    exigir_desc(x.sesion)
    p=pd.read_csv(DIR/"PARES10.csv")
    r=pd.read_csv(DIR/"REENTRADAS10.csv")
    exigir_desc(r.sesion)
    exigir_desc(p.sesion)
    exigir_desc(p.fecha_control)
    z=r[(r.orden==2)&r.resultado_inicial.isin(["paso","profundo"])]
    filas=[]
    def medir(n,g):
        d=g.groupby("sesion")[["avance3","avance10","paso","tiempo","vol"]].mean()
        filas.append(dict(grupo=n,n=len(g),dias=len(d),**d.mean().to_dict()))
    medir("segunda",z)
    for tipo,g in p.groupby("huella"):
        for nombre,a,b in [("vacio","sesion","minuto"),("normal","fecha_control","min_control")]:
            h=g[["mercado",a,b]].rename(columns={a:"sesion",b:"minuto"}).merge(
                x,on=["mercado","sesion","minuto"],validate="many_to_one")
            assert len(h)==len(g)
            h["sesion"]=g.sesion.to_numpy()
            k=tipo+"_"+nombre
            medir(k,h)
            for j,u in h.groupby("paso"):
                medir(k+"_paso"+str(j),u)
            for m in sorted(h.mercado.unique()):
                medir(k+"_sin_"+m,h[h.mercado!=m])
            for era,u in h.groupby(h.sesion>=20200101):
                medir(k+"_reciente"+str(era),u)
    return pd.DataFrame(filas)

if __name__=="__main__":
    calcular().round(5).to_csv(DIR/"TRAYECTORIA10.csv",index=False)
