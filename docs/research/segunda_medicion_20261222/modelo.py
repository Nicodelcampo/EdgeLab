from base import *
from sklearn.ensemble import RandomForestRegressor
D=pd.read_pickle('panel.pkl'); V=[c for c in D.columns if c not in('f','s','h','y','uu','co','a')]; LAM=(30,100,300,1000,3000,10000,30000); A0=2012
def prep(d):
    X=d[V].fillna(0).to_numpy(); X=np.clip(X,-5,5); return X,np.clip(d.y.to_numpy(),-2,2),d.a.to_numpy()
def ridge(X,y,a,lam=None,modo='ridge'):
    """pronóstico de cada año sólo con años anteriores; devuelve pronóstico y umbral del tercio alto del pasado"""
    p=np.full(len(y),np.nan); um=np.full(len(y),np.nan); el={}
    for t in range(A0,2027):
        tr,te=a<t,a==t
        if not te.any() or tr.sum()<500: continue
        m,sd=X[tr].mean(0),X[tr].std(0)+1e-9; Z=(X-m)/sd; y0=y[tr].mean(); ys=np.unique(a[tr])
        if modo=='ridge':
            G={k:(Z[a==k].T@Z[a==k],Z[a==k].T@(y[a==k]-y0)) for k in ys}; GG=sum(g[0] for g in G.values()); gg=sum(g[1] for g in G.values()); I=np.eye(X.shape[1])
            if lam is None:
                er=[sum(((y[a==k]-y0-Z[a==k]@np.linalg.solve(GG-G[k][0]+l*I,gg-G[k][1]))**2).sum() for k in ys) for l in LAM]; l=LAM[int(np.argmin(er))]
            else: l=lam[t]
            el[t]=l; w=np.linalg.solve(GG+l*I,gg); q=y0+Z@w
        elif modo=='iguales': w=np.sign(Z[tr].T@(y[tr]-y0))/X.shape[1]; e=Z@w; q=y0+e*(e[tr]@(y[tr]-y0))/(e[tr]@e[tr])
        else: q=RandomForestRegressor(200,max_depth=5,min_samples_leaf=150,max_features=.33,n_jobs=1,random_state=1).fit(X[tr],y[tr]).predict(X)
        p[te]=q[te]; um[te]=np.quantile(np.abs(q[tr]),2/3)
    return p,um,el
def ops(d,p,um=None):
    q=np.isfinite(p) if um is None else np.isfinite(p)&(np.abs(p)>um); x=d[q]; l=np.sign(p[q]); b=l*x.y*x.uu
    return pd.DataFrame(dict(f=x.f,s=x.s,h=x.h,lado=l,bruto=b,neto=b-x.co))
def combo(P):
    """posición media de las horas; costo por cada cambio de posición (media ida y vuelta por unidad)"""
    W=P.pivot_table(index=['f','s'],columns='h',values='pos').dropna(); Y=P.pivot_table(index=['f','s'],columns='h',values='seg').reindex(W.index); co=P.groupby(['f','s']).co.first().reindex(W.index)
    pos=W.cumsum(axis=1)/np.arange(1,W.shape[1]+1); b=(pos*Y).sum(1); g=(pos.diff(axis=1).iloc[:,1:].abs().sum(1)+pos.iloc[:,0].abs()+pos.iloc[:,-1].abs())/2
    r=pd.DataFrame(dict(bruto=b,neto=b-g*co)).reset_index(); return r
R={}; pr={}; quien=sys.argv[1]
if quien=='principal':
    for modo in ('ridge','iguales'):
        PP=[]
        for h in (600,660,750,840):
            d=D[D.h==h].sort_values(['f','s']); X,y,a=prep(d); p,um,el=ridge(X,y,a,modo=modo); hh=f'{h//60}:{h%60:02d}'
            q=np.isfinite(p); ic=[np.corrcoef(p[q&(a>=i)&(a<=j)],y[q&(a>=i)&(a<=j)])[0,1] for i,j in((2012,2017),(2018,2021),(2022,2026))]
            print(f'-- {modo} {hh} corr pronóstico-realidad 12-17 / 18-21 / 22-26:',np.round(ic,3),'penalidad',sorted(set(el.values())))
            if modo=='ridge' or h<700: print('   todas ',fila(ops(d,p)))
            if modo=='ridge': print('   fuerte',fila(ops(d,p,um))); k=ops(d,np.where(q,1.,np.nan)); print('   siempre largo',fila(k)); pr[h]=(el,p)
            z=ops(d,p,um) if modo=='ridge' else None
            if z is not None: z.to_pickle(f'ops_ridge_{h}.pkl')
            PP.append(pd.DataFrame(dict(f=d.f,s=d.s,h=h,pos=np.sign(p),y=d.y*d.uu,co=d.co)))
        P=pd.concat(PP); W=P.pivot_table(index=['f','s'],columns='h',values='y'); seg=W-W.shift(-1,axis=1).fillna(0); P=P.merge(seg.stack().rename('seg').reset_index(),on=['f','s','h'])
        print(f'== {modo} COMBINADA',fila(combo(P)))
    # placebo: señales corridas en círculo por día dentro de cada índice
    rng=np.random.default_rng(3)
    for h in (600,660,750,840):
        d=D[D.h==h].sort_values(['s','f']); X,y,a=prep(d); el,_=pr[h]; p,um,_=ridge(X,y,a,lam=el); g=d.groupby('s').indices; r=d.f.to_numpy()>=20180101
        def med(p,um): o=ops(d,p,um); o=o[o.f>=20180101]; return np.corrcoef(p[r],y[r])[0,1],o.bruto.mean()
        v=med(p,um); fs=np.sort(d.f.unique()); Z=[]
        for _ in range(200):
            c=rng.integers(60,len(fs)-60); X2=X.copy()
            for idx in g.values(): X2[idx]=np.roll(X[idx],int(c*len(idx)/len(fs)),0)
            p2,u2,_=ridge(X2,y,a,lam=el); Z.append(med(p2,u2))
        Z=np.array(Z); print(f'placebo {h//60}:{h%60:02d} 18-26 corr {v[0]:+.3f} vs {Z[:,0].mean():+.3f} p {(np.sum(Z[:,0]>=v[0])+1)/201:.3f} | bruto fuerte {v[1]:+.1f} vs {Z[:,1].mean():+.1f} p {(np.sum(Z[:,1]>=v[1])+1)/201:.3f}')
else:
    for h in (600,660):
        d=D[D.h==h].sort_values(['f','s']); X,y,a=prep(d); p,um,_=ridge(X,y,a,modo='rf'); q=np.isfinite(p)
        print(f'rf {h//60}:00 corr',[round(np.corrcoef(p[q&(a>=i)&(a<=j)],y[q&(a>=i)&(a<=j)])[0,1],3) for i,j in((2012,2017),(2018,2021),(2022,2026))]); print('   todas ',fila(ops(d,p)))
