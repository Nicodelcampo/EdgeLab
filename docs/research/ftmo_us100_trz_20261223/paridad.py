import pickle,numpy as np,pandas as pd
from edgelab.holdout import mascara_a5_desc
c=pd.read_csv('robot_cs.csv'); c=c[(c.fecha>=20180101)&(c.fecha<20261001)]; c=c[np.asarray(mascara_a5_desc(c.fecha.values))].copy(); c['t']=pd.to_datetime(c.ent); V=pickle.load(open('robot.pkl','rb')); print(c.groupby(['conf','mod']).size().to_dict())
for cf,P in(('nuevo',('T fabrica 1,25','R stop 0.5','Z45 stop 0.5')),('viejo',('T robot 1,0','R stop 0.5','Z40 stop 0.5'))):
    for n in P:
        v=V[n].copy(); v['t']=pd.to_datetime(v.t,unit='ns',utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None).dt.floor('min'); q=c[(c.conf==cf)&(c['mod'].str[0]==n[0])]; j=v.merge(q,on=['fecha','side'],suffixes=('_p','_c')); j=j[(j.t_p-j.t_c).abs()<=pd.Timedelta('2min')].drop_duplicates(['fecha','side','t_p']); cost=1.75e-4
        Rc=(q.pts-cost*q.px)/q.riesgo; Rp=(v.pts-cost*v.px)/v.riesgo; mm=sorted(set(v.fecha//100)|set(q.fecha//100)); sh=lambda r,f:(lambda m:m.mean()/m.std()*12**.5)(r.groupby(f//100).sum().reindex(mm,fill_value=0))
        print(f'{cf} {n:16s} py {len(v)} robot {len(q)} misma entrada {len(j)/max(len(v),1):.2f} corr pts {np.corrcoef(j.pts_p,j.pts_c)[0,1]:.2f} riesgo igual {(np.abs(j.riesgo_p/j.riesgo_c-1)<.03).mean():.2f} | R py {Rp.mean():.3f} Sh {sh(Rp,v.fecha):.2f} | R robot {Rc.mean():.3f} Sh {sh(Rc,q.fecha):.2f}')
        if n[0]=='T' and cf=='nuevo': f=v[~v.t.isin(j.t_p)]; print('  faltan por anio',(f.fecha//10000).value_counts().sort_index().to_dict()); print('  salidas robot',q.fin.value_counts().head(8).to_dict())
q=c[c.conf=='nuevo'].copy(); q['R']=(q.pts-1.75e-4*q.px)/q.riesgo; m=q.groupby(q.fecha//100).R.sum(); print('robot nuevo TRZ: Sh',round(m.mean()/m.std()*12**.5,2),'R/mes',round(m.mean(),2)); q=c[c.conf=='viejo'].copy(); q['R']=(q.pts-1.75e-4*q.px)/q.riesgo; m=q.groupby(q.fecha//100).R.sum(); print('robot viejo TRZ: Sh',round(m.mean()/m.std()*12**.5,2),'R/mes',round(m.mean(),2))
