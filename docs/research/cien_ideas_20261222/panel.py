"""Todas las ideas x variante x mercado, con duracion y peor momento en contra. k=0 real; los otros k son placebo (senal corrida)."""
import sys,inspect,motor
src=inspect.getsource(motor.sim).replace('def sim','def sim2').replace('g=np.full(n,np.nan)','g=np.full((n,4),np.nan)').replace('u=np.nan; f=np.nan','u=np.nan; f=np.nan; mae=0.; kk=j').replace('o,h,l,c=A[d,k,0],A[d,k,1],A[d,k,2],A[d,k,3]; u=c','o,h,l,c=A[d,k,0],A[d,k,1],A[d,k,2],A[d,k,3]; u=c; kk=k; mae=min(mae,(L*((l if L>0 else h)-ent))/a)').replace('g[d]=L*(f-ent)/a','g[d,0]=L*(f-ent)/a; g[d,1]=kk-j+1; g[d,2]=mae; g[d,3]=j').replace('cache=True','cache=False')
exec(src,motor.__dict__)
_g={}
def sim_(*a): r=motor.sim2(*a); _g['r']=r; return r[:,0].copy()
from ideas import *; motor.sim=sim_
parte=int(sys.argv[1]); KS=[0,37,131]; out=[]; todos=sorted({m for q in IDEAS for m in q['mk']})
for m in todos[parte::2]:
    X=M(m)
    for q in IDEAS:
        if m not in q['mk']: continue
        for v,p in enumerate(q['ps']):
            o=q['fn'](X,p); sd=np.broadcast_to(np.nan_to_num(np.asarray(o['s'],float)),(X.n,))
            for k in KS:
                s,g,c=corre(X,o,k); r=_g['r'][np.isin(X.ses,s)]
                if len(s): out.append(pd.DataFrame(dict(k=np.int16(k),n=np.int16(q['n']),v=np.int8(v),m=m,ses=s,g=g.astype('f4'),c=c.astype('f4'),dur=r[:,1].astype('f4'),mae=r[:,2].astype('f4'),ent=r[:,3].astype('f4'),lado=np.roll(sd,k)[np.isin(X.ses,s)].astype('i1'))))
d=pd.concat(out); d['m']=d.m.astype('category'); d.to_pickle(f'panel_{parte}.pkl'); print(parte,len(d),(d.k==0).sum())
