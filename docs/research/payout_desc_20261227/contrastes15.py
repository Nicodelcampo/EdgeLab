"""Contrastes de escala, actividad y calendario."""
import pandas as pd
import numpy as np
from scipy.optimize import linear_sum_assignment
from cierre15 import DIR, exigir_desc, FACTORES


def parear(g):
    filas=[]
    for _,a in g.groupby(["era","anio","lado"]):
        u=a[a.evento]
        v=a[~a.evento]
        mov=abs(u.mov.to_numpy()[:,None]-v.mov.to_numpy())
        ran=abs(u.rango.to_numpy()[:,None]-v.rango.to_numpy())
        distancia=np.where((mov<=10)&(ran<=25),mov/10+ran/25,1e6)
        i,j=linear_sum_assignment(distancia)
        for r,t in zip(i,j):
            if distancia[r,t]>=1e6:
                continue
            b,c=u.iloc[r],v.iloc[t]
            filas.append(dict(era=b.era,lado=b.lado,sesion=b.sesion,control=c.sesion,
                d_mov=mov[r,t],d_rango=ran[r,t],neto=b.neto,otro=c.neto,
                dif=b.neto-c.neto,dif_pb=b.neto_pb-c.neto_pb))
    return pd.DataFrame(filas)


def margen(x,dif):
    v=(x-x.mean()).groupby(dif//100).sum()
    return 1.96*np.linalg.norm(v)/len(x)


def medir(g):
    filas=[]
    def agregar(k,h,nombre):
        if h.empty:
            return
        filas.append(dict(prueba=k,grupo=nombre,n=len(h),**h[["bruto","costo","neto","estres","demora",
            "bruto_pb","neto_pb","mov","rango","fraccion","primero_pb","ultimo_pb","sin_stop_pb","stop"]].mean().to_dict(),
            mediana=h.neto.median(),sin5=h.neto.sort_values()[:-5].mean() if len(h)>5 else np.nan,
            margen_pb=margen(h.neto_pb,h.sesion)))
    for era,y in [*g.groupby("era"),("reciente",g[g.sesion>=20200101])]:
        for e,h in y.groupby("evento"):
            agregar("epoca",h,f"{era}_{int(e)}")
            for mj,a in h.groupby("mj"):
                agregar("calendario",a,f"{era}_{int(e)}_{int(mj)}")
        z=y[y.evento]
        for f in FACTORES+["lado"]:
            for valor,h in z.groupby(f):
                agregar(f,h,f"{era}_{int(valor)}")
                if era=="reciente":
                    agregar(f+"_libre",h[h.libre],str(int(valor)))
    return pd.DataFrame(filas)


if __name__=="__main__":
    g=pd.read_csv(DIR/"CIERRE15.csv")
    exigir_desc(g.sesion)
    parear(g).to_csv(DIR/"PARES15.csv",index=False)
    medir(g).round(6).to_csv(DIR/"SENSORES15.csv",index=False)
