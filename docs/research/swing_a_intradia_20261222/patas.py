import sys; sys.path[:0]=['E:/EdgeLab-sistema/tools','E:/EdgeLab-turnos/flujo_20261222/iterar']
import numpy as np,pandas as pd,numba
_nj=numba.njit; _m={}
def _una(*a,**k): return lambda f:_m.setdefault(f.__code__,_nj(f) if f.__code__ not in _m else _m[f.__code__])
numba.njit=_una
import cartera_lucid as CL
from edgelab import costos
from edgelab.sdk import senales as S
from edgelab.holdout import a5_bloque
O='E:/EdgeLab-turnos/flujo_20261222/'; cal=np.array([int(x) for x in pd.bdate_range('2018-01-01','2026-09-30').strftime('%Y%m%d') if a5_bloque(int(x))=='DESC']); y=cal>=20220101
MIC=dict(ES='MES',NQ='MNQ',YM='MYM',RTY='M2K'); PA={k:([],[]) for k in ('ibs','fomc','mes','siempre')}; ops=[]
for s,mi in MIC.items():
    M=S.cargar(s); e=M.primera(M.O,-330,5); z={955:M.primera(M.O,955,5),835:M.primera(M.O,835,5)}; h,l=M.rango(-355,955); tr=h-l; at=pd.Series(tr).rolling(20,min_periods=12).mean().shift(1).to_numpy(); fr=costos.friccion_rt_puntos(mi)
    L=np.where(np.isfinite(M.L),M.L,np.inf); a=M.col(-330)
    for k,f,fin in (('ibs',lambda M:S.ibs(M,.10),955),('fomc',S.pre_fomc,835),('mes',S.cambio_de_mes,955),('siempre',S.siempre,955)):
        q=f(M)['activa']&np.isfinite(e)&np.isfinite(z[fin])&np.isfinite(at)&(at>0)&np.isin(M.ses,cal); mn=L[:,a:M.col(fin)].min(1); st=e-1.5*at; toca=mn<=st; x=np.where(toca,st,z[fin])-e
        R=(x-fr)/at; r=pd.Series(R[q],M.ses[q]); m=pd.Series(((np.maximum(mn,st)-e-fr)/at)[q],M.ses[q]); PA[k][0].append(r); PA[k][1].append(m); ops.append(dict(pata=k,mercado=s,n=int(q.sum()),bruto=(x/at)[q].mean(),neto=R[q].mean(),neto22=R[q&(M.ses>=20220101)].mean()))
    del M
print(pd.DataFrame(ops).round(3).to_string(index=False)); X={}; N={}
for k,(r,m) in PA.items(): X[k]=pd.concat(r,axis=1).mean(axis=1).reindex(cal,fill_value=0.); N[k]=pd.concat(m,axis=1).mean(axis=1).reindex(cal,fill_value=0.).clip(upper=0)
A=pd.read_pickle(O+'ideas_cola/a_NQ.pkl')[0]['A2'].sort_values('en'); g={}
for d,x in A.groupby('fecha'):
    c=0.
    for v in x.R:
        c+=v
        if v<0: break
    g[d]=c
X['banda']=pd.Series(g).reindex(cal,fill_value=0.); N['banda']=np.minimum(X['banda'],np.where(X['banda']!=0,-1.05,0))      # peor punto del día: el stop entero, conservador
fr=costos.friccion_rt_puntos('MNQ')
for k in 'RZ': d=pd.read_pickle(f'E:/EdgeLab-turnos/modulos/{k}.pkl'); X[k]=d.neto.groupby(d.fecha).sum().reindex(cal,fill_value=0.); N[k]=((d.mae_usd/(d.qty*20)/d.entry_price*1e4)-d.costo).groupby(d.fecha).sum().reindex(cal,fill_value=0.).clip(upper=0)
sh=lambda v,q=slice(None):round(v[q].mean()/v[q].std()*252**.5,2)
for k in X: print(f'{k:8s} Sharpe {sh(X[k])} 2022+ {sh(X[k],y)} días activos/mes {(X[k]!=0).sum()/len(cal)*21:.1f}')
Z=pd.DataFrame(X)/pd.DataFrame(X).std(); ZN=pd.DataFrame({k:N[k]/X[k].std() for k in X}); print(Z.drop(columns='siempre').corr().round(2).to_string())
CB={'banda':['banda'],'swing':['ibs','fomc'],'swing+mes':['ibs','fomc','mes'],'banda+swing':['banda','ibs','fomc'],'banda+swing+mes':['banda','ibs','fomc','mes'],'R+Z':['R','Z'],'R+Z+banda':['R','Z','banda'],'R+Z+swing':['R','Z','ibs','fomc'],'todas':['R','Z','banda','ibs','fomc']}
F=[]
for n,ms in CB.items():
    v=Z[ms].sum(axis=1); w=ZN[ms].sum(axis=1)
    for cta in ('50K','150K'):
        for rg in (.06,.09,.12,.18,.25,.35):
            k=rg*CL.CUENTAS[cta][2]/v.std(); r=dict(cartera=n,Sh=sh(v),Sh22=sh(v,y),cta=cta,rg=rg)
            for nm,ff in (('dev',1.),('med',.5),('cero',0.)): u=CL._sim_cuenta((v*k).to_numpy(),(v*k).mean()*ff,3000,7,cta,xmin=(w*k).to_numpy()); r[nm+'_pasa']=u['pasa']; r[nm+'_ev']=u['ev']; r[nm+'_dias']=u['dias']
            F.append(r)
F=pd.DataFrame(F); F.to_csv('patas.csv',index=False); pd.set_option('display.width',220); print('tamaño ideal, sin redondear a contratos'); print(F.sort_values('med_ev',ascending=False).groupby(['cta','cartera']).head(1).sort_values(['cta','med_ev']).round(2).to_string(index=False))
B=pd.read_pickle(O+'ideas_cola/series_b.pkl'); rng=np.random.default_rng(0); q=pd.concat([B[('RQ5',s)] for s in MIC]); q=q[q.lado>0]; M=S.cargar('ES'); c=S.cambio_de_mes(M); act=pd.Series(c['activa'],M.ses); act=act[act.index>=20180101]
d=q.groupby('fecha').R.mean(); f=lambda a:(lambda m:d[m].mean()-d[~m].mean())(a.reindex(d.index).fillna(False).to_numpy(bool)); real=f(act); pl=np.array([f(pd.Series(np.roll(act.to_numpy(),int(k)),act.index)) for k in rng.integers(25,len(act)-25,2000)]); print('RQ5 compras en cambio de mes, 4 índices: dif',round(real,3),'p',round((np.sum(pl>=real)+1)/2001,3))
