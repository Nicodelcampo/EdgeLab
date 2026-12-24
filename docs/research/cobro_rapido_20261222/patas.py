import sys; sys.path[:0]=['E:/EdgeLab-sistema/tools','.']
import numpy as np,pandas as pd,cartera_lucid as C
from edgelab import holdout,costos
from molde import resumen
o=C.cargar(); cal=pd.bdate_range('2020-01-02','2026-07-31').strftime('%Y%m%d').astype(int).to_numpy(); cal=cal[holdout.mascara_a5_desc(cal)]
G={};M={};N={}
for k,d in o.items():
    i='NQ' if d.pv.iloc[0]==costos.tick_value_usd('MNQ')/costos.tick_size('MNQ') else 'ES'; m='MNQ' if i=='NQ' else 'MES'
    r=(d.pnl_pts-costos.friccion_rt_puntos(m,'base'))/d.riesgo_pts        # R con costo del micro
    G[k]=r.groupby(d.ses).sum().reindex(cal,fill_value=0.); M[k]=np.minimum(r,-.5).groupby(d.ses).sum().reindex(cal,fill_value=0.); N[k]=d.groupby('ses').size().reindex(cal,fill_value=0)
G,M,N=map(pd.DataFrame,(G,M,N)); an=cal//10000
print('dias DESC',len(cal)); t=pd.DataFrame(dict(ops_mes=N.mean()*21,R_op=G.sum()/N.sum(),sharpe=G.mean()/G.std()*252**.5,sh_2024=G[an>=2024].mean()/G[an>=2024].std()*252**.5)); print(t.round(3)); print(G.corr().round(2).to_string())
S={'RQ5':['RQ5_NQ','RQ5_ES'],'TRZ':['T_NQ','R_NQ','Z_NQ'],'TRZ+RQ5':['T_NQ','R_NQ','Z_NQ','RQ5_NQ','RQ5_ES'],'TRZV+RQ5+ES5N':['T_NQ','R_NQ','Z_NQ','V_NQ','RQ5_NQ','RQ5_ES','ES5N_ES'],'todas':list(G)}
for n,ms in S.items():
    w=1/G[ms].std(); x=(G[ms]*w).sum(axis=1); y=(M[ms]*w).sum(axis=1); s=x.std(); L=[]
    for v in (.5,.8,1.1):
        for f in (1,.5,0):
            sh=x.mean()*(1-f); e=resumen((x-sh)/s*v,(y-sh)/s*v,N=6000); L.append((v,f,e))
    print(f"\n{n}: ops/mes {N[ms].sum().sum()/len(cal)*21:.0f}, dias con operacion {(N[ms].sum(axis=1)>0).mean():.2f}, Sharpe {x.mean()/s*252**.5:.2f}")
    for v,f,e in L: print(f"  vol dia {v}% ventaja x{f}: pasa {e['pasa']:.2f} cobra12m {e['cobra']:.2f} cobra3m {e['cobra3m']:.2f} ruedas {e['dias']:.0f}")
