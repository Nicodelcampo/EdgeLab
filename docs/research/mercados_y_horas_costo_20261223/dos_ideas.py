"""Dos ideas con mecanismo, DESC, netas con costo del repo. A: ORB con contexto congelado en mercados que no son indices. B: misma hora de dias anteriores."""
import sys,numpy as np,pandas as pd; sys.path.insert(0,'E:/EdgeLab-sistema'); from edgelab.forja import conjunto as c; from edgelab.forja.panel import jugar,senales; from edgelab.forja.datos import CLASE; from edgelab.costos import friccion_rt_puntos as fr
z=c.Mesa('E:/EdgeLab-fabrica/data/m1nt8','E:/EdgeLab-turnos/forja/velas'); t=lambda v:v.mean()/(v.std(ddof=1)+1e-12)*len(v)**.5; pc=lambda x:pd.Series(x).rolling(250,min_periods=60).rank(pct=True).to_numpy()
def mes(ym,v,U): r=np.zeros(len(U)); np.add.at(r,np.searchsorted(U,ym),v); return r
print('A. ORB 15 y 60 min, 2 de 3 contextos'); Q=[dict(fam='orb',p=dict(n=n,a=0.),lado=1,st=.4,hz=99,sale='vwap',maxn=1,desde=0,hasta=66) for n in (3,12)]
from edgelab.forja.datos import vix; vx=vix('E:/EdgeLab-fabrica/data/m1nt8'); T={}
for m,x in z.Z.items():
    P=x.P; B=P.B; us=B.parte>0; F=dict(zip(__import__('edgelab.forja.panel',fromlist=['FACTORES']).FACTORES,P.F)); j=np.searchsorted(vx[0],B.ses,side='left')-1; dv=np.r_[np.nan,np.diff(np.log(vx[1][0]))]; calma=np.nan_to_num(pc(dv[np.maximum(j,0)]),nan=1)<.6; ay=np.nan_to_num(pc(F['toques_ayer'][:,0]))>.5; no=np.nan_to_num(F['noche'][:,0]); cost=fr(m,'base')
    R=[jugar(P,q,us,senales(P,q),x.fuente(0)) for q in Q]; d=np.concatenate([r[0] for r in R]); s=np.concatenate([r[2] for r in R]); g=np.concatenate([r[3] for r in R]); ci=cost/B.atr[d]; ym=B.ses[d]//100; U=np.unique(B.ses[us]//100); D=np.flatnonzero(us)
    def con(giro): e=np.arange(len(us)); e[D]=np.roll(D,giro); e=e[d]; return ay[e].astype(int)+calma[e]+(s*no[e]>.1)>=2
    for nom,v in (('2008-17',ym<201800),('2018+',ym>=201800)):
        k=con(0)&v; q=~con(0)&v; u=U[(U<201800)==(nom=='2008-17')]; f=[g[con(r)&v].mean() for r in range(40,40+37*40,37)]; T.setdefault((CLASE[m]=='IDX',nom),[]).append((g[k].mean()-np.mean(f),g[k].mean()-ci[k].mean()))
        print(f'{m:4s}{nom:8s} con {k.sum():5d} bruto {g[k].mean():+.4f} neto {(g-ci)[k].mean():+.4f} t {t(mes(ym[k],(g-ci)[k],u)):+.1f} | sin {g[q].mean():+.4f} | otras fechas {np.mean(f):+.4f} p {np.mean(np.array(f)>=g[k].mean()):.2f}')
for k,v in T.items(): v=np.array(v); print('indices' if k[0] else 'otros',k[1],'exceso sobre otras fechas',v[:,0].mean().round(4),'mercados con exceso>0',(v[:,0]>0).sum(),'de',len(v),'| neto',v[:,1].mean().round(4))
print('B. misma hora de dias anteriores (ATR por operacion; todos los tramos; se opera el signo)'); Y=np.unique(np.concatenate([b.ses[b.parte>0]//100 for b in z.B.values()])); O=[]
for an in (6,12,36):
    ini=np.arange(0,276-an+1,an)
    for L in (1,5,20,60,250):
        M=np.zeros((2,len(Y),16)); G=np.zeros((2,16)); N=np.zeros(16); C=np.zeros(16); W=np.zeros((2,16))
        for a,(m,b) in enumerate(z.B.items()):
            p=np.c_[b.ap,b.P]; r=(p[:,ini+an]-p[:,ini])/b.atr[:,None]; r[~np.isfinite(r)]=0; r[np.isnan(b.atr)]=0; pr=pd.DataFrame(r).rolling(L).mean().shift(1).fillna(0).to_numpy(); us=b.parte>0; ym=b.ses[us]//100; N[a]=us.sum()*len(ini); C[a]=np.median(fr(m,'base')/b.atr[us])
            for f in (0,1):
                h=pr if f==0 else np.stack([np.roll(pr,k,1) for k in range(1,len(ini))]).mean(0) if L>9999 else np.roll(pr,len(ini)//3,1); y=(np.sign(h)*r)[us]; M[f,:,a]=mes(ym,y.sum(1),Y)/len(ini); G[f,a]=y.mean(); w=np.abs(h)>=np.nanquantile(np.abs(h[us]),.9); W[f,a]=(np.sign(h)*r)[us][w[us]].mean()
        O.append((an*5,L,G[0].mean(),t(M[0].mean(1)),G[1].mean(),t(M[1].mean(1)),W[0].mean(),W[1].mean(),C.mean(),(G[0]>0).sum(),(W[0]>C).sum()))
print(pd.DataFrame(O,columns='min dias bruto t control t_control decil_fuerte control_decil costo merc_pos decil_paga'.split()).round(4).to_string(index=False))
