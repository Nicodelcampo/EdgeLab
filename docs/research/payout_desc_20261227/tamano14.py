"""Sensibilidad posterior. Escalar sólo el componente MNQ de cierre."""
from aporte14 import (DIR, pd, np, calendario, base_causal, preparar, exigir_desc,
                      rt, serie, extra_neto, PLANES)


def sim(J,p,lo,plan):
    R=rt.rotar(J.copy(),np.stack([p,p]),np.stack([lo,lo]),plan[None,:],
        np.zeros(1,np.int64),np.ones(1),np.ones(1),500.,1.,1,1,1,0,1e18,0,0.,0.,0.,-1,10,0)
    return dict(cobro=(R[:,7]>=0).mean(),caja=R[:,1].mean(),mediana=np.median(R[:,1]),
                pierde=(R[:,1]<0).mean(),quemadas=R[:,4].mean(),gasto=R[:,10].mean())


def main():
    dias=calendario()
    b=base_causal(pd.read_csv(DIR/"OPERACIONES.csv.gz"))
    x=pd.read_csv(DIR/"OPERACIONES14.csv.gz")
    exigir_desc(x.sesion)
    exigir_desc(b.sesion)
    g=preparar(x[x.sesion.isin(dias)],b)
    filas=[]
    for sem in [5,77]:
        J=rt.indices(4000,253,len(dias),sem)
        for ret in [.3,.5]:
            p,l=serie(b,dias,ret,0)
            for nombre in ["base","cierre_libre","juntos","juntos_venta"]:
                for factor in ([ret,0] if nombre!="base" else [0]):
                    for tam in ([1,2] if nombre!="base" else [0]):
                        a,h=p.copy(),l.copy()
                        if tam:
                            for pata,u in g[nombre].groupby("pata"):
                                v,w=serie(extra_neto(u,factor),dias,1,0)
                                mult=tam if pata=="cierre" else 1
                                a+=v*mult
                                h+=w*mult
                        for firma,plan in PLANES.items():
                            for dias_sim in (42,90):
                                filas.append(dict(sem=sem,ret=ret,extra=factor,grupo=nombre,tam=tam,
                                    firma=firma,h=dias_sim,**sim(J[:,:dias_sim+1],a,h,plan)))
    pd.DataFrame(filas).round(6).to_csv(DIR/"TAMANO14.csv",index=False)


if __name__=="__main__":
    main()
