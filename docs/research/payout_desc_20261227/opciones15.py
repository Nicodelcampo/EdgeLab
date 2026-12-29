"""QQQ, foto rezagada. Sólo datos DESC antes de la sesión elegida."""
from cierre15 import pd, np, DIR, Path, os, exigir_desc


def cadenas(x):
    dias=set(x.d1)|set(x.d2)
    exigir_desc(dias)
    fechas=[pd.Timestamp(str(d)).strftime("%Y-%m-%d") for d in dias]
    partes=[]
    for anio in range(2020,2026):
        f=Path(os.environ["QQQ_DIR"])/f"options_{anio}.parquet"
        z=pd.read_parquet(f,columns=["date","symbol","expiration","contract_id","open_interest","gamma"],
            filters=[("date","in",[s for s in fechas if s.startswith(str(anio))])])
        assert len(z) and z.symbol.eq("QQQ").all()
        assert not z.duplicated(["date","contract_id"]).any()
        z["foto"]=z.date.str.replace("-","").astype(int)
        exigir_desc(z.foto)
        z["masa"]=z.gamma.abs()*z.open_interest
        assert z.open_interest.dropna().ge(0).all()
        partes.append(z.groupby(["foto","expiration"]).masa.sum(min_count=1).reset_index())
    return pd.concat(partes)


def medir(x,c):
    filas=[]
    for lag in ["d1","d2"]:
        u=x[["sesion",lag]].merge(c,left_on=lag,right_on="foto")
        assert (u.foto<u.sesion).all()
        u["plazo"]=(pd.to_datetime(u.expiration)-pd.to_datetime(u.sesion.astype(str))).dt.days
        u=u[u.plazo.between(0,30)]
        s=u.groupby("sesion").masa.sum(min_count=1)
        y=u[u.plazo==0].set_index("sesion").masa
        h=x.set_index("sesion").join(s.rename("total"))
        h=h[h.total>0].copy()
        h["vence"]=h.index.isin(y.index)
        h["cuota"]=y/h.total
        for periodo,a in [("todo",h),*h.groupby("era")]:
            for evento,b in a.groupby("evento"):
                g=b[b.vence].dropna(subset=["cuota"])
                r=g.cuota.rank().corr(g.neto_pb.rank()) if len(g)>2 else np.nan
                filas.append(dict(lag=lag,periodo=periodo,evento=evento,n=len(b),vence=b.vence.sum(),
                    validas=len(g),mediana=g.cuota.median(),rho=r,neto_pb=g.neto_pb.mean(),
                    sin_vto=b.loc[~b.vence,"neto_pb"].mean()))
    return pd.DataFrame(filas)


if __name__=="__main__":
    x=pd.read_csv(DIR/"CIERRE15.csv").query("20200101<=sesion<20260101")
    exigir_desc(x.sesion)
    a=medir(x,cadenas(x))
    print(a.round(4).to_string(index=False))
    a.to_csv(DIR/"OPCIONES15.csv",index=False)
