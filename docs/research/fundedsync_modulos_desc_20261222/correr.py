"""Operaciones DESC de un grupo de modulos FundedSync, por contrato, 2018 a 2026-09."""
import os,sys,time
import numpy as np,pandas as pd
from edgelab.holdout import a5_bloque
def solo_desc(*F): return np.array([all(a5_bloque(int(x))=="DESC" for x in t) for t in zip(*F)],bool)  # mascara_a5_limpia deja pasar REP
from edgelab.costos import friccion_rt_puntos
from edgelab.research.fundedsyncstack import build_multi_series,correr_modulo,load_m1_data
m=pd.read_parquet(os.environ['EDGELAB_DATOS']+'/m1nt8/NQ_M1_nonadj_utc.parquet',filters=[('datetime','>=',pd.Timestamp('2017-01-01')),('datetime','<',pd.Timestamp('2026-10-01'))])
raw=pd.DataFrame({'ts_ns':m.index.asi8,**{c:m[c].values for c in('open','high','low','close','volume')}}); del m
ms=build_multi_series(load_m1_data(raw,tz_input='UTC',allow_sellado=False),tz_input='UTC',allow_sellado=False); del raw
b=ms.bip1; ts=b.ts_ns; o=b.open; print('listo',len(ts),flush=True)
costo=friccion_rt_puntos('NQ'); rng=np.random.default_rng(20261222)
for k in sys.argv[1].split(','):
    t0=time.time(); d=correr_modulo(k,ms,perfil='il_fabrica')
    e=pd.to_datetime(d.entry_time_utc,unit='ns',utc=True).dt.tz_convert('America/Chicago'); x=pd.to_datetime(d.exit_time_utc,unit='ns',utc=True).dt.tz_convert('America/Chicago')
    fe=(e+pd.Timedelta('7h')).dt.strftime('%Y%m%d').astype(int); fx=(x+pd.Timedelta('7h')).dt.strftime('%Y%m%d').astype(int)
    q=np.asarray(solo_desc(fe.values,fx.values))&(fe.values>=20180101); d=d[q].copy(); d['fecha']=fe[q]; d['ne']=x[q].dt.date.values!=e[q].dt.date.values
    d['bruto']=d.pnl_pts/d.entry_price*1e4; d['costo']=costo/d.entry_price*1e4; d['neto']=d.bruto-d.costo
    # control: misma hora, lado y duracion en otros dias DESC a menos de 60 dias
    dur=(d.exit_time_utc-d.entry_time_utc).values.astype('int64'); en=d.entry_time_utc.values.astype('int64'); S=np.zeros(len(d)); C=np.zeros(len(d))
    for r in range(12):
        s=rng.integers(1,9,len(d))*7*rng.choice([-1,1],len(d)); a=en+s*86400*10**9; z=a+dur
        i=np.searchsorted(ts,a); j=np.searchsorted(ts,z); ok=(i<len(ts))&(j<len(ts)); i=np.minimum(i,len(ts)-1); j=np.minimum(j,len(ts)-1)
        f=(pd.to_datetime(a,utc=True).tz_convert('America/Chicago')+pd.Timedelta('7h')).strftime('%Y%m%d').astype(int).values
        ok&=(np.abs(ts[i]-a)<=3*10**11)&(np.abs(ts[j]-z)<=3*10**11)&np.asarray(solo_desc(f,f)); ret=(o[j]-o[i])/o[i]*1e4*d.side.values
        S+=np.where(ok,ret,0); C+=ok
    d['azar']=np.where(C>0,S/np.maximum(C,1),np.nan); d.to_pickle(f'E:/EdgeLab-turnos/modulos/{k}.pkl'); print(k,len(d),round(time.time()-t0,1),flush=True)
