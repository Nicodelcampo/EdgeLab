"""Controles posteriores del estado 6, sin tocar precios ni sellos."""
from contraste8 import armar,estimar,DIR,pd,np,exigir_desc


def seleccionar(y,modo):
    u=y[y.estado.isin([6,7]) & y.hacia.eq(1) & y.vol.gt(0)&y.vol.lt(1.5)].copy()
    u["tratado"]=u.vol<.5
    keys=["mercado","anio","hora","lado","prof3","rango","estado","tpo"]
    if modo=="fino":
        u["tpo"]=np.floor(u.tiempo*10)
        u["lugar"]=u.zona//4
        keys.append("lugar")
    if modo=="primero":
        u=u.sort_values("minuto").drop_duplicates(["mercado","sesion","estado"])
    g=u.groupby(keys).tratado
    a=g.transform("sum")
    b=g.transform("size")-a
    u["peso"]=np.where(u.tratado,1,a/b.clip(lower=1))
    if modo=="fechas":
        distintas=u.sesion.where(~u.tratado).groupby([u[k] for k in keys]).transform("nunique")
        u=u[(a>0)&(distintas>=3)]
        return u
    return u[(a>0)&(b>=3)]


if __name__=="__main__":
    x=pd.read_parquet(DIR/"PERFIL8.parquet")
    exigir_desc(x.sesion)
    y=armar(x)
    filas=[]
    for modo in ("base","primero","fino","fechas"):
        z=seleccionar(y,modo)
        v=z[z.estado==6]
        if v.empty:
            print(modo,"sin soporte")
            continue
        for n,g in [("total",v),*v.groupby("epoca"),*v.groupby("mercado")]:
            f,i=estimar(g)
            filas.append(dict(modo=modo,grupo=n,**f))
        if modo=="base":
            a,ia=estimar(v)
            b,ib=estimar(z[z.estado==7])
            se=np.sqrt((ia.paso.subtract(ib.paso,fill_value=0)**2).sum())
            d=a["dif_paso"]-b["dif_paso"]
            print("6 menos 7",d,d-1.96*se,d+1.96*se)
    pd.DataFrame(filas).round(7).to_csv(DIR/"SENSIBILIDAD8.csv",index=False)
