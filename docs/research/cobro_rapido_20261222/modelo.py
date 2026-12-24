import sys,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
from edgelab import holdout,costos
from sklearn.linear_model import Ridge
from sklearn.ensemble import HistGradientBoostingRegressor as G
I='ES NQ YM RTY EMD NKD GC SI HG CL NG 6E 6B 6J ZN ZB'.split(); MIC=dict(NQ='MNQ',ES='MES',YM='MYM',RTY='M2K',GC='MGC',CL='MCL')
CL={**{i:0 for i in I[:6]},**{i:1 for i in I[6:9]},'CL':2,'NG':2,'6E':3,'6B':3,'6J':3,'ZN':4,'ZB':4}
D={}
for i in I:
    a=pd.read_pickle(f'pan_{i}.pkl'); a=a[(a.n0>30)&(a.n1>60)&(a.n3>90)&(a.n4>90)]
    hi=a[[f'h{k}' for k in range(5)]].max(axis=1); lo=a[[f'l{k}' for k in range(5)]].min(axis=1); rg=hi-lo
    atr=rg.shift(1).rolling(20).mean(); x=pd.DataFrame(index=a.index); A=atr
    x['ibs1']=((a.c4-lo)/rg).shift(1); x['ret1']=((a.c4-a.o0)/A).shift(1); x['rth1']=((a.c4-a.o2)/A).shift(1); x['rg1']=(rg/A).shift(1)
    x['r5']=(a.c4-a.o0).rolling(5).sum().shift(1)/A; x['r20']=(a.c4-a.o0).rolling(20).sum().shift(1)/A; x['vol']=(rg.rolling(5).mean()/rg.rolling(60).mean()).shift(1)
    x['noche']=(a.c0-a.o0)/A; x['rnoche']=(a.h0-a.l0)/A; x['ldn']=(a.c1-a.o1)/A; x['apert']=(a.c2-a.o2)/A; x['man']=(a.c3-a.o3)/A
    x['pos10']=(a.c2-a[['l0','l1','l2']].min(axis=1))/(a[['h0','h1','h2']].max(axis=1)-a[['l0','l1','l2']].min(axis=1)); x['pos13']=(a.c3-a[['l0','l1','l2','l3']].min(axis=1))/(a[['h0','h1','h2','h3']].max(axis=1)-a[['l0','l1','l2','l3']].min(axis=1))
    fr=costos.friccion_rt_puntos(MIC.get(i,i),'base')/A
    for n,(e,s,segs) in dict(LDN=('o1','c1',[1]),MAN=('o3','c4',[3,4]),TAR=('o4','c4',[4])).items():
        x['y'+n]=(a[s]-a[e])/A; x['up'+n]=(a[[f'h{k}' for k in segs]].max(axis=1)-a[e])/A; x['dn'+n]=(a[[f'l{k}' for k in segs]].min(axis=1)-a[e])/A
    x['fr']=fr; x['cls']=CL[i]; x['mk']=I.index(i); D[i]=x
P=pd.concat(D,names=['inst']).reset_index()
P=P[holdout.mascara_a5_desc(P.ses)]   # sólo DESC
dt=pd.to_datetime(P.ses.astype(str)); P['dow']=dt.dt.dayofweek; P['dom']=dt.dt.day; P['yr']=dt.dt.year
base=['ibs1','ret1','rth1','rg1','r5','r20','vol','noche','rnoche']; F=dict(LDN=base,MAN=base+['ldn','apert','pos10'],TAR=base+['ldn','apert','man','pos13'])
for w in ['ES','ZN','6E','CL','GC']:   # contexto de otros mercados, sólo lo ya ocurrido
    for f in ['noche','ldn','apert','man','ibs1','r5']:
        P[f'{w}_{f}']=P.ses.map(P[P.inst==w].set_index('ses')[f])
CT=dict(LDN=['noche','ibs1','r5'],MAN=['noche','ibs1','r5','ldn','apert'],TAR=['noche','ibs1','r5','ldn','apert','man'])
def corre(w,mod,semilla=None):
    fs=F[w]+[f'{m}_{f}' for m in ['ES','ZN','6E','CL','GC'] for f in CT[w]]+['cls','mk','dow','dom']; q=P.dropna(subset=['y'+w,'fr','r20']).copy(); y=q['y'+w].clip(-2,2)
    if semilla is not None:
        r=np.random.default_rng(semilla); u=q.ses.unique(); mp=dict(zip(u,r.permutation(u))); t=q.set_index(['inst','ses'])['y'+w].clip(-2,2)
        y=pd.Series(t.reindex(pd.MultiIndex.from_arrays([q.inst,q.ses.map(mp)])).to_numpy(),index=q.index)
    q['p']=np.nan
    for a in range(2013,2027):
        tr=(q.yr<a)&y.notna(); te=q.yr==a
        if te.sum()==0 or tr.sum()<3000: continue
        if mod=='gbm': m=G(max_iter=120,learning_rate=.04,max_leaf_nodes=12,min_samples_leaf=400,l2_regularization=50,random_state=0,early_stopping=False); X=q[fs]
        else:
            X=q[fs].clip(-4,4).fillna(0); X=pd.concat([X]+[X[f].mul(q.cls==c).rename(f'{f}_{c}') for f in F[w] for c in range(5)],axis=1); s=X[tr].std()+1e-9; X=X/s; m=Ridge(alpha=2000)
        m.fit(X[tr],y[tr]); q.loc[te,'p']=m.predict(X[te])
    return q.dropna(subset=['p'])
def mide(q,w,k):
    s=np.sign(q.p); t=q.p.abs()>k*q.fr; g=(s*q['y'+w])[t]; n=g-q.fr[t]; d=n.groupby(q.ses[t]).sum(); nd=q.ses.nunique(); d=d.reindex(q.ses.unique(),fill_value=0)
    return dict(ops_mes=t.sum()/nd*21,bruto=g.mean(),costo=q.fr[t].mean(),neto=n.mean(),sh=d.mean()/d.std()*252**.5),d
if __name__=='__main__':
    mod=sys.argv[1]
    for w in ['LDN','MAN','TAR']:
        q=corre(w,mod); q.to_pickle(f'pred_{mod}_{w}.pkl')
        z=[mide(corre(w,mod,s),w,1.)[0]['bruto'] for s in range(4)]
        for k in (0,1,2):
            r,d=mide(q,w,k); yr=pd.Series(d.to_numpy(),index=(d.index//10000)); rec=yr[yr.index>=2022]
            print(mod,w,k,' '.join(f'{a}={b:.3f}' for a,b in r.items()),f'sh22+={rec.mean()/rec.std()*252**.5:.2f} anios+={(yr.groupby(level=0).sum()>0).mean():.2f}','| placebo bruto k1',np.round(z,3),flush=True)
