import sys; sys.path[:0]=['E:/EdgeLab-sistema','E:/EdgeLab-turnos/flujo_20261222/value_area']
import os,numpy as np,pandas as pd,va_retest as V
from edgelab.holdout import a5_bloque
from edgelab.costos import friccion_rt_puntos
s=sys.argv[1]; B='E:/EdgeLab-turnos/flujo_20261222/datos/m1nt8_v2'; f=f'{B}/{s}_M1_nonadj_utc.parquet'; f=f if os.path.exists(f) else f'E:/EdgeLab-rev1206/data/m1nt8/{s}_M1_nonadj_utc.parquet'
d=pd.read_parquet(f,filters=[('datetime','>=',pd.Timestamp('2008-01-01')),('datetime','<',pd.Timestamp('2026-09-30 22:00'))]); d.columns=[c.lower() for c in d.columns]
d.index=d.index.tz_localize('UTC').tz_convert('America/New_York').tz_localize(None); fe=(d.index+pd.Timedelta(hours=6)).strftime('%Y%m%d').astype(int).to_numpy(); u=np.unique(fe); d=d[np.isin(fe,[x for x in u if x<20261001 and a5_bloque(int(x))=='DESC'])]
d=d.rename(columns=dict(open='o',high='h',low='l',close='c',volume='v'))[list('ohlcv')]
P=V.preparar(d,s); dia,ci=V.matriz_dia(P); mn=P['mn']; prev=np.r_[np.nan,P['c'][:-1]]; vale=(mn>=571)&(mn<900)&(P['atr5']>0); R=[]
for fu in ('rth_prev','full_prev'):
    lvs={'real':V.niveles(P,fu),**{k:V.nivel_falso(P,fu,k) for k in ('+','-','otro')}}
    for nom,lv in lvs.items():
        for j,sg in ((0,1),(1,-1)):
            x=np.nan_to_num((P['c']-lv[j])*sg-.25*P['atr5'],nan=-1.)>0; cs=np.cumsum(x); a=P['ini'][dia]; ro=(cs-x-(cs[a]-x[a]))>0
            i=np.flatnonzero(vale&ro&(np.abs(prev-lv[j])<=.5*P['atr5'])); r=V.retornos(P,i,dia,ci)[:,2]*sg; R.append(pd.DataFrame(dict(fu=fu,nivel='real' if nom=='real' else 'falso',fecha=P['fe'][i],r=r,neto=r-friccion_rt_puntos(s)/P['atr5'][i])))
q=pd.concat(R).dropna(); q['ep']=pd.cut(q.fecha,[0,20171231,20211231,20250720,20260930],labels=['08-17','18-21','22-jul25','jul25-26']).astype(str)
for k,g in q.groupby(['nivel','ep']):
    # un valor por día: el día es la unidad
    m=g.neto.mean(); z=(g.neto-m).groupby(g.fecha).sum(); se=np.sqrt((z**2).sum())/len(g); print(s,*k,'velas',len(g),'días',g.fecha.nunique(),'bruto %.3f neto %.3f se %.3f t %.2f'%(g.r.mean(),m,se,m/se))
