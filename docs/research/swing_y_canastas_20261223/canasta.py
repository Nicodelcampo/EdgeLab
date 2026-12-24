import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from rbase import *
from filtros import trato
no=matriz(lambda x:(x.o-x.ap)/x.atr); di=matriz(lambda x:(x.c-x.o)/x.atr); vm=vx/mov(vx,10); PAN=vm>=1.1; J=i_(IND)
ev=lambda E,tope=5,sal=.5,ms=IND,q=0: np.nansum(np.array([trato(X[m],E[MS.index(m)],tope,sal)[q] for m in ms]),0)/len(ms)   # se anota en el dia de entrada; suma del dia
p=pd.read_pickle('E:/EdgeLab-turnos/flujo_20261222/equipo/patas.pkl'); Y=p.groupby(['ses','regla','m']).y.sum().groupby(['ses','regla']).mean().unstack().reindex(FE).fillna(0)
L={r:Y[r].to_numpy() for r in('IBS10_noche_y_dia','IBS20_noche_y_dia','BONOS_FIN_DE_MES','FIN_DE_MES_FX_ida','FIN_DE_MES_FX_vuelta','PRE_FOMC','COMPRESION_VIX_noche','PRIMA_NASDAQ','VIX9D_NORMALIZA','CREDITO','DIA1_MES','INVENTARIO_GAS','FS_T','FS_R','FS_Z')}
L['IBS_swing']=ev(IB<.2); L['IBS_miedo']=ev((IB<.3)&PAN); L['NOCHE_DIA']=ev((no>.3)&(di<-.3),5,.7); L['NOCHE_DIA_1s']=ev((no>.3)&(di<-.3),1,9); L['IBS_miedo_1s']=ev((IB<.3)&PAN,1,9)
R20=matriz(lambda x:(x.c-prev(x.c,20))/x.atr); I=i_(FXD); B=R20[I]-np.nanmean(R20[I],0); Z=np.zeros((len(MS),N)); Z[I]=np.nan_to_num(-np.clip(B/3,-1,1)); L['FX_rezagados']=pnl(pos(Z,10))[0].sum(0)/len(I)
o=pd.read_csv('E:/EdgeLab-sistema/docs/research/orb_contexto_nq_rep_20261223/OPS.csv.gz'); o=o[(o.bloque=='DESC')&(o.clase=='EVENTO')]
h=o.groupby('fecha').R.sum().reindex(FE).fillna(0).to_numpy(); L['ORB_ctx']=np.where(h!=0,h-(.1274-.0566)*o.groupby('fecha').R.size().reindex(FE).fillna(0).to_numpy(),0)   # descontado al efecto que quedo en REP
D=pd.DataFrame(L,index=FE)[DES]; D.to_pickle('patas_swing.pkl'); a=D.index//10000
q=lambda z,k=252:z.mean()/z.std()*k**.5 if z.std()>0 else 0
def wf(cols,enc=0):
    out=[]
    for y in range(2012,2027):
        H=D.loc[a<y,cols]; act=H.columns[(H!=0).sum()>=15]; sd=H[act].std(); w=1/sd
        if enc: ms=(H[act].mean()/sd); se=(1/(H[act]!=0).sum()**.5)*0+1/len(H)**.5; b=(ms/se**2+ms.clip(lower=0).mean()/ (.03**2))/(1/se**2+1/.03**2); w=b.clip(lower=0)/sd
        z=(D.loc[a==y,act]*w).sum(axis=1); base=(H[act]*w).sum(axis=1); out.append(z/base.std())
    return pd.concat(out)
def fila(n,z):
    m=z.groupby(z.index//100).sum(); c=z.cumsum(); y=z.index//10000; s3=m.copy(); s3.loc[m.nlargest(3).index]=0; print(f'{n:46s} Sh {q(m,12):5.2f} s/3 {q(s3,12):5.2f} 18+ {q(m[m.index>=201800],12):5.2f} 22+ {q(m[m.index>=202200],12):5.2f} meses+ {(m>0).mean():.2f} caida {(c-c.cummax()).min():6.1f} sd dias/mes {(z!=0).sum()/len(m):4.1f}'); return m
print('## patas sueltas'); [fila(c,D[c]/D[c].std()) for c in D]
print('corr mensual'); M_=D.groupby(D.index//100).sum(); print(M_.corr().loc[['IBS_miedo','NOCHE_DIA','FX_rezagados','ORB_ctx']].round(2).to_string())
cal=['BONOS_FIN_DE_MES','FIN_DE_MES_FX_ida','FIN_DE_MES_FX_vuelta','PRE_FOMC','COMPRESION_VIX_noche','PRIMA_NASDAQ','VIX9D_NORMALIZA','CREDITO','INVENTARIO_GAS']
C=dict(ANTES=['IBS_swing']+cal,con_miedo=['IBS_miedo']+cal,mas_noche=['IBS_swing','NOCHE_DIA']+cal,DESPUES=['IBS_miedo','NOCHE_DIA']+cal,DESPUES_FX=['IBS_miedo','NOCHE_DIA','FX_rezagados']+cal,solo_dos=['IBS_miedo','NOCHE_DIA'],TRZ=['FS_T','FS_R','FS_Z'],TRZ_ORB=['FS_T','FS_R','FS_Z','ORB_ctx'],ORB_dos_1s=['ORB_ctx','IBS_miedo_1s','NOCHE_DIA_1s'],TRZ_ORB_dos_1s=['FS_T','FS_R','FS_Z','ORB_ctx','IBS_miedo_1s','NOCHE_DIA_1s'])
print('## canastas, peso por riesgo del pasado, 2012+'); W={}
for k,c in C.items(): W[k]=wf(c); fila(k,W[k])
for k in('ANTES','DESPUES','TRZ_ORB_dos_1s'): fila(k+' contraida',wf(C[k],1))
z=W['DESPUES']; v=z.rolling(40,min_periods=20).std().shift(1).fillna(1).clip(lower=.4); fila('DESPUES vol objetivo',z/v); c=z.cumsum(); dd=(c-c.cummax()).shift(1).fillna(0); fila('DESPUES freno mitad en caida>4sd',z*np.where(dd<-4,.5,1)); fila('DESPUES doble en caida>4sd',z*np.where(dd<-4,2,1))
d=(W['DESPUES']-W['ANTES']); m=d.groupby(d.index//100).sum(); print('DESPUES-ANTES t mensual',round(t(m.to_numpy()),2)); pd.to_pickle(W,'canastas.pkl')
