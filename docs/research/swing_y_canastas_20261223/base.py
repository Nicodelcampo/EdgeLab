import sys,os,numpy as np,pandas as pd; sys.path.insert(0,'E:/EdgeLab-sistema'); from edgelab.forja.datos import particion; from edgelab import costos as K
AQ='E:/EdgeLab-turnos/swing_20261223/'; Q={**pd.read_pickle(AQ+'p1.pkl'),**pd.read_pickle(AQ+'p2.pkl')}
US=['ES','NQ','YM','RTY','EMD']; EU=['D_DEUIDXEUR','D_FRAIDXEUR','D_GBRIDXGBP']; AS=['D_JPNIDXJPY','D_HKGIDXHKD','NKD']; MIC=dict(ES='MES',NQ='MNQ',YM='MYM',RTY='M2K',GC='MGC',CL='MCL')
def costo(m):
    for q in (MIC.get(m,m),m):
        try: return K.friccion_rt_puntos(q,'base')
        except Exception: pass
    return None
FE=np.unique(np.concatenate([Q[m].ses.to_numpy() for m in ('ES','NQ','6E','GC')])); PA=particion(FE); YM_=FE//100; N=len(FE); DIA=pd.to_datetime(FE.astype(str))
class M: pass
def cargar(m):
    x=M(); e=Q[m].set_index('ses').reindex(FE); x.m=m; x.ok=e.c1555.notna().to_numpy(); s=e.salto.fillna(0).to_numpy(); mi=e.get('salto_min',pd.Series(0,e.index)).fillna(0).to_numpy(); x.e=e
    acu=np.cumsum(s); en_h=mi<=10                                  # serie ajustada: a cada precio se le resta el salto acumulado
    adj=lambda c,desp=0: e[c].to_numpy(float)-acu
    x.c=adj('c1555'); x.o=adj('o930'); x.ap=np.where((s!=0)&~en_h,e.ap.to_numpy(float)-(acu-s),adj('ap')); x.fin=adj('fin'); x.hd,x.ld,x.c1530,x.c1200=[adj(k) for k in('hd','ld','c1530','c1200')]
    r=(e.hi-e.lo).where(s==0); x.atr=r.rolling(20,min_periods=12).mean().to_numpy(); x.atr1=pd.Series(x.atr).shift(1).to_numpy()
    x.ibs=(x.c-x.ld)/np.maximum(x.hd-x.ld,1e-9); x.px=e.c1555.to_numpy(float); x.vol=e.vd.to_numpy(float); k=costo(m); x.k=np.full(N,k) if k else .02*np.nan_to_num(x.atr); return x
X={m:cargar(m) for m in Q}
v=pd.read_parquet('E:/EdgeLab-rev1206/data/m1nt8/cboe_volatility_daily.parquet'); v.index=pd.DatetimeIndex(v.index if isinstance(v.index,pd.DatetimeIndex) else v['date']); v=v[v.index<'2026-10-01'][[c for c in v if c.endswith('_close')]]; V=v.set_axis(v.index.strftime('%Y%m%d').astype(int)); V=V[~V.index.duplicated()].reindex(FE)      # cierre 16:15 del mismo dia: sirve para entrar 18:05
mov=lambda x,n,f='mean':getattr(pd.Series(x).rolling(n,min_periods=max(2,n*2//3)),f)().to_numpy(); prev=lambda x,k=1:pd.Series(x).shift(k).to_numpy(); pct=lambda x,n=250:pd.Series(x).rolling(n,min_periods=60).rank(pct=True).to_numpy()
t=lambda z:np.nanmean(z)/(np.nanstd(z,ddof=1)+1e-12)*np.sqrt(np.sum(np.isfinite(z)))
DES=PA>0; U=np.unique(YM_[DES]); ET=np.array([PA[YM_==u].max()==1 if (PA[YM_==u]==1).any() else False for u in U]); IU=np.searchsorted(U,YM_)
def mes(z): r=np.zeros(len(U)); k=DES&np.isfinite(z); np.add.at(r,IU[k],z[k]); return r
def sh(z,sel=None): m=mes(z); m=m if sel is None else m[sel]; return m.mean()/(m.std(ddof=1)+1e-12)*12**.5
R18=U>=201800
