import numpy as np,pandas as pd
from edgelab import costos
from edgelab.sdk import senales as S
R={}
for s in ('ES','NQ','YM','RTY'):
    M=S.cargar(s); z=M.primera(M.O,955,5); h,l=M.rango(-355,955); at=pd.Series(h-l).rolling(20,min_periods=12).mean().shift(1).to_numpy(); fr=costos.friccion_rt_puntos({'ES':'MES','NQ':'MNQ','YM':'MYM','RTY':'M2K'}[s]); L=np.where(np.isfinite(M.L),M.L,np.inf)
    for t in (.1,.2):
        a=S.ibs(M,t)['activa']
        for n,m0 in (('1805',-355),('1830',-330),('0930',570)):
            e=M.primera(M.O,m0,5); q=a&np.isfinite(e)&np.isfinite(z)&np.isfinite(at)&(at>0); mn=L[:,M.col(m0):M.col(955)].min(1); st=e-1.5*at; x=np.where(mn<=st,st,z)-e
            R.setdefault((t,n),[]).append(pd.Series(((x-fr)/at)[q],M.ses[q])); 
            if n=='1805': R.setdefault((t,n+' sin stop pb'),[]).append(pd.Series(((z-e)/e*1e4)[q],M.ses[q]))
    cal=M.ses if s=='ES' else cal
for k,v in R.items():
    d=pd.concat(v,axis=1).mean(axis=1); o=pd.concat(v)
    def f(a,b): 
        c=cal[(cal>=a)&(cal<b)]; x=d.reindex(c,fill_value=0.); oo=o[(o.index>=a)&(o.index<b)]; return f'{x.mean()/x.std()*252**.5:5.2f} ({oo.mean():+.3f}, n{len(oo)})'
    print(k,'| todo',f(0,3e7),'| <=17',f(0,20180101),'| 18-21',f(20180101,20220101),'| 22-26',f(20220101,3e7))
