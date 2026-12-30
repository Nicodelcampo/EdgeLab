"""K68: intrasesión. Sin entradas simultáneas de varios índices."""
from calendario29 import pd,np,DIR,exigir_desc,calendario,serie,rt,PLANES,sim


def mezclar(x):
    z=x.copy()
    z["prioridad"]=z.contrato.map({"MNQ":0,"MES":0,"MYM":1,"M2K":2})
    z["hora_cme"]=np.where(z.inicio>=1080,z.inicio-1440,z.inicio)
    a=z[z.prioridad.notna()].sort_values(["sesion","hora_cme","prioridad"])
    # Queda la primera pata de índice de cada sesión. Se conservan sus reentradas.
    elegida=a.drop_duplicates("sesion")[["sesion","pata"]]
    return pd.concat([z[z.prioridad.isna()],a.merge(elegida,on=["sesion","pata"],validate="m:1")])


def medir():
    x=pd.read_csv(DIR/"OPS29.csv.gz")
    exigir_desc(x.sesion)
    b=mezclar(x[x.original].copy())
    assert len(b)==len(mezclar(b))
    grupos={"base":b}
    rng=np.random.default_rng(32)
    resumen=[]
    for nombre,ks in [("indices",["YM","RTY"]),("trio",["YM","RTY","GC"])]:
        u=x[x.pata.isin(ks)].copy()
        for modo,t in [("sin",u),("con",u[~u.veto])]:
            grupos[nombre+"_"+modo]=mezclar(pd.concat([b,t]))
        total=grupos[nombre+"_con"].neto.sum()
        placebo=[]
        u["anio"]=u.sesion//10000
        celdas=[g for _,g in u.groupby(["pata","anio"])]
        # Sortear únicamente qué oportunidades quedan. La prioridad temporal se aplica después.
        for _ in range(500):
            q=pd.concat([g.iloc[rng.permutation(len(g))[:int((~g.veto).sum())]] for g in celdas])
            placebo.append(mezclar(pd.concat([b,q])).neto.sum())
        resumen.append(dict(grupo=nombre,neto=total,control=np.mean(placebo),
                     p=(1+sum(v>=total for v in placebo))/(1+len(placebo))))
    pd.DataFrame(resumen).to_csv(DIR/"PLACEBO32.csv",index=False)
    d=calendario()
    base=b.groupby("sesion").neto.sum().reindex(d,fill_value=0)
    filas=[]; cuentas=[]
    for nombre,g in grupos.items():
        inc=g.groupby("sesion").neto.sum().reindex(d,fill_value=0)-base
        filas.append(dict(grupo=nombre,n=len(g),agregadas=(~g.original).sum(),desplazadas=len(b)-g.original.sum(),
             total=g.neto.sum(),delta=inc.sum(),sin5=inc.sum()-inc.nlargest(5).sum(),
             inicial=inc[inc.index<20230101].sum(),final=inc[inc.index>=20230101].sum()))
        for sem in [5,77]:
            j=rt.indices(4000,253,len(d),sem)
            for ret in [0,.5,1]:
                p,l=serie(g,d,ret,0)
                for h in [90,252]:
                    cuentas.append(dict(nombre=nombre,retencion=ret,ruedas=h,semilla=sem,
                                        **sim(j[:,:h+1],p,l,PLANES["Flex50_40"])))
    pd.DataFrame(filas).to_csv(DIR/"APORTE32.csv",index=False,float_format="%.6f")
    pd.DataFrame(cuentas).to_csv(DIR/"CUENTA32.csv",index=False,float_format="%.6f")


if __name__=="__main__":
    medir()
