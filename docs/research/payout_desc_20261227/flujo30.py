"""K68: intrasesión. Auditoría del precio contra flujo firmado y su proxy M1."""
from flujo28 import DIR,pd,np,os,ds,Path,json,a5_bloque,exigir_desc,leer,costos
from sensores24 import presion
from calendario29 import RELOJ
from evaluar import base_causal

TICKS=["GC","6B","6E","6J"]
MERCADOS=TICKS+["HG","SI","CL","NG"]


def datos(m,meta):
    b=leer(m,2012,volumen=True).between_time("09:30","09:59")
    b=b[b.groupby("ses").ses.transform("size")==30].copy()
    b["m1"]=presion(b)
    a=pd.DataFrame(dict(proxy=np.sign(b.groupby("ses").m1.sum(min_count=30))))
    if m not in TICKS:
        return a
    ref={r["date"]:r["contract"] for r in meta["instruments"][m]["sessions"]
         if r["approved"] and a5_bloque(r["date"])=="DESC"}
    src=ds.dataset(Path(os.environ["FLUJO_DIR"])/(m+"__60s.parquet"),format="parquet")
    f=src.to_table(filter=ds.field("session_date").isin(list(ref))).to_pandas()
    f=f[f.contract==f.session_date.map(ref)].copy()
    f.index=pd.to_datetime(f.bucket_utc_ns,unit="ns",utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
    f=f.between_time("09:30","09:59").sort_index()
    assert f.index.is_unique
    exigir_desc(f.index.strftime("%Y%m%d"))
    u=b.reindex(f.index)
    ok=f.volume.eq(u.volume)&f.close.eq(np.rint(u.close/costos.tick_size(m)))
    tope=f.bucket_utc_ns+(62-f.index.minute.astype("int64"))*60*10**9
    ok&=f.available_utc_ns.le(tope)&f.available_utc_ns.gt(0)
    a["firmado"]=np.sign(f.signed_volume.where(ok).groupby(u.ses).sum(min_count=30))
    return a


def resumen(x):
    d=x.groupby("sesion").neto.mean()
    return dict(n=len(x),fechas=len(d),bruto=x.bruto.mean(),neto=x.neto.mean(),
                estres=x.estres.mean(),demora=x.demora.mean(),opuesto=x.opuesto.mean(),
                sin5=x.loc[~x.sesion.isin(d.nlargest(5).index),"neto"].mean(),
                por_fecha=d.mean(),libres=(~x.ocupada).sum(),neto_libres=x.loc[~x.ocupada,"neto"].mean())


def medir():
    meta=json.loads((DIR.parents[1]/"data_catalog/RESOLVER.json").read_text())
    a=pd.read_csv(DIR/"OPERACIONES14.csv.gz")
    b=pd.read_csv(DIR/"OPERACIONES.csv.gz")
    exigir_desc(a.sesion)
    exigir_desc(b.sesion)
    b=base_causal(b)
    x=a[a.mercado.isin(MERCADOS)&a.regla.isin(["revierte","continua"])&~a.sesion.isin(RELOJ)].copy()
    assert not x.duplicated(["sesion","mercado"]).any()
    partes=[]
    for m,g in x.groupby("mercado"):
        print(m,flush=True)
        partes.append(g.join(datos(m,meta),on="sesion"))
    x=pd.concat(partes,ignore_index=True)
    x["ocupada"]=x.sesion.isin(b.sesion).astype("boolean")
    x.loc[x.sesion<20200101,"ocupada"]=pd.NA
    x["ocupada"]=x.ocupada.astype("boolean")
    x.to_csv(DIR/"OPS30.csv.gz",index=False,compression={"method":"gzip","mtime":0})
    q=x[x.firmado.isin([-1,1])&x.proxy.isin([-1,1])].copy()
    q["acuerdo"]=q.proxy.eq(q.firmado)
    q.groupby("mercado").acuerdo.agg(["size","mean"]).to_csv(DIR/"ALINEACION30.csv")
    filas=[]; anual=[]
    for periodo,g,k in [("transacciones",q,"firmado"),("proxy_comun",q,"proxy"),
                    ("antes",x[x.sesion<20200101],"proxy"),("reciente",x[x.sesion>=20200101],"proxy")]:
        z=g[g[k].isin([-1,1])].copy()
        z["diverge"]=z.lado!=z[k]
        for m,h in [("todos",z),*z.groupby("mercado")]:
            for regla,y in [("ambas",h),*h.groupby("regla")]:
                for divergencia,t in y.groupby("diverge"):
                    filas.append(dict(periodo=periodo,mercado=m,regla=regla,diverge=divergencia,**resumen(t)))
                    if periodo in ("antes","reciente") and regla=="ambas":
                        for anio,u in t.groupby(t.sesion//10000):
                            anual.append(dict(anio=anio,mercado=m,diverge=divergencia,**resumen(u)))
    for nombre,r in [("FLUJO30",filas),("ANUAL31",anual)]:
        pd.DataFrame(r).to_csv(DIR/(nombre+".csv"),index=False,float_format="%.6f")


if __name__=="__main__":
    medir()
