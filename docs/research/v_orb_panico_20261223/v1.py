"""V: ruptura larga de la banda de ruido por encima del VWAP, salida tras dos cierres bajo el VWAP. Iteracion 1."""
from base3 import *
def senal(z,mult=.4,larga=True,corta=False,hora_mala=True,primera=3,ultima=66):
    a=rth(z).shift(1).rolling(252,min_periods=120).mean().to_numpy(); up=C(z.op+mult*a); dn=C(z.op-mult*a); v=z.vw if np.nansum(z.v)>0 else np.cumsum((z.h+z.l+z.c)/3,1)/np.arange(1,NB+1)
    L=(z.c>up)&(z.c>v); K=(z.c<dn)&(z.c<v); S=np.where(L&larga,1,np.where(K&corta,-1,0)); S[:,:primera-1]=0; S[:,ultima:]=0
    if hora_mala: S[:,5:17]=0
    b=z.c<v; b2=b&np.c_[np.zeros(len(b),bool),b[:,:-1]]; q=z.c>v; q2=q&np.c_[np.zeros(len(q),bool),q[:,:-1]]; XS=np.where(b2,-1,np.where(q2,1,0)); return S,XS
def corre(mk,ctx=None,rot=0,st=.7,tg=99.,maxn=3,**k):
    L=[]
    for m in mk:
        z=PN(m); S,XS=senal(z,**k)
        if ctx is not None: S=np.where(C(ctx(z)),S,0)
        o=ops(m,S,st=st,tg=tg,XS=XS,maxn=maxn,rot=rot); 
        if len(o): L.append(o)
    return pd.concat(L,ignore_index=True) if L else pd.DataFrame(columns='m d ses g c e s lado mfe mae k ex'.split())
toq=lambda u:(lambda z:pc(z.toq)>u); toqb=lambda u:(lambda z:pc(z.toq)<=u)
if __name__=='__main__':
    P=IDX; V={
     'V base NQ':(['NQ'],{}),'V toques>.5 NQ':(['NQ'],dict(ctx=toq(.5))),'V toques<=.5 NQ':(['NQ'],dict(ctx=toqb(.5))),'V toques>.33 NQ':(['NQ'],dict(ctx=toq(.33))),'V toques>.67 NQ':(['NQ'],dict(ctx=toq(.67))),
     'V base 4 indices':(P,{}),'V toques>.5 4 indices':(P,dict(ctx=toq(.5))),'V toques<=.5 4 indices':(P,dict(ctx=toqb(.5))),
     'corta toques>.5 4 ind':(P,dict(ctx=toq(.5),larga=False,corta=True)),'dos lados toques>.5 NQ':(['NQ'],dict(ctx=toq(.5),corta=True)),
     'V toques>.5 Europa':(EU,dict(ctx=toq(.5))),'V toques<=.5 Europa':(EU,dict(ctx=toqb(.5))),'V toques>.5 materias':(['CL','GC','HG','SI'],dict(ctx=toq(.5),corta=True)),
     'NQ banda .25':(['NQ'],dict(ctx=toq(.5),mult=.25)),'NQ banda .6':(['NQ'],dict(ctx=toq(.5),mult=.6)),'NQ sin hora mala':(['NQ'],dict(ctx=toq(.5),hora_mala=False)),'NQ stop .4':(['NQ'],dict(ctx=toq(.5),st=.4)),'NQ objetivo .7':(['NQ'],dict(ctx=toq(.5),tg=.7)),'NQ 1 entrada':(['NQ'],dict(ctx=toq(.5),maxn=1))}
    R={}
    for k,(mk,q) in V.items(): R[k]=fila(corre(mk,**q),[corre(mk,rot=r,**q) for r in ROT])
    tabla(R)
