"""K68 heredado de PANEL17. Sentido fijado con años anteriores de DESC."""
from medir17 import pd,np,DIR,MERCADOS,metricas,operaciones,holm,exigir_desc

GRUPO=dict(NQ="indices",ES="indices",YM="indices",RTY="indices",CL="energia",GC="metales",HG="metales")
REGLAS=["consenso","rezago","confirma"]


def sentido(t,k):
    x=t[t[k].isin([-1,1])].sort_values("sesion")
    if len(x)<200:
        return 0
    for signo in [1,-1]:
        b=np.where(x[k]*signo>0,x.largo,x.corto)
        if 0<b.mean()<x.costo.iloc[0] and all(p.mean()>0 for p in np.array_split(b,2)):
            return signo
    return 0


def votos(x,signos):
    v=pd.DataFrame({k:x[k]*s for k,s in signos.items() if s},index=x.index)
    if v.empty:
        return np.zeros(len(x)),np.zeros(len(x)),np.zeros(len(x))
    g=v.mask(v==0).T.groupby(GRUPO).mean().T
    ok=(g.count(axis=1)>=2)&(g.abs().sum(axis=1)==g.count(axis=1))
    solo=v.mask(v==0).bfill(axis=1).iloc[:,0].fillna(0)
    return np.where(ok&(g.abs().sum(axis=1)==g.sum(axis=1).abs()),np.sign(g.sum(axis=1)),0),solo,g.count(axis=1)


def analizar(a):
    exigir_desc(a.sesion)
    assert not a.duplicated(["sesion","mercado","inicio"]).any()
    sensores=pd.read_csv(DIR/"SENSORES18.csv")
    exigir_desc(sensores.sesion)
    eventos=[]; reglas=[]; registro=[]
    for hora,b in a.groupby("inicio"):
        panel=sensores[sensores.inicio==hora].pivot(index="sesion",columns="mercado",values="flujo")
        for m in MERCADOS:
            u=b[b.mercado==m].join(panel,on="sesion").copy()
            u["anio"]=u.sesion//10000
            if u.empty:
                continue
            for l in ["largo","corto"]:
                u["ref_"+l]=u.groupby("anio")[l].transform("mean")
            trozos=[]
            for anio,x in u[u.anio>=2020].groupby("anio"):
                t=u[u.anio<anio]
                s={k:sentido(t,k) for k in MERCADOS if k!=m}
                registro.append(dict(receptor=m,inicio=hora,anio=anio,**s))
                x=x.copy()
                x["consenso"],x["solo"],x["grupos"]=votos(x,s)
                x["rezago"]=x.consenso.where(x.consenso*x.temprano<0,0)
                x["confirma"]=x.consenso.where(x.consenso*x.temprano>0,0)
                trozos.append(x)
            todos=pd.concat(trozos)
            for k in REGLAS+["solo"]:
                y=operaciones(todos,k)
                eventos.append(y)
                reglas.append(dict(mercado=m,inicio=hora,familia=k,**metricas(y)))
    r=pd.DataFrame(reglas)
    i=r.familia!="solo"
    r.loc[i,"holm"]=holm(r.loc[i,"p"])
    r.loc[i,"holm_extra"]=holm(r.loc[i,"p_extra"])
    r.to_csv(DIR/"CELDAS18.csv",index=False,float_format="%.6f")
    pd.DataFrame(registro).to_csv(DIR/"PESOS18.csv",index=False)
    z=pd.concat(eventos,ignore_index=True)
    z["orden"]=z.mercado.map(dict(zip(MERCADOS,range(7))))
    z=z.sort_values(["sesion","inicio","orden"])
    z["elegida"]=~z.duplicated(["familia","sesion","inicio"])
    z.to_csv(DIR/"OPS18.csv.gz",index=False,compression={"method":"gzip","mtime":0})
    f=[dict(familia=k,elegida=e,**metricas(g)) for (k,e),g in z.groupby(["familia","elegida"])]
    pd.DataFrame(f).to_csv(DIR/"FAMILIAS18.csv",index=False,float_format="%.6f")
    print(r[i & (r.neto>0)][["mercado","inicio","familia","n","neto","extra","sin5","inicial","final","p"]].round(2).to_string(index=False))


if __name__=="__main__":
    analizar(pd.read_csv(DIR/"PANEL17.csv.gz"))
