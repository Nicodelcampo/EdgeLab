"""K68: intrasesión. Primera visita por sesión, activo y tipo. Sólo eventos DESC."""
from sensores24 import DIR,pd,np,exigir_desc


def primeros(x,perfil):
    v=x[perfil]
    z=x[v.between(0,.5,inclusive="neither")|v.between(.75,1.25)].copy()
    z["vacio"]=z[perfil]<.5
    z=z.sort_values("minuto").drop_duplicates(["sesion","mercado","vacio"])
    z=z[z.externo.isin([-1,1])].copy()
    z["apoya"]=z.externo==z.lado
    z["grupo"]=2*z.vacio.astype(int)+z.apoya.astype(int)
    z["mes"]=z.sesion//100
    return z


def contraste(g):
    a=g.groupby(["sesion","grupo"]).paso.mean().unstack().reindex(columns=range(4))
    n=a.notna().groupby(a.index//100).sum().to_numpy()
    b=a.groupby(a.index//100).sum().to_numpy()
    w=np.random.default_rng(2626).multinomial(len(n),np.full(len(n),1/len(n)),size=5000)
    den=w@n
    rep=(w@b)/np.where(den>0,den,np.nan)
    coef=np.array([1,-1,-1,1])
    r=a.mean().to_numpy()
    lo,hi=np.nanquantile(rep@coef,[.025,.975])
    return dict(eventos=len(g),sesiones=len(a),meses=len(n),normal_contra=r[0],normal_favor=r[1],
                vacio_contra=r[2],vacio_favor=r[3],dif_vacio=r[3]-r[2],interaccion=r@coef,inf=lo,sup=hi)


def medir():
    x=pd.read_parquet(DIR/"PERFIL26.parquet")
    exigir_desc(x.sesion)
    filas=[]
    for k in ["vol","tipico"]:
        z=primeros(x,k)
        if k=="vol":
            z.to_csv(DIR/"VISITAS26.csv.gz",index=False,compression={"method":"gzip","mtime":0})
        for nombre,g in [("total",z),("regreso",z[(z.tendencia==1)&(z.hacia==1)])]:
            for etapa,y in [("antes",g[g.sesion<20200101]),("reciente",g[g.sesion>=20200101])]:
                for m,u in [("todos",y),*y.groupby("mercado")]:
                    filas.append(dict(perfil=k,contexto=nombre,etapa=etapa,mercado=m,**contraste(u)))
    pd.DataFrame(filas).to_csv(DIR/"CRUCES26.csv",index=False,float_format="%.6f")


if __name__=="__main__":
    medir()
