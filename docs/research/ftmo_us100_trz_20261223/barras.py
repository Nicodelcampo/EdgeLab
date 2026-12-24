import numpy as np,pandas as pd,pyarrow.parquet as pq
T0=pd.Timestamp('2017-01-01',tz='UTC').value; T1=pd.Timestamp('2026-09-30 22:00',tz='UTC').value
d=pq.read_table('E:/dukascopy_parquet_dev/USATECHIDXUSD/USATECHIDXUSD_m1_jforex.parquet',columns=['time_utc_ns','bid_open','bid_high','bid_low','bid_close','bid_vol'],filters=[('time_utc_ns','>=',T0),('time_utc_ns','<',T1)]).to_pandas().sort_values('time_utc_ns').drop_duplicates('time_utc_ns')
a=np.c_[d.time_utc_ns.values/1e9+60,d[['bid_open','bid_high','bid_low','bid_close','bid_vol']].to_numpy(float)].astype('<f8'); a.tofile('us100.bin'); print(a.shape)
