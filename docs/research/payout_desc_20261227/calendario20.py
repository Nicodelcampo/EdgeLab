"""K68: intrasesión. Sensor CL sólo de 09:30–10:29 NY. Sólo DESC."""
from union17 import leer, factores, pd, np, DIR, exigir_desc
from medir17 import holm, azar, operaciones, metricas


def panel():
    b=leer("CL",2008,volumen=True).between_time("09:30","10:29")
    b=b[b.groupby("ses").ses.transform("size")==60]
    d=b.ses.unique()
    exigir_desc(d)
    u=b[["open","high","low","close","volume"]].to_numpy(float).reshape(-1,60,5)
    ok=np.isfinite(u).all((1,2))&(u[:,:,4].reshape(-1,2,30).sum(2)>0).all(1)
    crudo=factores(*u[ok].transpose(2,0,1)).flujo
    crudo.index=d[ok]
    a=pd.read_csv(DIR/"PANEL17.csv.gz")
    s=pd.read_csv(DIR/"SENSORES18.csv")
    exigir_desc(a.sesion)
    exigir_desc(s.sesion)
    p=s[s.inicio==632].pivot(index="sesion",columns="mercado",values="flujo")
    x=a[(a.mercado=="ES")&(a.inicio==632)].join(p,on="sesion")
    x["crudo"]=-x.sesion.map(crudo)
    x["dia"]=x.sesion%100
    x["centro"]=x.dia.between(5,25)
    old=x[~x.centro & x.CL.notna()]
    assert old.crudo.eq(-old.CL).all()
    x=x[x.crudo.isin([-1,1])].copy()
    x["mes"]=x.sesion//100
    x["anio"]=x.sesion//10000
    x["selector"]=np.select([x.anio==2020,x.anio.isin([2021,2022]),x.anio==2026],
                            [x.RTY,x.NQ,-x.YM],default=np.nan)
    return x.sort_values("sesion").reset_index(drop=True)


def preparar(x,k):
    a=x if k=="todo" else x[x[k].isin([-1,1])]
    a=a.copy()
    a["pareja"]=a.crudo if k=="todo" else a.crudo.where(a.crudo==a[k],0)
    a["base"]=np.where(a.crudo>0,a.largo,a.corto)-a.costo
    a["delta"]=np.where(a.pareja==0,-a.base,0.)
    a["franja"]=np.select([a.dia<=4,a.centro],["inicio","centro"],default="fin")
    return a


def medir(a,senal):
    a=a.copy()
    for k in ["largo","corto"]:
        a["ref_"+k]=a.groupby(["mes","franja"])[k].transform("mean")
    y=operaciones(a,senal)
    r=metricas(y)
    r["meses"]=y.mes.nunique()
    r["delta_total"]=y.neto.sum()-a.base.sum()
    r["p_delta"]=azar(a.groupby("mes").delta.sum()) if senal=="pareja" else 1.
    return r,y


def ejecutar():
    x=panel()
    filas=[]; ops=[]; diferencias=[]
    for k in ["todo","NQ","selector"]:
        a=preparar(x,k)
        for periodo,g in [("antes",a[a.anio<2020]),("reciente",a[a.anio>=2020]),
                          ("pausa",a[a.anio.between(2023,2025)])]:
            if g.empty:
                continue
            for senal in (["crudo"] if k=="todo" else ["crudo","pareja"]):
                for zona,h in [("total",g),("centro",g[g.centro]),("bordes",g[~g.centro]),
                               ("5a10",g[g.dia.between(5,10)])]:
                    r,y=medir(h,senal)
                    if periodo!="reciente":
                        r["mensual"]=r["rep"]=np.nan
                    filas.append(dict(muestra=k,periodo=periodo,zona=zona,regla=senal,**r))
                    if zona=="total" and periodo=="reciente":
                        ops.append(y.assign(muestra=k))
                        d=y.groupby(["mes","centro"]).neto.mean().unstack().dropna()
                        dif=d[True]-d[False]
                        diferencias.append(dict(muestra=k,regla=senal,meses=len(dif),centro_menos_bordes=dif.mean(),
                                               p_bilateral=min(1,2*min(azar(dif),azar(-dif)))))
    r=pd.DataFrame(filas)
    i=(r.periodo=="reciente")&(r.zona=="centro")&(r.regla=="pareja")
    p=r.loc[i,["p_extra","p_delta"]].to_numpy().ravel()
    assert len(p)==4
    r.loc[i,["holm_extra","holm_delta"]]=holm(p).reshape(-1,2)
    r.to_csv(DIR/"CALENDARIO20.csv",index=False,float_format="%.6f")
    pd.DataFrame(diferencias).to_csv(DIR/"DIFERENCIAS20.csv",index=False,float_format="%.6f")
    pd.concat(ops).to_csv(DIR/"OPS20.csv.gz",index=False,compression={"method":"gzip","mtime":0})


if __name__=="__main__":
    ejecutar()
