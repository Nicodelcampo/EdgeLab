import numpy as np,pandas as pd
D=pd.read_pickle('ctx_ops.pkl'); D['antes']=(D['min']<570)|(D['min']>=1080); print('porcentaje de entradas antes de la apertura:',D.groupby('mod').antes.mean().round(2).to_dict())
ME=np.sort(D.mes.unique()); mm=lambda x:x.groupby('mes').R.sum().reindex(ME,fill_value=0); T=lambda z:z.mean()/z.std()*len(z)**.5; P=[f'p{z}' for z in range(60)]
G={'fuera de EEUU':(D.rel=='LOC')&(D.m!='XAUUSD'),'S&P Dow Russell':D.m.isin(['USA30IDXUSD','USA500IDXUSD','USSC2000IDXUSD']),'NQ':D.m=='USATECHIDXUSD','Europa reloj NY':(D.rel=='NY')&D.m.isin(['DEUIDXEUR','FRAIDXEUR','GBRIDXGBP']),'oro':D.m=='XAUUSD'}
for g,s in G.items():
    for nm,w in(('ANTES (ve el futuro)',D.antes),('DESPUES (valido)',~D.antes)):
        X=D[s&w]; print(f'\n{g} | {nm}')
        for q,x in ([(q,x) for q,x in X.groupby('mod')] if 'valido' in nm else [])+[('TODOS',X)]:
            si,no=x[x.k>=2],x[x.k<2]
            if len(si)<40: continue
            d=si.R.mean()-no.R.mean(); pl=np.array([x.R[x[p]].mean()-x.R[~x[p]].mean() for p in P]); m=mm(si); h=m[m.index<202101],m[m.index>=202101]
            print(f'  {q:6s} ops/mes {len(si)/len(ME):6.1f} neto con {si.R.mean():+.3f} sin {no.R.mean():+.3f} dif {d:+.3f} p {np.mean(pl>=d):.2f} | t {T(m):5.1f} ({T(h[0]):4.1f}/{T(h[1]):4.1f}) Sh {m.mean()/m.std()*12**.5:5.2f} bruto {si.Rb.mean():+.3f}')
