"""Junta todas las ordenes elegidas de cada mercado en una sola posicion por minuto y cobra costo solo por lo que esa posicion cambia."""
import sys,numpy as np,pandas as pd; k=int(sys.argv[1]); d=pd.read_pickle(f'pred_{k}.pkl'); tt=lambda x:x.mean()/x.std()*len(x)**.5; R=[]
def net(q,w):
    w=np.asarray(w,float); q=q.assign(w=w,gg=w*q.g,cc=w*q.c); E=pd.concat([pd.DataFrame(dict(mi=q.mi,ses=q.ses,t=q.ent,dp=q.w*q.lado)),pd.DataFrame(dict(mi=q.mi,ses=q.ses,t=q.ent+q.dur,dp=-q.w*q.lado))]); giro=E.groupby(['mi','ses','t']).dp.sum().abs().groupby(level=[0,1]).sum()/2
    z=q.groupby(['mi','ses']).agg(g=('gg','sum'),c=('cc','sum'),w=('w','sum')); z['c1']=z.c/z.w*giro; z['giro']=giro; D=z.groupby('ses')[['g','c','c1','giro','w']].sum(); D['n']=D.g-D.c1; a=D.index//10000; s=lambda x:x.mean()/x.std()*252**.5
    return dict(ops=len(q),bruto=D.g.sum()/D.w.sum(),costo=D.c.sum()/D.w.sum(),costo_neteado=D.c1.sum()/D.w.sum(),ahorro=1-D.c1.sum()/D.c.sum(),neto=D.n.sum()/D.w.sum(),t=tt(D.n),sh=s(D.n),sh_12_20=s(D.n[a<=2020]),sh_21=s(D.n[a>=2021]),dias_mes=21*len(D)/1977)
S={'todas':(d,1),'supera placebo':(d[d.buena],1),'modelo neto 10%':(d[d.PQ],1),'modelo neto + supera':(d[d.PQ&d.buena],1),'modelo bruto 10%':(d[d.GQ],1),'modelo bruto 10% + supera':(d[d.GQ&d.buena],1),'peso por prediccion, todas':(d,None),'peso por prediccion, supera':(d[d.buena],None)}
for n,(q,w) in S.items(): R.append(dict(k=k,regla=n,**net(q,np.ones(len(q)) if w else np.maximum(q.GP,0)+1e-9)))
pd.DataFrame(R).to_pickle(f'neteo_{k}.pkl')
