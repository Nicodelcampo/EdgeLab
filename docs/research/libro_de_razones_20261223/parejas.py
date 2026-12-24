"""Todas las parejas (dos razones de acuerdo) y las solas; eleccion cada anio con lo ya visto, operada el siguiente. 16 calendarios corridos hacen lo mismo."""
from mide import *; import sys
def arma(c):
    D,bl,S,Y,ok=clase(c); fs=[FO.index(f) for f in('noche','sesion','lim_noche','dia','tarde','rompe_noche')]; Y=Y[:,:,fs].astype('f4'); ij=[(i,i) for i in range(len(bl))]+list(itertools.combinations(range(len(bl)),2)); I,J=np.array(ij).T; return D,bl,S,Y,ok,I,J,fs
def dias(S,ok,Y,I,J,k):
    s=corrido(S,k)*ok[...,None]; A=s[...,I]; B_=s[...,J]; q=np.where((A==B_),A,0).astype('int8'); P=pnl(q,Y); return P,(q!=0).any(0)
def adelante(P,act,D,top,mn=40,desde=2013):
    a=D//10000; o=np.zeros(len(D)); n=P.shape[1]*P.shape[2]; 
    Q=P.reshape(len(D),-1); N=np.repeat(act,P.shape[2],1)
    for y in range(desde,2027):
        h=a<y; b=a==y
        if not b.any(): continue
        nn=N[h].sum(0); s=Q[h].sum(0); v=np.sqrt(np.maximum((Q[h]**2).sum(0)/np.maximum(nn,1)-(s/np.maximum(nn,1))**2,1e-9)); t=np.where(nn>=mn,s/np.maximum(nn,1)/v*np.sqrt(np.maximum(nn,1)),-9); w=np.argsort(-t)[:top]; w=w[t[w]>1]
        if len(w): o[b]=(Q[b][:,w]/v[w]).sum(1)/top
    return o
sh=lambda x:x.mean()/x.std()*252**.5 if x.std()>0 else 0
if __name__=='__main__':
    R={}
    for c in list(CL)[int(sys.argv[1])::2]:
        D,bl,S,Y,ok,I,J,fs=arma(c); m=(D>=20130101)&ok.any(0); r={t:[] for t in (5,20,80)}
        for k in [0]+KS[:12]:
            P,act=dias(S,ok,Y,I,J,k)
            for top in (5,20,80): r[top].append(adelante(P,act,D,top))
            if k==0:
                nn=act.sum(0)[:,None].clip(1); _,t=est(P,nn); g=nn[:,0]>=60; print(c,'parejas',len(I),'celdas con 60+ dias',int(g.sum())*len(fs),'t>2',int((t[g]>2).sum()),'t>3',int((t[g]>3).sum()))
            else: tt_=est(P,act.sum(0)[:,None].clip(1))[1][act.sum(0)>=60]; r.setdefault('n',[]).append(((tt_>2).sum(),(tt_>3).sum()))
        nz=np.array(r.pop('n')); print('   placebo t>2 %.0f t>3 %.1f'%tuple(nz.mean(0)))
        for top,v in r.items(): p=[sh(x[m]) for x in v[1:]]; print(f'   mejores {top}: Sharpe {sh(v[0][m]):+.2f} | 2019+ {sh(v[0][m&(D>=20190101)]):+.2f} | placebo {np.mean(p):+.2f} max {np.max(p):+.2f}',flush=True); R[(c,top)]=(D[m],v[0][m])
    pd.to_pickle(R,f'par_{sys.argv[1]}.pkl')
