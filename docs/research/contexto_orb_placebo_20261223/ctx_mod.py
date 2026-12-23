"""Contexto 2 de 3 (fijo, el del ORB) sobre los 14 modulos: neto con >=2 contra <2, contra el contexto corrido entre fechas. Dos colas."""
import sys,numpy as np,pandas as pd; sys.path[:0]=['E:/EdgeLab-turnos/flujo_20261222/tres']; from base3 import *; from edgelab.holdout import mascara_a5_desc
z=PN('NQ'); ses=z.X.ses; L=[]
for k in 'A1 A20 C E F N P Q R S T V W Z'.split():
    y=pd.read_pickle(f'E:/EdgeLab-turnos/modulos/{k}.pkl'); s=y.fecha.astype(int).to_numpy(); y=y[mascara_a5_desc(s)&(s<20261001)]; ny=pd.to_datetime(y.entry_time_utc,utc=True).dt.tz_convert('America/New_York'); y=y[(ny.dt.hour*60+ny.dt.minute).between(570,959)]; L.append(pd.DataFrame(dict(m=k,ses=y.fecha.astype(int).to_numpy(),s=y.side.to_numpy(float),z=(y.neto/y.neto.std()).to_numpy())))
D=pd.concat(L,ignore_index=True); I=np.flatnonzero(z.ok&np.isin(ses,D.ses.unique())); D=D[D.ses.isin(ses[I])].reset_index(drop=True); i=np.searchsorted(ses[I],D.ses); N=len(I); y=(D.z-D.groupby('m').z.transform('mean')).to_numpy(); mod=D['m'].astype('category').cat.codes.to_numpy(); s=D.s.to_numpy(); a=np.nan_to_num(pc(z.toq))[I]>.5; v=np.nan_to_num(pc(z.dvix),nan=1)[I]<.6; n=np.nan_to_num(z.noche)[I]
def q(k,u): j=(i+k)%N; c=dict(ayer=a[j]*1,vix=v[j]*1,noche=(s*n[j]>.1)*1); return (sum(c.values())>=2)*1. if u=='2 de 3' else c[u]*1.
def t(k,u,sel=None):
    x=q(k,u); o=np.ones(len(x),bool) if sel is None else sel; r=x-(np.bincount(mod[o],x[o],14)/np.maximum(np.bincount(mod[o],minlength=14),1))[mod]; w=np.bincount(i[o],(r*y)[o],N); return w.sum()/np.sqrt((w**2).sum())
print('ops',len(D),'fechas',N)
for u in ('2 de 3','ayer','vix','noche'):
    for nm,o in (('todos',None),('sin W',(D['m']!='W').to_numpy())): T=np.array([t(k,u,o) for k in [0,*range(10,N-9,2)]]); x=q(0,u)>0; o2=np.ones(len(x),bool) if o is None else o; print(f'{u:7s}{nm:6s} con {int((x&o2).sum())} {D.z[x&o2].mean():+.3f} sin {D.z[~x&o2].mean():+.3f} t {T[0]:+.2f} placebo {T[1:].mean():+.2f}+-{T[1:].std():.2f} p {(1+(np.abs(T[1:]-T[1:].mean())>=abs(T[0]-T[1:].mean())).sum())/len(T):.3f}')
D['q']=q(0,'2 de 3')>0; print(D.groupby(['m','q']).z.agg(['size','mean']).unstack().round(3).to_string()); print(D.groupby([D.ses//10000,'q']).z.mean().unstack().round(3).T.to_string())
for n_,o in (('todo',D.q|True),('con contexto',D.q)): u=np.bincount(i[o],D.z[o],N); print('canasta',n_,int(o.sum()),'suma',round(u.sum(),1),'Sharpe',round(u.mean()/u.std()*252**.5,2))
