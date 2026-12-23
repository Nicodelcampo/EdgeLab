"""Mide todas las ideas. Placebo: la misma senal corrida entre 7 y 400 sesiones (conserva lado, hora, costo y frecuencia; rompe la causa)."""
import sys,time; from ideas import *
K=[int(k) for k in np.random.default_rng(5).choice(np.arange(7,400),24,replace=False)]
def junta(L):
    if not L: return None
    d=pd.DataFrame(dict(s=np.concatenate([a for a,_,_ in L]),g=np.concatenate([b for _,b,_ in L]),c=np.concatenate([c for _,_,c in L]))); return d
def med(d):
    D=(d.g-d.c).groupby(d.s).sum(); G=d.g.groupby(d.s).sum(); a=D.index.to_numpy()//10000; return dict(n=len(d),bruto=d.g.mean(),costo=d.c.mean(),neto=(d.g-d.c).mean(),t=tt(D),tb=tt(G),tpar=tt(D[a%2==0]),timp=tt(D[a%2==1]),t21=tt(D[a>=2021]),n21=(d.s>=20210101).sum(),neto21=(d.g-d.c)[d.s>=20210101].mean())
if __name__=='__main__':
    parte,de_=int(sys.argv[1]),int(sys.argv[2]); T0=time.time(); by={}; ACU={}
    todos=sorted({m for q in IDEAS for m in q['mk']}); mios=todos[parte::de_]
    for m in mios:
        X=M(m)
        for q in IDEAS:
            if m not in q['mk']: continue
            for v,p in enumerate(q['ps']):
                try: o=q['fn'](X,p)
                except Exception as ex: print('ERROR',q['n'],m,p,repr(ex)[:150],flush=True); continue
                ACU[(q['n'],v,m)]=[corre(X,o,k) for k in [0]+K]
        print(m,round(time.time()-T0),'s',flush=True)
    pd.to_pickle(ACU,f'acu_{parte}.pkl')
