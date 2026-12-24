"""ORB, iteracion 1: apertura, contexto, stop, salida, entrada con limite y costo de mini. NQ y los otros."""
from base3 import *; from medir import orbS
def ctxn(z,lado):   # 0-3: ayer ida y vuelta, VIX sin salto, noche a favor
    return (np.nan_to_num(pc(z.toq))>.5).astype(int)[:,None]+(np.nan_to_num(pc(z.dvix),nan=1)<.6).astype(int)[:,None]+(lado*C(z.noche)>.1)
def sen(m,n,cmin=0,cmax=3,ult=66,rv=0,ancho=None):
    z=PN(m); S=orbS(m,n)[0].astype(float); q=ctxn(z,S); S=np.where((q>=cmin)&(q<=cmax),S,0); S[:,ult:]=0
    if rv: S=np.where(z.rv>rv,S,0)
    if ancho: r=pc((z.H[:,n-1]-z.L[:,n-1])/z.at); S=np.where(C((r>ancho[0])&(r<=ancho[1])),S,0)
    return S
def corre(mk,ns=(3,12),rot=0,st=.4,tg=99.,hz=9999,tr=99.,salvw=False,**k):
    L=[]
    for m in mk:
        z=PN(m)
        for n in ns:
            XS=None
            if salvw: b=z.c<z.vw; q=z.c>z.vw; f=lambda b:b&np.c_[np.zeros(len(b),bool),b[:,:-1]]; XS=np.where(f(b),-1,np.where(f(q),1,0))
            o=ops(m,sen(m,n,**k),st=st,tg=tg,hz=hz,tr=tr,XS=XS,rot=rot)
            if len(o): L.append(o)
    return pd.concat(L,ignore_index=True)
if __name__=='__main__':
    N=['NQ']; V={'15+60 sin ctx':(N,{}),'15+60 ctx2':(N,dict(cmin=2)),'5 ctx2':(N,dict(cmin=2,ns=(1,))),'15 ctx2':(N,dict(cmin=2,ns=(3,))),'30 ctx2':(N,dict(cmin=2,ns=(6,))),'60 ctx2':(N,dict(cmin=2,ns=(12,))),'120 ctx2':(N,dict(cmin=2,ns=(24,))),
     'ctx2 stop .25':(N,dict(cmin=2,st=.25)),'ctx2 stop .7':(N,dict(cmin=2,st=.7)),'ctx2 sin stop':(N,dict(cmin=2,st=9.)),'ctx2 sale vwap':(N,dict(cmin=2,salvw=True)),'ctx2 sale vwap st.7':(N,dict(cmin=2,salvw=True,st=.7)),'ctx2 arrastre .4':(N,dict(cmin=2,tr=.4)),'ctx2 2h':(N,dict(cmin=2,hz=120)),'ctx2 objetivo .7':(N,dict(cmin=2,tg=.7)),
     'ctx2 hasta 12:30':(N,dict(cmin=2,ult=36)),'ctx2 vol>1':(N,dict(cmin=2,rv=1.)),'ctx2 rango chico':(N,dict(cmin=2,ancho=(0,.5))),'ctx2 rango grande':(N,dict(cmin=2,ancho=(.5,1))),
     'ctx2 4 indices':(IDX,dict(cmin=2)),'ctx0-1 4 indices':(IDX,dict(cmax=1)),'ctx2 Europa':(EU,dict(cmin=2)),'ctx0-1 Europa':(EU,dict(cmax=1)),'ctx2 CL GC HG SI':(['CL','GC','HG','SI'],dict(cmin=2)),'sin ctx CL GC':(['CL','GC'],{})}
    R={}
    for k,(mk,q) in V.items(): R[k]=fila(corre(mk,**q),[corre(mk,rot=r,**q) for r in ROT[:4]])
    o=corre(N,cmin=2); R['ctx2 con mini NQ']=fila(o,mini=True); tabla(R)
