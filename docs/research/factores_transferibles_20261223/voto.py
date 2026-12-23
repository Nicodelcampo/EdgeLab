"""Iteracion 3: la estimacion de cada disparo se junta con las de los disparos recientes del mismo mercado y de los otros indices."""
from score import *
@nb.njit(cache=True)
def voz(ses,e,lado,p,gr,vent):   # orden sesion,grupo,entrada: suma con signo de lo previsto por los otros disparos de los ultimos `vent` minutos
    n=len(e); o=np.zeros(n); c=np.zeros(n); j=0
    for i in range(n):
        while ses[j]!=ses[i] or gr[j]!=gr[i] or e[j]<e[i]-vent: j+=1
        s=0.; k=0.; q=j
        while q<n and ses[q]==ses[i] and gr[q]==gr[i] and e[q]<=e[i]:
            if q!=i: s+=p[q]*lado[q]; k+=1
            q+=1
        o[i]=lado[i]*s; c[i]=k
    return o,c
def dos(z,p,tr,vent=30):
    D=z.D; ses,e,l=D.ses.to_numpy(),D.e.to_numpy(),D.lado.to_numpy().astype(float); F=[p]
    for gr in(z.mk,np.where(np.isin(D.m,IDXS),0,z.mk+10)):
        o=np.lexsort((e,gr,ses)); a,c=voz(ses[o],e[o],l[o],p[o],gr[o],vent); r=np.zeros(len(p)); r[o]=a/np.sqrt(c+3); F.append(r)
    return np.stack(F,1)
IDXS=['ES','NQ','YM','RTY']
def prever(z,meses,pl,md='firma'):      # todo fuera de pliegue: p de cada pliegue sin verlo; la segunda etapa se ajusta con los otros pliegues
    P=np.zeros(len(z.D)); 
    for q in pl: k=np.isin(z.mes,q); P[k]=z.aprende(np.setdiff1d(meses,q),md)[k]
    A=dos(z,P,None); y=z.D.g.to_numpy(float); Q=np.zeros(len(P)); B=[]
    for q in pl:
        k=np.isin(z.mes,q); t_=np.isin(z.mes,np.setdiff1d(meses,q)); 
        for c in(0,1): T=t_&(z.cl==c); a=np.c_[np.ones(T.sum()),A[T]]; S=a.T@a/len(a); b=np.linalg.solve(S+np.diag([0,*(np.diag(S)[1:]*.3)]),a.T@y[T]/len(a)); K=k&(z.cl==c); Q[K]=np.c_[np.ones(K.sum()),A[K]]@b; B.append(b)
    return P,Q,np.mean(B,0)
if __name__=='__main__':
    print('costo en ATR por mercado, micro y mini:'); 
    for i in IDXS+['GC','CL']: X=M(i); print(i,np.nanmedian(X.k/X.atr[X.desc&(X.ses>20200000)]).round(4),np.nanmedian(costos.friccion_rt_puntos(i,'base')/X.atr[X.desc&(X.ses>20200000)]).round(4),end=' | ')
    print(); out=[]
    for h in range(4):
        z=Banco(h); pl=np.array_split(np.random.default_rng(1).permutation(z.ta),5); P,Q,b=prever(z,z.ta,pl); mk=np.isin(z.mes,z.ta); y=z.D.g.to_numpy(); cst=z.D.c.to_numpy()
        for n_,p in(('solo',P),('voto',Q)):
            u=np.quantile(p[mk],[.5,.9,.97,.99]); print(h,n_,'bruto real en los mejores 50/10/3/1 %:',[round(y[mk&(p>=v)].mean(),4) for v in u],'costo',[round(cst[mk&(p>=v)].mean(),4) for v in u],end=' ')
            for m_ in('todos','IDX','NQ'):
                k=mk&(np.ones(len(p),bool) if m_=='todos' else np.isin(z.D.m,IDXS) if m_=='IDX' else (z.D.m=='NQ').to_numpy())
                for uu in(0.,.01): out.append(dict(h=h,que=n_,mk=m_,u=uu,**res(z.opera(p,k,uu),len(z.ta))))
            print()
        if h==0: print('pesos (constante, propio, mismo mercado, indices)',b.round(4)); a=z.opera(Q,mk,0.); a['net']=a.g-a.c; print(a.groupby('m').agg(n=('g','size'),g=('g','mean'),c=('c','mean'),net=('net','mean')).round(4).to_string()); print(a.groupby(a.regla).net.agg(['size','mean']).sort_values('size').tail(12).round(3).to_string())
        del z
    print(pd.DataFrame(out).round(3).to_string())
