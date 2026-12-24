"""Cartera de todas las patas: pesos decididos cada anio solo con el pasado. Unidad: riesgo diario de cada regla."""
import numpy as np,pandas as pd,sys; sys.path.insert(0,'../cien'); sys.path.insert(0,'../cobro_rapido')
from edgelab import holdout
d=pd.read_pickle('patas.pkl'); d=d[~d.regla.isin(['REFUGIO_TRAS_SALTO_VIX'])]; ses=np.load('../cien/m1/ES_ses.npy'); D=ses[holdout.mascara_a5_desc(ses)&(ses>=20080101)]
X=d.groupby(['ses','regla','m']).y.sum().groupby(['ses','regla']).mean().unstack().reindex(D).fillna(0)  # se SUMA el dia (promediar usa cuantas operaciones hubo: futuro); los mercados se promedian
X=X; a=D//10000; ini={r:(20180101 if r.startswith('FS_') else 20080101) for r in X}; sh=lambda x:x.mean()/x.std()*252**.5 if x.std()>0 else 0
for r in X: X.loc[X.index<ini[r],r]=np.nan
def pesos(H,modo):   # H = pasado; media por riesgo contraida con lo que se repite entre todas las reglas
    n=H.notna().sum(); z=H.fillna(0); s=np.sqrt((z**2).sum()/np.maximum(n,1)); m=z.sum()/np.maximum(n,1)/s; ee=1/np.sqrt(np.maximum(n,1)); ok=(n>=150)&(s>0); m=m.where(ok); mu=np.average(m[ok],weights=1/ee[ok]**2); tau=max(np.average((m[ok]-mu)**2-ee[ok]**2,weights=1/ee[ok]**2),1e-5); b=(m/ee**2+mu/tau)/(1/ee**2+1/tau)
    if modo=='igual': w=ok*1.
    if modo=='positivas': w=((m>0)&ok)*1.
    if modo=='t>1': w=((m/ee>1)&ok)*1.
    if modo=='contraida': w=b.clip(lower=0).where(ok).fillna(0)
    if modo=='contraida+corr':
        k=b.index[(b>0)&ok]; C=(z[k]/s[k]).corr().to_numpy(); C=.5*C+.5*np.eye(len(k)); v=np.linalg.solve(C,b[k].to_numpy()); w=pd.Series(0.,b.index); w[k]=np.clip(v,0,None)
    return (w/s).replace([np.inf],0).fillna(0)
def wf(modo,cols=None,desde=2020):
    Y=X if cols is None else X[cols]; o=[]
    for y in range(desde,2027): 
        w=pesos(Y[a<y],modo) if modo!='fijo' else 1/Y[a<y].std(); q=(Y[a==y].fillna(0)*w).sum(axis=1); p=(Y[a<y].fillna(0)*w).sum(axis=1); o.append(q/p[a[a<y]>=2018].std())
    return pd.concat(o)
if __name__=='__main__':
    fam=['FS_T','FS_R','FS_Z']; nofs=[c for c in X if c[:3]!='FS_']; S={}
    for nom,(m,c) in {'T+R+Z fija':('fijo',fam),'todas igual riesgo':('igual',None),'las positivas en el pasado':('positivas',None),'t>1 en el pasado':('t>1',None),'contraida':('contraida',None),'contraida con correlaciones':('contraida+corr',None),'solo propias, contraida':('contraida',nofs),'solo propias t>1':('t>1',nofs)}.items():
        q=wf(m,c); S[nom]=q; y=q.index//10000; print(f"{nom:30s} 2020+ Sharpe {sh(q):+.2f} | "+' '.join(f"{k}:{sh(q[y==k]):+.1f}" for k in range(2020,2027))+f" | dias con op {(q!=0).mean():.2f} | peor dia {q.min():.1f} sd")
    c=pd.DataFrame(S); print(c.corr().round(2).iloc[0].to_dict()); T=c['T+R+Z fija']
    for n in('contraida con correlaciones','solo propias, contraida','solo propias t>1'): 
        for w in(.25,.5):
            q=(1-w)*T/T.std()+w*c[n]/c[n].std(); c[f'TRZ+{n} {w}']=q; print(f'T+R+Z con {w:.0%} de {n}: {sh(q):.2f}')
    w=pesos(X,'contraida+corr'); r=(w*np.sqrt((X.fillna(0)**2).sum()/X.notna().sum())); r=r/r.sum(); print('pesos con todo el pasado:',r[r>.015].sort_values(ascending=False).round(2).to_dict())
    act=d[d.regla.isin(r[r>.015].index)&(d.ses>=20180101)]; print('ops por mes de esas reglas',round(len(act)/(X.index>=20180101).sum()*21,1),'reglas-dia por mes',round(act.groupby(['regla','ses']).ngroups/(X.index>=20180101).sum()*21,1)); c.to_pickle('cartera.pkl')
