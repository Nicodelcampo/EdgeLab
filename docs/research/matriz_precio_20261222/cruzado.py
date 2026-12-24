"""Tanda 3: fuerza relativa intradia dentro de cada clase. Puntaje = movimiento propio en ATR desde un ancla, menos el de la clase; +1 al mas fuerte, -1 al mas debil. Los dos lados. Control: puntaje de otro dia."""
import numpy as np,pandas as pd,time
from base import ff,hh,MIC
from clases import CLS
from edgelab import holdout,costos
from vivo import bas
G={k:CLS[k] for k in('idx_us','idx_ext','metales','fx_usd','fx_todo','fut_todo')}; G['nq_es']=['NQ','ES']; G['rty_es']=['RTY','ES']; G['oro_plata']=['GC','SI']; G['zn_zb']=['ZN','ZB']; G['idx_mundo']=CLS['idx_us']+CLS['idx_ext']; G['6e_6b']=['6E','6B']
sgn={'D_USDCHF':-1,'D_USDCAD':-1,'D_EURJPY':1}; R=[]; rolls=[0,37,211,611]
def costo(m,e,A,a):
    if m[0]=='D': return (1.25*pd.DataFrame(A[:,:,4]).rolling(20,min_periods=5).median().shift(1).to_numpy()[:,e]+.00006*A[:,e,3])/a
    return min(costos.friccion_rt_puntos(x,'base') for x in {m})/a
for g,ms in G.items():
    ses=sorted(set.intersection(*[set(bas(m)[0].tolist()) for m in ms])); ses=np.array([s for s in ses if s>=20080101]); 
    P=[]
    for m in ms:
        s,A,C,a,O=bas(m); j=np.searchsorted(s,ses); P.append((A[j],C[j],a[j],O[j],sgn.get(m,1)))
    ok=holdout.mascara_a5_desc(ses)&np.all([np.isfinite(p[2]) for p in P],0); an=ses//10000
    for e in(36,40,48,56,62,64,66,72,78,84):
        K=np.array([costo(m,e,p[0],p[2]) for m,p in zip(ms,P)]).T
        for nb,b in(('ayer',-1),('desde18',0),('desde03',36),('desde0930',62),('2h',e-8),('1h',e-4)):
            if b>=e-1: continue
            if b==-1: X=np.array([p[4]*np.r_[np.nan,(p[1][1:,e]-p[1][:-1,e])]/p[2] for p in P]).T
            else: X=np.array([p[4]*(p[1][:,e]-p[3][:,b])/p[2] for p in P]).T
            for x in(e+4,e+8,e+16,88):
                if x>88 or x<=e: continue
                Y=np.array([p[4]*(p[1][:,x]-p[3][:,e+1])/p[2] for p in P]).T   # entra en la apertura de la barra siguiente
                for r in rolls:
                    Z=np.roll(X,r,0); v=ok&np.isfinite(Z).all(1)&np.isfinite(Y).all(1)&np.isfinite(K).all(1); i=np.where(v)[0]
                    if len(i)<250: continue
                    hi,lo=Z[i].argmax(1),Z[i].argmin(1); d=Z[i,hi]-Z[i,lo]; n=np.arange(len(i)); q=Y[i][n,hi]-Y[i][n,lo]; c=K[i][n,hi]+K[i][n,lo]
                    for f,ff_ in(('todo',d>=0),('separados',d>np.median(d))):
                        qq,cc,aa=q[ff_],c[ff_],an[i][ff_]
                        for l in(1,-1):
                            y=l*qq-cc; t=lambda m:(y[m].mean(),y[m].mean()/y[m].std()*m.sum()**.5) if m.sum()>60 else(np.nan,np.nan)
                            R.append((g,hh(e),nb,hh(x),f,l,r,len(y),(l*qq).mean(),cc.mean(),*t(aa%2==0),*t(aa%2==1),*t(aa<2021),*t(aa>=2021)))
D=pd.DataFrame(R,columns='clase entra ancla sale filtro lado roll n bruto costo mp tp mi ti mv tv mn tn'.split()); D.to_pickle('capas/cruzado.pkl'); print('casillas',(D.roll==0).sum())
for nm,a,b,mb in(('par->imp','tp','ti','mi'),('imp->par','ti','tp','mp'),('<21->21+','tv','tn','mn')):
    f=lambda x:x.nlargest(50,a)[[mb,b]].mean(); r=f(D[D.roll==0]); c=[f(D[D.roll==k]) for k in rolls[1:]]; print(nm,f"mejores 50: neto {r[mb]:+.4f} t {r[b]:+.2f} | control {np.mean([x[mb] for x in c]):+.4f} t {[round(x[b],2) for x in c]}")
z=D.assign(tm=D[['tp','ti']].min(axis=1)); print('t>1.3 en las dos mitades por corrida',z[z.tm>1.3].groupby('roll').size().to_dict())
print(z[(z.roll==0)].nlargest(12,'tm')[['clase','entra','ancla','sale','filtro','lado','n','bruto','costo','tp','ti','mv','mn','tn']].round(3).to_string(index=False))
z=D[(D.lado==1)]; print('bruto medio de seguir al fuerte, por clase (real | control)'); print(pd.DataFrame({'real':z[z.roll==0].groupby('clase').bruto.mean(),'control':z[z.roll>0].groupby('clase').bruto.mean(),'costo':z[z.roll==0].groupby('clase').costo.mean()}).round(4).to_string())
