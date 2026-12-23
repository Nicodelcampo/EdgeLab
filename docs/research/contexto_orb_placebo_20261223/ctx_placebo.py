"""Contexto (2 de 3: ayer ida y vuelta, VIX sin salto, noche a favor) contra el mismo contexto corrido a otras fechas DESC de 2018 en adelante. Principal: ORB 15+60 y V, neto medio y Sharpe. Fijado antes de correr."""
import sys; from it2 import *; w=int(sys.argv[1]); z=PN('NQ'); ses=z.X.ses; I=np.flatnonzero(z.ok&(ses>=20180101)); cm=cmini('NQ')
from edgelab.holdout import mascara_a5_desc; assert mascara_a5_desc(ses[I]).all()
F=[np.nan_to_num(pc(z.toq))>.5,np.nan_to_num(pc(z.dvix),nan=1)<.6,np.nan_to_num(z.noche)]; N=len(I)
def corrido(k,cual=(0,1,2)):
    o=[f.copy() for f in F]
    for j in cual: o[j][I]=F[j][np.roll(I,k)]
    return o
def arma(f,usa=(0,1,2),mini=2):
    def c(Z,lado): return sum((f[j].astype(int)[:,None] if j<2 else (lado*f[2][:,None]>.1).astype(int)) for j in usa)
    orb1.ctxn=c; o=una([orb(ns=(n,),cmin=mini) for n in (3,12)]); v=sv(lambda Z:(sum((f[j].astype(int) if j<2 else (f[2]>.1).astype(int)) for j in usa)>=mini)); r=[]
    for x in (o,v): x=x[x.ses>=20180101]; n=(x.g-cm/z.at[x.d.to_numpy(int)]); a=np.bincount(np.searchsorted(ses[I],x.ses),n,N); r+=[len(x),n.mean(),a.mean()/a.std()*252**.5]
    return r
C={'2 de 3':dict(),'solo ayer':dict(usa=(0,),mini=1),'solo VIX':dict(usa=(1,),mini=1),'solo noche':dict(usa=(2,),mini=1)}
import pickle,time; t=time.time(); g=np.random.default_rng(100+w); R={k:[arma(F,**q)] for k,q in C.items()}; i=0
while time.time()-t<100:
    k=int(g.integers(5,N-5))
    for n,q in C.items():
        if n=='2 de 3' or i%2==0: R[n].append(arma(corrido(k),**q))
    i+=1
pickle.dump(R,open(f'E:/EdgeLab-turnos/flujo_20261222/tres/ctxp_{w}.pkl','wb')); print(w,i,'fechas',N)
