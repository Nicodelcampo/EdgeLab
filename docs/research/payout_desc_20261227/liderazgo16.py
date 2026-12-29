"""¿Sigue el conjunto de índices la dirección del Nasdaq cuando éste lidera? Seguimiento posterior."""
from presion16 import pd,np,DIR,exigir_desc


def evaluar(x,y):
    exigir_desc(x.sesion)
    exigir_desc(y.sesion)
    a=y[y.regla.eq("cierre")].merge(x[["sesion","lado","evento","relativo","era"]],
            on="sesion",suffixes=("","_nq"),validate="many_to_one")
    a=a[(a.lado==a.lado_nq)&a.evento]
    filas=[]
    for era,g in [("reciente",a[a.sesion>=20200101]),*a.groupby("era")]:
        for (m,s,r),h in g.groupby(["mercado","lado","relativo"]):
            filas.append(dict(era=era,mercado=m,lado=s,lidera_nq=r,n=len(h),
                   neto=h.neto.mean(),estres=h.estres.mean(),demora=h.demora.mean(),
                   sin5=h.neto.sort_values()[:-5].mean() if len(h)>5 else np.nan))
    return pd.DataFrame(filas)


if __name__=="__main__":
    g=pd.read_csv(DIR/"PRESION16.csv")
    y=pd.read_csv(DIR/"OPERACIONES14.csv.gz")
    a=evaluar(g,y)
    a.round(6).to_csv(DIR/"LIDER16.csv",index=False)
    print(a[a.era=="reciente"].pivot(index=["mercado","lado"],columns="lidera_nq",values="neto").round(2))
