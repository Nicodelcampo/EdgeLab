from motor2 import *
vx=V.vix_close.to_numpy(); rk=lambda x,n=250:pct(x,n); R=lambda x,k:(x.c-prev(x.c,k))/x.atr
def partes(x,n=250): return np.array([rk((x.hd-x.ld)/x.atr,n),rk(x.vol/mov(x.vol,20),n),rk(-(x.c-x.o)/x.atr,n),rk(-R(x,3),n),rk(vx/prev(vx),n),rk(vx/mov(vx,10),n)])
PT=np.array([partes(X[m]) for m in MS]); IB=matriz(lambda x:x.ibs); D1=matriz(lambda x:R(x,1)); NOM=['rango','vol','dia','r3','dvix','vixma']; I=i_(IND)
def ops(S,ms=IND):
    I=i_(ms); g=(np.c_[np.full((len(MS),1),0.),Cf[:,1:]-AP[:,1:]]-KO)/Ap; e=np.c_[np.zeros((len(MS),1)),S[:,:-1]]; q=np.where((e>0)&OK&DES,g,np.nan)[I]; return q
def linea(n,S,ms=IND):
    q=ops(S,ms); d=np.nansum(q,0); a=np.isfinite(q).any(0); m=mes(np.where(a,d,np.nan)); print(f'{n:28s} dias/mes {a.sum()/len(U):.1f} ops/mes {np.isfinite(q).sum()/len(U):.1f} neto/op {np.nanmean(q):+.3f} acierto {np.nanmean(q[np.isfinite(q)]>0):.2f} | ta {t(m[ET]):.1f} ex {t(m[~ET]):.1f} Sh {m.mean()/m.std(ddof=1)*12**.5:.2f} 2018+ {m[R18].mean()/m[R18].std(ddof=1)*12**.5:.2f} 2022+ {(lambda z:z.mean()/z.std(ddof=1)*12**.5)(m[U>=202200]):.2f}'); return m
C0=np.nanmean(PT,1); base=((C0>.7)&(IB<.3))*1.; m0=linea('CAPITULACION .7/.3',base); linea('IBS<.2',(IB<.2)*1.); linea('IBS<.3 sin capit.',((C0<=.7)&(IB<.3))*1.)
print('-- vecinos'); 
for c in(.6,.65,.75,.8): linea(f'corte {c}',((C0>c)&(IB<.3))*1.)
for b in(.1,.2,.5,1.1): linea(f'IBS<{b}',((C0>.7)&(IB<b))*1.)
for n in(60,120,500): linea(f'ventana {n}',((np.nanmean(np.array([partes(X[m],n) for m in MS]),1)>.7)&(IB<.3))*1.)
print('-- ablacion'); 
