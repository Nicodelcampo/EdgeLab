import sys; sys.path[:0]=['E:/EdgeLab-sistema/tools','E:/EdgeLab-turnos/flujo_20261222/ideas_cola']
import numpy as np,pandas as pd,numba
_nj=numba.njit; _m={}
def _una(*a,**k): return lambda f:_m.setdefault(f.__code__,_nj(f) if f.__code__ not in _m else _m[f.__code__])
numba.njit=_una
import cartera_lucid as CL
from base import cargar
from edgelab.holdout import a5_bloque
O='E:/EdgeLab-turnos/flujo_20261222/'; q=pd.read_pickle(O+'ideas_cola/a_NQ.pkl')[0]['A2'].sort_values('en').reset_index(drop=True); assert all(a5_bloque(int(x))=='DESC' for x in q.fecha.unique())
cal=np.array([int(x) for x in pd.bdate_range('2018-01-01','2026-09-30').strftime('%Y%m%d') if a5_bloque(int(x))=='DESC'])
from edgelab import costos
P=pd.read_pickle('E:/EdgeLab-turnos/modulos/T.pkl').entry_price.iloc[-1]; fr=costos.friccion_rt_puntos('MNQ'); G={}; Mn={}
for k in 'RZT':
    d=pd.read_pickle(f'E:/EdgeLab-turnos/modulos/{k}.pkl'); G[k]=((d.pnl_pts/d.entry_price*P-fr)*2).groupby(d.fecha).sum().reindex(cal,fill_value=0.); Mn[k]=((d.mae_usd/(d.qty*20)/d.entry_price*P-fr)*2).groupby(d.fecha).sum().reindex(cal,fill_value=0.).clip(upper=0)
F=[]
for cta in ('25K','50K','150K'):
    mll=CL.CUENTAS[cta][2]
    for ms in (('R','Z'),('R','Z','T')):
        for rg in (.08,.12,.18,.25,.35):
            w=mll*rg/len(ms)**.5; x=0;m=0;c_={}
            for k in ms: c=max(1,round(w/G[k].std())); c_[k]=c; x=x+G[k]*c; m=m+Mn[k]*c
            r=dict(cta=cta,con='+'.join(ms),rg=rg,q=str(list(c_.values())),usd_mes=x.mean()*21,peor=x.min(),dd=CL.caida_usd(x))
            for nm,ff in (('dev',1.),('med',.5),('cero',0.)): z=CL._sim_cuenta(x.to_numpy(),x.mean()*ff,3000,7,cta,xmin=m.to_numpy()); r[nm+'_pasa']=z['pasa']; r[nm+'_ev']=z['ev']; r[nm+'_gana']=z['p_ganar']
            F.append(r)
F=pd.DataFrame(F); pd.set_option('display.width',240); print('SIN A2'); print(F.sort_values('med_ev',ascending=False).groupby(['cta','con']).head(1).round(2).to_string(index=False))
