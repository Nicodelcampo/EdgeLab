import pandas as pd,numpy as np
s=pd.read_pickle('spread.pkl'); ts,sp=s.t.values,s.s.values.astype(float); W={}
def bol(d,n):
    d=d.copy(); e,x=d.entry_time_utc.values.astype('int64'),d.exit_time_utc.values.astype('int64'); t=np.where(d.side>0,e,x); i=np.minimum(np.searchsorted(ts,t),len(ts)-1); d['spr']=sp[i]/d.entry_price*1e4; d['bruto']=d.pnl_pts/d.entry_price*1e4; d['min']=e//(60*10**9); return d
def r(d,c): m=(d.bruto-c).groupby(d.fecha//100).sum().reindex(ME,fill_value=0); return f'neto {(d.bruto-c).mean():6.2f} pb  Sh {m.mean()/m.std()*12**.5:5.2f} t {m.mean()/m.std()*len(m)**.5:4.1f}'
A={(q,k):bol(pd.read_pickle(f'{q}_{k}.pkl'),q) for q in('CFD','NQ') for k in'TRZ'}; ME=np.array(sorted(set(np.concatenate([a.fecha.values//100 for a in A.values()]))))
for k in'TRZ':
    c,n=A['CFD',k],A['NQ',k]; print(f'\n== {k}: CFD {len(c)} ops, NQ {len(n)} | meses {len(ME)}')
    j=n[['fecha','side','min','bruto']].merge(c[['fecha','side','min','bruto']],on=['fecha','side'],suffixes=('_n','_c')); j=j[(j.min_n-j.min_c).abs()<=15].drop_duplicates(['fecha','side','min_n']); print(f'coincide mismo dia, lado y hora +-15 min: {len(j)/len(n):.2f} de NQ; corr resultado {j.bruto_n.corr(j.bruto_c):.2f}; dias en comun {len(set(n.fecha)&set(c.fecha))/len(set(n.fecha)):.2f}')
    print('NQ  bruto',round(n.bruto.mean(),2),'|',r(n,1.13/n.entry_price*1e4)); print('CFD bruto',round(c.bruto.mean(),2),'| spread real',round(c.spr.median(),2),r(c,c.spr),'| fijo FTMO 1,75',r(c,1.75))
    so=c.merge(n[['fecha','side']].drop_duplicates(),on=['fecha','side'],how='left',indicator=True); so=so[so._merge=='left_only']; print('CFD que NQ no hizo:',len(so),'bruto',round(so.bruto.mean(),2)); print('por anio CFD neto',(c.bruto-c.spr).groupby(c.fecha//10000).mean().round(1).to_dict())
for q in('CFD','NQ'):
    z=[]
    for k in'TRZ': d=A[q,k]; y=(d.bruto-(d.spr if q=='CFD' else 1.13/d.entry_price*1e4)).groupby(d.fecha).sum(); z.append(y/y.std())
    y=pd.concat(z,axis=1).fillna(0).sum(axis=1); m=y.groupby(y.index//100).sum().reindex(ME,fill_value=0); print(q,'TRZ juntos Sharpe mensual',round(m.mean()/m.std()*12**.5,2),'dias/mes',round(len(y)/len(ME),1))
