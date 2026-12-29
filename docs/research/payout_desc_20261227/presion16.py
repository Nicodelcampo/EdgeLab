"""K68 heredado. Medir sólo al instante de señal y usar cierres anteriores a 15:00."""
from cierre15 import pd,np,DIR,os,leer,elegible,exigir_desc
from reloj16 import EXCLUIR,auditar
import pyarrow.dataset as ds
import pyarrow as pa

ACCIONES=["AAPL","MSFT","AMZN","GOOGL","NVDA"]
FACTORES=["global","acelera","relativo","fallo","grandes"]


def bolsa(g):
    exigir_desc(g.index)
    ix=pd.to_datetime(g.index.astype(str))
    f=ds.dataset(os.environ["ACCIONES_M1"],format="parquet")
    dias=ix[ix.year>=2016].tz_localize("America/New_York").tz_convert("UTC")
    instantes=(dias.to_numpy(dtype="datetime64[ms]")[:,None]+np.arange(570,900)*np.timedelta64(1,"m")).ravel()
    horas=pa.array(instantes).cast(f.schema.field("timestamp").type)
    filtro=ds.field("ticker").isin(ACCIONES+["QQQ"])&ds.field("timestamp").isin(horas)
    x=f.to_table(columns=["timestamp","ticker","open","close","volume"],filter=filtro,use_threads=False).to_pandas()
    t=x.timestamp.dt.tz_convert("America/New_York")
    x["dia"]=t.dt.strftime("%Y%m%d").astype(int)
    x["k"]=t.dt.hour*60+t.dt.minute
    exigir_desc(x.dia)
    assert x.k.between(570,899).all() and not x.duplicated(["dia","ticker","k"]).any()
    x["dv"]=x.close*x.volume.astype(float)
    a=x[x.k==570].pivot(index="dia",columns="ticker",values="open")
    b=x[x.k==899].pivot(index="dia",columns="ticker",values="close")
    cambio=(b/a-1).reindex(g.index)
    peso=x.groupby(["dia","ticker"]).dv.sum().unstack().reindex(g.index)[ACCIONES]
    ok=cambio[ACCIONES].notna().all(axis=1)
    favor=cambio[ACCIONES].mul(g.lado,axis=0)>0
    n=favor.sum(axis=1).where(ok)
    return pd.DataFrame(dict(cantidad=n,grandes=(n>=4).astype(float).where(ok),
        participacion=((favor*peso).sum(axis=1)/peso.sum(axis=1)).where(ok),
        qqq=cambio.QQQ*1e4))


def fallo(o,p,c,fin,lado):
    medio=(p+o)/2
    return ((p-o)*lado>0)&(((c-medio[:,None])*lado[:,None]<0).any(axis=1))&((fin-medio)*lado>0)


def futuros(g):
    exigir_desc(g.index)
    ix=pd.to_datetime(g.index.astype(str))
    z=pd.DataFrame(index=g.index)
    for m in ["ES","HG","CL","NQ"]:
        b=leer(m,2012)
        def ap(k):
            return b.open.reindex(ix+pd.Timedelta(minutes=k)).to_numpy()
        o,p=ap(570),ap(900)
        z[m]=(p/o-1)*1e4
        z.loc[[not elegible(d,m) for d in g.index],m]=np.nan
    assert np.allclose(z.NQ.abs(),g.mov)
    g["relativo"]=((z.NQ-z.ES)*g.lado>0).astype(float).where(z.ES.notna())
    g["global"]=((g.unanimidad==1)&(z.HG*g.lado>0)&(z.CL*g.lado>0)).astype(float).where(
        g.unanimidad.notna()&z.HG.notna()&z.CL.notna())
    v=np.stack([ap(k) for k in range(840,901)],axis=1)
    rv=np.diff(np.log(v),axis=1)**2
    g["acelera"]=(rv[:,30:].sum(1)>rv[:,:30].sum(1)).astype(int)
    c=np.stack([b.close.reindex(ix+pd.Timedelta(minutes=k)).to_numpy() for k in range(840,900)],axis=1)
    assert np.isfinite(c).all() and np.isfinite(rv).all()
    g["fallo"]=fallo(o,v[:,0],c,p,g.lado.to_numpy()).astype(int)
    return g


if __name__=="__main__":
    g=pd.read_csv(DIR/"CIERRE15.csv").set_index("sesion")
    g=futuros(g)
    g.to_csv("/tmp/futuros16.csv")
    g=g.join(bolsa(g))
    auditar(g).to_csv(DIR/"RELOJ16.csv")
    g.drop(index=EXCLUIR).to_csv(DIR/"PRESION16.csv",index=True)
