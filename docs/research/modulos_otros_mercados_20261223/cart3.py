import numpy as np,pandas as pd
D=pd.read_pickle('ctx_ops.pkl'); D=D[(D.rel=='NY')&(D['min']>=570)&(D['min']<960)]; ME=np.sort(D.mes.unique()); sh=lambda m:m.mean()/m.std()*12**.5; T=lambda m:m.mean()/m.std()*len(m)**.5
A=['A20','C','E','N','S','V']; b=D[(D.m=='USATECHIDXUSD')&D['mod'].isin(list('TRZ'))].groupby('mes').R.sum().reindex(ME,fill_value=0)
U=['USATECHIDXUSD','USA500IDXUSD','USA30IDXUSD','USSC2000IDXUSD','XAUUSD']; X=D[D.m.isin(U)&(D['mod'].isin(A)|((D['mod']=='T')&(D.m!='USATECHIDXUSD')))]
def can(s,c='R',ms=U):
    F=X[s&X.m.isin(ms)].groupby(['mes','m'])[c].sum().unstack().reindex(ME).fillna(0); return (F/F.std()).sum(axis=1)
X=X.copy(); X['ex']=X.ex.fillna(0)-X.cost/X.ri; P=[f'p{z}' for z in range(60)]
for nm,ms in (('5 de EEUU y oro',U),('sin NQ',U[1:]),('SP Dow RTY',U[1:4]),('solo oro',U[4:])):
    y=can(X.k>=2,ms=ms); z=can(X.k<2,ms=ms); al=can(X.k>=0,ms=ms); pl=np.array([sh(can(X[p],ms=ms)) for p in P]); e=can(X.k>=2,'ex',ms); s=X.m.isin(ms); print(f'{nm:16s} ops/mes {((X.k>=2)&s).sum()/len(ME):5.1f} Sh con {sh(y):.2f} ({T(y[y.index<202101]):.1f}/{T(y[y.index>=202101]):.1f}) sin {sh(z):.2f} todo {sh(al):.2f} | placebo {pl.mean():.2f} max {pl.max():.2f} | menos el azar (mismo lado y hora) {sh(e):.2f} | corr TRZ {y.corr(b):+.2f} TRZ+mitad {sh(b/b.std()+.5*y/y.std()):.2f}')
y=can(X.k>=2); print({k:round(v,1) for k,v in (y.groupby(y.index//100).sum()/y.std()).items()}); S=X[X.k>=2]; print('largas',round((S.side>0).mean(),2),'neto largas',round(S.R[S.side>0].mean(),3),'cortas',round(S.R[S.side<0].mean(),3))
g=S.groupby('mod').agg(n=('R','size'),bruto=('Rb','mean'),neto=('R','mean')); print(g.round(3).T.to_string()); d=S.groupby('fecha').R.sum(); print('ops por dia con ops',round(len(S)/len(d),1),'peor dia R',round(d.min(),1),'dias % del total',round(len(d)/D.fecha.nunique(),2))
for m in(1.5,2): S2=X.copy(); S2['R']=S2.Rb-m*S2.cost/S2.ri; F=S2[S2.k>=2].groupby(['mes','m']).R.sum().unstack().reindex(ME).fillna(0); print('costo x',m,'Sh',round(sh((F/F.std()).sum(axis=1)),2))
