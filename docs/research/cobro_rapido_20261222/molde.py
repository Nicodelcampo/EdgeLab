"""Molde general de cuenta prop (ninguna firma en particular). Todo en % de la cuenta.
Prueba: objetivo 6, caida maxima 4 contra el maximo cierre diario (tope en el inicio), dia -2, mejor dia <=40 %.
Fondeada: misma caida; primer cobro con ganancia >=4 (colchon igual a la caida) y 5 dias ganadores."""
import numpy as np, numba as nb
@nb.njit(cache=True)
def camino(p, mn, bloque, N, seed, maxd):
    np.random.seed(seed); L=len(p); out=np.full((N,2),-1.0)
    for k in range(N):
        d=0; fase=0; j=0; bal=0.; pico=0.; mejor=0.; dias=0; gan=0
        while d<maxd:
            if d%bloque==0: j=np.random.randint(L)
            else: j=(j+1)%L
            x=p[j]; m=mn[j]
            if m<=-2. : x=-2.; m=-2.
            piso=min(pico-4.,0.); d+=1
            if bal+m<=piso: break
            bal+=x; pico=max(pico,bal); mejor=max(mejor,x)
            if x!=0: dias+=1
            if x>0.2: gan+=1
            if fase==0 and bal>=6. and mejor<=.4*bal and dias>=3:
                out[k,0]=d; fase=1; bal=0.;pico=0.;mejor=0.;dias=0;gan=0
            elif fase==1 and bal>=4. and gan>=5:
                out[k,1]=d; break
    return out
def resumen(p,mn=None,bloque=5,N=8000,seed=1,maxd=252):
    p=np.asarray(p,float); mn=np.minimum(p,0) if mn is None else np.asarray(mn,float)
    o=camino(p,mn,bloque,N,seed,maxd); c=o[:,1]>0
    return dict(pasa=(o[:,0]>0).mean(),cobra=c.mean(),cobra3m=(c&(o[:,1]<=63)).mean(),dias=np.median(o[c,1]) if c.any() else np.nan)
def mejor(p,mn=None,vols=(.3,.5,.7,.9,1.2),mult=1.,**k):
    """elige el tamano; vol diaria en % de la cuenta"""
    p=np.asarray(p,float); s=p.std(); r=[]
    for v in vols:
        q=p/s*v; m=None if mn is None else np.asarray(mn,float)/s*v
        r.append((v,resumen(q,m,**k)))
    return max(r,key=lambda t:t[1]['cobra3m'])
if __name__=='__main__':
    rng=np.random.default_rng(0)
    print('ops/mes sharpe | vol dia, pasa, cobra 12m, cobra 3m, dias medianos')
    for ops in (5,10,20,40):
        for sh in (0,1,1.5,2,3):
            T=252*60; n=rng.poisson(ops/21,T); 
            # resultado por operacion: -1 R (55 %) o +1.22 R: media cero, luego se corre la media
            w=np.where(rng.random((T,n.max()))<.45,1.222,-1.); w[np.arange(n.max())[None]>=n[:,None]]=0
            r=w.sum(1); act=n>0; r=r-0; r[act]-=r.sum()/act.sum(); s=r.std(); r=r+np.where(act,sh/np.sqrt(252)*s*T/act.sum(),0)
            mn=np.minimum(r,0)*1.15
            v,x=mejor(r,mn); print(f"{ops:3d} {sh:4.1f} | {v:.1f} {x['pasa']:.2f} {x['cobra']:.2f} {x['cobra3m']:.2f} {x['dias']:.0f}")
