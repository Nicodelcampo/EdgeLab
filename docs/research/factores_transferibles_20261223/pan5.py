"""Panel de factores cada 5 minutos (conocidos al cierre de la vela k) y motor de varias entradas por dia."""
from vara import *
import functools
AP={'CL':'0900','GC':'0820','6E':'0820','SI':'0820','HG':'0810','NG':'0900'}; IDX=['ES','NQ','YM','RTY']; NB=78
def ema(x,n): return pd.DataFrame(x).T.ewm(span=n,adjust=False).mean().T.to_numpy()
class Pan:
    def __init__(z,i):
        X=z.X=M(i); z.i=i; T0=z.T0=t(AP.get(i,'0930')); n=X.n; A=X.A; at=X.atr[:,None]; z.at=X.atr; z.T1=min(T0+385,1375)
        b=A[:,T0:T0+NB*5].reshape(n,NB,5,5) if T0+NB*5<=1380 else np.concatenate([A[:,T0:1380],np.full((n,T0+NB*5-1380,5),np.nan,A.dtype)],1).reshape(n,NB,5,5)
        P=X.P; z.op=P[:,T0].astype(float); ix=np.minimum(T0+5*np.arange(1,NB+1),1380); z.c=P[:,ix].astype(float); z.h=np.fmax(np.nanmax(b[...,1],2),z.c); z.l=np.fmin(np.nanmin(b[...,2],2),z.c); z.v=np.nansum(b[...,4],2).astype(float); z.o=np.c_[z.op,z.c[:,:-1]]
        z.H=np.maximum.accumulate(z.h,1); z.L=np.minimum.accumulate(z.l,1); op=z.op[:,None]
        z.mv=(z.c-op)/at; z.rng=(z.H-z.L)/at; z.efi=np.abs(z.c-op)/np.maximum(np.cumsum(np.abs(z.c-z.o),1),1e-9)
        tp=(z.h+z.l+z.c)/3; cv=np.cumsum(z.v,1); z.vw=np.cumsum(tp*z.v,1)/np.maximum(cv,1); z.dvw=(z.c-z.vw)/at
        z.rv=cv/pd.DataFrame(cv).shift(1).rolling(20,min_periods=10).mean().to_numpy()
        am=np.abs(z.c/op-1); z.sig=pd.DataFrame(am).shift(1).rolling(14,min_periods=10).mean().to_numpy(); z.ru=(z.c/op-1)/z.sig
        # oscilador de R: velas de 10 min desde la apertura de Globex
        q=np.arange(10,1381,10); c10=P[:,q].astype(float); B=A[:,:1380].reshape(n,138,10,5); h10=np.fmax(np.nanmax(B[...,1],2),c10); l10=np.fmin(np.nanmin(B[...,2],2),c10); p10=np.c_[P[:,0],c10[:,:-1]]; tr=np.maximum(h10,p10)-np.minimum(l10,p10); a14=pd.DataFrame(tr).T.ewm(alpha=1/14,adjust=False).mean().T.to_numpy(); e21=ema(c10,21); os_=pd.DataFrame((c10-e21)/(3*a14)).T.ewm(alpha=.5,adjust=False).mean().T.to_numpy(); j=np.minimum((T0+5*np.arange(1,NB+1))//10-1,137); z.osc=os_[:,j]; z.e21=e21[:,j]
        # dia previo
        pr=lambda x:pd.Series(np.asarray(x,float)).shift(1).to_numpy()
        q=np.arange(15,1381,15); c15=P[:,q].astype(float); B=A[:,:1380].reshape(n,92,15,5); e20=ema(c15,20); w=slice(max(T0//15,20),min(T0//15+26,92)); toc=((np.nanmax(B[:,w,:,1],2)>=e20[:,w])&(np.nanmin(B[:,w,:,2],2)<=e20[:,w])).sum(1); z.e15=e20
        z.toq=pr(toc); z.lpre=pr(np.sign(X.r)); z.pre=pr(X.r); z.ibs=pr(X.ibs); z.ph=pr(X.hi); z.pl=pr(X.lo); z.pc=pr(P[:,-1]); z.prg=pr((X.hi-X.lo)/X.atr); z.noche=(z.op-P[:,0])/X.atr; z.atp=X.atr/z.op; z.atpr=pd.Series(z.atp).rolling(250,min_periods=60).rank(pct=True).to_numpy()
        z.vix=cb(X,lambda v:v.vix_close.rolling(250,min_periods=60).rank(pct=True)); z.dvix=cb(X,lambda v:v.vix_close.pct_change()); z.gex=cb(X,lambda v:v.gex.rolling(250,min_periods=60).rank(pct=True)); z.cur=cb(X,lambda v:v.vix9d_close/v.vix_close)
        z.ho=X.hi*np.nan; hn,ln=X.ext(0,T0); z.hn,z.ln=hn,ln; z.costo=X.costo(np.full(n,T0),False); z.ex=examen(X.ses); z.ok=X.desc&np.isfinite(z.op)
    def orb(z,k): return z.H[:,k-1][:,None],z.L[:,k-1][:,None]
@functools.lru_cache(8)
def PN(i): return Pan(i)

@functools.lru_cache(None)
def otro(i,j,q):
    # factor q del mercado j sobre las sesiones de i (misma hora de NY)
    a,b=PN(i),PN(j); k=(a.T0-b.T0)//5; x=getattr(b,q); r=np.full((a.X.n,NB),np.nan); p=pd.Series(np.arange(b.X.n),b.X.ses).reindex(a.X.ses); s=p.notna().to_numpy(); y=x[p[s].astype(int)]; 
    if k>=0: r[s,:NB-k]=y[:,k:]
    else: r[s,-k:]=y[:,:NB+k]
    return r
def acuerdo(i,q='mv',u=0.): return sum(np.nan_to_num(np.sign(np.where(np.abs(otro(i,j,q))>u,otro(i,j,q),0))) for j in IDX)
@nb.njit(cache=True)
def eng(A,S,T0,st,tg,XS,x,maxn,k1,atr,tk,tr,hz):
    """S[d,k]: lado pedido al cierre de la vela k; entra a la apertura del minuto siguiente. st,tg[d,k] en ATR; XS sale si es contrario; tr=arrastre en ATR."""
    out=[]
    for d in range(S.shape[0]):
        a=atr[d]
        if not a>0: continue
        pos=0; ent=stp=tgt=u=mx=mn=0.; je=0; n=0; kk=0
        for m in range(T0+5,x):
            b=(m-T0)%5==0; k=(m-T0)//5-1
            o,h,l,c=A[d,m,0],A[d,m,1],A[d,m,2],A[d,m,3]
            if c!=c: continue
            if pos!=0 and ((b and k<S.shape[1] and XS[d,k]==-pos) or m-je>=hz): out.append((d,pos*(o-ent)/a,je,m,pos,mx,mn,kk)); pos=0
            if pos==0 and b and k<k1 and n<maxn and S[d,k]!=0:
                pos=S[d,k]; ent=o; je=m; n+=1; kk=k; stp=ent-pos*st[d,k]*a; tgt=ent+pos*tg[d,k]*a; mx=mn=0.
                fresh=True
            else: fresh=False
            if pos==0: continue
            u=c; f=np.nan
            if (pos>0 and l<=stp) or (pos<0 and h>=stp): f=stp if fresh or pos*(o-stp)>0 else o
            elif not fresh and ((pos>0 and h>=tgt+tk) or (pos<0 and l<=tgt-tk)): f=tgt
            mx=max(mx,pos*((h if pos>0 else l)-ent)/a); mn=min(mn,pos*((l if pos>0 else h)-ent)/a)
            if f==f: out.append((d,pos*(f-ent)/a,je,m,pos,mx,mn,kk)); pos=0; continue
            if tr<50 and pos*(c-pos*tr*a-stp)>0: stp=c-pos*tr*a
        if pos!=0: out.append((d,pos*(u-ent)/a,je,x,pos,mx,mn,kk))
    return out
def flanco(S):   # solo cuando la condicion se prende
    p=np.c_[np.zeros(len(S)),S[:,:-1]]; return np.where(S!=p,S,0)
def ops(i,S,st=9.,tg=99.,XS=None,x=None,maxn=1,k0=0,k1=72,tr=99.,rot=0,hz=9999):
    z=PN(i); S=np.nan_to_num(np.asarray(S,float)).astype('int64').copy(); S[:,:k0]=0; f=lambda v:np.broadcast_to(np.nan_to_num(np.asarray(v,float),nan=9.),S.shape).copy(); st,tg=f(st),f(tg); XS=np.zeros_like(S) if XS is None else np.nan_to_num(XS).astype('int64')
    if rot: S,st,tg,XS=[np.roll(q,rot,0) for q in(S,st,tg,XS)]
    S[~z.ok]=0; q=eng(z.X.A,S,z.T0,st,tg,XS,x or z.T1,maxn,k1,np.nan_to_num(z.at),z.X.tk,float(tr),int(hz))
    if not q: return pd.DataFrame(columns='m d ses g c e s lado mfe mae k ex'.split())
    a=np.array(q); d=a[:,0].astype(int); return pd.DataFrame(dict(m=i,d=d,ses=z.X.ses[d],g=a[:,1],c=z.costo[d],e=a[:,2].astype(int),s=a[:,3].astype(int),lado=a[:,4].astype(int),mfe=a[:,5],mae=a[:,6],k=a[:,7].astype(int),ex=z.ex[d]))
