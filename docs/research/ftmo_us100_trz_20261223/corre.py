"""T, R y Z sobre el US100 de Dukascopy (barras bid, como MT5) y sobre NQ, mismo codigo y mismos dias DESC. uso: corre.py CFD|NQ"""
import os,sys,time,numpy as np,pandas as pd,pyarrow.parquet as pq
from edgelab.holdout import mascara_a5_desc
from edgelab.research.fundedsyncstack import build_multi_series,correr_modulo,load_m1_data
q=sys.argv[1]; T0=pd.Timestamp('2017-01-01',tz='UTC').value; T1=pd.Timestamp('2026-09-30 22:00',tz='UTC').value; f=[('time_utc_ns','>=',T0),('time_utc_ns','<',T1)]
if q=='CFD':
    d=pq.read_table('E:/dukascopy_parquet_dev/USATECHIDXUSD/USATECHIDXUSD_m1_jforex.parquet',columns=['time_utc_ns','bid_open','bid_high','bid_low','bid_close','ask_open','bid_vol'],filters=f).to_pandas().sort_values('time_utc_ns').drop_duplicates('time_utc_ns')
    raw=pd.DataFrame(dict(ts_ns=d.time_utc_ns.values,open=d.bid_open.values,high=d.bid_high.values,low=d.bid_low.values,close=d.bid_close.values,volume=d.bid_vol.values)); pd.DataFrame(dict(t=d.time_utc_ns.values,s=(d.ask_open-d.bid_open).values.astype('f4'))).to_pickle('spread.pkl')
else:
    m=pd.read_parquet('E:/datos/m1nt8/NQ_M1_nonadj_utc.parquet' if os.path.exists('E:/datos/m1nt8') else os.environ['EDGELAB_DATOS']+'/m1nt8/NQ_M1_nonadj_utc.parquet',filters=[('datetime','>=',pd.Timestamp('2017-01-01')),('datetime','<',pd.Timestamp('2026-09-30 22:00'))]); raw=pd.DataFrame({'ts_ns':m.index.astype('datetime64[ns]').asi8,**{c:m[c].values for c in('open','high','low','close','volume')}})
print(len(raw),pd.Timestamp(raw.ts_ns.iloc[-1]),flush=True); t=time.time(); ms=build_multi_series(load_m1_data(raw,tz_input='UTC',allow_sellado=False),tz_input='UTC',allow_sellado=False); print('series',round(time.time()-t),flush=True)
for k in'ZRT':
    t=time.time(); d=correr_modulo(k,ms,perfil='il_fabrica'); e=pd.to_datetime(d.entry_time_utc,unit='ns',utc=True).dt.tz_convert('America/New_York'); d['fecha']=(e+pd.Timedelta('6h')).dt.strftime('%Y%m%d').astype(int); d=d[(d.fecha>=20180101)&(d.fecha<20261001)]; d=d[np.asarray(mascara_a5_desc(d.fecha.values))]; d.to_pickle(f'{q}_{k}.pkl'); print(q,k,len(d),round(time.time()-t),flush=True)
