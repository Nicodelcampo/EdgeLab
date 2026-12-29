"""Diferencia de cambios con errores por mes y sensibilidades dejando un año fuera."""
from cierre15 import DIR,pd,np,exigir_desc


def cambios(x):
    filas=[]
    for evento,g in x[x.era!="previa"].groupby("evento"):
        for col in ("neto_pb","sin_stop_pb","neto"):
            for anio in [0,*sorted(g.anio.unique())]:
                y=g[g.anio!=anio].copy()
                y["post"]=y.era=="posterior"
                valor=0
                scores=[]
                for (post,mj),h in y.groupby(["post","mj"]):
                    signo=1 if post==mj else -1
                    valor+=signo*h[col].mean()
                    scores.append(signo*(h[col]-h[col].mean())/len(h))
                s=pd.concat(scores)
                margen=1.96*np.linalg.norm(s.groupby(y.sesion//100).sum())
                filas.append(dict(evento=evento,variable=col,excluir=anio,n=len(y),cambio=valor,
                                   inferior=valor-margen,superior=valor+margen))
    return pd.DataFrame(filas)


if __name__=="__main__":
    x=pd.read_csv(DIR/"CIERRE15.csv")
    exigir_desc(x.sesion)
    a=cambios(x)
    print(a[(a.excluir==0)|(a.evento&(a.variable=="neto_pb"))].round(2))
    a.to_csv(DIR/"CAMBIOS15.csv",index=False)
