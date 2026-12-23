"""Encender y apagar muchas reglas segun su historial. Todo con pasado; se entrena hasta el anio Y y se mide en Y e Y+1. El mismo proceso corre sobre el placebo."""
import sys,time; import numpy as np,pandas as pd; from sklearn.ensemble import HistGradientBoostingRegressor as H
from motor import _cb; from ideas import IDEAS
ks=[int(x) for x in sys.argv[1].split(',')]; T0=time.time()
D=pd.concat([pd.read_pickle(f'panel_{i}.pkl').astype({'m':str}) for i in(0,1)]); fam={q['n']:i for i,q in enumerate(IDEAS)}; F_={q['n']:q['fam'] for q in IDEAS}; fc={f:i for i,f in enumerate(sorted(set(F_.values())))}; mc={m:i for i,m in enumerate(sorted(D.m.unique()))}
D['fam']=D.n.map(F_).map(fc).astype('i2'); D['mi']=D.m.map(mc).astype('i2'); D['y']=D.g-D.c; ref=D[D.k!=0]
v=_cb(); vd=v.index.strftime('%Y%m%d').astype(int).to_numpy(); vx=v.vix_close.to_numpy(float); v5=(v.vix_close/v.vix_close.shift(5)-1).to_numpy(float)
tt=lambda x:x.mean()/x.std()*len(x)**.5 if len(x)>20 else np.nan
def rasgos(d):
    d=d.sort_values(['n','v','mi','ses'],kind='stable').reset_index(drop=True); s=d.groupby(['n','v','mi'],sort=False).ngroup().to_numpy(); ini=np.r_[True,s[1:]!=s[:-1]]; p0=np.maximum.accumulate(np.where(ini,np.arange(len(d)),0)); i=np.arange(len(d))
    def rol(x,w): c=np.r_[0,np.cumsum(np.nan_to_num(x.astype(float)))]; a=np.maximum(i-w,p0); n=i-a; return np.where(n>=min(w,10)//2+1,(c[i]-c[a])/np.maximum(n,1),np.nan)
    y=d.y.to_numpy(); X={}
    for w in(5,20,60,250): X[f'neto{w}']=rol(y,w)
    X['gana20']=rol(y>0,20); X['gana60']=rol(y>0,60); X['dur20']=rol(d.dur.to_numpy(),20); X['mae20']=rol(d.mae.to_numpy(),20); X['disp60']=np.sqrt(np.maximum(rol(y**2,60)-rol(y,60)**2,0)); X['capt']=rol(y,60)/np.maximum(-rol(d.mae.to_numpy(),60),.02); X['bruto250']=rol(d.g.to_numpy(),250); X['costo']=d.c.to_numpy()
    dia=np.sort(d.ses.unique()); j=np.searchsorted(dia,d.ses.to_numpy())
    for nom,cl in(('todo',[]),('fam',['fam']),('mer',['mi']),('mer_lado',['mi','lado']),('fam_lado',['fam','lado'])):
        if cl: g=d.groupby(cl+['ses']).y.mean().unstack('ses').reindex(columns=dia); lab=d.set_index(cl).index; r=g.index.get_indexer(lab); A=g.to_numpy()
        else: A=d.groupby('ses').y.mean().reindex(dia).to_numpy()[None]; r=np.zeros(len(d),int)
        for w in(5,20,60): c=np.c_[np.zeros(len(A)),np.nancumsum(A,1)]; m=np.c_[np.zeros(len(A)),np.cumsum(np.isfinite(A),1)]; a=np.maximum(j-w,0); X[f'{nom}{w}']=(c[r,j]-c[r,a])/np.maximum(m[r,j]-m[r,a],1)
    q=np.searchsorted(vd,d.ses.to_numpy())-1; X['vix']=vx[q]; X['vix5']=v5[q]; X['lado']=d.lado.to_numpy(); X['famc']=d.fam.to_numpy(); X['op']=(i-p0); return d,pd.DataFrame(X).astype('f4')
R=[]
for k in ks:
    d,X=rasgos(D[D.k==k]); a=d.ses.to_numpy()//10000; y=d.y.to_numpy(); yc=np.clip(y,-1.5,1.5); rng=np.random.default_rng(0); P=np.full(len(d),np.nan); PQ=np.zeros(len(d),bool); buena=np.zeros(len(d),bool); imp=[]
    for Y in range(2012,2027,2):
        tr=np.where(a<Y)[0]; te=(a>=Y)&(a<Y+2); s=rng.choice(tr,min(len(tr),250000),replace=False); mo=H(max_iter=60,learning_rate=.06,max_leaf_nodes=16,min_samples_leaf=1500,l2_regularization=50,random_state=0).fit(X.iloc[s],yc[s]); P[te]=mo.predict(X[te]); PQ[te]=P[te]>np.quantile(mo.predict(X.iloc[s]),.9)
        z=d[a<Y].groupby(['n','v']).g.mean(); b=ref[(ref.k!=k)&(ref.ses<Y*10000)].groupby(['n','v']).g.mean(); L=(z-b)>0; buena[te]=d[te].set_index(['n','v']).index.map(L.to_dict()).fillna(False).to_numpy(bool)
    T=a>=2012; top=lambda f,q=.9:(lambda x:x>=np.nanquantile(x[T],q))(X[f].to_numpy())
    reg={'todas siempre':T,'supera al placebo en el pasado':buena,'neto ultimas 20 >0':X.neto20.to_numpy()>0,'neto ultimas 60 >0':X.neto60.to_numpy()>0,'neto ultimas 250 >0':X.neto250.to_numpy()>0,'mejor 10% por ultimas 20':top('neto20'),'mejor 10% por ultimas 60':top('neto60'),'mejor 10% por ultimas 250':top('neto250'),'peor 10% por ultimas 60':X.neto60.to_numpy()<=np.nanquantile(X.neto60[T],.1),'mercado y lado en racha (mejor 10% 20 dias)':top('mer_lado20'),'familia en racha (mejor 10% 20 dias)':top('fam20'),'modelo: mejor 10%':PQ,'modelo: espera ganar':P>0,'modelo + supera al placebo':PQ&buena,'supera al placebo + 60 en racha':buena&top('neto60')}
    for nom,m in reg.items():
        m=m&T; q=d[m]
        if m.sum()<500: continue
        dd=q.groupby('ses').y.mean(); R.append(dict(k=k,regla=nom,ops=len(q),bruto=q.g.mean(),costo=q.c.mean(),neto=q.y.mean(),t=tt(dd),sh=dd.mean()/dd.std()*252**.5,neto21=q.y[q.ses>=20210101].mean()))
    if k==0: 
        from numpy import corrcoef; print('corr prediccion-resultado fuera de muestra',round(np.corrcoef(P[T],y[T])[0,1],4)); te=np.where(a>=2024)[0]; te=rng.choice(te,40000,replace=False); B=np.mean((mo.predict(X.iloc[te])-yc[te])**2); I={c:np.mean((mo.predict(X.iloc[te].assign(**{c:rng.permutation(X[c].iloc[te].to_numpy())}))-yc[te])**2)-B for c in X}; print('lo que mas usa',{c:round(v*1e5,1) for c,v in sorted(I.items(),key=lambda z:-z[1])[:10]})
    d['P']=P; d['PQ']=PQ; d['buena']=buena; GP=np.full(len(d),np.nan); gc=np.clip(d.g.to_numpy(),-1.5,1.5); GQ=np.zeros(len(d),bool)
    for Y in range(2012,2027,2):
        tr=np.where(a<Y)[0]; te=(a>=Y)&(a<Y+2); s=rng.choice(tr,min(len(tr),250000),replace=False); mo=H(max_iter=60,learning_rate=.06,max_leaf_nodes=16,min_samples_leaf=1500,l2_regularization=50,random_state=1).fit(X.iloc[s].drop(columns='costo'),gc[s]); GP[te]=mo.predict(X[te].drop(columns='costo')); GQ[te]=GP[te]>np.quantile(mo.predict(X.iloc[s].drop(columns='costo')),.9)
    d['GP']=GP; d['GQ']=GQ; d[d.ses>=20120000][['n','v','mi','m','fam','ses','g','c','dur','ent','lado','P','PQ','buena','GP','GQ']].to_pickle(f'pred_{k}.pkl'); print(k,round(time.time()-T0),flush=True)

