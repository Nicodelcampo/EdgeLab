"""Canastas en FTMO dos pasos (5 % diario, 10+5) y en la variante de paises (3 % diario, 10+6). Usa edgelab.propfirm.cuenta; aca solo se arma la serie."""
import io,contextlib,sys
with contextlib.redirect_stdout(io.StringIO()): from rbase import *
from edgelab.propfirm import cuenta as Q_
no=matriz(lambda x:(x.o-x.ap)/x.atr); di=matriz(lambda x:(x.c-x.o)/x.atr); vm=vx/mov(vx,10); PAN=vm>=1.1; F4=['ES','NQ','YM','RTY']; ult=lambda m:X[m].px[np.isfinite(X[m].px)&(FE<20260930)][-1]
SPR=dict(ES=1.32,NQ=1.75,YM=1.1,RTY=2.01,D_DEUIDXEUR=2.0); SW=dict(ES=1.52,NQ=7.0271,YM=12.6811,RTY=.5871,D_DEUIDXEUR=5.1283); SWF={m:SW[m]/ult(m) for m in SW}; print('swap por noche en pb',{m:round(v*1e4,2) for m,v in SWF.items()})
CAL=np.r_[np.diff(DIA.to_numpy()).astype('timedelta64[D]').astype(int),1]
def pata(E,ms,tope,sal):
    """neto diario marcado y minimo del dia, en ATR de la entrada, promedio de los mercados"""
    G=np.zeros(N); L=np.zeros(N)
    for m in ms:
        x=X[m]; e=E[MS.index(m)]; s=np.flatnonzero(x.ok); acu=np.cumsum(x.e.salto.fillna(0).to_numpy()); lo=np.where(x.e.salto.fillna(0)==0,x.e.lo.to_numpy(float)-acu,x.ld); p=-1
        for a,d in enumerate(s[:-1]):
            if a<=p or not e[d] or not np.isfinite(x.atr[d]) or not DES[d]: continue
            q=s[a+1:a+1+tope]; q=q[DES[q]]
            if not len(q): continue
            z=np.flatnonzero(x.ibs[q]>sal); f=z[0] if len(z) else len(q)-1; ant=x.ap[q[0]]; k=SPR[m]*1e-4*x.px[d]/x.atr[d]
            for i in range(f+1):
                y=q[i]; g=(x.c[y]-ant)/x.atr[d]; l=(min(lo[y],x.c[y],ant)-ant)/x.atr[d]; c=k if i==0 else SWF[m]*x.px[y]/x.atr[d]*CAL[q[i-1]:y].sum(); G[y]+=(g-c)/len(ms); L[y]+=(l-c)/len(ms); ant=x.c[y]
            p=a+1+f
    return G,L
nd=(no>.3)&(di<-.3); I5=i_(IND); can=(np.nanmean(no[I5],0)>.2)&(np.nanmean(di[I5],0)<-.2); mi=(IB<.3)&PAN; ALL=lambda v:np.broadcast_to(v,C.shape); DEU=['D_DEUIDXEUR']
P_={'IBSm':pata(mi,F4,5,.5),'ND':pata(nd,F4,3,9),'ND_DAX':pata(ALL(can),DEU,2,9),'IBSm_1s':pata(mi,F4,1,9),'ND_1s':pata(nd,F4,1,9),'ND_DAX_1s':pata(ALL(can),DEU,1,9),'IBS20':pata(IB<.2,F4,5,.5),'IBS20_1s':pata(IB<.2,F4,1,9)}
p=pd.read_pickle('E:/EdgeLab-turnos/flujo_20261222/equipo/patas.pkl'); xq=X['NQ']
for r in'TRZ':
    q=p[p.regla=='FS_'+r]; y=q.groupby('ses')[['g','c']].sum().reindex(FE).fillna(0); g=(y.g-y.c*np.maximum(1,1.75e-4*np.nan_to_num(xq.px)/1.13)).to_numpy(); T=pd.read_pickle(f'E:/EdgeLab-turnos/modulos/{r}.pkl'); T=T[T.fecha.astype(int)<20261001]; pt=(T.pnl_usd/T.pnl_pts).abs().replace(np.inf,np.nan).fillna(T.qty*2); mae=(T.mae_usd.abs()/pt).groupby(T.fecha.astype(int)).sum().reindex(FE).fillna(0).to_numpy()/np.nan_to_num(xq.atr,nan=1e9); P_['FS_'+r]=(g,np.where(g!=0,np.minimum(g,-mae),0))
o=pd.read_csv('E:/EdgeLab-sistema/docs/research/orb_contexto_nq_rep_20261223/OPS.csv.gz'); o=o[(o.bloque=='DESC')&(o.clase=='EVENTO')].copy(); px=pd.Series(xq.px,FE).reindex(o.fecha).to_numpy(); o['R']-=o.costo*(np.maximum(1,1.75e-4*px/1.13)-1)+.0708; h=o.groupby('fecha').R.sum().reindex(FE).fillna(0).to_numpy(); P_['ORB']=(h,np.where(h!=0,np.minimum(h,-1.),0))
k=DES&(FE>=20180101); D={n:(a[k],b[k]) for n,(a,b) in P_.items()}; me=FE[k]//100
for n,(a,b) in D.items(): m=pd.Series(a).groupby(me).sum(); print(f'{n:10s} dias/mes {(a!=0).sum()/len(m):4.1f} Sh {m.mean()/m.std()*12**.5:5.2f} peor dia {b.min():.2f}')
W=dict(swing_US=['IBSm','ND'],swing_US_DAX=['IBSm','ND','ND_DAX'],swing_sin_swap=['IBSm_1s','ND_1s','ND_DAX_1s'],IBS20_solo=['IBS20'],TRZ=['FS_T','FS_R','FS_Z'],TRZ_ORB=['FS_T','FS_R','FS_Z','ORB'],todo=['FS_T','FS_R','FS_Z','ORB','IBSm','ND','ND_DAX'],todo_sin_swap=['FS_T','FS_R','FS_Z','ORB','IBSm_1s','ND_1s','ND_DAX_1s'])
B=Q_.planes(); B5=B['FTMO_DOS_PASOS']; B3=dict(B5,objetivos=[.1,.06],dia=.03); B={'5%/10+5':B5,'3%/10+6':B3}; R=[]
def fases(p_,l,b):
    a=dict(b,retiro_cada_dias=1,retiro_min=0.,devuelve=False); return a
for n,c in W.items():
    if len(sys.argv)>1 and n not in sys.argv[1:]: continue
    w={z:1/D[z][0].std() for z in c}; g=sum(D[z][0]*w[z] for z in c); l=sum(D[z][1]*w[z] for z in c); m=pd.Series(g).groupby(me).sum(); s=m.mean()/m.std()*12**.5; mu,sd=g.mean(),g.std()*252**.5; act=(g!=0).sum()/len(m)
    for bn,b in B.items():
        for fr,fn in((1.,'medida'),(.5,'mitad'),(0.,'cero')):
            for v in(.06,.08,.1,.12,.15,.2,.25):
                kk=v/sd; r=Q_.resumir(Q_.correr((g-(1-fr)*mu)*kk,np.minimum(l-(1-fr)*mu,0)*kk,b,caminos=2500,dias=504),252); R.append(dict(canasta=n,Sh=s,dias_mes=act,plan=bn,ventaja=fn,vol=v,peor_dia=l.min()*kk,**r))
T=pd.DataFrame(R); T.to_pickle('ftmo_'+('_'.join(sys.argv[1:2]) or 'todo')+'.pkl')
for (n,b),q in T.groupby(['canasta','plan'],sort=False):
    e=q[q.ventaja=='mitad'].sort_values('neto12').iloc[-1]; print(f'\n{n} Sh {e.Sh:.2f} dias/mes {e.dias_mes:.1f} | {b} | vol elegida con mitad {e.vol}'); print(q[q.vol.isin([.1,.15,.2,e.vol])][['ventaja','vol','peor_dia','p_retiro12','meses_primer_retiro','neto12','neto24','p_pos24','evals24','retiros24']].round(3).to_string(index=False))
