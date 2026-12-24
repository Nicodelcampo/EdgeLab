"""Capa de relaciones: carteras de patas guardadas elegidas en unos años y medidas en otros. Sólo DESC."""
import sys; sys.path[:0]=['../cobro_rapido','E:/EdgeLab-sistema','E:/EdgeLab-sistema/tools']
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
sh=lambda x:x.mean()/x.std()*252**.5
# 1) SQX: reales contra sus propios controles
d=pd.read_csv('E:/EdgeLab-sistema/docs/research/fabrica_sqx_20261130/OPS.csv.gz',low_memory=False); d=d[d.bloque=='DESC']; d['y']=d.dia.astype(str).str.replace('-','').str[:4].astype(int)
g=d.groupby(['nulo','semilla','estrategia',d.y%2]).neto.agg(['mean','std','size']).unstack(); t=g['mean']/g['std']*g['size']**.5; ok=(g['size']>=60).all(axis=1); t=t[ok]
ps=t.xs(False,level=0); nu=t.xs(True,level=0); print('SQX reales',len(ps),'controles',len(nu)); 
for u in(1.,1.5,2.): print(f'  t>{u} en las dos mitades: reales {((ps>u).all(axis=1)).mean():.3f} ({(ps>u).all(axis=1).sum()}) | control {((nu>u).all(axis=1)).mean():.3f}')
print('  media de t: reales',ps.mean().round(2).to_list(),'control',nu.mean().round(2).to_list()); print(ps[(ps>1).all(axis=1)].assign(m=lambda x:x.min(axis=1)).sort_values('m',ascending=False).head(12).round(2).to_string())
# 2) carteras
A=pd.read_pickle('../matriz/ops_repo.pkl'); A=A[A.fecha>=20120101]; D=A.groupby(['camp','est','fecha']).x.agg(['sum']).reset_index(); camp=D.drop_duplicates('est').set_index('est').camp
Y=D.pivot_table(index='fecha',columns='est',values='sum'); n=Y.notna(); F=Y.fillna(0); yr=F.index.to_numpy()//10000
T=pd.read_pickle('E:/EdgeLab-turnos/modulos/T.pkl'); T=(T.pnl_pts/T.entry_price).groupby(T.fecha).sum().reindex(F.index).fillna(0); rng=np.random.default_rng(3)
C={'pares->impares':(yr%2==0,yr%2==1),'impares->pares':(yr%2==1,yr%2==0),'<=2020->2021+':(yr<=2020,yr>=2021)}
for nom,(a,b) in C.items():
    def act(m,k): x=n[k].to_numpy()[m]; i=np.where(x)[0]; return (0,0) if len(i)<60 else (len(i)/(i[-1]-i[0]+1)*21,len(i))
    el=[k for k in F if act(a,k)[0]>=5 and act(b,k)[0]>=5 and F[k][a].value_counts(normalize=True).iloc[0]<.97 and abs(sh(F[k][a]))<6]
    Z=F[el]/F[el][a].std(); S=Z[a].apply(sh); cT=Z[a].corrwith(T[a]); R=Z[a].corr()
    def elige(orden,tope=6,cmax=.3):
        s=[]
        for k in orden:
            if abs(cT[k])<cmax and all(abs(R.loc[k,j])<cmax for j in s) and sum(camp[j]==camp[k] for j in s)<2: s.append(k)
            if len(s)==tope: break
        return s
    s=elige([k for k in S.sort_values(ascending=False).index if S[k]>.5]); q=Z[s]; al=[sh(Z[elige(rng.permutation(el))][b].sum(axis=1)) for _ in range(300)]
    pos=[k for k in el if S[k]>0]; ap=[sh(Z[elige(rng.permutation(pos))][b].sum(axis=1)) for _ in range(300)]
    # hermanas: misma campaña que cada elegida, al azar -> cuánto es la campaña y cuánto la regla
    her=[sh(Z[[rng.choice([j for j in el if camp[j]==camp[k]]) for k in s]][b].sum(axis=1)) for _ in range(300)]
    print(f"\n{nom}: {len(el)} elegibles de {camp[el].nunique()} campañas; elegida {sh(q[a].sum(axis=1)):.2f} -> {sh(q[b].sum(axis=1)):.2f} | al azar {np.mean(al):.2f} (p95 {np.quantile(al,.95):.2f}) | positivas al azar {np.mean(ap):.2f} | hermanas al azar {np.mean(her):.2f} (p95 {np.quantile(her,.95):.2f})")
    print(pd.DataFrame({'Sh antes':S[s],'Sh despues':q[b].apply(sh),'dias/mes':[act(b,k)[0] for k in s],'corr T':cT[s]}).round(2).to_string())
