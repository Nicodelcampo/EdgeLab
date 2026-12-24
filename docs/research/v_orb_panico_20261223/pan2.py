"""PANICO, iteracion 2: la intensidad del miedo (VIX sobre su media de 10) sale de 1993-2005; aca se mide en 2012-2026 DESC."""
from pan1 import *
VX=pd.Series(BB.dia(M('ES'),BB.VS.VIX/BB.VS.VIX.rolling(10).mean()),M('ES').ses); RX=pd.DataFrame({m:VX.reindex(D) for m in mk}); v=lambda s:VX.reindex(s).to_numpy()
STN=dict(e=U,x=F,st=1.5); base=ops(b,STN); R={}
def cc(cmin,lo,hi=9.): return ops(lambda c,f:c>=cmin,STN).pipe(lambda d:d[(v(d.ses)>lo)&(v(d.ses)<=hi)])
for c in(0,2,3): 
    for lo,hi in((0,1.),(1.,1.1),(1.1,1.2),(1.2,9)): R[f'caida>={c} VIX/media {lo}-{hi}']=fila(cc(c,lo,hi))
R['caida>=2 VIX>1.15']=fila(cc(2,1.15)); R['caida>=3 VIX>1.15']=fila(cc(3,1.15)); R['PANICO o VIX>1.2 con caida>=2']=fila(pd.concat([base,cc(2,1.2)]).drop_duplicates(['m','ses'])); R['PANICO y VIX>1.1']=fila(base[v(base.ses)>1.1]); R['PANICO y VIX<=1.1']=fila(base[v(base.ses)<=1.1])
E5=mk+['EMD']; X=M('EMD'); QC['EMD']=QC.ES; QM['EMD']=QM.ES; R['PANICO 5 indices']=fila(ops(b,STN,E5)); R['solo NQ']=fila(ops(b,STN,['NQ'])); R['solo ES']=fila(ops(b,STN,['ES']))
U2=ops(b,dict(e=U,x=t('0925'),st=1.)); R['solo noche (18:05 a 09:25)']=fila(U2); R['solo noche, caida4']=fila(ops(lambda c,f:(c>=4)&(f>=2),dict(e=U,x=t('0925'),st=1.)))
# tendencia larga y bajista
for n,k in(('tendencia larga sube',1),('tendencia larga baja',0)):
    L=[]
    for m in mk: X=M(m); s=pd.Series(X.prev(pd.Series(X.r).rolling(200).sum().to_numpy())>0,X.ses); q=base[base.m==m]; L.append(q[s.reindex(q.ses).to_numpy(bool)==bool(k)])
    R['PANICO, '+n]=fila(pd.concat(L))
pd.set_option('display.width',260); print(pd.DataFrame(R).T.round(3).to_string())
# dosis: tamanio segun razones y VIX; serie diaria
d=base.copy(); d['w']=np.clip(np.array([QC[m].get(s,0) for m,s in zip(d.m,d.ses)])-2,1,3)*np.where(v(d.ses)>1.2,1.5,1.); idx=D[ok.any(0)]; S={}
S['PANICO']=((d.g-d.c)).groupby(d.ses).sum().reindex(idx).fillna(0)/4; S['PANICO_dosis']=((d.g-d.c)*d.w).groupby(d.ses).sum().reindex(idx).fillna(0)/4; S=pd.DataFrame(S); S.to_pickle('E:/EdgeLab-turnos/flujo_20261222/tres/diario_panico.pkl'); sh=lambda a:a.mean()/a.std()*252**.5; print('Sharpe',S.apply(sh).round(2).to_dict(),'2018+',S.loc[20180101:].apply(sh).round(2).to_dict())
