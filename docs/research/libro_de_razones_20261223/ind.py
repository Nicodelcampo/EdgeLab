"""Indices: de donde sale la ventaja de las parejas. Solo nuevas, solo vistas, por forma, por anio, contra estar siempre comprado."""
from parejas import *; import sys
D,bl,S,Y,ok,I,J,fs=arma('IND'); m=(D>=20130101)&ok.any(0); a=D//10000; nue=np.array([b.endswith(' N') for b in bl]); nf=[FO[f] for f in fs]; Y=Y/4.
G={'todas':np.ones(len(I),bool),'solo nuevas':nue[I]&nue[J],'solo vistas':~nue[I]&~nue[J],'sin tendencia ni calendario largo':~np.isin(I,[i for i,b in enumerate(bl) if b[:3]=='TEN' or 'noviembre' in b])&~np.isin(J,[i for i,b in enumerate(bl) if b[:3]=='TEN' or 'noviembre' in b])}
KP=KS[:12]; P,act=dias(S,ok,Y,I,J,0); out={}
base=np.zeros((len(D),len(fs)));  base=np.einsum('md,mdf->df',ok.astype('f4'),Y[...,0]); print('siempre comprado, Sharpe neto 2013+:',{n:round(sh(base[m,i]),2) for i,n in enumerate(nf)})
def el(P,act,g,forms,top): return adelante(P[:,g][:,:,forms],act[:,g],D,top)
fo={'todas las formas':list(range(6)),'sesion y noche':[0,1],'solo sesion':[1],'solo noche':[0]}
for n,g in G.items(): out[(n,'todas las formas')]=[el(P,act,g,fo['todas las formas'],20)]
for n in list(fo)[1:]: out[('todas',n)]=[el(P,act,G['todas'],fo[n],20)]
for k in KP:
    p,ac=dias(S,ok,Y,I,J,k)
    for (n,f),v in out.items(): v.append(el(p,ac,G[n],fo[f],20))
for k,v in out.items():
    r=v[0][m]; q=[sh(x[m]) for x in v[1:]]; y=a[m]; b=base[m,1]; be=np.cov(r,b)[0,1]/b.var(); ex=r-be*b; print(k,'Sharpe %+.2f 2019+ %+.2f | placebo %+.2f max %+.2f | dias/mes %.1f | sin la parte de estar comprado %+.2f | por anio'%(sh(r),sh(r[y>=2019]),np.mean(q),np.max(q),(r!=0).mean()*21,sh(ex)),[round(sh(r[y==w]),1) for w in range(2013,2027)],flush=True)
pd.to_pickle((D[m],{k:v[0][m] for k,v in out.items()}),'ind.pkl')
n=act.sum(0)[:,None]; mm,t=est(P,n.clip(1)); R=[(bl[i],bl[j] if i!=j else '-',nf[f],n[q,0],mm[q,f],t[q,f]) for q,(i,j) in enumerate(zip(I,J)) for f in range(6) if n[q,0]>=60]; r=pd.DataFrame(R,columns='a b forma dias neto t'.split()).sort_values('t',ascending=False); print(r.head(40).round(3).to_string(index=False)); x=pd.concat([r[r.t>2].a,r[r.t>2].b]).value_counts(); print(x.head(20).to_string())
