"""Mismo examen, pero la unidad es la canasta de la clase: el efecto tiene que estar en todos los mercados a la vez."""
import numpy as np,pandas as pd,itertools,sys,time
from examen import cuentas
CLS=dict(idx_us=['ES','NQ','YM','RTY','EMD'],idx_ext=['D_DEUIDXEUR','D_FRAIDXEUR','D_GBRIDXGBP','D_EUSIDXEUR','D_JPNIDXJPY','D_HKGIDXHKD','D_AUSIDXAUD'],metales=['GC','SI','HG'],energia=['CL','NG'],bonos=['ZN','ZB'],
 fx_usd=['D_EURUSD','D_GBPUSD','D_AUDUSD','D_NZDUSD'],fx_todo=['D_EURUSD','D_GBPUSD','D_USDCHF','D_USDCAD','D_AUDUSD','D_NZDUSD','D_EURJPY','D_EURGBP','D_GBPJPY','D_AUDJPY','6J'],fut_todo=['ES','NQ','YM','GC','SI','CL','NG','6E','6B','6J','ZN'])
def canasta(ms):
    Z=[np.load(f'capas/{m}.npz') for m in ms]; N=sorted(set.intersection(*[set(z['N']) for z in Z])); sn=sorted(set.intersection(*[set(z['sn']) for z in Z])); ses=np.unique(np.concatenate([z['ses'] for z in Z])); nr=len(N)
    su=np.zeros((len(ses),2*nr),'float32'); ct=np.zeros((len(ses),2*nr),'float32'); S=np.zeros((len(ses),len(sn)),'float32')
    B={}
    for z in Z:
        ix=np.searchsorted(ses,z['ses']); ip={n:k for k,n in enumerate(z['N'])}; c=[ip[n] for n in N]; js={n:k for k,n in enumerate(z['sn'])}; q=[js[n] for n in sn]
        G=np.nan_to_num(z['G'][:,c]); F=z['F'][:,c]; op=F>0; B[len(B)]=(ix,np.concatenate([np.where(op,G-F,0),np.where(op,-G-F,0)],1),np.concatenate([op,op],1),z['S'][:,q])
    return ses,N,sn,B
def corre(cl,rolls,TOP=1500):
    ses,N,sn,B=canasta(CLS[cl]); D=len(ses); an=ses//10000; ij=np.array(list(itertools.combinations(range(len(sn)),2))); nr=len(N); out=[]
    I=np.vstack([np.c_[np.arange(len(sn)),np.full(len(sn),-1)],ij])
    for r in [0]+rolls:
        # canasta diaria por estado: cada mercado aporta solo si su propio estado se cumple
        res=[]
        for (a,b) in np.array_split(np.arange(len(I)),1) and [(0,len(I))]:
            pass
        Pm=[]
        for ix,net,op,S in B.values():
            S=np.roll(S,r,0); P=np.where(I[:,1]<0,S[:,I[:,0]],S[:,I[:,0]]&S[:,I[:,1]]); Pm.append(P)
        frec=np.zeros(len(I)); 
        for (ix,_,_,_),P in zip(B.values(),Pm): frec+=P.sum(0)/D*21
        ok=np.where(frec/len(B)>=2)[0]
        cort={'par>imp':(an%2==0,an%2==1),'imp>par':(an%2==1,an%2==0),'<21>21+':(an<2021,an>=2021)}
        est={c:[np.zeros((len(ok),2*nr)) for _ in range(6)] for c in cort}
        for u0 in range(0,2*nr,1):       # por regla: matriz dia x estado
            su=np.zeros((D,len(ok)),'float32'); ct=np.zeros((D,len(ok)),'float32')
            for (ix,net,op,_),P in zip(B.values(),Pm): 
                w=P[:,ok]*op[:,u0,None]; su[ix]+=w*net[:,u0,None].astype('float32'); ct[ix]+=w
            y=su/len(B)
            for c,(a,b) in cort.items():
                for h,mk in ((0,a),(3,b)):
                    yy=y[mk]; n=(ct[mk]>0).sum(0); m=yy.sum(0)/np.maximum(n,1); v=(yy*yy).sum(0)/np.maximum(n,1)-m*m; est[c][h][:,u0]=n; est[c][h+1][:,u0]=m*len(B)*n/np.maximum(ct[mk].sum(0),1); est[c][h+2][:,u0]=m/np.sqrt(np.maximum(v,1e-9)/np.maximum(n,1))
        for c,(a,b) in cort.items():
            nA,mA,tA,nB,mB,tB=est[c]; f=np.where(nA>=2*a.sum()/21,tA,-9)
            for capa in (1,2):
                g=np.where(((I[ok,1]<0)==(capa==1))[:,None],f,-9); u=np.argsort(-g,axis=None)[:TOP]; u=u[g.ravel()[u]>0]; si,ri=np.unravel_index(u,g.shape)
                out.append(pd.DataFrame(dict(clase=cl,rr=r,roll=int(r!=0),capa=capa,corte=c,regla=np.array(N)[ri%nr],lado=np.where(ri<nr,1,-1),e1=np.array(sn)[I[ok[si],0]],e2=[sn[x] if x>=0 else '' for x in I[ok[si],1]],nA=nA[si,ri],mA=mA[si,ri],tA=tA[si,ri],nB=nB[si,ri],mB=mB[si,ri],tB=tB[si,ri],celdas=int((g>-9).sum()))))
    return pd.concat(out)
if __name__=='__main__':
    for cl in sys.argv[1:]:
        t=time.time(); d=corre(cl,[0+611,1033] if cl!='x' else []); d.to_pickle(f'capas/cl_{cl}.pkl'); print(cl,round(time.time()-t),'s',flush=True)
        for (cp,c),g in d.groupby(['capa','corte']):
            a=g[g.roll==0].nlargest(100,'tA'); p=[h.nlargest(100,'tA') for _,h in g[g.roll==1].groupby('rr')]; print(f"  {cp} {c} casillas {a.celdas.iloc[0]} tA {a.tA.mean():.2f} | B neto {a.mB.mean():+.4f} tB {a.tB.mean():+.2f} pos {(a.mB>0).mean():.2f} | control {np.mean([x.mB.mean() for x in p]):+.4f} tB {np.mean([x.tB.mean() for x in p]):+.2f} pos {np.mean([(x.mB>0).mean() for x in p]):.2f}",flush=True)
