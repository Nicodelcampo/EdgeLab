"""Mapa de precio de la matriz: mercado x mecanismo x hora x salida, bruto, costo y neto en ATR20, en dos mitades de anios. Solo DESC, sin operaciones sueltas."""
import numpy as np,pandas as pd,glob,os
R=[]
for f in sorted(glob.glob('capas/*.npz')):
    m=os.path.basename(f)[:-4]; z=np.load(f); s,G,F,N=z['ses'],z['G'],z['F'],z['N']; an=s//10000; op=(F>0)&np.isfinite(G)
    for j,n in enumerate(N):
        o=op[:,j]; 
        if o.sum()<200: continue
        g=G[o,j].astype(float); c=F[o,j].astype(float); a=an[o]; p=n.split('|'); x=dict(mercado=m.replace('D_','').replace('IDX','').replace('CMDUSD','') if m[0]=='D' else m,fuente='dukascopy' if m[0]=='D' else 'nt8',mecanismo=p[0],entrada=p[1][:2]+':'+p[1][2:],salida=p[2][:2]+':'+p[2][2:],stop=p[3] if len(p)>3 else '',n=int(o.sum()),ops_mes=o.mean()*21,bruto=g.mean(),desvio=g.std(),costo=c.mean(),bruto_pares=g[a%2==0].mean(),bruto_impares=g[a%2==1].mean(),bruto_2021=g[a>=2021].mean())
        R.append(x)
D=pd.DataFrame(R); d='E:/EdgeLab-sistema/docs/research/matriz_precio_20261222/'; os.makedirs(d,exist_ok=True); D.round(5).to_csv(d+'PRECIO.csv',index=False,lineterminator='\n'); print(len(D),os.path.getsize(d+'PRECIO.csv')//1024,'KB'); print(D.bruto_pares.corr(D.bruto_impares,method='spearman'))
D['fam']=D.mecanismo.str.extract(r'^([A-Z]+)'); print(D.groupby('fam')[['bruto_pares','bruto_impares','bruto','costo']].agg(['mean','std']).round(4).to_string()); print(D.groupby('fam').apply(lambda g:g.bruto_pares.corr(g.bruto_impares,method='spearman')).round(2).to_dict())
