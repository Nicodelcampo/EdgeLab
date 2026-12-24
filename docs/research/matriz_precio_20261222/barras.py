"""Barras de 15 min por sesion CME (18:00-17:00 NY) para la matriz. K68: M1 sin ajuste, nunca se restan precios entre sesiones."""
import sys,os,glob,time,numpy as np,pandas as pd,pyarrow.parquet as pq
V2='E:/EdgeLab-turnos/flujo_20261222/datos/m1nt8_v2/'; V1='E:/EdgeLab-rev1206/data/m1nt8/'; DK='E:/dukascopy_parquet_dev/'
def ruta(i):
    if i.startswith('D_'): return next(p for p in (f'{DK}{i[2:]}/{i[2:]}_m1_jforex.parquet',f'{DK}{i[2:]}/{i[2:]}_m1.parquet') if os.path.exists(p))
    f=f'{i}_M1_nonadj_utc.parquet'; return V2+f if os.path.exists(V2+f) else V1+f
FIN=pd.Timestamp('2026-09-30 22:00').value//60_000_000_000; INI=pd.Timestamp('2006-01-01').value//60_000_000_000
def hace(i):
    t0=time.time(); P=pq.ParquetFile(ruta(i)); O=[]
    for b in P.iter_batches(1_000_000):
        d=b.to_pandas().reset_index(); d.columns=[str(c).lower() for c in d.columns]
        if 'time_utc_ns' in d:
            for c in ('open','high','low','close'): d[c]=(d['bid_'+c]+d['ask_'+c])/2
            d['datetime']=pd.to_datetime(d.time_utc_ns); d['spr']=d.ask_close-d.bid_close
        else: d['spr']=0.
        tc=next(c for c in d if str(d[c].dtype).startswith('datetime')); s=d[tc]; s=s.dt.tz_convert('UTC').dt.tz_localize(None) if s.dt.tz is not None else s
        m=s.to_numpy().astype('datetime64[m]').astype('int64')-(0 if i.startswith('D_') else 1)     # NT8 sella al cierre; Dukascopy al inicio
        k=(m>=INI)&(m<FIN-1); m=m[k]; v=d.loc[k,['open','high','low','close','spr']].to_numpy('float64')
        if len(m): O.append((m,v))
    m=np.concatenate([a for a,_ in O]); v=np.concatenate([b for _,b in O]); o=np.argsort(m,kind='stable'); m,v=m[o],v[o]
    h,inv=np.unique(m//60,return_inverse=True)
    ny=pd.DatetimeIndex((h*3600).astype('datetime64[s]')).tz_localize('UTC').tz_convert('America/New_York'); off=(ny.tz_localize(None)-pd.DatetimeIndex((h*3600).astype('datetime64[s]'))).total_seconds().to_numpy()//60
    l=m+off[inv].astype('int64')+360; dia=l//1440; b=(l%1440)//15; ok=b<92; m,v,dia,b=m[ok],v[ok],dia[ok],b[ok]
    key=dia*100+b; u,p=np.unique(key,return_index=True); q=np.r_[p[1:],len(key)]
    D=np.unique(u//100); A=np.full((len(D),92,5),np.nan,'float64'); r=np.searchsorted(D,u//100); c=u%100
    A[r,c,0]=v[p,0]; A[r,c,1]=np.maximum.reduceat(v[:,1],p); A[r,c,2]=np.minimum.reduceat(v[:,2],p); A[r,c,3]=v[q-1,3]; A[r,c,4]=np.add.reduceat(v[:,4],p)/(q-p)
    ses=pd.DatetimeIndex((D*86400).astype('datetime64[s]')).strftime('%Y%m%d').astype(int).to_numpy()
    n=np.isfinite(A[:,:,3]).sum(1)>=40; np.savez(f'barras/{i}.npz',ses=ses[n],A=A[n]); print(i,n.sum(),ses[n][0],ses[n][-1],round(time.time()-t0,1),'s',flush=True)
for i in sys.argv[1:]: 
    try: hace(i)
    except Exception as e: print(i,'ERROR',repr(e)[:200],flush=True)
