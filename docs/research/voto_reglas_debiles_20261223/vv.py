"""Voto: posicion neta -> operar solo extremos. Umbral elegido en taller por neto; medido en examen. Real contra falso."""
import pickle,glob,sys,numpy as np,pandas as pd; sys.path.insert(0,'E:/EdgeLab-sistema'); from edgelab.forja.datos import MERCADOS,CLASE,particion
O={}
for f in glob.glob('voto_*.pkl'): O.update(pickle.load(open(f,'rb')))
def pos(H,ent,sal):
    P=np.zeros(H.shape,'int8'); p=np.zeros(len(H),'int8')
    for k in range(H.shape[1]):
        h=H[:,k]; p=np.where((p!=0)&(h*p<sal),0,p); p=np.where((p==0)&(np.abs(h)>=ent),np.sign(h),p).astype('int8'); P[:,k]=p
    return P
def cuenta(n,i,u,des=0):
    R=[]
    for m,z in O.items():
        H=z['H'][n][i]; t=z['parte']==1; esc=np.sqrt(np.nanmean(H[t]**2))+1e-9; h=H/esc; P=pos(h,u,u*.3); g=np.nansum(P*z['ret'],1); q=np.c_[np.zeros(len(P)),P,np.zeros(len(P))]; ncam=np.abs(np.diff(q,axis=1)).sum(1)/2; ok=(z['parte']>0)&np.isfinite(z['costo'])&np.isfinite(g)
        R.append(pd.DataFrame(dict(m=m,d=z['ses'][ok],p=z['parte'][ok],g=g[ok],co=ncam[ok]*z['costo'][ok],nt=ncam[ok])))
    return pd.concat(R)
def res(x):
    me=(x.g-x.co).groupby(x.d//100).sum(); mg=x.g.groupby(x.d//100).sum(); k=x.nt.sum(); t=lambda v:round(v.mean()/v.std()*len(v)**.5,2); return [round(k/len(me)),round(x.g.sum()/k,4),round((x.g-x.co).sum()/k,4),t(mg),t(me),round((me>0).mean(),2)]
print('columnas: ops/mes, bruto/op, neto/op, t bruto, t neto, meses positivos')
for i,t0 in [(int(sys.argv[1]),(3,3.5,4)[int(sys.argv[1])])]:
    for n in('real','falso'):
        for u in(1,2,3,4):
            x=cuenta(n,i,u)
            if x.nt.sum()<200: continue
            print(t0,n,'umbral',u,'TALLER',res(x[x.p==1]),'EXAMEN',res(x[x.p==2]))
            if n=='real' and u in(2,3):
                T=x[x.p==1].groupby('m')[['g','co','nt']].sum(); s=[m for m in T.index if T.g[m]>1.5*T.co[m]]; y=x[x.m.isin(s)]
                if len(s): print('   mercados que en taller pagan 1,5 costos',s,'TALLER',res(y[y.p==1]),'EXAMEN',res(y[y.p==2]),'desde 2018',res(y[(y.p==2)&(y.d>20180000)]))
