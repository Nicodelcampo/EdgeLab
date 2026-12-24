"""PANICO, iteracion 1: a que hora se gana, entradas, salidas, dosis y frecuencia. Solo DESC."""
import os; os.chdir('E:/EdgeLab-turnos/flujo_20261222/razones'); import sys; sys.path[:0]=['E:/EdgeLab-turnos/flujo_20261222/razones']
import io,contextlib
from panico import *; import bloques as BB; from vara import EXA
M=BB.M; t=BB.t; corre=BB.corre; mk=CL['IND']; exa=lambda s:np.isin(np.asarray(s)//100,list(EXA)); QC=pd.DataFrame({m:(ca[i]) for i,m in enumerate(mk)},index=D); QM=pd.DataFrame({m:(mi[i]) for i,m in enumerate(mk)},index=D)
meses=len(np.unique(D[ok.any(0)]//100))
def ops(cond,o,mks=mk,rot=0):
    L=[]
    for m in mks:
        X=M(m); c=QC[m].reindex(X.ses).fillna(0).to_numpy(); f=QM[m].reindex(X.ses).fillna(0).to_numpy(); s=cond(c,f).astype(float); s,g,k=corre(X,{**{q:(v(X) if callable(v) else v) for q,v in o.items()},'s':s},rot); L.append(pd.DataFrame(dict(m=m,ses=s,g=g,c=k)))
    return pd.concat(L)
def fila(d,P=()):
    n=d.g-d.c; p=n.groupby(d.ses).sum(); y=p.index//10000; w=(n.groupby(d.ses).sum()/4).reindex(D[ok.any(0)]).fillna(0); ex=exa(d.ses); r=dict(ops=len(d)/meses,dias=len(p)/meses,bruto=d.g.mean(),neto=n.mean(),t=tt(p),sh=w.mean()/w.std()*252**.5,taller=n[~ex].mean(),examen=n[ex].mean(),t12_18=tt(p[y<2019]),t19=tt(p[y>=2019]),y22=n[d.ses>=20220101].mean(),peor=p.min()/4)
    if P: v=[q.g.mean() for q in P]; r['exceso']=d.g.mean()-np.mean(v)
    return r
F=t('1555'); U=t('1805'); b=lambda c,f:(c>=3)&(f>=2)
if __name__=='__main__':
    pd.set_option('display.width',260); H=['1805','2000','0000','0300','0600','0800','0930','1000','1030','1100','1200','1300','1400','1500','1555']; q=[]
    for m in mk:
        X=M(m); s=b(QC[m].reindex(X.ses).fillna(0),QM[m].reindex(X.ses).fillna(0)).to_numpy()&X.desc; q.append(pd.DataFrame({h2:X.mv(t(h1),t(h2))[s] for h1,h2 in zip(H,H[1:])},index=X.ses[s]))
    q=pd.concat(q).groupby(level=0).mean(); print('ganancia por tramo (ATR, t):',{h:(round(float(v.mean()),3),round(tt(v),1)) for h,v in q.items()})
    ST=dict(e=U,x=F,st=1.5); V={'base sesion':(b,ST),'solo dia 0930':(b,dict(e=t('0930'),x=F,st=1.)),'dia 1000':(b,dict(e=t('1000'),x=F,st=1.)),'dia 0930 limite .2':(b,dict(e=t('0930'),x=F,st=1.,lim=.2,ex=t('1200'))),'limite .25 noche':(b,dict(e=U,x=F,st=1.5,lim=.25,ex=t('0930'))),'desde 0300':(b,dict(e=t('0300'),x=F,st=1.2)),'stop 1':(b,dict(e=U,x=F,st=1.)),'sin stop':(b,dict(e=U,x=F)),'objetivo .8':(b,dict(e=U,x=F,st=1.5,tg=.8)),'hasta 1645':(b,dict(e=U,x=t('1645'),st=1.5)),
     'dia si noche subio':(b,dict(e=t('0930'),x=F,st=1.)),'caida2 miedo2':(lambda c,f:(c>=2)&(f>=2),ST),'caida3 miedo1':(lambda c,f:(c>=3)&(f>=1),ST),'caida2 miedo1':(lambda c,f:(c>=2)&(f>=1),ST),'caida+2miedo>=6':(lambda c,f:(c>=1)&(f>=1)&(c+2*f>=6),ST),'caida+miedo>=5':(lambda c,f:(c>=1)&(f>=1)&(c+f>=5),ST),'caida4 miedo2':(lambda c,f:(c>=4)&(f>=2),ST)}
    R={}
    for k,(c,o) in V.items():
        if k=='dia si noche subio': o={**o}; f0=c; L=ops(c,o); Z=pd.concat([pd.Series(M(m).mv(U,t('0930')),pd.MultiIndex.from_product([[m],M(m).ses])) for m in mk]); z=Z.reindex(pd.MultiIndex.from_arrays([L.m,L.ses])).to_numpy(); R[k+' SI']=fila(L[z>0]); R[k+' NO']=fila(L[z<=0]); continue
        R[k]=fila(ops(c,o),[ops(c,o,rot=r) for r in(47,109,211,307)])
    print(pd.DataFrame(R).T.round(3).to_string())
