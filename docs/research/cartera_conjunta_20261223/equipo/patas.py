"""Todas las pistas intradia vivas del repo con su regla publicada, en un solo motor (el de cien/), mas los modulos guardados. Salida: una fila por operacion."""
import os,sys; sys.path.insert(0,'../cien'); D0=os.getcwd(); os.chdir('../cien')
from corre import *; import motor
IDX=['ES','NQ','YM','RTY']; F6=t('1555')
@nb.njit(cache=True)
def banda(A,sg_,vw,pc,t0,t1,paso,tk):          # RQ5: banda de ruido de fabrica; revisa cada media hora, invierte o sale por banda/VWAP
    out=[]
    for d in range(A.shape[0]):
        o=A[d,t0,0]
        if o!=o or pc[d]!=pc[d] or sg_[d,0]!=sg_[d,0]: continue
        pos=0; ent=0.; je=0
        for kk in range(1,14):
            k=t0+paso*kk if kk<13 else t1
            c=np.nan
            for q in range(k-1,k-6,-1):
                if A[d,q,3]==A[d,q,3]: c=A[d,q,3]; break
            p=A[d,k,0] if k<A.shape[1] and A[d,k,0]==A[d,k,0] else c
            if c!=c: continue
            s=sg_[d,k-t0-1]; up=max(o,pc[d])*(1+s); dn=min(o,pc[d])*(1-s); v=vw[d,k-t0-1]; w=pos
            if k==t1: w=0
            elif c>up: w=1
            elif c<dn: w=-1
            elif pos==1 and c<max(up,v): w=0
            elif pos==-1 and c>min(dn,v): w=0
            if w!=pos:
                if pos!=0: out.append((d,pos*(p-ent),je,k,pos))
                pos=w; ent=p; je=k
    return out
@nb.njit(cache=True)
def rupt(A,a,e0,e1,x,sm,tk):                  # ruptura de un rango previo [a,e0), orden stop, freno a sm rangos
    out=[]
    for d in range(A.shape[0]):
        hi=np.nanmax(A[d,a:e0,1]); lo=np.nanmin(A[d,a:e0,2])
        if not hi>lo: continue
        pos=0; ent=st=u=0.; je=0; f=np.nan
        for k in range(e0,x):
            o,h,l,c=A[d,k,0],A[d,k,1],A[d,k,2],A[d,k,3]
            if c!=c: continue
            if pos==0:
                if k>=e1: break
                if h>=hi+tk and l<=lo-tk: break
                if h>=hi+tk: pos=1; ent=max(hi+tk,o)
                elif l<=lo-tk: pos=-1; ent=min(lo-tk,o)
                if pos!=0: st=ent-pos*sm*(hi-lo); je=k; u=c
                if pos!=0 and pos*(c-st)<=0: f=st; break
            else:
                u=c
                if (pos>0 and l<=st) or (pos<0 and h>=st): f=(o if pos*(o-st)<0 else st); break
        if pos!=0: out.append((d,pos*((u if f!=f else f)-ent),je,k,pos))
    return out
L=[]
def add(regla,X,o,k=0):
    s,g,c=corre(X,o,0); sd=np.broadcast_to(np.nan_to_num(np.asarray(o['s'],float)),(X.n,)); i=np.isin(X.ses,s); e=np.broadcast_to(o.get('e',0),(X.n,))[i]; x=np.broadcast_to(o.get('x',F6),(X.n,))[i]
    if len(s): L.append(pd.DataFrame(dict(regla=regla,m=X.i,ses=s,g=g,c=c,lado=sd[i],ent=e,sal=x)))
def addl(regla,X,q):
    if not q: return
    a=np.array(q,float); d=a[:,0].astype(int); ok=X.desc[d]; c=X.costo(np.full(X.n,int(np.median(a[:,2]))),False); L.append(pd.DataFrame(dict(regla=regla,m=X.i,ses=X.ses[d],g=a[:,1]/X.atr[d],c=c[d],lado=a[:,4],ent=a[:,2],sal=a[:,3]))[ok])
def correr(m):
    X=M(m); I_=m in IDX; U=t('1805'); z=np.arange(X.n); ibs=X.prev(X.ibs); G=lambda q:np.where(q,1,0)
    if I_ or m in('EMD','D_DEUIDXEUR','NKD'):
        add('IBS10_noche_y_dia',X,dict(e=U,s=G(ibs<.10),st=1.5)); add('IBS20_noche_y_dia',X,dict(e=U,s=G((ibs>=.10)&(ibs<.20)),st=1.5))
        if m[0]!='D': add('IBS10_limite',X,dict(e=t('0930'),s=G(ibs<.10),lim=.25,ex=t('1200'),st=1.5))
    if I_:
        e=ev(X,'FOMC_DECISION'); add('PRE_FOMC',X,dict(e=U,s=G(e>=t('1200')),x=t('1355'),st=1.5)); add('PRE_MINUTAS',X,dict(e=t('0930'),s=G(ev(X,'FOMC_MINUTES')>=0),x=t('1355'),st=1.)); add('TESTIMONIO',X,dict(e=t('1830'),s=G(ev(X,'FED_CHAIR_TESTIMONY')>=0),st=1.5))
        zv=cb(X,lambda v:pd.concat([(v.vix_close-v.vix_close.rolling(6).mean())/v.vix_close.rolling(6).std(),(v.vix9d_close-v.vix9d_close.rolling(6).mean())/v.vix9d_close.rolling(6).std()],axis=1).mean(axis=1)); add('COMPRESION_VIX_noche',X,dict(e=U,s=G(zv<-1),x=t('0930'),st=.5))
        q=_nq(X); add('PRIMA_NASDAQ',X,dict(e=U,s=G(q>.8),st=1.5))
        rv=cb(X,lambda v:((v.vix9d_close/v.vix_close).rolling(5).max()>1.10).astype(float)*((v.vix9d_close/v.vix_close)<1.).astype(float)); add('VIX9D_NORMALIZA',X,dict(e=U,s=G(rv>0),st=1.5))
        cr=etf(X,lambda d:(d.HYG.pct_change()/d.HYG.pct_change().rolling(60).std()-d.SPY.pct_change()/d.SPY.pct_change().rolling(60).std()),'HYG','SPY'); add('CREDITO',X,dict(e=U,s=sg(cr,1.),st=1.5))
        vv=X.prev(X.rel(X.vol(0,1380))); add('VOLUMEN_EXTREMO',X,dict(e=t('0930'),s=np.where(vv>2,-sg(X.prev(X.r),.3),0),st=1.))
        o=X.at(t('1000')); hL,lL=X.ext(t('0300'),t('0930')); A=X.A; v=A[:,:t('1000'),4]; tp=(A[:,:t('1000'),1]+A[:,:t('1000'),2]+A[:,:t('1000'),3])/3; vw=np.nansum(v*tp,1)/np.nansum(v*np.isfinite(tp),1); h3,l3=X.ext(t('0930'),t('1000')); s=np.where((o>hL)&(o>vw),1,np.where((o<lL)&(o<vw),-1,0)); d=np.where(s>0,o-l3,h3-o)/X.atr; add('FRANKLIN',X,dict(e=t('1000'),s=np.where(d>.03,s,0),st=np.maximum(d,.03)))
        c5=pd.DataFrame(X.P[:,1:]).iloc[:,4::5]; em=c5.T.ewm(span=12).mean().T.to_numpy(); k=t('0935')//5-1; cc=c5.to_numpy()[:,k]; rg5=np.nanmax(A[:,t('0930')-70:t('0935'),1].reshape(X.n,-1,5),2)-np.nanmin(A[:,t('0930')-70:t('0935'),2].reshape(X.n,-1,5),2); add('SOM',X,dict(e=t('0935'),s=np.sign(np.nan_to_num(cc-em[:,k])),st=8*np.nanmean(rg5,1)/X.atr))
        T0,T1=t('0930'),t('1600')-1; op=A[:,T0,0].astype(float)[:,None]; mv=np.abs(X.P[:,T0+1:T1+1]/op-1); si=pd.DataFrame(mv).shift(1).rolling(14,min_periods=10).mean().to_numpy(); tpv=(A[:,T0:T1,1]+A[:,T0:T1,2]+A[:,T0:T1,3])/3; vo=np.nan_to_num(A[:,T0:T1,4])*np.isfinite(tpv); vwap=np.cumsum(np.nan_to_num(tpv)*vo,1)/np.maximum(np.cumsum(vo,1),1); pc=X.prev(X.at(t('1600')-1)); pc=op[:,0]*0+X.at(1); addl('RQ5',X,banda(A.astype('float64'),si,vwap,pc,T0,T0+385,30,X.tk))
        dm=X.mv(t('0930'),t('1530')); add('CIERRE_APALANCADO',X,dict(e=t('1530'),s=sg(dm,.6)))
        add('DIA1_MES',X,dict(e=U,s=G(nm(X)==1),st=1.5))
    if m in('ZN','ZB'): add('BONOS_FIN_DE_MES',X,dict(e=U,s=G(fm(X)<=3))); 
    if m in('ZN','ZB','6J','GC'): add('REFUGIO_TRAS_SALTO_VIX',X,dict(e=U,s=G(cb(X,lambda v:v.vix_close.pct_change())>.08)))
    FXM={'6E':1,'6B':1,'D_EURUSD':1,'D_GBPUSD':1,'D_AUDUSD':1,'D_NZDUSD':1,'D_USDCAD':-1,'D_USDCHF':-1}
    if m in('6E','6B','D_AUDUSD','D_NZDUSD','D_USDCAD','D_USDCHF'):
        a=pd.Series(de(X,'ES','r1')).fillna(0).groupby([X.q.year,X.q.month]).cumsum().to_numpy(); s=np.where(fm(X)==1,FXM[m]*sg(a,1.),0); add('FIN_DE_MES_FX_ida',X,dict(e=U,s=s,x=t('1100'))); add('FIN_DE_MES_FX_vuelta',X,dict(e=t('1100'),s=-s))
    if m=='NG': mv=X.mv(t('1030'),t('1045')); add('INVENTARIO_GAS',X,dict(e=t('1045'),s=np.where(X.w==3,sg(mv,.08),0),x=t('1425')))
    if m in('CL','NG','D_DEUIDXEUR','RTY','6J','D_EURJPY','D_GBPJPY','D_AUDJPY','HG','GC','NQ','D_GBPUSD'): addl('RUPTURA_2H_MANANA',X,rupt(X.A.astype('float64'),t('0730'),t('0930'),t('1230'),F6,1.,X.tk))
def _nq(X):
    N=M('NQ'); lr=pd.Series(np.log(N.P[:,-1]/N.P[:,0]),N.q); rv=lr.rolling(20).var()*252*1e4   # intra-sesion: no cruza rolls
    v=motor._cb().vxn_close**2; p=(v-rv.reindex(v.index)); r=p.rolling(252,min_periods=120).rank(pct=True); return cb(X,lambda _:r)
if __name__=='__main__':
    p=int(sys.argv[1]); LL=['ES','YM','CL','6E','D_DEUIDXEUR','ZN','D_AUDUSD','D_USDCAD','HG','D_EURJPY','D_AUDJPY','EMD','NQ','RTY','NG','6B','NKD','ZB','D_NZDUSD','D_USDCHF','6J','D_GBPJPY','GC','D_GBPUSD']
    for m in LL[:12] if p==0 else LL[12:]: correr(m)
    d=pd.concat(L)
    if p==1:
        X=M('NQ'); at=pd.Series(X.atr,X.ses); dd=pd.Series(X.desc,X.ses)
        for f in('T','R','Z','A20','V','O','C','A1','E','S','W','Q','P','F'):
            x=pd.read_pickle(f'E:/EdgeLab-turnos/modulos/{f}.pkl'); a=at.reindex(x.fecha).to_numpy(); ok=dd.reindex(x.fecha).fillna(False).to_numpy(bool); et=pd.to_datetime(x.entry_time_utc,utc=True).dt.tz_convert('America/New_York'); xt=pd.to_datetime(x.exit_time_utc,utc=True).dt.tz_convert('America/New_York'); mi=lambda q:(q.dt.hour*60+q.dt.minute-1080)%1440
            pass
            sd=x.side.to_numpy(int); g=sd*(x.exit_price-x.entry_price).to_numpy()/a; d=pd.concat([d,pd.DataFrame(dict(regla='FS_'+f,m='NQ',ses=x.fecha.to_numpy(),g=g,c=X.k/a,lado=sd,ent=mi(et).to_numpy(),sal=mi(xt).to_numpy()))[ok]]); 
            if f in 'TRZ': print(f,x.side.unique()[:3],'mult dia',(et.dt.date!=xt.dt.date).mean().round(3),'corr con pnl_pts',np.corrcoef(g*a,x.pnl_pts)[0,1].round(3))
    d.to_pickle(f'{D0}/patas_{p}.pkl')
