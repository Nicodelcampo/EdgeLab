"""Modulos de fabrica sin tocar sobre otros mercados. Reloj: la apertura local se corre a las 09:30 de Nueva York (o reloj NY tal cual). Precio reescalado por una constante para que los topes en puntos valgan lo mismo que en NQ."""
import sys,time,glob,numpy as np,pandas as pd,pyarrow.parquet as pq
from edgelab.holdout import mascara_a5_desc
from edgelab.research.fundedsyncstack import build_multi_series,correr_modulo,load_m1_data
S,rel=sys.argv[1].split(':'); mods=sys.argv[2].split(',')
Z={'DEUIDXEUR':('Europe/Berlin',30),'FRAIDXEUR':('Europe/Paris',30),'EUSIDXEUR':('Europe/Berlin',30),'ESPIDXEUR':('Europe/Madrid',30),'NLDIDXEUR':('Europe/Amsterdam',30),'CHEIDXCHF':('Europe/Zurich',30),'GBRIDXGBP':('Europe/London',90),'JPNIDXJPY':('Asia/Tokyo',30),'HKGIDXHKD':('Asia/Hong_Kong',0),'AUSIDXAUD':('Australia/Sydney',-30),'XAUUSD':('America/New_York',70)}
t0=time.time(); T1=pd.Timestamp('2017-06-01',tz='UTC').value
d=pq.read_table(f'E:/EdgeLab-rev1206/data/m1nt8/{S}_M1_nonadj_utc.parquet',filters=[('datetime','>=',pd.Timestamp('2007-06-01')),('datetime','<',pd.Timestamp('2017-06-01'))]).to_pandas().reset_index()
d['time_utc_ns']=d.datetime.values.astype('datetime64[ns]').astype('int64'); d=d.rename(columns=dict(open='bid_open',high='bid_high',low='bid_low',close='bid_close',volume='bid_vol')).sort_values('time_utc_ns').drop_duplicates('time_utc_ns'); d['ask_open']=d.bid_open+dict(NQ=.45,ES=.33,YM=1.9)[S]
if rel=='LOC':
    z,m=Z[S]; w=pd.to_datetime(d.time_utc_ns,utc=True).dt.tz_convert(z).dt.tz_localize(None)+pd.Timedelta(minutes=m); n=pd.DatetimeIndex(w).tz_localize('America/New_York',ambiguous='NaT',nonexistent='NaT').tz_convert('UTC'); k=~n.isna(); d=d[np.asarray(k)]; d['time_utc_ns']=n[k].as_unit('ns').asi8; d=d.sort_values('time_utc_ns').drop_duplicates('time_utc_ns')
ts=d.time_utc_ns.values; e=13000/np.median(d.bid_close); o,h,l,c=(d['bid_'+x].values*e for x in('open','high','low','close')); sp=((d.ask_open-d.bid_open)/d.bid_open).values*1e4
ny=pd.to_datetime(ts,utc=True).tz_convert('America/New_York'); fe=(ny+pd.Timedelta('6h')).strftime('%Y%m%d').astype(int).values; mi=ny.hour.values*60+ny.minute.values
g=pd.DataFrame(dict(f=fe,h=h,l=l,c=c)).groupby('f').agg(h=('h','max'),l=('l','min'),c=('c','last'),n=('c','size')); g=g[g.n>200]; pc=g.c.shift(); atr=(np.maximum(g.h,pc)-np.minimum(g.l,pc)).rolling(20).mean().shift()
k=(mi>=570)&(mi<585); orb=pd.DataFrame(dict(f=fe[k],h=h[k],l=l[k])).groupby('f').agg(h=('h','max'),l=('l','min')); orb=orb.h-orb.l
vol=np.maximum(d.bid_vol.values.astype(float),1e-6); ms=build_multi_series(load_m1_data(pd.DataFrame(dict(ts_ns=ts,open=o,high=h,low=l,close=c,volume=vol)),tz_input='UTC',allow_sellado=False),tz_input='UTC',allow_sellado=False); del d; print(S,rel,len(ts),'series',round(time.time()-t0),flush=True); rg=np.random.default_rng(5); R=[]
for q in mods:
    t1=time.time()
    try: x=correr_modulo(q,ms)
    except Exception as er: print(S,rel,q,'ERROR',repr(er)[:200],flush=True); continue
    if not len(x): print(S,rel,q,0); continue
    a=x.entry_time_utc.values.astype('int64'); b=x.exit_time_utc.values.astype('int64'); en=pd.to_datetime(a,utc=True).tz_convert('America/New_York'); x['fecha']=(en+pd.Timedelta('6h')).strftime('%Y%m%d').astype(int); kk=(x.fecha.values>=20080101)&np.asarray(mascara_a5_desc(x.fecha.values)); x=x[kk].copy(); a,b=a[kk],b[kk]; sd=x.side.values; A=x.fecha.map(atr).values
    i=np.searchsorted(ts,a-60*10**9); j=np.minimum(np.searchsorted(ts,b),len(ts)-1); spr=sp[np.where(sd>0,np.minimum(i,len(ts)-1),j)]; pts=x.pnl_pts.values.copy(); fin=np.zeros(len(x),bool)
    if q=='T': ri=np.clip(x.fecha.map(orb).values*1.25,2,100)
    else:
        ri=.5*A
        if q in 'RZ':
            for n,(u,v,s,p) in enumerate(zip(i,np.maximum(j,i+1),sd,x.entry_price.values)):
                ad=p-l[u:v] if s>0 else h[u:v]-p; w=np.flatnonzero(ad>=ri[n])
                if len(w): y=u+w[0]; pts[n]=-max(ri[n],s*(p-o[y]) if w[0] else ri[n]); fin[n]=True
    # control: mismo reloj, lado y duracion en otras semanas
    SS=np.zeros(len(x)); CC=np.zeros(len(x))
    for r in range(8):
        u=a+rg.integers(1,9,len(x))*rg.choice([-1,1],len(x))*7*86400*10**9; v=u+(b-a); y=np.minimum(np.searchsorted(ts,u),len(ts)-1); w=np.minimum(np.searchsorted(ts,v),len(ts)-1); ff=fe[y]; ok=(np.abs(ts[y]-u)<3e11)&(np.abs(ts[w]-v)<3e11)&np.asarray(mascara_a5_desc(ff)); SS+=np.where(ok,(o[w]/o[y]-1)*1e4*sd,0); CC+=ok
    R.append(pd.DataFrame(dict(m=S,rel=rel,mod=q,fecha=x.fecha.values,min=(en[kk].hour*60+en[kk].minute),t=a,dur=(b-a)/6e10,side=sd,px=x.entry_price.values,pb=pts/x.entry_price.values*1e4,ri=ri/x.entry_price.values*1e4,atr=A/x.entry_price.values*1e4,spr=spr,azar=SS/np.where(CC>0,CC,np.nan),stop=fin))); print(S,rel,q,len(x),round(time.time()-t1),flush=True)
pd.concat(R).to_pickle(f'viejo_{S}_{rel}.pkl'); print('LISTO',S,rel,round(time.time()-t0),flush=True)
