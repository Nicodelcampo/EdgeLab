"""K68: intrasesión. No se comparan precios de contratos consecutivos."""
from union17 import np,pd,leer,DIR,exigir_desc
from medir17 import azar,holm,proyectar_a5

EXTERNOS=["ZN","6E","HG","CL"]
PARES={"ES":"NQ","NQ":"ES","RTY":"YM","YM":"RTY"}


def presion(b):
    r=b.high-b.low
    return b.volume.astype(float)*(b.close-b.open)/r.where(r>0,1)


def construir():
    z=pd.read_parquet(DIR/"PERFIL8.parquet")
    exigir_desc(z.sesion)
    z=z[z.mercado.isin(PARES)&~z.sesion.isin([20201019,20201020,20201022])].copy()
    s=[]; perfiles=[]
    for m in EXTERNOS+list(PARES):
        print(m,flush=True)
        b=leer(m,2008,volumen=True).between_time("09:30","15:59")
        b["p"]=presion(b)
        if m in PARES:
            x=z[z.mercado==PARES[m]].copy()
            fin=pd.to_datetime(x.sesion.astype(str))+pd.to_timedelta(x.minuto,unit="m")
            exacto=b.index.to_series().diff(14)==pd.Timedelta(minutes=14)
            x["externo"]=np.sign(b.p.rolling(15).sum().where(exacto).reindex(fin).to_numpy())
            perfiles.append(x)
        if m in EXTERNOS or m=="ES":
            h=b.between_time("09:30","10:29").groupby("ses")
            r=(h.high.max()-h.low.min())/h.open.first().abs()
            a=pd.DataFrame(dict(flujo=np.sign(h.p.sum()),rango=r))
            a=a[(h.size()==60)&(h.p.count()==60)&np.isfinite(r)].copy()
            a["umbral"]=a.rango.shift().rolling(40).median()
            s.append(a.assign(mercado=m).rename_axis("sesion").reset_index())
    pd.concat(s).to_csv(DIR/"SENSORES24.csv.gz",index=False,compression={"method":"gzip","mtime":0})
    pd.concat(perfiles).to_parquet(DIR/"PERFIL26.parquet",index=False)


def cargar():
    a=pd.read_csv(DIR/"PANEL17.csv.gz")
    s=pd.read_csv(DIR/"SENSORES24.csv.gz")
    for x in [a,s]:
        exigir_desc(x.sesion)
    g=a[(a.mercado=="NQ")&(a.inicio==632)].sort_values("sesion").set_index("sesion")
    g["lado"]=s[s.mercado=="ES"].set_index("sesion").flujo
    g=g[g.lado.isin([-1,1])].copy()
    g["bruto"]=np.where(g.lado>0,g.largo,g.corto)
    g["neto"]=g.bruto-g.costo
    g["estres"]=g.bruto-g.adverso
    g["mes"]=g.index//100
    for m in EXTERNOS:
        h=s[s.mercado==m].set_index("sesion").reindex(g.index)
        ok=h.umbral.notna()&h.flujo.isin([-1,1])
        alto=h.rango>h.umbral
        g["alto_"+m]=alto.where(ok)
        g[m]=(alto&(g.lado*h.flujo==(1 if m=="CL" else -1))).where(ok)
    return g


def negativas(g,m):
    v=g.loc[(g.index<20200101)&g[m].eq(True),"neto"].to_numpy()
    a,b=np.array_split(v,2)
    return dict(sensor=m,n=len(v),inicial=a.mean(),final=b.mean(),
                usar=bool(len(b)>=50 and max(a.mean(),b.mean())<0))


def resumen(g,k,veto):
    y=g[~veto]
    z=g[veto]
    ctrl=g.groupby(["mes","lado"]).neto.transform("mean")
    exceso=y.neto-ctrl.loc[y.index]
    incremento=(-g.neto.where(veto,0)).groupby(g.mes).sum()
    proy=proyectar_a5(len(y),"2020-01","2026-09")
    return dict(regla=k,n=len(y),mes=proy["ops_mes"],rep=proy["ops_rep"],omitidas=len(z),
                omitida_media=z.neto.mean(),base=g.neto.mean(),bruto=y.bruto.mean(),neto=y.neto.mean(),
                adverso=y.estres.mean(),sin5=y.neto.sort_values().iloc[:-5].mean(),total=y.neto.sum(),
                inicial=y.loc[y.index<20230101,"neto"].mean(),final=y.loc[y.index>=20230101,"neto"].mean(),
                control=ctrl.loc[y.index].mean(),delta=incremento.sum(),p_delta=azar(incremento),
                p_exceso=azar(exceso.groupby(y.mes).sum()))


def medir():
    g=cargar()
    t=pd.DataFrame([negativas(g,m) for m in EXTERNOS])
    t.to_csv(DIR/"APRENDIZAJE25.csv",index=False)
    recientes=g[g.index>=20200101].copy()
    f=[]
    for k in EXTERNOS:
        x=recientes.dropna(subset=[k])
        f.append(resumen(x,k,x[k].eq(True)))
    ks=list(t[t.usar].sensor)
    x=recientes.dropna(subset=ks).copy()
    x["excluir"]=x[ks].eq(True).any(axis=1)
    f.append(resumen(x,"aprendido",x.excluir))
    f.append(resumen(x,"solo_rango",x[["alto_"+k for k in ks]].eq(True).any(axis=1)))
    r=pd.DataFrame(f)
    r.loc[:4,["holm_delta","holm_exceso"]]=holm(r.loc[:4,["p_delta","p_exceso"]].to_numpy().ravel()).reshape(-1,2)
    r.to_csv(DIR/"VETOS24.csv",index=False,float_format="%.6f")
    g["excluir"]=x.excluir
    g.to_csv(DIR/"OPS24.csv.gz",compression={"method":"gzip","mtime":0})


if __name__=="__main__":
    construir()
    medir()
