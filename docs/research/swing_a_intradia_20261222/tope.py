import sys; sys.path[:0]=['E:/EdgeLab-sistema/tools','E:/EdgeLab-turnos/flujo_20261222/ideas_cola']
import numpy as np,pandas as pd,numba
_nj=numba.njit; _m={}
def _una(*a,**k): return lambda f:_m.setdefault(f.__code__,_nj(f) if f.__code__ not in _m else _m[f.__code__])
numba.njit=_una
import cartera_lucid as CL
from base import cargar
from edgelab.holdout import a5_bloque
O='E:/EdgeLab-turnos/flujo_20261222/'; q=pd.read_pickle(O+'ideas_cola/a_NQ.pkl')[0]['A2'].sort_values('en').reset_index(drop=True); assert all(a5_bloque(int(x))=='DESC' for x in q.fecha.unique())
b=cargar('NQ','2018-01-01').bip1; mae=[]; ent=[]
for o in q.itertuples():      # peor punto hasta cruzar el arrastre; el resultado ya cerrado acota
    i,j=np.searchsorted(b.ts_ns,[o.en,o.fin]); p=b.open[i]; s=o.lado; H,L=b.high[i:j],b.low[i:j]; ref=np.maximum.accumulate(np.r_[p,H[:-1]]) if s>0 else np.minimum.accumulate(np.r_[p,L[:-1]])
    lv=ref-s*o.trail; st=p-s*o.stop; lv=np.maximum(lv,st) if s>0 else np.minimum(lv,st); w=np.flatnonzero(L<=lv if s>0 else H>=lv); e=w[0] if len(w) else len(H); x=(L[:e].min()-p if s>0 else p-H[:e].max()) if e else 0.; mae.append(min(x,o.pnl,0)/o.stop); ent.append(p)
q['mae']=np.array(mae)-q.costo; q['p']=ent; cal=[int(x) for x in pd.bdate_range('2018-01-01','2026-09-30').strftime('%Y%m%d') if a5_bloque(int(x))=='DESC']; cal=np.array(cal)
T=dict(ninguno=lambda r:True,una_perdida=lambda r:sum(x<0 for x in r)<1,dos_perdidas=lambda r:sum(x<0 for x in r)<2,menos1_5R=lambda r:sum(r)>-1.5,max1=lambda r:len(r)<1,max2=lambda r:len(r)<2)
D={}
for n,f in T.items():
    g,l={}, {}; k=0
    for d,x in q.groupby('fecha'):
        r=[]; c=0.; mn=0.
        for R,m in zip(x.R,x.mae):
            if not f(r): break
            mn=min(mn,c+m); r.append(R); c+=R; k+=1
        g[d]=c; l[d]=min(mn,c)
    g=pd.Series(g).reindex(cal,fill_value=0.); l=pd.Series(l).reindex(cal,fill_value=0.); D[n]=(g,l); y=cal>=20220101; eq=g.cumsum()
    print(f'{n:13s} ops {k} R/mes {g.sum()/len(cal)*21:.2f} (22-26 {g[y].sum()/y.sum()*21:.2f}) por op {g.sum()/k:.3f} Sharpe {g.mean()/g.std()*252**.5:.2f} (22-26 {g[y].mean()/g[y].std()*252**.5:.2f}) peor día {g.min():.2f} peor racha {(eq.cummax()-eq).max():.1f}',flush=True)
from edgelab import costos
P=pd.read_pickle('E:/EdgeLab-turnos/modulos/T.pkl').entry_price.iloc[-1]; fr=costos.friccion_rt_puntos('MNQ'); G={}; Mn={}
for k in 'RZT':
    d=pd.read_pickle(f'E:/EdgeLab-turnos/modulos/{k}.pkl'); G[k]=((d.pnl_pts/d.entry_price*P-fr)*2).groupby(d.fecha).sum().reindex(cal,fill_value=0.); Mn[k]=((d.mae_usd/(d.qty*20)/d.entry_price*P-fr)*2).groupby(d.fecha).sum().reindex(cal,fill_value=0.).clip(upper=0)
sp=(q.stop/q.p*P*2); print('riesgo de 1 MNQ al precio actual USD: mediana',round(sp.median()),'p90',round(sp.quantile(.9)))
F=[]
for cta in ('25K','50K','150K'):
    mll=CL.CUENTAS[cta][2]
    for n in ('ninguno','una_perdida','dos_perdidas','max1'):
        for ms in ((),('R','Z'),('R','Z','T')):
            for rg in (.08,.12,.18,.25,.35):
                g,l=D[n]; sd=mll*rg; w=sd/len((*ms,'A'))**.5; ka=w/g.std()
                if ka<sp.median(): continue          # menos de 1 MNQ típico
                x=g*ka; m=l*ka
                for k in ms: c=max(1,round(w/G[k].std())); x=x+G[k]*c; m=m+Mn[k]*c
                r=dict(cta=cta,tope=n,con='+'.join(ms) or 'sola',rg=rg,riesgo_op=round(ka),usd_mes=x.mean()*21,peor=x.min(),dd=CL.caida_usd(x))
                for nm,ff in (('dev',1.),('med',.5),('cero',0.)): s=CL._sim_cuenta(x.to_numpy(),x.mean()*ff,3000,7,cta,xmin=m.to_numpy()); r[nm+'_pasa']=s['pasa']; r[nm+'_ev']=s['ev']; r[nm+'_gana']=s['p_ganar']
                F.append(r)
        # la misma cuenta sin A2
F=pd.DataFrame(F); F.to_csv('tope_cuentas.csv',index=False); pd.set_option('display.width',240); print(F.sort_values('med_ev',ascending=False).groupby(['cta','con','tope']).head(1).sort_values(['cta','con','med_ev']).round(2).to_string(index=False))
