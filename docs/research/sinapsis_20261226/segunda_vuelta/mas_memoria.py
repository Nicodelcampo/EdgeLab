# K68: excluye — las series vienen de la tabla de sesiones ajustada y sólo se usan pares contiguos.
"""Memoria más grande (auditadas, 811 nuevas) y red sin los ejes conocidos. No mejora. Pide ronda.pkl de reglas_nuevas.py. Uso: mas_memoria.py <carpeta temporal>. Sólo DESC."""
import sys,pickle; from pathlib import Path; import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from edgelab.sinapsis import memoria as ME, neuronas as NE, red as RE
SC=Path(sys.argv[1]); sys.path.insert(0,"docs/research/sinapsis_20261226"); import reglas_nuevas as RN
def une(A,B): return ME.Memoria(np.concatenate([A.Y,B.Y]),A.ses,*(np.concatenate([getattr(A,k),getattr(B,k)]) for k in("campana","regla","mercado","clase")))
def curadas(ses):
    F=[]
    for p in sorted(Path("docs/estrategias").glob("*.csv.gz")):
        n=p.name[:-7]
        if n in("IBS_US2","IBS_US2_1555","NOCHE_ARRIBA","IBS_CON_MIEDO","TESOROS_FIN_MES"): continue          # duermen varios días
        d=pd.read_csv(p)
        for m,g in d.groupby("mercado"):
            s=g.groupby("sesion").R_bruto.sum(); s=s[[ME._desc(int(i)) for i in s.index]]
            if len(s)>=60: F.append((dict(campana="curada_"+n,regla=n,mercado=m,clase=ME.CLASE.get(m,"?")),s))
    C=ME.armar(F); Y=np.full((len(C.Y),len(ses)),np.nan,np.float32); i=np.isin(C.ses,ses); Y[:,np.searchsorted(ses,C.ses[i])]=C.Y[:,i]; return ME.Memoria(Y,ses,C.campana,C.regla,C.mercado,C.clase)
def zc(Y,X):
    """z de cada estado (continuo) por estrategia, días con operación."""
    f=np.isfinite(Y).astype(float); y=np.where(f>0,Y,0); k=f.sum(1,keepdims=True).clip(1); y=y-(y.sum(1,keepdims=True)/k)*f; sx=f@X; s2=(f@X**2-sx**2/k).clip(1e-9); sd=np.sqrt((y**2).sum(1,keepdims=True)/k); z=(y@X)/np.sqrt(s2)/np.maximum(sd,1e-9); return np.where(s2>10,z,np.nan)
def quita(Y,Z,K,m,nc=5):
    """Saca de Y y de Z lo que explican los ejes conocidos (componentes de miedo, tendencia e índices), estimado sólo con los días m."""
    c=K-K[m].mean(0); U=np.linalg.svd(c[m]/(c[m].std(0)+1e-9),full_matrices=False)[2][:nc]; P=(c/(c[m].std(0)+1e-9))@U.T; P=np.c_[np.ones(len(P)),P/P[m].std(0)]
    Zr=Z-P@np.linalg.lstsq(P[m],Z[m],rcond=None)[0]; Yr=np.full_like(Y,np.nan)
    for i in range(len(Y)):
        f=np.isfinite(Y[i])&m
        if f.sum()<60: continue
        b=np.linalg.solve(P[f].T@P[f]+np.diag([0]+[20]*nc),P[f].T@Y[i,f]); Yr[i]=Y[i]-P@b
    return Yr,Zr
def pred_c(M,Y,Z,m):
    a=M.ses//10000; u=np.unique(a[m]); G=h=0
    for s in range(6):
        p=np.random.default_rng(s).permutation(u); H=(m&np.isin(a,p[::2]),m&np.isin(a,p[1::2])); zz=[zc(Y[:,x],Z[x]) for x in H]
        for k in(0,1): q=RE.vecinas(zz[k],Y[:,H[k]],Z[H[k]],M); ok=np.isfinite(zz[0])&np.isfinite(zz[1]); G=G+q[ok].T@q[ok]; h=h+q[ok].T@zz[1-k][ok]
    w=np.linalg.solve(G+np.eye(6)*np.trace(G)/6*.05,h); z=zc(Y[:,m],Z[m]); q=RE.vecinas(z,Y[:,m],Z[m],M); ok=np.isfinite(z); e=lambda x:x/x[ok].std(); return q[...,1:5]@w[1:5],e(np.nan_to_num(z))+e(q@w)
def uno(x):
    M,C,N,Z,con,c,g=x; Z=np.roll(Z,g,axis=0); m=RE.CORTES[c](M.ses//10000); n=len(M.Y); z2=RE.medir(M.Y[:,~m],Z[~m]); z1=RE.medir(M.Y[:,m],Z[m]); ok=np.isfinite(z1)&np.isfinite(z2); o=dict(g=g,corte=c); cc=lambda a,b,k:np.corrcoef(a[k],b[k])[0,1]
    for nom,T in(("base",M),("+curadas",une(M,C)),("+811 nuevas",une(M,N))):
        if g and nom!="base" and g%2: continue
        p=RE.predecir(T,Z,m); o[nom+" ajena"]=cc(p["ajena"][:n],z2,ok); o[nom+" mezcla"]=cc(p["mezcla"][:n],z2,ok)
        if nom=="+curadas": zc2=RE.medir(C.Y[:,~m],Z[~m]); k=np.isfinite(zc2)&np.isfinite(p["propia"][n:]); o["curadas: ajena"]=cc(p["ajena"][n:],zc2,k); o["curadas: propia"]=cc(p["propia"][n:],zc2,k); o["curadas: mezcla"]=cc(p["mezcla"][n:],zc2,k)
    T=une(M,C); Yr,Zr=quita(T.Y,Z[:,~con],Z[:,con],m); a,mz=pred_c(T,Yr,Zr,m); zr=zc(Yr[:,~m],Zr[~m]); k=np.isfinite(zr)&np.isfinite(a)&np.isfinite(mz); o["sin lo conocido: ajena"]=cc(a,zr,k); o["sin lo conocido: mezcla"]=cc(mz,zr,k); return o
if __name__=="__main__":
    R0=Path(".").resolve(); M,h,_=ME.cargar(R0); Z,fam=NE.cargar(R0); i=np.isin(M.ses,Z.index); M=ME.Memoria(M.Y[:,i],M.ses[i],M.campana,M.regla,M.mercado,M.clase); Zm=Z.loc[M.ses].to_numpy(float)
    con=np.array([fam[k] in("MIEDO","TENDENCIA") or k.startswith("INDICES.") for k in Z]); print("estados conocidos",con.sum(),"resto",(~con).sum())
    f,R=pickle.load(open(SC/"ronda.pkl","rb")); N,_=RN.nuevas([(a,b,d.assign(costo=0*d.costo)) for a,b,d in R],M.ses,"nuevas"); C=curadas(M.ses); print("curadas",C.Y.shape)
    G=np.random.default_rng(9).choice(np.arange(60,len(Zm)-60),16,replace=False)
    with ProcessPoolExecutor(4) as ex: d=pd.DataFrame(ex.map(uno,[(M,C,N,Zm,con,c,int(g)) for g in(0,*G) for c in RE.CORTES]))
    a=d[d.g==0].set_index("corte").drop(columns="g").T; a["media"]=a.mean(axis=1); q=d.drop(columns="corte").groupby("g").mean(); a["gem_media"]=q.loc[q.index>0].mean(); a["gem_max"]=q.loc[q.index>0].max(); print(a.round(4).to_string())
