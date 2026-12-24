"""Canasta de rupturas: por mercado, la mejor regla RUPT segun los anios A; se suman las que pasan un piso; se mide en B."""
import sys; sys.path[:0]=['../cobro_rapido','E:/EdgeLab-sistema/tools']
import numpy as np,pandas as pd,glob,os
from molde import resumen
MK=[os.path.basename(f)[:-4] for f in glob.glob('capas/*.npz')]; H={}
for m in MK:
    z=np.load(f'capas/{m}.npz'); k=np.array([n.startswith('RUPT') for n in z['N']]); op=z['F'][:,k]>0; H[m]=(z['ses'],z['N'][k],np.where(op,np.nan_to_num(z['G'][:,k])-z['F'][:,k],0).astype('float32'),op,z['G'][:,k],z['F'][:,k])
sh=lambda x:x.mean()/x.std()*252**.5
def arma(ma,mb,piso,rng=None,por='neto'):
    X={}
    for m,(s,N,n,op,G,F) in H.items():
        a=ma(s//10000)&(s>=20160101); b=mb(s//10000)&(s>=20160101)
        if a.sum()<250 or b.sum()<150: continue
        y=n[a]; viva=(op[a].mean(0)>.3)&(op[b].mean(0)>.3); t=np.where(viva,y.mean(0)/np.maximum(y.std(0),1e-9)*a.sum()**.5,-9)
        if rng is not None: 
            j=int(rng.choice(np.where(viva)[0])); 
        else:
            j=int(np.argmax(t)); 
            if t[j]<piso: continue
        X[m]=(N[j],pd.Series(n[b,j]/y[:,j].std(),s[b]),op[b,j].mean(),pd.Series(n[a,j]/y[:,j].std(),s[a]))
    return X
C={'<=2020 -> 2021+':(lambda y:y<=2020,lambda y:y>=2021),'par -> impar':(lambda y:y%2==0,lambda y:y%2==1),'impar -> par':(lambda y:y%2==1,lambda y:y%2==0)}
for c,(ma,mb) in C.items():
    for p in(.5,1.,1.5):
        X=arma(ma,mb,p); 
        if not X: continue
        B=pd.DataFrame({m:x[1] for m,x in X.items()}).fillna(0); A=pd.DataFrame({m:x[3] for m,x in X.items()}).fillna(0); q=B.sum(axis=1); r=np.random.default_rng(0)
        z=[sh(pd.DataFrame({m:x[1] for m,x in arma(ma,mb,0,r).items()}).fillna(0).sum(axis=1)) for _ in range(20)]
        print(f"{c} piso t {p}: {len(X)} mercados, ops/mes {sum(x[2] for x in X.values())*21:.0f}, Sharpe eleccion {sh(A.sum(axis=1)):.2f} -> medicion {sh(q):.2f}; mercados + en medicion {(B.mean()>0).mean():.2f}; reglas al azar {np.mean(z):.2f} (max {np.max(z):.2f})")
    print('   ',{m:x[0] for m,x in arma(ma,mb,1.).items()})
# bruto por mercado y hora: el mapa de la capa 2
print('\nmapa bruto medio de rupturas (todas las variantes) por mercado y hora')
R=[]
for m,(s,N,n,op,G,F) in H.items():
    d=pd.DataFrame(dict(h=[x.split('|')[1] for x in N],b=[np.nan_to_num(G[op[:,j],j]).mean() for j in range(len(N))],c=[F[op[:,j],j].mean() for j in range(len(N))])); g=d.groupby('h').b.mean(); g['costo']=d.c.mean(); R.append(g.rename(m))
print(pd.DataFrame(R).round(3).to_string())
