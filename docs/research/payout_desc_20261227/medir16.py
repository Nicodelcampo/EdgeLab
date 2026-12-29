"""Contribución incremental. Contrastes bidireccionales por mes DESC."""
from presion16 import FACTORES, DIR, pd, np, exigir_desc
from edgelab.sdk.stats import bh_fdr


def diferencia(a,k):
    b=a.dropna(subset=[k])
    s=b[k].eq(1)
    u,v=b[s],b[~s]
    if min(len(u),len(v))<2:
        return np.nan,1.
    dif=u.neto.mean()-v.neto.mean()
    z=pd.concat([(u.neto-u.neto.mean())/len(u),-(v.neto-v.neto.mean())/len(v)])
    c=z.groupby(b.sesion//100).sum().to_numpy()
    signos=np.random.default_rng(216).choice([-1.,1.],size=(19999,len(c)))
    p=(1+(abs((signos*c).sum(axis=1))>=abs(dif)).sum())/20000
    return dif,p


def resumen(g):
    return dict(n=len(g),**g[["bruto","neto","estres","demora","opuesto","neto_pb"]].mean().to_dict(),
                mediana=g.neto.median(),positivos=(g.neto>0).mean(),saldo=g.neto.sum(),
                sin5=g.neto.sort_values()[:-5].mean() if len(g)>5 else np.nan)


def medir(x):
    exigir_desc(x.sesion)
    z=x[x.sesion>=20200101]
    s=z[(z.lado<0)&z.evento]
    filas=[]
    for nombre,g in [("ventas",s),("libres",s[s.libre]),("intermedia",s[s.era=="intermedia"]),
                    ("posterior",s[s.era=="posterior"]),("compras",z[(z.lado>0)&z.evento]),
                    ("sin_tension",z[(z.lado<0)&~z.evento]),("previa",x[(x.era=="previa")&(x.lado<0)&x.evento])]:
        for k in FACTORES:
            for v,h in g.groupby(k):
                filas.append(dict(grupo=nombre,factor=k,presente=int(v),faltantes=g[k].isna().sum(),**resumen(h)))
    a=pd.DataFrame(filas)
    p=pd.DataFrame([(k,*diferencia(s,k)) for k in FACTORES],columns=["factor","dif","p"])
    p["q"]=bh_fdr(p.p.tolist())[1]
    return a,p


if __name__=="__main__":
    x=pd.read_csv(DIR/"PRESION16.csv")
    a,p=medir(x)
    a.round(6).to_csv(DIR/"FACTORES16.csv",index=False)
    p.round(6).to_csv(DIR/"PRUEBAS16.csv",index=False)
    print(p)
    print(a[a.grupo.isin(["ventas","libres"])][["grupo","factor","presente","n","neto","neto_pb","sin5"]].round(2).to_string(index=False))
