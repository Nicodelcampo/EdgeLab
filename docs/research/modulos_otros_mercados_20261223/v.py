import numpy as np,pandas as pd
V=pd.read_pickle('V.pkl'); W=pd.read_pickle('W.pkl'); nm=dict(USATECHIDXUSD='NQ',USA500IDXUSD='ES',USA30IDXUSD='YM',USSC2000IDXUSD='RTY'); W['m']=W.m.map(nm); D=pd.concat([V,W],ignore_index=True); T=lambda m:m.mean()/m.std()*len(m)**.5; sh=lambda m:m.mean()/m.std()*12**.5; P=[c for c in V.columns if c[0]=='p' and c[1:].isdigit()]
b=W[(W.m=='NQ')&W['mod'].isin(list('TRZ'))].groupby('mes').R.sum()
def f(n,x):
    ME=np.sort(D.mes[(D.fecha>=x.fecha.min())&(D.fecha<=x.fecha.max())].unique()); m=x.groupby('mes').R.sum().reindex(ME,fill_value=0); c=pd.concat([m,b],axis=1).dropna().corr().iloc[0,1]; print(f'{n:28s} n {len(x):5d} ops/mes {len(x)/len(ME):4.1f} bruto {x.Rb.mean():+.3f} neto {x.R.mean():+.3f} t {T(m):5.2f} Sh {sh(m):5.2f} corr TRZ {c:+.2f}'); return m
X=D[D['mod']=='V']; print('largas',(X.side>0).mean().round(2),'riesgo pb',X.ri.median().round(1),'dur min',X.dur.median(),'hora mediana',X['min'].median()); S=X[X.k>=2]
f('V todo',X); m=f('V contexto',S); f('V sin contexto',X[X.k<2])
for e,q in(('2008-17',S[S.fecha<20170601]),('2017-26',S[S.fecha>=20170601])):
    f(e,q)
    for k in('NQ','ES','YM','RTY'):
        if (q.m==k).any(): f(f'  {e} {k}',q[q.m==k])
    pl=X[(X.fecha<20170601)==(e=='2008-17')]; o=[sh(pl[pl[p]].groupby('mes').R.sum()) for p in P]; print('   placebo Sh',np.mean(o).round(2),'p95',np.quantile(o,.95).round(2),'max',np.max(o).round(2)); ex=(q.ex if 'ex' in q else (q.pb-q.azar)/q.ri); print('   sobre el azar (misma hora, lado y duracion)',ex.mean().round(3),'t',round(T(ex.groupby(q.mes).sum()),2))
print('por ano neto R',S.groupby(S.fecha//10000).R.sum().round(1).to_dict())
for c,l in(('n','noche a favor'),('a','ayer ida y vuelta'),('b','VIX sin salto')): print(l,[(e,round(x.R[x[c]].mean(),3),round(x.R[~x[c]].mean(),3)) for e,x in(('08-17',X[X.fecha<20170601]),('17-26',X[X.fecha>=20170601]))])
E0={'NQ':(20,.5+.26),'ES':(50,.25+.055),'YM':(5,1+.5),'RTY':(50,.1+.05)}
for k in(1,1.5,2,3): print('costo x',k,'neto',round((S.Rb-k*S.spr/S.ri).mean(),3),'t',round(T((S.Rb-k*S.spr/S.ri).groupby(S.mes).sum()),2))
