from corre import *; from edgelab import holdout
R=pd.read_pickle('res.pkl'); DI=pd.read_pickle('diario.pkl')
# 1) sirve elegir con esta criba?
F=pd.DataFrame({k:(v/v.std()) for k,v in DI.items()}); a=F.index.to_numpy()//10000; T0=pd.read_pickle('E:/EdgeLab-turnos/modulos/T.pkl'); T_=(T0.pnl_pts/T0.entry_price).groupby(T0.fecha).sum()
for nom,(m,q) in {'pares->impares':(a%2==0,a%2==1),'impares->pares':(a%2==1,a%2==0),'<=2020->2021+':(a<=2020,a>=2021)}.items():
    t1=F[m].apply(lambda c:tt(c.dropna())); t2=F[q].apply(lambda c:tt(c.dropna())); id_=[k[0] for k in F]; t1=t1.fillna(-9); b=t1.groupby(id_).idxmax(); s=t1[b.tolist()].sort_values(ascending=False); print(nom,f'corr de rangos {t1.corr(t2,method="spearman"):.2f}',{n:round(t2[s.index[:n]].mean(),2) for n in(5,10,20)},'todas',round(t2.mean(),2),'| cartera top10 Sharpe',round((lambda x:x.mean()/x.std()*252**.5)(F.loc[q,s.index[:10]].fillna(0).sum(axis=1)),2))
def ver(tit,mk,fn,ps,det=False):
    print('\n##',tit)
    for p in ps:
        L=[(m,corre(M(m),fn(M(m),p))) for m in mk]; d=junta([x for _,x in L])
        if len(d)<30: print(p,'pocas'); continue
        r=med(d); y=d.s//10000; D=(d.g-d.c); print(f"{str(p):42s} n {len(d):5d} dias {d.s.nunique():4d} bruto {r['bruto']:+.3f} neto {r['neto']:+.3f} t {r['t']:+.2f} | "+' '.join(f"{u}-{v}:{D[(y>=u)&(y<=v)].mean():+.3f}" for u,v in((2008,2013),(2014,2019),(2020,2022),(2023,2026)))+(' | '+' '.join(f"{m}:{(x[1]-x[2]).mean():+.2f}" for m,x in L if len(x[0])>10) if det else ''))
def acum(X,j='ES'): return pd.Series(de(X,j,'r1')).fillna(0).groupby([X.q.year,X.q.month]).cumsum().to_numpy()
def f(X,p): e,x,dia,u,w=p; return dict(e=t(e),s=np.where((fm(X)==dia),usd(X)*sg(acum(X),u)*w,0),x=t(x))
FXM=['D_EURUSD','D_GBPUSD','D_AUDUSD','D_NZDUSD','D_USDCAD','D_USDCHF']; FUTX=['6E','6B']
ver('38 fin de mes, divisas (hora, salida, dia desde el final, umbral)',FXM+FUTX,f,[(e,x,1,1.,1) for e in('1805','0300','0600','0800') for x in('1000','1100','1300','1555')]+[('0300','1100',1,u,1) for u in(0.,.5,2.,3.)]+[('0300','1100',k,1.,1) for k in(2,3,4,6,10,15)],True)
ver('38 sólo futuros, historia larga',FUTX,f,[('0300','1100',1,1.,1),('0300','1100',1,0.,1),('0300','1555',1,1.,1),('0300','1100',5,1.,1)],True)
def f(X,p): h,lag,x,dia,u=p; e=t(h); m=X.mv(e,e+lag); return dict(e=e+lag,s=np.where((X.w==dia) if dia<9 else (X.w!=3),sg(m,u),0),x=t(x))
ver('35 gas jueves 10:30 (hora, demora, salida, dia, umbral)',['NG'],f,[('1030',l,x,3,.08) for l in(2,5,10,15,20,30) for x in('1200','1425','1555')]+[('1030',15,'1425',3,u) for u in(0.,.05,.15,.25)]+[('1030',15,'1425',k,.08) for k in(0,1,2,4)]+[('0930',15,'1425',3,.08),('1130',15,'1425',3,.08)])
fn=lambda d:zz(d.HYG.pct_change())-zz(d.SPY.pct_change()); g=et(fn,'HYG','SPY')
ver('81 credito contra acciones',IDX,g,[(1,h,u) for h in('1805','0300','0930') for u in(0.,.35,.7,1.,1.5)],True)
hy=et(lambda d:zz(d.HYG.pct_change()),'HYG'); sp=et(lambda d:-zz(d.SPY.pct_change()),'SPY'); ver('81 control: solo HYG',IDX,hy,[(1,'1805',.7)]); ver('81 control: solo ir contra SPY',IDX,sp,[(1,'1805',.7)])
def f(X,p): v=X.rel(X.vol(0,1380)); a=X.prev(v); r=X.prev(X.r); return dict(e=t(p[1]),s=np.where((a>p[0])&(a<p[3]),-sg(r,p[2]),0),x=F_)
F_=t('1555'); ver('121 volumen extremo ayer: ir contra (control: mismo movimiento sin volumen)',FV,f,[(1.3,'0930',.3,99),(1.6,'0930',.3,99),(2.,'0930',.3,99),(1.6,'0930',.6,99),(1.6,'0800',.3,99),(1.6,'1805',.3,99),(0.,'0930',.3,1.1),(0.,'0930',.6,1.1)],True)
