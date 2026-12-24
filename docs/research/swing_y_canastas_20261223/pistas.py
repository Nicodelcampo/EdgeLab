import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from rbase import *
from filtros import trato
C0=np.nanmean(PT,1); vm=vx/mov(vx,10); pan=(vm>=1.1)
def res(n,g):
    a=np.isfinite(g); m=mes(np.nansum(np.where(a,g,0),0)); print(f'{n:34s} ops/mes {a.sum()/len(U):5.1f} neto/op {np.nanmean(g):+.3f} | ta {t(m[ET]):5.1f} ex {t(m[~ET]):5.1f} Sh {m.mean()/m.std(ddof=1)*12**.5:5.2f} 2018+ {m[R18].mean()/m[R18].std(ddof=1)*12**.5:5.2f}'); return m
print('## pata IBS real (sale al primer cierre con IBS>0,5), YM+RTY y los 5')
for nm,ms in (('YM+RTY',['YM','RTY']),('5 US',IND),('EU+ASIA',EU+AS)):
    j=[MS.index(m) for m in ms]
    for u in(.1,.2,.3):
        for f,z in dict(todas=np.ones_like(C0,bool),capit=C0>.6,sin=C0<=.6,panico=np.tile(pan,(len(MS),1)),sin_panico=np.tile(~pan,(len(MS),1))).items():
            if u==.1 and f in('panico','sin_panico'): continue
            res(f'{nm} IBS<{u} {f}',np.array([trato(X[MS[k]],(IB[k]<u)&z[k])[0] for k in j]))
print('## noche y dia opuestos: vecinos')
no=matriz(lambda x:(x.o-x.ap)/x.atr); di=matriz(lambda x:(x.c-x.o)/x.atr); rows=[]
for ms,nm in ((IND,'US'),(EU+AS,'EXT')):
    for c in(.15,.3,.45):
        for H in(1,2,3,5):
            for q,S in dict(ambos=np.where((np.sign(no)!=np.sign(di))&(abs(no)>c)&(abs(di)>c),np.sign(no),0),largo=((no>c)&(di<-c))*1.,corto=((no<-c)&(di>c))*-1.,control_caida=(di<-c)*1.).items(): rows.append(dict(z=nm,c=c,H=H,r=q,**medir(S,H,ms,30)))
D=pd.DataFrame(rows); print(D[(D.c==.3)|(D.H==2)].round(2).to_string(index=False))
