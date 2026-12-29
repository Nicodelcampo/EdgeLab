"""Sensibilidades posteriores. Misma muestra DESC, sin cambio de umbrales."""
from comparar9 import preparar, pares, resumen, ESC, X, np, pd, DIR
from perfil8 import perfil, leer, costos


def vecinos(m,x):
    b=leer(m,2008).between_time("09:30","11:29")
    tick=costos.tick_size(m)
    out=[]
    for d,g in x.groupby("sesion"):
        a=b.loc[pd.Timestamp(str(d)):pd.Timestamp(str(d))+pd.Timedelta(hours=12)]
        l,h,c=[np.rint(a[k].to_numpy()/tick) for k in ("low","high","close")]
        t=perfil(l,h,c,np.ones(len(a)))[3]
        out.append(pd.Series((t/t.mean())[(g.zona+g.lado).to_numpy()],index=g.index))
    return pd.concat(out)


def analizar(x):
    x=x[x.estado.isin([6,7])].copy()
    x["t_frente"]=pd.concat([vecinos(m,g) for m,g in x.groupby("mercado")])
    out=[]
    for tipo,col,pcol in [("original","vol","frente"),("tiempo_cercano","vol","frente"),
                           ("tipico","tipico","frente_tip"),("sin_ajuste","vol","frente"),
                           ("solo_tiempo","tiempo","t_frente")]:
        escala=ESC.copy()
        if tipo in ("solo_tiempo","sin_ajuste"):
            escala[4]=np.inf
        a=x[x[col].between(0,1.5,inclusive="neither")].copy()
        a["bajo"]=a[col]<.5
        a["alta"]=a[pcol]>=1.5
        for estado in (6,7):
            u=a[a.estado==estado]
            for caso,y,grupo in [("vacio",u[u.alta],"bajo"),("pared",u[u.bajo],"alta")]:
                z=pares(y,grupo,escala=escala,limite=.1 if tipo=="tiempo_cercano" else None)
                for sub,g in [("todo",z),("distancia",pares(y,grupo,["distancia"],escala=escala,
                          limite=.1 if tipo=="tiempo_cercano" else None))]:
                    f=resumen(g,tipo,sub)
                    if not g.empty:
                        f["delta_tiempo"]=g.groupby("sesion").d_tiempo.mean().mean()
                        f["positivos"]=g.avance10.gt(0).groupby(g.sesion).mean().mean()
                    out.append(dict(estado=estado,caso=caso,**f))
    return pd.DataFrame(out)


if __name__=="__main__":
    analizar(preparar()).round(6).to_csv(DIR/"CONTROL9.csv",index=False)
