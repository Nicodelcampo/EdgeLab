"""Control posterior. K68. Sustitución de perfiles sólo entre fechas DESC ya elegibles."""
from comparar9 import DIR, np, pd, exigir_desc
from perfil8 import leer, perfil, costos


def grupo(m,x):
    b=leer(m,2008,volumen=True).between_time("09:30","11:29")
    b=b[b.ses.isin(x.sesion.unique())]
    fechas=np.sort(b.ses.unique())
    assert len(b)==len(fechas)*120
    tick=costos.tick_size(m)
    l,h,c=[np.rint(b[k].to_numpy()/tick).reshape(-1,120) for k in ("low","high","close")]
    v=b.volume.to_numpy(float).reshape(-1,120)
    w=np.array([perfil(*a)[-1] for a in zip(l,h,c,v)])
    return fechas,v,w


def medir(m,x,rng):
    fechas,v,w=grupo(m,x)
    a=x[x.tendencia.eq(1)].copy()
    i=np.searchsorted(fechas,a.sesion)
    j=a.zona.to_numpy()
    s=a.lado.to_numpy()
    y=a.avance10.to_numpy()
    inc=a.aumento.to_numpy()
    out=[]
    for anio in np.unique(fechas//10000):
        g=np.where(fechas//10000==anio)[0]
        if len(g)<2:
            continue
        k=(i>=g[0])&(i<=g[-1])
        ii=i[k]-g[0]
        jj,ss=j[k],s[k]
        u=np.arange(len(g))
        cache={}
        for r,desp in enumerate(np.r_[0,rng.integers(1,len(g),499)]):
            if desp not in cache:
                p=np.einsum('ij,ijk->ik',v[g[(u+desp)%len(g)]],w[g])
                p/=p.mean(1,keepdims=True)
                if r==0:
                    assert np.allclose(p[ii,jj],a.vol.to_numpy()[k])
                ok=(p[ii,jj]<.5)&(p[ii,jj]>0)&(p[ii,jj+ss]>=1.5)&((p.argmax(1)[ii]-jj)*ss>0)
                cache[desp]=[(fechas[g[ii[t]]],y[k][t]) for t in (ok&(inc[k]==0),ok&(inc[k]==1))]
            for estado,(fecha,val) in enumerate(cache[desp],6):
                if len(val):
                    out.append(np.column_stack([np.full(len(val),r),np.full(len(val),estado),fecha,val]))
    return np.vstack(out)


if __name__=="__main__":
    rng=np.random.default_rng(81)
    x=pd.read_parquet(DIR/"PARED9.parquet")
    exigir_desc(x.sesion)
    res=[]
    for m,g in x.groupby("mercado"):
        res.append(medir(m,g,rng))
        print(m,flush=True)
    t=pd.DataFrame(np.vstack(res),columns=["sorteo","estado","fecha","avance"])
    for col in ["sorteo","estado","fecha"]:
        t[col]=t[col].astype(int)
    r=t.groupby(["sorteo","estado","fecha"]).avance.mean().groupby(level=[0,1]).agg(["mean","size"])
    r.to_csv(DIR/"SUSTITUCION9.csv")
    for estado in (6,7):
        q=r.xs(estado,level=1)
        p=q["mean"].iloc[1:]
        print(estado,q.iloc[0].to_dict(),p.mean(),p.quantile([.025,.975]).values,((p>=q["mean"].iat[0]).sum()+1)/500)
