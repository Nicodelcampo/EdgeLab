import sys; sys.path.insert(0,'.')
import numpy as np, pandas as pd
from edgelab.research import movimiento_costo as MC
from edgelab import costos
MIC={"ES":"MES","NQ":"MNQ","YM":"MYM","RTY":"M2K"}
rows=[]
for s,mi in MIC.items():
    A=MC.aperturas(s,[570,959,1080,1140,90],("DESC",)); A=A[~A.empalme.astype(bool)]
    lg=lambda a,b: np.log(A[b]/A[a])*1e4
    dias=pd.to_datetime(A.index.astype(str),format="%Y%m%d"); cont=(dias.to_series().diff().dt.days<=4).to_numpy()
    prev=lg(570,959).shift(1).where(cont); venta=prev<=prev.rolling(250,min_periods=125).quantile(1/3).shift(1)
    for ent,mult in ((1080,2.0),(1140,1.0)):
        r=lg(ent,90).dropna(); U=r.rolling(120,min_periods=60).std().shift(1); r=r.reindex(A.index); U=U.reindex(A.index); c=costos.friccion_rt_puntos(mi,'base')*mult/A[ent]*1e4
        q=pd.DataFrame(dict(f=A.index,m=s,ent=ent,R=(r-c)/U,b=r/U,pb=r,cpb=c,v=venta)).dropna(); rows.append(q[q.v.astype(bool)])
D=pd.concat(rows)
for ent,g in D.groupby('ent'):
    m=g.groupby(g.f//100).R.sum(); t=m.mean()/m.std()*len(m)**.5
    ep=g.groupby(np.select([g.f<20150101,g.f<20220101],['08-14','15-21'],'22-26')).agg(neto=('R','mean'),bruto=('b','mean'),n=('R','size')).round(3).to_dict('index')
    print(ent,'ops',len(g),'meses',len(m),'neto',round(g.R.mean(),3),'bruto',round(g.b.mean(),3),'t_mes',round(t,2),ep)
for ent,g in D.groupby('ent'):
    print(ent, g.groupby([np.select([g.f<20150101,g.f<20220101],['08-14','15-21'],'22-26'),'m']).agg(pb=('pb','mean'),c=('cpb','mean'),n=('pb','size')).round(2).unstack(0).to_string())
