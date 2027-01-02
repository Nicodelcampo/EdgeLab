# K68: excluye — las series vienen de la tabla de sesiones ajustada y sólo se usan pares contiguos.
"""Vecinas por firma de cada regla (cómo le va según se mueve su mercado). No mejora. Pide ronda.pkl de reglas_nuevas.py y deja F.pkl en la misma carpeta. Uso: firma_de_regla.py <carpeta temporal>. Sólo DESC."""
import sys,pickle; from pathlib import Path; import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from edgelab.sinapsis import memoria as ME, neuronas as NE, red as RE
from edgelab.sdk import senales as Q
SC=Path(sys.argv[1]); sys.path.insert(0,"docs/research/sinapsis_20261226"); import reglas_nuevas as RN
def mov(m):
    M=Q.cargar(m); p=lambda k:M.primera(M.O,k,15); r=(M.S.h-M.S.l).rolling(20,min_periods=10).mean().shift(1).to_numpy(float); a=(p(570)-p(-355))/r; b=(p(955)-p(571))/r; t=(p(955)-p(-355))/r; ay=np.r_[np.nan,t[:-1]]; ay[~M.contigua]=np.nan
    return m,pd.DataFrame(dict(noche=a,dia=b,ampl=np.abs(a)+np.abs(b),sigue=np.sign(a)*b,ayer_n=np.sign(ay)*a,ayer_d=np.sign(ay)*b),index=M.ses)
def firma(M,F,m):
    """Correlación, en los días de entrenamiento, con los movimientos de su clase: comprado/vendido, noche/día, a favor/en contra."""
    f=np.isfinite(M.Y[:,m]); y=np.where(f,M.Y[:,m],0); k=f.sum(1,keepdims=True).clip(1); y=np.where(f,y-y.sum(1,keepdims=True)/k,0); out=np.zeros((len(y),6))
    for c in set(M.clase):
        i=M.clase==c; X=np.nan_to_num(F.get(c,F["INDICES"])[m]); g=f[i].astype(float); s=np.sqrt((y[i]**2).sum(1)[:,None]*(g@X**2))+1e-9; out[i]=y[i]@X/s
    return out
def vec(z,Y,Z,M,A):
    q=RE.vecinas(z,Y,Z,M)
    if A is None: return q
    o=np.isfinite(z).astype(float); v=np.nan_to_num(z); y=np.nan_to_num(Y).astype(float); n=np.sqrt((y**2).sum(1))+1e-9; R=y@y.T/n[:,None]/n[None]; otra=(M.campana[:,None]!=M.campana[None])&(np.abs(R)<.3)
    C=A@A.T/(np.linalg.norm(A,axis=1)[:,None]*np.linalg.norm(A,axis=1)[None]+.02); W=C*np.linalg.norm(A,axis=1)[None]*otra; med=lambda W:(W@v)/np.sqrt((W**2)@o+4*(W**2).mean())
    return np.concatenate([q,med(W)[...,None],med(W*(M.clase[:,None]==M.clase[None]))[...,None]],-1)
def pes(Y,Z,M,F,m,con):
    a=M.ses[m]//10000; u=np.unique(a); G=h=0; idx=np.flatnonzero(m)
    for s in range(6):
        p=np.random.default_rng(s).permutation(u); i=np.isin(a,p[::2]); H=(idx[i],idx[~i]); zz=[RE.medir(Y[:,x],Z[x]) for x in H]
        for k in(0,1): q=vec(zz[k],Y[:,H[k]],Z[H[k]],M,firma(M,F,H[k]) if con else None); ok=np.isfinite(zz[0])&np.isfinite(zz[1]); G=G+q[ok].T@q[ok]; h=h+q[ok].T@zz[1-k][ok]
    n=len(h); return np.linalg.solve(G+np.eye(n)*(np.trace(G)/n*.05+1e-9),h)
def pred(M,F,Z,m,con):
    d=np.flatnonzero(m); z=RE.medir(M.Y[:,d],Z[d]); q=vec(z,M.Y[:,d],Z[d],M,firma(M,F,d) if con else None); w=pes(M.Y,Z,M,F,m,con); ok=np.isfinite(z); e=lambda x:x/max(x[ok].std(),1e-9); aj=[1,2,3,4]+([6,7] if con else [])
    return z,q[...,aj]@w[aj],e(np.nan_to_num(z))+e(q@w),w
def une(A,B): return ME.Memoria(np.concatenate([A.Y,B.Y]),A.ses,*(np.concatenate([getattr(A,k),getattr(B,k)]) for k in("campana","regla","mercado","clase")))
def uno(x):
    M,N,F,Z,c,g=x; Z=np.roll(Z,g,axis=0); m=RE.CORTES[c](M.ses//10000); o=dict(g=g,corte=c); z2=RE.medir(M.Y[:,~m],Z[~m])
    for con in(0,1):
        z,a,x_,w=pred(M,F,Z,m,con); ok=np.isfinite(z)&np.isfinite(z2); k="v2" if con else "v1"; o[k+"_ajena"]=np.corrcoef(a[ok],z2[ok])[0,1]; o[k+"_mezcla"]=np.corrcoef(x_[ok],z2[ok])[0,1]
        if con and g==0: print(c,dict(zip([*RE.VECINDADES,"firma","firma+clase"],w.round(3))),flush=True)
        kk,ll=RE.elegir(x_,M.Y[:,m],Z[m]); Y=M.Y[:,~m]; X=Z[~m]; on=np.where(ll[:,None]>0,X[:,kk].T>0,X[:,kk].T<=0)&np.isfinite(Y); n=on.sum(1); an=np.nanmean(Y,1); de=np.where(on,Y,0).sum(1)/np.maximum(n,1); f=(np.nanmean(M.Y[:,m],1)>.03)&(n>=30); o[k+"_filtro"]=pd.Series((de-an)[f]).groupby(M.campana[f]).mean().mean()
        # reglas nuevas: la red aprende de M; de la regla nueva sólo usa la firma (con 1), nunca su sinapsis
        if con:
            T=une(M,N); d=np.flatnonzero(m); zt=RE.medir(T.Y[:,d],Z[d]); zt[len(M.Y):]=np.nan; q=vec(zt,T.Y[:,d],Z[d],T,firma(T,F,d)); s=(q[...,[2,3,6,7]]@w[[2,3,6,7]])[len(M.Y):]; zn=RE.medir(N.Y[:,~m],Z[~m]); f=np.isfinite(zn); o["v2_nuevas"]=np.corrcoef(s[f],zn[f])[0,1]
    return o
if __name__=="__main__":
    M,h,_=ME.cargar(Path(".").resolve()); Z,_=NE.cargar(Path(".").resolve()); i=np.isin(M.ses,Z.index); M=ME.Memoria(M.Y[:,i],M.ses[i],M.campana,M.regla,M.mercado,M.clase); Zm=Z.loc[M.ses].to_numpy(float)
    CL=dict(INDICES=["ES","NQ"],METALES=["GC"],ENERGIA=["CL","NG"],BONOS=["ZN"],DIVISAS=["6E"]); 
    with ProcessPoolExecutor(3) as ex: B=dict(ex.map(mov,sum(CL.values(),[])))
    F={c:np.nanmean([B[k].reindex(M.ses).to_numpy() for k in ks],0) for c,ks in CL.items()}; pickle.dump(F,open(SC/"F.pkl","wb"))
    f,R=pickle.load(open(SC/"ronda.pkl","rb")); N,_=RN.nuevas([(a,b,d.assign(costo=0*d.costo)) for a,b,d in R],M.ses,"nuevas")
    G=np.random.default_rng(9).choice(np.arange(60,len(Zm)-60),12,replace=False)
    with ProcessPoolExecutor(4) as ex: d=pd.DataFrame(ex.map(uno,[(M,N,F,Zm,c,int(g)) for g in(0,*G) for c in RE.CORTES]))
    d.to_csv(SC/"v2.csv"); a=d[d.g==0].set_index("corte").drop(columns="g").T; a["media"]=a.mean(axis=1); q=d.drop(columns="corte").groupby("g").mean(); a["gem_media"]=q.loc[q.index>0].mean(); a["gem_max"]=q.loc[q.index>0].max(); print(a.round(4).to_string())
