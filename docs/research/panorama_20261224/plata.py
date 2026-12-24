import sys,pickle,numpy as np,pandas as pd
sys.path.insert(0,'E:/EdgeLab-sistema')
from edgelab.propfirm import cuenta as Q
from edgelab.holdout import a5_bloque
q=sys.argv[1]; PL=Q.planes()
def tab(nm,g,l,plan,da,rrs,act=True,fr=(1,.5,.25,0)):
    a=(g!=0) if act else np.ones(len(g),bool); mu=g[a].mean()
    for rr in rrs:
        r=[]
        for f in fr:
            G=np.where(a,g-(1-f)*mu,0)*rr; L=np.where(a,np.minimum(l-(1-f)*mu,0),0)*rr; x=Q.correr(G,np.minimum(L,G),PL[plan],caminos=3000,dias=2*da); z=Q.resumir(x,da); r.append(f"{z['p_retiro12']:.2f}/{z['neto12']:6d}/{z['evals24']:.1f}")
        print(f'{nm:24s} {plan:18s} {rr:7.4f} | '+' | '.join(r),flush=True)
print('P cobrar 12m / neto 12m USD por cuenta de 100K / evaluaciones en 24m, con ventaja 1, 1/2, 1/4 y 0')
if q in('trz','v'):
    V=pickle.load(open('E:/EdgeLab-turnos/ftmo_us100/robot.pkl','rb')); dias=np.array([d for d in pd.bdate_range('2018-01-01','2026-09-30').strftime('%Y%m%d').astype(int) if a5_bloque(int(d))=='DESC'])
    def ser(v): b=(v.pts-np.maximum(v.spr,1.75e-4*v.px))/v.riesgo; L=np.minimum(-v.mae/v.riesgo,b); f=lambda x:x.groupby(v.fecha).sum().reindex(dias).fillna(0).to_numpy(); return f(b),f(L)
    S=[ser(V[k]) for k in('T fabrica 1,25','R stop 0.5','Z45 stop 0.5')]; g=sum(s[0] for s in S); l=sum(s[1] for s in S)
    if q=='v':
        o=pd.read_pickle('E:/EdgeLab-turnos/traslado/W.pkl'); o=o[(o.m=='USATECHIDXUSD')&(o['mod']=='V')&(o.k>=2)]; h=o.groupby('fecha').R.sum().reindex(dias).fillna(0).to_numpy(); g=g+h; l=l+np.minimum(h,np.where(h!=0,-.6,0))
    m=pd.Series(g).groupby(dias//100).sum(); y=pd.Series(g).groupby(dias//10000).sum(); print(q,'Sharpe',round(m.mean()/m.std()*12**.5,2),'R por ano',y.round(1).to_dict(),'dias activos/mes',round((g!=0).sum()/len(m),1))
    for p in('FTMO_DOS_PASOS','FTMO_SWING_PAISES','FTMO_UN_PASO'): tab('T+R+Z'+('+V' if q=='v' else ''),g,l,p,252,(.0075,.01))
else:
    d=pd.read_csv('E:/EdgeLab-sistema/docs/research/cripto_prop_hyro_20261215/SERIES_DESC_REP.csv.gz'); mn=pd.read_csv('E:/EdgeLab-sistema/docs/research/cripto_prop_hyro_20261215/MINIMOS_1H.csv.gz'); print(d.columns.tolist(),len(d),d.iloc[0].tolist()); print(mn.columns.tolist(),len(mn),mn.iloc[0].tolist())
