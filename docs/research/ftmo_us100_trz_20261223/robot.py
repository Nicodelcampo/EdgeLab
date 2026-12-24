"""US100: version de fabrica y version del robot MT5 (R y Z con stop k*ATR20 de sesion, Z eficiencia 40, T stop 1,0 x rango y breakeven 1,5R). Sale una fila por operacion con riesgo inicial."""
import numpy as np,pandas as pd,pyarrow.parquet as pq,pickle
from edgelab.holdout import mascara_a5_desc
from edgelab.research.fundedsyncstack import build_multi_series,correr_modulo,load_m1_data
T0=pd.Timestamp('2017-01-01',tz='UTC').value; T1=pd.Timestamp('2026-09-30 22:00',tz='UTC').value
d=pq.read_table('E:/dukascopy_parquet_dev/USATECHIDXUSD/USATECHIDXUSD_m1_jforex.parquet',columns=['time_utc_ns','bid_open','bid_high','bid_low','bid_close','ask_open','bid_vol'],filters=[('time_utc_ns','>=',T0),('time_utc_ns','<',T1)]).to_pandas().sort_values('time_utc_ns').drop_duplicates('time_utc_ns')
ts=d.time_utc_ns.values; o,h,l,c=(d['bid_'+x].values for x in('open','high','low','close')); sp=(d.ask_open-d.bid_open).values; ny=pd.to_datetime(ts,utc=True).tz_convert('America/New_York'); fe=(ny+pd.Timedelta('6h')).strftime('%Y%m%d').astype(int).values; mi=ny.hour.values*60+ny.minute.values
g=pd.DataFrame(dict(f=fe,h=h,l=l,c=c)).groupby('f').agg(h=('h','max'),l=('l','min'),c=('c','last'),n=('c','size')); g=g[g.n>300]; pc=g.c.shift(); tr=np.maximum(g.h,pc)-np.minimum(g.l,pc); atr=tr.rolling(20).mean().shift()
k=(mi>=570)&(mi<585); orb=pd.DataFrame(dict(f=fe[k],h=h[k],l=l[k])).groupby('f').agg(h=('h','max'),l=('l','min')); orb=orb.h-orb.l
raw=pd.DataFrame(dict(ts_ns=ts,open=o,high=h,low=l,close=c,volume=d.bid_vol.values)); ms=build_multi_series(load_m1_data(raw,tz_input='UTC',allow_sellado=False),tz_input='UTC',allow_sellado=False); del raw,d
def ops(x,mult=None,sk=None):
    e=pd.to_datetime(x.entry_time_utc,unit='ns',utc=True).dt.tz_convert('America/New_York'); x=x.assign(fecha=(e+pd.Timedelta('6h')).dt.strftime('%Y%m%d').astype(int)); x=x[(x.fecha>=20180101)&(x.fecha<20261001)]; x=x[np.asarray(mascara_a5_desc(x.fecha.values))]; R=[]
    for r in x.itertuples():
        i=np.searchsorted(ts,r.entry_time_utc-60*10**9); j=np.searchsorted(ts,r.exit_time_utc); j=max(j,i+1); s=r.side; px=r.entry_price; q=r.exit_price; A=atr.get(r.fecha,np.nan); w='orig'
        # la barra de entrada queda incluida: prudente
        ad=px-l[i:j] if s>0 else h[i:j]-px
        if mult: ri=float(np.clip(orb.get(r.fecha,np.nan)*mult,2,100))
        else: ri=(sk or .5)*A
        if sk:
            z=np.flatnonzero(ad>=ri)
            if len(z): b=i+z[0]; q=px-s*max(ri,s*(px-o[b]) if z[0] else ri); w='stop'; ad=ad[:z[0]+1]
        spr=max(sp[min(i if s>0 else j,len(sp)-1)],1.75e-4*px*0) ; R.append((r.fecha,s,r.entry_time_utc,px,s*(q-px),ri,max(ad.max(),-s*(q-px),0),spr,A,w))
    return pd.DataFrame(R,columns='fecha side t px pts riesgo mae spr atr fin'.split())
V={}; t=correr_modulo('T',ms); V['T fabrica 1,25']=ops(t,1.25); t=correr_modulo('T',ms,stop_orb_multiplier=1.0); V['T robot 1,0']=ops(t,1.0); t=correr_modulo('T',ms,stop_orb_multiplier=1.0,escala_precio_ref=20000.); V['T 1,0 tope escalado']=ops(t,1.0)
r=correr_modulo('R',ms); z=correr_modulo('Z',ms); z4=correr_modulo('Z',ms,min_efficiency_pct=40.)
for s in(None,.25,.35,.5,.75,1.): V[f'R stop {s}']=ops(r,None,s); V[f'Z45 stop {s}']=ops(z,None,s); V[f'Z40 stop {s}']=ops(z4,None,s)
pickle.dump(V,open('robot.pkl','wb')); ME=sorted({f//100 for v in V.values() for f in v.fecha})
for n,v in V.items():
    b=v.pts-np.maximum(v.spr,1.75e-4*v.px); bp=b/v.px*1e4; R=b/v.riesgo; f=lambda x:x.groupby(v.fecha//100).sum().reindex(ME,fill_value=0); q=lambda m:m.mean()/m.std()*12**.5; m=f(R); rec=m[m.index>=202200]
    print(f'{n:22s} ops/mes {len(v)/len(ME):5.1f} neto pb {bp.mean():6.1f} Sh pb {q(f(bp)):.2f} | R {R.mean():.3f} Sh R {q(m):.2f} 2022+ {q(rec):.2f} | stop {(v.fin=="stop").mean():.2f} riesgo pb {(v.riesgo/v.px*1e4).median():.0f} peor pb {bp.min():.0f} MAE max pb {(v.mae/v.px*1e4).max():.0f}')
