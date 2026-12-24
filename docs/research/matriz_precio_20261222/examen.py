"""Elige en unos anios y mide en otros; control = mismos estados con el calendario corrido. 3 capas: sola, 1 estado, 2 estados."""
import sys,numpy as np,pandas as pd,itertools,glob,os,time
TOP=1500
def cuentas(S,Op,Net,Net2):
    n=S.T@Op; s=S.T@Net; q=S.T@Net2; m=s/np.maximum(n,1); v=q/np.maximum(n,1)-m*m; return n,m,m/np.sqrt(np.maximum(v,1e-9)/np.maximum(n,1))
def mercado(i,rolls):
    z=np.load(f'capas/{i}.npz'); s=z['ses']; an=s//10000; G=np.nan_to_num(z['G']); F=z['F']; op=(F>0); B=z['S']; Dn=len(s); mes=Dn/21
    Net=np.concatenate([np.where(op,G-F,0),np.where(op,-G-F,0)],1).astype('float32'); Op=np.concatenate([op,op],1).astype('float32'); N2=Net*Net; nr=G.shape[1]
    ij=np.array(list(itertools.combinations(range(B.shape[1]),2))); out=[]
    cort={'par>imp':(an%2==0,an%2==1),'imp>par':(an%2==1,an%2==0),'<21>21+':(an<2021,an>=2021)}
    for r in [0]+rolls:
        Bx=np.roll(B,r,0); b=Bx.astype('float32')
        P=(Bx[:,ij[:,0]]&Bx[:,ij[:,1]]).astype('float32'); k=P.sum(0)>=3*mes; P=P[:,k]; I=ij[k]
        for capa,S in ((0,np.ones((Dn,1),'float32')),(1,b),(2,P)):
            for c,(a,e) in cort.items():
                nA,mA,tA=cuentas(S[a],Op[a],Net[a],N2[a]); f=tA.copy(); f[nA<3*a.sum()/21]=-9; u=np.argsort(-f,axis=None)[:TOP]; u=u[f.ravel()[u]>0]
                si,ri=np.unravel_index(u,f.shape)
                if r==0 or True:
                    nB,mB,tB=cuentas(S[e],Op[e],Net[e],N2[e]); out.append(pd.DataFrame(dict(mk=i,roll=int(r!=0),rr=r,capa=capa,corte=c,regla=ri%nr,lado=np.where(ri<nr,1,-1),e1=I[si,0] if capa==2 else (si if capa==1 else -1),e2=I[si,1] if capa==2 else -1,nA=nA[si,ri],mA=mA[si,ri],tA=tA[si,ri],nB=nB[si,ri],mB=mB[si,ri],tB=tB[si,ri],celdas=int((f>-9).sum()))))
    return pd.concat(out)
if __name__=='__main__':
    for i in sys.argv[1:]:
        t=time.time(); r=np.random.default_rng(abs(hash(i))%1000 if False else sum(map(ord,i))); n=len(np.load(f'capas/{i}.npz')['ses']); d=mercado(i,list(map(int,r.integers(150,n-150,2)))); d.to_pickle(f'capas/ex_{i}.pkl'); print(i,len(d),round(time.time()-t,1),flush=True)
