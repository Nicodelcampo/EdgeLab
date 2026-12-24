"""Division taller/examen y medidas comunes."""
import os,sys; AQ='E:/EdgeLab-turnos/flujo_20261222/transfer'; sys.path[:0]=['E:/EdgeLab-turnos/flujo_20261222/cien',AQ]; os.chdir('E:/EdgeLab-turnos/flujo_20261222/cien')
import numpy as np,pandas as pd,numba as nb,motor
from motor import M,t,ev,cb,etf,nm,fm,hora,de,sg
from edgelab import holdout,costos
_m=pd.date_range('2006-01-01','2026-09-30'); _k=(_m.year*10000+_m.month*100+_m.day).to_numpy(); _d=holdout.mascara_a5_desc(_k); _ym=np.unique(_k[_d]//100); EXA=set()
for y in np.unique(_ym//100):
    for i,q in enumerate(_ym[_ym//100==y]):
        if (3*i+y)%7<3: EXA.add(int(q))
def examen(f): return np.isin(np.asarray(f)//100,list(EXA))
def tt(v): v=np.asarray(v,float); return v.mean()/v.std()*len(v)**.5 if len(v)>15 and v.std()>0 else np.nan
def dia(ses,y): return pd.Series(np.asarray(y,float)).groupby(np.asarray(ses)).sum()
def tdia(ses,y): return tt(dia(ses,y))
if __name__=='__main__':
    print('meses DESC',len(_ym),'examen',len(EXA)); o=pd.read_pickle('../matriz/ops_repo.pkl'); u=pd.unique(o.fecha); u=u[u<20261001]; u=u[holdout.mascara_a5_desc(u)]; o=o[o.fecha.isin(u)&o.x.notna()]; o['ex']=(o.fecha//100).isin(EXA)
    g=o.groupby(['camp','est','ex','fecha'],observed=True).x.sum().groupby(['camp','est','ex'],observed=True).agg(['mean','std','size']); g['t']=g['mean']/g['std']*g['size']**.5; T=g.t.unstack('ex'); N=g['size'].unstack('ex'); T=T[(N.min(axis=1)>=30)].dropna(); T.columns=['ta','ex']; print('estrategias viejas medibles',len(T),'campañas',T.index.get_level_values(0).nunique())
    raz=N.loc[T.index].pipe(lambda n:(n[True]/n[False])**.5)
    def ind(q,n): 
        if len(q)<3: return
        print('%-44s n %4d | t taller %.2f examen %.2f | retencion %.2f | positivas %.0f%%'%(n,len(q),q.ta.mean(),q.ex.mean(),(q.ex/raz[q.index]).mean()/q.ta.mean(),100*(q.ex>0).mean()))
    ind(T,'todas'); 
    for u in(1,1.65,2,3): ind(T[T.ta>u],f'elegidas t taller > {u}')
    B=T.sort_values('ta').groupby(level=0).tail(1); ind(B[B.ta>0],'mejor de cada campaña'); ind(B[B.ta>1.65],'mejor de cada campaña con t>1,65'); ind(B[B.ta>2],'mejor de cada campaña con t>2'); print('pendiente examen sobre taller',np.polyfit(T.ta,T.ex/raz,1).round(2)); T.to_pickle(AQ+'/viejas.pkl')
