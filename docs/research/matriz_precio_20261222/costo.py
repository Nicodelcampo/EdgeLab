import numpy as np,pandas as pd
from base import rupt,hh,FUT,MIC
from edgelab import holdout,costos
B={}
def car(i):
    z=np.load(f'barras/{i}.npz'); s,A=z['ses'],z['A']; hi=np.nanmax(A[:,:,1],1); lo=np.nanmin(A[:,:,2],1); atr=pd.Series(hi-lo).shift(1).rolling(20).mean().to_numpy(); m=holdout.mascara_a5_desc(s)&np.isfinite(atr)
    if i[0]=='D': f=1.25*pd.DataFrame(A[:,:,4]).rolling(20,min_periods=5).median().shift(1).to_numpy()+.00006*np.nanmedian(A[:,60:62,3],1)[:,None]
    else: f=np.full(A.shape[:2],costos.friccion_rt_puntos(i,'base'))
    B[i]=(s,A,atr,m,f)
def r(i,t,L,x,sm=1.,W=12):
    s,A,a,m,f=B[i]; g,l=rupt(A,t,L,W,x,sm); o=(l!=0)&m; return pd.DataFrame(dict(g=(g/a)[o],f=(f[:,t+4]/a)[o]),index=s[o])
t_=lambda x:x.mean()/x.std()*len(x)**.5 if len(x)>30 else np.nan
for i in FUT+['D_EURUSD','D_GBPUSD','D_USDCHF','D_AUDUSD','D_USDCAD','D_EURJPY','D_GBPJPY','D_DEUIDXEUR','D_JPNIDXJPY']: car(i)
print('1) euro y parientes, ruptura del rango previo de 1/2/3 h; bruto (t) | neto; salida +4h')
for i in('6E','D_EURUSD','6B','D_GBPUSD','D_USDCHF','D_AUDUSD','6J','D_EURJPY','D_GBPJPY','D_DEUIDXEUR'):
    print(f'{i:12s}',' '.join(f"{hh(t)} "+'/'.join(f"{r(i,t,L,t+16).g.mean():+.3f}({t_(r(i,t,L,t+16).g):+.1f})" for L in(4,8,12))+f" n{(lambda d:(d.g-d.f).mean())(r(i,t,8,t+16)):+.3f}" for t in(36,40,44)))
print('\n2) filtro ex ante por peso del costo (costo/ATR previo), CL 0930-1330 y 6E 0400-0800, rango 2h: neto (t) n')
for i,t in(('CL',62),('NG',62),('NG',48),('6E',40),('D_EURUSD',40),('GC',62)):
    d=r(i,t,8,t+16); n=d.g-d.f; y=n.index//10000; print(f'{i:9s}{hh(t)}',' '.join(f"<{u}: {n[d.f<u].mean():+.3f}({t_(n[d.f<u]):+.1f}) n{(d.f<u).sum()} bruto {d.g[d.f<u].mean():+.3f}" for u in(.012,.018,.025,9)))
print('\n3) salida mas larga (12 combinaciones por mercado): neto (t)')
for i,t in(('CL',62),('NG',56),('6E',40),('D_EURUSD',40)):
    print(i,' '.join(f"L{L//4}->{hh(x)}/{sm}:{(lambda d:f'{(d.g-d.f).mean():+.3f}({t_(d.g-d.f):+.1f})')(r(i,t,L,x,sm))}" for L in(4,8) for x in(t+8,t+16,min(88,t+26)) for sm in(1.,2.)))
