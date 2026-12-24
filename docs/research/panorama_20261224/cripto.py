import sys,numpy as np,pandas as pd
sys.path.insert(0,'E:/EdgeLab-sistema')
from edgelab.propfirm import cuenta as Q
B='E:/EdgeLab-sistema/docs/research/cripto_prop_hyro_20261215/'; d=pd.read_csv(B+'SERIES_DESC_REP.csv.gz'); m=pd.read_csv(B+'MINIMOS_1H.csv.gz'); d['dt']=d.dt.str[:10]; m['dt']=m.dt.str[:10]; d=d.merge(m,on='dt'); assert set(d.bloque)<={'DESC','REP'}, set(d.bloque); assert d.dt.max()<'2026-10-01'
p=d.taker.to_numpy(); sd=p.std(ddof=1)*365**.5; mu=p.mean(); print('Sharpe',round(mu*365/sd,2),'vol 1x',round(sd,2),'dias',len(d))
for plan in sys.argv[1].split(','):
  for v in(.10,.15,.20):
    for mi in('min_1h','min_1h_extremos'):
        r=[]
        for f in(1,.5,.25,0):
            k=v/sd; g=(p-(1-f)*mu)*k; l=np.minimum(d[mi].to_numpy()-(1-f)*mu,0)*k; z=Q.resumir(Q.correr(g,l,Q.planes()[plan],caminos=3000,dias=730),365); r.append(f"{z['p_retiro12']:.2f}/{z['neto12']:6d}/{z['evals24']:.1f}")
        print(plan,v,f'{mi:16s}','|',' | '.join(r),flush=True)
