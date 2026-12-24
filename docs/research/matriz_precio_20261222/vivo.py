"""Tanda 2: estados conocidos en el minuto de entrar (propios y de otros 5 mercados), solos y cruzados con los del dia previo."""
import numpy as np,pandas as pd,sys,time,itertools,warnings; warnings.filterwarnings('ignore')
from base import ff,hh
from clases import CLS
EN=[36,48,56,62,64,68,72,78,80,84]; CR={}
def bas(i):
    if i not in CR:
        z=np.load(f'barras/{i}.npz'); s,A=z['ses'],z['A']; h=np.nanmax(A[:,:,1],1); l=np.nanmin(A[:,:,2],1); a=pd.Series(h-l).shift(1).rolling(20).mean().to_numpy(); CR[i]=(s,A,ff(A),a,pd.DataFrame(A[:,:,0]).bfill(axis=1).to_numpy())
    return CR[i]
def vivos(i,s,e):
    t,A,C,a,O=bas(i); j=np.searchsorted(t,s); A,C,a,O=A[j],C[j],a[j],O[j]; c=C[:,e]; S={}
    def dos(n,x,u): S[n+'+']=x>u; S[n+'-']=x<-u
    for n,b in [('1h',e-4),('3h',e-12),('desde18',0),('desde03',36),('desde0930',62)]:
        if b<0 or b>=e-1: continue
        x=(c-O[:,b])/a; dos('mov'+n,x,.15 if n in('1h',) else .25)
    hi=np.fmax.accumulate(A[:,:e,1],1)[:,-1]; lo=np.fmin.accumulate(A[:,:e,2],1)[:,-1]; p=(c-lo)/(hi-lo); S['arriba_rango']=p>.8; S['abajo_rango']=p<.2; S['medio_rango']=(p>.35)&(p<.65)
    r=(hi-lo)/a; S['rango_gastado']=r>.8; S['rango_quieto']=r<.4
    k=max(e-4,1); h1=np.nanmax(A[:,k:e,1],1); l1=np.nanmin(A[:,k:e,2],1); S['max_nuevo']=h1>=hi; S['min_nuevo']=l1<=lo; h0=np.fmax.reduce(A[:,:k,1],1); l0=np.fmin.reduce(A[:,:k,2],1); S['falla_arriba']=(h1>h0)&(c<h0); S['falla_abajo']=(l1<l0)&(c>l0); S['ultima_quieta']=(h1-l1)/a<.12; S['ultima_grande']=(h1-l1)/a>.35
    tw=np.nanmean((A[:,:e,1]+A[:,:e,2]+A[:,:e,3])/3,1); dos('vs_promedio',(c-tw)/a,.2)
    w=C[:,max(e-12,1):e+1]; ef=np.abs(w[:,-1]-w[:,0])/np.nansum(np.abs(np.diff(w,axis=1)),1); S['eficiente']=ef>.45; S['serrucho']=ef<.12
    for k,n in (('ES','ES'),('ZN','ZN'),('6E','EUR'),('CL','CL'),('GC','ORO')):
        if k==i: continue
        T,B,Q,aa,P=bas(k); q=np.searchsorted(T,s); q=np.minimum(q,len(T)-1); ok=T[q]==s; x=np.where(ok,(Q[q,e]-P[q,0])/aa[q],np.nan); y=np.where(ok,(Q[q,e]-P[q,e-4])/aa[q],np.nan); dos(n+'_desde18',x,.25); dos(n+'_1h',y,.15)
        if k=='ES': dos('relativo_ES',(c-O[:,0])/a-x,.4)
    return S
def corre(cl,e,rolls,TOP=600,fmin=2):
    Z=[]; 
    for m in CLS[cl]: 
        z=np.load(f'capas/{m}.npz'); Z.append((m,z['ses'],z['N'],z['G'],z['F'],z['S'],z['sn']))
    f=lambda N:{n for n in N if n.split('|')[1]==hh(e) and n[:3] in('LAR','RUP')}
    N=sorted(set.intersection(*[f(z[2]) for z in Z])); dn=sorted(set.intersection(*[set(z[6]) for z in Z])); nr=len(N); 
    if not nr: return None
    ses=np.unique(np.concatenate([z[1] for z in Z])); D=len(ses); an=ses//10000; M=len(Z); V=[vivos(z[0],z[1],e) for z in Z]; vn=sorted(set.intersection(*[set(v) for v in V])); sn=vn+dn; nv=len(vn)
    I=np.array([(a,-1) for a in range(nv)]+[(a,b) for a in range(nv) for b in range(a+1,len(sn))]); NET=[];OP=[];BS=[]
    for (m,s,n0,G,F,S,s0),v in zip(Z,V):
        ix=np.searchsorted(ses,s); ip={n:k for k,n in enumerate(n0)}; c=[ip[n] for n in N]; js={n:k for k,n in enumerate(s0)}; g=np.nan_to_num(G[:,c]); fr=F[:,c]; op=fr>0
        a=np.zeros((D,2*nr),'float32'); a[ix]=np.concatenate([np.where(op,g-fr,0),np.where(op,-g-fr,0)],1); b=np.zeros((D,2*nr),'float32'); b[ix]=np.concatenate([op,op],1); NET.append(a);OP.append(b)
        BS.append((ix,np.concatenate([np.array([v[k] for k in vn]).T,S[:,[js[n] for n in dn]]],1)))
    out=[]
    for r in [0]+rolls:
        PP=[]
        for ix,S in BS:
            S=np.roll(S,r,0); P=np.zeros((D,len(I)),bool); P[ix]=np.where(I[:,1]<0,S[:,I[:,0]],S[:,I[:,0]]&S[:,I[:,1]]); PP.append(P)
        ok=np.where(sum(P.sum(0) for P in PP)/M/D*21>=fmin)[0]; PP=[P[:,ok].astype('float32') for P in PP]; R={}
        for nm,mk in {'p':an%2==0,'i':an%2==1,'v':an<2021,'n':an>=2021}.items():
            s=sum(P[mk].T@X[mk] for P,X in zip(PP,NET)); c=sum(P[mk].T@o[mk] for P,o in zip(PP,OP)); q=0
            for a in range(M):
                for b in range(a,M): q=q+(1+(a!=b))*((PP[a][mk]*PP[b][mk]).T@(NET[a][mk]*NET[b][mk]))
            d=mk.sum(); m=s/d; R[nm]=(c/M,s/np.maximum(c,1),m/np.sqrt(np.maximum(q/d-m*m,1e-9))*np.sqrt(d),d)
        for c,(a,b) in {'par>imp':'pi','imp>par':'ip','<21>21+':'vn'}.items():
            nA,mA,tA,d=R[a]; nB,mB,tB,_=R[b]; g=np.where(nA>=fmin*d/21,tA,-9); T=min(TOP,int((g>0).sum())); 
            if T<1: continue
            u=np.argpartition(-g,T-1,axis=None)[:T]; si,ri=np.unravel_index(u,g.shape)
            out.append(pd.DataFrame(dict(clase=cl,rr=r,roll=int(r!=0),hora=hh(e),corte=c,regla=np.array(N)[ri%nr],lado=np.where(ri<nr,1,-1),e1=np.array(sn)[I[ok[si],0]],e2=[sn[x] if x>=0 else '' for x in I[ok[si],1]],nA=nA[si,ri],mA=mA[si,ri],tA=tA[si,ri],nB=nB[si,ri],mB=mB[si,ri],tB=tB[si,ri],celdas=int((g>-9).sum()))))
    return pd.concat(out) if out else None
if __name__=='__main__':
    for cl in sys.argv[1:]:
        t=time.time(); d=pd.concat([x for x in (corre(cl,e,[411,611,1033,1377]) for e in EN) if x is not None]); d.to_pickle(f'capas/vivo_{cl}.pkl'); print(cl,round(time.time()-t),'s',flush=True)
        for c,g in d.groupby('corte'):
            a=g[g.roll==0].nlargest(200,'tA'); p=[h.nlargest(200,'tA') for _,h in g[g.roll==1].groupby('rr')]; n=g[g.roll==0].groupby('hora').celdas.first().sum(); print(f"  {c:8s} casillas {n} tA {a.tA.mean():.2f} | B neto {a.mB.mean():+.4f} tB {a.tB.mean():+.2f} pos {(a.mB>0).mean():.2f} | control {np.mean([x.mB.mean() for x in p]):+.4f} tB {[round(float(x.tB.mean()),2) for x in p]}",flush=True)
