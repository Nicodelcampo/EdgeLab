"""Repetición con ambos Parquet de Kaggle, filtrados antes de materializar precios."""
import hashlib
import json
from cboe13 import DIR, leer, medir, a5_bloque, mcal, pd, np, Path, os


def verificar(ruta,publicas):
    meta=json.loads((ruta/"MANIFIESTO.json").read_text())
    cal=pd.Index(mcal.get_calendar("NYSE").valid_days("2006-01-01","2026-09-30").strftime("%Y%m%d").astype(int))
    fechas=pd.to_datetime([str(d) for d in cal if a5_bloque(int(d))=="DESC"])
    meses=sorted({d//100 for d in cal if d>=20200101 and a5_bloque(int(d))=="DESC"})
    z,_=leer(publicas,cal)
    x=pd.read_csv(DIR/"OPERACIONES6.csv.gz")
    ref,casos=medir(x,z,meses)
    filas=[]
    for nombre,info in [("base",meta),("extendido",meta["ext_2006"])]:
        f=info["wide_parquet"]
        file=ruta/f["file"]
        assert hashlib.sha256(file.read_bytes()).hexdigest()==f["sha256"]
        cols={s.lower()+"_close":s for s in meta["series"]}
        y=pd.read_parquet(file,columns=list(cols),filters=[("date","in",fechas.to_pydatetime().tolist())]).rename(columns=cols)
        assert y.index.is_unique and y.index.isin(fechas).all()
        y.index=y.index.strftime("%Y%m%d").astype(int)
        y=y.reindex(cal)
        for s in y:
            a,b=y[s],z[s]
            ok=a.notna()&b.notna()
            filas.append(dict(fuente=nombre,serie=s,comunes=ok.sum(),solo_kaggle=(a.notna()&b.isna()).sum(),
                solo_publico=(b.notna()&a.isna()).sum(),distintos=(~np.isclose(a[ok],b[ok],atol=1e-5,rtol=0)).sum()))
        r,c=medir(x,y,meses)
        pd.testing.assert_frame_equal(casos,c)
        pd.testing.assert_frame_equal(ref,r)
    return pd.DataFrame(filas)


if __name__=="__main__":
    verificar(Path(os.environ["KAGGLE_DIARIO"]),Path(os.environ["CBOE_DIR"])).to_csv(DIR/"COTEJO13.csv",index=False)
