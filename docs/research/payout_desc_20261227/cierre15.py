"""K68 heredado de OPERACIONES14. Sólo precios DESC. Factores disponibles antes de las 15:02."""
import json
from reloj14 import DIR, Path, os, pd, np, leer, exigir_desc, confirmar, filtrar, base_causal
from evaluar import costos
from flujos_desc import elegible

FACTORES=["volumen","unanimidad","tramo","vix_opuesto","agresion"]


def flujo(b,dias):
    meta=json.loads((DIR.parents[1]/"data_catalog/RESOLVER.json").read_text())
    ref={r["date"]:r["contract"] for r in meta["instruments"]["NQ"]["sessions"]
         if r["approved"] and int(r["date"].replace("-","")) in dias}
    path=Path(os.environ["KAGGLE_DIARIO"])/"edgelab-flujo-60s-20261226/NQ__60s.parquet"
    f=pd.read_parquet(path,filters=[("session_date","in",list(ref))])
    f=f[f.contract==f.session_date.map(ref)].copy()
    t=pd.to_datetime(f.bucket_utc_ns,unit="ns",utc=True).dt.tz_convert("America/New_York")
    f["hora"]=t.dt.tz_localize(None)
    f=f[(t.dt.hour==14)&(t.dt.minute>=30)].copy()
    f["dia"]=f.hora.dt.strftime("%Y%m%d").astype(int)
    exigir_desc(f.dia)
    assert not f.hora.duplicated().any()
    m=b.reindex(f.hora)
    precio=np.rint(m.close.to_numpy()/costos.tick_size("NQ"))
    f["ok"]=(f.close==precio)&(f.volume==m.volume.to_numpy())&(f.available_utc_ns<=f.bucket_utc_ns+(62-f.hora.dt.minute.astype("int64"))*60*10**9)
    a=f.groupby("dia").agg(n=("hora","size"),validas=("ok","sum"),delta=("signed_volume","sum"))
    return a.delta.where((a.n==30)&(a.validas==30))


def datos():
    x=pd.read_csv(DIR/"OPERACIONES14.csv.gz")
    exigir_desc(x.sesion)
    cierres=x[x.regla=="cierre"]
    g=cierres[cierres.mercado=="NQ"].copy().set_index("sesion").sort_index()
    g["evento"]=filtrar(g,"union")
    g["era"]=np.select([g.index<20200101,g.index<20221003],["previa","intermedia"],default="posterior")
    g["anio"]=g.index//10000
    ix=pd.to_datetime(g.index.astype(str))
    g["mj"]=ix.day_of_week.isin([1,3])
    a=pd.DataFrame(index=g.index)
    for m in ["ES","RTY","YM"]:
        peer=leer(m,2012).between_time("09:30","15:00").groupby("ses").open
        a[m]=np.sign(peer.last()-peer.first()).where(peer.size()==331)
        a.loc[[not elegible(d,m) for d in g.index],m]=np.nan
    g["unanimidad"]=a.eq(g.lado,axis=0).all(axis=1).astype(float).where(a.notna().all(axis=1))
    b=leer("NQ",2012,volumen=True)
    def precio(k):
        return b.open.reindex(ix+pd.Timedelta(minutes=k)).to_numpy()
    o=precio(570)
    p=precio(900)
    assert np.array_equal(precio(902),g.precio)
    assert (np.sign(p-o)==g.lado).all()
    g["mov"]=abs(p/o-1)*1e4
    z=b.between_time("09:30","14:59").groupby("ses")
    g["rango"]=(z.high.max()-z.low.min()).reindex(g.index).values/o*1e4
    g["tramo"]=((p-precio(870))*g.lado>0).astype(int)
    def volumen(inicio,fin):
        return b.between_time(inicio,fin).groupby("ses").volume.sum()
    g["volumen"]=(volumen("14:30","14:59").reindex(g.index)>volumen("14:00","14:29").reindex(g.index)).astype(int)
    v=confirmar(g[g.index>=20221006].reset_index()).reindex(g.index)*g.lado
    g["vix_opuesto"]=v.lt(0).astype(float).where(v.notna())
    delta=flujo(b,set(g.index)).reindex(g.index)*g.lado
    g["agresion"]=delta.gt(0).astype(float).where(delta.notna())
    op=base_causal(pd.read_csv(DIR/"OPERACIONES.csv.gz"))
    exigir_desc(op.sesion)
    ocupada=op[(op.contrato=="MNQ")&(op.sale_ny.str[-5:]>="15:02")]
    g["libre"]=~g.index.isin(ocupada.sesion)&(g.index>=20200101)
    g["bruto_pb"]=g.bruto/g.precio*5000
    g["neto_pb"]=g.neto/g.precio*5000
    g["fraccion"]=g.bruto_pb/g.rango
    g["primero_pb"]=(precio(930)-g.precio)*g.lado/g.precio*1e4
    g["ultimo_pb"]=(precio(955)-precio(930))*g.lado/g.precio*1e4
    g["sin_stop_pb"]=g.primero_pb+g.ultimo_pb
    return g.reset_index()


if __name__=="__main__":
    datos().to_csv(DIR/"CIERRE15.csv",index=False)
