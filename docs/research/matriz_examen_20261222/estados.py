"""Panel de estados por fecha: todo se conoce al cierre de la sesión previa. Se cargan sólo sesiones DESC antes de calcular nada."""
import sys,gc
import numpy as np,pandas as pd,pyarrow.parquet as pq
sys.path.insert(0,'.')
from edgelab.holdout import a5_bloque
S='E:/EdgeLab-turnos/flujo_20261222/matriz/'; B='E:/EdgeLab-fabrica/data/m1nt8/'; cut=pd.Timestamp('2026-09-30 22:00')
def diario(sym):
    f=pq.ParquetFile(f'{B}{sym}_M1_nonadj_utc.parquet'); P=[]
    for i in range(f.num_row_groups):
        d=f.read_row_group(i,columns=['open','high','low','close','datetime'] if 'datetime' in f.schema_arrow.names else ['open','high','low','close']).to_pandas()
        if 'datetime' in d: d=d.set_index('datetime')
        d=d[d.index<cut]
        if not len(d): continue
        t=d.index.tz_localize('UTC').tz_convert('America/New_York').tz_localize(None)-pd.Timedelta(0); k=(t+pd.Timedelta('6h')); g=k.year*10000+k.month*100+k.day
        m=t.hour*60+t.minute; r=(m>=570)&(m<955)
        d=d.assign(g=g)[r]; P.append(d.groupby('g').agg(o=('open','first'),h=('high','max'),l=('low','min'),c=('close','last')))
    D=pd.concat(P).groupby(level=0).agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last')); D=D[[a5_bloque(int(x))=='DESC' for x in D.index]]; return D
R=lambda x,n=250:x.rolling(n,min_periods=100).rank(pct=True)
E={}
for s in('ES','NQ','GC','ZN','6E','CL'):
    try: D=diario(s)
    except Exception as e: print(s,'falta',e); continue
    f=pd.to_datetime(D.index.astype(str)); cont=np.r_[False,(np.diff(f)/np.timedelta64(1,'D'))<=5]; rg=(D.h-D.l); a20=rg.rolling(20,min_periods=10).mean(); r1=(D.c-D.o)
    X=pd.DataFrame({'vol':R(a20/D.c),'volsube':R(rg.rolling(5).mean()/a20),'rango1':R(rg/a20),'dia1':R(r1/a20),'ibs':(D.c-D.l)/rg.replace(0,np.nan),'tend10':R((D.c-D.o).rolling(10,min_periods=8).sum()/a20)})
    X=X.shift(1); X.loc[~cont,['rango1','dia1','ibs']]=np.nan; X.columns=[f'{s}_{c}' for c in X]; E[s]=X; print(s,len(D),D.index[0],D.index[-1],flush=True); gc.collect()
P=pd.concat(E.values(),axis=1).sort_index()
V=pd.read_parquet(B+'cboe_volatility_daily.parquet'); print(list(V.columns)[:30],V.index[:2])
V.index=pd.to_datetime(V.index if not 'date' in V else V['date']); V=V[V.index<pd.Timestamp('2026-10-01')]
c={k.lower():k for k in V.columns}; g=lambda k:pd.to_numeric(V[c[k]],errors='coerce')
vx=pd.DataFrame({'VIX_nivel':R(g('vix_close')),'VIX_cambio':R(g('vix_close').pct_change())}) 
if 'vix9d_close' in c: vx['VIX_curva']=R(g('vix9d_close')/g('vix_close'))
q=pd.to_datetime(P.index.astype(str)); j=np.searchsorted(vx.index.to_numpy(),q.to_numpy(),side='left')-1
for k in vx: P[k]=np.where(j>=0,vx[k].to_numpy()[np.maximum(j,0)],np.nan)
P['CAL_dia_semana']=q.dayofweek/4; P['CAL_dia_mes']=q.day/31
P.to_pickle(S+'estados.pkl'); print(P.shape,P.notna().mean().round(2).to_dict())
