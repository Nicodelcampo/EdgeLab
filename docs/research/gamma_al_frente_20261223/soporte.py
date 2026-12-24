"""Cuanto solapamiento hay si se usan operaciones largas que ya existen. Sin mirar ganancias: solo fecha, hora, lado, precio."""
import sys,numpy as np,pandas as pd; sys.path.insert(0,'E:/EdgeLab-sistema'); from edgelab.holdout import a5_bloque; from edgelab.forja.panel import Base
A=sys.argv[1]; W=pd.read_csv(A+'/walls_02/NQ_support.csv',parse_dates=['d','t']); W['ses']=W.t.dt.strftime('%Y%m%d').astype(int); W=W.set_index('ses')
b=Base('NQ','E:/EdgeLab-fabrica/data/m1nt8','E:/EdgeLab-turnos/forja/velas'); atr=pd.Series(b.atr,b.ses); L=[]
for k in 'A1 A20 C E F N P Q R S T V W Z'.split():
    try: y=pd.read_pickle(f'E:/EdgeLab-turnos/modulos/{k}.pkl')[['fecha','side','entry_time_utc','entry_price','exit_time_utc']]
    except FileNotFoundError: print('falta',k); continue
    y['fecha']=y.fecha.astype(int); y=y[(y.fecha<20261001)&(y.fecha.map(lambda f:a5_bloque(int(f))=='DESC'))]; y['m']=k; L.append(y)
D=pd.concat(L); D['ny']=pd.to_datetime(D.entry_time_utc,utc=True).dt.tz_convert('America/New_York'); D=D[(D.ny.dt.hour*60+D.ny.dt.minute).between(570,959)]
print('operaciones DESC en sesion NY',len(D),'fechas',D.fecha.nunique()); D=D[D.fecha.isin(W.index)]; w=W.reindex(D.fecha); D['atr']=atr.reindex(D.fecha).to_numpy(); px=D.entry_price.to_numpy()
D['ref']=w.ref.to_numpy(); print('con pared ese dia',len(D),'fechas',D.fecha.nunique(),'| entrada/ref p1 p50 p99',np.nanpercentile(px/D.ref,[1,50,99]).round(3))
for n in ('','p'):
    ar=(w['gh'+n].to_numpy()-px)/D.atr; ab=(px-w['gl'+n].to_numpy())/D.atr; D['frente'+n]=np.where(D.side>0,ar,ab)
for u in (.2,.4,.7): 
    v=(D.frente>0)&(D.frente<=u); q=(D.frentep>0)&(D.frentep<=u); k=int(v.sum()); f=D[v].fecha.nunique(); print(f'pared al frente a menos de {u} ATR: {k} ops ({k/len(D):.0%}) en {f} fechas; control vecino {int(q.sum())}; MDE80 una cola por fecha {2.49/f**.5:.2f} desvios')
D['u']=(D.frente>0)&(D.frente<=.4); print(D.groupby('m').agg(ops=('u','size'),frente=('u','sum')).T.to_string())
p=pd.read_csv(A+'/walls_03/pre_full.csv'); p=p[p.pass_cell&p.ses.isin(W.index)]; g=W.reindex(p.ses); r=np.where(p.lado>0,g.gh.to_numpy()-p.price,p.price-g.gl.to_numpy())/p.risk; print('PREAPERTURA con pared',len(p),'al frente <=1R',int(((r>0)&(r<=1)).sum()),'mediana de distancia en R',round(float(np.nanmedian(r)),1))
