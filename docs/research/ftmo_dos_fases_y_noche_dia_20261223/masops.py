"""Mas operaciones para noche/dia: variantes de senal y de mercado. Cada una se mide entera y SOLO en los dias que la regla base no opera; control = misma caida sin la condicion previa; placebo = condicion previa corrida de fecha."""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from rbase import *
ND={**pd.read_pickle('n1.pkl'),**pd.read_pickle('n2.pkl')}; I=i_(IND); MM=MS; rg=np.random.default_rng(2)
Fh={}
for h in(1,2,3):
    F=np.full(C.shape,np.nan); F[:,:-h]=(Cf[:,h:]-np.c_[AP[:,1:],np.full((len(MS),1),np.nan)][:,:N-h] if h>0 else 0)/ATf[:,:-h]-KO[:,:-h]/ATf[:,:-h]; dd=np.zeros(N,bool); dd[:-h]=DES[h:]; F[:,~(dd&DES)]=np.nan; F[~OK]=np.nan; Fh[h]=F
no=matriz(lambda x:(x.o-x.ap)/x.atr); di=matriz(lambda x:(x.c-x.o)/x.atr); base=(no>.3)&(di<-.3); hayb=base[I].any(0)
def nod(m,j):
    q=ND[m]; i=np.searchsorted(FE,q['ses']); ok=(i<N)&(FE[np.minimum(i,N-1)]==q['ses']); r=np.full(N,np.nan); r[i[ok]]=q['c'][ok][:,j]; x=X[m]; r=r-(x.e.fin.to_numpy(float)-x.fin); return r
def dif(m,a,b): return (nod(m,b)-nod(m,a))/X[m].atr
def full(d): r=np.full((len(MS),N),np.nan); [r.__setitem__(MS.index(m),v) for m,v in d.items()]; return r
asia=full({m:dif(m,1,16) for m in IND}); euro=full({m:dif(m,16,31) for m in IND}); man=full({m:dif(m,31,36) for m in IND}); tar=full({m:dif(m,36,44) for m in IND})
mn,md=np.nanmean(no[I],0),np.nanmean(di[I],0); gap=(AP-np.c_[Cf[:,:1],Cf[:,:-1]])/ATf; r1=(C-np.c_[Cf[:,:1],Cf[:,:-1]])/ATf; dp=lambda M,k=1:np.c_[np.full((len(M),k),np.nan),M[:,:-k]]
sem=lambda M,n:pd.DataFrame(M.T).rolling(n).sum().to_numpy().T
T_=lambda v:np.broadcast_to(v,C.shape)
V_={ # nombre:(previo, reciente)
 'base .3/.3':(no>.3,di<-.3),'umbral .2/.2':(no>.2,di<-.2),'umbral .1/.3':(no>.1,di<-.3),'umbral 0/.3':(no>0,di<-.3),'umbral .3/.1':(no>.3,di<-.1),'umbral .3/0':(no>.3,di<0),'umbral .2/.5':(no>.2,di<-.5),
 'canasta .2/.2 opera los 5':(T_(mn>.2),T_(md<-.2)),'canasta .3/.3 opera los 5':(T_(mn>.3),T_(md<-.3)),'canasta noche, cada dia':(T_(mn>.3),di<-.3),
 'solo Asia arriba':(asia>.15,di<-.3),'solo Europa arriba':(euro>.15,di<-.3),'Asia y Europa arriba':((asia>.05)&(euro>.05),di<-.3),'manana arriba, tarde abajo':(man>.2,tar<-.2),'noche+manana arriba, tarde abajo':(no+man>.3,tar<-.2),'noche arriba, manana abajo, tarde plana':(no>.3,(man<-.3)&(np.abs(tar)<.15)),
 'dia previo arriba':(dp(di)>.4,di<-.3),'dos noches arriba':(no+dp(no)>.4,di<-.3),'noche arriba, dos dias abajo':(no>.15,di+dp(di)<-.6),'5 noches arriba, 5 dias abajo':(sem(no,5)>.6,sem(di,5)<-.6),'10 noches arriba, 10 dias abajo':(sem(no,10)>.8,sem(di,10)<-.8),'20 noches/20 dias':(sem(no,20)>1.1,sem(di,20)<-1.1),
 'dia abajo ayer, noche arriba hoy, dia plano':((dp(di)<-.3)&(no>.2),np.abs(di)<.2),'hueco 16-18 arriba':(gap>.05,di<-.3)}
def met(M): m=np.zeros(len(U)); k=np.isfinite(M).any(0); z=np.where(k,np.nansum(M,0),0); np.add.at(m,IU[DES],z[DES]); return m
q=lambda m:m.mean()/(m.std(ddof=1)+1e-9)*12**.5
def fila(n,E,Ec,ms,h,nuevo,pl=None):
    J=i_(ms); f=Fh[h][J]; s=lambda E:np.where(E[J],f,np.nan); A=s(E); m=met(A); B=np.where(nuevo,A,np.nan); mb=met(B); c=s(Ec); pq=[q(met(s(p))) for p in pl] if pl else [np.nan]
    return dict(que=n,h=h,ops=np.isfinite(A).sum()/len(U),dias=np.isfinite(A).any(0).sum()/len(U),neto=np.nanmean(A),Sh=q(m),Sh18=q(m[R18]),ta=t(m[ET]),ex=t(m[~ET]),ctl=np.nanmean(c),Shctl=q(met(c)),plac=np.mean(pq),p=np.mean(np.array(pq)>=q(m)),d_nuev=np.isfinite(B).any(0).sum()/len(U),neto_nuev=np.nanmean(B) if np.isfinite(B).any() else np.nan,Sh_nuev=q(mb),Sh18_nuev=q(mb[R18]))
R=[]
for n,(a,b) in V_.items():
    for h in(1,2,3): R.append(fila(n,a&b,~a&b,IND,h,~hayb,[np.roll(a,int(k),1)&b for k in rg.integers(60,N-60,25)]))
D=pd.DataFrame(R); D.to_pickle('masops1.pkl'); print(D[D.h!=1].round(2).to_string(index=False)); print('h=1 resumen',D[D.h==1][['que','neto','Sh','Sh18','ctl']].round(2).to_string(index=False))
print('\n== senal EEUU, se opera otro mercado a las 18:05'); R=[]
sg={'canasta .2/.2':(mn>.2,md<-.2),'canasta .3/.3':(mn>.3,md<-.3),'alguno .3/.3':(hayb,hayb|True)}
for g,ms in dict(EUROPA=EU,ASIA=AS,ORO_PLATA=['GC','SI'],COBRE_CRUDO=['HG','CL'],BONOS=['ZN','ZB'],FX_RIESGO=['D_AUDUSD','D_NZDUSD','D_AUDJPY','D_EURJPY'],FX_REFUGIO=['6J','D_USDCHF']).items():
    for n,(a,b) in sg.items():
        for h in(1,2,3): c=(~hayb&(np.nanmin(di[I],0)<-.3)) if n[0]=='a' else ~a&b; R.append(fila(g+' '+n,T_(a&b),T_(c),ms,h,~hayb))
print(pd.DataFrame(R).drop(columns=['plac','p','d_nuev','neto_nuev','Sh_nuev','Sh18_nuev']).round(2).to_string(index=False))
print('\n== senal propia, otros mercados, 2-3 sesiones, dos lados'); R=[]
for g,ms in dict(EUROPA=EU,ASIA=AS,METALES=['GC','SI','HG'],ENERGIA=['CL','NG'],BONOS=['ZN','ZB'],FX=FXF+FXD).items():
    for l in(1,-1):
        for u in(.2,.3): 
            a,b=l*no>u,l*di<-u
            for h in(2,3):
                Fs=Fh[h]; Fh[h]=Fs if l>0 else -(Fs+KO/ATf)-KO/ATf; R.append(fila(f'{g} lado {l:+d} {u}',a&b,~a&b,ms,h,~hayb)); Fh[h]=Fs
print(pd.DataFrame(R).drop(columns=['plac','p','d_nuev','neto_nuev','Sh_nuev','Sh18_nuev']).round(2).to_string(index=False))
