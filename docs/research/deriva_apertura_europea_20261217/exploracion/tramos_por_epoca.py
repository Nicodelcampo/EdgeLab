import sys, json; sys.path.insert(0,'.')
import numpy as np, pandas as pd
from edgelab.research import movimiento_costo as MC
from edgelab import costos
MIC={"ES":"MES","NQ":"MNQ","YM":"MYM","RTY":"M2K"}
EP=lambda f:np.select([f<20150101,f<20220101],["2008-14","2015-21"],"2022-26")
out={}
for s,mi in MIC.items():
    ms=[570,930,959,1080,90,210,569]
    A=MC.aperturas(s,ms,("DESC",)); A=A[~A.empalme.astype(bool)]
    lg=lambda a,b: np.log(A[b]/A[a])*1e4
    rd=lg(570,930); rl=lg(930,959); big=rd.abs()>=rd.abs().rolling(250,min_periods=125).quantile(2/3).shift(1)
    cm=costos.friccion_rt_puntos(mi,'base')/A[930]*1e4; cM=costos.friccion_rt_puntos(s,'base')/A[930]*1e4
    d=pd.DataFrame(dict(sig=np.sign(rd)*rl,big=big,cm=cm,cM=cM,ep=EP(A.index.to_numpy()))).dropna()
    d=d[d.big]
    out[f"{s}_ultima_media_hora_dia_grande"]={e:dict(n=len(g),bruto_pb=round(g.sig.mean(),2),t=round(g.sig.mean()/g.sig.std()*len(g)**.5,2),costo_micro_pb=round(g.cm.mean(),2),costo_mini_pb=round(g.cM.mean(),2)) for e,g in d.groupby('ep')}
    # noche tras venta: sesión previa 09:30->15:59 en tercio bajo
    dias=pd.to_datetime(A.index.astype(str),format="%Y%m%d"); cont=(dias.to_series().diff().dt.days<=4).to_numpy()
    prev=lg(570,959).shift(1).where(cont); venta=prev<=prev.rolling(250,min_periods=125).quantile(1/3).shift(1)
    # sesión f: 18:00 de la víspera = minuto 1080 de la sesión f (fecha operativa f)
    seg={"18:00-01:30":(1080,90),"01:30-03:30":(90,210),"03:30-09:29":(210,569),"18:00-09:29":(1080,569)}
    for n,(a,b) in seg.items():
        r=lg(a,b); c=costos.friccion_rt_puntos(mi,'base')/A[a]*1e4
        q=pd.DataFrame(dict(r=r,c=c,v=venta,ep=EP(A.index.to_numpy()))).dropna()
        out[f"{s}_noche_{n}"]={e:dict(n_venta=int(g.v.sum()),venta_pb=round(g.r[g.v.astype(bool)].mean(),2),resto_pb=round(g.r[~g.v.astype(bool)].mean(),2),sd_pb=round(g.r.std(),1),costo_micro_pb=round(g.c.mean(),2)) for e,g in q.groupby('ep')}
json.dump(out,open(sys.argv[1],'w'),indent=1)
for k,v in out.items(): print(k, v)
