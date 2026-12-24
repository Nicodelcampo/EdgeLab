import numpy as np,pandas as pd
W=pd.read_pickle('W.pkl'); V=pd.read_pickle('V.pkl'); ME=np.sort(W.mes.unique()); g=lambda x:x.groupby('mes').R.sum().reindex(ME,fill_value=0); sh=lambda m:m.mean()/m.std()*12**.5; b=g(W[(W.m=='USATECHIDXUSD')&W['mod'].isin(list('TRZ'))]); b/=b.std(); v=W[(W['mod']=='V')&(W.k>=2)]
print('TRZ',round(sh(b),2))
for n,q in(('NQ',['USATECHIDXUSD']),('NQ+ES',['USATECHIDXUSD','USA500IDXUSD']),('los 4',list(W.m.unique()))):
    x=v[v.m.isin(q)]; m=g(x); m=m/m.std(); print(n,'ops/mes',round(len(x)/len(ME),1),'Sh',round(sh(m),2),'corr',round(m.corr(b),2),[(w,round(sh(b+w*m),2)) for w in(.25,.5,.75)])
o=V[(V['mod']=='V')&(V.k>=2)&V.m.isin(['NQ','ES'])]; M=np.sort(V.mes.unique()); z=o.groupby('mes').R.sum().reindex(M,fill_value=0); print('NQ+ES 2008-17 Sh',round(sh(z),2),'ops/mes',round(len(o)/len(M),1),'neto',o.R.mean().round(3)); r=pd.read_pickle('res.pkl'); print('celdas modulo x mercado x reloj',len(r))
