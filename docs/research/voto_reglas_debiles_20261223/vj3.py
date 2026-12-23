import pickle,glob,sys,pandas as pd,numpy as np; sys.path.insert(0,'E:/EdgeLab-sistema'); from edgelab.forja.datos import MERCADOS,CLASE,particion
pd.set_option('display.width',240)
D=pd.DataFrame(sum([pickle.load(open(f,'rb')) for f in glob.glob(sys.argv[1])],[])); D['fam']=D.q.map(lambda q:q['fam']); c=np.array([dict(ES=.022,NQ=.008,YM=.018,RTY=.015,EMD=.015,NKD=.045,GC=.026,SI=.038,HG=.026,CL=.027,NG=.026,ZN=.092,ZB=.08).get(m) or {'6E':.028,'6B':.04,'6J':.036}[m] for m in MERCADOS])
print(D.groupby('n').agg(n=('t','size'),t=('t','mean'),ex=('ex','mean'),ex_t=('ex',lambda x:x.mean()/x.std()*len(x)**.5)).round(2).to_string())
for a in(2,2.5,3,3.5,4): print(a,D[D.t>=a].groupby('n').agg(n=('t','size'),ex=('ex','mean'),pos=('ex',lambda x:(x>0).mean())).round(2).T.to_dict())
if 'ser' in D:
  x=D[(D.n=='real')&(D.t>=2.5)]; print(x.cond.value_counts().head(10).to_dict())
  for n in('real','falso'):
    x=D[(D.n==n)&(D.t>=2.5)]; F=[]
    for j,(_,w) in enumerate(x.iterrows()):
        for m,(d,g,co,k) in w.ser.items(): F.append(pd.DataFrame(dict(j=j,m=m,d=d,g=g,co=co)))
    F=pd.concat(F); F['p']=particion(F.d.to_numpy()); F['c']=F.m.map(CLASE); T=F[F.p==1].groupby(['j','m','c']).agg(g=('g','mean'),co=('co','mean'),n=('g','size')).reset_index(); T['pc']=T.groupby(['j','c']).g.transform('mean'); T['pj']=T.groupby('j').pc.transform('mean'); T['est']=(T.pj+T.pc)/2
    print('\n',n,'bruto y costo por mercado, taller y examen'); print(F.groupby(['m','p']).agg(g=('g','mean')).unstack().assign(costo=F.groupby('m').co.mean()).round(4).T.to_string())
    for mar in(1.,1.5,2.):
        s=T[T.est>mar*T.co][['j','m']]; Q=F.merge(s,on=['j','m']); 
        if len(Q)<100: print(n,mar,'casi nada',len(Q)); continue
        Q['nt']=Q.g-Q.co; r=[]
        for p in(1,2):
            q=Q[Q.p==p]; me=q.groupby(q.d//100).nt.sum(); al=np.unique(F[F.p==p].d//100); me=me.reindex(al,fill_value=0); r+=[round(q.nt.mean(),4),round(me.mean()/me.std()*len(me)**.5,2),round((me>0).mean(),2)]
        q=Q[(Q.p==2)]; an=q.groupby(q.d//10000).nt.sum().round(1).to_dict(); print(n,'margen',mar,'pares regla-mercado',len(s),s.m.value_counts().to_dict(),'taller',r[:3],'EXAMEN',r[3:],an if mar==1.5 else '')
