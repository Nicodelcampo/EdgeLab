"""Ampliar eventos congelados PERFIL8, K68 sin empalmes. Sólo DESC."""
import json
import os
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.dataset as ds
from perfil8 import DIR, exigir_desc, a5_bloque, perfil, leer, costos


def flujos(m):
    if m not in ("YM","RTY","GC"):
        return {}
    meta=json.loads((DIR.parents[1]/"data_catalog/RESOLVER.json").read_text())
    ref={r["date"]:r["contract"] for r in meta["instruments"][m]["sessions"]
         if r["approved"] and a5_bloque(r["date"])=="DESC"}
    src=ds.dataset(Path(os.environ["FLUJO_DIR"])/(m+"__60s.parquet"),format="parquet")
    x=src.to_table(filter=ds.field("session_date").isin(list(ref))).to_pandas()
    t=pd.to_datetime(x.bucket_utc_ns,unit="ns",utc=True).dt.tz_convert("America/New_York")
    x["k"]=t.dt.hour*60+t.dt.minute-570
    x=x[(x.contract==x.session_date.map(ref))&x.k.between(0,384)]
    return {int(d.replace("-","")):g.set_index("k").reindex(range(385))
            for d,g in x.groupby("session_date") if not g.k.duplicated().any()}


def ampliar(m,x):
    b=leer(m,2008,volumen=True).between_time("09:30","15:54")
    tick=costos.tick_size(m)
    ref=flujos(m)
    out=[]
    for d,g in x.groupby("sesion"):
        h=b.loc[str(d)[:4]+"-"+str(d)[4:6]+"-"+str(d)[6:]]
        o,l,u,c=[np.rint(h[s].to_numpy()/tick) for s in ("open","low","high","close")]
        v=h.volume.to_numpy()
        base,w,p,_,tip,_=perfil(l[:120],u[:120],c[:120],v[:120])
        p,tip=p/p.mean(),tip/tip.mean()
        k=g.minuto.to_numpy()-570
        lado=g.lado.to_numpy()
        j=g.zona.to_numpy()
        assert np.allclose(g.vol,p[j]) and np.allclose(g.prof,np.where(
            lado>0,(c[k]-base)/w-j,j+1-(c[k]-base)/w))
        delta=np.full(len(g),np.nan)
        if d in ref:
            f=ref[d]
            a=k[:,None]-np.arange(3)
            valid=(f.close.to_numpy()[a]==c[a]).all(1)
            valid &= (f.volume.to_numpy()[a]==v[a]).all(1)
            q=f.signed_volume.to_numpy()[a].sum(1)
            delta[valid]=lado[valid]*q[valid]/np.maximum(1,v[a][valid].sum(1))
        out.append(pd.DataFrame(dict(frente=p[j+lado],atras=p[j-lado],
            frente_tip=tip[j+lado],distancia=np.abs(j-p.argmax()),
            vuelta=lado*(c[119]-o[0])<0,delta=delta,
            avance3=lado*(c[k+3]-c[k])/w,avance10=lado*(c[k+10]-c[k])/w,
            tramo=lado*(c[k]-c[k-3])/w),index=g.index))
    return pd.concat(out)


if __name__=="__main__":
    x=pd.read_parquet(DIR/"PERFIL8.parquet")
    exigir_desc(x.sesion)
    partes=[]
    for m,g in x.groupby("mercado"):
        partes.append(ampliar(m,g))
        print(m,flush=True)
    y=x.join(pd.concat(partes),validate="one_to_one")
    assert y.avance10.notna().all()
    y.to_parquet(DIR/"PARED9.parquet",index=False)
