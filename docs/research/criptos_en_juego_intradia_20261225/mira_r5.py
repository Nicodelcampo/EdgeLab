import sys; sys.path.insert(0,'/home/user/EdgeLab/docs/research/criptos_en_juego_intradia_20261225')
from sostiene import *
from con_stop import dias_de
q,di=pd.read_parquet(TMP/'comb_ELEGIR.parquet'),dias_de({'ELEGIR'})
p=fuera_de_mes(q,32,.1); g,W,A,cat=corre(q,p,.003,0,devuelve_ops=True)
s=diaria(g); y=pd.to_datetime(s.index,unit='D').year
print('neto por año',s.neto.groupby(y).sum().round(3).to_dict(),'bruto',s.bruto.groupby(y).sum().round(3).to_dict())
C=np.nan_to_num(W*np.nan_to_num(A)); h=(g.t//3600%24).values
print('bruto moneda por hora',{int(k):round(C[h==k].sum(),3) for k in np.unique(h)},'largo',C[W>0].sum().round(3),'corto',C[W<0].sum().round(3),'cobertura',g.btc.sum().round(3),'nominal L/C',W[W>0].sum().round(1),W[W<0].sum().round(1))
t=pd.Series(C.sum(0),cat).sort_values(); print(t.head(4).round(3).to_dict(),t.tail(6).round(3).to_dict())
F=q.f16.values
rng=np.random.default_rng(1); pl=[ficha5(corre(q,p,.003,0,azar=rng),di) for _ in range(30)]
pl=pd.DataFrame(pl); print('placebo barajado Sh0 media',pl.Sh0.mean().round(2),'p95',pl.Sh0.quantile(.95).round(2),'max',pl.Sh0.max().round(2),'Sh20 media',pl.Sh20.mean().round(2))
# que rasgos pesan
w=pesos(q,32,.1); X=matriz(q); imp=pd.Series(w*X.std(0)*1e4,RASGOS+[f'{r}@{v}' for v in (2,6,10,14,18) for r in ('r1','r4','r8','r24','t4')]+['r4*v4','r4*doi4','r24*prem','z4>1.5','z4>1.5@2'])
o=imp.abs().sort_values(ascending=False).index; print(imp[o[:16]].round(1).to_dict())
# control: sin lo nocturno, sin funding/premio, sin OI
for nom,fuera in dict(sin_noche=['z4>1.5@2','r1@2','r4@2','r8@2','r24@2','t4@2'],sin_premio=['prem','dprem','fund','r24*prem'],sin_oi=['doi1','doi4','doi24','ls4','top4','r4*doi4'],sin_agresion=['t1','t4','t24']).items():
    k=[i for i,n in enumerate(imp.index) if n not in fuera]; y0=objetivo(q,32); v=np.isfinite(y0); mes=pd.to_datetime(q.t,unit='s').dt.strftime('%Y%m').values; pp=np.full(len(q),np.nan)
    for m in np.unique(mes):
        kk=v&(mes!=m); pp[mes==m]=X[mes==m][:,k]@ajusta(X[kk][:,k],y0[kk],.1)
    f=ficha5(corre(q,pp,.003,0),di); print(nom,{a:round(f[a],2) for a in ('ops','pb_op','Sh0','Sh10','Sh20')})
