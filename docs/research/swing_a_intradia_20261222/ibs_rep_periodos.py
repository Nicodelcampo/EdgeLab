"""Parte por período la REP de IBS que ibs_giro_rep_20261222 ya había abierto (permiso de Nico, 2026-12-22). No lee datos nuevos."""
import numpy as np,pandas as pd
from edgelab.holdout import a5_bloque
rng=np.random.default_rng(0); g=pd.read_csv('docs/research/ibs_giro_rep_20261222/OPS.csv.gz'); g=g[(g.regla=='FIJA_ST15')&(g.clase=='EVENTO')]
g['f']=g.fecha.astype(str).str.replace('-','').str[:8].astype(int); s=g.groupby(['bloque','f']).R.mean().reset_index()
cal=pd.Series({x:a5_bloque(x) for x in pd.bdate_range('2006-03-22','2026-08-21').strftime('%Y%m%d').astype(int)})
for b in (['DESC'],['REP'],['DESC','REP']):
    for n,a,z in (('<=2017',0,20180101),('2018-21',20180101,20220101),('2022-26',20220101,30000000)):
        q=s[s.bloque.isin(b)&(s.f>=a)&(s.f<z)]; c=cal.index[cal.isin(b)&(cal.index>=a)&(cal.index<z)]; x=q.set_index('f').R.reindex(c,fill_value=0.); y=q.R.to_numpy()
        k=[rng.choice(y,len(y)).mean() for _ in range(5000)]; print('+'.join(b),n,'dias',len(y),'R/dia %.3f'%y.mean(),'IC90 %.2f a %.2f'%tuple(np.quantile(k,[.05,.95])),'Sharpe %.2f'%(x.mean()/x.std()*252**.5))
q=s[s.f>=20220101]; y=q.R.to_numpy(); r=(q.bloque=='REP').to_numpy(); d=y[r].mean()-y[~r].mean(); p=[(lambda m:y[m].mean()-y[~m].mean())(rng.permutation(r)) for _ in range(5000)]; print('REP-DESC 2022-26 %.3f p dos colas %.3f'%(d,np.mean(np.abs(p)>=abs(d))))
