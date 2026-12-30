"""K68: intrasesión. Prueba de dependencia de oro en el agregado de 32."""
from aporte32 import DIR,pd,np,mezclar,calendario,serie,rt,PLANES,sim,exigir_desc


def medir():
    x=pd.read_csv(DIR/"OPS29.csv.gz")
    exigir_desc(x.sesion)
    b=mezclar(x[x.original])
    d=calendario()
    base=b.groupby("sesion").neto.sum().reindex(d,fill_value=0)
    series=[];cuentas=[]
    for nombre,ks in [("oro",["GC"]),("trio",["GC","RTY","YM"])]:
        for filtro in [False,True]:
            u=x[x.pata.isin(ks)&(~x.veto| (not filtro))]
            a=mezclar(pd.concat([b,u]))
            g=a[a.original]
            nuevas=a[~a.original]
            for c in ["neto","demora","estres"]:
                inc=g.groupby("sesion").neto.sum().reindex(d,fill_value=0)-base
                inc+=nuevas.groupby("sesion")[c].sum().reindex(d,fill_value=0)
                series.append(dict(grupo=nombre,filtro=filtro,caso=c,n=len(nuevas),
                                   delta=inc.sum(),sin5=inc.sum()-inc.nlargest(5).sum()))
            p,l=serie(g,d,.5,0)
            for ret in [0,.5]:
                q,t=serie(nuevas,d,ret,0)
                for sem in [5,77]:
                    j=rt.indices(4000,253,len(d),sem)
                    for h in [90,252]:
                        cuentas.append(dict(grupo=nombre,filtro=filtro,retencion=ret,semilla=sem,ruedas=h,
                             **sim(j[:,:h+1],p+q,l+t,PLANES["Flex50_40"])))
    pd.DataFrame(series).to_csv(DIR/"ORO33.csv",index=False,float_format="%.6f")
    pd.DataFrame(cuentas).to_csv(DIR/"CUENTA33.csv",index=False,float_format="%.6f")


if __name__=="__main__":
    medir()
