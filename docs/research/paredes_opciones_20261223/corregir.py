"""Niveles de Astra con F a la hora real de la foto (16:05 NY) y banda por sesion. Solo geometria del dia D."""
import numpy as np,pandas as pd,pyarrow.dataset as pds,pyarrow.compute as pc
W='C:/Users/Usuario/.codex/worktrees/ipc-l2-repo-audit/EdgeLab/runs/walls_01/'
for s,fut in(('QQQ','NQ'),('SPY','ES')):
    D=pd.read_csv(W+s+'_diagnostic.csv',parse_dates=['d','t','e']); cut=(D.d+pd.Timedelta(hours=16,minutes=5)).dt.tz_localize('America/New_York').dt.tz_convert('UTC').dt.tz_localize(None)
    x=pds.dataset('E:/EdgeLab-rev1206/data/m1nt8/%s_M1_nonadj_utc.parquet'%fut).to_table(columns=['datetime','close'],filter=pc.field('datetime').isin(list(cut))).to_pandas(); x=x if 'datetime' in x else x.reset_index(); D['f2']=cut.map(x.set_index('datetime').close)
    ses=np.busday_count(D.d.values.astype('datetime64[D]'),D.e.values.astype('datetime64[D]')); w=(D.hi-D.f)/D.f; D['w2']=D.iv*np.sqrt((D.e-D.d).dt.days/365/ses)
    D['lo2'],D['hi2']=D.f2*(1-D.w2),D.f2*(1+D.w2); D['gl2'],D['gh2']=D.gl*D.f2/D.f,D.gh*D.f2/D.f; o=D.f2.notna(); sh=((D.f2/D.f-1).abs()/w)[o]
    c1=(D.low_match|D.high_match); c2=((D.gl2-D.lo2).abs()<=.1*(D.hi2-D.f2))|((D.gh2-D.hi2).abs()<=.1*(D.hi2-D.f2)); fri=D.d.dt.dayofweek==4
    print(s,'n',o.sum(),'corrimiento de los 4 niveles por la hora, en semianchos: mediana',round(sh.median(),3),'p90',round(sh.quantile(.9),3),'>0,1:',round((sh>.1).mean(),2),'| banda del viernes corregida/actual',round((D.w2/w)[fri].median(),2),'| confluencias antes',int(c1.sum()),'despues',int(c2.sum()),'en comun',int((c1&c2).sum()))
    D[['d','t','e','iv','f','f2','lo2','hi2','gl2','gh2']].to_csv('niveles_corregidos_%s.csv'%s,index=False)
