"""Diagnóstico posterior. Un control por fecha, sin reemplazo, distancia máxima de 10 pb."""
from reloj14 import DIR, pd, np, leer, exigir_desc, base_causal, filtrar
from scipy.optimize import linear_sum_assignment


def parear(g):
    filas=[]
    for (m,a,s),u in g.groupby(["mercado","anio","lado"]):
        t=u[u.evento]
        c=u[~u.evento]
        dist=np.abs(t.mov.to_numpy()[:,None]-c.mov.to_numpy())
        i,j=linear_sum_assignment(np.where(dist<=10,dist,1e6))
        for b,k in zip(i,j):
            if dist[b,k]<=10:
                p,q=t.iloc[b],c.iloc[k]
                filas.append(dict(mercado=m,anio=a,lado=s,sesion=p.sesion,control=q.sesion,
                    distancia=dist[b,k],neto=p.neto,alternativo=q.neto,dif=p.neto-q.neto))
    return pd.DataFrame(filas)


def con_movimiento():
    x=pd.read_csv(DIR/"OPERACIONES14.csv.gz")
    exigir_desc(x.sesion)
    g=x[x.regla=="cierre"].copy()
    g["evento"]=filtrar(g,"union")
    g["anio"]=g.sesion//10000
    for m,h in g.groupby("mercado"):
        b=leer(m,2012)
        ix=pd.to_datetime(h.sesion.astype(str))
        o=b.open.reindex(ix+pd.Timedelta(minutes=570)).to_numpy()
        p=b.open.reindex(ix+pd.Timedelta(minutes=900)).to_numpy()
        g.loc[h.index,"mov"]=np.abs(p/o-1)*1e4
    return g


def main():
    g=con_movimiento()
    p=parear(g)
    p.to_csv(DIR/"UNIDOS14.csv",index=False)
    print(p[p.anio>=2020].groupby(["mercado","lado"]).dif.agg(["size","mean","median"]))
    base=base_causal(pd.read_csv(DIR/"OPERACIONES.csv.gz"))
    exigir_desc(base.sesion)
    ocupadas=base[(base.contrato=="MNQ")&(base.sale_ny.str[-5:]>="15:02")].sesion
    filas=[]
    for m,h in g.groupby("mercado"):
        for lado,u in h.groupby("lado"):
            for e,z in [("previa",u[u.anio<2020]),("reciente",u[u.anio>=2020])]:
                for nombre,a in [("todo",z),("uno",z[z.mov>=100]),("menor",z[z.mov<100])]:
                    for f,y in [("todos",a),("libre",a[~a.sesion.isin(ocupadas)])]:
                        if f=="libre" and (m!="NQ" or e=="previa"):
                            continue
                        filas.append(dict(mercado=m,lado=lado,epoca=e,filtro=nombre,cuenta=f,n=len(y),
                            **y[["bruto","neto","estres","opuesto"]].mean().to_dict(),
                            sin5=y.neto.sort_values()[:-5].sum(),saldo=y.neto.sum()))
    pd.DataFrame(filas).round(5).to_csv(DIR/"IMPULSO14.csv",index=False)


if __name__=="__main__":
    main()
