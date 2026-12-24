"""2 de 3 contextos (ayer ida y vuelta, VIX sin salto, noche a favor), congelado de NQ, sobre los modulos en cada mercado. Placebo: contexto de otra fecha (corrido 20-400 sesiones)."""
import numpy as np,pandas as pd,sys
D=pd.read_pickle('todo.pkl'); v=pd.read_parquet('E:/EdgeLab-fabrica/data/m1nt8/cboe_volatility_daily.parquet',columns=['vix_close']); v=v[v.index<'2026-10-01'].vix_close.dropna(); dv=v.pct_change(); dp=dv.rolling(250,min_periods=60).rank(pct=True); vi=pd.to_datetime(v.index).strftime('%Y%m%d').astype(int).values; rg=np.random.default_rng(1); O=[]
for (m,r),x in D.groupby(['m','rel']):
    c=pd.read_pickle(f'ctx_{m}_{r}.pkl'); f=c.index.values; j=np.searchsorted(vi,f)-1; vs=np.where(j>=0,dp.values[np.maximum(j,0)],np.nan); a=np.nan_to_num(c.pt.values)>.5; b=np.nan_to_num(vs,nan=1)<.6; n=c.noche.values; i=np.minimum(np.searchsorted(f,x.fecha.values),len(f)-1); s=x.side.values; x=x.copy(); q=lambda i:a[i].astype(int)+b[i]+(np.nan_to_num(s*n[i])>.1); x['k']=q(i); x['a'],x['b'],x['n']=a[i],b[i],np.nan_to_num(s*n[i])>.1
    for z in range(60): x[f'p{z}']=(q((i+int(rg.integers(20,400))*rg.choice([-1,1]))%len(f))>=2)
    O.append(x)
D=pd.concat(O); D.to_pickle('ctx_ops.pkl'); T=lambda z:z.mean()/z.std()*len(z)**.5; ME=np.sort(D.mes.unique())
mm=lambda x,c='R':x.groupby('mes')[c].sum().reindex(ME,fill_value=0)
G={'fuera de EEUU':(D.rel=='LOC')&(D.m!='XAUUSD'),'S&P, Dow, Russell':D.m.isin(['USA30IDXUSD','USA500IDXUSD','USSC2000IDXUSD']),'NQ (US100)':D.m=='USATECHIDXUSD','Europa reloj NY':(D.rel=='NY')&D.m.isin(['DEUIDXEUR','FRAIDXEUR','GBRIDXGBP']),'oro':D.m=='XAUUSD'}
P=[f'p{z}' for z in range(60)]
for g,sel in G.items():
    X=D[sel]
    if not len(X): continue
    print(f'\n== {g} ({X.m.nunique()} mercados)'); L=[(q,x) for q,x in X.groupby('mod')]+[('TODOS',X),('A20+N+V',X[X['mod'].isin(['A20','N','V'])])]
    for q,x in L:
        si,no=x[x.k>=2],x[x.k<2]; d=si.R.mean()-no.R.mean(); pl=np.array([x.R[x[p]].mean()-x.R[~x[p]].mean() for p in P]); ms=mm(si); h=ms[ms.index<202101],ms[ms.index>=202101]
        print(f'{q:8s} ops/mes con ctx {len(si)/len(ME):6.1f} | neto con {si.R.mean():+.3f} sin {no.R.mean():+.3f} dif {d:+.3f} p {np.mean(pl>=d):.2f} | t {T(ms):5.1f} ({T(h[0]):4.1f}/{T(h[1]):4.1f}) Sh {ms.mean()/ms.std()*12**.5:5.2f} | bruto {si.Rb.mean():+.3f} exceso {si.ex.mean():+.3f} | mercados + {(si.groupby("m").R.mean()>0).sum()}/{x.m.nunique()}')
    print('  por contexto suelto, todos los modulos:',{c:(round(X.R[X[c]].mean(),3),round(X.R[~X[c]].mean(),3)) for c in'abn'},'por cantidad',X.groupby('k').R.mean().round(3).to_dict())
