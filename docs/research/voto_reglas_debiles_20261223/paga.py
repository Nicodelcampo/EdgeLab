"""Alguna regla conjunta paga su costo sola? Costo de mini. Se elige por t conjunta de taller (>=3,5) y neto de taller del propio mercado (t>=2, 2018+); se mira el examen 2018+. Reales y falsas."""
import sys,numpy as np,pandas as pd; sys.path.insert(0,'E:/EdgeLab-sistema'); from edgelab.forja import conjunto as c,mando; from edgelab.forja.panel import jugar,senales; from edgelab.forja.carrera import condiciones; from edgelab import costos
ms=sys.argv[1].split(','); z=c.Mesa('E:/EdgeLab-fabrica/data/m1nt8','E:/EdgeLab-turnos/forja/velas',solo=ms); S=c.distintas(mando._lineas(mando.casa()/'conjunto.jsonl.gz'),3.5); ts=lambda v:v.mean()/v.std(ddof=1)*len(v)**.5 if len(v)>5 and v.std()>0 else 0.
for m in ms:
    x=z.Z[m]; P=x.P; ses=P.B.ses; cm=costos.friccion_rt_puntos(m,'base'); r={}
    for nm in ('real','falso'):
        o=[]
        for w in S[nm][:400]:
            q=w['q']; d,k,s,g,p=jugar(P,q,(P.B.parte>0)&(ses>=20180101),senales(P,q),x.fuente(w['giro'])); v=condiciones(p)[:,w['j']]>0; d,g=d[v],g[v]*w['s']
            if len(d)<60: continue
            n=g-cm/P.atr[d]; pa=P.B.parte[d]; ym=ses[d]//100; f=lambda a:ts(pd.Series(n[pa==a]).groupby(ym[pa==a]).sum()); o.append((g.mean(),n[pa==1].mean(),f(1),n[pa==2].mean() if (pa==2).any() else 0,f(2),len(d)))
        o=np.array(o); e=o[(o[:,2]>=2)] if len(o) else o; r[nm]=f'{nm} {len(o)}: bruto {o[:,0].mean():+.3f} neto examen {o[:,3].mean():+.3f} positivas {np.mean(o[:,3]>0):.0%} | elegidas {len(e)}'+(f' neto examen {e[:,3].mean():+.3f} t {e[:,4].mean():+.2f} positivas {np.mean(e[:,3]>0):.0%}' if len(e) else '')
    print(m,'costo',round(float(np.nanmean(cm/P.atr[ses>=20180101])),3),' || '.join(r.values()),flush=True)
