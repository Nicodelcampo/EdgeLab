import pandas as pd,numpy as np
d=pd.concat([pd.read_pickle(f'pred_{q}.pkl') for q in(0,1)])
def tt(v): return v.mean()/v.std()*len(v)**.5 if len(v)>20 else np.nan
for pl,g in d.groupby('pl'):
    print('REAL' if pl==0 else f'placebo {pl}','corr',{h:round(np.corrcoef(q.p,q.y)[0,1],4) for h,q in g.groupby('h')})
    for h,q in g.groupby('h'):
        for u in(0,.5,1,1.5):
            z=q[q.p.abs()>np.maximum(u*q.c,1e-9)]; b=np.sign(z.p)*z.y; n=(b-z.c).groupby(z.s).sum()
            print(f' h{h} pred>{u}c ops {len(z)} bruto {b.mean():+.4f} costo {z.c.mean():.4f} neto {(b-z.c).mean():+.4f} t bruto {tt(b.groupby(z.s).sum()):+.1f} t neto {tt(n):+.1f}')
g=d[d.pl==0]; r=[]
for (m,h),q in g.groupby(['m','h']):
    z=q[q.p.abs()>q.c]; b=np.sign(z.p)*z.y; r.append((m,h,np.corrcoef(q.p,q.y)[0,1],len(z),b.mean(),z.c.mean(),tt((b-z.c).groupby(z.s).sum())))
print(pd.DataFrame(r,columns='m h corr ops bruto costo t'.split()).sort_values('t',ascending=False).round(3).to_string(index=False))
print({int(k):round(np.corrcoef(q.p,q.y)[0,1],3) for k,q in g.groupby('hh')})
