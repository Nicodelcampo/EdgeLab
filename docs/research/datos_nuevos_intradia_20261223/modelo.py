"""Ridge conjunto hacia adelante. Entrena solo con DESC de anios previos; lambda elegida en el ultimo anio de entrenamiento. Placebo: el objetivo corrido 20, 45 u 80 ruedas (causa rota)."""
import numpy as np,pandas as pd,sys
from edgelab import holdout
D=pd.read_pickle('rasgos.pkl'); F,Y,C,ses,H,OB=[D[k] for k in('F','Y','C','ses','H','OB')]
a=ses//10000; desc=holdout.mascara_a5_desc(ses); BL=[slice(0,7),slice(7,15),slice(15,25)]; LA=[3e2,3e3,3e4,3e5]; q=int(sys.argv[1]); O=[]; e=np.eye(F.shape[2])
for i,(m,h) in enumerate(Y):
    if i%2!=q: continue
    for b in BL:
        nh=len(range(*b.indices(len(H)))); X=F[:,b].reshape(-1,F.shape[2]).astype('float64'); cc=C[m][:,b].reshape(-1); A=np.repeat(a,nh); S=np.repeat(ses,nh); hh=np.tile(H[b],len(ses)); dd=np.repeat(desc,nh); X=X/(X[dd&(A<=2018)].std(0)+1e-6)
        for pl in(0,20,45,80):
            y=np.roll(Y[(m,h)],pl,0)[:,b].reshape(-1); ok=dd&np.isfinite(y)&np.isfinite(cc); W=np.nan_to_num(np.clip(y,-1.5,1.5)); G={}
            for an in range(2016,2027):
                k=ok&(A==an); Z=X[k]; G[an]=(Z.T@Z,Z.T@W[k])
            for te in range(2019,2027):
                g0=sum(G[x][0] for x in range(2016,te-1)); v0=sum(G[x][1] for x in range(2016,te-1)); k=ok&(A==te-1); s=[np.mean((W[k]-X[k]@np.linalg.solve(g0+l*e,v0))**2) for l in LA]; l=LA[int(np.argmin(s))]
                w=np.linalg.solve(g0+G[te-1][0]+l*e,v0+G[te-1][1]); k=ok&(A==te); O.append(pd.DataFrame(dict(m=m,h=h,pl=pl,s=S[k],hh=hh[k],p=X[k]@w,y=y[k],c=cc[k])))
pd.concat(O).to_pickle(f'pred_{q}.pkl')
