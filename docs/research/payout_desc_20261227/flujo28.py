"""K68: intrasesión. Contraste de medición con agregados de transacciones de RTY."""
from perfil8 import DIR,pd,np,os,ds,Path,json,a5_bloque,exigir_desc,leer,costos
from vacios26 import primeros


def medir():
    meta=json.loads((DIR.parents[1]/"data_catalog/RESOLVER.json").read_text())
    ref={r["date"]:r["contract"] for r in meta["instruments"]["RTY"]["sessions"]
         if r["approved"] and a5_bloque(r["date"])=="DESC"}
    src=ds.dataset(Path(os.environ["FLUJO_DIR"])/"RTY__60s.parquet",format="parquet")
    f=src.to_table(filter=ds.field("session_date").isin(list(ref))).to_pandas()
    f=f[f.contract==f.session_date.map(ref)].copy()
    f.index=pd.to_datetime(f.bucket_utc_ns,unit="ns",utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
    f=f.between_time("09:30","15:59").sort_index()
    assert f.index.is_unique
    exigir_desc(f.index.strftime("%Y%m%d"))
    b=leer("RTY",2008,volumen=True).reindex(f.index)
    ok=f.volume.eq(b.volume)&f.close.eq(np.rint(b.close/costos.tick_size("RTY")))
    signed=f.signed_volume.where(ok).rolling(15).sum()
    limite=f.bucket_utc_ns+62*10**9
    listo=f.available_utc_ns.rolling(15).max()<=limite
    exacto=f.index.to_series().diff(14)==pd.Timedelta(minutes=14)
    a=pd.read_parquet(DIR/"PERFIL26.parquet")
    exigir_desc(a.sesion)
    x=primeros(a[a.mercado=="YM"],"vol")
    fin=pd.to_datetime(x.sesion.astype(str))+pd.to_timedelta(x.minuto,unit="m")
    x["firmado"]=np.sign(signed.where(listo&exacto).reindex(fin).to_numpy())
    x=x[x.firmado.isin([-1,1])].copy()
    x["acuerdo"]=x.firmado==x.externo
    x["apoya_firmado"]=x.firmado==x.lado
    x.to_csv(DIR/"FLUJO28.csv",index=False)
    print(len(x),x.sesion.nunique(),x.acuerdo.mean())
    for k in ["apoya","apoya_firmado"]:
        print(x.groupby(["vacio",k]).paso.agg(["size","mean"]))


if __name__=="__main__":
    medir()
