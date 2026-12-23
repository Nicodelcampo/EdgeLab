"""Motor de minutos: entrada a mercado o con limite, stop, objetivo y salida por hora. Todo en ATR20 previo. Solo se miden sesiones DESC."""
import numpy as np,pandas as pd,numba as nb,functools,warnings; warnings.filterwarnings('ignore')
from edgelab import holdout,costos
MIC=dict(NQ='MNQ',ES='MES',YM='MYM',RTY='M2K',GC='MGC',CL='MCL'); R='E:/EdgeLab-rev1206/data/'; REPO='E:/EdgeLab-sistema/'
t=lambda s:((int(s[:2])-18)%24)*60+int(s[2:])
@nb.njit(cache=True)
def sim(A,e,s,x,st,tg,lim,ex,tk,atr):
    n=len(e); g=np.full(n,np.nan)
    for d in range(n):
        if s[d]==0 or e[d]<0 or e[d]>=1379 or not atr[d]>0: continue
        L=s[d]; a=atr[d]; X=min(x[d],1380); j=e[d]; ent=np.nan
        if np.isnan(lim[d]):
            while j<min(e[d]+5,X) and np.isnan(A[d,j,0]): j+=1
            if j>=min(e[d]+5,X): continue
            ent=A[d,j,0]
        else:
            r=np.nan
            for q in range(e[d]-1,max(e[d]-90,-1),-1):
                if not np.isnan(A[d,q,3]): r=A[d,q,3]; break
            if np.isnan(r): continue
            pl=r-L*lim[d]*a; E=min(ex[d],X)
            while j<E:
                if not np.isnan(A[d,j,3]):
                    if L*(A[d,j,0]-pl)<0: ent=A[d,j,0]; break           # abre del otro lado: llena a la apertura
                    if (L>0 and A[d,j,2]<=pl-tk) or (L<0 and A[d,j,1]>=pl+tk): ent=pl; break
                j+=1
            if np.isnan(ent): continue
        S=ent-L*st[d]*a; Tg=ent+L*tg[d]*a; u=np.nan; f=np.nan
        for k in range(j,X):
            if np.isnan(A[d,k,3]): continue
            o,h,l,c=A[d,k,0],A[d,k,1],A[d,k,2],A[d,k,3]; u=c
            if (L>0 and l<=S) or (L<0 and h>=S): f=S if k==j or L*(o-S)>0 else o; break
            if k>j and ((L>0 and h>=Tg+tk) or (L<0 and l<=Tg-tk)): f=Tg; break
        if np.isnan(f): f=u
        if not np.isnan(f): g[d]=L*(f-ent)/a
    return g
class Mer:
    def __init__(z,i):
        z.i=i; z.A=np.load(f'm1/{i}.npy'); z.ses=np.load(f'm1/{i}_ses.npy'); z.n=len(z.ses); z.q=pd.to_datetime(z.ses.astype(str)); c=z.A[:,:,3]
        P=pd.DataFrame(c).ffill(axis=1).to_numpy(); o=pd.DataFrame(z.A[:,:60,0]).bfill(axis=1).to_numpy()[:,0]; z.P=np.c_[o,P].astype('float64'); z.P[:,1:]=np.where(np.isnan(z.P[:,1:]),z.P[:,:1],z.P[:,1:])
        z.hi=np.nanmax(z.A[:,:,1],1); z.lo=np.nanmin(z.A[:,:,2],1); rg=pd.Series((z.hi-z.lo).astype(float)); z.rg=rg; z.atr=rg.shift(1).rolling(20).mean().to_numpy(); z.r=(z.P[:,-1]-z.P[:,0])/z.atr
        z.ibs=(z.P[:,-1]-z.lo)/(z.hi-z.lo); z.desc=holdout.mascara_a5_desc(z.ses)&np.isfinite(z.atr)&(z.ses>=20080101); z.w=z.q.dayofweek.to_numpy()
        if i[0]=='D':
            b=np.load(f'../matriz2/barras/{i}.npz'); sp=pd.DataFrame(b['A'][:,:,4]).rolling(20,min_periods=5).median().shift(1); sp.index=b['ses']; z.sp=sp.reindex(z.ses).to_numpy(); z.tk=z.P[-1,0]*1e-5
        else: z.k=costos.friccion_rt_puntos(MIC.get(i,i),'base'); m=MIC.get(i,i); z.tk=costos.tick_size(m); z.kc=costos.comision_rt_usd(m)/costos.tick_value_usd(m)*z.tk
    def costo(z,e,pas):
        if z.i[0]=='D': s=z.sp[np.arange(z.n),np.clip(np.where(e<0,0,e)//15,0,91)]; k=.00006*z.P[:,0]; return (1.25*s*(.5 if pas else 1)+k)/z.atr
        return ((z.kc+(z.k-z.kc)*.5) if pas else z.k)/z.atr*np.ones(z.n)
    def at(z,m): m=np.broadcast_to(np.asarray(m),(z.n,)); return np.where((m>=0)&(m<=1380),z.P[np.arange(z.n),np.clip(m,0,1380)],np.nan)
    def mv(z,a,b): return (z.at(b)-z.at(a))/z.atr
    def ext(z,a,b): return np.nanmax(z.A[:,a:b,1],1).astype(float),np.nanmin(z.A[:,a:b,2],1).astype(float)
    def vol(z,a,b): return np.nansum(z.A[:,a:b,4],1).astype(float)
    def prev(z,x,k=1): return pd.Series(np.asarray(x,float)).shift(k).to_numpy()
    def rel(z,x,n=60): v=pd.Series(np.asarray(x,float)); return (v/v.shift(1).rolling(n,min_periods=20).median()).to_numpy()
    def z_(z,x,n=250): v=pd.Series(np.asarray(x,float)); m=v.shift(1).rolling(n,min_periods=60); return ((v-m.mean())/m.std()).to_numpy()
@functools.lru_cache(4)
def M(i): return Mer(i)
@functools.lru_cache(None)
def serie(i,que):     # serie liviana de otro mercado, por sesion
    z=M(i); a=que.split('|'); v={'mv':lambda:z.mv(int(a[1]),int(a[2])),'ibs':lambda:z.prev(z.ibs),'r1':lambda:z.prev(z.r),'cierre':lambda:z.prev(z.P[:,-1])}[a[0]](); return pd.Series(v,z.ses)
def de(X,i,que): return serie(i,que).reindex(X.ses).to_numpy()
sg=lambda x,u=0.: np.where(np.abs(x)>u,np.sign(np.nan_to_num(x)),0)
si=lambda c,l=1: np.where(np.asarray(c,bool),l,0)
# calendarios y datos externos -------------------------------------------------
@functools.lru_cache(None)
def _ev():
    d=pd.read_csv(REPO+'config/noticias/calendario_usd_tier1.csv'); d['l']=pd.to_datetime(d.ts_utc,utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None)+pd.Timedelta('6h'); d['s']=d.l.dt.strftime('%Y%m%d').astype(int); d['m']=d.l.dt.hour*60+d.l.dt.minute; return d
def ev(X,*n):
    d=_ev(); d=d[d.evento.isin(n)&(d.m<1380)].groupby('s').m.first(); return d.reindex(X.ses).fillna(-1).astype(int).to_numpy()
def hora(X,tz,h,m=0): 
    u=(X.q+pd.Timedelta(hours=h,minutes=m)).tz_localize(tz).tz_convert('America/New_York').tz_localize(None)+pd.Timedelta('6h'); return (u.hour*60+u.minute).to_numpy()
@functools.lru_cache(None)
def _cal():
    s=pd.to_datetime(np.load('m1/ES_ses.npy').astype(str)); b=pd.bdate_range('2007-06-01','2026-12-31'); s=b
    ym=s.year*100+s.month; u=pd.Series(1,s); return pd.DataFrame(dict(a=u.groupby(ym).cumsum(),b=u[::-1].groupby(ym[::-1]).cumsum()[::-1]))
def nm(X): return _cal().a.reindex(X.q).to_numpy()
def fm(X): return _cal().b.reindex(X.q).to_numpy()
@functools.lru_cache(None)
def _cb(): 
    v=pd.read_parquet(R+'m1nt8/cboe_volatility_daily.parquet'); v=v[v.index<'2026-10-01']; d=pd.read_csv(R+'dix/DIX_squeezemetrics_20261212.csv',parse_dates=['date']).set_index('date'); d=d[d.index<'2026-10-01']; return v.join(d[['dix','gex']],how='left')
def cb(X,f,hoy=False):
    v=_cb(); x=f(v); j=np.searchsorted(v.index.to_numpy(),X.q.to_numpy(),side='left')-1+(1 if hoy else 0); j=np.clip(j,0,len(v)-1); o=x.to_numpy(float)[j]
    if hoy: o=np.where(v.index.to_numpy()[j]==X.q.to_numpy(),o,np.nan)
    return np.where(j<1,np.nan,o)
@functools.lru_cache(None)
def _etf(k): d=pd.read_parquet(R+f'fabrica_primas_prop_v2/{k}.parquet').c; return d[d.index<'2026-10-01']
def etf(X,f,*ks):
    d=pd.concat([_etf(k) for k in ks],axis=1,keys=ks).dropna(); x=f(d); j=np.searchsorted(d.index.to_numpy(),X.q.to_numpy(),side='left')-1; return np.where(j<0,np.nan,x.to_numpy(float)[np.clip(j,0,len(d)-1)])
@functools.lru_cache(None)
def _sub(): d=pd.read_csv(REPO+'docs/research/literatura_subasta_tesoro_20261211/SUBASTAS_TESORO_CUPON.csv'); d['s']=d.auction_date.str.replace('-','').astype(int); return d
def sub(X,lo=0,hi=99): d=_sub(); return np.isin(X.ses,d.s[(d.plazo_anios>=lo)&(d.plazo_anios<=hi)])
COD={'6E':'099741','6B':'096742','6J':'097741','GC':'088691','SI':'084691','HG':'085692','CL':'067651','NG':'023651','ZN':'043602','ZB':'020601','ES':'13874A','NQ':'209742'}
@functools.lru_cache(None)
def _cot(): d=pd.read_csv(REPO+'docs/research/sqx_catalogo_20261117/datos/COT_LEGACY_CFTC.csv.gz',dtype={'cftc_contract_market_code':str}); d['f']=pd.to_datetime(d.report_date_as_yyyy_mm_dd)+pd.Timedelta('6D'); return d
def cot(X,f):   # informe del martes, publicado el viernes: se usa desde el lunes siguiente
    d=_cot(); d=d[d.cftc_contract_market_code==COD.get(X.i,'x')].sort_values('f')
    if len(d)<150: return np.full(X.n,np.nan)
    x=f(d).to_numpy(float); j=np.searchsorted(d.f.to_numpy(),X.q.to_numpy(),side='right')-1; return np.where(j<0,np.nan,x[np.clip(j,0,len(d)-1)])
@functools.lru_cache(None)
def _btc():
    import pyarrow.parquet as pq,pyarrow.compute as pc; f=R+'crypto_binance_um_1m/BTCUSDT_1m.parquet'; d=pd.read_parquet(f); tc=[c for c in d if 'time' in c.lower() or 'ts' in c.lower()]; x=d[tc[0]] if tc else d.index.to_series()
    x=pd.to_datetime(x,unit='ms',utc=True) if np.issubdtype(np.asarray(x).dtype,np.number) else pd.to_datetime(x,utc=True); c=pd.Series(d['close'].to_numpy(float),pd.DatetimeIndex(x).tz_convert('America/New_York').tz_localize(None)); return c[c.index<'2026-09-30'].sort_index()
def btc(X,ha,hb):   # retorno de BTC entre dos momentos relativos a las 00:00 del dia de sesion (horas)
    c=_btc(); g=lambda h:c.reindex(c.index[~c.index.duplicated()][np.clip(np.searchsorted(c.index[~c.index.duplicated()].to_numpy(),(X.q+pd.Timedelta(hours=h)).to_numpy())-1,0,None)]).to_numpy()
    c=c[~c.index.duplicated()]; k=lambda h:np.searchsorted(c.index.to_numpy(),(X.q+pd.Timedelta(hours=h)).to_numpy())-1; a,b=k(ha),k(hb); v=c.to_numpy(); return np.where((a>10)&(X.q<=c.index[-1]),v[np.clip(b,0,None)]/v[np.clip(a,0,None)]-1,np.nan)
# medicion -----------------------------------------------------------------------
IDEAS=[]
def I(fam,nombre,mk,ps,fn): IDEAS.append(dict(n=len(IDEAS)+1,fam=fam,nombre=nombre,mk=mk,ps=ps,fn=fn))
def tt(v): return v.mean()/v.std()*len(v)**.5 if len(v)>20 and v.std()>0 else np.nan
def corre(X,o,k=0):
    n=X.n; b=lambda v,d:np.broadcast_to(np.asarray(d if v is None else v),(n,)).copy(); rr=lambda a:np.roll(a,k) if k else a
    e=rr(b(o.get('e'),0)).astype('int64'); s=rr(np.nan_to_num(b(o['s'],0).astype(float))).astype('int64'); x=rr(b(o.get('x'),t('1555'))).astype('int64'); st=rr(b(o.get('st'),99.)).astype(float); tg=rr(b(o.get('tg'),99.)).astype(float); lim=rr(b(o.get('lim'),np.nan)).astype(float); ex=rr(b(o.get('ex'),t('1500'))).astype('int64')
    s=np.where(X.desc&np.isfinite(X.atr),s,0); g=sim(X.A,e,s,x,st,tg,lim,ex,X.tk,np.nan_to_num(X.atr)); c=X.costo(e,o.get('lim') is not None); ok=np.isfinite(g)&np.isfinite(c); return X.ses[ok],g[ok],c[ok]
