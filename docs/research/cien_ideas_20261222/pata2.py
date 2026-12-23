from corre import *
FXM=['D_EURUSD','D_GBPUSD','D_AUDUSD','D_NZDUSD','D_USDCAD','D_USDCHF','6E','6B']; S={}
for m in FXM:
    X=M(m); a=pd.Series(de(X,'ES','r1')).fillna(0).groupby([X.q.year,X.q.month]).cumsum().to_numpy(); u=usd(X)
    for k in(1,2,3,5,10):
        s=np.where(fm(X)==k,u*sg(a,1.),0); S[('ida',k,m)]=corre(X,dict(e=t('1805'),s=s,x=t('1100')))
        for e in('1100','1105','1130'): S[('vuelta '+e,k,m)]=corre(X,dict(e=t(e),s=-s,x=t('1555')))
        mv=X.mv(0,t('1100')); S[('vuelta segun lo que se movio',k,m)]=corre(X,dict(e=t('1100'),s=np.where(fm(X)==k,-sg(mv,.2),0),x=t('1555')))
DI={}
for (p,k) in dict.fromkeys((a,b) for a,b,_ in S):
    d=junta([S[(p,k,m)] for m in FXM]); r=med(d); DI[(p,k)]=(d.g-d.c).groupby(d.s).mean(); y=d.s//10000; print(f"{p:30s} dia -{k:2d} ops {r['n']} bruto {r['bruto']:+.3f} neto {r['neto']:+.3f} t {r['t']:+.2f} pares {r['tpar']:+.1f} impares {r['timp']:+.1f} 2021+ {r['neto21']:+.3f} (t {r['t21']:+.1f}) futuros {np.concatenate([S[(p,k,m)][1]-S[(p,k,m)][2] for m in('6E','6B')]).mean():+.3f}")
z=pd.concat([DI[('ida',1)],DI[('vuelta 1105',1)]],axis=1).fillna(0); q=z.sum(axis=1); print('corr ida-vuelta',round(z.corr().iloc[0,1],2),'juntas t',round(tt(q),2),'dias ganados',round((q>0).mean(),2),'n',len(q))
