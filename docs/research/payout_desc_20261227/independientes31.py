"""K68: intrasesión. Aporte mecánico por mercado, sin sumar varios a la vez."""
from evaluar import pd,np,DIR,exigir_desc,calendario,base_causal


def aporte():
    a=pd.read_csv(DIR/"OPS30.csv.gz")
    b=pd.read_csv(DIR/"OPERACIONES.csv.gz")
    exigir_desc(a.sesion)
    exigir_desc(b.sesion)
    b=base_causal(b)
    d=calendario()
    base=b.groupby("sesion").neto.sum().reindex(d,fill_value=0)
    filas=[]
    for m,g in a[(a.sesion>=20200101)&(a.proxy*a.lado<0)].groupby("mercado"):
        # Prioridad al BCE en euros si ya tomó posición a las 09:31.
        u=g[~g.sesion.isin(b[b.mercado==m].sesion)]
        inc=u.groupby("sesion").neto.sum().reindex(d,fill_value=0)
        libres=u[~u.sesion.isin(b.sesion)]
        filas.append(dict(mercado=m,n=len(u),delta=inc.sum(),sin5=inc.sum()-inc.nlargest(5).sum(),
             corr=inc.corr(base),libres=len(libres),delta_libre=libres.neto.sum(),
             inicial=inc[inc.index<20230101].sum(),final=inc[inc.index>=20230101].sum()))
    pd.DataFrame(filas).to_csv(DIR/"INDEPENDIENTES31.csv",index=False,float_format="%.6f")


if __name__=="__main__":
    aporte()
