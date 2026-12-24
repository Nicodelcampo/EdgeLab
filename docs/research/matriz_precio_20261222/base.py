"""Capa precio x estados: reglas base (dia x regla, en ATR20, bruto y costo) y estados causales. Solo filas DESC."""
import sys,numpy as np,pandas as pd,numba as nb,warnings; warnings.filterwarnings('ignore')
from edgelab import holdout,costos
FUT='ES NQ YM RTY EMD NKD GC SI HG CL NG 6E 6B 6J ZN ZB'.split(); MIC=dict(NQ='MNQ',ES='MES',YM='MYM',RTY='M2K',GC='MGC',CL='MCL')
DUK=['D_'+x for x in 'EURUSD GBPUSD USDCHF USDCAD AUDUSD NZDUSD EURJPY EURGBP EURCHF GBPJPY AUDJPY USDMXN DEUIDXEUR FRAIDXEUR GBRIDXGBP EUSIDXEUR JPNIDXJPY HKGIDXHKD AUSIDXAUD BUNDTREUR'.split()]
E=[1,8,16,24,32,36,40,48,56,59,62,64,68,72,78,80,84]; X=[24,36,48,62,72,80,88]; LB=[4,12]
hh=lambda k:f'{(18+k//4)%24:02d}{k%4*15:02d}'
@nb.njit(cache=True)
def rupt(A,t,L,W,x,sm):
    D=A.shape[0]; g=np.full(D,np.nan); lad=np.zeros(D)
    for d in range(D):
        hi=-1e18; lo=1e18; n=0
        for b in range(t-L,t):
            if A[d,b,3]==A[d,b,3]: hi=max(hi,A[d,b,1]); lo=min(lo,A[d,b,2]); n+=1
        if n<L*.7 or hi<=lo: continue
        pos=0; ent=0.; g[d]=0.; st=0.
        for b in range(t,x):
            if A[d,b,3]!=A[d,b,3]: continue
            o,h,l,c=A[d,b,0],A[d,b,1],A[d,b,2],A[d,b,3]
            if pos==0:
                if b>=t+W: break
                u=h>hi; w=l<lo
                if u and w: g[d]=-(hi-lo); lad[d]=1; pos=9; break     # ambas en la vela: se supone lo peor
                if u: pos=1; ent=max(hi,o); st=ent-sm*(hi-lo)
                elif w: pos=-1; ent=min(lo,o); st=ent+sm*(hi-lo)
                if pos: 
                    lad[d]=pos; ult=c
                    if (pos==1 and c<=st) or (pos==-1 and c>=st): g[d]=pos*(st-ent); pos=9; break
            else:
                ult=c
                if (pos==1 and l<=st) or (pos==-1 and h>=st):
                    f=min(st,o) if pos==1 else max(st,o); g[d]=pos*(f-ent); pos=9; break
        if pos==1 or pos==-1: g[d]=pos*(ult-ent)
    return g,lad
def ff(A):
    c=pd.DataFrame(A[:,:,3]).ffill(axis=1).to_numpy(); return np.c_[np.full(len(c),np.nan),c]     # cierre conocido antes de la barra k
def reglas(i):
    z=np.load(f'barras/{i}.npz'); s,A=z['ses'],z['A']; hi=np.nanmax(A[:,:,1],1); lo=np.nanmin(A[:,:,2],1); rg=pd.Series(hi-lo); atr=rg.shift(1).rolling(20).mean().to_numpy()
    C=ff(A); O=A[:,:,0]; sp=A[:,:,4]; px=np.nanmedian(C[:,60:62],1)
    if i in FUT: K=lambda e:costos.friccion_rt_puntos(MIC.get(i,i),'base')/atr
    else:
        sm=pd.DataFrame(sp).rolling(20,min_periods=5).median().shift(1).to_numpy(); K=lambda e:(1.25*sm[:,min(e,91)]+.00006*px)/atr   # spread propio + 0,6 pb de comision
    m=holdout.mascara_a5_desc(s)&np.isfinite(atr)&(s>=20080101); N,G,F=[],[],[]
    def pon(n,g,op,e): N.append(n); G.append((g/atr)[m]); F.append(np.where(op,K(e),0.)[m])
    for e in E:
        if np.isfinite(O[m,e]).mean()<.5: continue
        for x in X:
            if x-e<6 or x-e>50: continue
            r=C[:,x]-O[:,e]; pon(f'LARGO|{hh(e)}|{hh(x)}',r,np.isfinite(r),e)
            for L,nm in [(l,f'{l//4}h') for l in LB if e-l>=0]+[(e,'sesion')]:
                if nm=='sesion' and e<16: continue
                if nm!='sesion' and x not in (min([q for q in X if q-e>=6]),88): continue
                mv=C[:,e]-O[:,e-L]; pon(f'SIGUE{nm}|{hh(e)}|{hh(x)}',np.sign(mv)*r,np.isfinite(r*mv),e)
    for t in (8,24,32,36,56,62,64,68,78):
        for L in (4,8,12,24):
            if t-L<0: continue
            for x in (t+16,88):
                if x>88: continue
                for sm_ in (1.,.5):
                    g,l=rupt(A,t,L,12,x,sm_); pon(f'RUPT{L//4}h|{hh(t)}|{hh(x)}|{sm_}',g,l!=0,t+4)
    return s[m],N,np.array(G,'float32').T,np.array(F,'float32').T
def ctx(i):
    z=np.load(f'barras/{i}.npz'); s,A=z['ses'],z['A']; C=ff(A); c=C[:,91]; o=pd.DataFrame(A[:,:,0]).bfill(axis=1).to_numpy()[:,0]; h=np.nanmax(A[:,:,1],1); l=np.nanmin(A[:,:,2],1)
    d=pd.DataFrame(dict(r=c-o,rg=h-l,ibs=(c-l)/(h-l)),index=s); a=d.rg.rolling(20).mean(); return d,a
def estados(i,s):
    S={}; q=pd.to_datetime(s.astype(str))
    def prev(x): return x.shift(1).reindex(s)      # estado de la sesion anterior de ese mercado
    def met(p,x,uno=False):
        d,a=x; r=d.r/a; S[p+'ayer_sube']=prev(r)>0; S[p+'ayer_baja']=prev(r)<0; S[p+'ayer_sube_fuerte']=prev(r)>.5; S[p+'ayer_baja_fuerte']=prev(r)<-.5
        S[p+'cierre_bajo']=prev(d.ibs)<.2; S[p+'cierre_alto']=prev(d.ibs)>.8
        if uno:
            t=d.r.rolling(20).sum()/a; v=d.rg.rolling(5).mean()/a; S['tend20_sube']=prev(t)>1; S['tend20_baja']=prev(t)<-1; S['tend20_plana']=prev(t).abs()<=1; S['rango_encoge']=prev(v)<.85; S['rango_crece']=prev(v)>1.15
            S['nr7']=prev((d.rg<=d.rg.rolling(7).min()).astype(float))==1; S['ayer_angosto']=prev(d.rg/a)<.7; S['ayer_ancho']=prev(d.rg/a)>1.3
            w=a/a.rolling(250).median(); S['vol_alta']=prev(w)>1.2; S['vol_baja']=prev(w)<.85; u=np.sign(d.r).rolling(3).sum(); S['tres_suben']=prev(u)==3; S['tres_bajan']=prev(u)==-3
            f5=d.r.rolling(5).sum()/a; S['sem_sube']=prev(f5)>.8; S['sem_baja']=prev(f5)<-.8
    met('',CT[i],True)
    for k,n in (('ES','ES_'),('ZN','ZN_'),('6E','EUR_'),('CL','CL_'),('GC','ORO_')):
        if k!=i: met(n,CT[k])
    for k,n in enumerate(('lunes','martes','miercoles','jueves','viernes')): S[n]=pd.Series(q.dayofweek==k,index=s)
    u=pd.Series(q,index=s); cal=pd.bdate_range('2005-12-01','2026-12-31'); ym=cal.year*100+cal.month; n1=pd.Series(1,cal).groupby(ym).cumsum(); n2=pd.Series(1,cal)[::-1].groupby(ym[::-1]).cumsum()
    a=u.map(n1); b=u.map(n2); S['mes_1a3']=a<=3; S['mes_ult3']=b<=3; S['mes_mitad']=(a>=9)&(a<=13); S['sem_opex']=(u.dt.day>=15)&(u.dt.day<=21); S['viernes_nfp']=(u.dt.dayofweek==4)&(u.dt.day<=7)
    for k in range(4): S[f'trim{k+1}']=u.dt.quarter==k+1
    c=pd.read_parquet('E:/EdgeLab-rev1206/data/m1nt8/us_market_events_calendar_2006_2026.parquet'); f=set(pd.DatetimeIndex(c.index[c.is_fomc_statement_day]).normalize()); prox=u.map(lambda t:min([(x-t).days for x in f if x>=t],default=99))
    S['fomc_dia']=u.isin(f); S['fomc_semana_antes']=(prox>=1)&(prox<=5); S['fomc_despues']=u.map(lambda t:any(((t-x).days in (1,2,3)) and x<t for x in f))
    V=pd.read_parquet('E:/EdgeLab-rev1206/data/m1nt8/cboe_volatility_daily.parquet'); V=V[V.index<'2026-10-01']; j=np.searchsorted(V.index.to_numpy(),q.to_numpy(),side='left')-1; g=lambda x:pd.Series(x.to_numpy()[j],index=s)   # cierre CBOE anterior al dia
    v=V.vix_close; S['vix_bajo']=g(v)<15; S['vix_medio']=(g(v)>=15)&(g(v)<22); S['vix_alto']=g(v)>=22; dv=v.pct_change(); S['vix_salta']=g(dv)>.07; S['vix_cae']=g(dv)<-.05
    if 'vix9d_close' in V: S['curva_invertida']=g(V.vix9d_close/v)>1; S['curva_empinada']=g(V.vix9d_close/v)<.85
    return pd.DataFrame({k:np.asarray(x.fillna(False) if hasattr(x,'fillna') else x,bool) for k,x in S.items()},index=s)
CT={}
def carga_ctx(l):
    for k in set(l)|{'ES','ZN','6E','CL','GC'}: CT[k]=ctx(k)
if __name__=='__main__':
    import os,time; l=sys.argv[1:]; carga_ctx(l); os.makedirs('capas',exist_ok=True)
    for i in l:
        t=time.time(); s,N,G,F=reglas(i); S=estados(i,s); np.savez(f'capas/{i}.npz',ses=s,N=np.array(N,dtype="U40"),G=G,F=F,S=S.to_numpy(),sn=np.array(list(S.columns),dtype="U40")); print(i,G.shape,S.shape[1],round(time.time()-t,1),flush=True)
