"""Seguir la ruptura de la banda (V9 de OMM) en 5 mercados. DESC. Freno conservador en la vela del toque. Control: misma regla con RV y con IV de otro dia."""
import sys,re,numpy as np,pandas as pd
m0=sys.argv[1]; src=open('../pdf_iv_walls/medir.py',encoding='utf8').read(); a=src.index("    for j,day in enumerate(days):"); src=src[:a].replace("MK={'ES':'vix','NQ':'vxn','GC':'gvz','YM':'vxd','RTY':'rvx'}","MK={k:v for k,v in {'ES':'vix','NQ':'vxn','GC':'gvz','YM':'vxd','RTY':'rvx'}.items() if k==m0}"); exec(src)
J=[]
for j,day in enumerate(days):
    day=pd.Timestamp(day)
    if day not in dp.index or day.year<2010: continue
    r=dp.loc[day]
    if not np.isfinite([r.c16,r.iv_hoy,r.ratio]).all() or (day-r.fecha_prev).days>5 or a5_bloque(int(day.strftime('%Y%m%d')))!='DESC': continue
    if m!='GC' and day.month in(3,6,9,12) and 8<=day.day<=22: continue
    if m=='GC' and ((day.month in(1,3,5,7,11) and day.day>=24) or (day.month in(2,4,6,8,12) and day.day<=3)): continue
    ix=idx[st[j]:st[j+1]]; ix=ix[(mins[ix]>=575)&(mins[ix]<955)]
    if len(ix)<200: continue
    J.append((day,r.c16,r.iv_hoy/252**.5,r.rv*r.ratio/252**.5,ix))
ivs=np.array([x[2] for x in J]); atr=pd.Series((pd.Series(h).groupby(td).max()-pd.Series(l).groupby(td).min())).rolling(20).mean().shift(1)
def corre(W,k):
    R=[]
    for (day,A,_,_,ix),w in zip(J,W):
        s=k*A*w; H,L,O,C=h[ix],l[ix],o[ix],c[ix]; up,dn=A+s,A-s
        if not dn<O[0]<up: continue
        n=mins[ix]<895; t=np.flatnonzero(n&((H>=up)|(L<=dn)))
        if not t.size: continue
        i=t[0]; sd=1 if H[i]>=up else -1; niv=up if sd>0 else dn; e=max(niv+tick,O[i]) if sd>0 else min(niv-tick,O[i]); sl=niv-sd*s/2; sal=C[-1]
        ad=L if sd>0 else H; q=np.flatnonzero(sd*(ad[i:]-sl)<=0)
        if q.size: z=i+q[0]; sal=sl if z==i else (min(sl,O[z]) if sd>0 else max(sl,O[z]))
        a_=atr.get(day,np.nan); R.append((int(day.strftime('%Y%m%d')),sd,sd*(sal-e)/a_,(sd*(sal-e)-fr)/a_))
    return pd.DataFrame(R,columns=['d','s','g','n'])
g=np.random.default_rng(3)
for k in(.5,.75,1.):
    X=dict(IV=corre(ivs,k),RV=corre(np.array([x[3] for x in J]),k)); pz=[corre(ivs[np.clip(np.arange(len(ivs))+g.integers(-120,121,len(ivs)),0,len(ivs)-1)],k).g.mean() for _ in range(20)]
    for n,x in X.items(): x.assign(m=m0,k=k,f=n).to_csv(f'seg_{m0}_{k}_{n}.csv',index=False)
    x=X['IV']; q=x.groupby(x.d//100).n.sum(); print(m0,k,'ops',len(x),'ops/mes',round(len(x)/len(q),1),'bruto',round(x.g.mean(),4),'neto',round(x.n.mean(),4),'t',round(q.mean()/q.std()*len(q)**.5,2),'| desde 2018 neto',round(x.n[x.d>20180000].mean(),4),'| RV bruto',round(X['RV'].g.mean(),4),'| IV de otro dia bruto',round(np.mean(pz),4),'+-',round(np.std(pz),4),'| largos/cortos',x.groupby('s').n.mean().round(3).to_dict())
