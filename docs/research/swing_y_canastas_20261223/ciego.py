"""Eleccion automatica: con la mitad A se ordenan los 35 rasgos por su correlacion con el resultado de IBS<.3, se arma un indice con los 5 mejores y su signo, y se opera la mitad B solo en el tercio alto. Placebo: rasgos corridos de fecha."""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from rbase import *
from filtros import trato,rasgos
T=[trato(X[m],X[m].ibs<.3)[0] for m in IND]; FF=[rasgos(X[m]) for m in IND]; NM=[f for f in FF[0]]; G=np.array([[pct(F[f],500)-.5 for f in NM] for F in FF]); Y=np.array(T); KK=np.nan_to_num(np.array([X[m].k/X[m].atr for m in IND]))
tl=np.isin(YM_,U[ET]); ex=np.isin(YM_,U[~ET]); ERA=[(tl,ex,'taller->examen'),(ex,tl,'examen->taller'),(FE<20170101,FE>=20170101,'<2017 -> 2017+'),(FE>=20170101,FE<20170101,'2017+ -> <2017')]
def uno(G,a,b,k=5):
    c=[]
    for j in range(len(NM)):
        z=np.zeros(N); 
        for i in range(5): q=np.isfinite(Y[i])&np.isfinite(G[i,j])&a; z[q]+=G[i,j][q]*(Y[i][q]-Y[i][q].mean())
        m=mes(z); m=m[np.isin(U,np.unique(YM_[a]))]; c.append(t(m))
    c=np.nan_to_num(np.array(c)); s=np.argsort(-abs(c))[:k]; S=np.nanmean(G[:,s]*np.sign(c[s])[None,:,None],1); hab=np.isfinite(Y)&a; u=np.nanquantile(S[hab],.6); g=np.where(np.isfinite(Y)&b&(S>u),Y,0).sum(0); r=np.where(np.isfinite(Y)&b&(S<=u),Y,0).sum(0); w=np.isin(U,np.unique(YM_[b&DES])); al=np.where(np.isfinite(Y)&b,Y,0).sum(0); return sh(g,w),sh(r,w),sh(al,w),[('+' if c[x]>0 else '-')+NM[x] for x in s]
rg=np.random.default_rng(2)
for a,b,n in ERA:
    x=uno(G,a,b); pl=np.array([uno(np.roll(G,int(rg.integers(60,N-60)),2),a,b)[:2] for _ in range(25)]); print(f'{n:16s} elegidas Sh {x[0]:.2f} | resto {x[1]:.2f} | todas {x[2]:.2f} | rasgos corridos {pl[:,0].mean():.2f} (max {pl[:,0].max():.2f}) |',x[3],flush=True)
