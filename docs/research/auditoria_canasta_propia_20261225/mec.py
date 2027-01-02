"""Diez mecanismos públicos en índices, con la dirección declarada antes. Stop en ATR; decide con velas cerradas y entra en la apertura del minuto siguiente."""
import os,sys,warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from numba import njit
from edgelab.sdk import senales as Q
from edgelab import costos
MIC=dict(NQ="MNQ",ES="MES",YM="MYM",RTY="M2K"); FIN=955
@njit(cache=True)
def ejec(O,H,L,C,u,ent,lad,k,fin):
    n=O.shape[0]; g=np.full(n,np.nan)
    for d in range(n):
        s=lad[d]
        if s==0 or not u[d]>0: continue
        e=-1
        for j in range(ent[d],min(ent[d]+5,fin)):
            if O[d,j]==O[d,j]: e=j; break
        if e<0: continue
        p=O[d,e]; st=p-s*k*u[d]; x=np.nan; ul=p
        for j in range(e,fin):
            if O[d,j]!=O[d,j]: continue
            if j>e and s*(O[d,j]-st)<=0: x=O[d,j]; break
            if (L[d,j]<=st if s>0 else H[d,j]>=st): x=st; break
            ul=C[d,j]
        g[d]=s*((x if x==x else ul)-p)/u[d]
    return g
def cierres(M,a,b,paso):
    """cierres conocidos a los minutos a, a+paso … (el último antes de cada uno)."""
    t=np.arange(a,b+1,paso); return t,np.column_stack([M.ultimo(int(x),max(int(x)-10,-360)) for x in t])
def primera(cond,t):
    """primer instante de decisión con cond != 0 -> (columna de entrada, lado)."""
    j=(cond!=0).argmax(1); s=cond[np.arange(len(cond)),j]; return t[j]+360,s.astype(float)
def ideas(M):
    u=M.S.atr.to_numpy(float); n=len(u); pv=M.previo; h,l=M.rango(570,960); hv,lv=pv(h),pv(l); o=M.primera(M.O,570,5); cv=pv(M.ultimo(960,900)); r=h-l; T,C=cierres(M,600,870,15); fijo=lambda m:np.full(n,m+360)
    vix=Q._de_la_vispera(M,Q._cboe()["vix_close"].dropna()); imp=cv*vix/100/np.sqrt(252); D={}
    h30,l30=M.rango(570,600); f=np.where(C>h30[:,None],1,np.where(C<l30[:,None],-1,0)); f[:,0]=0
    R=pd.Series(r); nr=lambda k:pv((r<=pd.Series(r).rolling(k,min_periods=k).min().to_numpy()+1e-9).astype(float))==1
    h2,l2=pv(hv),pv(lv); D["1 NR4: sigue ruptura 30m"]=primera(f*nr(4)[:,None],T); D["1 NR7: sigue ruptura 30m"]=primera(f*nr(7)[:,None],T)
    D["2 día interior: sigue ruptura 30m"]=primera(f*((hv<h2)&(lv>l2))[:,None],T); D["2 ayer rango > 1,3 ATR: contra ruptura 30m"]=primera(-f*((hv-lv)>1.3*u)[:,None],T)
    ac=lambda b:M.rango(570,b); up=np.column_stack([ac(int(b))[0] for b in T]); dn=np.column_stack([ac(int(b))[1] for b in T]); m=.05*u[:,None]; den=(o<hv)&(o>lv)
    D["3 falla del extremo de ayer"]=primera(np.where((up>hv[:,None]+m)&(C<hv[:,None]),-1,np.where((dn<lv[:,None]-m)&(C>lv[:,None]),1,0))*den[:,None],T)
    D["4 rompe y sostiene el extremo de ayer"]=primera(np.where(C>hv[:,None]+m,1,np.where(C<lv[:,None]-m,-1,0))*den[:,None],T)
    for k in (.75,1.,1.25): z=(C-cv[:,None])/imp[:,None]; D[f"5 pasa {k} movimientos implícitos: en contra"]=primera(np.where(z>k,-1,np.where(z<-k,1,0)),T)
    gap=(o-cv)/u; e9=fijo(571)
    D["6 salto chico 0,1-0,35: se cierra"]=(e9,-np.sign(gap)*((abs(gap)>.1)&(abs(gap)<.35))); D["6 salto grande >0,5: sigue"]=(e9,np.sign(gap)*(abs(gap)>.5))
    V=np.nansum(M.V[:,930:960],1); rv=V/pd.Series(V).shift(1).rolling(20,min_periods=10).mean().to_numpy(); c10=M.ultimo(600); d30=np.sign(c10-o)
    D["7 volumen inicial >1,3: sigue"]=(fijo(601),d30*(rv>1.3)*(abs(c10-o)>.1*u)); D["7 volumen inicial <0,8: en contra"]=(fijo(601),-d30*(rv<.8)*(abs(c10-o)>.1*u))
    hm,lm=M.rango(690,810); w=(hm-lm)/u; ang=w<pd.Series(w).shift(1).rolling(60,min_periods=30).quantile(.4).to_numpy(); T2,C2=cierres(M,825,900,15); D["8 mediodía angosto: sigue ruptura"]=primera(np.where(C2>hm[:,None],1,np.where(C2<lm[:,None],-1,0))*ang[:,None],T2)
    c1130=M.ultimo(690); x=(c1130-o)/u; D["9 cierre de Europa 11:30: en contra >0,4"]=(fijo(691),-np.sign(x)*(abs(x)>.4)); D["9 cierre de Europa 11:30: a favor >0,4"]=(fijo(691),np.sign(x)*(abs(x)>.4))
    return {k:(np.asarray(a,np.int64),np.nan_to_num(np.asarray(b,float))) for k,(a,b) in D.items()},u
t=lambda x:x.mean()/x.std()*len(x)**.5 if len(x)>15 else np.nan
if __name__=="__main__":
    Z={}; MM={m:Q.cargar(m) for m in MIC}; nd={m:np.isfinite(M.S.atr.to_numpy(float)) for m,M in MM.items()}
    for m,M in MM.items():
        D,u=ideas(M); fr=costos.friccion_rt_puntos(MIC[m])
        for k,(e,s) in D.items():
            for st in (.3,.6):
                g=ejec(M.O,M.H,M.L,M.C,u,e,s,st,FIN+360); Z[k,st,m]=pd.DataFrame(dict(g=g,n=g-fr/u),index=M.ses).dropna()
    # 10: par fuerte contra débil, NQ-ES
    a,b=MM["NQ"],MM["ES"]; c=np.intersect1d(a.ses,b.ses); ia,ib=np.searchsorted(a.ses,c),np.searchsorted(b.ses,c); q=lambda M,i,x:(x/M.S.atr.to_numpy(float))[i]
    for corte in (600,630,690):
        for lado,nom in ((1,"sigue"),(-1,"se cierra")):
            z=q(a,ia,a.ultimo(corte)-a.primera(a.O,570,5))-q(b,ib,b.ultimo(corte)-b.primera(b.O,570,5)); s=np.sign(z)*(abs(z)>.12)*lado; g=s*(q(a,ia,a.ultimo(955)-a.primera(a.O,corte+1,5))-q(b,ib,b.ultimo(955)-b.primera(b.O,corte+1,5))); co=q(a,ia,np.full(len(a.ses),costos.friccion_rt_puntos("MNQ")))+q(b,ib,np.full(len(b.ses),costos.friccion_rt_puntos("MES"))); k=(s!=0)&np.isfinite(g); Z[f"10 par NQ-ES {corte}: {nom}",0,"PAR"]=pd.DataFrame(dict(g=g[k],n=(g-co)[k]),index=c[k])
    pd.to_pickle(Z,os.path.dirname(os.path.abspath(__file__))+"/mec.pkl")
    orb=pd.read_csv("docs/research/canasta_propia_intradia_20261225/SERIE_DIARIA_ORB.csv").set_index("fecha").neto; malo=orb[orb<0].index; F=[]
    N20=(nd["NQ"]&(MM["NQ"].ses>=20200101)).sum()/21
    for (k,st) in dict.fromkeys((k,s) for k,s,_ in Z):
        X=pd.DataFrame({m:Z[k,st,m].n for m in (*MIC,"PAR") if (k,st,m) in Z}); G=pd.DataFrame({m:Z[k,st,m].g for m in X}); B=X.index>=20200101; d=X.mean(1); y=X.index//10000; o=orb.reindex(X.index)
        F.append((k,st,round(X[B].count().sum()/N20,1),round(B.sum()/N20,1),np.nanmean(G[B]),np.nanmean(X[B]),t(d[B]),t(d[B&(y%2==0)]),t(d[B&(y%2==1)]),t(d[~B]),(X[B].mean()>0).sum(),(d[B].groupby(y[B]).mean()>0).sum(),d[B].corr(o.fillna(0)[B]),d[X.index.isin(malo)].mean(),t(X["NQ"][B].dropna()) if "NQ" in X else np.nan))
    pd.set_option("display.width",260); print(pd.DataFrame(F,columns="idea stop ops_mes dias_mes bruto neto t t_par t_impar t_antes merc+ años+ corr_ORB neto_dias_malos_ORB t_NQ".split()).round(3).to_string(index=False))
