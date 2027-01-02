"""Lectura de nq.pkl. Familia = todas las variantes a la vez, mismo peso, 0 si no operan (nadie elige). R por operación = suma/operaciones; t sobre el resultado diario.
Pruebas: meseta, elegir en una mitad y leer en la otra, y si el año de arranque sobrevive a haberlo elegido (meses barajados)."""
import sys,warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
G,N,V=pd.read_pickle(sys.argv[1]); r=np.random.default_rng(3); MS=("NQ","ES","YM","RTY"); util=V.rango_pct.notna()
def t(x): return x.mean()/x.std()*len(x)**.5 if len(x)>19 and x.std()>0 else np.nan
SUB={"RUPTURA sin contexto":lambda k:k[0]=="ruptura" and k[4]=="todo","RUPTURA con contexto":lambda k:k[0]=="ruptura" and k[4]=="contexto","SALTO RECHAZADO":lambda k:k[0]=="hueco"}
def arranque(x,cero,n=2000):
    me=x.index.to_numpy()//100; um,ix=np.unique(me,return_inverse=True); v=x.to_numpy(); nn=np.bincount(ix); su=np.bincount(ix,v); sq=np.bincount(ix,v**2); ym=um//100; ini=np.unique(ym)[2:-2]; H=(ym[None]>=ini[:,None]).astype(float)
    def est(nn,su,sq):
        n1,m1,s1=H@nn,H@su,H@sq; n0,m0,s0=nn.sum()-n1,su.sum()-m1,sq.sum()-s1; v1=s1/n1-(m1/n1)**2; v0=s0/n0-(m0/n0)**2
        return m1/n1/(v1/n1)**.5 if cero else (m1/n1-m0/n0)/(v1/n1+v0/n0)**.5
    e=est(nn,su,sq); P=[]
    for _ in range(n):
        if cero: P.append(est(nn,su*r.choice([-1,1],len(su)),sq).max())
        else: p=r.permutation(len(su)); P.append(est(nn[p],su[p],sq[p]).max())
    return int(ini[e.argmax()]),round(float(e.max()),1),round(float((1+(np.array(P)>=e.max()).sum())/(n+1)),4)
for fn,ff in SUB.items():
    print("\n#####",fn)
    for m in MS:
        K=[k for k,x in N if x==m and ff(k)]; A=pd.DataFrame({i:N[k,m] for i,k in enumerate(K)}); B=pd.DataFrame({i:G[k,m] for i,k in enumerate(K)}); hay=A.notna(); y=A.index//10000
        D,Dg=A.fillna(0).mean(axis=1),B.fillna(0).mean(axis=1); u=util.reindex(D.index).fillna(True).to_numpy(bool); op=lambda X,q:X[q].sum().sum()/hay[q].sum().sum(); M=lambda q:A[q].mean(); T=lambda q:A[q].apply(lambda x:t(x.dropna())); td=lambda X,q:t(X[q&u]); p,d=y<2020,y>=2020; a1,a2=d&(y<=2022),y>=2023
        i1,i2=T(a1).idxmax(),T(a2).idxmax()
        print(f"{m:3} {len(K)} var | <2020 bruto {op(B,p):+.3f}(t{td(Dg,p):+.1f}) neto {op(A,p):+.3f}(t{td(D,p):+.1f}) | 2018-19 neto {op(A,(y>2017)&p):+.3f} | >=2020 bruto {op(B,d):+.3f}(t{td(Dg,d):+.1f}) neto {op(A,d):+.3f}(t{td(D,d):+.1f}) variantes+ {(M(d)>0).mean():.0%} t>2 {(T(d)>2).mean():.0%} peor {M(d).min():+.3f} mejor {M(d).max():+.3f} | 20-22 {op(A,a1):+.3f}(t{td(D,a1):+.1f}) 23-26 {op(A,a2):+.3f}(t{td(D,a2):+.1f}) | elijo 20-22 leo {M(a2)[i1]:+.3f}(t{T(a2)[i1]:+.1f}) elijo 23-26 leo {M(a1)[i2]:+.3f}(t{T(a1)[i2]:+.1f})")
        X=D[u]; Xg=Dg[u]
        print("     arranque elegido: salto neto",arranque(X,False)," salto bruto",arranque(Xg,False)," gana neto",arranque(X,True)," gana bruto",arranque(Xg,True))
        if m!="NQ": continue
        print("     neto por año:"," ".join(f"{q}:{op(A,y==q):+.3f}" for q in np.unique(y))); print("     bruto por año:"," ".join(f"{q}:{op(B,y==q):+.3f}" for q in np.unique(y)))
        z=X[X.index>=20200000]; print(f"     >=2020: 10 mejores días = {z.nlargest(10).sum()/z.sum():.0%} de la ganancia; dias útiles {len(z)}; op por variante {hay[d].sum().mean():.0f}")
        for i,nom in ((1,"desde"),(2,"minutos"),(3,"vela/hora"),(5,"stop")) if K[0][0]=="ruptura" else ((1,"salto"),(2,"rechazo"),(3,"hora")):
            c=[k[i] for k in K]; print("    ",nom,{str(a):round(float(b),3) for a,b in M(d).groupby(c).mean().items()})
        W=V.reindex(D.index)
        for c in ("rango_pct","vix","vol_ap","rango_ap"):
            b=pd.qcut(W[c].rank(),3,labels=False); print(f"     {c:9} bajo/medio/alto BRUTO <2020:",[round(float(op(B,p&(b==j).to_numpy())),3) for j in range(3)]," >=2020:",[round(float(op(B,d&(b==j).to_numpy())),3) for j in range(3)])
        print("     costo medio <2020",round(float(W.costo[p].mean()),3)," >=2020",round(float(W.costo[d].mean()),3))
