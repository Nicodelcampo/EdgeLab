from bloques import *
import os as _o; _o.chdir("E:/EdgeLab-turnos/flujo_20261222/cien")
X=M('ES'); r=pd.Series(X.r,X.q)[X.desc]
for n,s in {'VIX':VS.VIX,'VVIX':VS.VVIX,'VIX cboe':motor._cb().vix_close,'IV30 QQQ':QQ.iv30,'SPY':E('SPY')}.items():
    d=s.dropna().pct_change(); print(n,{k:round(r.corr(d.shift(k).reindex(r.index)),2) for k in(-1,0,1)})
import os; os.chdir("E:/EdgeLab-turnos/flujo_20261222/razones")
from panico import *
c=[]
for u in(1,2):
    q=(ca>=3)&(mi>=u)&ok; p=(q*Y[:,:,FO.index('sesion'),0]).sum(0)/4; k=ok.any(0); w=pd.Series(p,D)[k]; me=w.groupby(w.index//100).sum(); print('miedo>=',u,'ops/mes %.1f dias/mes %.1f'%(q.sum()/len(me),q.any(0).sum()/len(me)),'Sharpe %.2f'%(w.mean()/w.std()*252**.5),'t mensual %.2f'%tt(me.to_numpy()),'meses',len(me),'meses positivos entre los que operan %.2f'%(me[me!=0]>0).mean(),'2020+ Sharpe %.2f'%(lambda v:v.mean()/v.std()*252**.5)(w[w.index>=20200101]))
