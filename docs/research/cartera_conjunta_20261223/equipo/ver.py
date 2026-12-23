import pandas as pd,numpy as np
d=pd.concat([pd.read_pickle(f'patas_{p}.pkl') for p in(0,1)]); d['y']=d.g-d.c; d=d[np.isfinite(d.y)]; d.to_pickle('patas.pkl'); tt=lambda x:x.mean()/x.std()*len(x)**.5 if len(x)>9 else np.nan; R=[]
for r,q in d.groupby('regla'):
    D=q.groupby('ses').y.sum(); a=D.index//10000; nm=129*(1 if D.index.min()<20120000 else .58); R.append((r,q.m.nunique(),len(q),q.ses.nunique()/nm,q.g.mean(),q.c.mean(),q.y.mean(),tt(D),tt(D[a<=2017]),tt(D[a>=2018]),tt(D[a>=2022])))
print(pd.DataFrame(R,columns='regla mk ops dias_mes bruto costo neto t t_a2017 t_2018 t_2022'.split()).sort_values('t_2018',ascending=False).round(3).to_string(index=False)); print(len(d))
