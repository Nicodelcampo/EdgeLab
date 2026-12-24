import sys,os,numpy as np,pandas as pd,pyarrow.parquet as pq,pyarrow.compute as pc,datetime as dt
from edgelab import holdout
inst=sys.argv[1]; V2='E:/EdgeLab-turnos/flujo_20261222/datos/m1nt8_v2/'; V1='E:/EdgeLab-rev1206/data/m1nt8/'
# K68: M1 sin ajuste; aqui solo se usan movimientos DENTRO de una misma sesion CME, nunca entre sesiones
f=f'{inst}_M1_nonadj_utc.parquet'; p=V2+f if os.path.exists(V2+f) else V1+f
P=pq.ParquetFile(p); cols=[c for c in P.schema_arrow.names if c.lower() in('datetime','ts','time','open','high','low','close','volume')]
print(inst,p[:3],cols,P.metadata.num_row_groups,P.metadata.num_rows,flush=True)
tc=[c for c in cols if c.lower() in('datetime','ts','time')][0]; H=[18*60,3*60,9*60+30,10*60,13*60,15*60+55]  # NY
out=[]
import pyarrow as pa
for b in P.iter_batches(400_000,columns=cols):
    d=b.to_pandas().reset_index(); d=d.rename(columns={d.columns[0]:"datetime"}) if "datetime" not in d else d; t=pd.to_datetime(d[tc],utc=True); k=(t<pd.Timestamp('2026-09-30 22:00',tz='UTC'))&(t>=pd.Timestamp('2008-01-01',tz='UTC'))
    d=d[k.to_numpy()]; t=t[k.to_numpy()]
    if not len(d): continue
    ny=(t-pd.Timedelta(minutes=1)).dt.tz_convert('America/New_York')   # inicio del minuto (sello = cierre)
    ses=(ny+pd.Timedelta(hours=6)).dt.strftime('%Y%m%d').astype(int).to_numpy(); m=((ny.dt.hour*60+ny.dt.minute-18*60)%1440).to_numpy()
    d=d.rename(columns=str.lower)[['open','high','low','close']]; d['ses']=ses; d['m']=m; out.append(d)
d=pd.concat(out,ignore_index=True); d=d[d.m<1320]
c=[0,540,930-0,960,1140,1315]   # 18:00, 03:00, 09:30, 10:00, 13:00, 15:55
g=np.digitize(d.m,c[1:]); d['seg']=g
a=d.groupby(['ses','seg'],sort=True).agg(o=('open','first'),h=('high','max'),l=('low','min'),c=('close','last'),n=('m','size'),m0=('m','first')).unstack('seg')
a.columns=[f'{x}{y}' for x,y in a.columns]; a.index.name='ses'
a.to_pickle(f'pan_{inst}.pkl'); print(inst,a.shape,a.index.min(),a.index.max())
