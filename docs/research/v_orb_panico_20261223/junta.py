"""Miedo fuerte (VIX > 1,2 veces su media de 10) por tramo y de dia; union de las tres patas y molde de cobro."""
from pan2 import *; sys.path.append('E:/EdgeLab-turnos/flujo_20261222/cobro_rapido'); from molde import mejor
print('\n== MIEDO FUERTE'); f=lambda lo,cmin,o,mks=mk,rot=0: ops(lambda c,q:c>=cmin,o,mks,rot).pipe(lambda d:d[v(d.ses)>lo]); Q={}
for lo in(1.15,1.2,1.25,1.3):
    Q[f'sesion VIX>{lo} caida>=2']=fila(f(lo,2,STN)); Q[f'dia 0930-1555 VIX>{lo} caida>=2']=fila(f(lo,2,dict(e=t('0930'),x=F,st=1.)))
Q['dia 1000 VIX>1.2']=fila(f(1.2,2,dict(e=t('1000'),x=F,st=1.))); Q['noche VIX>1.2']=fila(f(1.2,2,dict(e=U,x=t('0925'),st=1.))); Q['sesion VIX>1.2 EMD']=fila(f(1.2,0,STN,['EMD'])) if 0 else {}
print(pd.DataFrame({k:q for k,q in Q.items() if q}).T.round(3).to_string())
A=pd.read_pickle('diario_nq.pkl') if os.path.exists('diario_nq.pkl') else pd.read_pickle('E:/EdgeLab-turnos/flujo_20261222/tres/diario_nq.pkl'); S2=S.copy(); fu=f(1.2,2,STN); S2['MIEDO']=((fu.g-fu.c)).groupby(fu.ses).sum().reindex(S.index).fillna(0)/4

from edgelab.holdout import mascara_a5_desc
def modu(k):
    d=pd.read_pickle(f'E:/EdgeLab-turnos/modulos/{k}.pkl'); s=pd.to_datetime(d.entry_time_utc,utc=True).dt.tz_convert('America/New_York'); s=(s+pd.Timedelta(hours=6)).dt.strftime('%Y%m%d').astype(int).to_numpy(); q=mascara_a5_desc(s); d,s=d[q],s[q]; z=PN('NQ'); at=pd.Series(z.at,z.X.ses)
    n=(d.pnl_pts/d.qty.where(d.qty>0,1)*0+d.pnl_pts).to_numpy()-1.55; return pd.Series(n/at.reindex(s).to_numpy(),s).groupby(level=0).sum()
from base3 import PN
from it2 import una,sv,orb
import v1
c2=lambda z:((np.nan_to_num(pc(z.toq))>.5).astype(int)+(np.nan_to_num(pc(z.dvix),nan=1)<.6)+(z.noche>.1))>=2
from base3 import pc
A=A.sort_index(); I=A.loc[20180101:].index; J=pd.concat([A.loc[20180101:][['V_ctx2','ORB(3, 12)','UNION']],S2.reindex(I)],axis=1).fillna(0); T3={k:modu(k).reindex(I).fillna(0) for k in 'TRZ'}
for k,v_ in T3.items(): print(k,'Sharpe solo',round(sh(v_),2),'dias',int((v_!=0).sum()))
J=J/J.std(); J['TRZ']=sum(v_/v_.std() for v_ in T3.values()); J['TRZ']/=J.TRZ.std(); print('correlaciones'); print(J[['TRZ','V_ctx2','ORB(3, 12)','UNION','PANICO','PANICO_dosis']].corr().round(2).to_string()); R={}
for n,c in {'TRZ':dict(TRZ=1),'UNION':dict(UNION=1),'PANICO_dosis':dict(PANICO_dosis=1),'UNION+PANICO':dict(UNION=1,PANICO_dosis=.7),'TRZ+PANICO':dict(TRZ=1,PANICO_dosis=.5),'TRZ+UNION':dict(TRZ=1,UNION=.7),'TRZ+V+PANICO':dict(TRZ=1,V_ctx2=.5,PANICO_dosis=.5),'TODO':dict(TRZ=1,UNION=.7,PANICO_dosis=.5)}.items():
    p=sum(J[k]*w for k,w in c.items()); ex=exa(p.index); m=p.groupby(p.index//100).sum(); vol,x=mejor(p.to_numpy()); eq=p.cumsum()/p.std(); R[n]=dict(sh=sh(p),taller=sh(p[~ex]),examen=sh(p[ex]),y23=sh(p[p.index>20230000]),y25=sh(p[p.index>20250000]),mes_pos=(m>0).mean(),dias_op=(p!=0).mean()*21,caida_vol_anual=float((eq.cummax()-eq).max()/16),vol=vol,**x)
print(pd.DataFrame(R).T.round(2).to_string())
