"""clases.py con productos de matrices: mismo examen por canasta, sin recorrer regla por regla."""
import numpy as np,pandas as pd,itertools,sys,time
from clases import canasta,CLS
def corre(cl,rolls,TOP=1500,fmin=2):
    ses,N,sn,B=canasta(CLS[cl]); B=list(B.values()); D=len(ses); an=ses//10000; nr=len(N); M=len(B); ij=np.array(list(itertools.combinations(range(len(sn)),2))); I=np.vstack([np.c_[np.arange(len(sn)),np.full(len(sn),-1)],ij]); out=[]
    cort={'par>imp':(an%2==0,an%2==1),'imp>par':(an%2==1,an%2==0),'<21>21+':(an<2021,an>=2021)}
    NET=[];OP=[]
    for ix,net,op,_ in B:
        a=np.zeros((D,2*nr),'float32'); a[ix]=net; b=np.zeros((D,2*nr),'float32'); b[ix]=op; NET.append(a); OP.append(b)
    for r in [0]+rolls:
        PP=[]
        for ix,_,_,S in B:
            S=np.roll(S,r,0); P=np.zeros((D,len(I)),bool); P[ix]=np.where(I[:,1]<0,S[:,I[:,0]],S[:,I[:,0]]&S[:,I[:,1]]); PP.append(P)
        ok=np.where(sum(P.sum(0) for P in PP)/M/D*21>=fmin)[0]; PP=[P[:,ok].astype('float32') for P in PP]; R={}
        for nm,mk in {'p':an%2==0,'i':an%2==1,'v':an<2021,'n':an>=2021}.items():
            s=sum(P[mk].T@X[mk] for P,X in zip(PP,NET)); c=sum(P[mk].T@o[mk] for P,o in zip(PP,OP)); q=0
            for a in range(M):
                for b in range(a,M): q=q+(1+(a!=b))*((PP[a][mk]*PP[b][mk]).T@(NET[a][mk]*NET[b][mk]))
            d=mk.sum(); m=s/d; sd=np.sqrt(np.maximum(q/d-m*m,1e-9)); R[nm]=(c/M,s/np.maximum(c,1),m/sd*np.sqrt(d),d)   # t de la canasta diaria
        for c,(a,b) in {'par>imp':'pi','imp>par':'ip','<21>21+':'vn'}.items():
            nA,mA,tA,d=R[a]; nB,mB,tB,_=R[b]; f=np.where(nA>=fmin*d/21,tA,-9)
            for capa in (1,2):
                g=np.where(((I[ok,1]<0)==(capa==1))[:,None],f,-9); T=min(TOP,(g>0).sum()); u=np.argpartition(-g,T-1,axis=None)[:T]; u=u[np.argsort(-g.ravel()[u])]; si,ri=np.unravel_index(u,g.shape)
                out.append(pd.DataFrame(dict(clase=cl,rr=r,roll=int(r!=0),capa=capa,corte=c,regla=np.array(N)[ri%nr],lado=np.where(ri<nr,1,-1),e1=np.array(sn)[I[ok[si],0]],e2=[sn[x] if x>=0 else '' for x in I[ok[si],1]],nA=nA[si,ri],mA=mA[si,ri],tA=tA[si,ri],nB=nB[si,ri],mB=mB[si,ri],tB=tB[si,ri],celdas=int((g>-9).sum()))))
    return pd.concat(out)
if __name__=='__main__':
    for cl in sys.argv[1:]:
        t=time.time(); d=corre(cl,[411,611,1033,1377]); d.to_pickle(f'capas/cl_{cl}.pkl'); print(cl,round(time.time()-t),'s',flush=True)
        for (cp,c),g in d.groupby(['capa','corte']):
            a=g[g.roll==0].nlargest(100,'tA'); p=[h.nlargest(100,'tA') for _,h in g[g.roll==1].groupby('rr')]; print(f"  {cp} {c:8s} casillas {a.celdas.iloc[0]} tA {a.tA.mean():.2f} | B neto {a.mB.mean():+.4f} tB {a.tB.mean():+.2f} pos {(a.mB>0).mean():.2f} | control {np.mean([x.mB.mean() for x in p]):+.4f} tB {[round(float(x.tB.mean()),2) for x in p]}",flush=True)
