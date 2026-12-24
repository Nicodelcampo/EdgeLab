import sys,pickle,numpy as np,pandas as pd
from edgelab.propfirm import cuenta as Q
from edgelab.holdout import a5_bloque
V=pickle.load(open('robot.pkl','rb')); dias=np.array([d for d in pd.bdate_range('2018-01-01','2026-09-30').strftime('%Y%m%d').astype(int) if a5_bloque(int(d))=='DESC']); me=dias//100
def ser(v,w,extra=0.):
    b=(v.pts-(np.maximum(v.spr,1.75e-4*v.px)+extra*1e-4*v.px))/v.riesgo; L=np.minimum(-v.mae/v.riesgo,b); f=lambda x:x.groupby(v.fecha).sum().reindex(dias).fillna(0).to_numpy()*w; return f(b),f(L)
K={'fabrica sin stop':dict(zip(['T fabrica 1,25','R stop None','Z45 stop None'],[1,1,1])),'propuesta T1,25 R,Z 0,5':dict(zip(['T fabrica 1,25','R stop 0.5','Z45 stop 0.5'],[1,1,1])),'robot MT5 hoy':dict(zip(['T robot 1,0','R stop 0.5','Z40 stop 0.5'],[1,1,1])),'propuesta R,Z al doble':dict(zip(['T fabrica 1,25','R stop 0.5','Z45 stop 0.5'],[1,2,2])),'solo T':{'T fabrica 1,25':1},'solo R y Z':{'R stop 0.5':1,'Z45 stop 0.5':1}}
n=sys.argv[1]; ks=[k for i,k in enumerate(K) if str(i) in n]; O=[]
def corre(g,l,plan,fr,rr,cam=2500):
    a=g!=0; mu=g[a].mean(); G=np.where(a,g-(1-fr)*mu,0)*rr; L=np.where(a,np.minimum(l-(1-fr)*mu,0),0)*rr; return Q.resumir(Q.correr(G,np.minimum(L,G),Q.planes()[plan],caminos=cam,dias=504),252)
for k in ks:
    for ex in(0,1.):
        S=[ser(V[z],w,ex) for z,w in K[k].items()]; g=sum(s[0] for s in S); l=sum(s[1] for s in S); m=pd.Series(g).groupby(me).sum()
        print(f'{k:26s} costo extra {ex} Sh {m.mean()/m.std()*12**.5:.2f} R/mes {m.mean():.2f} dias/mes {(g!=0).sum()/len(m):.1f} peor dia R {g.min():.1f} peor minimo {l.min():.1f} meses en rojo {(m<0).mean():.2f}')
        if ex: continue
        for plan in('FTMO_DOS_PASOS','FTMO_SWING_PAISES','FTMO_UN_PASO'):
            for rr in(.004,.005,.0065,.0075,.01,.0125,.015):
                r=dict(canasta=k,plan=plan,R=rr*100,peor_min=l.min()*rr*100)
                for fr,f in((1,'e1'),(.5,'e.5'),(0,'e0')): z=corre(g,l,plan,fr,rr); r.update({f'P12 {f}':z['p_retiro12'],f'mes {f}':z['meses_primer_retiro'],f'n12 {f}':z['neto12'],f'ev {f}':z['evals24']})
                O.append(r)
O=pd.DataFrame(O).drop(columns=['mes e0','ev e0','ev e1']); O.to_pickle(f'cta{n}.pkl')
if '1' in n: print(O[O.canasta.str.startswith('propuesta T')].round(2).to_string(index=False))
print(O.loc[O.groupby(['canasta','plan'],sort=False)['n12 e.5'].idxmax()].round(2).to_string(index=False))
