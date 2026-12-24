"""Grilla por minuto de los mercados Dukascopy: g/<I>.npy [ses,1380, O H L C (medio), spread, vol compra, vol venta]. Nada desde 2026-09-30 22:00 UTC."""
import sys,os,time,numpy as np,pandas as pd,pyarrow.parquet as pq
FIN=pd.Timestamp('2026-09-30 22:00').value//60_000_000_000; K='E:/dukascopy_parquet_dev/'
def hace(i):
    t0=time.time(); R=[p for p in(f'{K}{i}/{i}_m1_jforex.parquet',f'{K}{i}/{i}_m1.parquet',f'{K}{i}_kaggle/{i}_m1.parquet') if os.path.exists(p)]; O=[]
    if len(R)==2 and 'jforex' in R[0]: R=R[:1]
    for p in R:
        P=pq.ParquetFile(p); hay=set(P.schema_arrow.names)
        for b in P.iter_batches(1_000_000,columns=[c for c in ['time_utc_ns']+[f'{s}_{c}' for s in('bid','ask') for c in('open','high','low','close','vol')] if c in hay]):
            d={n:b.column(j).to_numpy(zero_copy_only=False) for j,n in enumerate(b.schema.names)}; d.setdefault('bid_vol',np.full(b.num_rows,np.nan)); d.setdefault('ask_vol',np.full(b.num_rows,np.nan)); m=d['time_utc_ns']//60_000_000_000; k=m<FIN-1
            O.append((m[k],np.column_stack([*[(d['bid_'+c]+d['ask_'+c])/2 for c in('open','high','low','close')],d['ask_close']-d['bid_close'],d['bid_vol'],d['ask_vol']]).astype('float32')[k]))
    m=np.concatenate([a for a,_ in O]); v=np.concatenate([b for _,b in O]); h,inv=np.unique(m//60,return_inverse=True); u=pd.DatetimeIndex((h*3600).astype('datetime64[s]'))
    off=(u.tz_localize('UTC').tz_convert('America/New_York').tz_localize(None)-u).total_seconds().to_numpy()//60; l=m+off[inv].astype('int64')+360; dia=l//1440; b=l%1440; ok=b<1380; dia,b,v=dia[ok],b[ok],v[ok]
    S=np.unique(dia); r=np.searchsorted(S,dia); q=np.bincount(r)>=250; nr=np.cumsum(q)-1; A=np.full((q.sum(),1380,7),np.nan,'float32'); z=q[r]; A[nr[r[z]],b[z]]=v[z]
    ses=pd.DatetimeIndex((S[q]*86400).astype('datetime64[s]')).strftime('%Y%m%d').astype(int).to_numpy(); np.save(f'g/{i}.npy',A); np.save(f'g/{i}_ses.npy',ses)
    a=np.isfinite(A[-500:,:,3]).mean(0); w=np.where(a>.5)[0]; print(i,A.shape[0],ses[0],ses[-1],'activo',*(f'{(x//60+18)%24:02d}:{x%60:02d}' for x in(w[0],w[-1])),'spread/rango %.3f'%(np.nanmedian(A[-500:,:,4])/np.median(np.nanmax(A[-500:,:,1],1)-np.nanmin(A[-500:,:,2],1))),'min 0-spread %.3f'%np.mean(A[-500:,:,4]<=0),round(time.time()-t0,1),flush=True)
for i in sys.argv[1:]:
    try: hace(i)
    except Exception as e: print(i,'ERROR',repr(e)[:200],flush=True)
