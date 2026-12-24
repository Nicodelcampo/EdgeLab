"""Estrategia automatica: el sugeridor estima la ganancia de cada disparo y opera una posicion por mercado si espera superar el costo."""
import sys; from sug import *
@nb.njit(cache=True)
def una_pos(ses,m,e,s,ok,mxd):      # orden: mercado, sesion, entrada, puntaje; sin solaparse
    out=np.zeros(len(ses),nb.boolean); pm=-1; ps=-1; lib=-1; n=0
    for i in range(len(ses)):
        if not ok[i]: continue
        if m[i]!=pm or ses[i]!=ps: pm=m[i]; ps=ses[i]; lib=-1; n=0
        if e[i]>=lib and n<mxd: out[i]=True; lib=s[i]; n+=1
    return out
class Banco:
    def __init__(z,h=0):
        z.D=pd.read_pickle(AQ+'/O.pkl'); z.R=np.load(f'{AQ}/R{h}.npy'); S=pd.read_pickle(AQ+'/stats.pkl'); z.X=S['real'] if h==0 else S['plac'][h-1]; z.mes=np.searchsorted(S['mes'],z.D.ses.to_numpy()//100); z.M=S['mes']; z.fx=pd.Series(np.arange(len(z.X['filas'])),z.X['filas']).reindex(z.D.fila).to_numpy(int); z.mk=pd.Categorical(z.D.m).codes.astype(int); f,m,cl,s=meta(z.X); z.cl=cl[z.fx]; z.ta=np.flatnonzero(~np.isin(z.M,list(EXA)))
    def aprende(z,tr,modelo='firma',lam=.5,rng=np.random.default_rng(0),frio=False):
        X=z.X; P=modelos(X,tr,frio,rng)[modelo]; P=np.nan_to_num(P); W=np.zeros_like(P); it=np.isin(z.mes,tr); f,m,cl,s=meta(X)
        for c in(0,1): q=np.flatnonzero(it&(z.cl==c))[::7]; A=z.R[q]; V=A.T@A/len(q); v=np.diag(V).mean(); W[cl==c]=P[cl==c]@np.linalg.solve(V+lam*v*np.eye(len(V)),np.diag(np.diag(V))).T
        N=X['N'][:,tr].sum(1); g=X['g'][:,tr]; mu=g.sum(1)/np.maximum(N,1); se=np.sqrt(((g-mu[:,None]*X['N'][:,tr])**2).sum(1))/np.maximum(N,1); g0=np.array([np.average(mu[cl==c],weights=1/(se[cl==c]**2+1e-5)) for c in(0,1)])[cl]; t2=max(1e-6,np.median((mu-g0)**2)-np.median(se**2)); mm=g0+(mu-g0)*t2/(t2+se**2); return (z.R*W[z.fx]).sum(1)*X['sd'][z.fx]+mm[z.fx]
    def opera(z,p,mask,u,mxd=3):
        D=z.D; ok=mask&(p-D.c.to_numpy()>u); ix=np.flatnonzero(ok); o=ix[np.lexsort((-p[ix],D.e.to_numpy()[ix],D.ses.to_numpy()[ix],z.mk[ix]))]; q=una_pos(D.ses.to_numpy()[o],z.mk[o],D.e.to_numpy()[o],D.s.to_numpy()[o],np.ones(len(o),bool),mxd); return D.iloc[o[q]].assign(p=p[o[q]])
def res(a,nm_): 
    if len(a)<30: return dict(n=len(a))
    n=a.g-a.c; D=dia(a.ses,n); return dict(n=len(a),mes=len(a)/nm_,bruto=a.g.mean(),costo=a.c.mean(),neto=n.mean(),t=tt(D),t20=tt(D[D.index>=20200000]),sharpe=D.sum()/(D**2).sum()**.5/(nm_/12)**.5,pos=(n>0).mean())
if __name__=='__main__':
    out=[]
    for h in range(4):
        z=Banco(h); pl=np.array_split(np.random.default_rng(1).permutation(z.ta),5)
        for md in('media','firma','mezcla_firma'):
            P=np.zeros(len(z.D)); 
            for q in pl: k=np.isin(z.mes,q); P[k]=z.aprende(np.setdiff1d(z.ta,q),md)[k]
            mk=np.isin(z.mes,z.ta); y=z.D.g.to_numpy(); 
            if h==0: b=pd.qcut(P[mk],10,labels=False); print(md,'decil de lo previsto -> bruto real',pd.Series(y[mk]).groupby(b).mean().round(4).tolist())
            for u in(0.,.01,.02): out.append(dict(datos='real' if h==0 else f'placebo{h}',modelo=md,u=u,**res(z.opera(P,mk,u),len(z.ta))))
        del z
    print(pd.DataFrame(out).round(3).to_string())
