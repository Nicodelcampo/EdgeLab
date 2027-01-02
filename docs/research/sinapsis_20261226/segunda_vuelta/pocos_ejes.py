# K68: excluye — las series vienen de la tabla de sesiones ajustada y sólo se usan pares contiguos.
"""Comprobación de los pocos ejes en las estrategias auditadas y en decisiones. Uso: pocos_ejes.py <carpeta temporal>. Sólo DESC."""
import sys; from pathlib import Path; import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,str(Path(__file__).parent)); from mas_memoria import une,curadas
from edgelab.sinapsis import memoria as ME, neuronas as NE, red as RE
def bajo(A,r): U,s,V=np.linalg.svd(A,full_matrices=False); return (U[:,:r]*s[:r])@V[:r]
def rango(M,Z,m,n=None):
    y=M.ses//10000; u=np.unique(y[m]); sc=np.zeros(5); RK=(0,2,4,8,16)
    for s in range(2):
        h=m&np.isin(y,np.random.default_rng(100+s).permutation(u)[::2])
        for i,j in((h,m&~h),(m&~h,h)):
            e=RE.predecir(M,Z,i); w=RE.medir(M.Y[:,j],Z[j]); t=np.isfinite(e["propia"])&np.isfinite(w); A=np.where(np.isfinite(e["propia"]),e["mezcla"],0)
            for k,r in enumerate(RK): sc[k]+=np.corrcoef((A if r==0 else bajo(A,r))[t],w[t])[0,1]
    return RK[int(sc.argmax())]
def uno(x):
    M,C,Z,c,g=x; Z=np.roll(Z,g,axis=0); m=RE.CORTES[c](M.ses//10000); o=dict(g=g,corte=c); T=une(M,C); n=len(M.Y); r=rango(M,Z,m); o["rango"]=r
    for nom,Q,s in(("memoria",M,slice(0,n)),("curadas",T,slice(n,None))):
        p=RE.predecir(Q,Z,m); z2=RE.medir(Q.Y[:,~m],Z[~m]); A=np.where(np.isfinite(p["propia"]),p["mezcla"],0); B=A if r==0 else bajo(A,r); ok=(np.isfinite(p["propia"])&np.isfinite(z2))[s]; w=z2[s][ok]
        o[nom+" actual"]=np.corrcoef(A[s][ok],w)[0,1]; o[nom+" rango bajo"]=np.corrcoef(B[s][ok],w)[0,1]
        Yt=Q.Y[:,m][s]; Y=Q.Y[:,~m][s]; X=Z[~m]; cam=Q.campana[s]
        for v,P in(("actual",A),("rango bajo",B)):
            kk,ll=RE.elegir(P[s],Yt,Z[m]); on=np.where(ll[:,None]>0,X[:,kk].T>0,X[:,kk].T<=0)&np.isfinite(Y); k=on.sum(1); f=(np.nanmean(Yt,1)>.03)&(k>=30); de=np.where(on,Y,0).sum(1)/np.maximum(k,1)-np.nanmean(Y,1); o[f"filtro {nom} {v}"]=pd.Series(de[f]).groupby(cam[f]).mean().mean()
            # puntaje del día: suma de lo predicho en los estados activos; tercio alto contra bajo, cortado con el entrenamiento
            q=np.nan_to_num(P[s])@(Z-Z[m].mean(0)).T; u=np.quantile(q[:,m],[1/3,2/3],axis=1); a=q[:,~m]; F=np.isfinite(Y); h=lambda W:np.where(W&F,Y,0).sum(1)/np.maximum((W&F).sum(1),1); f=((a>u[1][:,None])&F).sum(1)>=15; f&=((a<u[0][:,None])&F).sum(1)>=15
            o[f"alto-bajo {nom} {v}"]=pd.Series((h(a>u[1][:,None])-h(a<u[0][:,None]))[f]).groupby(cam[f]).mean().mean()
    return o
if __name__=="__main__":
    R=Path(".").resolve(); M,_,_=ME.cargar(R); Z,fam=NE.cargar(R); i=np.isin(M.ses,Z.index); M=ME.Memoria(M.Y[:,i],M.ses[i],M.campana,M.regla,M.mercado,M.clase); Zm=Z.loc[M.ses].to_numpy(float); C=curadas(M.ses); G=np.random.default_rng(20261226).choice(np.arange(60,len(Zm)-60),24,replace=False)
    with ProcessPoolExecutor(4) as ex: d=pd.DataFrame(ex.map(uno,[(M,C,Zm,c,int(g)) for g in(0,*G) for c in RE.CORTES]))
    a=d[d.g==0].set_index("corte").drop(columns="g").T; a["media"]=a.mean(axis=1); q=d.drop(columns="corte").groupby("g").mean(); t=q.loc[q.index>0]; a["gem95"]=t.quantile(.95); a["le_gana"]=(t<a.media).mean(); print(a.round(3).to_string())
