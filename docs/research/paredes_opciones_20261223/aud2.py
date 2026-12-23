"""Reloj de los insumos y nulos corregidos. Solo dias D/T DESC de Astra; del futuro solo 15:30-16:30 NY del dia D."""
import sys,numpy as np,pandas as pd,pyarrow.parquet as pq,pyarrow.dataset as pds,pyarrow.compute as pc; sys.path.insert(0,'E:/EdgeLab-sistema')
W='C:/Users/Usuario/.codex/worktrees/ipc-l2-repo-audit/EdgeLab/runs/walls_01/'; s,fut=dict(QQQ=('QQQ','NQ'),SPY=('SPY','ES'))[sys.argv[1]]
D=pd.read_csv(W+s+'_diagnostic.csv',parse_dates=['d','t','e']); u=(D.hi-D.f)
# 1 reloj de la foto: dispersion de la base segun el minuto del futuro
q=pds.dataset('E:/EdgeLab-rev1206/data/m1nt8/%s_M1_nonadj_utc.parquet'%fut); lim=pd.Timestamp('2026-01-01')
x=q.to_table(columns=['datetime','close'],filter=(pc.field('datetime')>=pd.Timestamp('2018-01-01'))&(pc.field('datetime')<lim)).to_pandas(); x['datetime']=pd.to_datetime(x['datetime']) if 'datetime' in x else x.index
ny=x.datetime.dt.tz_localize('UTC').dt.tz_convert('America/New_York').dt.tz_localize(None); x=x.assign(dia=ny.dt.normalize(),m=ny.dt.hour*60+ny.dt.minute); x=x[x.dia.isin(D.d)&x.m.between(930,990)].pivot_table(index='dia',columns='m',values='close').reindex(D.d)
r=[]
for m in x.columns:
    b=np.log(x[m].to_numpy()/D.s.to_numpy()); b=pd.Series(b); e=(b-b.rolling(11,center=True,min_periods=6).median()).abs()*1e4; r.append((m,e.median(),e.quantile(.9),e.notna().sum()))
r=pd.DataFrame(r,columns=['m','med','p90','n']); r['hora']=r.m.map(lambda v:'%d:%02d'%divmod(int(v),60)); print(s,'RUIDO DE BASE (pb) por minuto del futuro'); print(r[r.m.isin([930,945,950,955,957,958,959,960,961,962,965,970,974,975,976,980,990])].round(2).to_string(index=False)); print('minimo mediana',r.loc[r.med.idxmin(),['hora','med']].tolist(),'minimo p90',r.loc[r.p90.idxmin(),['hora','p90']].tolist())
# 2 interes abierto: con que volumen cuadra
P='E:/options_data/%s_options.parquet'%s; f=pq.ParquetFile(P); print([c for c in f.schema_arrow.names]); dias=set(D.d)|set(D.t); dd=pd.to_datetime(sorted(dias)); par=D[(D.t-D.d).dt.days==1][['d','t']].iloc[::6]; need=pd.DatetimeIndex(sorted(set(par.d)|set(par.t)))
L=[]
ds_=pds.dataset(P); ty=ds_.schema.field('date').type
import pyarrow as pa
vals=pa.array(need.to_pydatetime()).cast(ty) if not pa.types.is_string(ty) else pa.array(need.strftime('%Y-%m-%d'))
for b in ds_.scanner(columns=['date','expiration','strike','type','volume','open_interest'],filter=pc.field('date').isin(vals),batch_size=200000,use_threads=False).to_batches(): 
    if b.num_rows: L.append(b.to_pandas())
c=pd.concat(L); c['date']=pd.to_datetime(c.date); k=['expiration','strike','type']; a=par.merge(c,left_on='d',right_on='date').drop(columns='date').merge(c.rename(columns=dict(date='t',volume='v1',open_interest='o1')),on=['t']+k); a=a[(a.open_interest>0)&(a.o1>0)]; dO=(a.o1-a.open_interest).abs(); ch=dO>0
print('pares dia-contrato',len(a),'dias',a.d.nunique(),'OI cambia',round(ch.mean(),3)); print('|dOI| > volumen de D (si OI fuera del arranque del dia, ~0):',round((dO>a.volume)[ch].mean(),4),'| > volumen de T (si OI fuera del cierre del dia, ~0):',round((dO>a.v1)[ch].mean(),4)); big=ch&(dO>500); print('solo cambios >500:',round((dO>a.volume)[big].mean(),4),round((dO>a.v1)[big].mean(),4),int(big.sum()))
# 3 confluencia: distancia de la pared gamma (en %) de otro dia contra la banda de hoy
g=np.random.default_rng(1); gl,gh=(D.gl/D.f-1).to_numpy(),(D.gh/D.f-1).to_numpy(); w=(u/D.f).to_numpy(); con=lambda a,b,w:((np.abs(a/w+1)<=.1)|(np.abs(b/w-1)<=.1)).sum(); near=lambda n:np.clip(np.arange(len(w))+g.integers(-n,n+1,len(w)),0,len(w)-1)
print('confluencias reales',con(gl,gh,w)); 
for nm,fn in(('cualquier fecha',lambda:g.permutation(len(w))),('fecha vecina +-20',lambda:near(20))): z=[con(gl[p],gh[p],w) for p in(fn() for _ in range(500))]; print(' con la pared gamma de',nm,round(np.mean(z),1),'+-',round(np.std(z),1))
K=np.r_[D.gl*D.s/D.f,D.gh*D.s/D.f]; K=K[np.isfinite(K)]; S2=np.r_[D.s,D.s]; KK=np.r_[D.gl*D.s/D.f,D.gh*D.s/D.f]; o=np.isfinite(KK); di=np.abs(KK-S2)[o]; print('pared gamma: multiplo de 5:',round((np.abs(K/5-np.round(K/5))<1e-6).mean(),2),'de 10:',round((np.abs(K/10-np.round(K/10))<1e-6).mean(),2),'| a <=1 USD del precio',round((di<=1).mean(),2),'<=2',round((di<=2).mean(),2))
# 4 viernes
v=D.d.dt.dayofweek; vt=D.iv*np.sqrt((D.e-D.d).dt.days/365); print('semiancho % por dia de D (0=lun): como esta',(100*w)[v==v].__class__ and pd.Series(100*w).groupby(v).median().round(2).to_dict(),'| con vencimiento 1 sesion: IV*raiz(dias calendario/365)',(100*vt)[(D.e==D.t)].groupby(v).median().round(2).to_dict())
