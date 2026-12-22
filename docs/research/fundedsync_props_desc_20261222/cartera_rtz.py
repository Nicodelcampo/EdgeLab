"""Cartera prop con los modulos FundedSync corregidos. Solo DESC. Puntos llevados al precio actual (pb x precio), costo MNQ."""
import sys; sys.path[:0]=['tools','.']
import numpy as np,pandas as pd,json,cartera_lucid as CL
from edgelab import costos
import numba; _nj=numba.njit; _memo={}
def _una(*a,**k): return lambda f: _memo.setdefault(f.__code__,_nj(f) if f.__code__ not in _memo else _memo[f.__code__])
numba.njit=_una   # la misma funcion se compila una sola vez
from edgelab.holdout import a5_bloque
def solo_desc(*F): return np.array([all(a5_bloque(int(x))=="DESC" for x in t) for t in zip(*F)],bool)  # mascara_a5_limpia deja pasar REP
cal=pd.bdate_range('2018-01-01','2026-09-30').strftime('%Y%m%d').astype(int).values; cal=cal[np.asarray(solo_desc(cal,cal))]; an=cal//10000
fr=costos.friccion_rt_puntos('MNQ'); pv=costos.tick_value_usd('MNQ')/costos.tick_size('MNQ')
P=pd.read_pickle('E:/EdgeLab-turnos/modulos/T.pkl').entry_price.iloc[-1]; print('precio de referencia',P,'friccion MNQ pts',round(fr,2))
G,M={},{}
for k in ['R','T','Z','V','S','A20','N']:
    d=pd.read_pickle(f'E:/EdgeLab-turnos/modulos/{k}.pkl')
    g=(d.pnl_pts/d.entry_price*P-fr)*pv; mae=(d.mae_usd/(d.qty*20)/d.entry_price*P-fr)*pv
    if k in('A20',): g=g/d.qty.max()*d.qty; mae=mae/d.qty.max()*d.qty
    G[k]=g.groupby(d.fecha).sum().reindex(cal,fill_value=0.); M[k]=mae.groupby(d.fecha).sum().reindex(cal,fill_value=0.)
G=pd.DataFrame(G); M=pd.DataFrame(M); print((G.agg(['mean','std','min'])).round(1).to_string())
sd=G.std(); F=[]
C={'T':['T'],'R+Z':['R','Z'],'R+T+Z':['R','T','Z'],'R+T+Z+V':['R','T','Z','V'],'R+T+Z+S+A20':['R','T','Z','S','A20']}
for cta in('25K','50K','150K'):
    mll=CL.CUENTAS[cta][2]
    for n,ms in C.items():
        for esq in('igual','inv_vol'):
            for riesgo in(.08,.12,.18,.25,.35):     # desvio diario buscado como fraccion de la perdida maxima
                w=pd.Series(1.,ms) if esq=='igual' else sd[ms].mean()/sd[ms]
                k=riesgo*mll/(G[ms]*w).sum(axis=1).std(); q=(w*k).round().clip(lower=1).astype(int)
                if q.sum()>CL.CUENTAS[cta][7]: continue
                x=(G[ms]*q).sum(axis=1); xm=(M[ms]*q).sum(axis=1).clip(upper=0); r=dict(cta=cta,cartera=n,esq=esq,riesgo=riesgo,q='/'.join(map(str,q)),usd_mes=x.mean()*21,sd=x.std(),peor=x.min(),dd=CL.caida_usd(x),ops0=0)
                for nm,f in(('dev',1.),('med',.5),('ter',.33),('cero',0.)):
                    s=CL._sim_cuenta(x.to_numpy(),x.mean()*f,3000,7,cta,xmin=xm.to_numpy()); r[nm+'_pasa']=s['pasa']; r[nm+'_gana']=s['p_ganar']; r[nm+'_ev']=s['ev']; r[nm+'_dias']=s['dias']
                F.append(r)
F=pd.DataFrame(F).drop(columns='ops0').drop_duplicates(['cta','cartera','q']); F.to_csv('E:/EdgeLab-turnos/flujo_20261222/props/PLANES_DESC.csv',index=False); print('planes',len(F))
pd.set_option('display.width',250); pd.set_option('display.max_columns',40)
print(F.sort_values('med_ev',ascending=False).groupby(['cta','cartera']).head(1).sort_values(['cta','med_ev']).round(2).drop(columns=['dev_dias','ter_dias','cero_dias']).to_string(index=False))
