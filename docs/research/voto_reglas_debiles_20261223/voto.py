"""Muchas reglas conjuntas debiles -> una posicion neta por mercado y vela. Reglas elegidas solo con taller (t>=3). Real contra falso. Info hasta el cierre de k-1 para la vela k."""
import sys,glob,pickle,numpy as np,numba as nb; sys.path.insert(0,'E:/EdgeLab-sistema')
from edgelab.forja.carrera import *; from edgelab.forja.datos import CLASE; from edgelab.forja.mando import MICRO; from edgelab.forja.panel import disparo,SIGNO; from edgelab import costos
w=int(sys.argv[1]); or_,ca='E:/EdgeLab-fabrica/data/m1nt8','E:/EdgeLab-turnos/forja/velas'; CASA=dict(IDX='NY',MET='COMEX',ENE='COMEX',BON='COMEX',FX='LON'); NC=1+4*NF; IX={nombre(j):j for j in range(NC)}
R=[]
for f in sorted(glob.glob('junta3_*.pkl')):
    for j,x in enumerate(pickle.load(open(f,'rb'))):
        if x['t']>=3: R.append((x['n'],x['q'],IX[x['cond']],x['s'],x['t'],0 if x['n']=='real' else (47,109,151,211,307,401)[(j//2)%6]))
if w==0: print({n:sum(r[0]==n for r in R) for n in('real','falso')})
@nb.njit
def pega(H,d,k,s,x,v):
    for i in range(len(d)):
        for t in range(k[i]+1,x[i]+1): H[d[i],t]+=s[i]*v
@nb.njit
def salida(A,X,atr,b0,K,st,hz,tr,d,kk,pos):
    r=np.zeros(len(d),np.int64)
    for i in range(len(d)):
        e=d[i]; a=atr[e]; p=pos[i]; o=A[e,b0+kk[i]+1,0]; fr=o-p*st*a; r[i]=K-1
        for k in range(kk[i]+1,K):
            h,l,c=A[e,b0+k,1],A[e,b0+k,2],A[e,b0+k,3]
            if c!=c: continue
            if k>kk[i]+1 and (X[e,k-1]==-p or k-kk[i]>hz): r[i]=k-1; break
            if (p>0 and l<=fr) or (p<0 and h>=fr): r[i]=k; break
            if tr>0 and p*(c-fr)>tr*a: fr=c-p*tr*a
    return r
B={x:Base(x,or_,ca) for x in MERCADOS}; vx=vix(or_); out={}
for a,m in enumerate(MERCADOS):
    if a%3!=w: continue
    z=Pista(Panel(B[m],VENTANAS[CASA[CLASE[m]]],B,vx),costos.friccion_rt_puntos(MICRO.get(m,m),'base'),5); P=z.P; H={n:np.zeros((3,)+P.c.shape,'float32') for n in('real','falso')}
    for n,q,j,s,t,r in R:
        S=senales(P,q); f=z.fuente(r); d,k,sg,g,p=jugar(P,q,P.B.parte>0,S,f); ok=condiciones(p)[:,j]>0; d,k,sg=d[ok],k[ok],sg[ok]; X=np.zeros_like(S)
        if q['sale']=='vwap': y=np.sign(P.c-P.vw); X=np.where(y==np.c_[np.zeros(len(y)),y[:,:-1]],y,0).astype('int8')
        X=X[np.arange(len(S)) if f is None else f]; x=salida(P.B.A,X,P.atr,P.b0,P.K,q['st'],q['hz'],.75*q['st'] if q['sale']=='arrastre' else 0.,d,k,sg)
        for i,u in enumerate((3,3.5,4)):
            if t>=u: pega(H[n][i],d,k,sg.astype('float64'),x,s)
    A=P.B.A[:,P.b0:P.b0+P.K,0]; o=np.where(np.isfinite(A),A,P.o); ret=(np.c_[o[:,1:],P.c[:,-1]]-o)/P.atr[:,None]; out[m]=dict(H=H,ret=ret.astype('float32'),costo=np.asarray(z.costo,float),ses=P.B.ses,parte=P.B.parte)
pickle.dump(out,open(f'voto_{w}.pkl','wb')); print(w,'listo')
