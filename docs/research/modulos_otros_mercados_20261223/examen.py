"""Examen independiente, fijado antes de mirar: mercados que no son indices ni oro, reloj NY, entradas 09:30-16:00, contexto 2 de 3 congelado, 8 modulos juntos.
Pasa si con-sin supera al contexto de otra fecha (p<0,05) en el conjunto. Que pague: neto por mes t>2."""
import glob,numpy as np,pandas as pd
MS='LIGHTCMDUSD XAGUSD EURUSD USDJPY COPPERCMDUSD USTBONDTRUSD GBPUSD AUDUSD USDCAD'.split(); PISO=dict(EURUSD=.5,GBPUSD=.6,USDJPY=.6,AUDUSD=.8,USDCAD=.7)
v=pd.read_parquet('E:/EdgeLab-fabrica/data/m1nt8/cboe_volatility_daily.parquet',columns=['vix_close']); v=v[v.index<'2026-10-01'].vix_close.dropna(); dp=v.pct_change().rolling(250,min_periods=60).rank(pct=True); vi=pd.to_datetime(v.index).strftime('%Y%m%d').astype(int).values; rg=np.random.default_rng(1); O=[]; NP=200
sh=[(int(rg.integers(20,400))*int(rg.choice([-1,1]))) for _ in range(NP)]
for m in MS:
    x=pd.read_pickle(f'ops_{m}_NY.pkl'); x=x[(x['min']>=570)&(x['min']<960)].copy(); c=pd.read_pickle(f'ctx_{m}_NY.pkl'); f=c.index.values; x['cost']=np.maximum(x.spr,PISO.get(m,0)); x['R']=(x.pb-x.cost)/x.ri; x['Rb']=x.pb/x.ri; x=x[np.isfinite(x.R)]; x['mes']=x.fecha//100
    j=np.searchsorted(vi,f)-1; b=np.nan_to_num(np.where(j>=0,dp.values[np.maximum(j,0)],np.nan),nan=1)<.6; a=np.nan_to_num(c.pt.values)>.5; n=np.nan_to_num(c.noche.values); i=np.minimum(np.searchsorted(f,x.fecha.values),len(f)-1); s=x.side.values; q=lambda i:a[i].astype(int)+b[i]+(s*n[i]>.1); x['k']=q(i); x['n']=s*n[i]>.1
    x[[f'p{z}' for z in range(NP)]]=np.stack([q((i+k)%len(f))>=2 for k in sh],1); O.append(x)
D=pd.concat(O); D.to_pickle('examen.pkl'); ME=np.sort(D.mes.unique()); mm=lambda x,c='R':x.groupby('mes')[c].sum().reindex(ME,fill_value=0); T=lambda m:m.mean()/m.std()*len(m)**.5
def L(nm,x):
    g=x.groupby(['m','mod']).Rb.transform('mean'); r=x.Rb-g; w=lambda k:r[k].mean()-r[~k].mean(); d=w(x.k>=2); pl=np.array([w(x[f'p{z}']) for z in range(NP)]); si=x[x.k>=2]; m=mm(si); print(f'{nm:13s} ops/mes {len(si)/len(ME):5.1f} bruto con {si.Rb.mean():+.3f} sin {x[x.k<2].Rb.mean():+.3f} dif {d:+.3f} p {np.mean(pl>=d):.3f} | costo {(si.cost/si.ri).mean():.3f} neto {si.R.mean():+.3f} t {T(m):5.1f} ({T(m[m.index<202101]):4.1f}/{T(m[m.index>=202101]):4.1f}) Sh {m.mean()/m.std()*12**.5:5.2f}')
L('TODO',D); L('materias',D[D.m.isin(['LIGHTCMDUSD','XAGUSD','COPPERCMDUSD','GASCMDUSD'])]); L('monedas',D[D.m.isin(['EURUSD','GBPUSD','USDJPY','AUDUSD','USDCAD'])])
print('noche a favor sola',D.Rb[D.n].mean().round(3),D.Rb[~D.n].mean().round(3))
for m,x in D.groupby('m'): L(m,x)
for q,x in D.groupby('mod'): L(q,x)
