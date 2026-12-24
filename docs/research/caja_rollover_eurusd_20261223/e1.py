"""Etapa 1: despues de aceptar un lado de la caja, sigue? Contra cajas iguales en las otras 23 horas. Bruto, precio medio, en ATR diario."""
from datos import *; import numba as nb
@nb.njit(cache=True)
def acepta(A,t0,atr,L,lim,tipo,x,k):
    """Devuelve minuto (indice absoluto) en que se acepta y lado; -1 si no. Todo con datos hasta ese cierre."""
    n=len(t0); T=np.full(n,-1,np.int64); S=np.zeros(n,np.int64); H=np.zeros(n); W=np.zeros(n)
    for i in range(n):
        a=t0[i]; e=a+L; h=-1e9; l=1e9; vb=0.
        for j in range(a,e): h=max(h,A[j,1]); l=min(l,A[j,2]); vb+=A[j,5]
        H[i]=h; W[i]=l; R=max(h-l,.03*atr[i]); ru=0; rd=0; vu=0.; vd=0.; nu=0; nd=0; pv=0.; vv=0.
        for j in range(e,e+lim):
            c=A[j,3]; up=c>h; dn=c<l
            if tipo==0:
                if c>h+x*R: T[i]=j;S[i]=1;break
                if c<l-x*R: T[i]=j;S[i]=-1;break
            elif tipo==1:
                ru=ru+1 if c>h+x*R else 0; rd=rd+1 if c<l-x*R else 0
                if ru>=k: T[i]=j;S[i]=1;break
                if rd>=k: T[i]=j;S[i]=-1;break
            elif tipo==2:
                if up: vu+=A[j,5]
                if dn: vd+=A[j,5]
                if vu>=x*vb and vu>2*vd and up: T[i]=j;S[i]=1;break
                if vd>=x*vb and vd>2*vu and dn: T[i]=j;S[i]=-1;break
            elif tipo==3:
                nu+=up; nd+=dn
                if j-e+1==k:
                    if nu>=x*k: T[i]=j;S[i]=1
                    elif nd>=x*k: T[i]=j;S[i]=-1
                    break
            elif tipo==4:      # volumen por lado en la hora de control
                if up: vu+=A[j,5]
                if dn: vd+=A[j,5]
                vv+=A[j,5]
                if j-e+1==k:
                    if vu>=x*vv: T[i]=j;S[i]=1
                    elif vd>=x*vv: T[i]=j;S[i]=-1
                    break
            elif tipo==5:      # sin caja: solo hacia donde se movio desde el cierre de la caja
                if j-e+1==k:
                    m=c-A[e-1,3]
                    if m>x*atr[i]: T[i]=j;S[i]=1
                    elif m<-x*atr[i]: T[i]=j;S[i]=-1
                    break
            elif tipo==6:      # distancia en ATR
                if c>h+x*atr[i]: T[i]=j;S[i]=1;break
                if c<l-x*atr[i]: T[i]=j;S[i]=-1;break
    return T,S,H,W
DEF={'cierre afuera':(0,0.,0),**{f'dist {x} caja':(0,x,0) for x in(.25,.5,1.)},**{f'dist {x} ATR':(6,x,0) for x in(.05,.1,.2)},**{f'{k} min seguidos':(1,0.,k) for k in(5,15,30,60,120)},'15 min a .25 caja':(1,.25,15),'30 min a .25 caja':(1,.25,30),'60 min a .25 caja':(1,.25,60),
 **{f'vol afuera {x} caja':(2,x,0) for x in(.5,1.,2.,4.)},**{f'{int(x*100)}% tiempo a {k//60}h':(3,x,k) for k in(60,120,180,300) for x in(.5,.8)},**{f'{int(x*100)}% vol a {k//60}h':(4,x,k) for k in(120,300) for x in(.5,.8)},**{f'sin caja {k//60}h':(5,.03,k) for k in(60,180,300)}}
HZ=(60,180,360,720)
def mide(z,t0,kk,d,L=60,lim=360):
    T,S,_,_=acepta(z.A,t0,z.atr[kk],L,lim,*DEF[d]); q=T>=0; return q,T,S
def tt(x): return x.mean()/x.std()*len(x)**.5 if len(x)>10 else np.nan
if __name__=='__main__':
    z=Par(sys.argv[1]); C=z.C; res=[]
    H={f'NY{(17+h)%24:02d}':z.cajas(h*60,vida=1140) for h in range(24)}; H['UTC22']=z.cajas(1320,reloj='UTC',vida=1140)
    for n,(t0,kk) in H.items():
        if len(t0)<300: print(n,'pocas',len(t0)); continue
        ex=z.parte[kk]==2
        for d in DEF:
            q,T,S=mide(z,t0,kk,d); a=z.atr[kk][q]; T,S=T[q],S[q]
            for hz in HZ: g=S*(C[T+hz]-C[T])/a; res.append((n,d,hz,q.mean(),g.mean(),tt(g),g[~ex[q]].mean(),g[ex[q]].mean()))
    R=pd.DataFrame(res,columns='caja d hz frac m t taller examen'.split()); R.to_pickle(f'e1_{sys.argv[1]}.pkl')
