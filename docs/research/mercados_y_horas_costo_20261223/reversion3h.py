"""Hilo de dos_ideas B: ir contra la media de los ultimos L dias del MISMO tramo de 3 h, contra el control de ir contra el movimiento total de esos dias. DESC, neto."""
import sys,numpy as np,pandas as pd; sys.path.insert(0,'E:/EdgeLab-sistema'); from edgelab.forja.panel import Base; from edgelab.forja.datos import MERCADOS; from edgelab.costos import friccion_rt_puntos as fr
t=lambda v:v.mean()/(v.std(ddof=1)+1e-12)*len(v)**.5; B={m:Base(m,'E:/EdgeLab-fabrica/data/m1nt8','E:/EdgeLab-turnos/forja/velas') for m in MERCADOS}; Y=np.unique(np.concatenate([b.ses[b.parte>0]//100 for b in B.values()])); et=(Y<201800); O=[]; H=[]
for m,b in B.items():
    p=np.c_[b.ap,b.P]; i=np.arange(0,241,36); r=(p[:,i+36]-p[:,i])/b.atr[:,None]; r[~np.isfinite(r)]=0; us=b.parte>0; ym=np.searchsorted(Y,b.ses[us]//100); c=(fr(m,'base')/b.atr[us])[:,None]*np.ones((1,7))
    for L in (3,5,10):
        a=pd.DataFrame(r).rolling(L).mean().shift(1).fillna(0).to_numpy(); tot=np.repeat(a.sum(1)[:,None],7,1)
        for nom,h in (('mismo tramo',a),('total',tot),('otros tramos',tot-a)):
            q=pd.DataFrame(np.abs(h)).rolling(250,min_periods=60).quantile(.8).shift(1).to_numpy(); w=(np.abs(h)>=q)[us]; g=(-np.sign(h)*r)[us]
            for e,k in (('2008-17',b.ses[us]<20180101),('2018+',b.ses[us]>=20180101)):
                z=w&k[:,None]; v=np.zeros(len(Y)); np.add.at(v,ym,((g-c)*z).sum(1)); vb=np.zeros(len(Y)); np.add.at(vb,ym,(g*z).sum(1)); s=et if e=='2008-17' else ~et; O.append((m,L,nom,e,g[z].mean(),(g-c)[z].mean(),t(vb[s]),t(v[s]),z.sum()/s.sum()))
                if m in('NQ','ES') and L==5 and nom=='mismo tramo': H.append((m,e,*[round(float(g[z[:,j],j].mean()),3) for j in range(7)]))
D=pd.DataFrame(O,columns='m L que epoca bruto neto t_b t_n ops'.split()); print(D.groupby(['L','que','epoca']).agg(bruto=('bruto','mean'),pos=('bruto',lambda x:(x>0).sum()),paga=('neto',lambda x:(x>0).sum())).round(4).to_string())
print(D[(D.L==5)&(D.que=='mismo tramo')].pivot(index='m',columns='epoca',values=['bruto','neto','t_b','t_n','ops']).round(3).reindex(MERCADOS).to_string()); print('por tramo desde 18:00',*H,sep='\n')
