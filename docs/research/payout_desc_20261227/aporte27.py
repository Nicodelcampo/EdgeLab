"""K68: intrasesión. Sólo DESC. Referencias separadas, sin solapamiento en cuenta."""
from evaluar import pd,np,DIR,calendario,serie,rt,PLANES,exigir_desc
from tamano14 import sim
from edgelab.sdk.en_cuenta import conservacion


def datos():
    e=pd.read_csv(DIR/"OPS23.csv.gz")
    x=pd.read_csv(DIR/"OPS24.csv.gz")
    s=pd.read_csv(DIR/"SENSORES24.csv.gz")
    for a in [e,x,s]:
        exigir_desc(a.sesion)
    cl=s[s.mercado=="CL"].set_index("sesion")
    a=x[x.CL.notna()].copy()
    a["fijo"]=(a.sesion.map(cl.rango)>.01)&a.sesion.map(cl.flujo).eq(a.lado)
    a["minimo"]=np.where(a.lado==1,a.largo_min,a.corto_min)-a.costo
    a["pata"]="MNQ"
    a["riesgo"]=240
    e=e[(e.sesion>=20200101)&~e.veto].copy()
    e=e.assign(pata="MES",minimo=e.peor,riesgo=240)
    return a,e


def medir():
    a,e=datos()
    d=calendario()
    rec=a[a.sesion>=20200101]
    n=rec[rec.CL.eq(False)]
    solo=n[~n.sesion.isin(e.sesion)]
    comun=n.merge(e,on="sesion",validate="1:1")
    diario=pd.DataFrame({k:t.set_index("sesion").neto.reindex(d,fill_value=0) for k,t in [("MNQ",n),("MES",e)]})
    pd.DataFrame([dict(comunes=len(comun),mismo_lado=(comun.lado_x==comun.lado_y).sum(),
                       correlacion=diario.MNQ.corr(diario.MES),
                       correlacion_comunes=comun.neto_x.corr(comun.neto_y))]).to_csv(DIR/"SOLAPE27.csv",index=False)
    filas=[]
    for filtro in ["CL","fijo"]:
        for etapa,g in [("antes",a[a.sesion<20200101]),("reciente",rec),("sin2022",rec[rec.sesion//10000!=2022]),
                        ("desde2023",rec[rec.sesion>=20230101]),*rec.groupby(rec.sesion//10000)]:
            u=g[g[filtro].eq(False)]
            filas.append(dict(filtro=filtro,etapa=etapa,n=len(u),bruto=u.bruto.mean(),neto=u.neto.mean(),
                              adverso=u.estres.mean(),sin5=u.neto.sort_values().iloc[:-5].mean(),
                              delta=u.neto.sum()-g.neto.sum()))
    pd.DataFrame(filas).to_csv(DIR/"ESTABILIDAD27.csv",index=False,float_format="%.6f")
    grupos={"ES":e,"sin_filtro":rec,"MNQ":n,"ES_prioridad":pd.concat([e,solo]),"MNQ_libre":solo}
    cuentas=[]
    for k,t in grupos.items():
        assert t.sesion.is_unique
        print(k,len(t),t.neto.mean(),flush=True)
        for ret in [0,conservacion()["energia"],.5,1]:
            p,l=serie(t,d,ret,0)
            for sem in [5,77]:
                J=rt.indices(4000,253,len(d),sem)
                for h in [90,252]:
                    r=sim(J[:,:h+1],p,l,PLANES["Flex50_40"])
                    cuentas.append(dict(grupo=k,retencion=ret,semilla=sem,ruedas=h,**r))
    pd.DataFrame(cuentas).to_csv(DIR/"CUENTA27.csv",index=False,float_format="%.6f")


if __name__=="__main__":
    medir()
