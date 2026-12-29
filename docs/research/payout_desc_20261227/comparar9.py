"""Tres fechas de control por evento, contraste con igual peso por fecha DESC."""
import numpy as np
import pandas as pd
from sklearn.neighbors import KDTree
from evaluar import DIR, exigir_desc

Y=["paso","rechazo","avance3","avance10"]
X=["prof","rango","minuto","zona","tiempo","tramo"]
ESC=np.array([.10,.45,90,5,.4,.75])


def preparar():
    x=pd.read_parquet(DIR/"PARED9.parquet")
    exigir_desc(x.sesion)
    x["rango"]=np.log1p(x.impulso)
    x["estado"]=4*x.tendencia+2*x.hacia.eq(1)+x.aumento
    x["mitad"]=np.searchsorted(np.sort(x.sesion.unique()),x.sesion)%2
    x["epoca"]=x.sesion.ge(20200101)
    return x[x.hacia.ne(0)].copy()


def pares(x,grupo,extras=(),escala=None,limite=None):
    escala=ESC if escala is None else escala
    out=[]
    for _,g in x.groupby(["mercado","lado","epoca","estado","mitad",*extras]):
        a=g[g[grupo]]
        b=g[~g[grupo]]
        if a.empty or b.sesion.nunique()<3:
            continue
        z=b[X].to_numpy()/escala
        dist,j=KDTree(z).query(a[X].to_numpy()/escala,k=min(len(b),40))
        fechas=b.sesion.to_numpy()[j]
        elegir=np.full((len(a),3),-1)
        ok=(fechas!=a.sesion.to_numpy()[:,None])&(dist<=2)
        if limite is not None:
            ok &= np.abs(b.tiempo.to_numpy()[j]-a.tiempo.to_numpy()[:,None])<=limite
        for k in range(3):
            pos=ok.argmax(1)
            f=np.arange(len(a))
            elegir[:,k]=np.where(ok.any(1),j[f,pos],-1)
            ok &= fechas!=fechas[f,pos,None]
        valido=elegir[:,2]>=0
        if not valido.any():
            continue
        t=a.iloc[valido].copy()
        cont=b[Y+X].to_numpy()[elegir[valido]].mean(1)
        t[["d_"+v for v in Y+X]]=t[Y+X].to_numpy()-cont
        out.append(t)
    return pd.concat(out) if out else pd.DataFrame()


def resumen(z,prueba,grupo):
    if z.empty:
        return dict(prueba=prueba,grupo=grupo,n=0)
    medias=z.groupby("sesion")[Y+["d_"+k for k in Y+X]].mean()
    f=dict(prueba=prueba,grupo=grupo,n=len(z),fechas=len(medias),
           balance=max(abs(medias["d_"+k].mean()/s) for k,s in zip(X,ESC)))
    for v in Y:
        d=medias["d_"+v]
        mes=(d-d.mean()).groupby(d.index//100).sum()
        margen=1.96*np.sqrt((mes**2).sum()*len(mes)/max(1,len(mes)-1))/len(d)
        f.update({v:medias[v].mean(),"dif_"+v:d.mean(),"li_"+v:d.mean()-margen,
                  "ls_"+v:d.mean()+margen})
    return f


def medir(x):
    filas=[]
    def registrar(n,z):
        filas.append(resumen(z,n,"total"))
        if z.empty:
            return
        for clave in ["mitad","mercado","epoca"]:
            for k,u in z.groupby(clave):
                filas.append(resumen(u,n,clave+"_"+str(k)))
        filas.append(resumen(z.sort_values("minuto").drop_duplicates(["mercado","sesion"]),n,"primero"))
    x["vacio"]=x.vol.lt(.5)
    x["pared"]=x.frente.ge(1.5)
    x["posterior"]=x.atras.ge(1.5)
    x["alineado"]=x.delta.gt(0)
    for s in (6,7):
        u=x[x.estado.eq(s)&x.vol.between(0,1.5,inclusive="neither")]
        z=pares(u,"vacio")
        registrar("vacio"+str(s),z)
        for f in ["pared","vuelta"]:
            z=pares(u,"vacio",[f])
            if not z.empty:
                for k,g in z.groupby(f):
                    registrar(str(s)+"_"+f+str(int(k)),g)
    for col,alias in [("vol","pared"),("tipico","tipica")]:
        a=x[x[col].between(0,.5,inclusive="neither")].copy()
        a["frontal"]=a["frente" if col=="vol" else "frente_tip"].ge(1.5)
        z=pares(a,"frontal")
        registrar(alias,z)
        for s,g in z.groupby("estado"):
            registrar(alias+str(s),g)
        if col=="vol":
            registrar("atras",pares(a,"posterior"))
    a=x[x.delta.notna()&x.delta.ne(0)&x.vol.between(0,1.5,inclusive="neither")]
    for k,g in a.groupby("vacio"):
        registrar("delta_"+("vacio" if k else "normal"),pares(g,"alineado"))
    return pd.DataFrame(filas)


if __name__=="__main__":
    medir(preparar()).round(6).to_csv(DIR/"CONTRASTES9.csv",index=False)
