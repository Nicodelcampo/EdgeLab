"""Diagnóstico posterior. Comparar subas líderes y rezagadas con el mismo tamaño y rango."""
from presion16 import DIR,pd,np,exigir_desc
from contrastes15 import parear
from medir16 import diferencia


def comparar(g):
    a=g[(g.sesion>=20200101)&g.evento&(g.lado==1)].dropna(subset=["relativo"]).copy()
    a["evento"]=a.relativo.eq(1)
    return parear(a)


def concentrar(x):
    filas=[]
    for libre,g in [("todas",x),("libres",x[x.libre])]:
        a=g[(g.sesion>=20200101)&g.evento&(g.lado==1)].dropna(subset=["relativo"])
        for e in [0,*sorted(a.anio.unique())]:
            h=a[a.anio!=e]
            dif,p=diferencia(h,"relativo")
            b=h[h.relativo==0]
            filas.append(dict(muestra=libre,excluir=e,n=len(h),omitidas=len(b),diferencia=dif,
                            p_descriptivo=p,neto_omitidas=b.neto.mean(),sin5_peores=b.neto.sort_values()[5:].mean(),
                            sin5_mejores=h[h.relativo==1].neto.sort_values()[:-5].mean()))
    return pd.DataFrame(filas)


if __name__=="__main__":
    x=pd.read_csv(DIR/"PRESION16.csv")
    exigir_desc(x.sesion)
    c=comparar(x)
    c.to_csv(DIR/"PARES16.csv",index=False)
    print(len(c),c.dif.mean(),c.dif.median())
    a=concentrar(x)
    a.round(5).to_csv(DIR/"COMPRAS16.csv",index=False)
    print(a.round(2).to_string(index=False))
