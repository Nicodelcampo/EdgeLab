import sys; sys.path.insert(0,'.')
import numpy as np,pandas as pd,datetime as dt,pyarrow.parquet as pq
from edgelab import holdout
from edgelab.live_swing.senales import en_ventana_temporada as V
s,ent=sys.argv[1:3]; O=[]
f=pq.ParquetFile(f'data/dukascopy_m1/{s}_m1.parquet'); c=['time_utc_ns','bid_open','ask_open','bid_high','bid_low','bid_close','ask_close']
ok={}
def D(x):
    if x not in ok: ok[x]=x<20261001 and holdout.a5_bloque(int(x))=='DESC'
    return ok[x]
for g in range(f.num_row_groups):
    d=f.read_row_group(g,columns=c).to_pandas(); d=d[d.time_utc_ns<holdout.HOLDOUT_APERTURA_UTC_NS]
    t=pd.DatetimeIndex(pd.to_datetime(d.time_utc_ns.to_numpy(),unit='ns',utc=True)).tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=6)
    d['f']=t.year*10000+t.month*100+t.day; d['m']=t.hour*60+t.minute; O.append(d[(np.array([D(x) for x in d.f],bool))&(t.dayofweek<5)])
d=pd.concat(O).sort_values('time_utc_ns'); h=lambda x:(int(x[:2])*60+int(x[3:])+360)%1440
d=d[d.m<1380]; g=d.groupby('f'); n=g.size()
T=pd.DataFrame(dict(h=g.bid_high.max(),l=g.bid_low.min(),c=g.bid_close.last(),c16=d[d.m<h('16:00')].groupby('f').bid_close.last()))
q=lambda x:d[(d.m>=h(x))&(d.m<h(x)+20)].groupby('f')[['bid_open','ask_open']].first()
a,b=q(ent),q('15:50'); T['e']=a.ask_open; T['mid']=a.mean(axis=1); T['s']=b.bid_open; T=T[n.reindex(T.index)>=300]
x=pd.to_datetime(T.index.astype(str)); T['bl']=(pd.Series(x).diff().dt.days.gt(5).cumsum()).to_numpy(); k=T.groupby('bl'); pc=k.c.shift(1)
T['atr']=(np.fmax(T.h,pc)-np.fmin(T.l,pc)).rolling(20,min_periods=15).mean().shift(1); r=k.c16.diff()/T.atr
T['s5']=r.groupby(T.bl).transform(lambda z:z.rolling(5).sum().shift(1)); T['ok']=[V(i.date())[0] for i in x]; T['neto']=(T.s-T.e-.6e-4*T.mid)/T.atr
T=T[T.index>=20160101].dropna(subset=['neto','s5']); T[['ok','s5','neto']].assign(sym=s).to_csv(f'{sys.argv[3]}/vt_{s}.csv')
