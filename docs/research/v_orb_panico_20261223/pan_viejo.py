"""PANICO en datos que nadie habia mirado: SPY, DIA y QQQ diarios, 1993-2005, solo meses DESC. Solo existe una de las cinco razones de miedo (VIX 10 % sobre su media de 10).
Prediccion escrita antes de mirar: con caida>=3 y miedo, comprar al cierre y vender al cierre siguiente gana mas que caida>=3 sin miedo y que cualquier dia."""
import json,glob,io,sys; import numpy as np,pandas as pd; from edgelab import holdout
D="datos/"; A={'SPY':'mcp-4524bfc8-6038-471b-9ff7-cb53c298cbd2-get_time_series-kxnckyjcxhfn.txt','DIA':'mcp-4524bfc8-6038-471b-9ff7-cb53c298cbd2-get_time_series-agctxinokuwr.txt','QQQ':'toolu_01XQaAYugQhCwuCSDFh7AjUD.txt'}
V=pd.read_parquet('E:/DatosNuevos_EdgeLab/cboe_vol_surface/vol_surface_daily_pre20261001.parquet').VIX.dropna(); tt=lambda v:v.mean()/v.std()*len(v)**.5 if len(v)>8 else np.nan; R=[]
def lee(k):
    d=pd.read_csv(io.StringIO(json.load(open(D+A[k]))['result']),sep=';',parse_dates=['datetime']).set_index('datetime').sort_index(); return d[d.index<'2006-01-01']
for k in A:
    d=lee(k); o,h,l,c=d.open,d.high,d.low,d.close; rg=pd.concat([h,c.shift()],axis=1).max(axis=1)-pd.concat([l,c.shift()],axis=1).min(axis=1); a=rg.shift().rolling(20).mean(); r=c.diff()/a; p=r.cumsum(); up=r.clip(lower=0).ewm(alpha=.5).mean(); dn=(-r).clip(lower=0).ewm(alpha=.5).mean(); m7=p<=p.rolling(7).min(); w=d.index.dayofweek
    z=pd.DataFrame(dict(ibs=(c-l)/(h-l)<.15,r1=r<-.7,r3=r.rolling(3).sum()<-1.2,rsi=100*up/(up+dn)<15,m7=m7,m7t=m7&(r.rolling(200).sum()>0),d10=p-p.rolling(10).mean()<-1.5,ancha=(rg/a>1.5)&(r<0),martes=(w==0)&(r<-.2),neg3=(r<0).rolling(3).sum()==3)); ca=z.sum(axis=1)
    v=(V/V.rolling(10).mean()).reindex(d.index); mi=v>1.1; f=pd.Series((c.shift(-1)-c)/rg.rolling(20).mean(),d.index); f2=pd.Series((c.shift(-1)-o.shift(-1))/rg.rolling(20).mean(),d.index); nx=pd.Series(d.index,d.index).shift(-1)
    ok=nx.notna()&f.notna()&v.notna(); ok[ok]=holdout.mascara_a5_desc(nx[ok].dt.strftime('%Y%m%d').astype(int).to_numpy()); R.append(pd.DataFrame(dict(k=k,ca=ca,mi=mi,f=f,f2=f2,v=v))[ok])
R=pd.concat(R); 
for nom,q in {'todos los dias':R.ca>=0,'caida>=3 y miedo':(R.ca>=3)&R.mi,'caida>=3 sin miedo':(R.ca>=3)&~R.mi,'miedo sin caida':(R.ca<3)&R.mi,'caida>=4 y miedo':(R.ca>=4)&R.mi,'caida>=3 y miedo mayor (1,2)':(R.ca>=3)&(R.v>1.2)}.items():
    x=R[q]; g=x.f.groupby(x.index).mean(); e=x.f2.groupby(x.index).mean(); print(f'{nom:30s} dias {len(g):4d}  cierre a cierre {g.mean():+.3f} ATR t {tt(g):+.2f}  solo dia {e.mean():+.3f} t {tt(e):+.2f} |',{k:round(float(v),3) for k,v in x.groupby('k').f.mean().items()},'| 93-99 %.3f 00-05 %.3f'%(g[g.index<'2000'].mean(),g[g.index>='2000'].mean()))
