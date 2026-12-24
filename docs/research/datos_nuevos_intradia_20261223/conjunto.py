"""Cartera de ideas nuevas elegida solo con anios previos y operada el anio siguiente (2019-2026, DESC). Mismo procedimiento sobre 16 placebos corridos."""
import pandas as pd,numpy as np
A={}
for q in(0,1): A.update(pd.read_pickle(f'acu_{q}.pkl'))
K=[k for k,v in A.items() if v[0] is not None and len(v[0][0])>=80]; ses=np.unique(np.concatenate([A[k][0][0] for k in K])); an=ses//10000; print('celdas',len(K),'ruedas',len(ses))
def mat(r,fc):
    M=np.zeros((len(ses),len(K)),'float32')
    for j,k in enumerate(K):
        v=A[k][r]
        if v is None or not len(v[0]): continue
        p=np.searchsorted(ses,v[0]); ok=(p<len(ses)); p=p[ok]; ok2=ses[p]==np.asarray(v[0])[ok]; np.add.at(M[:,j],p[ok2],(np.asarray(v[1])-fc*np.asarray(v[2]))[ok][ok2])
    return M
def sh(x): return x.mean()/x.std()*252**.5 if x.std()>0 else 0.
def wf(M,u,mx):
    o=np.zeros(len(ses)); n=[]
    for y in range(2019,2027):
        a=an<y; b=an==y; m=M[a].mean(0); s=M[a].std(0)+1e-9; t=m/s*a.sum()**.5; c=np.argsort(-t)[:mx]; c=c[t[c]>u]; n.append(len(c))
        if len(c): o[b]=(M[b][:,c]/s[c]).mean(1)
    return o[an>=2019],n
R={}
for fc in(1.,.5,0.):
    MM=[mat(r,fc) for r in range(17)]
    for u,mx in((1.,400),(1.5,100),(2.,40),(0.,15)):
        o,n=wf(MM[0],u,mx); p=np.array([sh(wf(m,u,mx)[0]) for m in MM[1:]]); y=an[an>=2019]; R[(fc,u,mx)]=o
        print(f'costo x{fc} t>{u} max {mx}: Sharpe {sh(o):+.2f} | placebo {p.mean():+.2f} max {p.max():+.2f} | elegidas {n} | por anio',[round(sh(o[y==a]),1) for a in range(2019,2027)],flush=True)
pd.to_pickle((ses[an>=2019],R),'conjunto.pkl')
