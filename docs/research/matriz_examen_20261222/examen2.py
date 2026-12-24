"""Examen corregido: fuera las series casi constantes; por campaña; compara métodos. Todo DESC."""
import numpy as np,pandas as pd,json,sys
from sklearn.ensemble import RandomForestRegressor
A=pd.read_pickle('ops_repo.pkl'); E=pd.read_pickle('estados.pkl')
D=A.groupby(['camp','est','fecha']).x.sum().reset_index(); D=D[D.fecha.isin(E.index)]
Y=D.pivot_table(index='fecha',columns='est',values='x').reindex(E.index); camp=D.drop_duplicates('est').set_index('est').camp
Y=Y.loc[:,Y.notna().sum()>=150]; sh=(Y.mean()/Y.std()).abs(); modo=Y.apply(lambda c:c.dropna().value_counts(normalize=True).iloc[0])
malas=(sh>1)|~np.isfinite(sh)|(modo>.95); print('series',Y.shape[1],'casi constantes fuera',int(malas.sum()),sorted(camp[Y.columns[malas]].unique())[:8]); Y=Y.loc[:,~malas]
def z(Y,m): return ((Y-0)/Y[m].std()).clip(-5,5)
yr=E.index.to_numpy()//10000; X=(E.fillna(.5)-.5).to_numpy(); X=X/X.std(0); rng=np.random.default_rng(7); OUT={}
def corr(a,b,w): w=w/w.sum(); a=a-(w*a).sum(); b=b-(w*b).sum(); return (w*a*b).sum()/np.sqrt((w*a*a).sum()*(w*b*b).sum())
for nom,(a,b) in {'pares->impares':(yr%2==0,yr%2==1),'impares->pares':(yr%2==1,yr%2==0),'viejo->nuevo':(yr<=2018,yr>=2019)}.items():
    if len(sys.argv)>1 and sys.argv[1]!=nom: continue
    Z=z(Y,a); na,nb=Z[a].notna().sum(),Z[b].notna().sum(); q=(na>=60)&(nb>=60)&np.isfinite(Z[a].mean())&(Z[a].std()>0); Z=Z.loc[:,q]; c=camp[Z.columns]; w=(1/c.map(c.value_counts())).to_numpy()
    ma,mb=Z[a].mean().to_numpy(),Z[b].mean().to_numpy(); va=(Z[a].var()/Z[a].notna().sum()).to_numpy(); cs=c.to_numpy(); u=np.unique(cs)
    rk=lambda v:pd.Series(v).rank().to_numpy(); bs=[]
    for _ in range(500):
        k=pd.Series(rng.choice(u,len(u))).value_counts(); bs.append(corr(rk(ma),rk(mb),w*pd.Series(cs).map(k).fillna(0).to_numpy()))
    # contracción: casilla -> familia -> cero
    g=pd.Series(ma).groupby(cs); mf=g.transform('mean').to_numpy(); tau=max(np.average((ma-mf)**2,weights=w)-np.average(va,weights=w),1e-6); T0=max(np.average(pd.Series(mf),weights=w)**2,0); fam=pd.Series(mf).groupby(cs).first(); tf=fam.var(); vf=pd.Series(va).groupby(cs).mean().mean()
    bf=tf/(tf+vf); eb=(tau/(tau+va))*(ma-mf)+bf*(mf-fam.mean())+fam.mean(); mse=lambda p:np.average((p-mb)**2,weights=w)
    r=dict(series=int(q.sum()),camp=len(u),media_repite=round(corr(rk(ma),rk(mb),w),3),ic90=np.quantile(bs,[.05,.95]).round(3).tolist(),mse_cero=round(mse(0*ma),5),mse_cruda=round(mse(ma),5),mse_contraida=round(mse(eb),5),mejor10_antes=round(ma[ma>=np.quantile(ma,.9)].mean(),4),mejor10_despues=round(mb[ma>=np.quantile(ma,.9)].mean(),4))
    # cuándo operar: una serie por campaña (promedio de sus estrategias activas)
    G=pd.DataFrame({k:Z.loc[:,cs==k].mean(axis=1) for k in u}); G=G.loc[:,(G[a].notna().sum()>=100)&(G[b].notna().sum()>=100)]; V=G.to_numpy(); H=np.isfinite(V); m=np.nanmean(V[a],0); R=np.where(H,V-m,0.)
    ia,ib=np.where(a)[0],np.where(b)[0]; s=np.sqrt((R[a]**2).sum(0)/H[a].sum(0))
    def punt(P):  # correlación media por campaña y diferencia favorable-desfavorable
        co=[];di=[]
        for k in range(V.shape[1]):
            h=H[ib,k]; p=P[h,k]; v=V[ib][h,k]/s[k]
            if p.std()<1e-12: co.append(0);di.append(0);continue
            co.append(np.corrcoef(p,v)[0,1]); t=p>np.median(p); di.append(v[t].mean()-v[~t].mean())
        return float(np.mean(co)),float(np.mean(di)),float(np.mean(np.array(di)>0))
    def rid(Xt,l,pool):
        B=np.zeros((X.shape[1],V.shape[1]))
        for k in range(V.shape[1]):
            x=Xt[ia]*H[ia,k][:,None]; B[:,k]=np.linalg.solve(x.T@x+l*np.eye(X.shape[1]),x.T@(R[ia,k]/s[k]))
        return (1-pool)*B+pool*B.mean(1,keepdims=True)
    K=(X[ib]@X[ia].T)/np.sqrt((X[ib]**2).sum(1)[:,None]*(X[ia]**2).sum(1)[None]); 
    def vec(K,n=150):
        o=np.argpartition(-K,n,axis=1)[:,:n]; P=np.zeros((len(ib),V.shape[1])); Ra,Ha=R[ia],H[ia]
        for j in range(len(ib)): P[j]=Ra[o[j]].sum(0)/(Ha[o[j]].sum(0)+30)
        return P
    M={'ridge suave 300':rid(X,300,0),'ridge fuerte 3000':rid(X,3000,0),'ridge fuerte + común 50%':rid(X,3000,.5),'sólo común':rid(X,3000,1)}
    met={}
    for k,Bk in M.items():
        o=punt(X[ib]@Bk); pl=np.array([punt(np.roll(X[ib],int(t),0)@Bk)[:2] for t in rng.integers(30,len(ib)-30,100)]); met[k]=[round(o[0],4),round(o[1],4),round(o[2],2),round((1+(pl[:,0]>=o[0]).sum())/101,3),round((1+(pl[:,1]>=o[1]).sum())/101,3)]
    P=vec(K); o=punt(P); pl=np.array([punt(np.roll(P,int(t),0))[:2] for t in rng.integers(30,len(ib)-30,100)]); met['vecinos 150']=[round(o[0],4),round(o[1],4),round(o[2],2),round((1+(pl[:,0]>=o[0]).sum())/101,3),round((1+(pl[:,1]>=o[1]).sum())/101,3)]
    P=np.zeros((len(ib),V.shape[1]))
    for k in range(V.shape[1]):
        h=H[ia,k]; P[:,k]=RandomForestRegressor(60,max_depth=3,min_samples_leaf=max(20,int(h.sum()*.05)),max_features=.3,n_jobs=1,random_state=0).fit(X[ia][h],R[ia][h,k]/s[k]).predict(X[ib])
    o=punt(P); pl=np.array([punt(np.roll(P,int(t),0))[:2] for t in rng.integers(30,len(ib)-30,100)]); met['random forest']=[round(o[0],4),round(o[1],4),round(o[2],2),round((1+(pl[:,0]>=o[0]).sum())/101,3),round((1+(pl[:,1]>=o[1]).sum())/101,3)]
    r['cuando']=met; OUT[nom]=r; print(nom,{k:v for k,v in r.items() if k!='cuando'}); print(pd.DataFrame(met,index=['corr','fav-desfav (sd)','camp >0','p corr','p dif']).T.to_string(),flush=True)
json.dump(OUT,open('examen2_'+(sys.argv[1].replace('->','_') if len(sys.argv)>1 else 'todo')+'.json','w'),ensure_ascii=False,indent=1)
