import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from fondo import *
AC={}
def sen(X,k,u,rel=False):
    a=acum(X); 
    if rel: a=a-acum(X,'ZN')
    return np.where(fm(X)==k,sg(a,u),0)
def f(X,p): e,x,k,u,w,rel=p; return dict(e=t(e),s=usd(X)*w*sen(X,k,u,rel),x=t(x))
P=('1805','1100',1,1.,1,False)
ver('acciones menos bonos como senal',FXM+FUTX,f,[P,('1805','1100',1,1.,1,True),('1805','1100',1,2.,1,True)])
ver('horas vecinas',FXM+FUTX,f,[(e,x,1,1.,1,False) for e,x in(('1805','0300'),('1805','0800'),('1805','1030'),('1805','1115'),('1805','1130'),('2000','1100'),('0000','1100'),('1100','1555'))])
ver('otras divisas',['6J','D_EURJPY','D_GBPJPY','D_AUDJPY','D_EURGBP'],f,[P],True); ver('dolar-peso',['D_USDMXN'],f,[P])
ver('indices (rebalanceo: vender lo que subio)',IDX,f,[('1805','1555',1,1.,-1,False),('0930','1555',1,1.,-1,False),('1500','1555',1,1.,-1,False),('0930','1555',2,1.,-1,True),('0930','1555',1,1.,-1,True)],True)
ver('bonos y oro',['ZN','ZB'],f,[('1805','1555',1,1.,1,False),('1805','1100',1,1.,1,True)]); ver('oro/plata/cobre',MET,f,[P],True)
def fs(X,p): m=X.q.month.isin([3,6,9,12]); o=f(X,P); return dict(o,s=np.where(m==p,o['s'],0))
ver('fin de trimestre si/no',FXM+FUTX,fs,[True,False])
def fl(X,p): a=acum(X); return dict(e=t('1805'),s=usd(X)*np.where((fm(X)==1)&(a*p>1),p,0),x=t('1100'))
ver('lado: acciones subieron (1) / bajaron (-1)',FXM+FUTX,fl,[1,-1])
def f0_(X,p): return dict(e=t('1805'),s=usd(X)*np.where(fm(X)==1,p,0),x=t('1100'))
ver('control: siempre vender dolar el ultimo dia',FXM+FUTX,f0_,[1])
# placebo por permutacion de meses: misma fecha de fin de mes, senal de otro mes
d=junta([corre(M(m),f(M(m),P)) for m in FXM+FUTX]); y=(d.g-d.c); 
D=[]; rng=np.random.default_rng(1); base={}
for m in FXM+FUTX:
    X=M(m); o=corre(X,f0_(X,1)); o2=corre(X,f0_(X,-1)); base[m]=(pd.Series(o[1],o[0]),pd.Series(o[2],o[0]),pd.Series(sg(acum(X),1.),X.ses))
dias=sorted(set().union(*[b[0].index for b in base.values()])); s0=pd.Series({x:next((b[2].get(x) for b in base.values() if x in b[2].index),0) for x in dias}).fillna(0)
def est(s): q=pd.concat([(s.reindex(b[0].index)*b[0]-b[1])[s.reindex(b[0].index)!=0] for b in base.values()]); return tt(q.groupby(level=0).sum())
real=est(s0); pp=np.array([est(pd.Series(rng.permutation(s0.to_numpy()),s0.index)) for _ in range(1000)]); print(f'\npermutar meses: t real {real:.2f}, p = {(np.sum(pp>=real)+1)/1001:.4f}; mejor de 40 por azar (cota) {min(1,40*(np.sum(pp>=real)+1)/1001):.3f}')
# aporte
c=(d.g-d.c).groupby(d.s).mean(); h=junta([corre(M(m),g(M(m),(1,'1805',1.))) for m in IDX]); h=(h.g-h.c).groupby(h.s).mean(); v=junta([corre(M(m),dict(e=t('0930'),s=np.where(M(m).prev(M(m).rel(M(m).vol(0,1380)))>2,-sg(M(m).prev(M(m).r),.3),0),x=F_)) for m in FV]); v=(v.g-v.c).groupby(v.s).mean()
todos=M('ES').ses[M('ES').desc]; Z=pd.DataFrame(dict(finmes=c,credito=h,volumen=v,T=T_/T_.std()*.5)).reindex(todos).fillna(0); Z=Z[Z.index>=20120101]; print('corr\n',Z.corr().round(2).to_string()); 
for n in(['T'],['finmes'],['credito'],['volumen'],['T','finmes'],['T','finmes','credito'],['T','finmes','credito','volumen']): q=(Z[n]/Z[n].std()).sum(axis=1) if len(n)>1 else Z[n[0]]; a=q.index//10000; sh=lambda w:w.mean()/w.std()*252**.5; print(n,'Sharpe',round(sh(q),2),'2012-20',round(sh(q[a<=2020]),2),'2021+',round(sh(q[a>=2021]),2),'dias/mes',round((q!=0).mean()*21,1))
