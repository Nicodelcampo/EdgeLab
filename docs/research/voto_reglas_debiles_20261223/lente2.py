"""El voto contra explicaciones simples: mismo filtro con el signo del dia, VWAP, EMA, noche, ayer. Y por año, por modulo sin su media, y en dinero."""
import re; s=open('lente.py',encoding='utf8').read(); s=s[:s.index("D=pd.concat(L)")]
s=s.replace("y=pd.DataFrame(r);","\n    for c in SI: r[c]=SI[c][i,np.maximum(b.to_numpy()-1,0)]*x.side.to_numpy()\n    r['atr']=B.atr[i]; r['b']=b.to_numpy(); y=pd.DataFrame(r);")
pre='''
from edgelab.forja.carrera import *; from edgelab.forja.panel import FACTORES
or_,ca='E:/EdgeLab-fabrica/data/m1nt8','E:/EdgeLab-turnos/forja/velas'; BB={x:Base(x,or_,ca) for x in ('NQ','ES','RTY','YM','EMD','ZN','6E')}; B=BB['NQ']; P=Panel(B,186,BB,vix(or_)); FF=dict(zip(FACTORES,P.F)); assert (B.ses==z['ses']).all()
SI={c:np.nan_to_num(FF[c])/np.nanstd(FF[c]) for c in ('mov','vwap','osc','empuje','noche','ayer','clase','ruido')}
'''
i=s.index("L=[]")+4; s=s[:i]+pre+"\n"+s[i:].lstrip('\n; '); exec(s)
D=pd.concat(L); D['v']=np.where(D.real3>=.5,1,np.where(D.real3<=-.5,-1,0)); D['nm']=D.nz-D.groupby(['mod','parte']).nz.transform('mean')
ts=lambda y,c:(lambda v:round(v.mean()/v.std()*len(v)**.5,2))((y[c]).groupby(y.d).sum())
E=D[D.parte==2]
print('FILTROS SIMPLES en examen: neto a favor / en contra (>=0,5 desvios), dif t')
for c in ['real3',*SI]:
    a,b=E[E[c]>=.5],E[E[c]<=-.5]; w=E.assign(q=(np.sign(E[c])*(E[c].abs()>=.5)*E.nm)); print(f'  {c:8s}',len(a),round(a.nz.mean(),3),len(b),round(b.nz.mean(),3),'t (sin la media del modulo)',ts(w,'q'))
print('VOTO dentro de cada signo simple (examen, sin media del modulo)')
for c in('mov','vwap','osc','clase'):
    for g,n in((1,'con'),(-1,'contra')): y=E[np.sign(E[c])==g]; print('  ',c,n,'n',len(y),'voto a favor',round(y.nm[y.v==1].mean(),3),(y.v==1).sum(),'en contra',round(y.nm[y.v==-1].mean(),3),(y.v==-1).sum(),'t',ts(y.assign(q=y.v*y.nm),'q'))
X=np.c_[E.v,*[np.clip(E[c],-2,2) for c in SI]]; X=X-X.mean(0); co=np.linalg.lstsq(X,E.nm,rcond=None)[0]; e=E.nm-X@co; XX=np.linalg.inv(X.T@X); U=pd.DataFrame(X*e.to_numpy()[:,None]).groupby(E.d.to_numpy()).sum().to_numpy(); se=np.sqrt(np.diag(XX@(U.T@U)@XX)); print('regresion con todo junto, t agrupado por dia:',dict(zip(['voto',*SI],(co/se).round(2))))
print('por año, taller+examen: a favor / en contra'); y=D.assign(a=D.d//10000); y=y[y.v!=0].assign(k=lambda q:np.where(q.parte==2,'ex','ta')+np.where(q.v>0,'_favor','_contra')); print(y.groupby(['a','k']).nz.agg(['mean','size']).unstack().round(2).to_string())
print('CARTERA de los 13, desvios por dia, examen'); 
for n,w in(('todo',np.ones(len(E))),('sin las en contra',(E.v>=0)*1.),('solo a favor',(E.v>0)*1.),('doble a favor, cero en contra',(E.v>=0)+(E.v>0)*1.)):
    v=(E.nz*w).groupby(E.d).sum(); mm=v.groupby(v.index//100).sum(); print('  ',n,'ops',int((w>0).sum()),'t',round(v.mean()/v.std()*len(v)**.5,2),'meses +',round((mm>0).mean(),2),'peor caida/ganancia',round((v.cumsum().cummax()-v.cumsum()).max()/v.sum(),2))
print('ops en contra sin W:',E[(E.v<0)&(E['mod']!='W')].nz.agg(['size','mean']).round(3).to_dict(),'solo cortos/largos en contra',E[E.v<0].groupby('lado').nz.agg(['size','mean']).round(3).T.to_dict(),'a favor',E[E.v>0].groupby('lado').nz.agg(['size','mean']).round(3).T.to_dict())
