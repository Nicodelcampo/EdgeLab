"""K68 heredado de union17. Atribución posterior, no confirmatoria."""
from medir17 import pd,np,DIR,metricas,operaciones,exigir_desc


def resumen(x):
    d=metricas(x)
    d["por_mes"]=d.pop("mensual") if len(x) and x.sesion.min()>=20200101 else np.nan
    d.pop("rep")
    d["n2324"]=int(x.sesion.between(20230101,20241231).sum())
    d["neto2324"]=x.loc[x.sesion.between(20230101,20241231),"neto"].mean()
    return d


def analizar():
    x=pd.read_csv(DIR/"PANEL17.csv.gz")
    s=pd.read_csv(DIR/"SENSORES18.csv")
    y=pd.read_csv(DIR/"OPS18.csv.gz")
    for g in (x,s,y):
        exigir_desc(g.sesion)
    out=[]
    for (m,h),b in x[x.mercado.isin(["ES","NQ"])].groupby(["mercado","inicio"]):
        p=s[s.inicio==h].pivot(index="sesion",columns="mercado",values="flujo")
        g=b.join(p[["YM","RTY","CL"]],on="sesion").dropna()
        g=g[(g[["YM","RTY","CL"]]!=0).all(axis=1)].copy()
        for l in ["largo","corto"]:
            g["ref_"+l]=g.groupby(g.sesion//10000)[l].transform("mean")
        g["petroleo"]=-g.CL
        g["ciclicos"]=g.YM.where(g.YM==g.RTY,0)
        g["coinciden"]=g.ciclicos.where(g.ciclicos==g.petroleo,0)
        g["discrepan"]=g.ciclicos.where(g.ciclicos==-g.petroleo,0)
        for k in ["petroleo","ciclicos","coinciden","discrepan"]:
            z=operaciones(g,k)
            for rec,t in z.groupby(z.sesion>=20200101):
                out.append(dict(m=m,h=h,senal=k,reciente=rec,**resumen(t)))
    z=y[(y.inicio==632)&(y.orden<4)&(y.familia=="consenso")].sort_values(["sesion","orden"]).drop_duplicates("sesion")
    out.append(dict(m="INDICES",h=632,senal="consenso",reciente=True,**resumen(z)))
    pd.DataFrame(out).to_csv(DIR/"CICLICOS19.csv",index=False,float_format="%.6f")


if __name__=="__main__":
    analizar()
