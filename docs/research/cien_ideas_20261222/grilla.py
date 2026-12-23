"""Grilla de minutos por sesion CME: m1/<INST>.npy [sesion, minuto desde 18:00 NY, O H L C V]; sesiones en m1/<INST>_ses.npy. Nada desde 2026-09-30 22:00 UTC."""
import sys,time,numpy as np,pandas as pd,pyarrow.parquet as pq
sys.path.insert(0,'../matriz2'); import barras as B
INI=pd.Timestamp('2007-06-01').value//60_000_000_000
def hace(i):
    t0=time.time(); P=pq.ParquetFile(B.ruta(i)); O=[]; N=P.schema_arrow.names; duk=i[0]=='D'
    for b in P.iter_batches(1_000_000):
        d=b.to_pandas().reset_index(); d.columns=[str(c).lower() for c in d.columns]
        if duk:
            for c in('open','high','low','close'): d[c]=(d['bid_'+c]+d['ask_'+c])/2
            d['datetime']=pd.to_datetime(d.time_utc_ns)
        if 'volume' not in d: d['volume']=0.
        tc=next(c for c in d if str(d[c].dtype).startswith('datetime')); s=d[tc]; s=s.dt.tz_convert('UTC').dt.tz_localize(None) if s.dt.tz is not None else s
        m=s.to_numpy().astype('datetime64[m]').astype('int64')-(0 if duk else 1); k=(m>=INI)&(m<B.FIN-1)
        if k.any(): O.append((m[k],d.loc[k,['open','high','low','close','volume']].to_numpy('float32')))
    m=np.concatenate([a for a,_ in O]); v=np.concatenate([b for _,b in O]); h,inv=np.unique(m//60,return_inverse=True); u=pd.DatetimeIndex((h*3600).astype('datetime64[s]'))
    off=(u.tz_localize('UTC').tz_convert('America/New_York').tz_localize(None)-u).total_seconds().to_numpy()//60; l=m+off[inv].astype('int64')+360; dia=l//1440; b=l%1440; ok=b<1380; dia,b,v=dia[ok],b[ok],v[ok]
    S=np.unique(dia); r=np.searchsorted(S,dia); n=np.bincount(r); q=n>=400; nr=np.cumsum(q)-1; A=np.full((q.sum(),1380,5),np.nan,'float32'); z=q[r]; A[nr[r[z]],b[z]]=v[z]
    ses=pd.DatetimeIndex((S[q]*86400).astype('datetime64[s]')).strftime('%Y%m%d').astype(int).to_numpy(); np.save(f'm1/{i}.npy',A); np.save(f'm1/{i}_ses.npy',ses); print(i,A.shape,ses[0],ses[-1],'vol',np.nanmean(A[:,900,4])>0,round(time.time()-t0,1),flush=True)
for i in sys.argv[1:]:
    try: hace(i)
    except Exception as e: print(i,'ERROR',repr(e)[:200],flush=True)
