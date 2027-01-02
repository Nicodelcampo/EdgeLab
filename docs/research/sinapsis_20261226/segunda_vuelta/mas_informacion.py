# K68: excluye — las series vienen de la tabla de sesiones ajustada y sólo se usan pares contiguos.
"""Estados nuevos (opciones, anuncios), peso por familia y pocos ejes. Sólo mejora lo último. Uso: mas_informacion.py <carpeta temporal>. Sólo DESC."""
import sys; from pathlib import Path; import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from edgelab import noticias
from edgelab.sinapsis import memoria as ME, neuronas as NE, red as RE
def extra(ses):
    t=pd.to_datetime(ses.astype(str)); o=pd.read_csv("config/series/opciones_diarias.csv"); o.index=pd.to_datetime(o.pop("fecha").astype(str)); D={}; F={}
    for c in o:
        for n,x in((c,o[c].dropna()),(c+"_salto",o[c].dropna().diff(3).dropna())):
            p=NE.puesto(x); k=np.searchsorted(p.index.to_numpy(),t.to_numpy(),side="left")-1; v=p.to_numpy()[np.maximum(k,0)].copy(); v[(k<0)|((t.to_numpy()-p.index.to_numpy()[np.maximum(k,0)])/np.timedelta64(1,"D")>5)]=np.nan
            D[n+"+"]=np.nan_to_num(v)>.5; D[n+"-"]=np.nan_to_num(v)<-.5; F[n+"+"]=F[n+"-"]="OPCIONES"
    c=noticias.cargar(); q=c.ts_utc.dt.tz_convert("America/New_York"); f=(q.dt.year*10000+q.dt.month*100+q.dt.day).to_numpy()
    for e in("CPI","PPI","NFP_EMPLOYMENT_SITUATION","RETAIL_SALES","ISM_MANUFACTURING_PMI","ISM_SERVICES_PMI","GDP_RELEASE","JOLTS","FOMC_MINUTES","PCE_PERSONAL_INCOME_OUTLAYS"):
        h=np.isin(ses,f[(c.evento==e).to_numpy()]); D["hoy_"+e]=h; D["vispera_"+e]=np.r_[h[1:],False]; F["hoy_"+e]=F["vispera_"+e]="ANUNCIOS"
    v=pd.read_parquet("data/m1nt8/us_market_events_calendar_2006_2026.parquet"); g=pd.to_datetime(v.index).strftime("%Y%m%d").astype(int); D["vix_vence"]=np.isin(ses,g[v.is_vix_expiry.to_numpy(bool)]); F["vix_vence"]="ANUNCIOS"
    return pd.DataFrame({k:np.asarray(x,np.float32) for k,x in D.items()},index=ses),F
def uno(x):
    M,Z,fam,viejo,c,g=x; Z=np.roll(Z,g,axis=0); m=RE.CORTES[c](M.ses//10000); o=dict(g=g,corte=c); cc=lambda a,b:np.corrcoef(a,b)[0,1]
    z2=RE.medir(M.Y[:,~m],Z[~m]); p=RE.predecir(M,Z[:,viejo],m); ok=np.isfinite(p["propia"])&np.isfinite(z2[:,viejo]); o["1 actual"]=cc(p["mezcla"][ok],z2[:,viejo][ok])
    P=RE.predecir(M,Z,m); a=np.isfinite(P["propia"])&np.isfinite(z2); mz=P["mezcla"]; o["2 más estados, mismas celdas"]=cc(mz[:,viejo][ok],z2[:,viejo][ok])
    for f in sorted(set(fam)): k=a&(fam==f)[None]; o["familia "+f]=cc(mz[k],z2[k])
    # peso por familia y suavizado de rango bajo, aprendidos partiendo los años de entrenamiento
    y=M.ses//10000; u=np.unique(y[m]); num=dict.fromkeys(set(fam),0.); den=dict.fromkeys(set(fam),0.); RK=(1,2,4,8); sc=dict.fromkeys((0,)+RK,0.)
    def bajo(A,ok,r): U,s,V=np.linalg.svd(np.where(ok,A,0),full_matrices=False); return (U[:,:r]*s[:r])@V[:r]
    for s in range(2):
        q=np.random.default_rng(100+s).permutation(u); h=m&np.isin(y,q[::2]); 
        for i,j in((h,m&~h),(m&~h,h)):
            e=RE.predecir(M,Z,i); w=RE.medir(M.Y[:,j],Z[j]); t=np.isfinite(e["propia"])&np.isfinite(w)
            for f in num: k=t&(fam==f)[None]; num[f]+=(e["mezcla"][k]*w[k]).sum(); den[f]+=(e["mezcla"][k]**2).sum()
            sc[0]+=cc(e["mezcla"][t],w[t])
            for r in RK: sc[r]+=cc(bajo(e["mezcla"],np.isfinite(e["propia"]),r)[t],w[t])
    b=np.array([max(num[f]/den[f],0) for f in fam]); X=mz*b; o["3 peso por familia"]=cc(X[a],z2[a]); o["3b sin peso, mismas celdas"]=cc(mz[a],z2[a]); o["3 en las celdas de 1"]=cc(X[:,viejo][ok],z2[:,viejo][ok])
    r=max(sc,key=sc.get); o["4 rango elegido"]=r; Y=mz if r==0 else bajo(mz,np.isfinite(P["propia"]),r); o["4 rango bajo"]=cc(Y[a],z2[a]); o["4 en las celdas de 1"]=cc(Y[:,viejo][ok],z2[:,viejo][ok])
    if g==0: print(c,{f:round(num[f]/den[f],3) for f in num},{k:round(v/4,3) for k,v in sc.items()},flush=True)
    return o
if __name__=="__main__":
    R=Path(".").resolve(); M,_,_=ME.cargar(R); Z,fam=NE.cargar(R); i=np.isin(M.ses,Z.index); M=ME.Memoria(M.Y[:,i],M.ses[i],M.campana,M.regla,M.mercado,M.clase); Z=Z.loc[M.ses]; E,F=extra(M.ses); T=pd.concat([Z,E],axis=1); fm=np.array([{**fam,**F}[k] for k in T]); v=np.arange(T.shape[1])<Z.shape[1]; print(T.shape,E.mean().round(3).to_dict())
    G=np.random.default_rng(9).choice(np.arange(60,len(Z)-60),8,replace=False)
    with ProcessPoolExecutor(4) as ex: d=pd.DataFrame(ex.map(uno,[(M,T.to_numpy(float),fm,v,c,int(g)) for g in(0,*G) for c in RE.CORTES]))
    a=d[d.g==0].set_index("corte").drop(columns="g").T; a["media"]=a.mean(axis=1); q=d.drop(columns="corte").groupby("g").mean(); a["gem_media"]=q.loc[q.index>0].mean(); a["gem_max"]=q.loc[q.index>0].max(); print(a.round(3).to_string())
