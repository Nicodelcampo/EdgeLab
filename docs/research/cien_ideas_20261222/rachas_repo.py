"""Las 1.470 estrategias guardadas del repo: lo que gana, sigue ganando? Solo dias DESC."""
import numpy as np,pandas as pd; from edgelab import holdout
d=pd.read_pickle('../matriz/ops_repo.pkl'); d=d[holdout.mascara_a5_desc(d.fecha.to_numpy())]; d=d.groupby(['est','camp','fecha']).x.sum().reset_index().sort_values(['est','fecha'],kind='stable')
g=d.groupby('est').x; d['sd']=g.transform(lambda s:s.shift(1).expanding(40).std()); d=d[d.sd>0]; d['z']=(d.x/d.sd).clip(-5,5); g=d.groupby('est').z; tt=lambda x:x.mean()/x.std()*len(x)**.5
rng=np.random.default_rng(0)
for w in(5,20,60,250):
    d['p']=g.transform(lambda s:s.shift(1).rolling(w).mean()); d['mu']=g.transform(lambda s:s.shift(1).expanding(40).mean()); q=d.dropna(subset=['p','mu']); q=q.assign(rel=q.p-q.mu)
    o=[]
    for nom,c in(('racha',q.p),('racha menos su propia media pasada',q.rel)):
        r=q.assign(c=c).groupby('fecha').c.rank(pct=True); n=q.groupby('fecha').z.transform('size')>=20; a=q[n&(r>.8)].groupby('camp').z.mean(); A=q[n&(r>.8)].groupby('fecha').z.mean(); B=q[n&(r<=.2)].groupby('fecha').z.mean(); D=(A-B).dropna(); o.append(f'{nom}: mejores {A.mean():+.3f} peores {B.mean():+.3f} dif {D.mean():+.3f} t {tt(D):+.2f} (2021+ {D[D.index>=20210101].mean():+.3f})')
    print(w,'dias |',' | '.join(o))
print(d.est.nunique(),len(d))
