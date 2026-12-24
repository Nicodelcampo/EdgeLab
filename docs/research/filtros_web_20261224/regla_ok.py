"""La regla congelada del ORB (regla.py, sin tocar) con el parquet corrido +1 minuto = reloj correcto. Solo DESC: REP no se vuelve a leer."""
import sys,importlib.util,pandas as pd,numpy as np
s=importlib.util.spec_from_file_location('r','E:/EdgeLab-sistema/docs/research/orb_contexto_nq_rep_20261223/regla.py'); R=importlib.util.module_from_spec(s); s.loader.exec_module(R)
m=pd.read_parquet(R.DATOS,columns=['open','high','low','close','volume'],filters=[('datetime','>=',pd.Timestamp('2016-01-01')),('datetime','<',pd.Timestamp('2026-09-30 21:00'))]); ny=m.index.tz_localize('UTC').tz_convert('America/New_York'); h=ny.hour*60+ny.minute; print('volumen crudo 0929,0930',[float(m.volume[h==k].median()) for k in(569,570)])
m.index=m.index+pd.Timedelta(minutes=1); m.index.name='datetime'; m.to_parquet('tmp_reloj.parquet')
for n,d in(('viejo',R.DATOS),('bueno','tmp_reloj.parquet')):
    o=R.operaciones(('DESC',),d)
    for c in('EVENTO','NADA'): e=o[o.clase==c]; g=e.R.groupby(e.fecha//100).sum(); print(n,c,len(e),'neto R',round(e.R.mean(),4),'adverso',round(e.R_adv.mean(),4),'Sharpe',round(g.mean()/g.std()*12**.5,2))
