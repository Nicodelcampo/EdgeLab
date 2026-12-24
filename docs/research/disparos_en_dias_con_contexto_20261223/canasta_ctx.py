import numpy as np,pandas as pd; B='E:/EdgeLab-turnos/forja/'; Z=[np.load(B+f'bctx2_{w}.npz') for w in range(3)]; V=np.concatenate([z['V'] for z in Z]); s=Z[0]['ses']; et=Z[0]['et']; T=pd.concat([pd.read_pickle(B+f'bctx2_{w}.pkl') for w in range(3)],ignore_index=True)
_,q=np.unique(V[:,0].round(5),axis=0,return_index=True); q=np.sort(q); V,T=V[q],T.iloc[q].reset_index(drop=True); y,m=np.unique(s//100,return_inverse=True); em=np.array([et[m==j][0] for j in range(len(y))]); S=np.zeros((len(m),len(y)),'float32'); S[np.arange(len(m)),m]=1; C,N=V[:,0]@S,V[:,1]@S
t=lambda X:X.mean(-1)/(X.std(-1,ddof=1)+1e-12)*X.shape[-1]**.5; T['t']=t(C[:,em]); T['ex']=t(C[:,~em]); T['exsin']=t(N[:,~em]); print('reglas distintas',len(T),'meses',em.sum(),(~em).sum())
o=pd.read_pickle(B+'ops_vorb.pkl')['ORB_ctx']; o=o[o.ses.isin(s)]; col='n' ; orb=pd.Series(o.g.to_numpy(),o.ses).groupby(level=0).sum().reindex(s).fillna(0).to_numpy(); orbm=orb@S
def can(I,nom):
    w=1/V[I,0][:,et].std(1); d=(V[I,0]*w[:,None]).mean(0); e=d@S; n=((V[I,1]*w[:,None]).mean(0))@S; X=np.c_[np.ones((~em).sum()),orbm[~em]]; b,r,_,_=np.linalg.lstsq(X,e[~em],rcond=None); h=e[~em]-X@b; se=(h@h/(len(h)-2)*np.linalg.inv(X.T@X)[0,0])**.5
    print(f'{nom:28s} n {len(I):4d} taller {t(e[em]):5.2f} examen {t(e[~em]):5.2f} | sin contexto examen {t(n[~em]):5.2f} | corr ORB {np.corrcoef(e[~em],orbm[~em])[0,1]:.2f} t sobre ORB {b[0]/se:5.2f} | sin dias ORB {t((d*(orb==0)@S)[~em]):5.2f} | largos {T.largo[I].mean():+.2f}')
R=T[T.giro==0]; F=T[T.giro!=0]
for c in (1.5,2,2.5): can(R.index[R.t>=c],f'real t>={c}'); can(F.index[F.t>=c],f'falso t>={c}') if (F.t>=c).sum()>2 else None
can(R.index,'real todas'); can(F.index,'falso todas'); print('ORB solo taller',t(orbm[em]).round(2),'examen',t(orbm[~em]).round(2))
for g in sorted(F.giro.unique()):
    f=F[F.giro==g]; r=R[R.id.isin(f.id)]; k=min(30,len(f)); print('giro',g,end=' '); can(r.t.nlargest(k).index,'real mejores'); print('      ',end=' '); can(f.t.nlargest(k).index,'falso mejores')
for fam in R.fam.unique():
    I=R.index[(R.fam==fam)&(R.t>=2)]
    if len(I)>4: can(I,fam)
