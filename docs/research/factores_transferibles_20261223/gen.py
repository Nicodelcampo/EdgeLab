"""Generador: disparos base x salida, en indices y materias. Guarda operaciones con todos los factores en la entrada."""
import sys; from factores import *; from medir import orbS
MK=IDX+['CL','GC','HG','SI']; C=lambda v:np.asarray(v)[:,None]
def prim(S,a=0,b=66): S=np.nan_to_num(S).copy(); S[:,:a]=0; S[:,b:]=0; return S
def prime(S): S=np.nan_to_num(S); return np.where(np.cumsum(S!=0,1)==1,S,0)
def cruza(x,u): return flanco(np.where(x>u,1,np.where(x<-u,-1,0)))
def disparos(i):
    z=PN(i); D={}
    for n in(1,3,6,12,24): D[f'orb{n*5}']=orbS(i,n)[0]
    for n in(3,6,12):
        S,H,L=orbS(i,n); d=pd.DataFrame(np.where(S!=0,S,np.nan)).ffill(axis=1).shift(1,axis=1).fillna(0).to_numpy(); a=.04*C(z.at); D[f'orb{n*5}_retest']=np.where((d>0)&(z.l<=H+a)&(z.c>H)&(z.c>z.o),1,np.where((d<0)&(z.h>=L-a)&(z.c<L)&(z.c<z.o),-1,0)); D[f'orb{n*5}_doble']=np.where((d>0)&(z.c<L),-1,np.where((d<0)&(z.c>H),1,0))
    for u in(.5,1.,1.5): D[f'ext{u}']=cruza(z.osc,u)
    for u in(1.,1.5,2.5): D[f'banda{u}']=cruza(z.ru,u)
    for u in(0.,.1,.25): D[f'vwap{u}']=cruza(z.dvw,u) if u else flanco(np.sign(z.dvw))
    D['ema']=flanco(np.sign(z.c-z.e21)); D['noche_ext']=prime(np.where(z.c>C(z.hn),1,np.where(z.c<C(z.ln),-1,0))); D['ayer_ext']=prime(np.where(z.c>C(z.ph),1,np.where(z.c<C(z.pl),-1,0))); D['cierre_ayer']=flanco(np.sign(z.c-C(z.pc)))
    for n in(6,12,24): h=pd.DataFrame(z.h).T.rolling(n).max().shift(1).T.to_numpy(); l=pd.DataFrame(z.l).T.rolling(n).min().shift(1).T.to_numpy(); D[f'canal{n*5}']=np.where(z.c>h,1,np.where(z.c<l,-1,0))
    for k in(0,2,5,11,23,35,47,59): S=np.zeros_like(z.c); S[:,k]=np.sign(z.mv[:,k]); D[f'hora{k:02d}']=S
    e=np.maximum.accumulate(np.abs(z.ru),1)>1.3; s=np.sign(z.mv); a=.05*C(z.at); D['pull_vwap']=np.where(e&(s>0)&(z.l<=z.vw+a)&(z.c>z.vw)&(z.c>z.o),1,np.where(e&(s<0)&(z.h>=z.vw-a)&(z.c<z.vw)&(z.c<z.o),-1,0)); D['pull_ema']=np.where(e&(s>0)&(z.l<=z.e21+a)&(z.c>z.e21)&(z.c>z.o),1,np.where(e&(s<0)&(z.h>=z.e21-a)&(z.c<z.e21)&(z.c<z.o),-1,0))
    r5=(z.c-z.o)/C(z.at); vz=np.abs(r5)/pd.DataFrame(np.abs(r5)).shift(1).rolling(20,min_periods=10).mean().to_numpy(); D['vela_grande']=np.where(vz>3,np.sign(r5),0); vv=z.v/pd.DataFrame(z.v).shift(1).rolling(20,min_periods=10).mean().to_numpy(); D['vela_volumen']=np.where((vv>2.5)&(vz>1.5),np.sign(r5),0)
    if i in IDX:
        ac=acuerdo(i); D['acuerdo4']=flanco(np.where(np.abs(ac)>=4,np.sign(ac),0)); o=otro(i,'NQ' if i!='NQ' else 'ES','osc'); D['ext_del_lider']=cruza(o,1.)
        b=sum(np.nan_to_num(otro(i,j,'ru')) for j in IDX if j!=i)/3; D['ruido_de_otros']=cruza(b,1.3)
    return D
SAL={'cierre':dict(st=.4),'1h':dict(st=.3,hz=60,maxn=3)}
def filas_(i):
    z=PN(i); L=[]
    for n,S in disparos(i).items():
        for s,q in SAL.items(): o=ops(i,prim(S),**q); o['regla']=f'{n}|{s}'; L.append(o)
    d=pd.concat([o for o in L if len(o)],ignore_index=True); d['ent']=d.e; F=fac(d,i); Q={r:fac(d.assign(ses=z.X.ses[np.clip(d.d.to_numpy(int)-r,0,None)]),i) for r in(47,151,307)}
    return pd.concat([d[['regla','m','ses','g','c','lado','e','s','mfe','mae','ex']],F],axis=1),{r:q.astype('float32') for r,q in Q.items()}
if __name__=='__main__':
    p=int(sys.argv[1]); 
    for i in MK[p::2]: d,Q=filas_(i); d.to_pickle(f'{AQ}/gen_{i}.pkl'); pd.to_pickle(Q,f'{AQ}/genp_{i}.pkl'); print(i,len(d),d.regla.nunique(),flush=True)
