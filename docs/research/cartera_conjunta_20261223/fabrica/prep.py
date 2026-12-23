"""Resumen compacto por mercado: precio en una grilla de horas (en ATR20 previo), costo por hora y estados previos. Todas las sesiones; la mascara DESC se aplica al medir."""
import os,sys; sys.path.insert(0,'../cien'); D0=os.getcwd(); os.chdir('../cien')
from motor import *; 
H=['1805','1900','2000','2200','0000','0200','0300','0400','0600','0700','0800','0835','0900','0930','1000','1030','1100','1130','1200','1300','1330','1400','1430','1500','1530','1555']
usd=lambda i:-1 if i in('D_USDCAD','D_USDCHF','D_USDMXN') else 1
ses=np.load('m1/ES_ses.npy'); part=int(sys.argv[1]); L=sorted(f[:-4] for f in os.listdir('m1') if f.endswith('.npy') and not f.endswith('_ses.npy'))
for m in L[part::2]:
    X=M(m); u=usd(m); j=pd.Index(X.ses).get_indexer(ses); ok=j>=0; f=lambda a:np.where(ok if a.ndim==1 else ok[:,None],a[np.clip(j,0,None)],np.nan).astype('f4')
    A=X.atr[:,None]; G=np.stack([(X.at(t(h))-X.P[:,0])/X.atr for h in H],1)*u; E=np.stack([(X.at(t(h)+1)-X.P[:,0])/X.atr for h in H],1)*u; C=np.stack([X.costo(np.full(X.n,t(h)),False) for h in H],1)
    if m[0]!='D': v=X.rel(X.vol(0,1380),20)
    else: v=np.full(X.n,np.nan)
    np.savez(f'{D0}/g_{m}.npz',G=f(G),E=f(E),C=f(C),r=f(X.r*u),ibs=f(X.ibs if u>0 else 1-X.ibs),rg=f((X.rg/X.atr).to_numpy()),v=f(v),desc=np.where(ok,X.desc[np.clip(j,0,None)],False),gap=f(np.r_[np.nan,(X.P[1:,0]-X.P[:-1,-1])]/X.atr*u)); print(m,flush=True)
if part==0:
    X=M('ES'); EV={'todos':np.ones(X.n,bool)}
    for k,n in enumerate(['lun','mar','mie','jue','vie']): EV[n]=X.w==k
    a,b=nm(X),fm(X)
    for k in(1,2,3): EV[f'ini{k}']=a==k; EV[f'fin{k}']=b==k
    EV['ini4a7']=(a>=4)&(a<=7); EV['mitad']=(a>=9)&(a<=12); EV['finT']=(b<=2)&X.q.month.isin([3,6,9,12]); dd=X.q.day; EV['venc_vie']=(dd>=15)&(dd<=21)&(X.w==4); lu=X.q-pd.to_timedelta(X.w,unit='D'); EV['sem_venc']=(lu.day>=11)&(lu.day<=17); EV['post_venc']=(lu.day>=18)&(lu.day<=24); EV['venc_vix']=(dd>=15)&(dd<=21)&(X.w==2); EV['sem_roll']=X.q.month.isin([3,6,9,12])&(lu.day>=4)&(lu.day<=10)
    for n,q in dict(cpi=['CPI'],nfp=['NFP_EMPLOYMENT_SITUATION'],ppi=['PPI'],ventas=['RETAIL_SALES'],pce=['PCE_PERSONAL_INCOME_OUTLAYS'],pbi=['GDP_RELEASE','GDP_ADVANCE','GDP_SECOND','GDP_THIRD'],ism=['ISM_MANUFACTURING_PMI','ISM_SERVICES_PMI'],jolts=['JOLTS'],fomc=['FOMC_DECISION'],minutas=['FOMC_MINUTES'],testim=['FED_CHAIR_TESTIMONY']).items(): e=ev(X,*q)>=0; EV[n]=e; EV['pre_'+n]=np.r_[e[1:],False]; EV['post_'+n]=np.r_[False,e[:-1]]
    EV['subasta_corta']=sub(X,0,5); EV['subasta_larga']=sub(X,7,31); EV['post_subasta']=np.r_[False,sub(X,7,31)[:-1]]
    bd=pd.bdate_range('2007-06-01','2026-12-31'); fal=[d for d in bd if d not in set(X.q) and d<X.q[-1]]; from pandas.tseries.holiday import USFederalHolidayCalendar as UC; fe=UC().holidays('2007-01-01','2026-12-31'); EV['pre_feriado']=np.isin((X.q+pd.offsets.BDay(1)).to_numpy(),fe.to_numpy()); EV['post_feriado']=np.isin((X.q-pd.offsets.BDay(1)).to_numpy(),fe.to_numpy())
    rk=lambda f:cb(X,lambda v:f(v).rolling(250,min_periods=100).rank(pct=True))
    vr=rk(lambda v:v.vix_close); dv=cb(X,lambda v:v.vix_close.pct_change()); gx=rk(lambda v:v.gex); inv=cb(X,lambda v:v.vix9d_close/v.vix_close); r1=X.prev(X.r); rr=X.prev(X.rg/X.atr)
    EV|=dict(vix_alto=vr>.75,vix_bajo=vr<.25,vix_salta=dv>.07,vix_cae=dv<-.06,curva_inv=inv>1.,gamma_baja=gx<.25,gamma_alta=gx>.75,es_cae=r1<-.7,es_sube=r1>.7,es_angosto=rr<.65,es_ancho=rr>1.5,dix_alto=rk(lambda v:v.dix)>.8)
    np.savez(f'{D0}/eventos.npz',ses=ses,**{k:np.nan_to_num(np.asarray(v)).astype(bool) for k,v in EV.items()})
    zz=lambda x:x/x.rolling(60).std(); S=dict(credito=etf(X,lambda d:zz(d.HYG.pct_change())-zz(d.SPY.pct_change()),'HYG','SPY'),ciclico=etf(X,lambda d:zz(d.XLY.pct_change()+d.XLI.pct_change()-d.XLP.pct_change()-d.XLU.pct_change()),'XLY','XLI','XLP','XLU'),tlt=etf(X,lambda d:zz(d.TLT.pct_change()),'TLT'),emerg=etf(X,lambda d:zz(d.EEM.pct_change()-d.SPY.pct_change()),'EEM','SPY'),vix=dv/.05,dix=X.z_(cb(X,lambda v:v.dix),120)); np.savez(f'{D0}/externas.npz',**{k:np.asarray(v,'f4') for k,v in S.items()}); print(len(EV),'eventos')
