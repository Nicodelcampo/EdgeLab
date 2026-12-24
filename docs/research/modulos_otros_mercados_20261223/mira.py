import glob,sys,numpy as np,pandas as pd
D=pd.concat([pd.read_pickle(f) for f in glob.glob('ops_*.pkl')]); PISO=dict(USA30IDXUSD=1.1,USA500IDXUSD=1.32,USSC2000IDXUSD=2.01,USATECHIDXUSD=1.75,DEUIDXEUR=1.2,GBRIDXGBP=1.5,XAUUSD=1.6); D['cost']=np.maximum(D.spr,D.m.map(PISO).fillna(0)); D['net']=D.pb-D.cost; D['R']=D.net/D.ri; D['Rb']=D.pb/D.ri; D['ex']=(D.pb-D.azar)/D.ri; D['mes']=D.fecha//100; D=D[np.isfinite(D.R)]; D.to_pickle('todo.pkl'); ME=np.sort(D.mes.unique()); corte=202101
def f(q,c='R'):
    m=q.groupby('mes')[c].sum().reindex(ME[ME>=q.mes.min()],fill_value=0); s=m.std(); a,b=m[m.index<corte],m[m.index>=corte]; t=lambda z:z.mean()/z.std()*len(z)**.5 if len(z)>5 and z.std()>0 else np.nan; return m,t(m),t(a),t(b),m.mean()/s*12**.5 if s>0 else np.nan
R=[]
for (s,r,q),x in D.groupby(['m','rel','mod']):
    m,t,a,b,sh=f(x); _,te,_,_,_=f(x.dropna(subset=['ex']),'ex'); R.append(dict(m=s[:9],rel=r,mod=q,ops_mes=len(x)/len(m),riesgo=x.ri.median(),costo_R=(x.cost/x.ri).mean(),bruto_R=x.Rb.mean(),neto_R=x.R.mean(),exceso=x.ex.mean(),t_exc=te,t=t,t17_20=a,t21_26=b,Sh=sh))
R=pd.DataFrame(R); R.to_pickle('res.pkl'); pd.set_option('display.width',220); print(R.sort_values(['mod','Sh'],ascending=[True,False]).round(2).to_string(index=False))
print('\n== modulo en todos los mercados AJENOS a NQ (cada mercado pesa igual, suma por mes)')
for nm,sel in(('fuera de EEUU, apertura local',(D.rel=='LOC')&(D.m!='XAUUSD')),('EEUU sin NQ',(D.rel=='NY')&D.m.isin(['USA30IDXUSD','USA500IDXUSD','USSC2000IDXUSD'])),('Europa reloj NY',(D.rel=='NY')&D.m.isin(['DEUIDXEUR','FRAIDXEUR','GBRIDXGBP']))):
    for q,x in D[sel].groupby('mod'):
        m,t,a,b,sh=f(x); _,tb,_,_,_=f(x,'Rb'); _,te,_,_,_=f(x.dropna(subset=['ex']),'ex'); pos=x.groupby('m').R.mean(); print(f'{nm:30s} {q:3s} ops/mes {len(x)/len(m):6.1f} bruto {x.Rb.mean():+.3f} (t {tb:4.1f}) exceso t {te:4.1f} neto {x.R.mean():+.3f} (t {t:4.1f}; {a:4.1f}/{b:4.1f}) Sh {sh:5.2f} mercados + {(pos>0).sum()}/{len(pos)}')
