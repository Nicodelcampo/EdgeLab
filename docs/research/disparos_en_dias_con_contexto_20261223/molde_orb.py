"""Estimacion rapida (no es resultado): ORB con contexto en el molde de Nico: objetivo 6 %, perdida max 4 % desde el mayor cierre (tope en el inicio), -2 % diario, mejor dia <= 40 %. Dias DESC por mes remuestreados; efecto DESC y efecto REP (misma varianza, media corrida). Solo cierres."""
import numpy as np,pandas as pd,sys; sys.path.insert(0,'E:/EdgeLab-sistema'); from edgelab.holdout import a5_bloque
o=pd.read_csv('E:/EdgeLab-sistema/docs/research/orb_contexto_nq_rep_20261223/OPS.csv.gz'); o=o[(o.clase=='EVENTO')&(o.bloque=='DESC')] if 'clase' in o else o[o.bloque=='DESC']
f=pd.bdate_range('2018-01-01','2026-09-29'); fi=f.strftime('%Y%m%d').astype(int); k=np.array([a5_bloque(int(x))=='DESC' for x in fi]); fi=fi[k]; m=fi//100; g=np.random.default_rng(5); U=np.unique(m); print(len(o),'ops',len(U),'meses')
for nom,q in (('DESC',0),('REP',.1274-.0566),('cero',.1274)):
    d=(o.R-q).groupby(o.fecha).sum().reindex(fi).fillna(0).to_numpy(); B=[d[m==u] for u in U]
    for r in (.5,.75,1,1.5):
        res=[];t=[]
        for _ in range(4000):
            v=np.maximum(np.concatenate([B[j] for j in g.integers(0,len(B),14)])[:252]*r,-2); s=np.cumsum(v); p=np.minimum(np.maximum(np.maximum.accumulate(np.r_[0,s[:-1]])-4,-4),0); mal=np.flatnonzero(s<=p); mx=np.maximum.accumulate(v); bien=np.flatnonzero((s>=6)&(mx<=.4*s)); a=mal[0] if len(mal) else 999; b=bien[0] if len(bien) else 999; res.append(1 if b<a else -1 if a<999 else 0); t.append(b if b<a else np.nan)
        res=np.array(res); print(nom,f'riesgo {r}%: pasa {np.mean(res==1):.0%} rompe {np.mean(res==-1):.0%} sin definir en un año {np.mean(res==0):.0%} | mediana ruedas {np.nanmedian(t):.0f}')
