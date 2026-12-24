import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from rbase import *
from filtros import trato
no=matriz(lambda x:(x.o-x.ap)/x.atr); di=matriz(lambda x:(x.c-x.o)/x.atr); vm=vx/mov(vx,10); PAN=vm>=1.1; rg=np.random.default_rng(5); J=i_(IND)
def ev(E,tope=5,sal=.5,ms=IND): return np.array([trato(X[m],E[MS.index(m)],tope,sal)[0] for m in ms])
S=lambda g:sh(np.nansum(g,0))
def res(n,g):
    m=mes(np.nansum(g,0)); a=np.isfinite(g); q=lambda z:z.mean()/z.std(ddof=1)*12**.5; z=m.copy(); z[np.argsort(z)[-3:]]=0; print(f'{n:40s} ops/mes {a.sum()/len(U):5.1f} dias/mes {a.any(0).sum()/len(U):4.1f} neto {np.nanmean(g):+.3f} ta {t(m[ET]):5.1f} ex {t(m[~ET]):5.1f} Sh {q(m):5.2f} 18+ {q(m[R18]):5.2f} 22+ {q(m[U>=202200]):5.2f} s/3 {q(z):5.2f}',flush=True); return m
A=(IB<.3)&PAN; mA=res('IBS<.3 con miedo, sale IBS>.5',ev(A)); 
for a in(1.,1.05,1.15,1.2): res(f'  miedo {a}',ev((IB<.3)&(vm>=a)))
for tp,sa in((1,.5),(2,.5),(3,.5),(10,.5),(5,.7),(5,.9),(10,.8)): res(f'  tope {tp} salida {sa}',ev(A,tp,sa))
B0=lambda c,e:(no>c)&(di<-e)
mB=res('noche>.3 dia<-.3, 2 ses',ev(B0(.3,.3),2,9)); 
for c in(.2,.3,.4,.5):
    for e in(.2,.3,.4,.5): 
        if c!=e: res(f'  noche>{c} dia<-{e}',ev(B0(c,e),2,9))
for tp,sa in((1,9),(3,9),(5,.5),(5,.7)): res(f'  noche/dia tope {tp} salida {sa}',ev(B0(.3,.3),tp,sa))
res('noche/dia sin miedo',ev(B0(.3,.3)&~PAN,2,9)); res('noche/dia con miedo',ev(B0(.3,.3)&PAN,2,9)); res('misma caida, noche no subio',ev((no<=.3)&(di<-.3),2,9)); res('misma caida, noche bajo',ev((no<-.3)&(di<-.3),2,9))
print('corr mensual A-B',np.corrcoef(mA,mB)[0,1].round(2)); 
a=S(ev(A)); b=S(ev(B0(.3,.3),2,9)); pa=[];pb=[]
for _ in range(120):
    k=int(rg.integers(60,N-60)); pa.append(S(ev((IB<.3)&np.roll(PAN,k)))); pb.append(S(ev((di<-.3)&np.roll(no>.3,k,1),2,9)))
print('filtro corrido miedo: real',round(a,2),'media',np.mean(pa).round(2),'p',np.mean(np.array(pa)>=a),'| noche: real',round(b,2),'media',np.mean(pb).round(2),'p',np.mean(np.array(pb)>=b))
for nm,ms in(('EU',EU),('ASIA',AS)): res('A '+nm,ev(A,ms=ms)); res('B '+nm,ev(B0(.3,.3),2,9,ms))
