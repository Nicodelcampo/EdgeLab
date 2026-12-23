"""Filtro del voto (umbral fijo 0,5) sobre V y ORB con y sin contexto. Uso: lente3.py viejo|nuevo"""
import pickle,sys,numpy as np,pandas as pd; sys.path.insert(0,'E:/EdgeLab-sistema'); from edgelab.forja.datos import particion
if sys.argv[1]=='viejo':
    z=next(p for p in (pickle.load(open(f'voto_{w}.pkl','rb')) for w in range(3)) if 'NQ' in p)['NQ']; e=lambda H:H/np.sqrt(np.nanmean(H[z['parte']==1]**2)); V={'real':e(z['H']['real'][0]),'falso':e(z['H']['falso'][0])}; ses=z['ses']
else: q=pickle.load(open('voto_nq.pkl','rb')); V,ses=q['V'],q['ses']
I=pd.Series(np.arange(len(ses)),ses); O=pd.read_pickle('ops_vorb.pkl'); ts=lambda v:round(v.mean()/v.std()*len(v)**.5,2) if len(v)>5 else None
for k,o in O.items():
    o=o[o.ses.isin(I.index)].copy(); o['p']=particion(o.ses.to_numpy()); o=o[o.p>0]; i=I.reindex(o.ses).to_numpy(); b=((o.e-930)//5).to_numpy()
    for n in V: o[n]=V[n][i,b]*o.lado
    for per,x in (('2018+ examen',o[(o.ses>20180000)&(o.p==2)]),('2018+ taller',o[(o.ses>20180000)&(o.p==1)]),('vieja examen',o[(o.ses<20180000)&(o.p==2)])):
        r=[f'{k:8s}{per:13s} todas n {len(x):4d} neto {x.n.mean():+.3f} t {ts(x.groupby("ses").n.sum())}']
        for n in V:
            for nm,y in (('favor',x[x[n]>=.5]),('nada',x[x[n].abs()<.5]),('contra',x[x[n]<=-.5])):
                if len(y)>7: r.append(f'{n[:4]} {nm} {len(y)} {y.n.mean():+.3f} ({ts(y.groupby("ses").n.sum())})')
        print(' | '.join(r))
