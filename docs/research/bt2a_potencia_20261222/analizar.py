import sys,glob,json; sys.path.insert(0,'E:/EdgeLab-sistema')
import numpy as np,pandas as pd
from edgelab.holdout import a5_bloque
D=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob('resn/bt2a_*.parquet'))],ignore_index=True); assert {a5_bloque(int(f)) for f in D.fecha.unique()}=={'DESC'}
for f in sorted(glob.glob('resn/info_*.json')):
    m=json.load(open(f)); print(f[10:-5],'vela',m[0]['vela'],'rango',round(m[0]['rangos'][str(m[0]['vela'])],1),'días',sum(x['dias'] for x in m[1:]),'costo/ATR',round(np.mean([x['coste_med'] for x in m[1:]]),3),'px',m[-1]['px_med'])
D['noche']=~D.mn.between(571,899); D['h']=D.mn//30
def clus(x,f):
    ok=np.isfinite(x); x,f=x[ok],f[ok]; m=x.mean(); s=pd.Series(x-m).groupby(f).sum().to_numpy(); se=np.sqrt((s**2).sum())/len(x); return m,se,len(x)
U={'union':(1,2),'falso':(3,4,5,6,7,8),'solo':(0,)}
def tomar(cfg,uso,noche):
    q=D[(D.cfg==cfg)&D.cod.isin(U[uso])&(D.noche==noche)]; return q.drop_duplicates(['sym','fecha','mn','lado']) if uso=='union' else q
def medir(q,b,h='r60'):
    k=['sym','h']; y=b.groupby(k)[h].mean(); base=y.reindex(pd.MultiIndex.from_frame(q[k])).to_numpy(); return q[h].to_numpy()-q.coste.to_numpy(),q[h].to_numpy()-base
G={'todos':None,'NQ':['NQ'],'sin NQ':[s for s in D.sym.unique() if s!='NQ'],'otros índices':['ES','YM','RTY'],'primaria sin 6J 6B ZB':['ES','YM','RTY','GC','6E','MBT'],'oro':['GC'],'FX+bonos+cripto':['6E','6J','6B','ZB','MBT']}
R=[]
for noche in (False,True):
    b=tomar(-1,'union',noche)
    for cfg in (0,1,2,3):
        q=tomar(cfg,'union',noche); fa=tomar(cfg,'falso',noche)
        for g,l in G.items():
            a=q if l is None else q[q.sym.isin(l)]; c=fa if l is None else fa[fa.sym.isin(l)]; bb=b if l is None else b[b.sym.isin(l)]
            if len(a)<30: R.append((noche,cfg,g,len(a))); continue
            n,e=medir(a,b); f=a.fecha.to_numpy(); m1,s1,_=clus(n,f); m2,s2,_=clus(e,f); w=a.fecha.to_numpy()<20260301
            R.append((noche,cfg,g,len(a),len(np.unique(f)),a.r60.mean(),m1,m1/s1,m2,m2/s2,2.8*s2,n[w].mean(),n[~w].mean(),(bb.r60-bb.coste).mean(),(c.r60-c.coste).mean()))
T=pd.DataFrame(R,columns=['noche','cfg','grupo','n','dias','bruto','neto','t_neto','exceso','t_exc','MDE80','neto_mitad1','neto_mitad2','neto_estado','neto_falso']); pd.set_option('display.width',250); print(T.round(3).to_string(index=False)); T.to_csv('resumen.csv',index=False)
for cfg in (0,1,2,3):
    q=tomar(cfg,'union',False); b=tomar(-1,'union',False); X=[]
    for s,a in q.groupby('sym'):
        if len(a)<15: continue
        n,e=medir(a,b); m,se,_=clus(n,a.fecha.to_numpy()); m2,s2,_=clus(e,a.fecha.to_numpy()); X.append((s,len(a),m,se,m2,s2))
    X=pd.DataFrame(X,columns=['sym','n','neto','se','exc','se_e']); print('cfg',cfg); print(X.round(3).to_string(index=False))
    if not len(X): continue
    for a,s in (('neto','se'),('exc','se_e')):
        w=1/X[s]**2; m=(w*X[a]).sum()/w.sum(); Q=(w*(X[a]-m)**2).sum(); print('  meta',a,round(m,3),'z',round(m*w.sum()**.5,2),'Q',round(Q,1),'gl',len(X)-1,'(ignora correlación entre índices)')
    if len(q)<30: continue
    for h in ('r15','r30','r60','r120','rc'):
        n,e=medir(q,b,h); m,se,_=clus(n,q.fecha.to_numpy()); m2,s2,_=clus(e,q.fecha.to_numpy()); print('  ',h,'neto %.3f t %.2f exceso %.3f t %.2f'%(m,m/se,m2,m2/s2))
