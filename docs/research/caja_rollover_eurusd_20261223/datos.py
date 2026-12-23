"""Minutos seguidos (calendario UTC) de un par spot Dukascopy: O H L C medio, spread, volumen. Corta en 2026-09-30 21:00 UTC (17:00 NY, abre la sesion sellada)."""
import sys,os,numpy as np,pandas as pd,pyarrow.parquet as pq; sys.path.insert(0,'E:/EdgeLab-sistema')
from edgelab.forja.datos import particion
AQ='E:/EdgeLab-turnos/flujo_20261222/caja/'; FIN=pd.Timestamp('2026-09-30 21:00').value//60_000_000_000; INI=pd.Timestamp('2016-01-03 00:00').value//60_000_000_000; N=FIN-INI
def arma(p):
    f=f'{AQ}{p}.npy'
    if os.path.exists(f): return np.load(f,mmap_mode='r')
    q=next(x for x in(f'E:/dukascopy_parquet_dev/{p}/{p}_m1_jforex.parquet',f'E:/dukascopy_parquet_dev/{p}/{p}_m1.parquet') if os.path.exists(x)); A=np.full((N,6),np.nan,'float32'); P=pq.ParquetFile(q); cs=['time_utc_ns']+[f'{a}_{b}' for a in('bid','ask') for b in('open','high','low','close')]+[c for c in('bid_vol','ask_vol') if c in P.schema_arrow.names]
    for b in P.iter_batches(500_000,columns=cs):
        d=b.to_pandas(); m=d.time_utc_ns.to_numpy()//60_000_000_000-INI; k=(m>=0)&(m<N); d,m=d[k],m[k]
        for j,c in enumerate(('open','high','low','close')): A[m,j]=(d['bid_'+c].to_numpy()+d['ask_'+c].to_numpy())/2
        A[m,4]=np.maximum(d.ask_close.to_numpy()-d.bid_close.to_numpy(),0); A[m,5]=(d.bid_vol+d.ask_vol).to_numpy() if 'bid_vol' in d else 1
    np.save(f,A); return A
class Par:
    def __init__(z,p):
        A=np.array(arma(p)); z.p=p; z.vivo=np.isfinite(A[:,3]); C=pd.Series(A[:,3]).ffill().bfill().to_numpy(); z.C=C
        for j in(0,1,2): A[:,j]=np.where(z.vivo,A[:,j],C)
        A[:,3]=C; A[:,4]=pd.Series(A[:,4]).ffill().bfill(); A[:,5]=np.nan_to_num(A[:,5]); z.A=A
        h=pd.DatetimeIndex(((np.arange(N//60+1)*60+INI)*60).astype('datetime64[s]')); ny=(h.tz_localize('UTC').tz_convert('America/New_York').tz_localize(None)-h).total_seconds().to_numpy()//60; z.ny=np.repeat(ny,60)[:N].astype(int)
        loc=np.arange(N)+INI+z.ny+420; z.dia=loc//1440; z.min=loc%1440     # dia de trading 17-17 NY; minuto 0 = 17:00 NY
        v=z.vivo; u,i=np.unique(z.dia[v],return_index=True); hi=np.maximum.reduceat(A[v,1],i); lo=np.minimum.reduceat(A[v,2],i); n=np.diff(np.r_[i,v.sum()]); ok=n>1000; u,hi,lo=u[ok],hi[ok],lo[ok]; z.dias=u; z.atr=pd.Series(hi-lo).rolling(20).mean().shift(1).to_numpy(); z.fec=pd.DatetimeIndex((u*86400).astype('datetime64[s]')).strftime('%Y%m%d').astype(int).to_numpy(); z.parte=np.where(np.isfinite(z.atr),particion(z.fec),0)
        z.ini=np.searchsorted(z.dia,u)      # indice del minuto 17:00 NY de cada dia
    def cajas(z,m0,largo=60,reloj='NY',vida=1320):
        """Indice de inicio de caja por dia medible. m0: minutos desde 17:00 NY, o hora UTC*60 si reloj='UTC'. Toda la ventana cae en dias DESC."""
        k=np.arange(len(z.dias))
        if reloj=='NY': t=z.ini+m0
        else: base=z.dias*1440-INI; t=base-1440+m0 if m0>=1200 else base+m0     # misma fecha de trading
        ok=(z.parte>0)&(t>=0)&(t+largo+vida<N); t,k=t[ok],k[ok]; fin=t+largo+vida-1; d2=np.searchsorted(z.dias,z.dia[np.minimum(fin,N-1)]); d2c=np.minimum(d2,len(z.dias)-1); bueno=(z.dias[d2c]==z.dia[fin])&(z.parte[d2c]>0); cs=np.r_[0,np.cumsum(z.vivo)]
        bueno&=(cs[t+largo]-cs[t]>.6*largo)&(cs[t+largo+vida]-cs[t+largo]>.85*vida); return t[bueno],k[bueno]
if __name__=='__main__':
    import time
    for p in sys.argv[1:]: t=time.time(); z=Par(p); a,_=z.cajas(0); b,_=z.cajas(22*60,reloj='UTC'); print(p,z.vivo.sum(),len(z.dias),(z.parte==1).sum(),(z.parte==2).sum(),'cajas NY17',len(a),'UTC22',len(b),'iguales',len(np.intersect1d(a,b)),round(time.time()-t,1),flush=True)
