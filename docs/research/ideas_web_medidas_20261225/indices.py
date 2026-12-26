"""Índices: área de ruido (36 variantes), ruptura de apertura ±k con espera de 5 minutos (24), lunes con cripto agitado (6) y lunes con VIX en contango (2). Costo de micro. Uso: PYTHONPATH=. python indices.py <salida.pkl>"""
import sys,os,warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from numba import njit
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
from informe import fila,ver
MIC=dict(NQ="MNQ",ES="MES",YM="MYM",RTY="M2K")
@njit(cache=True)
def ruido(X,E,U,L,W,fin,modo):
    """X cierre conocido en cada marca; E precio de la apertura siguiente; U,L bandas; W VWAP. modo 0: sale si cruza max(banda, VWAP); 1: sólo la banda; 2: aguanta al cierre."""
    n,k=X.shape; g=np.full(n,np.nan); c=np.zeros(n)
    for d in range(n):
        if not fin[d]==fin[d] or not U[d,0]==U[d,0]: continue
        g[d]=0.; s=0; p=0.
        for j in range(k):
            x=X[d,j]
            if not (x==x and E[d,j]==E[d,j] and U[d,j]==U[d,j]): continue
            hi,lo=(max(U[d,j],W[d,j]),min(L[d,j],W[d,j])) if modo==0 else (U[d,j],L[d,j]); q=1 if x>hi else -1 if x<lo else 0
            if s!=0:
                if modo==2: sale=False
                elif modo==1: sale=x<U[d,j] if s>0 else x>L[d,j]
                else: sale=x<max(U[d,j],W[d,j]) if s>0 else x>min(L[d,j],W[d,j])
                if sale or q==-s: g[d]+=s*(E[d,j]-p); s=0
            if s==0 and q!=0: s=q; p=E[d,j]; c[d]+=1
        if s!=0: g[d]+=s*(fin[d]-p)
    return g,c
@njit(cache=True)
def apertura(O,H,L,C,o,b,cada,espera,stop,a,z,fin):
    n=O.shape[0]; g=np.full(n,np.nan); c=np.zeros(n)
    for d in range(n):
        if not (o[d]==o[d] and b[d]>0 and fin[d]==fin[d]): continue
        g[d]=0.; s=0; e=-1
        for j in range(a+cada-1,z,1):
            x=C[d,j]
            if s==0:
                if (j-a+1)%cada==0 and x==x and abs(x-o[d])>b[d]:
                    s=1 if x>o[d] else -1
                    if not espera: e=j+1; break
            elif (j-a+1)%5==0:
                x0=C[d,j-5]
                if x==x and x0==x0 and s*(x-x0)<0: e=j+1; break
        if e<0 or e>=z: continue
        while e<z and O[d,e]!=O[d,e]: e+=1
        if e>=z: continue
        p=O[d,e]; r=np.nan
        if stop:
            if s*(p-o[d])<=0: continue
            for j in range(e,z):
                if O[d,j]!=O[d,j]: continue
                if s*(O[d,j]-o[d])<=0: r=O[d,j]; break
                if (L[d,j]<=o[d] if s>0 else H[d,j]>=o[d]): r=o[d]; break
        g[d]=s*((r if r==r else fin[d])-p); c[d]=1
    return g,c
MK=np.arange(600,931,30); SAL={}; F=[]; LUN=[]
bt={}
for k in ("BTCUSDT","ETHUSDT","XRPUSDT"):
    d=pd.read_parquet(f"data/crypto_binance_pit_4h/{k}_4h.parquet"); d.index=pd.to_datetime(d.index if d.index.dtype.kind=="M" else d[[c for c in d if "time" in c.lower() or c=="t"][0]],utc=True).tz_convert(None); h,l=[next(c for c in d if c.lower() in (a,b)) for a,b in (("high","h"),("low","l"))]; d=d[d.index<pd.Timestamp("2026-10-01")]; q=np.log(d[h]/d[l])**2; w=q[(d.index.dayofweek==5)|((d.index.dayofweek==6)&(d.index.hour<20))|((d.index.dayofweek==4)&(d.index.hour>=20))]
    s=w.groupby((w.index+pd.Timedelta(hours=4)).to_period("W-SUN").end_time.normalize()+pd.Timedelta(days=1)).mean(); lg=np.log(s); bt[k]=(lg-lg.shift(1).rolling(26,min_periods=20).mean())/lg.shift(1).rolling(26,min_periods=20).std()
Z=pd.DataFrame(bt).mean(axis=1,skipna=False).dropna(); cv=Q._curva_vix()["VIX3M"]; vx=Q._cboe()["vix_close"]; cont=(vx.reindex(cv.index)/cv).dropna()
for m in MIC:
    M=Q.cargar(m); u=np.asarray(Q.ancho_sesion(M),float); cst=costo_puntos(MIC[m],"base"); ses=M.ses; ok=np.isfinite(u); O,H,L,C=(np.ascontiguousarray(np.asarray(getattr(M,k),float)) for k in "OHLC"); Cf=pd.DataFrame(C).ffill(axis=1).to_numpy(); o=M.primera(M.O,570,5); pc=M.previo(M.ultimo(960,900)); pc=np.where(np.isfinite(pc),pc,o); fin=M.primera(M.O,959,1); fin=np.where(np.isfinite(fin),fin,np.where(np.isfinite(M.C[:,930+360:960+360]).sum(1)>3,M.ultimo(960,940),np.nan))
    X=np.column_stack([Cf[:,t+359] for t in MK]); E=np.column_stack([M.primera(M.O,int(t),4) for t in MK]); V=np.nan_to_num(np.asarray(M.V,float)[:,930:]); P=np.nan_to_num((H+L+C)[:,930:]/3); cv_,cp=V.cumsum(1),(V*P).cumsum(1); W=np.column_stack([cp[:,t-571]/np.maximum(cv_[:,t-571],1) for t in MK])
    mv=np.abs(X/o[:,None]-1); A,B,N={}, {}, {}
    def pon(k,g,c): v=ok&np.isfinite(g); i=ses[v]; B[k]=pd.Series(g[v]/u[v],i); N[k]=pd.Series(c[v],i); A[k]=B[k]-N[k]*cst/u[v]
    for n in (14,60,90):
        sg=pd.DataFrame(mv).shift(1).rolling(n,min_periods=int(n*.7)).mean().to_numpy()
        for f in (.75,1.,1.25,1.5):
            U,D=np.maximum(o,pc)[:,None]*(1+f*sg),np.minimum(o,pc)[:,None]*(1-f*sg)
            for md in (0,1,2): pon((n,f,md),*ruido(X,E,U,D,W,fin,md))
    a,b,n_=(pd.DataFrame(q).fillna(0) for q in (A,B,N)); SAL["ruido",m]=(a,b,n_); F.append(fila("AREA_DE_RUIDO "+m,a,b,n_))
    for md,nm in ((0,"sale banda o VWAP"),(1,"sale banda"),(2,"al cierre")): k=[c for c in a if c[2]==md]; F.append(fila(f"   {m} {nm}",a[k],b[k],n_[k]))
    A,B,N={},{},{}
    for k in (.2,.35,.5):
        for cada in (5,15):
            for es in (False,True):
                for st in (False,True): pon((k,cada,es,st),*apertura(O,H,L,C,o,k*u,cada,es,st,930,955+360,fin))
    a,b,n_=(pd.DataFrame(q).fillna(0) for q in (A,B,N)); SAL["apertura",m]=(a,b,n_); F.append(fila("APERTURA±k "+m,a,b,n_))
    for es in (False,True): k=[c for c in a if c[2]==es]; F.append(fila(f"   {m} "+("espera vela en contra" if es else "sin espera"),a[k],b[k],n_[k]))
    dd=pd.to_datetime(pd.Series(ses.astype(str))); lu=(dd.dt.dayofweek==0).to_numpy(); z=Z.reindex(dd).to_numpy(); hl=M.rango(570,600); rg=hl[0]-hl[1]; A,B,N={},{},{}
    b_=a.mean(axis=1).reindex(ses).to_numpy(); no=n_.mean(axis=1).reindex(ses).to_numpy(); hd=M.rango(570,955); ran=(hd[0]-hd[1])/u
    for nm,q in (("lunes z>=.75",lu&(z>=.75)),("lunes z<.75",lu&(z<.75)),("mar-vie",~lu&(ses>=int(Z.index[0].strftime("%Y%m%d"))))): q=q&np.isfinite(b_); LUN.append(dict(mercado=m,grupo=nm,dias=int(q.sum()),rango_dia=np.nanmean(ran[q]),ruptura_neta=np.nansum(b_[q])/max(np.nansum(no[q]),1),t=Q and np.nanmean(b_[q])/np.nanstd(b_[q])*q.sum()**.5))
    rr=(M.primera(M.O,955,3)-M.primera(M.O,571,3)-cst)/u; ct=Q._de_la_vispera(M,cont)
    for nm,q in (("lunes contango 09:31-15:55",lu&(ct<=1)),("lunes sin contango",lu&(ct>1)),("mar-vie contango",~lu&(ct<=1))): q=q&np.isfinite(rr); x=rr[q]; x2=rr[q&(ses>=20200000)]; LUN.append(dict(mercado=m,grupo=nm,dias=int(q.sum()),rango_dia=np.nanmean(ran[q]),ruptura_neta=x.mean(),t=x.mean()/x.std()*len(x)**.5,desde20=x2.mean()))
    del M
pd.to_pickle(SAL,sys.argv[1]); ver(F); ver(LUN)
