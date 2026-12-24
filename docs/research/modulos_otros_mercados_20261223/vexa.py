import numpy as np,pandas as pd
v=pd.read_parquet('E:/EdgeLab-fabrica/data/m1nt8/cboe_volatility_daily.parquet',columns=['vix_close']); v=v[v.index<'2026-10-01'].vix_close.dropna(); dp=v.pct_change().rolling(250,min_periods=60).rank(pct=True); vi=pd.to_datetime(v.index).strftime('%Y%m%d').astype(int).values; rg=np.random.default_rng(1); NP=200; sh=[(int(rg.integers(20,400))*int(rg.choice([-1,1]))) for _ in range(NP)]
def carga(o,c,per):
    x=pd.read_pickle(o); x=x[(x['min']>=571)&(x['min']<960)].copy(); c=pd.read_pickle(c); f=c.index.values; x['R']=(x.pb-x.spr)/x.ri; x['Rb']=x.pb/x.ri; x=x[np.isfinite(x.R)]; x['mes']=x.fecha//100; j=np.searchsorted(vi,f)-1; b=np.nan_to_num(np.where(j>=0,dp.values[np.maximum(j,0)],np.nan),nan=1)<.6; a=np.nan_to_num(c.pt.values)>.5; n=np.nan_to_num(c.noche.values); i=np.minimum(np.searchsorted(f,x.fecha.values),len(f)-1); s=x.side.values; q=lambda i:a[i].astype(int)+b[i]+(s*n[i]>.1); x['k']=q(i); x['a'],x['b'],x['n']=a[i],b[i],s*n[i]>.1; x['nz']=s*n[i]
    return pd.concat([x,pd.DataFrame(np.stack([q((i+k)%len(f))>=2 for k in sh],1),index=x.index,columns=[f'p{z}' for z in range(NP)])],axis=1)
V=pd.concat([carga(f'viejo_{m}_NY.pkl',f'vctx_{m}_NY.pkl',0) for m in('NQ','ES','YM')],ignore_index=True); W=pd.concat([carga(f'ops_{m}_NY.pkl',f'ctx_{m}_NY.pkl',1) for m in('USATECHIDXUSD','USA500IDXUSD','USA30IDXUSD','USSC2000IDXUSD')],ignore_index=True); V.to_pickle('V.pkl'); W.to_pickle('W.pkl')
def L(nm,x):
    ME=np.sort(x.mes.unique()); r=x.Rb-x.groupby(['m','mod']).Rb.transform('mean'); w=lambda k:r[k].mean()-r[~k].mean(); d=w(x.k>=2); pl=np.array([w(x[f'p{z}']) for z in range(NP)]); si=x[x.k>=2]; g=lambda c:si.groupby('mes')[c].sum().reindex(ME,fill_value=0); T=lambda m:m.mean()/m.std()*len(m)**.5; print(f'{nm:10s} ops/mes {len(si)/len(ME):5.1f} bruto con {si.Rb.mean():+.3f} (t {T(g("Rb")):.1f}) sin {x[x.k<2].Rb.mean():+.3f} dif {d:+.3f} p {np.mean(pl>=d):.3f} neto con {si.R.mean():+.3f} (t {T(g("R")):.1f}) costo {(si.spr/si.ri).mean():.3f}')
for nm,D in(('2008-2017',V),('2017-2026',W)):
    print('==',nm); L('TODO',D); L('sin T,R,Z',D[~D['mod'].isin(list('TRZ'))])
    for q,x in D.groupby('mod'): L(q,x)
    for m,x in D.groupby('m'): L(m,x)
    print('por contexto',{c:(round(D.Rb[D[c]].mean(),3),round(D.Rb[~D[c]].mean(),3)) for c in'abn'},'cantidad',D.groupby('k').Rb.mean().round(3).to_dict()); print('noche a favor en tramos (bruto R)',D.groupby(pd.cut(D.nz,[-9,-.8,-.5,-.3,-.1,.1,.3,.5,.8,9])).Rb.agg(['mean','size']).round(3).T.to_string())
