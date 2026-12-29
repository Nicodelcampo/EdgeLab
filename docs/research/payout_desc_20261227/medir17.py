"""K68 heredado del panel DESC. Contraste por mes y control por año, hora, instrumento y lado."""
from union17 import DIR, pd, np, exigir_desc, elegir, juntar, proyectar_a5, MERCADOS, VOTOS

FAMILIAS=["union","absorcion"]


def operaciones(a,k):
    x=a[a[k]!=0].copy()
    x["lado"]=x[k]
    x["familia"]=k
    for campo,suf in [("bruto",""),("minimo","_min"),("duracion","_dur")]:
        x[campo]=np.where(x.lado>0,x["largo"+suf],x["corto"+suf])
    x["neto"]=x.bruto-x.costo
    x["estres"]=x.bruto-x.adverso
    x["control"]=np.where(x.lado>0,x.ref_largo,x.ref_corto)-x.costo
    x["extra"]=x.neto-x.control
    return x


def azar(z):
    if len(z)<2:
        return 1.
    s=np.random.default_rng(1717).choice([-1,1],size=(19999,len(z)))
    return (1+np.sum((s*z.to_numpy()).sum(1)>=z.sum()-1.e-8))/20000


def metricas(x):
    diario=x.groupby("sesion").neto.sum()
    meses=x.groupby(x.sesion//100)[["neto","extra"]].sum()
    proy=proyectar_a5(len(x),"2020-01","2026-09")
    return dict(n=len(x),mensual=proy["ops_mes"],rep=proy["ops_rep"],bruto=x.bruto.mean(),
                costo=x.costo.mean(),neto=x.neto.mean(),estres=x.estres.mean(),
                inicial=x.loc[x.sesion<20230101,"neto"].mean(),final=x.loc[x.sesion>=20230101,"neto"].mean(),
                sin5=x.loc[~x.sesion.isin(diario.nlargest(5).index),"neto"].mean(),
                placebo=x.control.mean(),extra=x.extra.mean(),p=azar(meses.neto),p_extra=azar(meses.extra),
                peor=diario.min(),total=x.neto.sum())


def holm(p):
    i=np.argsort(p)
    q=np.maximum.accumulate(np.array(p)[i]*(len(p)-np.arange(len(p))))
    return np.minimum(1.,q[np.argsort(i)])


def medir():
    a=pd.read_csv(DIR/"PANEL17.csv.gz")
    exigir_desc(a.sesion)
    eventos=[]; detalle=[]; filas=[]
    for (m,h),g in a.groupby(["mercado","inicio"]):
        t=g[g.sesion<20200101]
        x=g[g.sesion>=20200101].copy()
        ks=elegir(t)
        x["union"]=juntar(x,ks)
        for b in [x,t.copy()]:
            for l in ["largo","corto"]:
                b["ref_"+l]=b.groupby(b.sesion//10000)[l].transform("mean")
            for k in VOTOS+["contradiccion","extremo"]:
                y=operaciones(b,k)
                detalle.append(dict(mercado=m,inicio=h,senal=k,usada=k in ks,etapa="reciente" if b is x else "inicial",
                                    n=len(y),bruto=y.bruto.mean(),neto=y.neto.mean(),extra=y.extra.mean()))
        for k in FAMILIAS:
            y=operaciones(x,k)
            eventos.append(y)
            filas.append(dict(mercado=m,inicio=h,familia=k,votos=" ".join(ks) if k=="union" else "",**metricas(y)))
    r=pd.DataFrame(filas)
    r["holm"]=holm(r.p)
    r["holm_extra"]=holm(r.p_extra)
    r.to_csv(DIR/"CELDAS17.csv",index=False,float_format="%.6f")
    pd.DataFrame(detalle).to_csv(DIR/"SENALES17.csv",index=False,float_format="%.6f")
    z=pd.concat(eventos,ignore_index=True)
    z["orden"]=z.mercado.map(dict(zip(MERCADOS,range(7))))
    z=z.sort_values(["sesion","inicio","orden"])
    z["elegida"]=~z.duplicated(["familia","sesion","inicio"])
    z.to_csv(DIR/"OPS17.csv.gz",index=False,compression={"method":"gzip","mtime":0})
    f=[dict(familia=k,elegida=e,**metricas(g)) for (k,e),g in z.groupby(["familia","elegida"])]
    pd.DataFrame(f).to_csv(DIR/"FAMILIAS17.csv",index=False,float_format="%.6f")
    print(r[["mercado","inicio","familia","n","neto","extra","sin5","inicial","final","p"]].round(2).to_string(index=False))


if __name__=="__main__":
    medir()
