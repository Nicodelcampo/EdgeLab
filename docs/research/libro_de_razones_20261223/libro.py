"""Libro de resultados: por mercado, ruedas x forma de operar x lado, neto y bruto en ATR. Solo DESC (el resto queda NaN). Cada forma es plana antes de las 16:00 NY."""
import os,sys; AQ=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,AQ+'/../cien'); os.chdir(AQ+'/../cien')
from motor import *; import motor
AQ=os.path.dirname(os.path.abspath(__file__)); U=t('1805'); F=t('1555')
FO={'sesion':dict(e=U,x=F,st=1.5),'noche':dict(e=U,x=t('0925'),st=1.),'dia':dict(e=t('0930'),x=F,st=1.),'manana':dict(e=t('0930'),x=t('1200'),st=.7),'tarde':dict(e=t('1200'),x=F,st=.7),'londres':dict(e=t('0300'),x=t('1130'),st=.8),
 'lim_noche':dict(e=U,x=F,st=1.5,lim=.25,ex=t('0930')),'lim_dia':dict(e=t('0930'),x=F,st=1.,lim=.2,ex=t('1200')),'lim_dia_hondo':dict(e=t('0930'),x=F,st=1.,lim=.4,ex=t('1300')),'sesion_objetivo':dict(e=U,x=F,st=1.,tg=.6)}
@nb.njit(cache=True)
def rompe(A,s,a0,a1,b1,x,tk,atr,ok):      # rompe el rango [a0,a1) a favor del lado; freno en el otro extremo
    g=np.full(A.shape[0],np.nan)
    for d in range(A.shape[0]):
        if not ok[d]: continue
        h=np.nanmax(A[d,a0:a1,1]); l=np.nanmin(A[d,a0:a1,2])
        if not (h>l): continue
        p=h+tk if s>0 else l-tk; S=l if s>0 else h; en=np.nan; u=np.nan; f=np.nan
        for k in range(a1,x):
            if np.isnan(A[d,k,3]): continue
            nv=False
            if np.isnan(en):
                if k>=b1: break
                if s>0 and A[d,k,1]>=p: en=max(p,A[d,k,0]); nv=True
                elif s<0 and A[d,k,2]<=p: en=min(p,A[d,k,0]); nv=True
                else: continue
            u=A[d,k,3]
            if (s>0 and A[d,k,2]<=S) or (s<0 and A[d,k,1]>=S): f=S if nv or (s*(A[d,k,0]-S)>0) else A[d,k,0]; break
        if not np.isnan(en): g[d]=s*((u if np.isnan(f) else f)-en)/atr[d]
    return g
def libro(m):
    X=M(m); o={}
    for n,f in FO.items():
        for s in(1,-1):
            se,g,c=corre(X,{**f,'s':s}); o[(n,s)]=pd.DataFrame(dict(g=g,n=g-c),index=se)
    for n,a0,a1,b1 in(('rompe_30m',t('0930'),t('1000'),t('1300')),('rompe_noche',U,t('0930'),t('1300')),('rompe_londres',t('0300'),t('0800'),t('1200'))):
        for s in(1,-1):
            g=rompe(X.A,s,a0,a1,b1,F,X.tk,np.nan_to_num(X.atr),X.desc); c=X.costo(np.full(X.n,a1),False); k=np.isfinite(g)&np.isfinite(c); o[(n,s)]=pd.DataFrame(dict(g=g[k],n=(g-c)[k]),index=X.ses[k])
    return o
if __name__=='__main__':
    LL=['ES','NQ','YM','RTY','EMD','NKD','D_DEUIDXEUR','D_FRAIDXEUR','GC','SI','HG','CL','NG','ZN','ZB','6E','6B','6J','D_AUDUSD','D_NZDUSD','D_USDCAD','D_USDCHF','D_EURJPY','D_GBPJPY','D_AUDJPY','D_GBRIDXGBP']
    pd.to_pickle({m:libro(m) for m in LL[int(sys.argv[1])::2]},f'{AQ}/libro_{sys.argv[1]}.pkl')
