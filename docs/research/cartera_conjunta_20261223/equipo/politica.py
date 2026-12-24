"""Riesgo segun el estado de la cuenta, buscado por simulacion directa (sin grilla de valores). Se elige con unas trayectorias y se informa con otras."""
import numpy as np,pandas as pd,numba as nb,sys
R=np.array([.2,.4,.6,.8,1.,1.25,1.5,1.8,2.2]); C=.08
@nb.njit(cache=True)
def vida(p,w,N,dias,blo,seed):       # w[fase,zona de colchon hasta el piso: <1.5, <3, <4.5, mas]
    np.random.seed(seed); o=np.zeros((N,3)); o[:,2]=9999
    for n in range(N):
        f=g=j=0; b=k=0.; o[n,1]=1
        for d in range(dias):
            j=np.random.randint(len(p)) if d%blo==0 else (j+1)%len(p)
            piso=min(k-4.,0.); q=b-piso; z=0 if q<1.5 else 1 if q<3 else 2 if q<4.5 else 3
            a=w[f,z]; x=p[j]*a; m=min(1.15*x,-.35*a); fin=0      # minimo del dia: supuesto prudente
            if m<=-2.: x=-2.; m=-2.
            x=min(x,2.4)
            if q+m<=0: fin=-1
            else:
                b+=x; k=max(k,b); g+=x>.2
                if f==0 and b>=6.: fin=1
                if f==1 and b>=4. and g>=5: fin=2
            if fin==-1: o[n,1]+=1; f=0
            if fin==1: f=1
            if fin==2: o[n,0]+=1; o[n,2]=min(o[n,2],d+1)
            if fin: b=k=0.; g=0
    return o
def nota(p,w,s,n): o=vida(p,w,n,252,5,s); return o[:,0].mean()-C*o[:,1].mean()
def busca(p):
    fijo=max((nota(p,np.full((2,4),r),1,6000),r) for r in R); w=np.full((2,4),fijo[1])
    for _ in range(3):
        a=w.copy()
        for f in range(2):
            for z in range(4):
                e=[]
                for r in R: v=w.copy(); v[f,z]=r; e.append(nota(p,v,1,6000))
                w[f,z]=R[int(np.argmax(e))]
        if (a==w).all(): break
    return fijo[1],w
def info(p,w): o=vida(p,w,20000,252,5,99); return f"cobros {o[:,0].mean():.2f} pruebas {o[:,1].mean():.1f} neto {o[:,0].mean()-C*o[:,1].mean():.2f} | cobra en 3m {(o[:,2]<=63).mean():.0%} 6m {(o[:,2]<=126).mean():.0%} 12m {(o[:,2]<=252).mean():.0%}"
if __name__=='__main__':
    x=pd.read_pickle('cartera.pkl')['TRZ+solo propias, contraida 0.25'].to_numpy(); x=x/x.std()
    for s in map(float,sys.argv[1].split(',')):
        p=x-x.mean()+s/252**.5; r,w=busca(p); print(f'Sharpe {s}: fijo {r}: {info(p,np.full((2,4),r))}\n   por estado: {info(p,w)}\n   prueba {w[0]} fondeada {w[1]}',flush=True)
