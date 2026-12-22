import pandas as pd,numpy as np
from edgelab.holdout import a5_bloque
O='E:/EdgeLab-turnos/flujo_20261222/'
q=pd.read_pickle(O+'ideas_cola/a_NQ.pkl')[0]; cal=[int(x) for x in pd.bdate_range('2018-01-01','2026-09-30').strftime('%Y%m%d') if a5_bloque(int(x))=='DESC']
S={v:q[v].groupby('fecha').R.sum().reindex(cal,fill_value=0.) for v in ('A1','A2')}
for k in 'RTZ':
    d=pd.read_pickle(f'E:/EdgeLab-turnos/modulos/{k}.pkl'); print(k,d.shape,list(d.columns)[:14]); 
    fc=next(c for c in d.columns if c in('fecha','dia','ses','f','sesion')); nc=next(c for c in d.columns if c in('neto','R','pnl','usd','puntos','bps','net'))
    f=d[fc]; f=f.astype(int) if np.issubdtype(f.dtype,np.number) else pd.to_datetime(f).dt.strftime('%Y%m%d').astype(int)
    print('  uso',fc,nc,'fuera de DESC',sum(a5_bloque(int(x))!='DESC' for x in f.unique())); S[k]=d[nc].groupby(f.values).sum().reindex(cal,fill_value=0.)
r5=pd.read_pickle(O+'ideas_cola/rq5.pkl'); r5=r5[r5.mercado=='NQ']; S['RQ5']=r5.groupby('fecha').R.sum().reindex(cal,fill_value=0.)
X=pd.DataFrame(S); X=X/X.std(); print(X.corr().round(2).to_string()); sh=lambda x:round(x.mean()/x.std()*252**.5,2)
r=X.index.to_numpy()>=20220101; b=X[['R','T','Z']].sum(axis=1)
for n,m in (('18-26',r|True),('22-26',r)): print(n,{k:sh(X[k][m]) for k in X},'| RTZ',sh(b[m]),'+A2',sh((b+X.A2)[m]),'| R+Z',sh((X.R+X.Z)[m]),'+A2',sh((X.R+X.Z+X.A2)[m]))
Y=np.c_[np.ones(len(X)),X[['R','T','Z','RQ5']]]; w,*_=np.linalg.lstsq(Y,X.A2,rcond=None); e=X.A2-Y@w; se=np.sqrt(np.linalg.inv(Y.T@Y)[0,0]*e.var()); print('A2 no explicado por R,T,Z,RQ5: t',round(w[0]/se,2),'betas',w[1:].round(2))
m=S['A2'].groupby(np.array(cal)//100).sum(); print('meses DESC',len(m),'t mensual A2',round(m.mean()/m.std()*len(m)**.5,2),'meses en ganancia',round((m>0).mean(),2))
for v in ('A1','A2'):
    d=q[v]; u=((d.puntos-d.costo*d.stop)*2).groupby(d.fecha).sum().reindex(cal,fill_value=0.); y=u[r]; print(v,'1 MNQ desde 2022: USD/mes',round(y.sum()/len(y)*21),'peor día',round(y.min()),'desvío día',round(y.std()),'peor racha',round((y.cumsum().cummax()-y.cumsum()).max()))
