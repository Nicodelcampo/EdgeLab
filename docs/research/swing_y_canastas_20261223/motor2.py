from base import *
MS=[m for m in X if m not in('RTY',)]+['RTY']
def matriz(f): return np.array([f(X[m]) for m in MS])
C=np.array([X[m].c for m in MS]); AP=np.array([X[m].ap for m in MS]); AT=np.array([X[m].atr for m in MS]); KO=np.array([X[m].k for m in MS]); OK=np.array([X[m].ok for m in MS])
Cf=pd.DataFrame(C.T).ffill().to_numpy().T; ATf=pd.DataFrame(AT.T).ffill().to_numpy().T
RC=np.zeros_like(C); RC[:,1:]=Cf[:,1:]-Cf[:,:-1]; RC=np.where(OK,RC,0); RA=np.where(OK,np.nan_to_num(AP-np.c_[Cf[:,:1],Cf[:,:-1]]),0)    # hueco 15:55->18:05, no lo cobra quien entra a las 18:05
Ap=np.c_[ATf[:,:1],ATf[:,:-1]]
def pos(S,H):
    """S: senal al cierre de d (peso). Posicion de la sesion d+1 = promedio de las ultimas H senales."""
    P=np.zeros_like(S); Z=np.nan_to_num(S); c=np.cumsum(Z,1); c=np.c_[np.zeros((len(S),1)),c]; i=np.arange(N); P[:,1:]=((c[:,i[1:]]-c[:,np.maximum(i[1:]-H,0)])/H); return P
def pnl(P,neto=True):
    Q0=np.c_[np.zeros((len(P),1)),P[:,:-1]]; dP=P-Q0; g=(P*RC-dP*np.where(np.sign(dP)==np.sign(P),1,0)*RA)/Ap; k=np.abs(dP)*KO/2/Ap; return np.nan_to_num(g-(k if neto else 0)),np.nan_to_num(k)
def serie(S,H,ms=None):
    i=np.arange(len(MS)) if ms is None else np.array([MS.index(m) for m in ms]); g,k=pnl(pos(S,H)[i] if S.shape[0]==len(MS) else pos(S,H)); return g
i_=lambda ms:np.array([MS.index(m) for m in ms])
def medir(S,H,ms,n=100,seed=0):
    I=i_(ms); W=S[I]; P=pos(W,H)
    def f(P):
        dP=P-np.c_[np.zeros((len(I),1)),P[:,:-1]]; g=(P*RC[I]-dP*(np.sign(dP)==np.sign(P))*RA[I])/Ap[I]; k=np.abs(dP)*KO[I]/2/Ap[I]; return np.nan_to_num(g).sum(0),np.nan_to_num(k).sum(0)
    g,k=f(P); m=mes(g-k); b=mes(g); rg=np.random.default_rng(seed); pl=[]
    for _ in range(n): a,c=f(np.roll(P,int(rg.integers(60,N-60)),1)); pl.append(sh(a-c))
    pl=np.array(pl); return dict(ta=t(m[ET]),ex=t(m[~ET]),sh=sh(g-k),sh18=sh(g-k,R18),bruto=sh(g),pl=pl.mean(),p=np.mean(pl>=sh(g-k)),dias=float((np.abs(P[:,DES]).sum(0)>0).mean()))
def show(rows):
    D=pd.DataFrame(rows); print(D.round(2).to_string(index=False)); return D
IND=['ES','NQ','YM','RTY','EMD']; EUA=EU+AS; COM=['GC','SI','HG','CL','NG']; BON=['ZN','ZB']; FXF=['6E','6B','6J']; FXD=[m for m in MS if m[0]=='D' and m not in EU+AS]
