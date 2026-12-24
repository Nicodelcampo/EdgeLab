import sys,os,time; sys.path[:0]=['tools','.']
import pandas as pd
from edgelab.research.fundedsyncstack import build_multi_series,correr_modulo,load_m1_data
m=pd.read_parquet(os.environ['EDGELAB_DATOS']+'/m1nt8/NQ_M1_nonadj_utc.parquet',filters=[('datetime','>=',pd.Timestamp('2021-09-01')),('datetime','<',pd.Timestamp('2026-05-01'))])
raw=pd.DataFrame({'ts_ns':m.index.asi8,**{c:m[c].values for c in('open','high','low','close','volume')}})
ms=build_multi_series(load_m1_data(raw,tz_input='UTC',allow_sellado=False),tz_input='UTC',allow_sellado=False)
cal=pd.bdate_range('2021-09-01','2026-04-30')
for k in sys.argv[1].split(','):
    t0=time.time(); d=correr_modulo(k,ms,perfil='il_fabrica'); t=pd.to_datetime(d.exit_time_utc,unit='ns',utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None).dt.normalize()
    d.to_pickle(f'E:/EdgeLab-turnos/modulos/op21_{k}.pkl'); print(k,len(d),flush=True)
