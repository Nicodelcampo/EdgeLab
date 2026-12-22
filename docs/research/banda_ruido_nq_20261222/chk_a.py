# revision independiente de A1: salida con bucle simple y senal recalculada solo con velas anteriores a la entrada
import sys
from base import *
SYM=sys.argv[1]
res,pl=pd.read_pickle(OUT+f'a_{SYM}.pkl'); q=res['A1']; fr=friccion_rt_puntos(SYM,'base')
ms=cargar(SYM,'2016-06-01'); b=ms.bip1; ts=b.ts_ns
dif=[]; R2=[]; R3=[]
for o in q.itertuples():
    a=np.searchsorted(ts,o.en); z=np.searchsorted(ts,o.fin); p=b.open[a]; s=o.lado; best=p; px=None
    st=p-s*o.stop
    for j in range(a,z):
        lvl=max(st,best-o.trail) if s>0 else min(st,best+o.trail)
        if j>a and (b.open[j]-lvl)*s<=0: px=b.open[j]; break
        if (s>0 and b.low[j]<=lvl) or (s<0 and b.high[j]>=lvl): px=lvl; break
        best=max(best,b.high[j]) if s>0 else min(best,b.low[j])
    if px is None: px=b.open[z]
    g=(px-p)*s; dif.append(g-o.pnl); R2.append((g-fr)/o.stop)
    R3.append((g-fr-2*(0.25 if SYM in('NQ','ES') else 1.0 if SYM=='YM' else 0.1))/o.stop)   # un tick extra por lado
dif=np.array(dif)
print(SYM,'ops',len(q),'dif salida pts media',dif.mean(),'max abs',np.abs(dif).max(),'neto R bucle',np.mean(R2),'con 1 tick extra/lado',np.mean(R3))
x=q.R.sort_values(ascending=False); print('mediana',q.R.median(),'gana',(q.R>0).mean(),'sin 5% mejores',x.iloc[int(len(x)*.05):].mean(),'riesgo pts med',q.stop.median(),'fric R',q.costo.mean(),'entrada por hora',pd.Series(ny(q.en.to_numpy()).hour).value_counts().sort_index().to_dict())
print(q.groupby(q.fecha//10000).R.agg(['size','mean']).round(3).T.to_string())
# senal con datos truncados
mal=0; rng=np.random.default_rng(0); n=0
loc=ny(ts).tz_localize(None)
for k in rng.choice(len(q),150,replace=False):
    o=q.iloc[k]; a=np.searchsorted(ts,o.en); i0=max(0,a-40000)
    m=pd.DataFrame(dict(o=b.open[i0:a],h=b.high[i0:a],l=b.low[i0:a],c=b.close[i0:a]),index=loc[i0:a])
    f=m.resample('5min').agg({'o':'first','h':'max','l':'min','c':'last'}).dropna(); c=f.c; s=o.lado
    t=f.index[-1]; hm=t.hour*60+t.minute
    r=f[(f.index.hour*60+f.index.minute>=570)&(f.index.hour*60+f.index.minute<960)&(f.index.dayofweek<5)]
    dias=r.index.normalize(); ap=r.o.groupby(dias).first(); cl=r.c.groupby(dias).last(); hoy=t.normalize()
    prevd=[d for d in ap.index if d<hoy][-14:]
    mv=[abs(r.c[d+pd.Timedelta(minutes=hm)]/ap[d]-1) for d in prevd if d+pd.Timedelta(minutes=hm) in r.index]
    sg=np.mean(mv); pc_=cl[prevd[-1]]
    band=c.iloc[-1]>max(ap[hoy],pc_)*(1+sg) if s>0 else c.iloc[-1]<min(ap[hoy],pc_)*(1-sg)
    sma=c.rolling(16).mean(); tr=(sma.iloc[-1]-sma.iloc[-4])*s>0 and (c.iloc[-1]-sma.iloc[-1])*s>0 and (c.iloc[-1]-(f.h.iloc[-9:-1].max() if s>0 else f.l.iloc[-9:-1].min()))*s>0
    er=abs(c.iloc[-1]-c.iloc[-21])/c.diff().abs().iloc[-20:].sum()
    n+=1; mal+= not(band and tr and er>0.40)
print('senales recalculadas con datos previos',n,'no cumplen',mal)
