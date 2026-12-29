"""Controles posteriores de tamaño del día y confirmación del CFD M1."""
from transferencia14 import DIR, Path, os, pd, np, leer, exigir_desc
from matriz14 import filtrar
from evaluar import base_causal


def confirmar(g):
    f=Path(os.environ["KAGGLE_DIARIO"])/"edgelab-vix-m1-20261227/VOLIDX_M1.parquet"
    dias=pd.to_datetime(g.sesion.astype(str)).dt.tz_localize("America/New_York")
    desde=dias.min().tz_convert("UTC")
    hasta=(dias.max()+pd.Timedelta(hours=17)).tz_convert("UTC")
    # Solicitar únicamente los minutos cerrados de las dos ventanas en fechas DESC.
    t=pd.DatetimeIndex([d+pd.Timedelta(minutes=m) for d in dias for m in [*range(540,570),*range(870,900)]]).tz_convert("UTC")
    assert t.min()>=desde and t.max()<hasta
    v=pd.read_parquet(f,filters=[("ts","in",t.to_pydatetime().tolist())],columns=["ts","close"])
    v["ny"]=v.ts.dt.tz_convert("America/New_York")
    v["sesion"]=v.ny.dt.strftime("%Y%m%d").astype(int)
    exigir_desc(v.sesion)
    v["ventana"]=v.ny.dt.hour>=14
    a=v.sort_values("ny").groupby(["sesion","ventana"]).close.last().unstack()
    return np.sign(a[True]-a[False])


def controles():
    x=pd.read_csv(DIR/"OPERACIONES14.csv.gz")
    exigir_desc(x.sesion)
    g=x[(x.regla=="cierre")&(x.mercado=="NQ")].copy()
    b=leer("NQ",2012)
    ix=pd.to_datetime(g.sesion.astype(str))
    o=b.open.reindex(ix+pd.Timedelta(minutes=570)).to_numpy()
    p=b.open.reindex(ix+pd.Timedelta(minutes=900)).to_numpy()
    g["cambio"]=np.abs(p/o-1)
    g["evento"]=filtrar(g,"union")
    g["anio"]=g.sesion//10000
    g["control"]=np.nan
    g["fecha_control"]=np.nan
    for i,a in g[g.evento].iterrows():
        h=g[(~g.evento)&(g.lado==a.lado)&(g.anio==a.anio)]
        if len(h):
            c=h.loc[(h.cambio-a.cambio).abs().idxmin()]
            g.loc[i,["control","fecha_control"]]=[c.neto,c.sesion]
    g["diferencia"]=g.neto-g.control
    g["vix"]=g.sesion.map(confirmar(g[g.sesion>=20221006]))*g.lado
    base=base_causal(pd.read_csv(DIR/"OPERACIONES.csv.gz"))
    exigir_desc(base.sesion)
    ocupadas=base[(base.contrato=="MNQ")&(base.sale_ny.str[-5:]>="15:02")].sesion
    g["libre"]=~g.sesion.isin(ocupadas)
    return g[g.evento].copy()


if __name__=="__main__":
    g=controles()
    g.to_csv(DIR/"RELOJ14.csv",index=False)
    print(g.groupby([g.sesion>=20200101,g.lado]).agg(n=("neto","size"),neto=("neto","mean"),control=("control","mean"),delta=("diferencia","mean"),fechas=("fecha_control","nunique")))
    print(g.groupby(["libre","vix"]).neto.agg(["size","mean"]))
