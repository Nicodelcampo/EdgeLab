"""Cartera voraz de casillas poco parecidas elegidas en el entrenamiento; mide en los anios que no eligieron."""
import pickle,sys; from fab import *
rot=int(sys.argv[1]); c=sum((pickle.load(open(f'cand_{rot}_{p}.pkl','rb'))[0] for p in(0,1)),[]); sh=lambda x:x.mean()/x.std()*252**.5 if x.std()>0 else 0; des=D['ES']['desc']; RES={}
from functools import lru_cache
MZ=lru_cache(300)(lambda u,w:matriz(u,w,rot))
def pnl(q): u,s,w,e,k,l,t,n=q; g,co,m=MZ(u,int(w)); return (l*g[:,int(k)]-co[:,int(k)])*V[int(e)]
for s,(tr,te) in SP.items():
    L=sorted([q for q in c if q[1]==s],key=lambda q:-q[6]); r0=des&tr; r1=des&te
    tt=np.array([q[6] for q in L]); eleg=[]; P=[]; vis={}
    top=L[:900]; top.sort(key=lambda q:(q[0],q[2])); X={id(q):pnl(q) for q in top}; top.sort(key=lambda q:-q[6])
    tes=[(lambda x:x.mean()/x.std()*len(x)**.5 if len(x)>8 and x.std()>0 else np.nan)(X[id(q)][r1&(X[id(q)]!=0)]) for q in top]
    for q in top:
        x=X[id(q)]; z=x/x[r0].std()
        if P and np.max(np.abs(np.corrcoef(np.vstack([z[r0]]+[p[r0] for p in P]))[0,1:]))>.3: continue
        if vis.get(q[0],0)>=6: continue
        vis[q[0]]=vis.get(q[0],0)+1; P.append(z); eleg.append(q)
        if len(P)==100: break
    RES[s]=(eleg,np.array(P)); f=lambda k:sum(P[:k]); print(f"rot {rot:4d} {s:14s} candidatas t>2,2 {len(L):6d} mejor t {tt[0]:.1f} | t medio en test de las 900: {np.nanmean(tes):+.2f}, positivas {np.nanmean(np.array(tes)>0):.2f} | Sharpe test cartera de "+' '.join(f"{k}: {sh(f(k)[r1]):+.2f}" for k in(5,10,20,50,100) if k<=len(P)),flush=True)
pickle.dump(RES,open(f'eleg_{rot}.pkl','wb'))
