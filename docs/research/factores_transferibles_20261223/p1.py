"""Propuestas, version 1. Cada una: (que hace y por que, mercados, funcion)."""
from medir import *
C=lambda v:np.asarray(v)[:,None]; W=np.where; F={}
def P(k,por,mk=IDX,fam=''): return lambda f:F.__setitem__(k,(por,mk,f,fam)) or f
def an(H,L,z): return (H-L)/C(z.at)                       # ancho del rango en ATR
def dist(z,S,H,L,mn=.08): return np.maximum(W(S>0,z.c-L,H-z.c)/C(z.at),mn)   # freno: el otro lado
def corta(S,a,b): S=S.copy(); S[:,:a]=0; S[:,b:]=0; return S
def reb(S,cond): return W(cond,S,0)
@P('A01_orb15','ORB 15 simple, freno del otro lado, al cierre: referencia',fam='ORB')
def f(i,z): S,H,L=orbS(i,3); return dict(S=corta(S,3,30),st=dist(z,S,H,L))
@P('A02_orb15_votos','ORB 15 solo si 5+ de 8 factores transferibles acompanian',fam='ORB')
def f(i,z): S,H,L=orbS(i,3); s,v=votos(i); return dict(S=corta(reb(S,(s==S)&(v>=5)),3,30),st=dist(z,S,H,L))
@P('A03_orb30_acuerdo','ORB 30 con 3+ indices del mismo lado y volumen sobre lo normal',fam='ORB')
def f(i,z): S,H,L=orbS(i,6); return dict(S=corta(reb(S,(S*acuerdo(i)>=3)&(z.rv>1)),6,36),st=dist(z,S,H,L))
@P('A04_orb_escalera','Una entrada por cada rango que rompe del mismo lado (15, 30, 60 min): mas operaciones, mismo motor',fam='ORB')
def f(i,z):
    r=[]
    for n in(3,6,12): S,H,L=orbS(i,n); s,v=votos(i); r.append(dict(S=corta(reb(S,(s==S)&(v>=4)),n,42),st=dist(z,S,H,L)))
    return r
@P('A05_orb_retesteo','Rompe, vuelve al borde y cierra otra vez afuera: entrada mas fina, freno a mitad del rango',fam='ORB')
def f(i,z):
    S,H,L=orbS(i,3); d=pd.DataFrame(W(S!=0,S,np.nan)).ffill(axis=1).shift(1,axis=1).fillna(0).to_numpy(); tol=.04*C(z.at); up=(d>0)&(z.l<=H+tol)&(z.c>H)&(z.c>z.o); dn=(d<0)&(z.h>=L-tol)&(z.c<L)&(z.c<z.o); R=W(up,1,W(dn,-1,0)); M_=(H+L)/2; return dict(S=corta(R,4,42),st=np.maximum(np.abs(z.c-M_)/C(z.at),.08))
@P('A06_orb_fallido','Rompe y vuelve adentro en 30 min con pocos factores a favor: ir al otro lado',fam='ORB')
def f(i,z):
    S,H,L=orbS(i,3); d=pd.DataFrame(W(S!=0,S,np.nan)).ffill(axis=1,limit=6).shift(1,axis=1).fillna(0).to_numpy(); s,v=votos(i); M_=(H+L)/2; R=W((d>0)&(z.c<M_),-1,W((d<0)&(z.c>M_),1,0))*(v<=4); return dict(S=corta(R,4,36),st=np.maximum(W(R>0,z.c-z.L,z.H-z.c)/C(z.at),.08))
@P('A07_orb_angosto','ORB 30 con rango angosto y volatilidad propia alta: resorte y costo chico',fam='ORB')
def f(i,z): S,H,L=orbS(i,6); w=an(H,L,z); r=pd.DataFrame(w).rolling(250,min_periods=60).rank(pct=True).to_numpy(); return dict(S=corta(reb(S,(r<.5)&(C(z.atpr)>.4)),6,42),st=dist(z,S,H,L))
@P('A08_orb_mediodia','Ruptura del rango 12:00-13:30 a favor del lado del dia, con votos',fam='ORB')
def f(i,z): H=C(z.h[:,30:48].max(1)); L=C(z.l[:,30:48].min(1)); S=W(z.c>H,1,W(z.c<L,-1,0)); S[:,:48]=0; S=W((np.cumsum(S!=0,1)==1),S,0); s,v=votos(i); return dict(S=corta(reb(S,(s==S)&(v>=4)),48,70),st=dist(z,S,H,L))
@P('A09_orb_materias','ORB 30 en la apertura propia de energia y metales, con volumen y volatilidad',['CL','GC','SI','HG','6E'],fam='ORB')
def f(i,z): S,H,L=orbS(i,6); return dict(S=corta(reb(S,(z.rv>1)&(S*z.ru>1)),6,42),st=dist(z,S,H,L))
@P('B01_R_floja','R con umbral 0,7 hasta las 12 en los 4 indices, pedida con acuerdo entre indices',fam='R')
def f(i,z): S=flanco(W(z.osc>.7,1,W(z.osc<-.7,-1,0))); return dict(S=corta(reb(S,S*acuerdo(i,'osc',.3)>=3),1,30),st=.35,maxn=1)
@P('B02_R_retroceso','Tras extension extrema, comprar el primer retroceso a la media que vuelve a cerrar a favor',fam='R')
def f(i,z): m=np.maximum.accumulate(z.osc,1)>1; n=np.minimum.accumulate(z.osc,1)<-1; a=C(z.at)*.05; S=W(m&~n&(z.l<=z.e21+a)&(z.c>z.o)&(z.c>z.e21),1,W(n&~m&(z.h>=z.e21-a)&(z.c<z.o)&(z.c<z.e21),-1,0)); return dict(S=corta(S,6,54),st=.25,maxn=2)
@P('B03_R_del_NQ','La extension del NQ manda: seguirla en los otros tres',['ES','YM','RTY'],fam='R')
def f(i,z): o=otro(i,'NQ','osc'); S=flanco(W(o>1,1,W(o<-1,-1,0))); return dict(S=corta(reb(S,S*z.mv>0),1,30),st=.35)
@P('C01_apertura_con_noche','Los primeros 15 min siguen a una noche fuerte y ayer hubo ida y vuelta: apertura con aire',fam='T')
def f(i,z): s=np.sign(z.mv[:,2]); S=np.zeros_like(z.c); S[:,2]=W((s*z.noche>.2)&(np.abs(z.mv[:,2])>.08)&(pct(i,'toq')[:,0]>.4),s,0); return dict(S=S,st=.4)
@P('D01_ruido_votos','Fuera de la banda de ruido con 6+ votos, una entrada y aguantar',fam='BANDA')
def f(i,z): s,v=votos(i); S=W((np.abs(z.ru)>1)&(v>=6),s,0); return dict(S=corta(flanco(S),5,60),st=.4)
@P('D02_ruido_por_hora','Mismo estado, entradas de una hora repetidas: muchas operaciones chicas',fam='BANDA')
def f(i,z): s,v=votos(i); S=W((np.abs(z.ru)>1)&(v>=6),s,0).copy(); S[:,np.arange(NB)%6!=5]=0; return dict(S=corta(S,5,66),st=.4,maxn=6,hz=60)
@P('D03_retroceso_vwap','Dia fuera de la banda que vuelve al VWAP y lo respeta: entrar a favor del dia, hasta 3 veces',fam='BANDA')
def f(i,z): e=np.maximum.accumulate(np.abs(z.ru),1)>1.3; s=np.sign(z.mv); a=.05*C(z.at); S=W(e&(s>0)&(z.l<=z.vw+a)&(z.c>z.vw)&(z.c>z.o),1,W(e&(s<0)&(z.h>=z.vw-a)&(z.c<z.vw)&(z.c<z.o),-1,0)); return dict(S=corta(S,8,60),st=.18,maxn=3)
@P('E01_Z_floja','Ayer casi no toco su media (3 toques o menos) y fue fuerte: ir contra en la apertura hasta la media',fam='Z')
def f(i,z): S=np.zeros_like(z.c); s=-z.lpre; j=np.minimum(z.T0//15,91); tg=s*(z.e15[:,j-1]-z.op)/z.at; S[:,0]=W((z.toq<=3)&(np.abs(z.pre)>.5)&(tg>.1),s,0); return dict(S=S,st=.8,tg=C(np.nan_to_num(np.maximum(tg,.1),nan=9)))
@P('E02_vuelta_vwap','Sin factores de tendencia, gamma alta y lejos del VWAP: vuelta al VWAP',fam='Z')
def f(i,z): s,v=votos(i); q=pct(i,'dvw')>.75; S=W(q&(v<=4)&(C(z.gex)>.5),-np.sign(z.dvw),0); return dict(S=corta(flanco(S),12,60),st=.3,tg=np.maximum(np.abs(z.dvw),.08),maxn=2)
@P('F01_IBS_con_gatillo','Ayer cerro abajo del todo: comprar recien cuando rompe el rango de 30 min hacia arriba',fam='IBS')
def f(i,z): S,H,L=orbS(i,6); return dict(S=corta(reb(S,(S>0)&(C(z.ibs)<.2)),6,48),st=dist(z,S,H,L,.2))
@P('F02_panico_vwap','Caida con salto del VIX: comprar cada recuperacion del VWAP',fam='IBS')
def f(i,z): u=W(z.c>z.vw,1,0); S=flanco(u)*((C(z.pre)<-.3)&(C(z.dvix)>.04)); return dict(S=corta(S,4,54),st=.35,maxn=3,XS=W(z.dvw<-.12,-1,0))
@P('G01_extremo_noche','Rompe el extremo de la noche con 5+ votos',fam='NOCHE')
def f(i,z): S=W(z.c>C(z.hn),1,W(z.c<C(z.ln),-1,0)); S=W(np.cumsum(S!=0,1)==1,S,0); s,v=votos(i); return dict(S=corta(reb(S,(s==S)&(v>=5)),1,48),st=.35)
@P('G02_extremo_ayer_falso','Pasa el extremo de ayer y vuelve adentro sin votos: ir contra',fam='NOCHE')
def f(i,z): a=np.maximum.accumulate(z.h,1)>C(z.ph)+.02*C(z.at); b=np.minimum.accumulate(z.l,1)<C(z.pl)-.02*C(z.at); s,v=votos(i); S=W(a&(z.c<C(z.ph)-.03*C(z.at)),-1,W(b&(z.c>C(z.pl)+.03*C(z.at)),1,0)); S=W(np.cumsum(S!=0,1)==1,S,0); return dict(S=corta(reb(S,v<=5),2,54),st=.35)
@P('H01_ultima_hora','15:00, dia estirado, osciladores y 4 indices del mismo lado: seguir hasta 15:55',fam='CIERRE')
def f(i,z): S=np.zeros_like(z.c); k=65; s=np.sign(z.mv[:,k]); S[:,k]=W((np.abs(z.mv[:,k])>.4)&(s*z.osc[:,k]>.3)&(s*acuerdo(i)[:,k]>=3),s,0); return dict(S=S,st=.3)
@P('H02_tarde_votos','13:30 y 14:30 con 6+ votos y dia de un solo lado: seguir al cierre',fam='CIERRE')
def f(i,z): s,v=votos(i); S=np.zeros_like(z.c); r=[]; 
@P('I01_indice_lider','Dia de acuerdo total: operar solo el indice mas adelantado respecto de su propio ruido',fam='RELATIVO')
def f(i,z): s=np.sign(z.mv); R=np.stack([s*np.nan_to_num(otro(i,j,'ru')) for j in IDX]); mx=R[IDX.index(i)]>=R.max(0); S=W((s*acuerdo(i)>=4)&mx&(np.abs(z.ru)>1.2),s,0); S=W(np.cumsum(S!=0,1)==1,S,0); return dict(S=corta(S,5,54),st=.4)
def _h2(i,z):
    s,v=votos(i); r=[]
    for k in(47,59): S=np.zeros_like(z.c); S[:,k]=W((v[:,k]>=6)&(z.efi[:,k]>.2),s[:,k],0); r.append(dict(S=S,st=.35))
    return r
F['H02_tarde_votos']=(F['H02_tarde_votos'][0],IDX,_h2,'CIERRE')
